
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parent
PAGES = ROOT / "bluestock_mf_dashboard.Report" / "definition" / "pages"

for page_folder in PAGES.iterdir():
    if not page_folder.is_dir():
        continue

    page_file = page_folder / "page.json"

    print("\n========== PAGE SETTINGS ==========")

    if page_file.exists():
        page = json.loads(page_file.read_text(encoding="utf-8-sig"))
        print(json.dumps(page, indent=2))

    print("\n========== VISUAL POSITIONS ==========")

    for visual_file in sorted(page_folder.glob("visuals/*/visual.json")):
        data = json.loads(visual_file.read_text(encoding="utf-8-sig"))

        visual = data.get("visual", {})
        position = data.get("position", {})

        print("\nVisual ID:", data.get("name", visual_file.parent.name))
        print("Type:", visual.get("visualType", "Unknown"))
        print("Position:", json.dumps(position))

print("\nLayout inspection completed. No files modified.")
