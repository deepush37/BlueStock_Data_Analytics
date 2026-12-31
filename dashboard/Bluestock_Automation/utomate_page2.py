
from pathlib import Path
from datetime import datetime
import json
import shutil
import uuid

ROOT = Path(__file__).resolve().parent
REPORT = ROOT / "bluestock_mf_dashboard.Report"
PAGES = REPORT / "definition" / "pages"

PAGE_ID = "6537e5898e8d4765bb30"
PAGE = PAGES / PAGE_ID
VISUALS = PAGE / "visuals"

if not PAGE.exists():
    raise FileNotFoundError(f"Page not found: {PAGE}")

if not (PAGE / "page.json").exists():
    raise FileNotFoundError("Page 2 page.json is missing.")

# Create a backup before any modification
backup = ROOT / (
    "Backup_Page2_" + datetime.now().strftime("%Y%m%d_%H%M%S")
)
shutil.copytree(REPORT, backup)
print("Backup created:", backup)

# Inspect existing visual folders
VISUALS.mkdir(exist_ok=True)

existing = list(VISUALS.glob("*/visual.json"))

if existing:
    print("Page 2 already contains visuals:")
    for item in existing:
        print(" -", item.parent.name)
    print("No changes made. Stopping safely.")
    raise SystemExit(0)

# Record the fields required for Page 2.
# This manifest is safe to create without guessing Power BI visual schemas.
manifest = {
    "page": "Fund Performance",
    "page_id": PAGE_ID,
    "canvas": {"width": 1920, "height": 1080},
    "visuals": [
        {
            "name": "Fund Risk vs Return",
            "type": "scatterChart",
            "table": "scheme_performance",
            "fields": {
                "x": "return_3yr_pct",
                "y": "std_dev_ann_pct",
                "size": "aum_crore",
                "legend": "category",
                "details": "scheme_name"
            }
        },
        {
            "name": "Fund Performance Scorecard",
            "type": "table",
            "table": "scheme_performance",
            "fields": [
                "scheme_name",
                "fund_house",
                "category",
                "return_1yr_pct",
                "return_3yr_pct",
                "return_5yr_pct",
                "sharpe_ratio",
                "std_dev_ann_pct",
                "aum_crore"
            ]
        },
        {
            "name": "NAV Trend",
            "type": "lineChart",
            "table": "nav_history",
            "fields": {
                "x": "date",
                "y": "nav",
                "legend": "scheme_name"
            }
        },
        {
            "name": "Fund House Filter",
            "type": "slicer",
            "table": "fund_master",
            "field": "fund_house"
        },
        {
            "name": "Category Filter",
            "type": "slicer",
            "table": "fund_master",
            "field": "category"
        },
        {
            "name": "Plan Filter",
            "type": "slicer",
            "table": "fund_master",
            "field": "plan"
        }
    ]
}

manifest_path = PAGE / "page2_visual_manifest.json"
manifest_path.write_text(
    json.dumps(manifest, indent=2),
    encoding="utf-8"
)

print("\nPage 2 visual specification created.")
print("File:", manifest_path)
print("No existing report visuals were changed.")
