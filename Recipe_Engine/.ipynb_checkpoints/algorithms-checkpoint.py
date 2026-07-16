# algorithms.py
import time
import re
from collections import deque

def clean_ingredient(text):
    """Strip measurements like '2 cups', '1 tbsp' — keep only the ingredient name."""
    text = text.lower().strip()
    text = re.sub(r'\d+[\d./]*\s*', '', text)           # remove numbers
    text = re.sub(r'\b(cup|cups|tbsp|tsp|oz|lb|g|kg|ml|l|tablespoon|teaspoon|pound|ounce|pinch|dash|handful|clove|cloves|slice|slices|large|small|medium|fresh|dried|chopped|minced|diced|whole)\b', '', text)
    text = re.sub(r'[^\w\s]', '', text)                  # remove punctuation
    return ' '.join(text.split()).strip()

def load_dataset(filepath):
    """Load and clean the CSV dataset."""
    import pandas as pd
    df = pd.read_csv(filepath)
    df = df.dropna(subset=['Ingredients'])
    
    recipes = []
    for _, row in df.iterrows():
        raw = str(row['Ingredients'])
        # Ingredients are stored as a list-like string: "['egg', 'milk', ...]"
        try:
            import ast
            ing_list = ast.literal_eval(raw)
        except:
            ing_list = [i.strip().strip("'\"") for i in raw.strip("[]").split(",")]
        
        cleaned = [clean_ingredient(i) for i in ing_list if clean_ingredient(i)]
        if cleaned:
            recipes.append({
                "name": str(row.get('Title', row.get('title', 'Unknown'))),
                "ingredients": cleaned,
                "instructions": str(row.get('Instructions', row.get('instructions', '')))
            })
    return recipes


def bfs_search(user_ingredients, dataset):
    """BFS — explores recipes with fewest ingredients first (shortest path)."""
    start = time.perf_counter()
    user_set = set(i.lower().strip() for i in user_ingredients)
    results = []
    nodes = 0

    queue = deque(sorted(dataset, key=lambda r: len(r["ingredients"])))

    while queue:
        recipe = queue.popleft()
        nodes += 1
        recipe_set = set(recipe["ingredients"])
        matching = recipe_set & user_set
        missing  = recipe_set - user_set
        score    = round(len(matching) / len(recipe_set) * 100, 1) if recipe_set else 0

        results.append({
            "name":     recipe["name"],
            "matching": sorted(matching),
            "missing":  sorted(missing),
            "score":    score,
            "instructions": recipe.get("instructions", "")
        })

    results.sort(key=lambda x: x["score"], reverse=True)
    return results[:10], nodes, (time.perf_counter() - start) * 1000


def a_star_search(user_ingredients, dataset):
    """A* — uses g(n)=recipe complexity + h(n)=missing ingredients."""
    start = time.perf_counter()
    user_set = set(i.lower().strip() for i in user_ingredients)
    results = []
    nodes = 0

    open_list = list(dataset)

    while open_list:
        recipe = open_list.pop(0)
        nodes += 1
        recipe_set = set(recipe["ingredients"])
        matching = recipe_set & user_set
        missing  = recipe_set - user_set

        g_n   = len(recipe_set)
        h_n   = len(missing)
        f_n   = g_n + h_n
        score = round(len(matching) / len(recipe_set) * 100, 1) if recipe_set else 0

        results.append({
            "name":     recipe["name"],
            "matching": sorted(matching),
            "missing":  sorted(missing),
            "score":    score,
            "f_n": f_n, "g_n": g_n, "h_n": h_n,
            "instructions": recipe.get("instructions", "")
        })

    results.sort(key=lambda x: (-x["score"], x["f_n"]))
    return results[:10], nodes, (time.perf_counter() - start) * 1000