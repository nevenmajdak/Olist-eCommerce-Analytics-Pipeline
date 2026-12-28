# Phase 4: BI Export Layer & Star Schema Ingestion

This document describes the automated export script (`05_export_for_bi.py`) that extracts normalized tables and pre-aggregated SQL views from `ecommerce.db` into flat CSV files for ingestion into Excel Power Query / Power Pivot and Power BI.

## 1. Export Configuration & Compatibility
* **Output Location:** `data/bi_export/`
* **Formatting Standard:** UTF-8 with BOM (`utf-8-sig`), semicolon delimiter (`;`), and comma decimal separator (`,`) to ensure seamless regional parsing in European Excel / Power Query locales without requiring third-party SQLite ODBC drivers.
* **Power BI Note:** Power BI Desktop can ingest these exported CSV files directly (by specifying semicolon delimiter and European locale in Power Query) or connect live to `ecommerce.db` via an installed SQLite ODBC driver.

## 2. Exported Datasets Summary

### A. Core Fact & Dimension Tables (Star Schema Model)

| Exported File | Rows | Columns | Role in BI Data Model |
| :--- | ---: | ---: | :--- |
| `orders.csv` | 99,441 | 8 | Central Order Header / Lifecycle Fact Table |
| `order_items.csv` | 112,650 | 7 | Primary Line-Item Sales Fact Table (`price`, `freight_value`) |
| `order_payments.csv` | 103,886 | 5 | Payment Method & Installment Fact Table |
| `order_reviews.csv` | 99,224 | 7 | Customer Satisfaction Fact Table (`review_score`) |
| `customers.csv` | 99,441 | 5 | Customer Dimension (`customer_state`, `customer_city`) |
| `products.csv` | 32,951 | 10 | Product Dimension (`product_category_name_english`) |
| `sellers.csv` | 3,095 | 4 | Seller Dimension (`seller_state`, `seller_city`) |
| `geolocation.csv` | 19,010 | 5 | Deduplicated ZIP Prefix Coordinate Lookup (`lat`, `lng`) |

### B. Pre-Aggregated Analytical Views (Validation & Summary Layer)

| Exported View | Rows | Columns | Purpose |
| :--- | ---: | ---: | :--- |
| `vw_sales_summary.csv` | 24 | 6 | Monthly trend validation (`yr_mon`, `total_orders`, `product_revenue`, `total_gmv`, `avg_order_value`) |
| `vw_category_performance.csv` | 74 | 5 | Category-level revenue, volume, and fan-out-free average review score |
| `vw_delivery_performance.csv` | 27 | 6 | State-level delivery lead-time and SLA late delivery rate benchmark |

## 3. Next Step
These exported tables feed the Excel Power Query & Power Pivot workbook (`olist_ecommerce_dashboard.xlsx`), where DAX measures and interactive pivot charts validate and visualize the SQL KPIs.
