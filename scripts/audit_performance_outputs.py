
from pathlib import Path
import pandas as pd

BASE = Path(__file__).resolve().parent.parent
REPORTS = BASE / "reports"

files = [
    "daily_returns.csv",
    "alpha_beta.csv",
    "tracking_error.csv",
    "fund_scorecard.csv",
    "var_metrics.csv"
]

print("=" * 65)
print("BLUESTOCK PERFORMANCE OUTPUT AUDIT")
print("=" * 65)

for filename in files:
    path = REPORTS / filename

    print(f"\n{'=' * 60}")
    print(filename)
    print("=" * 60)

    if not path.exists():
        print("ERROR: File missing!")
        continue

    df = pd.read_csv(path)

    print("Rows:", len(df))
    print("Columns:", list(df.columns))
    print("Missing values:", int(df.isna().sum().sum()))

    numeric = df.select_dtypes(include="number")

    if not numeric.empty:
        print("\nNumeric summary:")
        print(numeric.describe().round(4).to_string())

# Specific Beta validation
alpha_path = REPORTS / "alpha_beta.csv"

if alpha_path.exists():
    alpha = pd.read_csv(alpha_path)

    if "beta" in alpha.columns:
        print("\n" + "=" * 60)
        print("BETA VALIDATION")
        print("=" * 60)

        print("Minimum Beta:", alpha["beta"].min())
        print("Maximum Beta:", alpha["beta"].max())
        print("Average Beta:", alpha["beta"].mean())
        print("Beta values between -0.1 and 0.1:",
              alpha["beta"].between(-0.1, 0.1).sum())

print("\n" + "=" * 65)
print("AUDIT COMPLETED")
print("=" * 65)
