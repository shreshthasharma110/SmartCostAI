
# ==========================================
# 1. IMPORT LIBRARIES
# ==========================================

import pandas as pd
import numpy as np

from pathlib import Path


# ==========================================
# 2. LOCATE PROJECT AND DATA FOLDERS
# ==========================================

project_folder = Path(__file__).resolve().parent.parent
data_folder = project_folder / "data"

print("Project folder:", project_folder)
print("Data folder:", data_folder)


# ==========================================
# 3. LOAD EXISTING DATASETS
# ==========================================

outlets = pd.read_csv(data_folder / "outlets.csv")
menu_items = pd.read_csv(data_folder / "menu_items.csv")
ingredients = pd.read_csv(data_folder / "ingredients.csv")
recipes = pd.read_csv(data_folder / "recipes.csv")

print("\nOutlets:")
print(outlets)

print("\nMenu items:")
print(menu_items)


# ==========================================
# 4. GENERATE 90 DAYS OF DATES
# ==========================================

dates = pd.date_range(
    start="2026-09-10",
    periods=90,
    freq="D"
)

print("\nFirst date:", dates.min())
print("Last date:", dates.max())
print("Total days:", len(dates))


# ==========================================
# 5. SET OUTLET DEMAND MULTIPLIERS
# ==========================================

outlet_demand = {
    "QB001": 1.10,  # Delhi
    "QB002": 1.20,  # Gurugram
    "QB003": 0.95,  # Noida
    "QB004": 1.30,  # Mumbai
    "QB005": 1.00   # Chandigarh
}


# ==========================================
# 6. GENERATE SALES DATA
# ==========================================

rng = np.random.default_rng(42)

sales_records = []

sale_counter = 1

# Visit every date
for date in dates:

    # Visit every outlet
    for _, outlet in outlets.iterrows():

        # Visit every menu item
        for _, item in menu_items.iterrows():

            # Generate random base demand
            quantity = rng.integers(5, 36)

            # Apply outlet-specific demand
            multiplier = outlet_demand[outlet["outlet_id"]]

            quantity = int(quantity * multiplier)

            # Increase demand on weekends
            if date.day_of_week >= 5:
                quantity = int(quantity * 1.25)

            # Store the sales record
            sales_records.append({
                "sale_id": f"S{sale_counter:05d}",
                "date": date.strftime("%Y-%m-%d"),
                "outlet_id": outlet["outlet_id"],
                "item_id": item["item_id"],
                "quantity_sold": quantity
            })

            sale_counter += 1


# ==========================================
# 7. CONVERT RECORDS INTO DATAFRAME
# ==========================================

sales_df = pd.DataFrame(sales_records)


# ==========================================
# 8. SAVE SALES DATASET
# ==========================================

sales_df.to_csv(
    data_folder / "sales.csv",
    index=False
)


# ==========================================
# STEP 2: CALCULATE EXPECTED INGREDIENT CONSUMPTION
# ==========================================

# Load the generated sales data
sales_df = pd.read_csv(data_folder / "sales.csv")

# Connect sales with recipe information
consumption_df = sales_df.merge(
    recipes,
    on="item_id",
    how="left"
)

# Calculate ingredient quantity used for each sale
consumption_df["expected_quantity"] = (
    consumption_df["quantity_sold"] *
    consumption_df["quantity_required"]
)

# Group data by date, outlet, and ingredient
expected_consumption = (
    consumption_df
    .groupby(["date", "outlet_id", "ingredient_id"], as_index=False)
    ["expected_quantity"]
    .sum()
)

# Add ingredient names and units
expected_consumption = expected_consumption.merge(
    ingredients[["ingredient_id", "ingredient_name", "unit"]],
    on="ingredient_id",
    how="left"
)

# Save the expected consumption data
expected_consumption.to_csv(
    data_folder / "expected_consumption.csv",
    index=False
)

print("\nExpected ingredient consumption generated!")
print("Total records:", len(expected_consumption))

print("\nFirst 10 records:")
print(expected_consumption.head(10))


# ==========================================
# STEP 3: GENERATE WASTAGE DATA
# ==========================================

# Reasons for ingredient wastage
wastage_reasons = [
    "Preparation Error",
    "Spoilage",
    "Accidental Damage",
    "Over-preparation"
]

wastage_records = []

wastage_id = 1

# Generate wastage records for each expected consumption record
for _, row in expected_consumption.iterrows():

    # Expected quantity of ingredient used
    expected_qty = row["expected_quantity"]

    # Randomly decide whether wastage occurs
    if rng.random() < 0.15:

        # Generate wastage between 1% and 5% of expected usage
        wasted_qty = expected_qty * rng.uniform(0.01, 0.05)

        # Round according to the ingredient's measurement unit
        if row["unit"] in ["piece"]:
            wasted_qty = max(1, round(wasted_qty))
        else:
            wasted_qty = round(wasted_qty, 2)

        # Select a reason for wastage
        reason = rng.choice(wastage_reasons)

        # Store the record
        wastage_records.append({
            "wastage_id": f"W{wastage_id:05d}",
            "date": row["date"],
            "outlet_id": row["outlet_id"],
            "ingredient_id": row["ingredient_id"],
            "quantity_wasted": wasted_qty,
            "reason": reason
        })

        wastage_id += 1

