
from pathlib import Path
import pandas as pd

project_folder = Path(__file__).resolve().parent.parent
data_folder = project_folder / "data"

recipes = pd.read_csv(data_folder / "recipes.csv")
ingredients = pd.read_csv(data_folder / "ingredients.csv")
sales = pd.read_csv(data_folder / "sales.csv")

print("\n--- CHICKEN RECIPES ---")

chicken_recipes = recipes.merge(
    ingredients,
    on="ingredient_id"
)

print(
    chicken_recipes[
        chicken_recipes["ingredient_name"].str.contains(
            "chicken", case=False
        )
    ].to_string(index=False)
)

print("\n--- RECIPE ENTRIES FOR M010 ---")
print(
    recipes[recipes["item_id"] == "M010"].to_string(index=False)
)

print("\n--- SALES OF M010 PER OUTLET ---")
print(
    sales[sales["item_id"] == "M010"]
    .groupby("outlet_id")["quantity_sold"]
    .sum()
)
