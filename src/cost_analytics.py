
from pathlib import Path
import pandas as pd

from langchain.tools import tool


# ==================================================
# 1. PROJECT PATHS
# ==================================================

PROJECT_FOLDER = Path(__file__).resolve().parent.parent
DATA_FOLDER = PROJECT_FOLDER / "data"
REPORT_FOLDER = PROJECT_FOLDER / "reports"


# ==================================================
# 2. LOAD DATASETS
# ==================================================

def load_data():

    purchases = pd.read_csv(DATA_FOLDER / "purchases.csv")
    wastage = pd.read_csv(DATA_FOLDER / "wastage.csv")
    inventory = pd.read_csv(DATA_FOLDER / "inventory.csv")
    recipes = pd.read_csv(DATA_FOLDER / "recipes.csv")
    ingredients = pd.read_csv(DATA_FOLDER / "ingredients.csv")
    sales = pd.read_csv(DATA_FOLDER / "sales.csv")
    outlets = pd.read_csv(DATA_FOLDER / "outlets.csv")

    # Convert dates into a consistent format
    for df in [purchases, wastage, inventory, sales]:
        df["date"] = pd.to_datetime(df["date"])

    return (
        purchases,
        wastage,
        inventory,
        recipes,
        ingredients,
        sales,
        outlets
    )


# ==================================================
# 3. CALCULATE INGREDIENT COST RATES
# ==================================================

def calculate_cost_rates(purchases):

    # Outlet-specific weighted average purchase cost
    outlet_rates = purchases.groupby(
        ["outlet_id", "ingredient_id"]
    ).agg(
        purchased_quantity=("quantity_purchased", "sum"),
        purchase_amount=("total_cost", "sum")
    ).reset_index()

    outlet_rates["unit_cost"] = (
        outlet_rates["purchase_amount"]
        / outlet_rates["purchased_quantity"]
    )

    outlet_rates = outlet_rates[
        ["outlet_id", "ingredient_id", "unit_cost"]
    ]

    # Chain-wide weighted average fallback
    global_rates = purchases.groupby(
        "ingredient_id"
    ).agg(
        total_quantity=("quantity_purchased", "sum"),
        total_amount=("total_cost", "sum")
    ).reset_index()

    global_rates["global_unit_cost"] = (
        global_rates["total_amount"]
        / global_rates["total_quantity"]
    )

    return outlet_rates, global_rates[
        ["ingredient_id", "global_unit_cost"]
    ]


# ==================================================
# 4. PURCHASE ANALYSIS
# ==================================================

def calculate_purchase_summary():

    purchases, _, _, _, _, _, outlets = load_data()

    summary = purchases.groupby("outlet_id").agg(
        total_purchase_spend=("total_cost", "sum"),
        number_of_purchase_records=("purchase_id", "count"),
        ingredients_purchased=("ingredient_id", "nunique")
    ).reset_index()

    summary = summary.merge(
        outlets[["outlet_id", "outlet_name", "city"]],
        on="outlet_id",
        how="left"
    )

    return summary[
        [
            "outlet_name",
            "city",
            "total_purchase_spend",
            "number_of_purchase_records",
            "ingredients_purchased"
        ]
    ].sort_values(
        "total_purchase_spend",
        ascending=False
    )


# ==================================================
# 5. WASTAGE ANALYSIS
# ==================================================

