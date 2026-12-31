
from pathlib import Path
import nbformat as nbf

ROOT = Path(r"D:\BlueStock_Data_Analytics")
DATA = ROOT / "data" / "processed"
NOTEBOOKS = ROOT / "notebooks"
CHARTS = ROOT / "reports" / "eda_charts"

NOTEBOOKS.mkdir(parents=True, exist_ok=True)
CHARTS.mkdir(parents=True, exist_ok=True)

nb = nbf.v4.new_notebook()
cells = []

def markdown(text):
    cells.append(nbf.v4.new_markdown_cell(text))

def code(text):
    cells.append(nbf.v4.new_code_cell(text))

markdown("""
# Bluestock Mutual Fund — Exploratory Data Analysis (EDA)

## Project objective
Explore mutual fund industry, scheme performance, investor behaviour,
SIP trends, benchmark movements and portfolio allocation.

## Data scope
- 40 mutual fund schemes
- NAV and benchmark history through the available dataset
- Investor transaction records
- SIP and industry-level datasets

**Important:** The dataset contains a sample of 40 schemes, not the entire
mutual fund industry. Findings should be interpreted within this scope.
""")

markdown("## 1. Import libraries and configure folders")

code("""
from pathlib import Path
import warnings
warnings.filterwarnings("ignore")

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px

ROOT = Path(r"D:\\BlueStock_Data_Analytics")
DATA = ROOT / "data" / "processed"
CHARTS = ROOT / "reports" / "eda_charts"
CHARTS.mkdir(parents=True, exist_ok=True)

sns.set_theme(style="whitegrid")
plt.rcParams["figure.figsize"] = (12, 6)

print("Libraries loaded successfully.")
print("Processed data folder:", DATA)
""")

markdown("## 2. Load all available datasets")

code("""
files = {
    "nav": "nav_history.csv",
    "funds": "fund_master.csv",
    "aum": "aum_by_fund_house.csv",
    "sip": "monthly_sip_inflows.csv",
    "category": "category_inflows.csv",
    "folios": "industry_folio_count.csv",
    "transactions": "investor_transactions.csv",
    "holdings": "portfolio_holdings.csv",
    "benchmark": "benchmark_indices.csv",
    "performance": "scheme_performance.csv"
}

data = {}

for key, filename in files.items():
    path = DATA / filename
    if path.exists():
        data[key] = pd.read_csv(path)
        print(f"{filename}: {data[key].shape}")
    else:
        print(f"WARNING: Missing file - {filename}")

nav = data["nav"].copy()
nav["date"] = pd.to_datetime(nav["date"], errors="coerce")
nav["nav"] = pd.to_numeric(nav["nav"], errors="coerce")
nav = nav.dropna(subset=["date", "nav"])

transactions = data["transactions"].copy()
transactions["transaction_date"] = pd.to_datetime(
    transactions["transaction_date"], errors="coerce"
)
transactions["amount_inr"] = pd.to_numeric(
    transactions["amount_inr"], errors="coerce"
)

benchmark = data["benchmark"].copy()
benchmark["date"] = pd.to_datetime(benchmark["date"], errors="coerce")
benchmark["close_value"] = pd.to_numeric(
    benchmark["close_value"], errors="coerce"
)

print("\\nAll available datasets loaded.")
""")

markdown("## 3. Data quality overview")

code("""
quality = []

for key, df in data.items():
    quality.append({
        "dataset": key,
        "rows": len(df),
        "columns": len(df.columns),
        "duplicate_rows": int(df.duplicated().sum()),
        "missing_cells": int(df.isna().sum().sum())
    })

quality_df = pd.DataFrame(quality)
display(quality_df)

print("NAV invalid flag counts:")
if "invalid_nav" in nav.columns:
    print(nav["invalid_nav"].value_counts(dropna=False))
""")

markdown("""
## 4. NAV trend analysis

This section examines NAV movements across the available mutual fund schemes.
It uses valid numerical NAV observations and plots selected schemes to keep
the chart readable.
""")

code("""
valid_nav = nav.copy()

if "invalid_nav" in valid_nav.columns:
    valid_nav = valid_nav[
        valid_nav["invalid_nav"].astype(str).str.lower().isin(
            ["0", "false", "no", "valid", "nan"]
        )
    ]

top_codes = (
    valid_nav.groupby("amfi_code")["date"]
    .count().nlargest(5).index
)

nav_sample = valid_nav[valid_nav["amfi_code"].isin(top_codes)]

plt.figure(figsize=(14, 6))
for code_value, group in nav_sample.groupby("amfi_code"):
    group = group.sort_values("date")
    plt.plot(group["date"], group["nav"], label=str(code_value))

plt.title("NAV Trends — Selected Mutual Fund Schemes")
plt.xlabel("Date")
plt.ylabel("NAV (₹)")
plt.legend(title="AMFI Code")
plt.tight_layout()
plt.savefig(CHARTS / "16_eda_nav_trends.png", dpi=150)
plt.show()
""")

