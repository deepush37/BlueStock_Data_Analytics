
from pathlib import Path
import sqlite3
import pandas as pd

# --------------------------------------------------
# PATHS
# --------------------------------------------------
ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data" / "processed"
DB_DIR = ROOT / "data" / "db"
DB_PATH = DB_DIR / "bluestock_mf.db"
SCHEMA_PATH = ROOT / "sql" / "schema.sql"

DB_DIR.mkdir(parents=True, exist_ok=True)

CSV_FILES = [
    "aum_by_fund_house.csv",
    "benchmark_indices.csv",
    "category_inflows.csv",
    "fund_master.csv",
    "industry_folio_count.csv",
    "investor_transactions.csv",
    "monthly_sip_inflows.csv",
    "nav_history.csv",
    "portfolio_holdings.csv",
    "scheme_performance.csv"
]


def is_invalid(series):
    """Interpret common CSV boolean representations."""
    return (
        series.astype(str).str.strip().str.lower()
        .isin(["true", "1", "yes", "y"])
    )


def date_key(series):
    """Convert date or YYYY-MM values to YYYY-MM-DD."""
    values = series.astype(str).str.strip()
    values = values.where(
        ~values.str.match(r"^\d{4}-\d{2}$"),
        values + "-01"
    )
    return pd.to_datetime(values, errors="coerce").dt.strftime(
        "%Y-%m-%d"
    )


