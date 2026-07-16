# 🍳 Smart Recipe Finder

An intelligent, AI-powered recipe search engine that recommends recipes based on the ingredients you have in your kitchen. It leverages informed and uninformed search strategies (**A\* Heuristic Search** and **Breadth-First Search**) to instantly explore, parse, and match ingredients from a recipe dataset.

The project features a **fully interactive Streamlit web dashboard** as well as a highly functional **Jupyter Notebook application** with dynamic widget interfaces.

---

## 🧠 Behind the Scenes: How It Works

The engine parses raw recipes, cleans stop-words, strips measurements (like "cups", "tbsp", "grams"), and converts raw strings into clean ingredient sets. When you search, the engine executes one of two core search algorithms:

### 1. A\* Heuristic Search (Informed Search)
Designed to find the most relevant match efficiently by prioritizing recipes with optimal complexity and minimal missing items.
- **Cost Function:** $f(n) = g(n) + h(n)$
  - $g(n)$ (Path Cost): Total number of ingredients in the recipe (representing overall recipe complexity).
  - $h(n)$ (Heuristic): Total number of missing ingredients required from the user's inventory (representing proximity to the target goal).
- **Goal:** Minimizes $f(n)$ while maximizing the match score percentage.

### 2. Breadth-First Search (Uninformed Search)
Explores recipes by level of ingredient complexity, effectively finding the "shortest path" to a meal.
- **Goal:** Prioritizes recipes with the absolute fewest total ingredients first, ensuring you can make something with minimal effort.

---

## 📂 Repository Directory Structure

A clean overview of the files included in this repository:

```text
Recipe_Engine/
│
├── algorithms.py       # Core AI search algorithms (A* & BFS) & clean text engines
├── app.py              # Interactive Streamlit Web App (with custom CSS layout)
├── main.ipynb          # Interactive Jupyter Notebook using IPyWidgets
├── recipes.csv         # Recipe dataset containing Title, Ingredients, and Instructions
├── foodprefect.jpg     # Hero banner background asset
└── README.md           # This comprehensive documentation file