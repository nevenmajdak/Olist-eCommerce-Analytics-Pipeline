import pandas as pd
from pathlib import Path

# Configure pandas console output to display all columns without wrapping
pd.set_option('display.max_columns', None)
pd.set_option('display.width', 1000)

# Define project root and raw data directory
PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_ROOT / "data" / "raw"

# 1. Inspect the 775 orders missing from order_items and break down their order statuses
print("\n--- SECTION 1: ORDERS WITHOUT LINE ITEMS ---")
df_orders = pd.read_csv(RAW_DIR / "olist_orders_dataset.csv")
df_order_items = pd.read_csv(RAW_DIR / "olist_order_items_dataset.csv")
missing_items_orders = df_orders[~df_orders['order_id'].isin(df_order_items['order_id'])]
print("Total orders without line items:", len(missing_items_orders))
print("\nStatus breakdown:\n", missing_items_orders.value_counts('order_status', dropna=False))

# 2. Identify payment records where payment_value == 0 or payment_installments == 0
print("\n--- SECTION 2: ZERO-VALUE OR ZERO-INSTALLMENT PAYMENTS ---")
df_order_payments = pd.read_csv(RAW_DIR / "olist_order_payments_dataset.csv")
zero_payments = df_order_payments[(df_order_payments['payment_value'] == 0) | (df_order_payments['payment_installments'] == 0)]
print("Payment type breakdown:\n", zero_payments.value_counts('payment_type', dropna=False))

# 3. Check products with zero or missing weight (product_weight_g == 0 or NaN)
print("\n--- SECTION 3: PRODUCTS WITH ZERO OR MISSING WEIGHT ---")
df_products = pd.read_csv(RAW_DIR / "olist_products_dataset.csv")
zero_weight = df_products[(df_products['product_weight_g'].isna()) | (df_products['product_weight_g'] == 0)]
print("Category breakdown:\n", zero_weight.value_counts('product_category_name', dropna=False))

# 4. Validate delivery timestamps against purchase timestamps and delivered status
print("\n--- SECTION 4: DELIVERY TIMESTAMP CONSISTENCY ---")
delivered_dt = pd.to_datetime(df_orders['order_delivered_customer_date'], errors='coerce')
purchase_dt = pd.to_datetime(df_orders['order_purchase_timestamp'], errors='coerce')

print("Total null 'order_delivered_customer_date' records:", delivered_dt.isna().sum())

lower_date = df_orders[delivered_dt < purchase_dt]
print("Records with delivery date earlier than purchase date:", len(lower_date))
if not lower_date.empty:
    print(lower_date[['order_purchase_timestamp', 'order_delivered_customer_date']])

delivered_null_date = df_orders[(df_orders['order_status'] == 'delivered') & (df_orders['order_delivered_customer_date'].isna())]
print("\nDelivered orders missing 'order_delivered_customer_date':", len(delivered_null_date))
print(delivered_null_date[['order_id', 'order_status', 'order_purchase_timestamp', 'order_delivered_customer_date']])
