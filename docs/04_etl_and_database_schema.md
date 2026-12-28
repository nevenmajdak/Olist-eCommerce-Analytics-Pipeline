# Phase 3: ETL Pipeline & Relational Database Schema (`ecommerce.db`)

This document describes the cleaning transformations, relational schema design, and post-load reconciliation executed by `04_etl_load.py`, `01_create_schema.sql`, and `02_create_views.sql`.

## 1. Data Cleaning & Transformation Rules
1. **Geolocation Compression & Coordinate Filtering:**
   * Removed `261,831` exact duplicate rows (`1,000,163` -> `738,332` rows).
   * Filtered coordinates to valid Brazilian territory (`lat`: `-34` to `6`, `lng`: `-74` to `-34`).
   * Zero-padded ZIP code prefixes to 5 characters (`zfill(5)`) and aggregated to **1 row per ZIP prefix** (`19,010` unique prefixes) using median latitude/longitude.
2. **Postal Code Standardization (`customers` & `sellers`):**
   * Converted `customer_zip_code_prefix` and `seller_zip_code_prefix` to zero-padded 5-character strings (`zfill(5)`) to preserve leading zeros (e.g., `01001` in São Paulo).
3. **Product Category Translation & Schema Cleanup (`products`):**
   * Imputed `610` `NULL` values in `product_category_name` as `'Unknown'`.
   * Appended missing English mappings for `pc_gamer` (`pc_gamer`), `portateis_cozinha_e_preparadores_de_alimentos` (`kitchen appliances and food prep`), and `Unknown` (`Unknown`), resulting in `0` unmapped English categories.
   * Corrected raw source column typos (`product_name_lenght` -> `product_name_length`, `product_description_lenght` -> `product_description_length`).
4. **ISO-8601 Timestamp Normalization:**
   * Standardized all timestamp fields across `orders`, `order_items`, and `order_reviews` into `YYYY-MM-DD HH:MM:SS` strings, converting `NaT` values to SQL `NULL`.

## 2. Relational Schema & Integrity Controls
* **Foreign Key Enforcement:** Enabled via `PRAGMA foreign_keys = ON;`. Dimension tables (`geolocation`, `customers`, `sellers`, `products`) are created and populated before fact tables (`orders`, `order_items`, `order_payments`, `order_reviews`).
* **Composite Primary Keys:** Configured on `order_items (order_id, order_item_id)`, `order_payments (order_id, payment_sequential)`, and `order_reviews (review_id, order_id)` to prevent duplicate insertion and accurately model multi-order reviews.
* **Performance Indexes:** Added 6 indexes on foreign keys and `order_purchase_timestamp` to accelerate analytical joins and time-series queries.

## 3. Post-Load Row Reconciliation

| SQLite Table | Raw CSV Rows | Loaded SQLite Rows | Status |
| :--- | ---: | ---: | :--- |
| `geolocation` | 1,000,163 | 19,010 | Deduplicated & aggregated to unique ZIP prefixes |
| `customers` | 99,441 | 99,441 | Exact match (`0` dropped) |
| `sellers` | 3,095 | 3,095 | Exact match (`0` dropped) |
| `products` | 32,951 | 32,951 | Exact match (`0` unmapped categories) |
| `orders` | 99,441 | 99,441 | Exact match (`0` dropped) |
| `order_items` | 112,650 | 112,650 | Exact match (`0` dropped) |
| `order_payments` | 103,886 | 103,886 | Exact match (`0` dropped) |
| `order_reviews` | 99,224 | 99,224 | Exact match (`0` dropped) |

## 4. Analytical SQL Views (`02_create_views.sql`)
* `vw_sales_summary`: Monthly KPIs (`total_orders`, `product_revenue`, `freight_revenue`, `total_gmv`, `avg_order_value`) excluding `canceled` and `unavailable` orders.
* `vw_category_performance`: English category revenue, volume, and average review score (pre-aggregated by `order_id` in a CTE to prevent multi-item fan-out).
* `vw_delivery_performance`: State-level actual vs. estimated delivery days and late delivery percentages across valid `delivered` orders.
