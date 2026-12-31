
from pathlib import Path
import nbformat
from nbclient import NotebookClient

BASE = Path(__file__).resolve().parent.parent
NOTEBOOKS = BASE / "notebooks"
REPORTS = BASE / "reports"
NOTEBOOKS.mkdir(exist_ok=True)
REPORTS.mkdir(exist_ok=True)

nb = nbformat.v4.new_notebook()
cells = []

def markdown(source):
    cells.append(nbformat.v4.new_markdown_cell(source))

def code(source):
    cells.append(nbformat.v4.new_code_cell(source))

markdown("""
# Bluestock Mutual Fund – Advanced Analytics

## Objectives
1. Calculate historical Value at Risk (VaR).
2. Analyse investor cohorts and monthly retention.
3. Build a rule-based mutual fund recommender.

All analysis uses the supplied project datasets. Results are analytical
outputs, not personalized investment advice.
""")

code("""
from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

BASE = Path.cwd().parent
DATA = BASE / "data" / "processed"
REPORTS = BASE / "reports"
REPORTS.mkdir(exist_ok=True)

nav = pd.read_csv(DATA / "nav_history.csv")
transactions = pd.read_csv(DATA / "investor_transactions.csv")
funds = pd.read_csv(DATA / "fund_master.csv")
performance = pd.read_csv(DATA / "scheme_performance.csv")

print("NAV:", nav.shape)
print("Transactions:", transactions.shape)
print("Funds:", funds.shape)
print("Performance:", performance.shape)
""")

markdown("""
## 1. Historical Value at Risk

Historical VaR estimates the loss threshold based on observed daily returns.
A positive VaR value represents the estimated loss percentage.
""")

code("""
nav["date"] = pd.to_datetime(nav["date"], errors="coerce")
nav["nav"] = pd.to_numeric(nav["nav"], errors="coerce")

if "invalid_nav" in nav.columns:
    invalid = nav["invalid_nav"].astype(str).str.strip().str.lower()
    nav = nav[~invalid.isin(["true", "1", "yes"])]

nav = nav.dropna(subset=["amfi_code", "date", "nav"])
nav = nav[nav["nav"] > 0]
nav = nav.sort_values(["amfi_code", "date"])

nav["daily_return"] = nav.groupby("amfi_code")["nav"].pct_change()
returns = nav.dropna(subset=["daily_return"])

var_rows = []

for code, group in returns.groupby("amfi_code"):
    r = group["daily_return"]
    var_rows.append({
        "amfi_code": code,
        "observations": len(r),
        "VaR_95_pct": max(0, -r.quantile(0.05) * 100),
        "VaR_99_pct": max(0, -r.quantile(0.01) * 100)
    })

var_df = pd.DataFrame(var_rows)
var_df.to_csv(REPORTS / "advanced_var_analysis.csv", index=False)

print("Schemes analysed:", len(var_df))
print(var_df.describe().round(3))
""")

markdown("""
## 2. Investor Cohort Analysis

A cohort is a group of investors classified by the month of their first
recorded transaction. Retention measures whether members of that cohort
transacted again in later months.
""")

code("""
transactions["transaction_date"] = pd.to_datetime(
    transactions["transaction_date"], errors="coerce"
)
transactions = transactions.dropna(
    subset=["investor_id", "transaction_date"]
)

transactions["transaction_month"] = (
    transactions["transaction_date"].dt.to_period("M")
)

first_month = transactions.groupby("investor_id")[
    "transaction_month"
].min().rename("cohort_month")

cohort_data = transactions.join(
    first_month, on="investor_id"
)

cohort_data["cohort_index"] = (
    (cohort_data["transaction_month"].dt.year -
     cohort_data["cohort_month"].dt.year) * 12
    + cohort_data["transaction_month"].dt.month
    - cohort_data["cohort_month"].dt.month
)

cohort_counts = cohort_data.groupby(
    ["cohort_month", "cohort_index"]
)["investor_id"].nunique().unstack(fill_value=0)

cohort_sizes = cohort_counts.iloc[:, 0]
retention = cohort_counts.divide(cohort_sizes, axis=0) * 100

cohort_counts.to_csv(REPORTS / "investor_cohort_counts.csv")
retention.to_csv(REPORTS / "investor_cohort_retention.csv")

print("Unique investors:", transactions["investor_id"].nunique())
print("Cohorts:", len(cohort_counts))

plt.figure(figsize=(12, 6))
plt.imshow(retention, aspect="auto", interpolation="nearest")
plt.colorbar(label="Retention (%)")
plt.xlabel("Months Since First Transaction")
plt.ylabel("Investor Cohort")
plt.title("Investor Cohort Retention")
plt.tight_layout()
plt.savefig(REPORTS / "investor_cohort_retention.png", dpi=150)
plt.show()
""")

