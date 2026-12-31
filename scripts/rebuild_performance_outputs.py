
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats

PROJECT = Path(r"D:\BlueStock_Data_Analytics")
DATA = PROJECT / "data" / "processed"
REPORTS = PROJECT / "reports"
REPORTS.mkdir(exist_ok=True)

print("=" * 65)
print("BLUESTOCK PERFORMANCE OUTPUT REBUILD")
print("=" * 65)

# --------------------------------------------------
# 1. LOAD AND CLEAN DATA
# --------------------------------------------------

nav = pd.read_csv(DATA / "nav_history.csv")
benchmark = pd.read_csv(DATA / "benchmark_indices.csv")
funds = pd.read_csv(DATA / "fund_master.csv")

nav["date"] = pd.to_datetime(nav["date"], errors="coerce")
nav["nav"] = pd.to_numeric(nav["nav"], errors="coerce")
nav["amfi_code"] = (
    nav["amfi_code"].astype(str).str.replace(r"\.0$", "", regex=True)
)

# Exclude invalid NAV records when the flag is present
if "invalid_nav" in nav.columns:
    invalid = nav["invalid_nav"].astype(str).str.lower().isin(
        ["true", "1", "yes"]
    )
    nav = nav[~invalid].copy()

nav = nav.dropna(subset=["amfi_code", "date", "nav"])
nav = nav[nav["nav"] > 0]
nav = nav.sort_values(["amfi_code", "date"])
nav = nav.drop_duplicates(["amfi_code", "date"], keep="last")

benchmark["date"] = pd.to_datetime(
    benchmark["date"], errors="coerce"
)
benchmark["close_value"] = pd.to_numeric(
    benchmark["close_value"], errors="coerce"
)

benchmark["_name"] = (
    benchmark["index_name"].astype(str)
    .str.upper().str.replace(r"[^A-Z0-9]", "", regex=True)
)

print("Clean NAV rows:", len(nav))
print("Schemes:", nav["amfi_code"].nunique())

# --------------------------------------------------
# 2. DAILY RETURNS
# --------------------------------------------------

nav["daily_return"] = (
    nav.groupby("amfi_code")["nav"].pct_change(fill_method=None)
)

nav.to_csv(REPORTS / "daily_returns.csv", index=False)

# --------------------------------------------------
# 3. PREPARE BENCHMARK RETURNS
# --------------------------------------------------

def get_benchmark(name):
    df = benchmark[benchmark["_name"] == name].copy()
    df = df.dropna(subset=["date", "close_value"])
    df = df[df["close_value"] > 0]
    df = df.sort_values("date")
    df = df.drop_duplicates("date", keep="last")
    df["benchmark_return"] = df["close_value"].pct_change(
        fill_method=None
    )
    return df[["date", "benchmark_return"]].dropna()

nifty50 = get_benchmark("NIFTY50")
nifty100 = get_benchmark("NIFTY100")

if nifty50.empty or nifty100.empty:
    raise ValueError("NIFTY50 or NIFTY100 benchmark data is missing.")

print("NIFTY50 return observations:", len(nifty50))
print("NIFTY100 return observations:", len(nifty100))

# --------------------------------------------------
# 4. CAGR
# --------------------------------------------------

def calculate_cagr(group, years):
    latest = group["date"].max()
    cutoff = latest - pd.DateOffset(years=years)

    period = group[group["date"] >= cutoff].sort_values("date")

    if len(period) < 2:
        return np.nan

    start_nav = period.iloc[0]["nav"]
    end_nav = period.iloc[-1]["nav"]

    actual_years = (
        period.iloc[-1]["date"] - period.iloc[0]["date"]
    ).days / 365.25

    if start_nav <= 0 or end_nav <= 0 or actual_years <= 0:
        return np.nan

    return ((end_nav / start_nav) ** (1 / actual_years) - 1) * 100

# --------------------------------------------------
# 5. PERFORMANCE METRICS
# --------------------------------------------------

RISK_FREE_RATE = 0.065
TRADING_DAYS = 252
daily_rf = (1 + RISK_FREE_RATE) ** (1 / TRADING_DAYS) - 1

benchmark_for_alpha = nifty100.rename(
    columns={"benchmark_return": "benchmark_return"}
)

alpha_beta_records = []
tracking_records = []
metric_records = []

