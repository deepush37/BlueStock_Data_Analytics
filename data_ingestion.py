
import pandas as pd
import os
import glob

# Folder containing raw CSV files
data_folder = "data/raw"

# Find all CSV files
csv_files = glob.glob(os.path.join(data_folder, "*.csv"))

print("Total CSV files found:", len(csv_files))

# Load and inspect every CSV
for file in csv_files:
    print("\n" + "=" * 60)
    print("FILE:", os.path.basename(file))

    try:
        df = pd.read_csv(file)

        print("\nShape (rows, columns):")
        print(df.shape)

        print("\nData Types:")
        print(df.dtypes)

        print("\nFirst 5 Rows:")
        print(df.head())

        print("\nMissing Values:")
        print(df.isnull().sum())

        print("\nDuplicate Rows:")
        print(df.duplicated().sum())

    except Exception as e:
        print("Error:", e)

print("\nDataset inspection completed!")
