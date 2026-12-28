import pandas as pd
import sqlite3
from pathlib import Path

# Configure pandas console output to display all columns without wrapping
pd.set_option('display.max_columns', None)
pd.set_option('display.width', 1000)

# Define project paths and create BI export directory
PROJECT_ROOT = Path(__file__).resolve().parent.parent
DB_PATH = PROJECT_ROOT / "data" / "processed" / "ecommerce.db"
EXPORT_DIR = PROJECT_ROOT / "data" / "bi_export"
EXPORT_DIR.mkdir(parents=True, exist_ok=True)

# Connect to the populated SQLite database
conn = sqlite3.connect(DB_PATH)

# Export all normalized tables and pre-aggregated analytical views for Power Query / BI ingestion
db_objects = ['geolocation', 'customers', 'sellers', 'products', 'orders', 'order_items', 'order_payments', 'order_reviews', 'vw_sales_summary', 'vw_category_performance', 'vw_delivery_performance']

for obj in db_objects:
    df = pd.read_sql_query(f"SELECT * FROM {obj};", conn)
    output_file = EXPORT_DIR / f"{obj}.csv"
    df.to_csv(output_file, index=False, sep=';', decimal=',', encoding='utf-8-sig')
    print(f"\nExported {obj} -> {output_file.name}:")
    print(df.info())

conn.close()
print("\nBI export completed successfully. Files saved to:", EXPORT_DIR)
