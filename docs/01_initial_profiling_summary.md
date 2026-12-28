# Phase 1A: Initial Dataset Inventory & Schema Profiling

This document summarizes the automated schema and completeness audit produced by `01_initial_profiling.py` across all 9 raw CSV files of the Olist Brazilian E-Commerce dataset.

## 1. Raw Dataset Inventory

| Raw File | Rows | Columns | Exact Duplicates | Primary Key Candidate |
| :--- | ---: | ---: | ---: | :--- |
| `olist_customers_dataset.csv` | 99,441 | 5 | 0 | `customer_id` |
| `olist_geolocation_dataset.csv` | 1,000,163 | 5 | 261,831 | None (requires aggregation) |
| `olist_order_items_dataset.csv` | 112,650 | 7 | 0 | `(order_id, order_item_id)` |
| `olist_order_payments_dataset.csv` | 103,886 | 5 | 0 | `(order_id, payment_sequential)` |
| `olist_order_reviews_dataset.csv` | 99,224 | 7 | 0 | `(review_id, order_id)` |
| `olist_orders_dataset.csv` | 99,441 | 8 | 0 | `order_id` |
| `olist_products_dataset.csv` | 32,951 | 9 | 0 | `product_id` |
| `olist_sellers_dataset.csv` | 3,095 | 4 | 0 | `seller_id` |
| `product_category_name_translation.csv` | 71 | 2 | 0 | `product_category_name` |

## 2. Key Structural & Quality Findings (Triggers for Deep-Dive Validation)

1. **Massive Redundancy in Geolocation (`olist_geolocation_dataset.csv`):**
   * Contains `261,831` exact duplicate rows (`26.18%` of the table) and `19,015` unique ZIP prefixes across `1,000,163` records. Cannot be joined directly to customers or sellers without deduplication and aggregation to 1 row per ZIP prefix.
2. **ZIP Code Prefix Data Type Mismatch:**
   * `customer_zip_code_prefix`, `seller_zip_code_prefix`, and `geolocation_zip_code_prefix` were inferred as `int64`, stripping leading zeros from Brazilian 5-digit postal codes.
3. **Unmatched Order Counts Across Related Tables (`99,441` total orders):**
   * `order_items` covers `98,666` unique `order_id`s (`775` orders have no line items).
   * `order_payments` covers `99,440` unique `order_id`s (`1` order has no payment record).
   * `order_reviews` covers `98,673` unique `order_id`s, and `review_id` has only `98,410` unique values across `99,224` rows (indicating multi-order reviews).
4. **Category Translation Gap (`products` vs. `translation`):**
   * `products` contains `73` unique `product_category_name` values, whereas `product_category_name_translation.csv` contains only `71` rows (`2` Portuguese categories lack English translations).
5. **Missing Values & Column Naming Typos:**
   * `orders`: Missing timestamps align with order lifecycle stages (`0.16%` in `order_approved_at`, `1.79%` in `order_delivered_carrier_date`, `2.98%` in `order_delivered_customer_date`).
   * `products`: Exactly `610` products (`1.85%`) are missing category, name length, description length, and photo quantity; `2` products (`0.01%`) are missing physical dimensions and weight. Column names `product_name_lenght` and `product_description_lenght` contain spelling typos.
   * `order_reviews`: `88.34%` missing comment titles and `58.70%` missing comment messages (expected for optional text fields; `review_score` is `100%` populated).

## 3. Next Step
These anomalies were investigated programmatically in `02_anomaly_investigation.py` and `03_business_rule_validation.py` before defining the SQLite schema and ETL pipeline.
