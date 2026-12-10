# SmartCost AI

SmartCost AI is a restaurant business intelligence platform and analytics dashboard that tracks sales revenue, ingredient purchase spending, food wastage, and inventory reconciliation across restaurant outlets using synthetic demonstration data.

## Features

- **Interactive Streamlit Dashboard**: Offers a metric overview and dedicated tabs for sales trends, purchase spending, food wastage, and stock usage.
- **Cost & Wastage Analytics**: Computes outlet-specific weighted average ingredient costs, calculates estimated monetary loss from logged food waste, and highlights top wasted ingredients.
- **Inventory Reconciliation**: Compares recipe-driven expected consumption against operational stock depletion to calculate variance quantities and percentages.
- **AI Business Intelligence Assistant**: Integrates a LangChain agent using Groq (`openai/gpt-oss-20b`) to answer natural language queries about sales, purchases, wastage, and inventory metrics via tool execution.
- **Report Generation**: Aggregates datasets into summary CSV reports saved directly to the `reports/` folder.
- **Data Generator**: Includes scripts to generate 90 days of synthetic sales, expected consumption, wastage, purchases, and inventory snapshot data across 5 outlets.

## Requirements

- Python 3.11 or compatible version
- A Groq API key (for AI Assistant queries)

## Installation

1. Clone the repository and navigate to the project directory.
2. Install the required dependencies using `pip`:

```bash
pip install -r requirements.txt
```

## Configuration

To use the AI Assistant tab in the Streamlit app or run the LLM test script, configure your Groq API key:

1. Create a `.env` file in the project root directory:

```env
GROQ_API_KEY=your_groq_api_key_here
```

Alternatively, if deploying on Streamlit Cloud, set `GROQ_API_KEY` in Streamlit Secrets.

## Usage

### Run the Dashboard

Launch the Streamlit web application:

```bash
streamlit run src/app.py
```

The application opens by default on port `8501`.

### Run Cost Analytics & Generate Reports

Execute the cost analytics pipeline to compute purchase summaries, wastage breakdowns, and inventory reconciliation summaries, saving the output to `reports/`:

```bash
python src/cost_analytics.py
```

### Generate Synthetic Data

Re-generate the 90-day synthetic benchmark datasets in the `data/` directory:

```bash
python src/generate_data.py
```

### Test AI Agent CLI

Run the LLM agent CLI script to execute tool-assisted data queries:

```bash
python src/test_llm.py
```

### Data Inspection Scripts

Inspect dataset structures or debug specific recipe and inventory issues:

```bash
python src/check_data.py
python src/inspect_cost_data.py
python src/check_inventory_issue.py
python src/check_recipe_issue.py
```

## Project Structure

```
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
│   ├── ingredient_wastage_summary.csv
│   ├── inventory_reconciliation.csv
│   ├── outlet_wastage_summary.csv
│   └── purchase_summary.csv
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