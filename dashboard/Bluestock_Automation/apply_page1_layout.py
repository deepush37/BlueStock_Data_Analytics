
from pathlib import Path
from datetime import datetime
import json
import shutil

ROOT = Path(__file__).resolve().parent
REPORT = ROOT / "bluestock_mf_dashboard.Report"
PAGE_ID = "edf3c9d21c2e3c55caa8"

PAGE = REPORT / "definition" / "pages" / PAGE_ID
VISUALS = PAGE / "visuals"

# Backup the complete report folder before making changes
backup_name = "Report_Backup_" + datetime.now().strftime("%Y%m%d_%H%M%S")
BACKUP = ROOT / backup_name

if not REPORT.exists() or not VISUALS.exists():
    raise FileNotFoundError("PBIP report folder or visuals folder not found.")

shutil.copytree(REPORT, BACKUP)
print("Backup created:", BACKUP)

# Layout coordinates for a 1920 x 1080 report page
layout = {
    # Header
    "69b8c6d9a070068b1eba": (40, 20, 1840, 70, 5000),

    # Four KPI cards
    "fa3b3e850db1d16ce02e": (40, 120, 430, 190, 1000),
    "ad5bea2b9ee0cb005958": (505, 120, 430, 190, 1100),
    "b97f11fa84792d70750e": (970, 120, 430, 190, 1200),
    "92f86c312026c8dc8a58": (1435, 120, 430, 190, 1300),

    # Main charts
    "c00122be7e4ad6893030": (330, 370, 750, 650, 3000),
    "57930902e70be4c57335": (1110, 370, 770, 650, 4000),

    # Fund house filter
    "76cc4340ca6504860976": (40, 370, 260, 650, 2000),
}

updated = 0

for visual_id, (x, y, width, height, z) in layout.items():
    visual_file = VISUALS / visual_id / "visual.json"

    if not visual_file.exists():
        raise FileNotFoundError(f"Visual not found: {visual_id}")

    data = json.loads(visual_file.read_text(encoding="utf-8-sig"))

    data["position"] = {
        "x": x,
        "y": y,
        "z": z,
        "height": height,
        "width": width,
        "tabOrder": z
    }

    visual_file.write_text(
        json.dumps(data, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8"
    )

    updated += 1
    print("Updated:", visual_id)

print("\nPage 1 layout update completed.")
print("Visuals updated:", updated)
print("Backup folder:", BACKUP)
print("Only visual positions and sizes were changed.")
