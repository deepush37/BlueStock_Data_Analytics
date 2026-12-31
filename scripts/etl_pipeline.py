
from pathlib import Path
from datetime import datetime
import logging
import pandas as pd
import json
import sys

# --------------------------------------------------
# PROJECT PATHS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
OUTPUT_DIR = BASE_DIR / "data" / "processed_etl"
LOG_DIR = BASE_DIR / "reports" / "logs"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
LOG_DIR.mkdir(parents=True, exist_ok=True)

log_file = LOG_DIR / "etl_pipeline.log"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[
        logging.FileHandler(log_file, encoding="utf-8"),
        logging.StreamHandler(sys.stdout)
    ],
    force=True
)

# --------------------------------------------------
# SOURCE DATASET DEFINITIONS
# --------------------------------------------------

DATASETS = {
    "fund_master": {
        "pattern": "*01_fund_master.csv",
        "required": ["amfi_code", "scheme_name", "fund_house"],
        "dates": ["launch_date"],
        "numeric": [
            "amfi_code", "expense_ratio_pct", "exit_load_pct",
            "min_sip_amount", "min_lumpsum_amount"
        ]
    },
    "nav_history": {
        "pattern": "*02_nav_history.csv",
        "required": ["amfi_code", "date", "nav"],
        "dates": ["date"],
        "numeric": ["amfi_code", "nav"]
    },
    "aum_by_fund_house": {
        "pattern": "*03_aum_by_fund_house.csv",
        "required": ["date", "fund_house", "aum_lakh_crore"],
        "dates": ["date"],
        "numeric": [
            "aum_lakh_crore", "aum_crore", "num_schemes"
        ]
    },
    "monthly_sip_inflows": {
        "pattern": "*04_monthly_sip_inflows.csv",
        "required": ["month", "sip_inflow_crore"],
        "dates": ["month"],
        "numeric": [
            "sip_inflow_crore", "active_sip_accounts_crore",
            "new_sip_accounts_lakh", "sip_aum_lakh_crore",
            "yoy_growth_pct"
        ]
    },
    "category_inflows": {
        "pattern": "*05_category_inflows.csv",
        "required": ["month", "category", "net_inflow_crore"],
        "dates": ["month"],
        "numeric": ["net_inflow_crore"]
    },
    "industry_folio_count": {
        "pattern": "*06_industry_folio_count.csv",
        "required": ["month", "total_folios_crore"],
        "dates": ["month"],
        "numeric": [
            "total_folios_crore", "equity_folios_crore",
            "debt_folios_crore", "hybrid_folios_crore",
            "others_folios_crore"
        ]
    },
    "scheme_performance": {
        "pattern": "*07_scheme_performance.csv",
        "required": ["amfi_code", "return_3yr_pct", "sharpe_ratio"],
        "dates": [],
        "numeric": [
            "amfi_code", "return_1yr_pct", "return_3yr_pct",
            "return_5yr_pct", "benchmark_3yr_pct", "alpha",
            "beta", "sharpe_ratio", "sortino_ratio",
            "std_dev_ann_pct", "max_drawdown_pct",
            "aum_crore", "expense_ratio_pct",
            "morningstar_rating"
        ]
    },
    "investor_transactions": {
        "pattern": "*08_investor_transactions.csv",
        "required": [
            "investor_id", "transaction_date",
            "amfi_code", "amount_inr"
        ],
        "dates": ["transaction_date"],
        "numeric": ["amfi_code", "amount_inr", "annual_income_lakh"]
    },
    "portfolio_holdings": {
        "pattern": "*09_portfolio_holdings.csv",
        "required": ["amfi_code", "sector", "weight_pct"],
        "dates": ["portfolio_date"],
        "numeric": [
            "amfi_code", "weight_pct", "market_value_cr",
            "current_price_inr"
        ]
    },
    "benchmark_indices": {
        "pattern": "*10_benchmark_indices.csv",
        "required": ["date", "index_name", "close_value"],
        "dates": ["date"],
        "numeric": ["close_value"]
    }
}

# --------------------------------------------------
# GENERAL CLEANING FUNCTION
# --------------------------------------------------

