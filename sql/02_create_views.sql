-- Drop existing analytical views before recreating them
DROP VIEW IF EXISTS vw_sales_summary;
DROP VIEW IF EXISTS vw_category_performance;
DROP VIEW IF EXISTS vw_delivery_performance;

-- 1. Monthly sales performance summary (excludes canceled and unavailable orders)
CREATE VIEW vw_sales_summary AS
SELECT 
    STRFTIME('%Y-%m', o.order_purchase_timestamp) AS yr_mon,
    COUNT(DISTINCT o.order_id) AS total_orders,
    ROUND(SUM(oi.price), 2) AS product_revenue,
    ROUND(SUM(oi.freight_value), 2) AS freight_revenue,
    ROUND(SUM(oi.price + oi.freight_value), 2) AS total_gmv,
    ROUND(SUM(oi.price) / COUNT(DISTINCT o.order_id), 2) AS avg_order_value
FROM orders AS o
INNER JOIN order_items AS oi ON o.order_id = oi.order_id
WHERE o.order_status NOT IN ('canceled', 'unavailable')
GROUP BY yr_mon
ORDER BY yr_mon;

-- 2. Product category revenue and review score performance (pre-aggregates reviews to avoid fan-out)
CREATE VIEW vw_category_performance AS
WITH order_reviews_agg AS (
    SELECT
        r.order_id,
        AVG(r.review_score) AS avg_score
    FROM order_reviews AS r
    GROUP BY r.order_id
)
SELECT
    p.product_category_name_english AS category,
    COUNT(DISTINCT oi.order_id) AS total_orders,
    COUNT(oi.order_item_id) AS items_sold,
    ROUND(SUM(oi.price), 2) AS product_revenue,
    ROUND(AVG(ora.avg_score), 2) AS avg_review_score
FROM order_items AS oi
INNER JOIN orders AS o ON oi.order_id = o.order_id
INNER JOIN products AS p ON oi.product_id = p.product_id
LEFT JOIN order_reviews_agg AS ora ON o.order_id = ora.order_id
WHERE o.order_status NOT IN ('canceled', 'unavailable')
GROUP BY p.product_category_name_english
ORDER BY product_revenue DESC;

-- 3. State-level delivery lead time and SLA compliance (delivered orders with valid delivery timestamps)
CREATE VIEW vw_delivery_performance AS
SELECT
    c.customer_state,
    COUNT(o.order_id) AS total_delivered_orders,
    ROUND(AVG(julianday(o.order_delivered_customer_date) - julianday(o.order_purchase_timestamp)), 2) AS avg_delivery_days,
    ROUND(AVG(julianday(o.order_estimated_delivery_date) - julianday(o.order_purchase_timestamp)), 2) AS avg_estimated_days,
    SUM(CASE WHEN o.order_delivered_customer_date > o.order_estimated_delivery_date THEN 1 ELSE 0 END) AS late_deliveries,
    ROUND(AVG(julianday(o.order_delivered_customer_date) > julianday(o.order_estimated_delivery_date)) * 100, 2) AS late_delivery_pct
FROM orders AS o
INNER JOIN customers AS c ON o.customer_id = c.customer_id
WHERE o.order_status = 'delivered' 
  AND o.order_delivered_customer_date IS NOT NULL
GROUP BY c.customer_state
ORDER BY total_delivered_orders DESC;
