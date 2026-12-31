
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MODEL = ROOT / "bluestock_mf_dashboard.SemanticModel" / "definition"
OUTPUT = ROOT / "Bluestock_Model_Schema.txt"

files = sorted(MODEL.rglob("*.tmdl"))

with OUTPUT.open("w", encoding="utf-8") as out:
    out.write("BLUESTOCK SEMANTIC MODEL SCHEMA\n")
    out.write("=" * 65 + "\n\n")

    for path in files:
        out.write("\n" + "=" * 65 + "\n")
        out.write(f"FILE: {path.relative_to(ROOT)}\n")
        out.write("=" * 65 + "\n")

        try:
            out.write(path.read_text(encoding="utf-8"))
            out.write("\n")
        except Exception as error:
            out.write(f"ERROR: {error}\n")

print("Model schema inspection completed!")
print(f"Output: {OUTPUT}")
print(f"TMDL files inspected: {len(files)}")
