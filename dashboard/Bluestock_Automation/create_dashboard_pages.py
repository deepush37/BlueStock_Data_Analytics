
from pathlib import Path
from datetime import datetime
import json
import shutil
import uuid

ROOT = Path(__file__).resolve().parent
REPORT = ROOT / "bluestock_mf_dashboard.Report"
PAGES = REPORT / "definition" / "pages"
PAGES_JSON = PAGES / "pages.json"

if not PAGES_JSON.exists():
    raise FileNotFoundError("pages.json not found.")

# Create a complete report backup
backup = ROOT / (
    "Report_Backup_Pages_" +
    datetime.now().strftime("%Y%m%d_%H%M%S")
)

shutil.copytree(REPORT, backup)
print("Backup created:", backup)

# Read current page metadata
metadata = json.loads(
    PAGES_JSON.read_text(encoding="utf-8-sig")
)

existing_names = set(metadata.get("pageOrder", []))

new_pages = [
    "Fund Performance",
    "Investor Analytics",
    "SIP & Market Trends"
]

created = []

for display_name in new_pages:
    page_id = uuid.uuid4().hex[:20]

    if page_id in existing_names:
        raise RuntimeError("Duplicate page ID generated.")

    page_folder = PAGES / page_id
    visuals_folder = page_folder / "visuals"

    visuals_folder.mkdir(parents=True)

    page_definition = {
        "$schema": (
            "https://developer.microsoft.com/json-schemas/"
            "fabric/item/report/definition/page/2.2.0/schema.json"
        ),
        "name": page_id,
        "displayName": display_name,
        "displayOption": "FitToPage",
        "height": 1080,
        "width": 1920
    }

    (page_folder / "page.json").write_text(
        json.dumps(page_definition, indent=2) + "\n",
        encoding="utf-8"
    )

    metadata["pageOrder"].append(page_id)
    created.append((display_name, page_id))

# Keep the original Industry Overview as the active page
PAGES_JSON.write_text(
    json.dumps(metadata, indent=2) + "\n",
    encoding="utf-8"
)

print("\nNEW PAGES CREATED")

for name, page_id in created:
    print(f"{name}: {page_id}")

print("\nTotal pages:", len(metadata["pageOrder"]))
print("Original page preserved.")
print("Visuals will be added in the next step.")