markdown("""
## 3. Rule-Based Fund Recommender

Funds are ranked using risk-profile compatibility, three-year returns,
Sharpe ratio and expense ratio. This is a project demonstration of
recommendation logic, not a guarantee of future performance.
""")

code("""
fund_data = funds.merge(
    performance,
    on="amfi_code",
    how="inner",
    suffixes=("_master", "_performance")
)

def get_column(df, candidates):
    for name in candidates:
        if name in df.columns:
            return name
    return None

risk_col = get_column(
    fund_data, ["risk_category", "risk_category_master"]
)
return_col = get_column(
    fund_data, ["return_3yr_pct"]
)
sharpe_col = get_column(
    fund_data, ["sharpe_ratio"]
)
expense_col = get_column(
    fund_data,
    ["expense_ratio_pct_performance", "expense_ratio_pct_master"]
)

required = [risk_col, return_col, sharpe_col, expense_col]
if any(col is None for col in required):
    raise ValueError(
        "Required recommender columns missing: "
        + str(fund_data.columns.tolist())
    )

for col in [return_col, sharpe_col, expense_col]:
    fund_data[col] = pd.to_numeric(
        fund_data[col], errors="coerce"
    )

fund_data = fund_data.dropna(
    subset=[return_col, sharpe_col, expense_col, risk_col]
)

# Normalize scores to a 0-100 scale.
def score(series, higher_is_better=True):
    minimum, maximum = series.min(), series.max()
    if maximum == minimum:
        return pd.Series(50.0, index=series.index)
    result = (series - minimum) / (maximum - minimum) * 100
    return result if higher_is_better else 100 - result

fund_data["return_score"] = score(fund_data[return_col])
fund_data["sharpe_score"] = score(fund_data[sharpe_col])
fund_data["expense_score"] = score(
    fund_data[expense_col], higher_is_better=False
)

fund_data["recommendation_score"] = (
    0.40 * fund_data["return_score"]
    + 0.35 * fund_data["sharpe_score"]
    + 0.25 * fund_data["expense_score"]
)

profiles = {
    "Conservative": ["low", "very low"],
    "Moderate": ["moderate", "moderately high"],
    "Aggressive": ["high", "very high"]
}

recommendations = []

for profile, accepted_risks in profiles.items():
    mask = fund_data[risk_col].astype(str).str.lower().apply(
        lambda value: any(risk in value for risk in accepted_risks)
    )

    selected = fund_data[mask].copy()
    selected = selected.sort_values(
        "recommendation_score", ascending=False
    ).head(5)

    for rank, (_, row) in enumerate(selected.iterrows(), start=1):
        recommendations.append({
            "risk_profile": profile,
            "rank": rank,
            "amfi_code": row["amfi_code"],
            "recommendation_score": row["recommendation_score"],
            "three_year_return_pct": row[return_col],
            "sharpe_ratio": row[sharpe_col],
            "expense_ratio_pct": row[expense_col],
            "risk_category": row[risk_col]
        })

recommendations_df = pd.DataFrame(recommendations)
recommendations_df.to_csv(
    REPORTS / "fund_recommendations.csv", index=False
)

print(recommendations_df.to_string(index=False))
""")

markdown("""
## 4. Summary and Limitations

- VaR is calculated using historical daily returns.
- Cohort retention is based on recorded transactions, not verified account activity.
- The recommender is a transparent rule-based scoring demonstration.
- The dataset contains 40 schemes and does not represent the entire mutual
  fund industry.
- Historical performance does not guarantee future returns.
""")

nb.cells = cells
nb.metadata = {
    "kernelspec": {
        "display_name": "Python 3",
        "language": "python",
        "name": "python3"
    }
}

output = NOTEBOOKS / "Advanced_Analytics.ipynb"
nbformat.write(nb, output)

print("Notebook created:", output)

client = NotebookClient(
    nb,
    timeout=300,
    kernel_name="python3",
    resources={"metadata": {"path": str(NOTEBOOKS)}}
)

executed = client.execute()
nbformat.write(executed, output)

print("ADVANCED ANALYTICS EXECUTION COMPLETED")
print("Notebook cells:", len(executed.cells))
print("Code cells:", sum(c.cell_type == "code" for c in executed.cells))
print("Notebook saved:", output)
