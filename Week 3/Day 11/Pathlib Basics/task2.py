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
expensive_products = products_df[products_df["Price"] > 5000]

print("2. Products with Price > 5000:")
print(expensive_products)