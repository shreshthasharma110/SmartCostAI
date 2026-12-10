
from pathlib import Path
import pandas as pd

project_folder = Path(__file__).resolve().parent.parent
data_folder = project_folder / "data"

purchases = pd.read_csv(data_folder / "purchases.csv")
inventory = pd.read_csv(data_folder / "inventory.csv")
wastage = pd.read_csv(data_folder / "wastage.csv")
sales = pd.read_csv(data_folder / "sales.csv")

ingredient_id = "I003"

# Filter Chicken Patty records
p = purchases[purchases["ingredient_id"] == ingredient_id]
i = inventory[inventory["ingredient_id"] == ingredient_id]
w = wastage[wastage["ingredient_id"] == ingredient_id]

# Expected consumption: Chicken Burger sales × 1 patty
expected = (
    sales[sales["item_id"] == "M003"]
    .groupby("outlet_id")["quantity_sold"]
    .sum()
)

print("\n--- CHICKEN PATTY PURCHASES ---")
print(
    p.groupby("outlet_id")["quantity_purchased"]
    .agg(["sum", "min", "max", "count"])
)

print("\n--- CHICKEN PATTY INVENTORY ---")
print(
    i.groupby("outlet_id").agg(
        opening_stock=("opening_stock", "first"),
        closing_stock=("closing_stock", "last"),
        total_opening=("opening_stock", "sum"),
        total_closing=("closing_stock", "sum")
    )
)

print("\n--- CHICKEN PATTY WASTAGE ---")
print(w.groupby("outlet_id")["quantity_wasted"].sum())

print("\n--- EXPECTED CHICKEN PATTY CONSUMPTION ---")
print(expected)

print("\n--- SAMPLE PURCHASE RECORDS ---")
print(p.head(10).to_string(index=False))

print("\n--- SAMPLE INVENTORY RECORDS ---")
print(i.head(10).to_string(index=False))
