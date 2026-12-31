
from pathlib import Path
import nbformat

BASE = Path(__file__).resolve().parent.parent
SCRIPTS = BASE / "scripts"
NOTEBOOKS = BASE / "notebooks"

print("=" * 70)
print("D1 - ALL PYTHON SCRIPTS")
print("=" * 70)

for path in sorted(SCRIPTS.rglob("*.py")):
    if path.name != "inspect_remaining_work.py":
        print(path.relative_to(BASE))

print("\n" + "=" * 70)
print("D6 - ADVANCED ANALYTICS NOTEBOOK INSPECTION")
print("=" * 70)

notebook_path = NOTEBOOKS / "Advanced_Analytics.ipynb"

if notebook_path.exists():
    nb = nbformat.read(notebook_path, as_version=4)

    print("Total cells:", len(nb.cells))

    for i, cell in enumerate(nb.cells, start=1):
        print(f"\n--- CELL {i} | {cell.cell_type.upper()} ---")
        print(cell.source[:12000])

        if cell.cell_type == "code":
            print("Execution count:", cell.get("execution_count"))
            errors = [
                output.get("ename", "Error")
                for output in cell.get("outputs", [])
                if output.output_type == "error"
            ]
            print("Execution errors:", errors)
else:
    print("Advanced Analytics notebook not found.")

print("\nINSPECTION COMPLETED")
