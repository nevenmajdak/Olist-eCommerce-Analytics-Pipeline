import pandas as pd
import sqlite3
from pathlib import Path

# Configure pandas console output to display all columns without wrapping
pd.set_option('display.max_columns', None)
pd.set_option('display.width', 1000)

# Define project directories and file paths
PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
SQL_DIR = PROJECT_ROOT / "sql"
DB_PATH = PROCESSED_DIR / "ecommerce.db"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

# Connect to SQLite database (creates file if it does not exist) and execute DDL schema
conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

with open(SQL_DIR / "01_create_schema.sql", "r", encoding="utf-8") as f:
    cursor.executescript(f.read())

# 1. GEOLOCATION: Deduplicate, filter Brazilian coordinate bounds, pad ZIP prefixes, and aggregate to 1 row per ZIP
print("\n--- Loading: geolocation ---")
dfg = pd.read_csv(RAW_DIR / "olist_geolocation_dataset.csv")
dfg = dfg.drop_duplicates()
dfg = dfg[(dfg['geolocation_lat'] >= -34) & (dfg['geolocation_lat'] <= 6)]
dfg = dfg[(dfg['geolocation_lng'] >= -74) & (dfg['geolocation_lng'] <= -34)]
dfg['geolocation_zip_code_prefix'] = dfg['geolocation_zip_code_prefix'].astype(str).str.zfill(5)
dfg = dfg.groupby('geolocation_zip_code_prefix', as_index=False).agg({'geolocation_lat': 'median', 'geolocation_lng': 'median', 'geolocation_city': 'first', 'geolocation_state': 'first'})
print("Cleaned geolocation rows:", len(dfg))
dfg.to_sql("geolocation", conn, if_exists="append", index=False)
del dfg

# 2. CUSTOMERS: Zero-pad 5-digit ZIP code prefixes and load into SQLite
print("\n--- Loading: customers ---")
dfc = pd.read_csv(RAW_DIR / "olist_customers_dataset.csv")
dfc['customer_zip_code_prefix'] = dfc['customer_zip_code_prefix'].astype(str).str.zfill(5)
dfc.to_sql("customers", conn, if_exists="append", index=False)
del dfc

# 3. SELLERS: Zero-pad 5-digit ZIP code prefixes and load into SQLite
print("\n--- Loading: sellers ---")
dfs = pd.read_csv(RAW_DIR / "olist_sellers_dataset.csv")
dfs['seller_zip_code_prefix'] = dfs['seller_zip_code_prefix'].astype(str).str.zfill(5)
dfs.to_sql("sellers", conn, if_exists="append", index=False)
del dfs

# 4. PRODUCTS: Fill missing categories, append missing English translations, fix column typos, and load
print("\n--- Loading: products ---")
dfp = pd.read_csv(RAW_DIR / "olist_products_dataset.csv")
dft = pd.read_csv(RAW_DIR / "product_category_name_translation.csv")

dfp = dfp.fillna({'product_category_name': 'Unknown'})
missing_translations = pd.DataFrame([
    {'product_category_name': 'pc_gamer', 'product_category_name_english': 'pc_gamer'},
    {'product_category_name': 'portateis_cozinha_e_preparadores_de_alimentos', 'product_category_name_english': 'kitchen appliances and food prep'},
    {'product_category_name': 'Unknown', 'product_category_name_english': 'Unknown'}
])
dft = pd.concat([dft, missing_translations], ignore_index=True)

dfp = pd.merge(dfp, dft, on='product_category_name', how='left')
print("Unmapped English categories remaining:", dfp['product_category_name_english'].isna().sum())
dfp = dfp.rename(columns={"product_name_lenght": "product_name_length", "product_description_lenght": "product_description_length"})
dfp.to_sql("products", conn, if_exists="append", index=False)
del dfp
del dft

# 5. ORDERS: Standardize timestamps to ISO-8601 strings and convert NaT values to NULL
print("\n--- Loading: orders ---")
dfo = pd.read_csv(RAW_DIR / "olist_orders_dataset.csv")
order_datefields = ['order_purchase_timestamp', 'order_approved_at', 'order_delivered_carrier_date', 'order_delivered_customer_date', 'order_estimated_delivery_date']
for datefield in order_datefields:
    dfo[datefield] = pd.to_datetime(dfo[datefield]).dt.strftime('%Y-%m-%d %H:%M:%S')
    dfo[datefield] = dfo[datefield].where(dfo[datefield].notna(), None)
dfo.to_sql("orders", conn, if_exists="append", index=False)
del dfo

# 6. ORDER ITEMS: Standardize shipping_limit_date to ISO-8601 strings and load
print("\n--- Loading: order_items ---")
dfoi = pd.read_csv(RAW_DIR / "olist_order_items_dataset.csv")
dfoi['shipping_limit_date'] = pd.to_datetime(dfoi['shipping_limit_date']).dt.strftime('%Y-%m-%d %H:%M:%S')
dfoi['shipping_limit_date'] = dfoi['shipping_limit_date'].where(dfoi['shipping_limit_date'].notna(), None)
dfoi.to_sql("order_items", conn, if_exists="append", index=False)
del dfoi

# 7. ORDER PAYMENTS: Load payment installment and transaction records
print("\n--- Loading: order_payments ---")
dfop = pd.read_csv(RAW_DIR / "olist_order_payments_dataset.csv")
dfop.to_sql("order_payments", conn, if_exists="append", index=False)
del dfop

# 8. ORDER REVIEWS: Standardize review timestamps to ISO-8601 strings and load
print("\n--- Loading: order_reviews ---")
dfor = pd.read_csv(RAW_DIR / "olist_order_reviews_dataset.csv")
review_datefields = ['review_creation_date', 'review_answer_timestamp']
for datefield in review_datefields:
    dfor[datefield] = pd.to_datetime(dfor[datefield]).dt.strftime('%Y-%m-%d %H:%M:%S')
    dfor[datefield] = dfor[datefield].where(dfor[datefield].notna(), None)
dfor.to_sql("order_reviews", conn, if_exists="append", index=False)
del dfor

# Verify loaded row counts across all database tables
print("\n--- SQLITE TABLE ROW COUNTS ---")
db_tables = ['geolocation', 'customers', 'sellers', 'products', 'orders', 'order_items', 'order_payments', 'order_reviews']
for tbl in db_tables:
    cursor.execute(f"SELECT COUNT(*) FROM {tbl}")
    row_count = cursor.fetchone()[0]
    print(f"{tbl}: {row_count}")

# Create analytical SQL views for KPI reporting
with open(SQL_DIR / "02_create_views.sql", "r", encoding="utf-8") as f:
    cursor.executescript(f.read())

conn.commit()
conn.close()
print("\nETL pipeline completed successfully. Database saved to:", DB_PATH)