# Convert records into a DataFrame
wastage_df = pd.DataFrame(wastage_records)

# Save wastage data
wastage_df.to_csv(
    data_folder / "wastage.csv",
    index=False
)

print("\nWastage dataset generated successfully!")
print("Total wastage records:", len(wastage_df))

print("\nFirst 10 wastage records:")
print(wastage_df.head(10))

print("\nWastage by reason:")
print(wastage_df["reason"].value_counts())


# ==========================================
# STEP 4: GENERATE PURCHASES AND INVENTORY
# ==========================================

purchase_records = []
inventory_records = []

purchase_id = 1
inventory_id = 1

# Give every ingredient a simulated purchase cost
ingredient_costs = {
    "I001": 8.50,
    "I002": 18.00,
    "I003": 45.00,
    "I004": 25.00,
    "I005": 8.00,
    "I006": 0.15,
    "I007": 0.08,
    "I008": 0.06,
    "I009": 0.20,
    "I010": 0.12,
    "I011": 35.00,
    "I012": 0.55,
    "I013": 0.45,
    "I014": 0.06,
    "I015": 0.80,
    "I016": 0.08,
    "I017": 0.30,
    "I018": 1.20,
    "I019": 12.00,
    "I020": 0.12,
    "I021": 5.00,
    "I022": 12.00,
    "I023": 2.50,
    "I024": 1.00,
    "I025": 3.00
}

# Process each outlet separately
for outlet_id in outlets["outlet_id"]:

    # Get expected consumption for this outlet
    outlet_consumption = expected_consumption[
        expected_consumption["outlet_id"] == outlet_id
    ]

    # Get wastage for this outlet
    outlet_wastage = wastage_df[
        wastage_df["outlet_id"] == outlet_id
    ]

    # Process each ingredient separately
    for ingredient_id in ingredients["ingredient_id"]:

        stock = 0

        ingredient_days = []

        for date in dates:

            # Expected consumption for this date
            daily_expected = outlet_consumption[
                (outlet_consumption["date"] == date.strftime("%Y-%m-%d")) &
                (outlet_consumption["ingredient_id"] == ingredient_id)
            ]["expected_quantity"].sum()

            # Wastage for this date
            daily_wasted = outlet_wastage[
                (outlet_wastage["date"] == date.strftime("%Y-%m-%d")) &
                (outlet_wastage["ingredient_id"] == ingredient_id)
            ]["quantity_wasted"].sum()

            # Opening stock for today
            opening_stock = stock

            # Keep approximately two days of consumption as buffer
            target_stock = daily_expected * 2

            # Calculate how much we need to purchase
            required_purchase = (
                daily_expected + daily_wasted +
                target_stock - opening_stock
            )

            purchase_qty = max(0, required_purchase)

            # Add some variation to supplier prices
            base_cost = ingredient_costs[ingredient_id]
            unit_cost = round(
                base_cost * rng.uniform(0.95, 1.05), 2
            )

            # Record purchase only if stock needs replenishment
            if purchase_qty > 0:

                purchase_records.append({
                    "purchase_id": f"P{purchase_id:05d}",
                    "date": date.strftime("%Y-%m-%d"),
                    "outlet_id": outlet_id,
                    "ingredient_id": ingredient_id,
                    "quantity_purchased": round(purchase_qty, 2),
                    "unit_cost": unit_cost,
                    "total_cost": round(purchase_qty * unit_cost, 2)
                })

                purchase_id += 1

            # Calculate closing stock
            closing_stock = (
                opening_stock + purchase_qty -
                daily_expected - daily_wasted
            )

            # Save daily inventory snapshot
            inventory_records.append({
                "inventory_id": f"INV{inventory_id:06d}",
                "date": date.strftime("%Y-%m-%d"),
                "outlet_id": outlet_id,
                "ingredient_id": ingredient_id,
                "opening_stock": round(opening_stock, 2),
                "closing_stock": round(closing_stock, 2)
            })

            inventory_id += 1

            # Today's closing stock becomes tomorrow's opening stock
            stock = closing_stock


# Convert purchase records into DataFrames
purchases_df = pd.DataFrame(purchase_records)
inventory_df = pd.DataFrame(inventory_records)

# Save both datasets
purchases_df.to_csv(
    data_folder / "purchases.csv",
    index=False
)

inventory_df.to_csv(
    data_folder / "inventory.csv",
    index=False
)

print("\nPurchase dataset generated successfully!")
print("Total purchase records:", len(purchases_df))

print("\nFirst 10 purchase records:")
print(purchases_df.head(10))

print("\nTotal purchase amount:")
print("Rs.", round(purchases_df["total_cost"].sum(), 2))

print("\nInventory dataset generated successfully!")
print("Total inventory records:", len(inventory_df))

print("\nFirst 10 inventory records:")
print(inventory_df.head(10))



# ==========================================
# 9. DISPLAY RESULTS
# ==========================================

print("\nSales dataset generated successfully!")

print("Total sales records:", len(sales_df))

print("\nFirst 5 sales records:")
print(sales_df.head())

print("\nSales records by outlet:")
print(sales_df.groupby("outlet_id")["quantity_sold"].sum())
