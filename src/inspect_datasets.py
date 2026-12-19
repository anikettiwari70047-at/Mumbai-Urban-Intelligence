# ============================================================
# MUMBAI URBAN INTELLIGENCE
# DATASET INSPECTION & DATA QUALITY AUDIT
# ============================================================

import pandas as pd
from pathlib import Path

# ------------------------------------------------------------
# 1. PROJECT PATHS
# ------------------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent

RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"
REPORTS_DIR = PROJECT_ROOT / "reports"

REPORTS_DIR.mkdir(parents=True, exist_ok=True)

# ------------------------------------------------------------
# 2. FIND CSV FILES
# ------------------------------------------------------------

csv_files = list(RAW_DATA_DIR.glob("*.csv"))

print("=" * 70)
print("MUMBAI URBAN INTELLIGENCE")
print("DATASET INSPECTION & QUALITY AUDIT")
print("=" * 70)

print(f"\nProject Directory : {PROJECT_ROOT}")
print(f"Raw Data Folder : {RAW_DATA_DIR}")
print(f"Total CSV Files : {len(csv_files)}")

if not csv_files:
    print("\nNo CSV files found in the raw data directory.")
    raise SystemExit

# ------------------------------------------------------------
# 3. CREATE REPORT STORAGE
# ------------------------------------------------------------

dataset_report = []

# ------------------------------------------------------------
# 4. INSPECT EVERY DATASET
# ------------------------------------------------------------

for file in csv_files:

    print("\n" + "-" * 70)
    print(f"INSPECTING: {file.name}")
    print("-" * 70)

    try:

        # Load dataset
        df = pd.read_csv(file, low_memory=False)

        # Basic information
        total_rows = len(df)
        total_columns = len(df.columns)

        # Missing values
        missing_values = df.isnull().sum()
        total_missing = int(missing_values.sum())

        # Duplicate rows
        duplicate_rows = int(df.duplicated().sum())

        # Memory usage
        memory_usage = round(df.memory_usage(deep=True).sum() / 1024, 2)

        # Data types
        data_types = df.dtypes.astype(str).to_dict()

        # Date column detection
        date_columns = [
            column for column in df.columns
            if any(keyword in column.lower()
                   for keyword in ["date", "time", "timestamp"])
        ]

        # ----------------------------------------------------
        # DISPLAY INFORMATION
        # ----------------------------------------------------

        print(f"Rows              : {total_rows:,}")
        print(f"Columns           : {total_columns}")
        print(f"Duplicate Rows    : {duplicate_rows:,}")
        print(f"Missing Values   : {total_missing:,}")
        print(f"Memory Usage     : {memory_usage} KB")

        print("\nColumn Names:")
        print(df.columns.tolist())

        print("\nData Types:")
        print(df.dtypes)

        print("\nMissing Values Per Column:")
        print(missing_values[missing_values > 0])

        print("\nFirst 5 Records:")
        print(df.head())

        print("\nDetected Date/Time Columns:")
        print(date_columns if date_columns else "No obvious date columns detected")

        # ----------------------------------------------------
        # STORE REPORT
        # ----------------------------------------------------

        dataset_report.append({
            "file_name": file.name,
            "rows": total_rows,
            "columns": total_columns,
            "duplicate_rows": duplicate_rows,
            "total_missing_values": total_missing,
            "memory_usage_kb": memory_usage,
            "date_columns": ", ".join(date_columns),
            "column_names": ", ".join(map(str, df.columns)),
            "data_types": str(data_types)
        })

    except Exception as error:

        print(f"ERROR: Unable to inspect {file.name}")
        print(f"Reason: {error}")

        dataset_report.append({
            "file_name": file.name,
            "rows": None,
            "columns": None,
            "duplicate_rows": None,
            "total_missing_values": None,
            "memory_usage_kb": None,
            "date_columns": None,
            "column_names": None,
            "data_types": f"ERROR: {error}"
        })

# ------------------------------------------------------------
# 5. CREATE CONSOLIDATED REPORT
# ------------------------------------------------------------

report_df = pd.DataFrame(dataset_report)

report_path = REPORTS_DIR / "dataset_inspection_report.csv"

report_df.to_csv(report_path, index=False)

# ------------------------------------------------------------
# 6. PROJECT SUMMARY
# ------------------------------------------------------------

print("\n" + "=" * 70)
print("FINAL INSPECTION SUMMARY")
print("=" * 70)

print(f"Datasets Inspected : {len(dataset_report)}")

if not report_df.empty:

    print(f"Total Rows         : {report_df['rows'].sum():,}")
    print(f"Total Columns     : {report_df['columns'].sum():,}")
    print(f"Total Missing     : {report_df['total_missing_values'].sum():,}")
    print(f"Total Duplicates  : {report_df['duplicate_rows'].sum():,}")

print("\nInspection Report Saved:")
print(report_path)

print("\nDATASET INSPECTION COMPLETED SUCCESSFULLY")
print("=" * 70)