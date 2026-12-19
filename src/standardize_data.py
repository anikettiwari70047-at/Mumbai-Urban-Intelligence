import pandas as pd
from pathlib import Path
import re

# ==========================================================
# MUMBAI URBAN INTELLIGENCE
# DATA STANDARDIZATION PIPELINE
# ==========================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

RAW_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
OUTPUT_DIR = PROCESSED_DIR / "standardized"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# ==========================================================
# 1. STANDARDIZE COLUMN NAMES
# ==========================================================

def standardize_column_name(column):

    column = str(column).strip().lower()

    column = re.sub(r"[^a-z0-9]+", "_", column)

    column = column.strip("_")

    return column


# ==========================================================
# 2. IDENTIFY STATION NAME
# ==========================================================

def extract_station_name(filename):

    station = filename.stem

    station = station.replace("mum-", "")
    station = station.replace("mumbai-", "")

    station = station.replace("_", " ")
    station = station.replace("-", " ")

    station = re.sub(r"\s+", " ", station)

    return station.strip().title()


# ==========================================================
# 3. PROCESS DATASET
# ==========================================================

csv_files = list(RAW_DIR.glob("*.csv"))

print("=" * 60)
print("MUMBAI URBAN INTELLIGENCE")
print("DATA STANDARDIZATION")
print("=" * 60)

print(f"Total files found: {len(csv_files)}")

processed_files = 0

for file in csv_files:

    print(f"\nProcessing: {file.name}")

    try:

        df = pd.read_csv(file, low_memory=False)

        # Standardize column names
        df.columns = [
            standardize_column_name(column)
            for column in df.columns
        ]

        # Remove completely empty rows
        df.dropna(how="all", inplace=True)

        # Add station metadata
        df["station_name"] = extract_station_name(file)

        # Detect date/time columns
        date_columns = [
            column for column in df.columns
            if any(keyword in column.lower()
                   for keyword in ["date", "time", "timestamp"])
        ]

        # Convert detected date columns
        for column in date_columns:

            df[column] = pd.to_datetime(
                df[column],
                errors="coerce"
            )

        # Convert common pollutant columns to numeric
        pollutant_columns = [
            "pm2_5",
            "pm25",
            "pm_2_5",
            "pm10",
            "no2",
            "so2",
            "co",
            "o3",
            "nh3"
        ]

        for column in pollutant_columns:

            if column in df.columns:

                df[column] = pd.to_numeric(
                    df[column],
                    errors="coerce"
                )

        # Save standardized file
        output_file = OUTPUT_DIR / f"{file.stem}_standardized.csv"

        df.to_csv(output_file, index=False)

        processed_files += 1

        print(f"Saved: {output_file.name}")
        print(f"Rows: {len(df):,}")

    except Exception as error:

        print(f"Failed: {file.name}")
        print(f"Error: {error}")

# ==========================================================
# 4. SUMMARY
# ==========================================================

print("\n" + "=" * 60)
print("STANDARDIZATION COMPLETED")
print("=" * 60)

print(f"Successfully processed: {processed_files}/{len(csv_files)} files")

print(f"\nOutput directory:")
print(OUTPUT_DIR)