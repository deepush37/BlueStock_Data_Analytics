
from pathlib import Path
import sqlite3
import pandas as pd
import nbformat

BASE = Path(__file__).resolve().parent.parent
REPORTS = BASE / "reports"
SCRIPTS = BASE / "scripts"
NOTEBOOKS = BASE / "notebooks"
DB = BASE / "data" / "db" / "bluestock_mf.db"
SCREENSHOTS = BASE / "dashboard" / "screenshots"

print("=" * 70)
print("BLUESTOCK MUTUAL FUND CAPSTONE - FINAL PROJECT AUDIT")
print("=" * 70)

def check(label, condition, detail=""):
    status = "PASS" if condition else "CHECK"
    print(f"[{status}] {label} {detail}")

# D1 - ETL
etl_files = [
    p for p in SCRIPTS.rglob("*.py")
    if "etl" in p.name.lower() or "pipeline" in p.name.lower()
]
check("D1 - ETL script found", len(etl_files) > 0,
      str([p.name for p in etl_files]))

# D2 - SQLite
check("D2 - Database exists", DB.exists(), str(DB))

if DB.exists():
    try:
        con = sqlite3.connect(DB)
        integrity = con.execute("PRAGMA integrity_check").fetchone()[0]
        tables = con.execute(
            "SELECT name FROM sqlite_master WHERE type='table'"
        ).fetchall()
        fk = con.execute("PRAGMA foreign_key_check").fetchall()
        print("     Database integrity:", integrity)
        print("     Tables:", len(tables))
        print("     Foreign key errors:", len(fk))
        check("D2 - Database integrity", integrity == "ok")
        check("D2 - Foreign keys", len(fk) == 0)
        con.close()
    except Exception as e:
        check("D2 - Database inspection", False, str(e))

check("D2 - schema.sql",
      (BASE / "sql" / "schema.sql").exists())
check("D2 - queries.sql",
      (BASE / "sql" / "queries.sql").exists())

# D3, D4, D6 - Notebooks
for filename in [
    "03_eda_analysis.ipynb",
    "Performance_Analytics.ipynb",
    "Advanced_Analytics.ipynb"
]:
    path = NOTEBOOKS / filename
    if path.exists():
        try:
            nb = nbformat.read(path, as_version=4)
            code_cells = [c for c in nb.cells if c.cell_type == "code"]
            executed = sum(
                1 for c in code_cells
                if c.get("execution_count") is not None
            )
            check(filename, len(code_cells) > 0 and executed == len(code_cells),
                  f"({executed}/{len(code_cells)} code cells executed)")
        except Exception as e:
            check(filename, False, str(e))
    else:
        check(filename, False, "Not found")

# D4 - Performance CSVs
for filename in [
    "daily_returns.csv",
    "alpha_beta.csv",
    "tracking_error.csv",
    "fund_scorecard.csv",
    "var_metrics.csv"
]:
    path = REPORTS / filename
    if path.exists():
        df = pd.read_csv(path)
        check(filename, len(df) > 0 and not df.empty,
              f"({len(df)} rows)")
    else:
        check(filename, False, "Missing")

# D5 - Dashboard screenshots
images = [
    "Page1_industry_overview.png",
    "Page2_Fund_Performance.png",
    "Page3_Investor_Analytics.png",
    "Page4_SIP_Market_Trends.png"
]
found = sum((SCREENSHOTS / f).exists() for f in images)
check("D5 - Dashboard screenshots", found == 4,
      f"({found}/4 found)")

# D7 - Final deliverables
for filename in ["Final_Report.pdf", "Presentation.pptx"]:
    path = REPORTS / filename
    check(filename, path.exists() and path.stat().st_size > 10000)

print("\n" + "=" * 70)
print("FINAL AUDIT FINISHED")
print("CHECK items need review; PASS items are verified.")
print("=" * 70)
