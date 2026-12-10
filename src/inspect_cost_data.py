
from pathlib import Path
import pandas as pd

project_folder = Path(__file__).resolve().parent.parent
data_folder = project_folder / "data"

files = [
    "purchases.csv",
    "wastage.csv",
    "inventory.csv",
    "recipes.csv",
    "ingredients.csv"
]

for filename in files:
    print("\n" + "=" * 60)
    print("DATASET:", filename)
    print("=" * 60)

    df = pd.read_csv(data_folder / filename)

    print("\nColumns:")
    print(df.columns.tolist())

    print("\nFirst 3 rows:")
    print(df.head(3).to_string(index=False))

    print("\nDataset shape:")
    print(df.shape)