def calculate_wastage_summary():

    purchases, wastage, _, _, ingredients, _, outlets = load_data()

    outlet_rates, global_rates = calculate_cost_rates(purchases)

    # Attach outlet-specific ingredient cost
    wastage = wastage.merge(
        outlet_rates,
        on=["outlet_id", "ingredient_id"],
        how="left"
    )

    # Use chain-wide average if outlet-specific rate is unavailable
    wastage = wastage.merge(
        global_rates,
        on="ingredient_id",
        how="left"
    )

    wastage["unit_cost"] = wastage["unit_cost"].fillna(
        wastage["global_unit_cost"]
    )

    # Estimate the financial value of wastage
    wastage["estimated_wastage_cost"] = (
        wastage["quantity_wasted"] * wastage["unit_cost"]
    )

    wastage = wastage.merge(
        ingredients[["ingredient_id", "ingredient_name", "unit"]],
        on="ingredient_id",
        how="left"
    )

    # Outlet-level wastage cost
    outlet_summary = wastage.groupby("outlet_id").agg(
        wastage_records=("wastage_id", "count"),
        estimated_wastage_cost=("estimated_wastage_cost", "sum")
    ).reset_index()

    outlet_summary = outlet_summary.merge(
        outlets[["outlet_id", "outlet_name", "city"]],
        on="outlet_id",
        how="left"
    )

    # Ingredient-level wastage
    ingredient_summary = wastage.groupby(
        ["ingredient_id", "ingredient_name", "unit"]
    ).agg(
        total_quantity_wasted=("quantity_wasted", "sum"),
        estimated_wastage_cost=("estimated_wastage_cost", "sum")
    ).reset_index()

    ingredient_summary = ingredient_summary.sort_values(
        "estimated_wastage_cost",
        ascending=False
    )

    return outlet_summary, ingredient_summary


# ==================================================
# 6. EXPECTED INGREDIENT CONSUMPTION
# ==================================================

def calculate_expected_consumption(sales, recipes):

    # Match each sold menu item with its recipe
    consumption = sales.merge(
        recipes,
        on="item_id",
        how="left"
    )

    # Calculate ingredient quantity required for sales
    consumption["expected_quantity"] = (
        consumption["quantity_sold"]
        * consumption["quantity_required"]
    )

    # Group by date, outlet and ingredient
    expected = consumption.groupby(
        ["date", "outlet_id", "ingredient_id"]
    ).agg(
        expected_quantity=("expected_quantity", "sum")
    ).reset_index()

    return expected


# ==================================================
# 7. INVENTORY RECONCILIATION
# ==================================================

def calculate_inventory_reconciliation():

    (
        purchases,
        wastage,
        inventory,
        recipes,
        ingredients,
        sales,
        outlets
    ) = load_data()

    # Aggregate daily purchases
    daily_purchases = purchases.groupby(
        ["date", "outlet_id", "ingredient_id"]
    ).agg(
        purchased_quantity=("quantity_purchased", "sum")
    ).reset_index()

    # Aggregate daily recorded wastage
    daily_wastage = wastage.groupby(
        ["date", "outlet_id", "ingredient_id"]
    ).agg(
        wasted_quantity=("quantity_wasted", "sum")
    ).reset_index()

    # Calculate expected consumption from sales and recipes
    expected = calculate_expected_consumption(sales, recipes)

    # Start with inventory records
    reconciliation = inventory.merge(
        daily_purchases,
        on=["date", "outlet_id", "ingredient_id"],
        how="left"
    )

    reconciliation = reconciliation.merge(
        daily_wastage,
        on=["date", "outlet_id", "ingredient_id"],
        how="left"
    )

    reconciliation = reconciliation.merge(
        expected,
        on=["date", "outlet_id", "ingredient_id"],
        how="left"
    )

    # Replace missing activity with zero
    quantity_columns = [
        "purchased_quantity",
        "wasted_quantity",
        "expected_quantity"
    ]

    reconciliation[quantity_columns] = (
        reconciliation[quantity_columns].fillna(0)
    )

    # Stock used during the day
    reconciliation["stock_depletion"] = (
        reconciliation["opening_stock"]
        + reconciliation["purchased_quantity"]
        - reconciliation["closing_stock"]
    )

    # Remove recorded wastage to estimate operational consumption
    reconciliation["operational_consumption"] = (
        reconciliation["stock_depletion"]
        - reconciliation["wasted_quantity"]
    )

    # Compare actual operational consumption with recipe expectation
    reconciliation["variance_quantity"] = (
        reconciliation["operational_consumption"]
        - reconciliation["expected_quantity"]
    )

    reconciliation = reconciliation.merge(
        ingredients[["ingredient_id", "ingredient_name", "unit"]],
        on="ingredient_id",
        how="left"
    )

    reconciliation = reconciliation.merge(
        outlets[["outlet_id", "outlet_name", "city"]],
        on="outlet_id",
        how="left"
    )

    # Aggregate by outlet and ingredient.
    # Keep units separate: grams, pieces and ml cannot be added together.
    summary = reconciliation.groupby(
        [
            "outlet_id",
            "outlet_name",
            "city",
            "ingredient_id",
            "ingredient_name",
            "unit"
        ]
    ).agg(
        total_expected=("expected_quantity", "sum"),
        total_stock_depletion=("stock_depletion", "sum"),
        total_wastage=("wasted_quantity", "sum"),
        estimated_operational_consumption=(
            "operational_consumption", "sum"
        ),
        variance_quantity=("variance_quantity", "sum")
    ).reset_index()

    summary["variance_percentage"] = (
        summary["variance_quantity"]
        / summary["total_expected"].replace(0, pd.NA)
    ) * 100

    return summary