def clean_dataset(name, config):
    matches = list(RAW_DIR.glob(config["pattern"]))

    if len(matches) != 1:
        raise FileNotFoundError(
            f"{name}: expected one source file, found {len(matches)}"
        )

    source_file = matches[0]
    logging.info("Reading %s", source_file.name)

    df = pd.read_csv(source_file)
    df.columns = df.columns.str.strip()

    missing = [
        col for col in config["required"]
        if col not in df.columns
    ]

    if missing:
        raise ValueError(
            f"{name}: required columns missing: {missing}"
        )

    original_rows = len(df)

    # Clean text columns
    for col in df.select_dtypes(include=["object"]).columns:
        df[col] = df[col].map(
            lambda value: value.strip()
            if isinstance(value, str) else value
        )

    # Parse dates
    for col in config["dates"]:
        if col in df.columns:
            df[col] = pd.to_datetime(
                df[col],
                errors="coerce",
                dayfirst=False
            )

    # Convert numeric columns safely
    invalid_numeric = pd.Series(
        False, index=df.index
    )

    for col in config["numeric"]:
        if col in df.columns:
            original = df[col].copy()
            converted = pd.to_numeric(
                original, errors="coerce"
            )

            invalid_numeric |= (
                original.notna() & converted.isna()
            )
            df[col] = converted

    # Identify rows with missing required fields
    invalid_required = df[
        config["required"]
    ].isna().any(axis=1)

    df["etl_invalid_numeric"] = invalid_numeric
    df["etl_invalid_required"] = invalid_required

    rejected_mask = invalid_numeric | invalid_required

    rejected = df[rejected_mask].copy()
    clean = df[~rejected_mask].copy()

    # Remove duplicate rows
    clean = clean.drop_duplicates()

    # Save outputs
    clean_path = OUTPUT_DIR / f"{name}.csv"
    rejected_path = OUTPUT_DIR / f"{name}_rejected.csv"

    clean.to_csv(clean_path, index=False)
    rejected.to_csv(rejected_path, index=False)

    logging.info(
        "%s | source=%d | clean=%d | rejected=%d",
        name, original_rows, len(clean), len(rejected)
    )

    return {
        "dataset": name,
        "source_rows": original_rows,
        "clean_rows": len(clean),
        "rejected_rows": len(rejected),
        "duplicates_removed": (
            original_rows - len(rejected) - len(clean)
        ),
        "output": str(clean_path)
    }


# --------------------------------------------------
# INDIVIDUAL NAV FILE PROCESSING
# --------------------------------------------------

def process_individual_nav():
    files = sorted(RAW_DIR.glob("*_nav.csv"))

    if len(files) != 6:
        raise ValueError(
            f"Expected 6 individual NAV files, found {len(files)}"
        )

    frames = []

    for file in files:
        logging.info("Reading individual NAV: %s", file.name)

        df = pd.read_csv(file)
        df.columns = df.columns.str.strip()

        required = [
            "date", "nav", "scheme_code", "fund_name"
        ]

        if not all(col in df.columns for col in required):
            raise ValueError(
                f"Unexpected columns in {file.name}"
            )

        df["date"] = pd.to_datetime(
            df["date"],
            format="%d-%m-%Y",
            errors="coerce"
        )

        df["nav"] = pd.to_numeric(
            df["nav"], errors="coerce"
        )

        df["scheme_code"] = pd.to_numeric(
            df["scheme_code"], errors="coerce"
        )

        invalid = (
            df[required].isna().any(axis=1)
            | (df["nav"] <= 0)
        )

        rejected = df[invalid].copy()
        clean = df[~invalid].copy()

        clean["amfi_code"] = clean["scheme_code"].astype("int64")

        frames.append(clean[
            ["amfi_code", "date", "nav", "fund_name"]
        ])

        if not rejected.empty:
            rejected.to_csv(
                OUTPUT_DIR / f"{file.stem}_rejected.csv",
                index=False
            )

    combined = pd.concat(frames, ignore_index=True)

    combined = combined.drop_duplicates(
        subset=["amfi_code", "date"],
        keep="last"
    )

    combined.to_csv(
        OUTPUT_DIR / "individual_nav_combined.csv",
        index=False
    )

    logging.info(
        "Individual NAV combined rows: %d",
        len(combined)
    )

    return len(combined)


# --------------------------------------------------
# MAIN ETL EXECUTION
# --------------------------------------------------

def main():
    logging.info("=" * 55)
    logging.info("BLUESTOCK ETL PIPELINE STARTED")
    logging.info("=" * 55)

    results = []

    try:
        for name, config in DATASETS.items():
            results.append(
                clean_dataset(name, config)
            )

        individual_nav_rows = process_individual_nav()

        manifest = {
            "execution_time": datetime.now().isoformat(),
            "status": "SUCCESS",
            "datasets": results,
            "individual_nav_rows": individual_nav_rows
        }

        manifest_path = OUTPUT_DIR / "etl_manifest.json"

        with open(manifest_path, "w", encoding="utf-8") as file:
            json.dump(manifest, file, indent=4, default=str)

        logging.info("=" * 55)
        logging.info("ETL PIPELINE COMPLETED SUCCESSFULLY")
        logging.info("Output folder: %s", OUTPUT_DIR)
        logging.info("Manifest: %s", manifest_path)
        logging.info("=" * 55)

    except Exception:
        logging.exception("ETL PIPELINE FAILED")
        raise


if __name__ == "__main__":
    main()
