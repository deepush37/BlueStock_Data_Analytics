
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MODEL = ROOT / "bluestock_mf_dashboard.SemanticModel" / "definition"
OUTPUT = ROOT / "Bluestock_Compact_Schema.txt"

keywords = (
    "table ", "column ", "measure ", "hierarchy ",
    "relationship ", "partition ", "dataType:",
    "sourceColumn:", "formatString:", "expression:",
    "ref table ", "mode:", "source:"
)

result = [
    "BLUESTOCK COMPACT MODEL SUMMARY",
    "=" * 45
]

for file in sorted(MODEL.rglob("*.tmdl")):
    lines = file.read_text(
        encoding="utf-8-sig", errors="replace"
    ).splitlines()

    selected = []

    for line in lines:
        stripped = line.strip()

        if not stripped or stripped.startswith("//"):
            continue

        if any(stripped.startswith(k) for k in keywords):
            selected.append(stripped)

    if selected:
        result.append("")
        result.append("FILE: " + file.name)
        result.extend(selected[:100])

result.append("")
result.append("END OF SUMMARY")

OUTPUT.write_text("\n".join(result), encoding="utf-8")

print("Compact schema created successfully!")
print("File:", OUTPUT)
print("Lines:", len(result))
