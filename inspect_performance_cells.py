
from pathlib import Path
import nbformat

PROJECT = Path(r"D:\BlueStock_Data_Analytics")
NOTEBOOK = PROJECT / "notebooks" / "Performance_Analytics.ipynb"

nb = nbformat.read(NOTEBOOK, as_version=4)

for i in [7, 9, 16]:
    cell = nb.cells[i - 1]

    print("\n" + "=" * 70)
    print(f"FULL CELL {i}")
    print("=" * 70)
    print(cell.source)

print("\n" + "=" * 70)
print("END OF INSPECTION")
