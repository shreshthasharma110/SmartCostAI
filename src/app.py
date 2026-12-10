
from pathlib import Path
import os

import streamlit as st
import pandas as pd
import plotly.express as px

from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain.tools import tool
from langchain.agents import create_agent

from cost_analytics import (
    calculate_wastage_summary,
    calculate_inventory_reconciliation,
    get_purchase_summary,
    get_wastage_summary,
    get_inventory_reconciliation
)


# ==================================================
# 1. CONFIGURATION
# ==================================================

PROJECT_FOLDER = Path(__file__).resolve().parent.parent
DATA_FOLDER = PROJECT_FOLDER / "data"

st.set_page_config(
    page_title="SmartCost AI | Restaurant Analytics",
    page_icon="🍔",
    layout="wide"
)


# ==================================================
# 2. CUSTOM DESIGN
# ==================================================

st.markdown("""
<style>

.stApp {
    background-color: #F5F7FB;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1450px;
}

[data-testid="stSidebar"] {
    background-color: #142B45;
}

[data-testid="stSidebar"] * {
    color: white !important;
}

[data-testid="stMetric"] {
    background-color: white;
    padding: 20px;
    border-radius: 14px;
    border: 1px solid #E5EAF0;
    box-shadow: 0 2px 8px rgba(0,0,0,0.04);
}

[data-testid="stMetricLabel"] {
    color: #64748B;
    font-size: 14px;
}

[data-testid="stMetricValue"] {
    color: #142B45;
    font-weight: 700;
}

h1, h2, h3 {
    color: #142B45;
}

div[data-testid="stTabs"] button {
    font-weight: 600;
}

</style>
""", unsafe_allow_html=True)


# ==================================================
# 3. LOAD DATA
# ==================================================

@st.cache_data
def load_dashboard_data():

    outlets = pd.read_csv(DATA_FOLDER / "outlets.csv")
    sales = pd.read_csv(DATA_FOLDER / "sales.csv")
    menu = pd.read_csv(DATA_FOLDER / "menu_items.csv")
    purchases = pd.read_csv(DATA_FOLDER / "purchases.csv")

    sales["date"] = pd.to_datetime(sales["date"])

    sales = sales.merge(
        menu[["item_id", "item_name", "selling_price"]],
        on="item_id",
        how="left",
        validate="many_to_one"
    )

    if sales["selling_price"].isna().any():
        raise ValueError(
            "Some sales have no matching menu price."
        )

    sales["revenue"] = (
        sales["quantity_sold"] * sales["selling_price"]
    )

    outlet_wastage, ingredient_wastage = (
        calculate_wastage_summary()
    )

    inventory = calculate_inventory_reconciliation()

    return (
        outlets,
        sales,
        purchases,
        outlet_wastage,
        ingredient_wastage,
        inventory
    )


try:

    (
        outlets,
        sales,
        purchases,
        outlet_wastage,
        ingredient_wastage,
        inventory
    ) = load_dashboard_data()

except Exception as error:

    st.error(f"Unable to load project data: {error}")
    st.stop()


# ==================================================
# 4. LANGCHAIN TOOLS
# ==================================================

@tool
def get_outlets() -> str:
    """Get all outlets, cities and areas."""

    return outlets.to_string(index=False)


@tool
def get_sales_summary() -> str:
    """Get total sales and revenue for every outlet."""

    summary = sales.groupby("outlet_id").agg(
        total_items_sold=("quantity_sold", "sum"),
        total_revenue=("revenue", "sum")
    ).reset_index()

    summary = summary.merge(
        outlets[["outlet_id", "outlet_name", "city"]],
        on="outlet_id",
        how="left"
    )

    summary = summary.sort_values(
        "total_revenue",
        ascending=False
    )

    return summary.to_string(
        index=False,
        formatters={
            "total_revenue": lambda x: f"₹{x:,.2f}"
        }
    )


# ==================================================
# 5. AI AGENT
# ==================================================

