
import pandas as pd
from pathlib import Path

# Find the data folder
project_folder = Path(__file__).resolve().parent.parent
data_folder = project_folder / "data"

# List of our dataset files
files = [
    "outlets.csv",
    "menu_items.csv",
    "ingredients.csv",
    "recipes.csv",
    "sales.csv",
    "purchases.csv",
    "inventory.csv",
    "wastage.csv"
]

# Read and display each dataset
for file in files:
    file_path = data_folder / file

    df = pd.read_csv(file_path)

    print("\n" + "=" * 40)
    print("FILE:", file)
    print("=" * 40)

    print("Rows and columns:", df.shape)
    print("\nFirst 5 records:")
    print(df.head())
