
import pandas as pd
import numpy as np
import glob
import os
import re

# -----------------------------------
# PROJECT FOLDERS
# -----------------------------------

RAW_FOLDER = "data/raw"
PROCESSED_FOLDER = "data/processed"
REPORT_FOLDER = "reports"

os.makedirs(PROCESSED_FOLDER, exist_ok=True)
os.makedirs(REPORT_FOLDER, exist_ok=True)

# -----------------------------------
# HELPER FUNCTIONS
# -----------------------------------

def find_column(df, candidates):
    """Find a column using possible column names."""
    normalized = {
        re.sub(r"[^a-z0-9]", "", str(col).lower()): col
        for col in df.columns
    }

    for candidate in candidates:
        key = re.sub(r"[^a-z0-9]", "", candidate.lower())
        if key in normalized:
            return normalized[key]

    return None


def clean_date_columns(df):
    """Convert columns containing date in their names."""
    for col in df.columns:
        if "date" in col.lower():
            df[col] = pd.to_datetime(
                df[col], errors="coerce"
            )
    return df


# -----------------------------------
# FIND ALL 10 ORIGINAL CSV FILES
# -----------------------------------

files = glob.glob(os.path.join(RAW_FOLDER, "*.csv"))

# Exclude NAV files fetched separately from the API
files = [
    f for f in files
    if not os.path.basename(f).lower().endswith("_nav.csv")
]

# Keep the 10 original internship datasets
files = [
    f for f in files
    if any(
        key in os.path.basename(f).lower()
        for key in [
            "fund_master",
            "nav_history",
            "investor_transactions",
            "portfolio_holdings",
            "benchmark_indices",
            "aum_by_fund_house",
            "monthly_sip_inflows",
            "category_inflows",
            "industry_folio_count",
            "scheme_performance"
        ]
    )
]

print("Original datasets found:", len(files))

if len(files) != 10:
    print("WARNING: Expected 10 original datasets.")

quality_report = []

# -----------------------------------
# PROCESS EACH DATASET
# -----------------------------------

