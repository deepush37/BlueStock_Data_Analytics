
import pandas as pd
import os
import re
import json
from sqlalchemy import create_engine, text

# -----------------------------------
# DATABASE CONNECTION
# -----------------------------------

engine = create_engine("sqlite:///bluestock_mf.db")

# Enable foreign key validation
with engine.connect() as conn:
    conn.execute(text("PRAGMA foreign_keys=ON"))
    conn.commit()

# -----------------------------------
# EXECUTE SCHEMA
# -----------------------------------

with open("sql/schema.sql", "r", encoding="utf-8") as f:
    schema = f.read()

with engine.begin() as conn:
    for statement in schema.split(";"):
        if statement.strip():
            conn.exec_driver_sql(statement)

print("Six star-schema tables created.")

# -----------------------------------
# LOAD CLEANED CSV FILES
# -----------------------------------

folder = "data/processed"

tables = {}

for file in os.listdir(folder):

    if not file.endswith(".csv"):
        continue

    df = pd.read_csv(os.path.join(folder, file))

    table_name = "stg_" + file.replace(".csv", "")

    df.to_sql(
        table_name,
        engine,
        if_exists="replace",
        index=False
    )

    tables[file] = df

    print(
        f"Loaded {table_name}: {len(df)} records"
    )

# -----------------------------------
# HELPER FUNCTIONS
# -----------------------------------

def find_col(df, candidates):
    normalized = {
        re.sub(r"[^a-z0-9]", "", str(c).lower()): c
        for c in df.columns
    }

    for candidate in candidates:
        key = re.sub(r"[^a-z0-9]", "", candidate.lower())

        if key in normalized:
            return normalized[key]

    return None


def get_value(row, column):
    if column and pd.notna(row[column]):
        return row[column]
    return None


def insert_rows(table, records):
    if records:
        pd.DataFrame(records).to_sql(
            table,
            engine,
            if_exists="append",
            index=False
        )


# -----------------------------------
# LOAD FUND DIMENSION
# -----------------------------------

fund_file = "fund_master.csv"

if fund_file not in tables:
    raise FileNotFoundError(
        "Cleaned fund_master.csv not found."
    )

funds = tables[fund_file]

code_col = find_col(funds, ["amfi_code"])
name_col = find_col(funds, ["scheme_name"])
house_col = find_col(funds, ["fund_house"])
category_col = find_col(funds, ["category"])
sub_col = find_col(funds, ["sub_category"])
plan_col = find_col(funds, ["plan"])
risk_col = find_col(funds, ["risk_category"])
expense_col = find_col(funds, ["expense_ratio_pct"])

fund_records = []

for _, row in funds.iterrows():

    code = get_value(row, code_col)

    if code is None:
        continue

    fund_records.append({
        "amfi_code": str(code).replace(".0", ""),
        "scheme_name": get_value(row, name_col),
        "fund_house": get_value(row, house_col),
        "category": get_value(row, category_col),
        "sub_category": get_value(row, sub_col),
        "plan": get_value(row, plan_col),
        "risk_category": get_value(row, risk_col),
        "expense_ratio_pct": get_value(row, expense_col)
    })

insert_rows("dim_fund", fund_records)

# -----------------------------------
# COLLECT ALL AVAILABLE DATES
# -----------------------------------

date_records = {}

for filename, df in tables.items():

    for col in df.columns:

        if "date" not in col.lower():
            continue

        dates = pd.to_datetime(
            df[col], errors="coerce"
        ).dropna()

        for dt in dates:

            key = dt.strftime("%Y-%m-%d")

            date_records[key] = {
                "date_key": key,
                "year": dt.year,
                "month": dt.month,
                "day": dt.day,
                "quarter": dt.quarter
            }

insert_rows("dim_date", list(date_records.values()))

# -----------------------------------
# LOAD NAV FACT TABLE
# -----------------------------------

nav_file = "nav_history.csv"

if nav_file in tables:

    nav = tables[nav_file]

    code = find_col(nav, ["amfi_code", "scheme_code"])
    date = find_col(nav, ["date", "nav_date"])
    nav_col = find_col(nav, ["nav", "net_asset_value"])

    if not all([code, date, nav_col]):
        raise ValueError("NAV columns could not be identified.")

    records = []

    for _, row in nav.iterrows():

        dt = pd.to_datetime(row[date], errors="coerce")

        if pd.isna(dt):
            continue

        records.append({
            "amfi_code": str(row[code]).replace(".0", ""),
            "date_key": dt.strftime("%Y-%m-%d"),
            "nav": pd.to_numeric(
                row[nav_col], errors="coerce"
            )
        })

    insert_rows("fact_nav", records)

