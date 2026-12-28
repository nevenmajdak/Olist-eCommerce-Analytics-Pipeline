import pandas as pd
from pathlib import Path

# Configure pandas console output to display all columns without wrapping
pd.set_option('display.max_columns', None)
pd.set_option('display.width', 1000)

# Define project root and raw data directory (run script from project root)
PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_ROOT / "data" / "raw"

print("Project root:", PROJECT_ROOT)
print("Raw directory exists:", RAW_DIR.exists())
print("CSV files:", len(list(RAW_DIR.glob("*.csv"))))

# Build an inventory of all raw CSV files with column counts and names
files = sorted(RAW_DIR.glob("*.csv"))
inventory = []
for file in files:
    df = pd.read_csv(file, nrows=5)
    inventory.append({"file": file.name, "columns": len(df.columns), "column_names": list(df.columns)})

inventory_df = pd.DataFrame(inventory)
print("\n--- CSV INVENTORY ---")
print(inventory_df.to_string(index=False))

def profile_csv(file_path):
    """Return row count, duplicate count, and column-level schema/null statistics."""
    df = pd.read_csv(file_path)
    profile = pd.DataFrame({"column": df.columns, "dtype": df.dtypes.astype(str).values, "null_count": df.isna().sum().values, "null_percent": (df.isna().mean().values * 100).round(2), "unique_values": df.nunique().values})
    return {"rows": len(df), "columns": len(df.columns), "duplicates": df.duplicated().sum(), "profile": profile}

# Run full profiling across all raw datasets
for file in files:
    result = profile_csv(file)
    print("\n" + "=" * 70)
    print(file.name)
    print("Rows:", result["rows"])
    print("Columns:", result["columns"])
    print("Duplicate rows:", result["duplicates"])
    print(result["profile"].to_string(index=False))
