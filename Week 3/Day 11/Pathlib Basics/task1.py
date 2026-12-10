from pathlib import Path
import pandas as pd

base_dir = Path(__file__).resolve().parent
products_csv = base_dir / "products.csv"

if not products_csv.exists():
    products_csv.write_text(
        "ID,Name,Price\n"
        "P01,Laptop,50000\n"
        "P02,Mouse,800\n"
        "P03,Keyboard,1500\n"
        "P04,Monitor,12000\n",
        encoding="utf-8"
    )

products_df = pd.read_csv(products_csv)

print("1. First 2 rows of products.csv:")
print(products_df.head(2))
print("\n   Shape of products DataFrame (rows, columns):", products_df.shape)