markdown("## 5. AMC assets under management (AUM)")

code("""
aum = data["aum"].copy()
aum["reporting_date"] = pd.to_datetime(aum["reporting_date"], errors="coerce")

latest_aum_date = aum["reporting_date"].max()
latest_aum = aum[aum["reporting_date"] == latest_aum_date].copy()

aum_col = "aum_lakh_crore"

if aum_col in latest_aum.columns:
    latest_aum = latest_aum.sort_values(aum_col, ascending=False)

    plt.figure(figsize=(12, 6))
    sns.barplot(data=latest_aum, x=aum_col, y="fund_house")
    plt.title(f"AMC AUM as of {latest_aum_date.date()}")
    plt.xlabel("AUM (₹ lakh crore)")
    plt.ylabel("Fund House")
    plt.tight_layout()
    plt.savefig(CHARTS / "17_eda_latest_amc_aum.png", dpi=150)
    plt.show()

    display(latest_aum[["fund_house", aum_col]])
""")

markdown("## 6. SIP inflow and account trends")

code("""
sip = data["sip"].copy()
sip["month"] = pd.to_datetime(sip["month"], errors="coerce")
sip = sip.sort_values("month")

plt.figure(figsize=(13, 5))
plt.plot(sip["month"], sip["sip_inflow_crore"], marker="o")
plt.title("Monthly SIP Inflows")
plt.xlabel("Month")
plt.ylabel("SIP inflow (₹ crore)")
plt.tight_layout()
plt.savefig(CHARTS / "18_eda_sip_inflows.png", dpi=150)
plt.show()

if "active_sip_accounts_crore" in sip.columns:
    plt.figure(figsize=(13, 5))
    plt.plot(sip["month"], sip["active_sip_accounts_crore"], marker="o")
    plt.title("Active SIP Accounts")
    plt.xlabel("Month")
    plt.ylabel("Accounts (crore)")
    plt.tight_layout()
    plt.savefig(CHARTS / "19_eda_active_sip_accounts.png", dpi=150)
    plt.show()

display(sip.tail())
""")

markdown("## 7. Category-wise monthly inflows")

code("""
category = data["category"].copy()
category["net_inflow_crore"] = pd.to_numeric(
    category["net_inflow_crore"], errors="coerce"
)

category_pivot = category.pivot_table(
    index="category",
    columns="month",
    values="net_inflow_crore",
    aggfunc="sum"
)

plt.figure(figsize=(14, 6))
sns.heatmap(category_pivot, cmap="YlGnBu", annot=True, fmt=".0f")
plt.title("Category-wise Net Inflows (₹ crore)")
plt.xlabel("Month")
plt.ylabel("Category")
plt.tight_layout()
plt.savefig(CHARTS / "20_eda_category_inflow_heatmap.png", dpi=150)
plt.show()
""")

markdown("## 8. Investor demographic analysis")

code("""
investor = transactions.copy()

if "age_group" in investor.columns:
    age_counts = investor["age_group"].value_counts().sort_index()

    plt.figure(figsize=(10, 5))
    sns.barplot(x=age_counts.index.astype(str), y=age_counts.values)
    plt.title("Investor Transactions by Age Group")
    plt.xlabel("Age Group")
    plt.ylabel("Number of Transactions")
    plt.xticks(rotation=30)
    plt.tight_layout()
    plt.savefig(CHARTS / "21_eda_age_distribution.png", dpi=150)
    plt.show()

if "gender" in investor.columns:
    plt.figure(figsize=(7, 5))
    investor["gender"].value_counts().plot(
        kind="pie", autopct="%1.1f%%", ylabel=""
    )
    plt.title("Investor Transaction Distribution by Gender")
    plt.tight_layout()
    plt.savefig(CHARTS / "22_eda_gender_distribution.png", dpi=150)
    plt.show()

if "city_tier" in investor.columns:
    plt.figure(figsize=(8, 5))
    sns.countplot(data=investor, x="city_tier")
    plt.title("Transactions by City Tier")
    plt.xlabel("City Tier")
    plt.ylabel("Transaction Count")
    plt.tight_layout()
    plt.savefig(CHARTS / "23_eda_city_tier.png", dpi=150)
    plt.show()
""")

markdown("## 9. Transaction type and state analysis")

code("""
if "transaction_type" in transactions.columns:
    print("Transaction type counts:")
    display(transactions["transaction_type"].value_counts().to_frame("count"))

if "state" in transactions.columns:
    top_states = transactions["state"].value_counts().head(10)

    plt.figure(figsize=(11, 6))
    sns.barplot(x=top_states.values, y=top_states.index)
    plt.title("Top 10 States by Transaction Count")
    plt.xlabel("Number of Transactions")
    plt.ylabel("State")
    plt.tight_layout()
    plt.savefig(CHARTS / "24_eda_top_states.png", dpi=150)
    plt.show()
""")

markdown("## 10. Benchmark index analysis")

