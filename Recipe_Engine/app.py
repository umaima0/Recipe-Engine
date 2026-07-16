import streamlit as st #load streamlit
import time #Time measure karne ke liye — algorithm kitne milliseconds mein chala, yeh calculate karta hai.
import re #"Regular Expressions" — text se patterns dhundhne aur remove karne ke liye. Jaise "2 cups" mein se "2 cups" hata ke sirf "flour" rakhna.
from collections import deque
import pandas as pd
import ast #Text ko Python object mein convert karta hai — CSV mein ingredients "['egg', 'milk']" string ki tarah stored hain, ast.literal_eval unhe actual list bana deta hai.
import base64
from pathlib import Path

# ─────────────────────────────────────────────
#  PAGE CONFIG
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="🍳 Smart Recipe Finder",
    page_icon="🍳",
    layout="wide"
)

# ─────────────────────────────────────────────
#  CUSTOM CSS
# ─────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@700&family=Lato:wght@300;400;700&display=swap'); 

html, body, [class*="css"] {
    font-family: 'Lato', sans-serif;
    background-color: #fdf6ec;
    color: #2c2c2c;
}
.main { background-color: #fdf6ec; }
h1, h2, h3 { font-family: 'Playfair Display', serif; }

.stat-box {
    background: white;
    border-radius: 14px;
    padding: 18px 10px;
    text-align: center;
    box-shadow: 0 2px 12px rgba(0,0,0,0.08);
    border-left: 4px solid #e65c00;
}
.stat-box .num { font-size: 2rem; font-weight: 700; color: #e65c00; font-family: 'Playfair Display', serif; }
.stat-box .label { font-size: 0.85rem; color: #888; margin-top: 4px; }

.algo-info {
    background: #eaf4fb;
    border-radius: 10px;
    padding: 12px 18px;
    font-family: monospace;
    font-size: 0.9rem;
    margin-bottom: 16px;
    border-left: 4px solid #3498db;
    color: #1c3d5a;
}

.stButton>button {
    background: linear-gradient(135deg, #e65c00, #f9d423) !important;
    color: white !important;
    font-weight: 700 !important;
    border: none !important;
    border-radius: 12px !important;
    padding: 12px 30px !important;
    font-size: 1.1rem !important;
    width: 100% !important;
}
.stTextArea textarea {
    border-radius: 10px !important;
    border: 2px solid #f0c080 !important;
    font-size: 1rem !important;
}
.stSelectbox > div > div {
    border-radius: 10px !important;
    border: 2px solid #f0c080 !important;
}
footer {visibility: hidden;}
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────
#  ALGORITHMS
# ─────────────────────────────────────────────
def clean_ingredient(text):
    # removes numbers and measurements, keeps only ingredient name
    text = text.lower().strip()
    text = re.sub(r'\d+[\d./]*\s*', '', text)
    text = re.sub(r'\b(cup|cups|tbsp|tsp|oz|lb|g|kg|ml|l|tablespoon|teaspoon|pound|ounce|pinch|dash|handful|clove|cloves|slice|slices|large|small|medium|fresh|dried|chopped|minced|diced|whole)\b', '', text)
    text = re.sub(r'[^\w\s]', '', text)
    return ' '.join(text.split()).strip()

@st.cache_data  # load recipes only once and cache for faster performance
def load_dataset(filepath):
    df = pd.read_csv(filepath)
    df = df.dropna(subset=['Ingredients'])
    recipes = []
    for _, row in df.iterrows():
        raw = str(row['Ingredients'])
        try:
            ing_list = ast.literal_eval(raw) #parse the list
        except:
            ing_list = [i.strip().strip("'\"") for i in raw.strip("[]").split(",")] #fallback parsing manually commas add kardo
        cleaned = [clean_ingredient(i) for i in ing_list if clean_ingredient(i)] #Har ingredient ko clean karo — measurements hatao. Agar clean karne ke baad empty string bache toh include mat karo.
        if cleaned:
            recipes.append({
                "name": str(row.get('Title', row.get('title', 'Unknown'))),
                "ingredients": cleaned,
                "instructions": str(row.get('Instructions', row.get('instructions', '')))
            }) #add each recipe as a dict with name, cleaned ingredients, and instructions. Agar title missing hai toh 'Unknown' rakh denge.
    return recipes


def bfs_search(user_ingredients, dataset): #raph traversal algorithm. Yahan recipes ko nodes maano, kam ingredients wale pehle explore hote hain.
    # BFS: explores recipes with fewest ingredients first (shortest path)
    start = time.perf_counter()
    user_set = set(i.lower().strip() for i in user_ingredients) # User ke ingredients ko set mein convert karo for faster lookups. Lowercase aur strip karke uniformity lao.
    results = []
    nodes = 0
    #Recipes ko ingredients ki count se sort karo — kam ingredients wali recipes pehle queue mein. Yahi BFS ka concept hai — shortest path pehle.
    queue = deque(sorted(dataset, key=lambda r: len(r["ingredients"])))
    while queue:
        recipe = queue.popleft() #yeh dikhata hai kitne recipes explore hue.
        nodes += 1
        recipe_set = set(recipe["ingredients"])
        matching = recipe_set & user_set
        missing = recipe_set - user_set
        #Match percentage — agar 3 mein se 2 ingredients hain toh 66.7% score.
        score = round(len(matching) / len(recipe_set) * 100, 1) if recipe_set else 0
        results.append({
            "name": recipe["name"],
            "matching": sorted(matching),
            "missing": sorted(missing),
            "score": score,
            "instructions": recipe.get("instructions", "")
        })
    results.sort(key=lambda x: x["score"], reverse=True)
    return results[:10], nodes, (time.perf_counter() - start) * 1000

#A Star Search — informed search algorithm. BFS se smarter hai kyunki heuristic use karta hai.
def a_star_search(user_ingredients, dataset):
    # A*: uses f(n) = g(n) + h(n) where g=complexity, h=missing ingredients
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
        missing = recipe_set - user_set
        g_n = len(recipe_set)
        h_n = len(missing)
        f_n = g_n + h_n
        score = round(len(matching) / len(recipe_set) * 100, 1) if recipe_set else 0
        results.append({
            "name": recipe["name"],
            "matching": sorted(matching),
            "missing": sorted(missing),
            "score": score,
            "f_n": f_n, "g_n": g_n, "h_n": h_n,
            "instructions": recipe.get("instructions", "")
        })
        #Pehle score se sort karo descending, phir f(n) se ascending — best matches pehle aayein.
    results.sort(key=lambda x: (-x["score"], x["f_n"]))
    return results[:10], nodes, (time.perf_counter() - start) * 1000


# ─────────────────────────────────────────────
#  LOAD DATA
# ─────────────────────────────────────────────
recipes = load_dataset("recipes.csv")
hero_image_data = base64.b64encode(Path("foodprefect.jpg").read_bytes()).decode("ascii")

# ─────────────────────────────────────────────
#  HERO SECTION
# ─────────────────────────────────────────────
st.markdown(f"""
<div class="hero">
    <div class="hero-bg"></div>
    <div class="hero-content">
        <h1>🍳 <span>Smart Recipe Finder</span></h1>
        <p>Tell me what ingredients you have — I'll find the perfect recipe using AI algorithms!</p>
    </div>
</div>
""", unsafe_allow_html=True)

st.markdown(f"""
<style>
.hero {{
    position: relative;
    overflow: hidden;
    border-radius: 0;
    min-height: 280px;
    margin: -2rem -2rem 32px -2rem;
    width: calc(100% + 4rem);
}}
.hero-bg {{
    position: absolute;
    inset: 0;
    background: url('data:image/jpeg;base64,{hero_image_data}') center/cover no-repeat;
    filter: blur(2px) brightness(0.55);
}}
.hero::after {{
    content: "";
    position: absolute;
    inset: 0;
    background: rgba(0, 0, 0, 0.28);
}}
.hero-content {{
    position: relative;
    z-index: 1;
    padding: 60px 80px;
    color: #f5f8ff;
}}
.hero h1 {{
    font-size: 3.6rem;
    margin: 0 0 16px;
    line-height: 1;
    letter-spacing: -0.02em;
    color: #e8f6ff;
    text-shadow: 0 0 22px rgba(94, 199, 255, 0.95), 0 0 48px rgba(149, 82, 255, 0.65);
}}
.hero h1 span {{
    color: #ffd700;
}}
.hero p {{
    margin: 0;
    font-size: 1.15rem;
    max-width: 600px;
    color: #e2ebf9;
    text-shadow: 0 0 14px rgba(0, 0, 0, 0.3);
}}
</style>
""", unsafe_allow_html=True)

# Stats row
c1, c2, c3 = st.columns(3)
with c1:
    st.markdown(f"""<div class="stat-box"><div class="num">{len(recipes):,}</div><div class="label">Recipes in Dataset</div></div>""", unsafe_allow_html=True)
with c2:
    st.markdown("""<div class="stat-box"><div class="num">2</div><div class="label">AI Algorithms</div></div>""", unsafe_allow_html=True)
with c3:
    st.markdown("""<div class="stat-box"><div class="num">⚡</div><div class="label">Instant Results</div></div>""", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ─────────────────────────────────────────────
#  INPUT SECTION
# ─────────────────────────────────────────────
col_left, col_right = st.columns([2, 1])

with col_left:
    st.markdown("### 🥕 What ingredients do you have?")
    ingredients_input = st.text_area(
        label="",
        value="egg, milk, butter, flour",
        placeholder="e.g. egg, flour, sugar, milk, chicken, garlic",
        height=100,
        help="Separate ingredients with commas"
    )

with col_right:
    st.markdown("### 🤖 Choose Algorithm")
    algorithm = st.selectbox(
        label="",
        options=[
            "A* Heuristic Search (Recommended)",
            "BFS — Fewest Ingredients First"
        ]
    )
    st.markdown("<br>", unsafe_allow_html=True)
    search_btn = st.button("🔍 Find My Recipes!")

# ─────────────────────────────────────────────
#  SEARCH RESULTS
# ─────────────────────────────────────────────
if search_btn:
    raw = ingredients_input.strip()
    if not raw:
        st.warning("⚠️ Please enter at least one ingredient!")
    else:
        user_ingredients = [i.strip().lower() for i in raw.split(",") if i.strip()]

        with st.spinner(f"🤖 Searching with {algorithm}..."):
            if "BFS" in algorithm:
                results, nodes, ms = bfs_search(user_ingredients, recipes)
            else:
                results, nodes, ms = a_star_search(user_ingredients, recipes)

        # Algorithm info bar
        st.markdown(f"""
        <div class="algo-info">
            🧠 <b>Algorithm:</b> {algorithm} &nbsp;|&nbsp;
            🔍 <b>Nodes Explored:</b> {nodes:,} &nbsp;|&nbsp;
            ⚡ <b>Time:</b> {ms:.2f} ms &nbsp;|&nbsp;
            🍽️ <b>Top Results:</b> {len(results)}
        </div>
        """, unsafe_allow_html=True)

        if not results:
            st.error("No recipes found! Try different ingredients.")
        else:
            st.markdown(f"### 🍽️ Top {len(results)} Recipes For You")

            for i, r in enumerate(results, 1):
                score = r["score"]
                color = "#27ae60" if score >= 60 else "#e67e22" if score >= 30 else "#c0392b"

                with st.expander(f"#{i}  {r['name']}"):
                    st.markdown(
                        f"<span style='background:{color};color:white;padding:4px 14px;"
                        f"border-radius:12px;font-weight:700'>{score}% Match</span>",
                        unsafe_allow_html=True
                    )
                    st.markdown("---")

                    st.markdown("**✅ You have:**")
                    if r["matching"]:
                        st.success("  |  ".join(r["matching"]))
                    else:
                        st.warning("None matched!")

                    st.markdown("**❌ You need:**")
                    if r["missing"]:
                        st.error("  |  ".join(r["missing"]))
                    else:
                        st.success("🎉 You have everything! Ready to cook!")

                    if "f_n" in r:
                        st.caption(f"🧮 f(n)={r['f_n']} | g(n)={r['g_n']} | h(n)={r['h_n']}")

                    st.markdown("**📋 Instructions:**")
                    instr = r["instructions"][:300] + "..." if len(r["instructions"]) > 300 else r["instructions"]
                    st.info(instr)

# ─────────────────────────────────────────────
#  FOOTER
# ─────────────────────────────────────────────
st.markdown("<br><br>", unsafe_allow_html=True)
st.markdown("""
<div style='text-align:center;color:#bbb;font-size:0.85rem'>
    Made with ❤️ | Smart Recipe Agent | BFS & A* Search Algorithms
</div>
""", unsafe_allow_html=True)
