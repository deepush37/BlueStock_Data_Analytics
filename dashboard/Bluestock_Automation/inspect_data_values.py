
from pathlib import Path
import csv

DATA = Path(r"D:\BlueStock_Data_Analytics\data\processed")

CHECKS = {
    "aum_by_fund_house.csv": ["date", "fund_house"],
    "benchmark_indices.csv": ["date", "index_name"],
    "category_inflows.csv": ["month", "category"],
    "fund_master.csv": ["category", "sub_category", "plan", "benchmark", "risk_category"],
    "industry_folio_count.csv": ["month"],
    "investor_transactions.csv": [
        "transaction_type", "state", "city_tier", "age_group", "kyc_status"
    ],
    "monthly_sip_inflows.csv": ["month"],
    "nav_history.csv": ["date"],
    "scheme_performance.csv": ["category", "plan", "risk_grade"]
}

output = []

def add(value=""):
    output.append(str(value))

for filename, columns in CHECKS.items():
    path = DATA / filename
    add("\n" + "=" * 60)
    add(filename)
    add("=" * 60)

    if not path.exists():
        add("FILE NOT FOUND")
        continue

    with open(path, "r", encoding="cp1252", newline="") as f:
        reader = csv.DictReader(f)
        rows = list(reader)

    add(f"Total rows: {len(rows)}")
    add(f"Columns: {reader.fieldnames}")

    for col in columns:
        if col not in (reader.fieldnames or []):
            add(f"\n{col}: COLUMN NOT FOUND")
            continue

        values = [r.get(col, "").strip() for r in rows]
        nonempty = [v for v in values if v]

        add(f"\n{col}")
        add(f"Unique values: {len(set(nonempty))}")
        add(f"Blank values: {len(values) - len(nonempty)}")

        if nonempty:
            unique = sorted(set(nonempty))
            add("Sample values: " + ", ".join(unique[:25]))

            if col in ["date", "month", "transaction_date"]:
                add(f"First value: {min(nonempty)}")
                add(f"Last value: {max(nonempty)}")

result = "\n".join(output)
out_file = Path(__file__).resolve().parent / "Bluestock_Data_Validation.txt"
out_file.write_text(result, encoding="utf-8")

print("Data validation completed!")
print("Output:", out_file)
print("Lines:", len(output))
