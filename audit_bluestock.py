
from pathlib import Path

ROOT = Path(r"D:\BlueStock_Data_Analytics")

expected = {
    "D1 - ETL Pipeline": [
        "scripts/etl_pipeline.py"
    ],
    "D2 - SQLite Database": [
        "data/db/bluestock_mf.db",
        "sql/schema.sql",
        "sql/queries.sql"
    ],
    "D3 - EDA Notebook": [
        "notebooks/03_eda_analysis.ipynb"
    ],
    "D4 - Performance Metrics": [
        "notebooks/04_performance_analytics.ipynb",
        "scripts/compute_metrics.py"
    ],
    "D6 - Advanced Analytics": [
        "notebooks/05_advanced_analytics.ipynb",
        "scripts/recommender.py"
    ],
    "D7 - Final Report": [
        "reports/Final_Report.pdf",
        "reports/Presentation.pptx"
    ]
}

print("=" * 65)
print("BLUESTOCK CAPSTONE - PROJECT AUDIT")
print("=" * 65)

for deliverable, files in expected.items():
    print(f"\n{deliverable}")

    for file in files:
        path = ROOT / file

        if path.exists():
            print(f"  [FOUND]   {file}")
        else:
            print(f"  [MISSING] {file}")

print("\n" + "=" * 65)
print("ADDITIONAL PROJECT FILES")
print("=" * 65)

for folder in ["data", "notebooks", "scripts", "sql", "reports"]:
    path = ROOT / folder

    if path.exists():
        print(f"\n{folder}/")
        for item in sorted(path.rglob("*")):
            if item.is_file():
                print("  ", item.relative_to(ROOT))

print("\nAUDIT COMPLETED")