def load_database():
    print("=" * 65)
    print("BLUESTOCK MUTUAL FUND - SQLITE DATABASE")
    print("=" * 65)

    # Check source files
    missing = [f for f in CSV_FILES if not (DATA / f).exists()]
    if missing:
        raise FileNotFoundError(
            "Missing CSV files: " + ", ".join(missing)
        )

    # Read all cleaned CSVs
    frames = {}
    for filename in CSV_FILES:
        name = filename.replace(".csv", "")
        frames[name] = pd.read_csv(DATA / filename)
        print(f"Loaded {filename}: {len(frames[name]):,} rows")

    # Read SQL schema
    if not SCHEMA_PATH.exists():
        raise FileNotFoundError(SCHEMA_PATH)

    schema = SCHEMA_PATH.read_text(encoding="utf-8")

    # Rebuild database cleanly
    if DB_PATH.exists():
        DB_PATH.unlink()

    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("PRAGMA foreign_keys = ON")
        conn.executescript(schema)

        # --------------------------------------------------
        # DATE DIMENSION
        # --------------------------------------------------
        date_values = set()

        date_columns = {
            "aum_by_fund_house": "date",
            "benchmark_indices": "date",
            "category_inflows": "month",
            "industry_folio_count": "month",
            "investor_transactions": "transaction_date",
            "monthly_sip_inflows": "month",
            "nav_history": "date",
            "portfolio_holdings": "portfolio_date"
        }

        for table, column in date_columns.items():
            values = date_key(frames[table][column]).dropna()
            date_values.update(values.tolist())

        latest_nav_date = date_key(
            frames["nav_history"]["date"]
        ).dropna().max()

        # Performance is a snapshot without a source date.
        # Use the latest NAV date as its snapshot date.
        if pd.notna(latest_nav_date):
            date_values.add(latest_nav_date)

        dates = sorted(date_values)

        date_df = pd.DataFrame({"date_key": dates})
        parsed = pd.to_datetime(date_df["date_key"])

        date_df["year"] = parsed.dt.year
        date_df["month"] = parsed.dt.month
        date_df["day"] = parsed.dt.day
        date_df["quarter"] = parsed.dt.quarter

        date_df.to_sql(
            "dim_date", conn, if_exists="append", index=False
        )

        # --------------------------------------------------
        # FUND DIMENSION
        # --------------------------------------------------
        fund = frames["fund_master"].copy()

        fund_columns = [
            "amfi_code",
            "scheme_name",
            "fund_house",
            "category",
            "sub_category",
            "plan",
            "risk_category",
            "expense_ratio_pct"
        ]

        fund = fund[fund_columns].dropna(
            subset=["amfi_code"]
        )
        fund["amfi_code"] = fund["amfi_code"].astype(str)

        fund.to_sql(
            "dim_fund", conn, if_exists="append", index=False
        )

        # --------------------------------------------------
        # NAV FACT
        # --------------------------------------------------
        nav = frames["nav_history"].copy()

        if "invalid_nav" in nav.columns:
            nav = nav.loc[
                ~is_invalid(nav["invalid_nav"])
            ].copy()

        nav["amfi_code"] = nav["amfi_code"].astype(str)
        nav["date_key"] = date_key(nav["date"])
        nav = nav.dropna(
            subset=["amfi_code", "date_key", "nav"]
        )

        nav[["amfi_code", "date_key", "nav"]].to_sql(
            "fact_nav", conn, if_exists="append", index=False
        )

        # --------------------------------------------------
        # TRANSACTION FACT
        # --------------------------------------------------
        tx = frames["investor_transactions"].copy()

        for flag in [
            "invalid_transaction_type",
            "invalid_kyc"
        ]:
            if flag in tx.columns:
                tx = tx.loc[~is_invalid(tx[flag])].copy()

        tx["amfi_code"] = tx["amfi_code"].astype(str)
        tx["date_key"] = date_key(tx["transaction_date"])

        tx = tx.dropna(
            subset=[
                "amfi_code", "date_key",
                "transaction_type", "amount_inr"
            ]
        )

        tx = tx.rename(columns={"amount_inr": "amount"})

        tx_columns = [
            "amfi_code", "date_key", "transaction_type",
            "amount", "state", "kyc_status"
        ]

        tx[tx_columns].to_sql(
            "fact_transactions",
            conn,
            if_exists="append",
            index=False
        )

        # --------------------------------------------------
        # PERFORMANCE FACT
        # --------------------------------------------------
        perf = frames["scheme_performance"].copy()

        perf["amfi_code"] = perf["amfi_code"].astype(str)
        perf["date_key"] = latest_nav_date

        perf = perf.dropna(
            subset=["amfi_code", "return_1yr_pct"]
        )

        perf = perf.rename(
            columns={"return_1yr_pct": "return_value"}
        )

        perf_columns = [
            "amfi_code", "date_key",
            "return_value", "expense_ratio_pct"
        ]

        perf[perf_columns].to_sql(
            "fact_performance",
            conn,
            if_exists="append",
            index=False
        )

        # --------------------------------------------------
        # AUM FACT
        # --------------------------------------------------
        aum = frames["aum_by_fund_house"].copy()
        aum["date_key"] = date_key(aum["date"])

        aum = aum.dropna(
            subset=["fund_house", "date_key", "aum_lakh_crore"]
        )

        aum = aum.rename(
            columns={"aum_lakh_crore": "aum"}
        )

        aum[["fund_house", "date_key", "aum"]].to_sql(
            "fact_aum", conn, if_exists="append", index=False
        )

        # --------------------------------------------------
        # LOAD ALL ORIGINAL CLEANED DATASETS
        # Additional datasets are preserved as src_* tables.
        # --------------------------------------------------
        for name, df in frames.items():
            source_table = "src_" + name
            df.to_sql(
                source_table,
                conn,
                if_exists="replace",
                index=False
            )

        # --------------------------------------------------
        # VALIDATE FOREIGN KEYS
        # --------------------------------------------------
        fk_errors = conn.execute(
            "PRAGMA foreign_key_check"
        ).fetchall()

        if fk_errors:
            raise RuntimeError(
                f"Foreign key validation failed: {fk_errors[:5]}"
            )

        # --------------------------------------------------
        # PRINT TABLE COUNTS
        # --------------------------------------------------
        tables = conn.execute("""
            SELECT name
            FROM sqlite_master
            WHERE type='table'
            ORDER BY name
        """).fetchall()

        print("\nDATABASE TABLE VALIDATION")
        print("-" * 45)

        for (table,) in tables:
            count = conn.execute(
                f'SELECT COUNT(*) FROM "{table}"'
            ).fetchone()[0]

            print(f"{table:<35} {count:>10,}")

        print("\nAnalytical SQL query test:")

        result = conn.execute("""
            SELECT fund_house, SUM(aum) AS total_aum
            FROM fact_aum
            GROUP BY fund_house
            ORDER BY total_aum DESC
            LIMIT 5
        """).fetchall()

        for row in result:
            print(row)

    print("\n" + "=" * 65)
    print("DATABASE CREATED SUCCESSFULLY")
    print(f"Location: {DB_PATH}")
    print("=" * 65)


if __name__ == "__main__":
    try:
        load_database()
    except Exception as error:
        print("\nDATABASE CREATION FAILED")
        print(type(error).__name__, ":", error)
        raise