@st.cache_resource
def get_smartcost_agent():

    # Load local .env file if it exists
    load_dotenv(PROJECT_FOLDER / ".env")

    # First, check environment variables
    api_key = os.getenv("GROQ_API_KEY")

    # If not available, check Streamlit Cloud Secrets
    if not api_key:

        try:
            api_key = st.secrets["GROQ_API_KEY"]

        except (KeyError, FileNotFoundError):

            st.error(
                "Groq API key is missing. "
                "Please configure GROQ_API_KEY in your "
                ".env file or Streamlit Cloud Secrets."
            )

            st.stop()

    # Initialize Groq model
    llm = ChatGroq(
        model="openai/gpt-oss-20b",
        temperature=0,
        api_key=api_key
    )

    # Register LangChain tools
    tools = [
        get_outlets,
        get_sales_summary,
        get_purchase_summary,
        get_wastage_summary,
        get_inventory_reconciliation
    ]

    # Create the AI agent
    return create_agent(
        model=llm,
        tools=tools,
        system_prompt=(
            "You are SmartCost AI, a restaurant business "
            "intelligence assistant. "

            "Use the relevant tools before answering data questions. "

            "Use get_outlets for outlet information. "
            "Use get_sales_summary for sales and revenue. "
            "Use get_purchase_summary for purchases. "
            "Use get_wastage_summary for food wastage. "
            "Use get_inventory_reconciliation for stock variance. "

            "Use exact numbers returned by tools. "
            "Do not invent or guess totals. "

            "Explain technical terms in simple language. "
            "Distinguish data findings from possible causes. "
            "Label possible causes as hypotheses. "

            "Give practical recommendations to restaurant managers. "
            "All data is synthetic demonstration data."
        )
    )


# ==================================================
# 6. SIDEBAR
# ==================================================

st.sidebar.title("🍔 SmartCost AI")

st.sidebar.caption("Restaurant Intelligence Platform")

outlet_options = [
    "All Outlets"
] + outlets["outlet_name"].tolist()

selected_outlet = st.sidebar.selectbox(
    "Choose a restaurant",
    outlet_options
)

st.sidebar.divider()

st.sidebar.markdown("### Reporting Information")

st.sidebar.write("📅 Historical period: 90 days")
st.sidebar.write("🏪 Number of outlets: 5")
st.sidebar.write("🍔 Restaurant type: QSR")

st.sidebar.divider()

st.sidebar.caption(
    "All figures are synthetic demonstration data."
)


# ==================================================
# 7. FILTER DATA
# ==================================================

if selected_outlet == "All Outlets":

    selected_ids = outlets["outlet_id"].tolist()

else:

    selected_ids = outlets.loc[
        outlets["outlet_name"] == selected_outlet,
        "outlet_id"
    ].tolist()


filtered_sales = sales[
    sales["outlet_id"].isin(selected_ids)
].copy()

filtered_purchases = purchases[
    purchases["outlet_id"].isin(selected_ids)
].copy()

filtered_wastage = outlet_wastage[
    outlet_wastage["outlet_id"].isin(selected_ids)
].copy()

filtered_inventory = inventory[
    inventory["outlet_id"].isin(selected_ids)
].copy()


# ==================================================
# 8. BUSINESS METRICS
# ==================================================

total_revenue = filtered_sales["revenue"].sum()

total_items = filtered_sales["quantity_sold"].sum()

purchase_spend = filtered_purchases["total_cost"].sum()

wastage_cost = filtered_wastage[
    "estimated_wastage_cost"
].sum()

variance = pd.to_numeric(
    filtered_inventory["variance_quantity"],
    errors="coerce"
)

variance_alerts = variance.abs().gt(0.000001).sum()


def format_lakhs(value):
    return f"₹{value / 100000:.2f} L"


def format_rupees(value):

    if value >= 100000:
        return format_lakhs(value)

    if value >= 1000:
        return f"₹{value / 1000:.2f} K"

    return f"₹{value:,.2f}"


# ==================================================
# 9. DASHBOARD HEADER
# ==================================================

st.title("🍔 Restaurant Performance Dashboard")

st.write(
    "A simple overview of how your restaurants are performing."
)

st.info(
    f"Currently viewing: **{selected_outlet}**"
)

st.caption(
    "Revenue = money earned from sales. "
    "Purchase spend = money spent buying ingredients. "
    "Recorded wastage = estimated cost of logged food waste."
)

st.warning(
    "Demonstration project: All figures are generated "
    "synthetic data, not actual restaurant records."
)


# ==================================================
# 10. KPI CARDS
# ==================================================

st.subheader("📊 Business at a Glance")

c1, c2, c3, c4 = st.columns(4)

c1.metric(
    "Total Revenue",
    format_lakhs(total_revenue),
    help="Total money earned from menu item sales."
)

c2.metric(
    "Items Sold",
    f"{total_items:,.0f}",
    help="Total quantity of menu items sold."
)

c3.metric(
    "Ingredient Purchases",
    format_lakhs(purchase_spend),
    help="Total recorded cost of ingredient purchases."
)

c4.metric(
    "Recorded Food Wastage",
    format_rupees(wastage_cost),
    help="Estimated cost of recorded wastage."
)

st.caption(
    f"Inventory differences requiring attention: {variance_alerts}"
)