for file in files:

    filename = os.path.basename(file)

    print("\nProcessing:", filename)

    df = pd.read_csv(file)

    original_rows = len(df)

    # Standardise column names
    df.columns = [
        str(col).strip().lower()
        for col in df.columns
    ]

    # Convert date columns
    df = clean_date_columns(df)

    # --------------------------------
    # NAV HISTORY CLEANING
    # --------------------------------

    if "nav_history" in filename.lower():

        code_col = find_column(
            df, ["amfi_code", "scheme_code", "scheme_code_id"]
        )

        date_col = find_column(
            df, ["date", "nav_date", "record_date"]
        )

        nav_col = find_column(
            df, ["nav", "net_asset_value"]
        )

        if not all([code_col, date_col, nav_col]):
            raise ValueError(
                f"Could not identify NAV columns in {filename}. "
                f"Available columns: {df.columns.tolist()}"
            )

        df[date_col] = pd.to_datetime(
            df[date_col], errors="coerce", dayfirst=True
        )

        df[nav_col] = pd.to_numeric(
            df[nav_col], errors="coerce"
        )

        df = df.sort_values([code_col, date_col])

        # Flag invalid NAV
        df["invalid_nav"] = (
            df[nav_col].notna() & (df[nav_col] <= 0)
        )

        # Replace invalid NAV with missing
        df.loc[df["invalid_nav"], nav_col] = np.nan

        # Forward-fill within each scheme
        df[nav_col] = df.groupby(code_col)[nav_col].ffill()

        # Remove duplicate scheme/date records
        df = df.drop_duplicates(
            subset=[code_col, date_col],
            keep="last"
        )

    # --------------------------------
    # INVESTOR TRANSACTION CLEANING
    # --------------------------------

    elif "investor_transactions" in filename.lower():

        type_col = find_column(
            df, ["transaction_type", "txn_type", "type"]
        )

        amount_col = find_column(
            df, ["amount", "transaction_amount", "txn_amount"]
        )

        date_col = find_column(
            df, ["transaction_date", "date", "txn_date"]
        )

        kyc_col = find_column(
            df, ["kyc_status", "kyc"]
        )

        if type_col:
            df[type_col] = (
                df[type_col].astype("string").str.strip().str.lower()
            )

            type_mapping = {
                "sip": "SIP",
                "lumpsum": "Lumpsum",
                "lump sum": "Lumpsum",
                "lump-sum": "Lumpsum",
                "redemption": "Redemption"
            }

            df[type_col] = df[type_col].map(
                lambda x: type_mapping.get(x, x)
                if pd.notna(x) else x
            )

            df["invalid_transaction_type"] = (
                ~df[type_col].isin(
                    ["SIP", "Lumpsum", "Redemption"]
                )
            )

        if amount_col:
            df[amount_col] = pd.to_numeric(
                df[amount_col], errors="coerce"
            )

            df["invalid_amount"] = (
                df[amount_col].isna() |
                (df[amount_col] <= 0)
            )

        if date_col:
            df[date_col] = pd.to_datetime(
                df[date_col], errors="coerce", dayfirst=True
            )

        if kyc_col:
            df[kyc_col] = (
                df[kyc_col].astype("string").str.strip().str.upper()
            )

            print("KYC values:", df[kyc_col].unique())

            # Review these values against the assignment's
            # allowed KYC statuses before changing them.
            df["invalid_kyc"] = df[kyc_col].isna()

        df = df.drop_duplicates()

    # --------------------------------
    # SCHEME PERFORMANCE CLEANING
    # --------------------------------

    elif "scheme_performance" in filename.lower():

        # Convert return-related columns to numeric
        for col in df.columns:

            if "return" in col.lower():
                df[col] = pd.to_numeric(
                    df[col], errors="coerce"
                )

                df[f"{col}_invalid"] = df[col].isna()

        expense_col = find_column(
            df, ["expense_ratio_pct", "expense_ratio"]
        )

        if expense_col:

            df[expense_col] = pd.to_numeric(
                df[expense_col], errors="coerce"
            )

            df["expense_ratio_anomaly"] = (
                (df[expense_col] < 0.1) |
                (df[expense_col] > 2.5)
            )

    # --------------------------------
    # OTHER DATASETS
    # --------------------------------

    else:
        df = df.drop_duplicates()

    # --------------------------------
    # SAVE CLEANED DATASET
    # --------------------------------

    # Standard output filenames
    name_match = re.search(
        r"(fund_master|nav_history|investor_transactions|"
        r"portfolio_holdings|benchmark_indices|"
        r"aum_by_fund_house|monthly_sip_inflows|"
        r"category_inflows|industry_folio_count|"
        r"scheme_performance)",
        filename.lower()
    )

    if name_match is None:
        continue

    output_name = name_match.group(1) + ".csv"

    output_path = os.path.join(
        PROCESSED_FOLDER, output_name
    )

    df.to_csv(output_path, index=False)

    # --------------------------------
    # RECORD QUALITY INFORMATION
    # --------------------------------

    quality_report.append({
        "dataset": output_name,
        "source_rows": original_rows,
        "cleaned_rows": len(df),
        "duplicates_removed": original_rows - len(df),
        "missing_values": int(df.isnull().sum().sum())
    })

    print("Saved:", output_path)
    print("Original rows:", original_rows)
    print("Cleaned rows:", len(df))


# -----------------------------------
# SAVE DATA QUALITY REPORT
# -----------------------------------

report_df = pd.DataFrame(quality_report)

report_df.to_csv(
    os.path.join(REPORT_FOLDER, "day2_data_quality.csv"),
    index=False
)

print("\n================================")
print("DATA CLEANING COMPLETED")
print("================================")

print(report_df.to_string(index=False))

