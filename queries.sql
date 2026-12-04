-- 1. Total Daily Revenue
SELECT
    DATE(order_date) AS sales_date,
    ROUND(SUM(total_amount), 2) AS daily_revenue
FROM sales
GROUP BY DATE(order_date)
ORDER BY sales_date;


-- 2. Top-Selling Product Categories
SELECT
    category_name,
    SUM(quantity) AS total_sold
FROM sales
GROUP BY category_name
ORDER BY total_sold DESC;


-- 3. Sales by Region
SELECT
    region,
    ROUND(SUM(total_amount), 2) AS revenue
FROM sales
GROUP BY region
ORDER BY revenue DESC;


-- 4. Overall Business KPIs
SELECT
    ROUND(SUM(total_amount), 2) AS total_revenue,
    COUNT(DISTINCT order_id) AS total_orders,
    COUNT(DISTINCT customer_id) AS total_customers
FROM sales;

-- 5. User Conversion Rate
SELECT
    COUNT(DISTINCT v.customer_id) AS total_visitors,
    COUNT(DISTINCT s.customer_id) AS converted_visitors,
    ROUND(
        100.0 * COUNT(DISTINCT s.customer_id) /
        NULLIF(COUNT(DISTINCT v.customer_id), 0), 2
    ) AS conversion_rate
FROM visitors v
LEFT JOIN sales s
    ON v.customer_id = s.customer_id;