
from pathlib import Path
import nbformat

PROJECT = Path(r"D:\BlueStock_Data_Analytics")
NOTEBOOK = PROJECT / "notebooks" / "03_eda_analysis.ipynb"

nb = nbformat.read(NOTEBOOK, as_version=4)

old_code = 'aum["reporting_date"] = pd.to_datetime(aum["reporting_date"], errors="coerce")'

new_code = '''# Latest AMC Assets Under Management (AUM)

aum = data["aum"].copy()
aum["date"] = pd.to_datetime(aum["date"], errors="coerce")

latest_aum_date = aum["date"].max()
latest_aum = aum[aum["date"] == latest_aum_date].copy()

aum_col = "aum_lakh_crore"

if aum_col in latest_aum.columns:
    latest_aum = latest_aum.sort_values(aum_col, ascending=False)

    plt.figure(figsize=(12, 6))
    sns.barplot(data=latest_aum, x=aum_col, y="fund_house")
    plt.title(f"AMC AUM as of {latest_aum_date.date()}")
    plt.xlabel("AUM (₹ lakh crore)")
    plt.ylabel("Fund House")
    plt.tight_layout()
    plt.savefig(CHARTS / "17_eda_latest_amc_aum.png", dpi=150)
    plt.show()

    display(latest_aum[
        ["fund_house", "aum_lakh_crore", "aum_crore", "num_schemes"]
    ])
else:
    print("AUM column not found:", aum_col)
'''

matches = []

for i, cell in enumerate(nb.cells):
    if cell.cell_type == "code" and old_code in cell.source:
        matches.append(i)

if len(matches) == 1:
    nb.cells[matches[0]].source = new_code
    nb.cells[matches[0]].outputs = []
    nb.cells[matches[0]].execution_count = None
    nbformat.write(nb, NOTEBOOK)
    print("SUCCESS: Corrected AUM cell:", matches[0] + 1)

elif len(matches) == 0:
    print("ERROR: Exact old code not found.")
    print("Search for reporting_date manually or share the output.")

else:
    print("Multiple matching cells found:", matches)
    print("No changes made. Need to inspect duplicates.")
