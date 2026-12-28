# Phase 2: Business Rule Validation & Data Integrity Checks

This document summarizes the targeted validation rules executed in `03_business_rule_validation.py` to define revenue inclusion criteria, payment edge cases, product catalog anomalies, and delivery lead-time rules.

## 1. Orders Without Line Items (`775` Orders)
* **Finding:** All `775` orders in `olist_orders_dataset.csv` that lack line items in `olist_order_items_dataset.csv` fall into non-completed lifecycle states:
  * `unavailable`: `603`
  * `canceled`: `164`
  * `created`: `5`
  * `invoiced`: `2`
  * `shipped`: `1`
* **Business Rule:** Completed and active sales KPIs (`Product Revenue`, `Freight Revenue`, `Total GMV`, `AOV`, and `Valid Orders`) are calculated from `order_items` joined to `orders` while excluding `canceled` and `unavailable` statuses (`98,199` valid orders).

## 2. Zero-Value and Zero-Installment Payments (`11` Records)
* **Finding:** Out of `103,886` payment rows, `11` records contain either `payment_value == 0` or `payment_installments == 0`:
  * `voucher`: `6` (zero-value voucher adjustments)
  * `not_defined`: `3` (unclassified zero-value rows)
  * `credit_card`: `2` (`0` installment count recorded)
* **Business Rule:** Retained in `order_payments` to preserve exact order-level payment reconciliation (`103,886` rows), while operational sales revenue is sourced from `order_items` (`price` and `freight_value`) rather than payment transactions.

## 3. Zero-Weight and Missing-Dimension Products (`6` Records)
* **Finding:** Only `6` out of `32,951` products exhibit zero or missing weight:
  * `4` products in `cama_mesa_banho` (`bed_bath_table`) have `product_weight_g == 0.0`.
  * `2` products with missing category metadata (`NaN`) also have `NaN` weight and dimensions.
* **Business Rule:** Physical dimension attributes are preserved as `NULL` / `0.0` without artificial imputation so logistics weight/volume distributions remain undistorted.

## 4. Delivery Timestamp Chronology & Completeness (`2,965` Nulls)
* **Finding:**
  * `0` records have `order_delivered_customer_date < order_purchase_timestamp`, confirming chronological integrity across all timestamped deliveries.
  * `2,965` orders have a `NULL` `order_delivered_customer_date` (mostly undelivered orders in `shipped`, `canceled`, `unavailable`, or `invoiced` states).
  * `8` orders are marked with `order_status == 'delivered'` despite having a `NULL` `order_delivered_customer_date`.
* **Business Rule:** Delivery lead-time (`Avg Delivery Days`) and SLA compliance (`Late Delivery %`) metrics strictly filter for `order_status = 'delivered' AND order_delivered_customer_date IS NOT NULL` (`96,470` valid delivered orders), preventing `NULL` date arithmetic errors.
