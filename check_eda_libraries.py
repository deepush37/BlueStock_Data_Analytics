
import importlib.util

libraries = [
    "pandas",
    "numpy",
    "matplotlib",
    "seaborn",
    "plotly",
    "scipy",
    "statsmodels",
    "nbformat"
]

print("BLUESTOCK EDA LIBRARY CHECK")
print("=" * 45)

for library in libraries:
    installed = importlib.util.find_spec(library) is not None

    status = "INSTALLED" if installed else "MISSING"

    print(f"{library:<20} {status}")
