
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parent
PAGE = (
    ROOT
    / "bluestock_mf_dashboard.Report"
    / "definition"
    / "pages"
    / "edf3c9d21c2e3c55caa8"
)

VISUALS = PAGE / "visuals"

# Select existing visual templates
selected = {
    "57930902e70be4c57335",  # Bar chart
    "c00122be7e4ad6893030",  # Line chart
    "76cc4340ca6504860976",  # Slicer
    "fa3b3e850db1d16ce02e",  # KPI card
}

output = []

for visual_id in selected:
    file = VISUALS / visual_id / "visual.json"

    if not file.exists():
        output.append(f"NOT FOUND: {visual_id}")
        continue

    data = json.loads(file.read_text(encoding="utf-8-sig"))

    output.append("\n" + "=" * 70)
    output.append("VISUAL ID: " + visual_id)
    output.append("=" * 70)
    output.append(json.dumps(data, indent=2, ensure_ascii=False))

out = ROOT / "Bluestock_Visual_Templates.txt"
out.write_text("\n".join(output), encoding="utf-8")

print("Template inspection completed.")
print("Output:", out)
print("Characters:", out.stat().st_size)
