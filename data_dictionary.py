
import pandas as pd
import os
import glob

folder = "data/processed"

output_file = "data_dictionary.md"

# Business definitions for known columns
definitions = {
    "amfi_code": "Unique identifier for a mutual fund scheme.",
    "scheme_name": "Name of the mutual fund scheme.",
    "fund_house": "Asset management company managing the fund.",
    "category": "Main category of the mutual fund.",
    "sub_category": "Specific classification of the fund.",
    "plan": "Mutual fund plan type.",
    "nav": "Net Asset Value per mutual fund unit.",
    "date": "Date associated with the record.",
    "transaction_type": "Type of investor transaction.",
    "amount": "Monetary value of the transaction.",
    "kyc_status": "Investor KYC verification status.",
    "expense_ratio_pct": "Fund expense ratio expressed as a percentage.",
    "risk_category": "Risk classification of the mutual fund.",
    "aum": "Assets Under Management.",
    "state": "State associated with the investor record."
}

with open(output_file, "w", encoding="utf-8") as f:

    f.write("# BlueStock Mutual Fund Data Dictionary\n\n")

    f.write("## Project: Data Analytics Internship\n\n")

    for file in glob.glob(folder + "/*.csv"):

        df = pd.read_csv(file)

        f.write(f"## Dataset: {os.path.basename(file)}\n\n")

        f.write("| Column | Data Type | Business Definition |\n")
        f.write("|---|---|---|\n")

        for col in df.columns:

            dtype = str(df[col].dtype)

            description = definitions.get(
                col.lower(),
                "Source dataset field; business definition "
                "to be confirmed."
            )

            f.write(
                f"| {col} | {dtype} | {description} |\n"
            )

        f.write("\n")

print("Data dictionary created successfully!")
