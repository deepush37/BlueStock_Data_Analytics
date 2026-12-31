
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parent
NOTEBOOK = ROOT / "notebooks" / "EDA_Analysis.ipynb"

if not NOTEBOOK.exists():
    raise FileNotFoundError(NOTEBOOK)

with open(NOTEBOOK, "r", encoding="utf-8") as f:
    notebook = json.load(f)

cells = notebook.get("cells", [])

print("=" * 65)
print("BLUESTOCK EDA NOTEBOOK AUDIT")
print("=" * 65)

print("Total cells:", len(cells))
print("Markdown cells:", sum(c["cell_type"] == "markdown" for c in cells))
print("Code cells:", sum(c["cell_type"] == "code" for c in cells))

for i, cell in enumerate(cells, start=1):
    source = "".join(cell.get("source", []))
    print("\n" + "-" * 60)
    print(f"CELL {i} | {cell['cell_type'].upper()}")

    if cell["cell_type"] == "code":
        print("Execution count:", cell.get("execution_count"))
        errors = [
            out for out in cell.get("outputs", [])
            if out.get("output_type") == "error"
        ]
        if errors:
            print("ERRORS:", len(errors))
            for error in errors:
                print(error.get("ename"), error.get("evalue"))

    print(source[:700])

print("\n" + "=" * 65)
print("EDA AUDIT COMPLETED")
print("=" * 65)
