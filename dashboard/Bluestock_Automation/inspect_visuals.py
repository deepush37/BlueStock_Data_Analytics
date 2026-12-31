
from pathlib import Path
import json
import pandas as pd

ROOT = Path(__file__).resolve().parent
REPORT = ROOT / "bluestock_mf_dashboard.Report"
PAGES = REPORT / "definition" / "pages"
DATA = Path(r"D:\BlueStock_Data_Analytics\data\processed")

print("=" * 60)
print("1. BENCHMARK DATA")
print("=" * 60)

df = pd.read_csv(DATA / "benchmark_indices.csv", nrows=5)
print("Columns:", list(df.columns))
print(df.to_string(index=False))

print("\n" + "=" * 60)
print("2. EXISTING PAGE 1 VISUAL TEMPLATES")
print("=" * 60)

page1 = PAGES / "edf3c9d21c2e3c55caa8" / "visuals"

for visual_file in sorted(page1.glob("*/visual.json")):
    print("\nVISUAL:", visual_file.parent.name)
    try:
        obj = json.loads(visual_file.read_text(encoding="utf-8-sig"))
        print(json.dumps(obj, indent=2))
    except Exception as e:
        print("ERROR:", e)

print("\nInspection completed.")
