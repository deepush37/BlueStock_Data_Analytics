
from pathlib import Path
import pandas as pd

PROJECT = Path(r"D:\BlueStock_Data_Analytics")
DATA = PROJECT / "data" / "processed"

nav = pd.read_csv(DATA / "nav_history.csv")
benchmark = pd.read_csv(DATA / "benchmark_indices.csv")

print("=" * 65)
print("PERFORMANCE DATA DIAGNOSTIC")
print("=" * 65)

print("\n1. NAV DATA")
print("Rows:", len(nav))
print("Columns:", nav.columns.tolist())
print("Unique schemes:", nav["amfi_code"].nunique())

nav["date_parsed"] = pd.to_datetime(
    nav["date"], errors="coerce"
)

print("Date range:", nav["date_parsed"].min(),
      "to", nav["date_parsed"].max())
print("Invalid dates:", nav["date_parsed"].isna().sum())

print("\n2. BENCHMARK DATA")
print("Rows:", len(benchmark))
print("Index names:", benchmark["index_name"].unique())

benchmark["date_parsed"] = pd.to_datetime(
    benchmark["date"], errors="coerce"
)

print("Date range:", benchmark["date_parsed"].min(),
      "to", benchmark["date_parsed"].max())
print("Invalid dates:", benchmark["date_parsed"].isna().sum())

print("\n3. NIFTY100 MATCHING")
nifty = benchmark[
    benchmark["index_name"].astype(str)
    .str.upper().str.replace(r"[^A-Z0-9]", "", regex=True)
    == "NIFTY100"
].copy()

print("NIFTY100 rows:", len(nifty))

print("\n4. DATE OVERLAP")
nav_dates = set(nav["date_parsed"].dropna())
benchmark_dates = set(nifty["date_parsed"].dropna())

print("Unique NAV dates:", len(nav_dates))
print("Unique NIFTY100 dates:", len(benchmark_dates))
print("Matching dates:", len(nav_dates.intersection(benchmark_dates)))

print("\n5. SAMPLE DATES")
print("NAV:", sorted(nav_dates)[:10])
print("Benchmark:", sorted(benchmark_dates)[:10])

print("\n6. OUTPUT FILE ROW COUNTS")
for filename in [
    "alpha_beta.csv",
    "fund_scorecard.csv",
    "tracking_error.csv",
    "daily_returns.csv"
]:
    path = PROJECT / "reports" / filename
    if path.exists():
        df = pd.read_csv(path)
        print(filename, ":", len(df), "rows")

print("\nDIAGNOSTIC COMPLETED")
