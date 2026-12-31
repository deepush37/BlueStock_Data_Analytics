
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MODEL = ROOT / "bluestock_mf_dashboard.SemanticModel" / "definition"
OUTPUT = ROOT / "Bluestock_Model_Details.txt"

result = []

def add(value=""):
    result.append(str(value))

add("BLUESTOCK - RELATIONSHIPS AND MEASURES")
add("=" * 55)

# 1. Actual relationship definitions
relationship_file = MODEL / "relationships.tmdl"

add("\n1. TABLE RELATIONSHIPS")
add("-" * 55)

if relationship_file.exists():
    add(relationship_file.read_text(
        encoding="utf-8-sig", errors="replace"
    ))
else:
    add("relationships.tmdl not found")

# 2. Existing DAX measures
add("\n2. EXISTING DAX MEASURES")
add("-" * 55)

for file in sorted((MODEL / "tables").glob("*.tmdl")):
    lines = file.read_text(
        encoding="utf-8-sig", errors="replace"
    ).splitlines()

    for i, line in enumerate(lines):
        if line.lstrip().startswith("measure "):
            add(f"\nTABLE FILE: {file.name}")
            add(line)

            # Capture the expression and nearby formatting
            for following in lines[i + 1:i + 18]:
                if following and not following[0].isspace():
                    break
                add(following)

# 3. Data source indicators
add("\n3. DATA SOURCE INDICATORS")
add("-" * 55)

source_terms = (
    "File.Contents",
    "Folder.Files",
    "Sql.Database",
    "Odbc.DataSource",
    "Web.Contents",
    "Csv.Document",
    "Excel.Workbook"
)

for file in sorted((MODEL / "tables").glob("*.tmdl")):
    lines = file.read_text(
        encoding="utf-8-sig", errors="replace"
    ).splitlines()

    for line in lines:
        if any(term in line for term in source_terms):
            add(f"{file.name}: {line.strip()}")

add("\nINSPECTION COMPLETE")
add("No project files were modified.")

OUTPUT.write_text("\n".join(result), encoding="utf-8")

print("Inspection completed!")
print("Output:", OUTPUT)
print("Lines:", len(result))