for code, group in nav.groupby("amfi_code"):

    group = group.sort_values("date").copy()
    returns = group["daily_return"].dropna()

    # CAGR
    cagr_1 = calculate_cagr(group, 1)
    cagr_3 = calculate_cagr(group, 3)
    cagr_5 = calculate_cagr(group, 5)

    # Sharpe
    if len(returns) > 1 and returns.std(ddof=1) > 0:
        sharpe = (
            (returns.mean() - daily_rf) / returns.std(ddof=1)
        ) * np.sqrt(TRADING_DAYS)
    else:
        sharpe = np.nan

    # Sortino
    excess = returns - daily_rf
    downside = np.minimum(excess, 0)
    downside_deviation = np.sqrt(np.mean(downside ** 2))

    sortino = (
        excess.mean() / downside_deviation * np.sqrt(TRADING_DAYS)
        if downside_deviation > 0 else np.nan
    )

    # Maximum drawdown
    running_max = group["nav"].cummax()
    drawdown = group["nav"] / running_max - 1
    worst_idx = drawdown.idxmin()

    max_drawdown = drawdown.loc[worst_idx] * 100
    trough_date = group.loc[worst_idx, "date"]

    peak_candidates = group[
        (group["date"] <= trough_date) &
        (group["nav"] == running_max.loc[worst_idx])
    ]
    peak_date = (
        peak_candidates.iloc[-1]["date"]
        if not peak_candidates.empty else pd.NaT
    )

    # Historical daily VaR
    var_95 = -returns.quantile(0.05) * 100
    var_99 = -returns.quantile(0.01) * 100

    # Alpha and Beta against NIFTY100
    fund_returns = group[["date", "daily_return"]].rename(
        columns={"daily_return": "fund_return"}
    )

    merged = fund_returns.merge(
        benchmark_for_alpha, on="date", how="inner"
    ).dropna()

    if len(merged) >= 30:
        regression = stats.linregress(
            merged["benchmark_return"], merged["fund_return"]
        )
        alpha = regression.intercept * TRADING_DAYS * 100
        beta = regression.slope
    else:
        alpha = np.nan
        beta = np.nan

    alpha_beta_records.append({
        "amfi_code": code,
        "alpha_annual": alpha,
        "beta": beta,
        "observations": len(merged)
    })

    metric_records.append({
        "amfi_code": code,
        "cagr_1yr": cagr_1,
        "cagr_3yr": cagr_3,
        "cagr_5yr": cagr_5,
        "sharpe_ratio": sharpe,
        "sortino_ratio": sortino,
        "max_drawdown_pct": max_drawdown,
        "peak_date": peak_date,
        "trough_date": trough_date,
        "var_95_pct": var_95,
        "var_99_pct": var_99,
        "daily_return_observations": len(returns)
    })

    # Tracking error against both benchmarks
    for bench_df, bench_name in [
        (nifty50, "Nifty 50"),
        (nifty100, "Nifty 100")
    ]:
        tracking = fund_returns.merge(
            bench_df, on="date", how="inner"
        ).dropna()

        if len(tracking) > 1:
            te = (
                tracking["fund_return"] -
                tracking["benchmark_return"]
            ).std(ddof=1) * np.sqrt(TRADING_DAYS) * 100
        else:
            te = np.nan

        tracking_records.append({
            "amfi_code": code,
            "benchmark": bench_name,
            "tracking_error_pct": te,
            "observations": len(tracking)
        })

# --------------------------------------------------
# 6. SAVE ALPHA/BETA AND TRACKING ERROR
# --------------------------------------------------

alpha_beta_df = pd.DataFrame(alpha_beta_records)
alpha_beta_df.to_csv(REPORTS / "alpha_beta.csv", index=False)

tracking_df = pd.DataFrame(tracking_records)
tracking_df.to_csv(REPORTS / "tracking_error.csv", index=False)

metrics = pd.DataFrame(metric_records)

# --------------------------------------------------
# 7. BUILD FUND SCORECARD
# --------------------------------------------------

funds["amfi_code"] = (
    funds["amfi_code"].astype(str).str.replace(r"\.0$", "", regex=True)
)

expense = funds[
    ["amfi_code", "expense_ratio_pct"]
].drop_duplicates("amfi_code")

scorecard = (
    metrics.merge(alpha_beta_df, on="amfi_code", how="left")
    .merge(expense, on="amfi_code", how="left")
)

def percentile_score(series, ascending=True):
    return series.rank(pct=True, ascending=ascending) * 100

scorecard["return_score"] = percentile_score(scorecard["cagr_3yr"])
scorecard["sharpe_score"] = percentile_score(scorecard["sharpe_ratio"])
scorecard["alpha_score"] = percentile_score(scorecard["alpha_annual"])
scorecard["expense_score"] = percentile_score(
    scorecard["expense_ratio_pct"], ascending=False
)
scorecard["drawdown_score"] = percentile_score(
    scorecard["max_drawdown_pct"]
)

score_columns = [
    "return_score", "sharpe_score", "alpha_score",
    "expense_score", "drawdown_score"
]

# Require all five components for a comparable composite score
scorecard["fund_score"] = (
    0.30 * scorecard["return_score"] +
    0.25 * scorecard["sharpe_score"] +
    0.20 * scorecard["alpha_score"] +
    0.15 * scorecard["expense_score"] +
    0.10 * scorecard["drawdown_score"]
).where(scorecard[score_columns].notna().all(axis=1))

scorecard["rank"] = scorecard["fund_score"].rank(
    ascending=False, method="min"
)

scorecard = scorecard.sort_values(
    "rank", na_position="last"
)

scorecard.to_csv(REPORTS / "fund_scorecard.csv", index=False)

# Separate VaR output
metrics[[
    "amfi_code", "var_95_pct", "var_99_pct",
    "daily_return_observations"
]].to_csv(REPORTS / "var_metrics.csv", index=False)

# --------------------------------------------------
# 8. FINAL SUMMARY
# --------------------------------------------------

print("\n" + "=" * 65)
print("PERFORMANCE OUTPUT REBUILD COMPLETED")
print("=" * 65)

print("Schemes:", scorecard["amfi_code"].nunique())
print("Valid Alpha values:", alpha_beta_df["alpha_annual"].notna().sum())
print("Valid Beta values:", alpha_beta_df["beta"].notna().sum())
print("Valid tracking error values:",
      tracking_df["tracking_error_pct"].notna().sum())
print("Valid fund scores:", scorecard["fund_score"].notna().sum())

print("\nTOP 5 FUNDS:")
print(
    scorecard[
        ["amfi_code", "cagr_3yr", "sharpe_ratio",
         "alpha_annual", "beta", "fund_score", "rank"]
    ].head(5).to_string(index=False)
)

print("\nGenerated files:")
for filename in [
    "daily_returns.csv",
    "alpha_beta.csv",
    "tracking_error.csv",
    "fund_scorecard.csv",
    "var_metrics.csv"
]:
    path = REPORTS / filename
    print(filename, ":", "FOUND" if path.exists() else "MISSING")