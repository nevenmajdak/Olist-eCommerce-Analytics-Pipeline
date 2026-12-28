import pandas as pd
from pathlib import Path

# Configure pandas console output to display all columns without wrapping
pd.set_option('display.max_columns', None)
pd.set_option('display.width', 1000)

# Define project root and raw data directory
PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_ROOT / "data" / "raw"

# 1. Identify product categories missing from the English translation lookup table
df_products = pd.read_csv(RAW_DIR / "olist_products_dataset.csv")
df_translation = pd.read_csv(RAW_DIR / "product_category_name_translation.csv")
print("\n--- 1. MISSING CATEGORY TRANSLATIONS ---")
print(df_products[~df_products['product_category_name'].isin(df_translation['product_category_name'])].value_counts('product_category_name'))

# 2. Check order statuses for the 775 orders without matching records in order_items
df_orders = pd.read_csv(RAW_DIR / "olist_orders_dataset.csv")
df_order_items = pd.read_csv(RAW_DIR / "olist_order_items_dataset.csv")
print("\n--- 2. ORDER STATUSES FOR ORDERS WITHOUT LINE ITEMS ---")
print(df_orders[~df_orders['order_id'].isin(df_order_items['order_id'])].value_counts('order_status', dropna=False))

# 3. Inspect duplicate review_id records spanning multiple orders
df_order_reviews = pd.read_csv(RAW_DIR / "olist_order_reviews_dataset.csv")
df_duplicates = df_order_reviews[df_order_reviews.duplicated(subset=['review_id'], keep=False)].sort_values(by='review_id')
print("\n--- 3. MULTI-ORDER REVIEW SAMPLES ---")
print(df_duplicates[['review_id', 'order_id', 'review_comment_message']].head())

# 4. Generate summary statistics (.describe) across all raw CSV files
print("\n--- 4. SUMMARY STATISTICS ACROSS ALL RAW FILES ---")
files = sorted(RAW_DIR.glob("*.csv"))
for file in files:
    df = pd.read_csv(file)
    print('\n', file.name, ':\n', df.describe())

# 5. Verify dataset time coverage (earliest and latest purchase timestamps)
print('\norder_purchase_timestamp min:', df_orders['order_purchase_timestamp'].min(), '| max:', df_orders['order_purchase_timestamp'].max())