# -----------------------------------
# LOAD TRANSACTION FACT TABLE
# -----------------------------------

txn_file = "investor_transactions.csv"

if txn_file in tables:

    txn = tables[txn_file]

    code = find_col(txn, ["amfi_code", "scheme_code"])
    date = find_col(
        txn, ["transaction_date", "date", "txn_date"]
    )
    typ = find_col(
        txn, ["transaction_type", "txn_type", "type"]
    )
    amount = find_col(
        txn, ["amount", "transaction_amount"]
    )
    state = find_col(txn, ["state", "investor_state"])
    kyc = find_col(txn, ["kyc_status", "kyc"])

    records = []

    for _, row in txn.iterrows():

        dt = pd.to_datetime(
            row[date], errors="coerce"
        ) if date else pd.NaT

        if pd.isna(dt):
            date_key = None
        else:
            date_key = dt.strftime("%Y-%m-%d")

        records.append({
            "amfi_code": (
                str(row[code]).replace(".0", "")
                if code and pd.notna(row[code])
                else None
            ),
            "date_key": date_key,
            "transaction_type": get_value(row, typ),
            "amount": (
                pd.to_numeric(row[amount], errors="coerce")
                if amount else None
            ),
            "state": get_value(row, state),
            "kyc_status": get_value(row, kyc)
        })

    insert_rows("fact_transactions", records)

# -----------------------------------
# LOAD PERFORMANCE FACT TABLE
# -----------------------------------

perf_file = "scheme_performance.csv"

if perf_file in tables:

    perf = tables[perf_file]

    code = find_col(perf, ["amfi_code", "scheme_code"])
    date = find_col(perf, ["date", "performance_date"])
    expense = find_col(
        perf, ["expense_ratio_pct", "expense_ratio"]
    )

    return_cols = [
        c for c in perf.columns
        if "return" in c.lower()
    ]

    records = []

    for _, row in perf.iterrows():

        dt = pd.to_datetime(
            row[date], errors="coerce"
        ) if date else pd.NaT

        records.append({
            "amfi_code": (
                str(row[code]).replace(".0", "")
                if code and pd.notna(row[code])
                else None
            ),
            "date_key": (
                dt.strftime("%Y-%m-%d")
                if pd.notna(dt) else None
            ),
            "return_value": (
                pd.to_numeric(
                    row[return_cols[0]], errors="coerce"
                )
                if return_cols else None
            ),
            "expense_ratio_pct": (
                pd.to_numeric(row[expense], errors="coerce")
                if expense else None
            )
        })

    insert_rows("fact_performance", records)

# -----------------------------------
# LOAD AUM FACT TABLE
# -----------------------------------

aum_file = "aum_by_fund_house.csv"

if aum_file in tables:

    aum_df = tables[aum_file]

    house = find_col(aum_df, ["fund_house"])
    date = find_col(aum_df, ["date", "aum_date"])

    aum_col = find_col(
        aum_df, ["aum", "aum_crores", "total_aum", "aum_value"]
    )

    if aum_col:

        records = []

        for _, row in aum_df.iterrows():

            dt = pd.to_datetime(
                row[date], errors="coerce"
            ) if date else pd.NaT

            records.append({
                "fund_house": get_value(row, house),
                "date_key": (
                    dt.strftime("%Y-%m-%d")
                    if pd.notna(dt) else None
                ),
                "aum": pd.to_numeric(
                    row[aum_col], errors="coerce"
                )
            })

        insert_rows("fact_aum", records)

# -----------------------------------
# VERIFY DATABASE
# -----------------------------------

print("\nDATABASE ROW COUNT VERIFICATION")

with engine.connect() as conn:

    for filename, df in tables.items():

        table = "stg_" + filename.replace(".csv", "")

        count = conn.execute(
            text(f'SELECT COUNT(*) FROM "{table}"')
        ).scalar()

        print(
            filename,
            "| CSV:", len(df),
            "| Database:", count,
            "| Match:", len(df) == count
        )

    for table in [
        "dim_fund", "dim_date", "fact_nav",
        "fact_transactions", "fact_performance", "fact_aum"
    ]:
        count = conn.execute(
            text(f"SELECT COUNT(*) FROM {table}")
        ).scalar()

        print(f"{table}: {count} records")

print("\nDATABASE SETUP COMPLETED!")
print("Database: bluestock_mf.db")
