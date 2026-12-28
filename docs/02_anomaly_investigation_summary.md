# Phase 1B: Anomaly Investigation & Summary Statistics

This document records the findings from `02_anomaly_investigation.py`, which investigated the structural discrepancies surfaced during initial schema profiling and computed descriptive statistics across all raw tables.

## 1. Missing Category Translations (`products`)
* **Finding:** 13 products belong to two Portuguese categories absent from `product_category_name_translation.csv`:
  * `portateis_cozinha_e_preparadores_de_alimentos` (`10` products)
  * `pc_gamer` (`3` products)
* **Resolution:** Explicitly mapped to `kitchen_and_food_preparers` and `pc_gamer` during the Python ETL transformation step so no valid category becomes `NULL` after joining.

## 2. Orders Without Line Items (`orders` vs. `order_items`)
* **Finding:** `775` orders in `olist_orders_dataset.csv` have no corresponding rows in `olist_order_items_dataset.csv`.
* **Resolution:** Inspected their lifecycle status distribution in Phase 2 (`03_business_rule_validation.py`) to confirm whether they represent failed/canceled transactions rather than orphaned data.

## 3. Multi-Order Reviews (`order_reviews`)
* **Finding:** Sorting records with non-unique `review_id` values confirmed that identical `review_id` strings and customer comments appear across distinct `order_id`s (e.g., `00130cbe1f9d422698c812ed8ded1919`). In Olist's marketplace model, a single customer checkout containing items from multiple sellers generates separate `order_id`s that share one customer survey.
* **Resolution:** Modeled `order_reviews` with a composite primary key `(review_id, order_id)` in SQLite and pre-aggregated scores by `order_id` in SQL/DAX to prevent fan-out duplication.

## 4. Descriptive Statistics & Range Audits (`.describe()`)
* **Dataset Time Span:** `2016-09-04 21:15:19` to `2018-10-17 17:30:18` (`99,441` orders; `96,478` with status `delivered`).
* **ZIP Code Prefix Truncation:** Minimum values in `customers` (`1003`), `sellers` (`1001`), and `geolocation` (`1001`) confirm that leading zeros were stripped during integer parsing. Zero-padded to 5-character strings (`zfill(5)`) in ETL.
* **Geolocation Coordinate Outliers:** Latitude ranges from `-36.61` to `45.07` and longitude from `-101.47` to `121.11`, confirming coordinates outside Brazilian territory. Filtered to valid Brazilian geographic bounds (`lat`: `-34` to `6`, `lng`: `-75` to `-34`) and aggregated by median coordinates per ZIP prefix.
* **Order Items (`112,650` rows):** Item prices range from `0.85` to `6,735.00` BRL (mean `120.65`, median `74.99`) with zero negative/free items; freight ranges from `0.00` to `409.68` BRL; maximum basket size is `21` items per order.
* **Order Payments (`103,886` rows):** Up to `29` sequential payments and `24` installments per order. Minimum `payment_value` (`0.00`) and `payment_installments` (`0`) flagged for targeted validation in Phase 2.
* **Order Reviews (`99,224` rows):** Scores range from `1` to `5` with a mean of `4.09` and median of `5.0`.
* **Products (`32,951` rows):** `610` products lack category/name/description/photo metadata (`32,341` populated), and `2` products lack physical weight/dimensions (`32,949` populated). Minimum `product_weight_g` is `0.0` g, flagged for Phase 2 inspection.
