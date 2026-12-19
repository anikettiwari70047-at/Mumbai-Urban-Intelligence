import pandas as pd
from pathlib import Path

# ==========================================================
# MUMBAI URBAN INTELLIGENCE
# MASTER DATASET BUILDER
# ==========================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

INPUT_DIR = PROJECT_ROOT / "data" / "processed" / "standardized"
OUTPUT_DIR = PROJECT_ROOT / "data" / "processed"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

OUTPUT_FILE = OUTPUT_DIR / "mumbai_air_quality_master.csv"

# ==========================================================
# 1. FIND STANDARDIZED FILES
# ==========================================================

csv_files = list(INPUT_DIR.glob("*_standardized.csv"))

print("=" * 65)
print("MUMBAI URBAN INTELLIGENCE")
print("MASTER DATASET CREATION")
print("=" * 65)

print(f"Files found: {len(csv_files)}")

if not csv_files:
    raise FileNotFoundError(
        "No standardized CSV files found. Run standardize_data.py first."
    )

# ==========================================================
# 2. LOAD AND COMBINE DATASETS
# ==========================================================

dataframes = []

for file in csv_files:

    print(f"Loading: {file.name}")

    try:

        df = pd.read_csv(file, low_memory=False)

        # Track the source file
        df["source_file"] = file.name

        dataframes.append(df)

    except Exception as error:

        print(f"Failed to load {file.name}: {error}")

# ==========================================================
# 3. CONCATENATE DATASETS
# ==========================================================

master_df = pd.concat(
    dataframes,
    ignore_index=True,
    sort=False
)

# ==========================================================
# 4. REMOVE EXACT DUPLICATES
# ==========================================================

initial_rows = len(master_df)

master_df.drop_duplicates(inplace=True)

duplicates_removed = initial_rows - len(master_df)

# ==========================================================
# 5. SAVE MASTER DATASET
# ==========================================================

master_df.to_csv(OUTPUT_FILE, index=False)

# ==========================================================
# 6. SUMMARY
# ==========================================================

print("\n" + "=" * 65)
print("MASTER DATASET SUMMARY")
print("=" * 65)

print(f"Total Rows          : {len(master_df):,}")
print(f"Total Columns      : {len(master_df.columns)}")
print(f"Duplicates Removed  : {duplicates_removed:,}")

print("\nColumns:")
print(master_df.columns.tolist())

print("\nDataset Preview:")
print(master_df.head())

print("\nStation Distribution:")

if "station_name" in master_df.columns:
    print(master_df["station_name"].value_counts())

print("\nDataset saved successfully:")
print(OUTPUT_FILE)

print("\nMASTER DATASET CREATION COMPLETED")
print("=" * 65)