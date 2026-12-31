
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parent
PAGES = ROOT / "bluestock_mf_dashboard.Report" / "definition" / "pages"

output = []

def add(value=""):
    output.append(str(value))

for page_folder in PAGES.iterdir():
    if not page_folder.is_dir():
        continue

    add("\n" + "=" * 65)
    add(f"PAGE: {page_folder.name}")
    add("=" * 65)

    for visual_file in sorted(page_folder.glob("visuals/*/visual.json")):
        try:
            data = json.loads(visual_file.read_text(encoding="utf-8-sig"))
            visual = data.get("visual", {})

            add("\n" + "-" * 55)
            add(f"VISUAL ID: {visual_file.parent.name}")
            add(f"VISUAL TYPE: {visual.get('visualType', 'Unknown')}")

            query_state = visual.get("query", {}).get("queryState", {})
            add("\nFIELD CONFIGURATION:")
            add(json.dumps(query_state, indent=2, ensure_ascii=False))

            objects = visual.get("objects", {})
            add("\nFORMATTING OBJECTS:")
            add(json.dumps(objects, indent=2, ensure_ascii=False))

        except Exception as e:
            add(f"ERROR reading {visual_file}: {e}")

out = ROOT / "Bluestock_Page1_Visuals.txt"
out.write_text("\n".join(output), encoding="utf-8")

print("Visual inspection completed!")
print("Output:", out)
print("Lines:", len(output))
