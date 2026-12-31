
from pathlib import Path
import nbformat

PROJECT = Path(r"D:\BlueStock_Data_Analytics")
NOTEBOOK = PROJECT / "notebooks" / "Performance_Analytics.ipynb"

nb = nbformat.read(NOTEBOOK, as_version=4)

print("=" * 65)
print("BLUESTOCK PERFORMANCE NOTEBOOK AUDIT")
print("=" * 65)

print("Total cells:", len(nb.cells))

for i, cell in enumerate(nb.cells, 1):
    print(f"\n{'-' * 50}")
    print(f"CELL {i} | {cell.cell_type.upper()}")
    print(cell.source[:1800])

print("\n" + "=" * 65)
print("AUDIT COMPLETED")
