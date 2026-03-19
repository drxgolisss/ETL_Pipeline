-- Analytics queries for ETL portfolio project

-- 1) Total revenue overall
SELECT
    SUM(revenue) AS total_revenue,
    COUNT(*) AS total_orders
FROM orders;

-- 2) Revenue by month
SELECT
    STRFTIME('%Y-%m', order_date) AS year_month,
    SUM(revenue) AS revenue
FROM orders
GROUP BY year_month
ORDER BY year_month;

-- 3) Top categories by revenue
SELECT
    p.category,
    SUM(o.revenue) AS total_revenue,
    COUNT(*) AS order_count
FROM orders o
JOIN products p ON o.product_id = p.product_id
GROUP BY p.category
ORDER BY total_revenue DESC;

-- 4) Top regions by number of orders
SELECT
    region,
    COUNT(*) AS order_count,
    SUM(revenue) AS total_revenue
FROM orders
GROUP BY region
ORDER BY order_count DESC;

-- 5) Average order value (AOV)
SELECT
    AVG(revenue) AS avg_order_value,
    MIN(revenue) AS min_order_value,
    MAX(revenue) AS max_order_value
FROM orders;

-- 6) Top customers by spending
SELECT
    c.customer_id,
    c.customer_name,
    SUM(o.revenue) AS total_spent,
    COUNT(o.order_id) AS order_count
FROM orders o
JOIN customers c ON o.customer_id = c.customer_id
GROUP BY c.customer_id, c.customer_name
ORDER BY total_spent DESC
LIMIT 5;
