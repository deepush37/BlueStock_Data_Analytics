
from pathlib import Path
import nbformat
from nbclient import NotebookClient

PROJECT = Path(r"D:\BlueStock_Data_Analytics")
NOTEBOOK = PROJECT / "notebooks" / "03_eda_analysis.ipynb"

print("=" * 60)
print("BLUESTOCK EDA NOTEBOOK VALIDATION")
print("=" * 60)

if not NOTEBOOK.exists():
    raise FileNotFoundError(f"Notebook not found: {NOTEBOOK}")

notebook = nbformat.read(NOTEBOOK, as_version=4)

code_cells = [
    cell for cell in notebook.cells
    if cell.cell_type == "code"
]

print("Total cells:", len(notebook.cells))
print("Code cells:", len(code_cells))
print("Markdown cells:", len(notebook.cells) - len(code_cells))

try:
    client = NotebookClient(
        notebook,
        timeout=600,
        kernel_name="python3",
        allow_errors=False
    )

    executed = client.execute()

    nbformat.write(executed, NOTEBOOK)

    print("\nSUCCESS: All notebook cells executed.")
    print("Notebook outputs saved.")
    print("Notebook:", NOTEBOOK)

except Exception as error:
    print("\nVALIDATION FAILED")
    print("Error:", str(error))
    print("\nCheck the failing cell and correct the issue.")
