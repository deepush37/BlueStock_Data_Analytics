
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parent
REPORT = ROOT / "bluestock_mf_dashboard.Report"
DEFINITION = REPORT / "definition"
PAGES = DEFINITION / "pages"

files = [
    DEFINITION / "report.json",
    PAGES / "pages.json",
    PAGES / "edf3c9d21c2e3c55caa8" / "page.json"
]

for file in files:
    print("\n" + "=" * 70)
    print("FILE:", file.name)
    print("=" * 70)

    if file.exists():
        try:
            data = json.loads(file.read_text(encoding="utf-8-sig"))
            print(json.dumps(data, indent=2, ensure_ascii=False))
        except Exception as error:
            print("Could not parse JSON:", error)
    else:
        print("FILE NOT FOUND")

print("\n" + "=" * 70)
print("EXISTING PAGE FOLDERS")
print("=" * 70)

for folder in PAGES.iterdir():
    if folder.is_dir():
        print(folder.name)

print("\nInspection complete. No files modified.")
