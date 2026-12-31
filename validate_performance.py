
from pathlib import Path
import nbformat
from nbclient import NotebookClient

PROJECT = Path(r"D:\BlueStock_Data_Analytics")
NOTEBOOK = PROJECT / "notebooks" / "Performance_Analytics.ipynb"

print("=" * 60)
print("BLUESTOCK PERFORMANCE NOTEBOOK VALIDATION")
print("=" * 60)

nb = nbformat.read(NOTEBOOK, as_version=4)

print("Total cells:", len(nb.cells))
print("Code cells:", sum(c.cell_type == "code" for c in nb.cells))

try:
    client = NotebookClient(
        nb,
        timeout=300,
        kernel_name="python3",
        resources={"metadata": {"path": str(PROJECT / "notebooks")}}
    )

    client.execute()

    nbformat.write(nb, NOTEBOOK)

    print("\nSUCCESS: All performance cells executed.")
    print("Notebook outputs saved.")

except Exception as e:
    print("\nVALIDATION FAILED")
    print("Error:", str(e))
