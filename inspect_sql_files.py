
from pathlib import Path

ROOT = Path(r"D:\BlueStock_Data_Analytics")

for filename in ["schema.sql", "queries.sql"]:
    path = ROOT / "sql" / filename

    print("\n" + "=" * 70)
    print(filename)
    print("=" * 70)

    if path.exists():
        content = path.read_text(encoding="utf-8")
        print(content)
    else:
        print("File not found")