# ==================================================
# 11. TABS
# ==================================================

overview_tab, cost_tab, inventory_tab, ai_tab = st.tabs(
    [
        "🏠 Overview",
        "💰 Cost & Wastage",
        "📦 Inventory",
        "🤖 AI Assistant"
    ]
)


# ==================================================
# 12. OVERVIEW TAB
# ==================================================

with overview_tab:

    st.subheader("Sales Performance")

    st.write(
        "Track how much money your restaurants earn each day."
    )

    daily_sales = filtered_sales.groupby("date").agg(
        revenue=("revenue", "sum")
    ).reset_index()

    fig_sales = px.line(
        daily_sales,
        x="date",
        y="revenue",
        markers=True,
        title="Daily Revenue",
        labels={
            "date": "Date",
            "revenue": "Sales Revenue (₹)"
        },
        color_discrete_sequence=["#16A36A"]
    )

    fig_sales.update_layout(
        plot_bgcolor="white",
        paper_bgcolor="white",
        hovermode="x unified"
    )

    st.plotly_chart(
        fig_sales,
        use_container_width=True
    )

    st.divider()

    st.subheader("Outlet Performance")

    outlet_sales = filtered_sales.groupby(
        "outlet_id"
    ).agg(
        revenue=("revenue", "sum"),
        items_sold=("quantity_sold", "sum")
    ).reset_index()

    outlet_sales = outlet_sales.merge(
        outlets[["outlet_id", "outlet_name", "city"]],
        on="outlet_id",
        how="left"
    )

    outlet_sales = outlet_sales.sort_values(
        "revenue",
        ascending=False
    )

    fig_outlets = px.bar(
        outlet_sales,
        x="outlet_name",
        y="revenue",
        color="revenue",
        color_continuous_scale="Teal",
        text_auto=",.0f",
        title="Revenue by Restaurant",
        labels={
            "outlet_name": "Restaurant",
            "revenue": "Revenue (₹)"
        }
    )

    fig_outlets.update_layout(
        showlegend=False,
        plot_bgcolor="white",
        paper_bgcolor="white"
    )

    st.plotly_chart(
        fig_outlets,
        use_container_width=True
    )

    st.dataframe(
        outlet_sales[
            ["outlet_name", "city", "items_sold", "revenue"]
        ].rename(
            columns={
                "outlet_name": "Restaurant",
                "city": "City",
                "items_sold": "Items sold",
                "revenue": "Revenue (₹)"
            }
        ),
        use_container_width=True,
        hide_index=True
    )


# ==================================================
# 13. COST AND WASTAGE TAB
# ==================================================

with cost_tab:

    st.subheader("Ingredient Purchase Spending")

    st.write(
        "Understand how much money each restaurant spends "
        "on purchasing ingredients."
    )

    purchase_by_outlet = filtered_purchases.groupby(
        "outlet_id"
    )["total_cost"].sum().reset_index()

    purchase_by_outlet = purchase_by_outlet.merge(
        outlets[["outlet_id", "outlet_name"]],
        on="outlet_id",
        how="left"
    )

    fig_purchase = px.bar(
        purchase_by_outlet,
        x="outlet_name",
        y="total_cost",
        color="total_cost",
        color_continuous_scale="Blues",
        title="Ingredient Purchase Spending",
        labels={
            "outlet_name": "Restaurant",
            "total_cost": "Purchase Spending (₹)"
        },
        text_auto=",.0f"
    )

    st.plotly_chart(
        fig_purchase,
        use_container_width=True
    )

    st.divider()

    st.subheader("Food Wastage")

    st.write(
        "Recorded wastage is food or ingredients entered "
        "as wasted in the restaurant records."
    )

    col1, col2 = st.columns(2)

    with col1:

        fig_waste = px.bar(
            filtered_wastage,
            x="outlet_name",
            y="estimated_wastage_cost",
            title="Wastage Cost by Restaurant",
            color="estimated_wastage_cost",
            color_continuous_scale="Oranges",
            labels={
                "outlet_name": "Restaurant",
                "estimated_wastage_cost": "Wastage Cost (₹)"
            },
            text_auto=",.0f"
        )

        st.plotly_chart(
            fig_waste,
            use_container_width=True
        )

    with col2:

        st.write("Most Expensive Wasted Ingredients")

        # Current ingredient ranking is chain-wide.
        top_ingredients = ingredient_wastage.head(10).copy()

        fig_ingredients = px.bar(
            top_ingredients.sort_values(
                "estimated_wastage_cost"
            ),
            x="estimated_wastage_cost",
            y="ingredient_name",
            orientation="h",
            title="Top 10 Ingredients by Wastage Cost",
            color="estimated_wastage_cost",
            color_continuous_scale="Oranges",
            labels={
                "ingredient_name": "Ingredient",
                "estimated_wastage_cost": "Wastage Cost (₹)"
            },
            text_auto=",.0f"
        )

        st.plotly_chart(
            fig_ingredients,
            use_container_width=True
        )

    st.caption(
        "The ingredient ranking currently covers all five outlets, "
        "even when one outlet is selected."
    )

    st.divider()

    st.subheader("Manager's Attention")

    if not filtered_wastage.empty:

        highest_waste = filtered_wastage.loc[
            filtered_wastage["estimated_wastage_cost"].idxmax()
        ]

        st.warning(
            f"Highest wastage cost in this selection: "
            f"{highest_waste['outlet_name']} — "
            f"₹{highest_waste['estimated_wastage_cost']:,.2f}. "
            "Managers should review recorded wastage entries "
            "and investigate the ingredients contributing to the cost."
        )


