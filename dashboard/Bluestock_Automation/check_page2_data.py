
from pathlib import Path
import pandas as pd

DATA = Path(r"D:\BlueStock_Data_Analytics\data\processed")

files = {
    "scheme_performance": "scheme_performance.csv",
    "nav_history": "nav_history.csv",
    "fund_master": "fund_master.csv"
}

for table, filename in files.items():
    path = DATA / filename

    print("\n" + "=" * 55)
    print("TABLE:", table)

    if not path.exists():
        print("FILE NOT FOUND:", path)
        continue

    df = pd.read_csv(path, nrows=5)
    print("COLUMNS:")
    for col in df.columns:
        print(" -", col)

    print("SAMPLE ROWS:")
    print(df.head(2).to_string(index=False))

print("\nValidation completed.")
