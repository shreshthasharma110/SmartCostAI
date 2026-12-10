# 🍔 SmartCost AI

### Restaurant Cost Intelligence & Business Analytics Platform

🚀 **Live Demo:** [Open SmartCost AI](https://smartcostai-pkv9tf9tmdg39u5etsiqtm.streamlit.app/)

SmartCost AI is a restaurant business intelligence platform and analytics dashboard that tracks sales revenue, ingredient purchase spending, food wastage, and inventory reconciliation across restaurant outlets using synthetic demonstration data.

## 📸 Dashboard Preview

### 1. Restaurant Performance Dashboard

![SmartCost AI Dashboard](<img width="1847" height="898" alt="image" src="https://github.com/user-attachments/assets/1842b692-8704-4410-95b0-c0aea0ba1030" />
)

The dashboard provides an overview of restaurant performance, including revenue, items sold, ingredient purchases, and recorded food wastage.

### 2. AI Business Intelligence Assistant

![SmartCost AI Assistant Demo](<img width="1917" height="877" alt="image" src="https://github.com/user-attachments/assets/25b14661-27a7-4c66-acd8-9d838f8d3b4c" />
)

Ask questions in natural language and get data-driven answers from the LangChain-powered AI assistant.

**Example query:**

> Which outlet generated the highest revenue?

The AI assistant uses structured data tools to retrieve the relevant restaurant information and present the result.

## ✨ Features

- **Interactive Streamlit Dashboard**: Offers a metric overview and dedicated tabs for sales trends, purchase spending, food wastage, and stock usage.
- **Cost & Wastage Analytics**: Computes outlet-specific weighted average ingredient costs, calculates estimated monetary loss from logged food waste, and highlights top wasted ingredients.
- **Inventory Reconciliation**: Compares recipe-driven expected consumption against operational stock depletion to calculate variance quantities and percentages.
- **AI Business Intelligence Assistant**: Integrates a LangChain agent using Groq (`openai/gpt-oss-20b`) to answer natural language queries about sales, purchases, wastage, and inventory metrics via tool execution.
- **Report Generation**: Aggregates datasets into summary CSV reports saved directly to the `reports/` folder.
- **Data Generator**: Includes scripts to generate 90 days of synthetic sales, expected consumption, wastage, purchases, and inventory snapshot data across 5 outlets.

## 🛠️ Tech Stack

- Python
- Streamlit
- Pandas
- NumPy
- Plotly
- LangChain
- Groq API
- Git and GitHub

## 📊 Dataset

The project uses 90 days of synthetic demonstration data representing a fictional QuickBite QSR restaurant chain.

- 5 restaurant outlets
- 5 cities: Delhi, Gurugram, Noida, Mumbai, and Chandigarh
- Sales, purchases, recipes, ingredients, wastage, and inventory records

*All figures are synthetic and do not represent actual restaurant records.*

## ⚙️ Requirements

- Python 3.11 or compatible version
- A Groq API key (for AI Assistant queries)

## 🚀 Installation

1. Clone the repository:

```bash
git clone https://github.com/shreshthasharma110/SmartCostAI.git
cd SmartCostAI
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

## 🔑 Configuration

To use the AI Assistant tab in the Streamlit app or run the LLM test script, configure your Groq API key.

Create a `.env` file in the project root directory:

```env
GROQ_API_KEY=your_groq_api_key_here
```

Alternatively, if deploying on Streamlit Cloud, set `GROQ_API_KEY` in Streamlit Secrets.

**Never commit your `.env` file or API keys to GitHub.**

## ▶️ Usage

### Run the Dashboard

```bash
streamlit run src/app.py
```

The application opens by default on port `8501`.

### Run Cost Analytics & Generate Reports

```bash
python src/cost_analytics.py
```

### Generate Synthetic Data

```bash
python src/generate_data.py
```

### Test AI Agent CLI

```bash
python src/test_llm.py
```

### Data Inspection Scripts

```bash
python src/check_data.py
python src/inspect_cost_data.py
python src/check_inventory_issue.py
python src/check_recipe_issue.py
```

## 📁 Project Structure

```text
SmartCostAI/
├── .devcontainer/
│   └── devcontainer.json
├── data/
│   ├── expected_consumption.csv
│   ├── ingredients.csv
│   ├── inventory.csv
│   ├── menu_items.csv
│   ├── outlets.csv
│   ├── purchases.csv
│   ├── recipes.csv
│   ├── sales.csv
│   └── wastage.csv
├── reports/
├── screenshots/
│   ├── dashboard.png
│   └── ai-assistant.png
├── requirements.txt
└── src/
    ├── app.py
    ├── check_data.py
    ├── check_inventory_issue.py
    ├── check_recipe_issue.py
    ├── cost_analytics.py
    ├── generate_data.py
    ├── inspect_cost_data.py
    ├── main.py
    └── test_llm.py
```

## ☁️ Deployment

Deployed using **Streamlit Community Cloud**.

🔗 **Live Application:** [SmartCost AI](https://smartcostai-pkv9tf9tmdg39u5etsiqtm.streamlit.app/)

## 👩‍💻 Author

**Shreshtha Sharma**

[GitHub](https://github.com/shreshthasharma110)