# ==================================================
# 14. INVENTORY TAB
# ==================================================

with inventory_tab:

    st.subheader("Stock Usage and Inventory Check")

    st.write(
        "This section compares how much of each ingredient "
        "the recipes say should be used against how much "
        "the inventory records show was consumed."
    )

    st.info(
        "Expected consumption = quantity required by recipes "
        "multiplied by items sold."
    )

    st.info(
        "Operational consumption = stock depletion after "
        "subtracting recorded wastage."
    )

    inventory_display = filtered_inventory[
        [
            "outlet_name",
            "ingredient_name",
            "unit",
            "total_expected",
            "estimated_operational_consumption",
            "variance_quantity",
            "variance_percentage"
        ]
    ].copy()

    inventory_display = inventory_display.rename(
        columns={
            "outlet_name": "Restaurant",
            "ingredient_name": "Ingredient",
            "unit": "Unit",
            "total_expected": "Expected Usage",
            "estimated_operational_consumption": "Recorded Usage",
            "variance_quantity": "Difference",
            "variance_percentage": "Difference (%)"
        }
    )

    st.dataframe(
        inventory_display,
        use_container_width=True,
        hide_index=True
    )

    st.divider()

    if variance_alerts == 0:

        st.success(
            "No significant inventory differences were detected "
            "in this synthetic dataset."
        )

    else:

        st.warning(
            f"{variance_alerts} ingredient records have "
            "a significant inventory difference. "
            "These should be investigated."
        )

    st.caption(
        "A positive or negative difference is not automatically "
        "proof of theft or unexplained wastage. It requires investigation."
    )


# ==================================================
# 15. AI ASSISTANT TAB
# ==================================================

with ai_tab:

    st.subheader("🤖 Ask SmartCost AI")

    st.write(
        "Your AI assistant can analyze sales, purchases, "
        "food wastage and inventory records."
    )

    st.caption(
        "Examples: Which outlet has the highest wastage? "
        "How much did Delhi spend on purchases? "
        "Which ingredients need attention?"
    )

    if "chat_messages" not in st.session_state:
        st.session_state.chat_messages = []

    for message in st.session_state.chat_messages:

        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    question = st.chat_input(
        "Ask a question about your restaurant data..."
    )

    if question:

        st.session_state.chat_messages.append(
            {
                "role": "user",
                "content": question
            }
        )

        with st.chat_message("user"):
            st.markdown(question)

        with st.chat_message("assistant"):

            with st.spinner("Analyzing restaurant data..."):

                try:

                    agent = get_smartcost_agent()

                    chat_question = f"""
                    The currently selected dashboard outlet is:
                    {selected_outlet}.

                    Use this selection as context when the user asks
                    about the selected outlet.

                    If the user explicitly asks about all outlets
                    or another outlet, follow that request.

                    User question: {question}
                    """

                    response = agent.invoke(
                        {
                            "messages": [
                                {
                                    "role": "user",
                                    "content": chat_question
                                }
                            ]
                        }
                    )

                    answer = response["messages"][-1].content

                    st.markdown(answer)

                    st.session_state.chat_messages.append(
                        {
                            "role": "assistant",
                            "content": answer
                        }
                    )

                except Exception as error:

                    st.error(
                        f"AI assistant error: {error}"
                    )

    if st.button("Clear Chat"):

        st.session_state.chat_messages = []
        st.rerun()


# ==================================================
# 16. FOOTER
# ==================================================

st.divider()

st.caption(
    "SmartCost AI | Restaurant Intelligence Platform | "
    "Built using Python, Streamlit, Pandas, Plotly, "
    "LangChain and Groq."
)