code("""
benchmark_summary = (
    benchmark.groupby("index_name")
    .agg(
        first_date=("date", "min"),
        last_date=("date", "max"),
        observations=("close_value", "count")
    )
    .reset_index()
)
display(benchmark_summary)

nifty = benchmark[benchmark["index_name"] == "NIFTY50"].copy()
nifty = nifty.sort_values("date")

if not nifty.empty:
    nifty["daily_return_pct"] = nifty["close_value"].pct_change() * 100

    plt.figure(figsize=(13, 5))
    plt.plot(nifty["date"], nifty["close_value"])
    plt.title("NIFTY 50 Index Trend")
    plt.xlabel("Date")
    plt.ylabel("Index closing value")
    plt.tight_layout()
    plt.savefig(CHARTS / "25_eda_nifty50_trend.png", dpi=150)
    plt.show()
""")

markdown("## 11. Scheme performance analysis")

code("""
performance = data["performance"].copy()

if "return_1yr_pct" in performance.columns:
    performance["return_1yr_pct"] = pd.to_numeric(
        performance["return_1yr_pct"], errors="coerce"
    )

    top_performers = performance.sort_values(
        "return_1yr_pct", ascending=False
    ).head(10)

    display(top_performers[
        ["scheme_name", "return_1yr_pct", "category"]
    ])

    plt.figure(figsize=(12, 6))
    sns.barplot(
        data=top_performers,
        x="return_1yr_pct",
        y="scheme_name"
    )
    plt.title("Top 10 Schemes by 1-Year Return")
    plt.xlabel("1-Year Return (%)")
    plt.ylabel("Scheme")
    plt.tight_layout()
    plt.savefig(CHARTS / "26_eda_top_scheme_returns.png", dpi=150)
    plt.show()
""")

markdown("## 12. Portfolio sector allocation")

code("""
holdings = data["holdings"].copy()
holdings["weight_pct"] = pd.to_numeric(
    holdings["weight_pct"], errors="coerce"
)

sector_summary = (
    holdings.groupby("sector")["weight_pct"]
    .sum()
    .sort_values(ascending=False)
    .head(10)
)

display(sector_summary.to_frame("combined_weight_pct"))

plt.figure(figsize=(11, 6))
sector_summary.sort_values().plot(kind="barh")
plt.title("Top 10 Sectors by Combined Portfolio Weight")
plt.xlabel("Combined weight (%)")
plt.ylabel("Sector")
plt.tight_layout()
plt.savefig(CHARTS / "27_eda_sector_allocation.png", dpi=150)
plt.show()
""")

markdown("## 13. Key business observations")

code("""
print("BLUESTOCK EDA — DATA-DRIVEN OBSERVATIONS")
print("=" * 55)

print("1. Dataset coverage:")
print(f"   Schemes in fund master: {len(data['funds'])}")
print(f"   NAV observations: {len(nav):,}")
print(f"   Investor transactions: {len(transactions):,}")

if not latest_aum.empty and aum_col in latest_aum.columns:
    print("\\n2. Latest AMC AUM:")
    print(f"   Reporting date: {latest_aum_date.date()}")
    print(f"   Total AUM: {latest_aum[aum_col].sum():.2f} lakh crore")
    print(f"   Leading AMC: {latest_aum.iloc[0]['fund_house']}")

if not sip.empty:
    latest_sip = sip.sort_values("month").iloc[-1]
    print("\\n3. Latest SIP observation:")
    print(f"   Month: {latest_sip['month']}")
    print(f"   SIP inflow: {latest_sip['sip_inflow_crore']:,.2f} crore")

if "age_group" in transactions.columns:
    print("\\n4. Most represented transaction age group:")
    print(transactions["age_group"].value_counts().idxmax())

if "transaction_type" in transactions.columns:
    print("\\n5. Most common transaction type:")
    print(transactions["transaction_type"].value_counts().idxmax())

print("\\nNote: These are descriptive observations, not investment advice.")
""")

markdown("""
## 14. Limitations and conclusion

### Data limitations
- The scheme dataset contains 40 schemes and is not a complete industry census.
- Category inflow data covers only the available reporting period.
- AMC AUM data has periodic snapshots rather than daily observations.
- NAV and benchmark dates may extend beyond the latest AUM reporting date.
- Transaction records represent the supplied sample and may not represent
  all Indian mutual fund investors.

### Conclusion
This EDA examines scheme NAV movements, AMC AUM, SIP trends, category inflows,
investor demographics, transaction patterns, benchmark movements and sector
allocation. The findings provide a foundation for performance analytics,
advanced analytics and the Power BI dashboard.
""")

nb["cells"] = cells
nb["metadata"] = {
    "kernelspec": {
        "display_name": "Python 3",
        "language": "python",
        "name": "python3"
    },
    "language_info": {"name": "python"}
}

output = NOTEBOOKS / "03_eda_analysis.ipynb"
nbf.write(nb, output)

print("EDA notebook created successfully:")
print(output)
print("Total cells:", len(cells))
