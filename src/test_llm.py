
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain.tools import tool
from langchain.agents import create_agent

# Import our existing cost analytics tools
from cost_analytics import (
    get_purchase_summary,
    get_wastage_summary,
    get_inventory_reconciliation
)


# --------------------------------------------------
# 1. Locate project folder
# --------------------------------------------------

project_folder = Path(__file__).resolve().parent.parent


# --------------------------------------------------
# 2. Load API key
# --------------------------------------------------

load_dotenv(project_folder / ".env")


# --------------------------------------------------
# 3. Initialize LLM
# --------------------------------------------------

llm = ChatGroq(
    model="openai/gpt-oss-20b",
    temperature=0
)


# --------------------------------------------------
# 4. Tool 1: Get restaurant outlets
# --------------------------------------------------

@tool
def get_outlets() -> str:
    """Get all restaurant outlets, including cities and areas."""

    file_path = project_folder / "data" / "outlets.csv"

    outlets = pd.read_csv(file_path)

    return outlets.to_string(index=False)


# --------------------------------------------------
# 5. Tool 2: Get sales summary
# --------------------------------------------------

@tool
def get_sales_summary() -> str:
    """Calculate total items sold and revenue for each outlet."""

    sales = pd.read_csv(project_folder / "data" / "sales.csv")
    menu = pd.read_csv(project_folder / "data" / "menu_items.csv")
    outlets = pd.read_csv(project_folder / "data" / "outlets.csv")

    sales = sales.merge(
        menu[["item_id", "selling_price"]],
        on="item_id",
        how="left",
        validate="many_to_one"
    )

    if sales["selling_price"].isna().any():
        raise ValueError("Some sales records have no matching menu price.")

    sales["revenue"] = (
        sales["quantity_sold"] * sales["selling_price"]
    )

    summary = sales.groupby("outlet_id").agg(
        total_items_sold=("quantity_sold", "sum"),
        total_revenue=("revenue", "sum")
    ).reset_index()

    summary = summary.merge(
        outlets[["outlet_id", "outlet_name", "city"]],
        on="outlet_id",
        how="left",
        validate="one_to_one"
    )

    summary = summary[
        ["outlet_name", "city", "total_items_sold", "total_revenue"]
    ]

    summary = summary.sort_values(
        by="total_revenue",
        ascending=False
    )

    return summary.to_string(
        index=False,
        formatters={
            "total_revenue": lambda value: f"₹{value:,.2f}"
        }
    )


# --------------------------------------------------
# 6. Collect all five tools
# --------------------------------------------------

smartcost_tools = [
    get_outlets,
    get_sales_summary,
    get_purchase_summary,
    get_wastage_summary,
    get_inventory_reconciliation
]


# --------------------------------------------------
# 7. Create SmartCost AI agent
# --------------------------------------------------

agent = create_agent(
    model=llm,
    tools=smartcost_tools,
    system_prompt=(
        "You are SmartCost AI, a restaurant analytics assistant. "
        "You help restaurant managers understand their business data. "

        "Use get_outlets for outlet details. "
        "Use get_sales_summary for sales, revenue and items sold. "
        "Use get_purchase_summary for purchase costs and spending. "
        "Use get_wastage_summary for wastage quantities and costs. "
        "Use get_inventory_reconciliation for expected consumption, "
        "operational consumption and inventory variance. "

        "Always use the relevant tools before answering data questions. "
        "Never invent numbers or pretend to have data that you do not have. "
        "Explain results in simple language and use tables when useful. "
        "Remember that all project data is synthetic demonstration data."
    )
)


# --------------------------------------------------
# 8. Ask SmartCost AI a question
# --------------------------------------------------

question = (
    "Analyze inventory reconciliation across all outlets. "
    "Compare expected ingredient consumption with actual "
    "operational consumption. Show the variance quantities "
    "and variance percentages. Identify any ingredients "
    "or outlets that need investigation. Explain the findings."
)


response = agent.invoke({
    "messages": [
        {
            "role": "user",
            "content": question
        }
    ]
})


# --------------------------------------------------
# 9. Display final answer
# --------------------------------------------------

print("\n" + "=" * 55)
print("SMARTCOST AI RESPONSE")
print("=" * 55)

print(response["messages"][-1].content)
