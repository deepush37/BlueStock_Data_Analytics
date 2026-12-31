
from pathlib import Path
import pandas as pd

DATA = Path(r"D:\BlueStock_Data_Analytics\data\processed")

for filename in [
    "category_inflows.csv",
    "monthly_sip_inflows.csv",
    "benchmark_indices.csv"
]:
    print("\n" + "=" * 55)
    print(filename)

    df = pd.read_csv(DATA / filename)

    print("Columns:", list(df.columns))
    print(df.head(3).to_string(index=False))

    if "index_name" in df.columns:
        print("\nIndex names:", df["index_name"].unique())

print("\nValidation completed.")