# ==================================================
# 8. LANGCHAIN TOOL: PURCHASE SUMMARY
# ==================================================

@tool
def get_purchase_summary() -> str:
    """Get total ingredient purchase spending for every restaurant outlet."""

    summary = calculate_purchase_summary()

    summary["total_purchase_spend"] = (
        summary["total_purchase_spend"].map(
            lambda value: f"₹{value:,.2f}"
        )
    )

    return summary.to_string(index=False)


# ==================================================
# 9. LANGCHAIN TOOL: WASTAGE SUMMARY
# ==================================================

@tool

def get_wastage_summary() -> str:
    """Get outlet-wise wastage costs and the most wasted ingredients."""

    outlet_summary, ingredient_summary = calculate_wastage_summary()

    # Calculate total before formatting the costs.
    total_wastage_cost = outlet_summary["estimated_wastage_cost"].sum()

    outlet_summary["estimated_wastage_cost"] = (
        outlet_summary["estimated_wastage_cost"].map(
            lambda value: f"₹{value:,.2f}"
        )
    )

    ingredient_summary["estimated_wastage_cost"] = (
        ingredient_summary["estimated_wastage_cost"].map(
            lambda value: f"₹{value:,.2f}"
        )
    )

    return (
        f"TOTAL ESTIMATED WASTAGE COST: ₹{total_wastage_cost:,.2f}\n\n"
        "OUTLET WASTAGE SUMMARY\n"
        + outlet_summary.to_string(index=False)
        + "\n\nTOP WASTED INGREDIENTS\n"
        + ingredient_summary.head(10).to_string(index=False)
    )



# ==================================================
# 10. LANGCHAIN TOOL: INVENTORY RECONCILIATION
# ==================================================

@tool
def get_inventory_reconciliation() -> str:
    """Compare expected recipe consumption with estimated operational consumption for each outlet and ingredient."""

    summary = calculate_inventory_reconciliation()

    return summary.to_string(
        index=False,
        formatters={
            "variance_percentage": lambda value: (
                "N/A" if pd.isna(value) else f"{value:.2f}%"
            )
        }
    )


# ==================================================
# 11. RUN ANALYTICS AND SAVE REPORTS
# ==================================================

if __name__ == "__main__":

    REPORT_FOLDER.mkdir(exist_ok=True)

    print("\nPURCHASE ANALYSIS")
    purchase_summary = calculate_purchase_summary()
    print(purchase_summary.to_string(index=False))
    purchase_summary.to_csv(
        REPORT_FOLDER / "purchase_summary.csv",
        index=False
    )

    print("\nWASTAGE ANALYSIS")

    outlet_wastage, ingredient_wastage = calculate_wastage_summary()

    print("\nOutlet-wise wastage:")
    print(outlet_wastage.to_string(index=False))

    print("\nTop wasted ingredients:")
    print(ingredient_wastage.head(10).to_string(index=False))

    outlet_wastage.to_csv(
        REPORT_FOLDER / "outlet_wastage_summary.csv",
        index=False
    )

    ingredient_wastage.to_csv(
        REPORT_FOLDER / "ingredient_wastage_summary.csv",
        index=False
    )

    print("\nINVENTORY RECONCILIATION")

    inventory_summary = calculate_inventory_reconciliation()
    print(inventory_summary.head(20).to_string(index=False))

    inventory_summary.to_csv(
        REPORT_FOLDER / "inventory_reconciliation.csv",
        index=False
    )

    print("\nAll analytics completed!")
    print("Reports saved in:", REPORT_FOLDER)
