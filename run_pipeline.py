"""
Bluestock Mutual Fund Capstone master runner.

Default: execute ETL and verify core outputs.
Optional: add --notebooks to execute analysis notebooks.
Run from any directory using this script's project-relative paths.
"""
from pathlib import Path
import argparse
import subprocess
import sys

BASE = Path(__file__).resolve().parent
ETL = BASE / "scripts" / "etl_pipeline.py"

def run_command(command, label):
    print(f"\n{'=' * 65}\n{label}\n{'=' * 65}")
    subprocess.run(command, cwd=BASE, check=True)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--notebooks", action="store_true",
        help="Execute EDA, performance and advanced analytics notebooks"
    )
    args = parser.parse_args()

    if not ETL.exists():
        raise FileNotFoundError(f"ETL script not found: {ETL}")

    run_command([sys.executable, str(ETL)], "RUNNING ETL")

    manifest = BASE / "data" / "processed_etl" / "etl_manifest.json"
    if not manifest.exists():
        raise FileNotFoundError("ETL manifest was not generated")

    print("\nETL manifest found:", manifest)

    if args.notebooks:
        notebooks = [
            BASE / "notebooks" / "03_eda_analysis.ipynb",
            BASE / "notebooks" / "Performance_Analytics.ipynb",
            BASE / "notebooks" / "Advanced_Analytics.ipynb",
        ]
        for notebook in notebooks:
            if not notebook.exists():
                raise FileNotFoundError(notebook)
            run_command([
                sys.executable, "-m", "jupyter", "nbconvert",
                "--to", "notebook", "--execute",
                "--inplace", str(notebook)
            ], f"EXECUTING {notebook.name}")

    print("\nMASTER PIPELINE COMPLETED")

if __name__ == "__main__":
    main()
