
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "Bluestock_Inspection_Report.txt"

lines = []

def add(text=""):
    lines.append(str(text))

add("BLUESTOCK POWER BI PROJECT INSPECTION")
add("=" * 55)
add(f"Project folder: {ROOT}")
add()

# Find project files
extensions = {".json", ".bim", ".pbip", ".tmdl"}

files = [
    p for p in ROOT.rglob("*")
    if p.is_file()
    and p.suffix.lower() in extensions
    and OUTPUT.name not in p.name
]

add("1. PROJECT FILES")
add("-" * 55)

for p in sorted(files):
    add(f"{p.relative_to(ROOT)} ({p.stat().st_size:,} bytes)")

add()
add("2. JSON / MODEL FILE DETAILS")
add("-" * 55)

for path in sorted(files):
    if path.suffix.lower() not in {".json", ".bim"}:
        continue

    add()
    add(f"FILE: {path.relative_to(ROOT)}")

    try:
        with path.open("r", encoding="utf-8-sig") as f:
            data = json.load(f)

        if isinstance(data, dict):
            add("Top-level keys: " + ", ".join(data.keys()))
        else:
            add(f"Root data type: {type(data).__name__}")

        # Find useful metadata without changing the source
        found = []

        def scan(obj, location="$"):
            if isinstance(obj, dict):
                for key, value in obj.items():
                    key_lower = key.lower()

                    if key_lower in {
                        "name", "displayname", "visualtype",
                        "entity", "tablename", "fromtable",
                        "totable", "expression", "measure",
                        "column", "type"
                    }:
                        if isinstance(value, (str, int, float)):
                            found.append(
                                f"{location}.{key}: {value}"
                            )

                    scan(value, location + "." + key)

            elif isinstance(obj, list):
                for i, value in enumerate(obj):
                    scan(value, f"{location}[{i}]")

        scan(data)

        for item in found[:100]:
            add("  " + str(item))

        if len(found) > 100:
            add(f"  ... and {len(found) - 100} more entries")

    except Exception as e:
        add(f"Could not parse this file: {e}")

add()
add("3. INSPECTION COMPLETE")
add("Original project files were not modified.")

OUTPUT.write_text("\n".join(lines), encoding="utf-8")

print("Inspection completed successfully!")
print(f"Report saved at: {OUTPUT}")
