-- OrderFlow: 12 business questions.
-- "Revenue" counts only orders with status PAID or SHIPPED.
-- Run with:  psql "$DATABASE_URL" -f sql/queries.sql


-- Q1. Top 10 products by revenue in the last 30 days
SELECT   p.id,
         p.name,
         SUM(oi.quantity*oi.unit_price) AS revenue
FROM order_items oi
JOIN orders o ON o.id = oi.order_id
JOIN products p ON p.id = oi.product_id
WHERE o.status IN ('PAID', 'SHIPPED')
    AND o.placed_at >= NOW() - INTERVAL '30 days'
GROUP BY p.id, p.name
ORDER BY revenue DESC
LIMIT 10;

-- Q2. Customers who have never placed an order
SELECT c.id,
       c.full_name,
       c.email
FROM customers c
LEFT JOIN orders o ON o.customer_id = c.id
WHERE o.id IS NULL
ORDER BY c.id;

--Q3. Month-over-month revenue with percentage change
WITH monthly AS (
    SELECT date_trunc('month', placed_at)::date AS month,
            SUM(total)                          AS revenue
    FROM orders
    WHERE status IN ('PAID', 'SHIPPED')
    GROUP BY month
),
with_previous AS(
    SELECT month,
            revenue,
            LAG(revenue) OVER (ORDER BY month) AS previous_revenue
    from monthly
)
SELECT month,
        revenue,
        previous_revenue,
        ROUND(100.0 * (revenue -previous_revenue)/previous_revenue,1) AS pct_change
FROM with_previous
ORDER BY month;

--Q4. Average order value: first-time vs repeat customers
WITH order_counts AS(
    SELECT customer_id,
        COUNT(*) AS order_count
    FROM ORDERS
    WHERE status IN ('PAID', 'SHIPPED')
    GROUP BY customer_id
)
SELECT CASE WHEN oc.order_count =1 THEN 'first-time' ELSE 'repeat' END AS segment,
        COUNT(*)        AS orders,
        ROUND(AVG(o.total), 2) AS avg_order_value
FROM orders o
JOIN order_counts oc ON oc.customer_id = o.customer_id
WHERE o.status IN ('PAID','SHIPPED')
GROUP BY segment
ORDER BY segment;

-- Q5. Products that have been out of stock

SELECT p.id,
p.name,
p.category,
COUNT(*)                AS times_out_of_stock,
MAX(m.created_at)::date AS last_time
FROM stock_movements m
JOIN products p ON p.id = m.product_id
where m.stock_after=0
GROUP BY p.id, p.name,p.category
ORDER BY times_out_of_stock DESC, p.id;

-- Q6. Top 3 products by revenue in each category

WITH product_revenue AS(
     SELECT p.id,
            p.category,
            p.name,
            SUM(oi.quantity* oi.unit_price) AS revenue
    FROM order_items oi
    JOIN orders o ON o.id = oi.order_id
    JOIN products p ON p.id = oi.product_id
    WHERE o.status IN ('PAID', 'SHIPPED')
    GROUP BY p.id, p.category, p.name
),
ranked AS (
    SELECT category,
        name,
        revenue,
        ROW_NUMBER() OVER (PARTITION BY category ORDER BY revenue DESC) AS rank_in_category
    FROM product_revenue
)
SELECT category,
        rank_in_category,
        name,
        revenue
FROM ranked
WHERE rank_in_category <= 3
ORDER BY category, rank_in_category;

-- Q7. Customers who spent more than the average customers

WITH customer_spend AS (
    SELECT customer_id,
           SUM(total) AS lifetime_spend
    FROM orders
    WHERE status IN ('PAID', 'SHIPPED')
    GROUP BY customer_id
)
SELECT c.id,
       c.full_name,
       cs.lifetime_spend
FROM customer_spend cs
JOIN customers c ON c.id = cs.customer_id
WHERE cs.lifetime_spend > (SELECT AVG(lifetime_spend) FROM customer_spend)
ORDER BY cs.lifetime_spend DESC;

-- Q8. Orders with more than 5 different products

SELECT o.id AS order_id,
        c.full_name,
        o.status,
        COUNT(*) AS products,
        o.total
FROM orders o
JOIN order_items oi ON oi.order_id = o.id
JOIN customers c ON c.id = o.customer_id
GROUP BY o.id, c.full_name, o.status, o.total
HAVING COUNT(*)>5
ORDER BY products DESC, o.id;

-- Q9. Daily running total of revenue for the current month
WITH daily AS (
    SELECT placed_at::date AS day,
           SUM(total)      AS revenue
    FROM orders
    WHERE status IN ('PAID', 'SHIPPED')
      AND placed_at >= date_trunc('month', NOW())
    GROUP BY day
)
SELECT day,
       revenue,
       SUM(revenue) OVER (ORDER BY day) AS running_total
FROM daily
ORDER BY day;

-- Q10. 7-day rolling average of the daily order count (the latest 14 days are shown)
WITH days AS (
    SELECT d::date AS day
    FROM generate_series(
             (SELECT MIN(placed_at)::date FROM orders),
             (SELECT MAX(placed_at)::date FROM orders),
             INTERVAL '1 day') AS d
),
daily AS (
    SELECT days.day,
           COUNT(o.id) AS orders
    FROM days
    LEFT JOIN orders o ON o.placed_at::date = days.day
    GROUP BY days.day
)
SELECT day,
       orders,
       ROUND(AVG(orders) OVER (ORDER BY day ROWS BETWEEN 6 PRECEDING AND CURRENT ROW), 2) AS rolling_7d_avg
FROM daily
ORDER BY day DESC
LIMIT 14;

-- Q11. Repeat purchase rate: share of customers with 2 or more orders
WITH order_counts AS (
    SELECT customer_id, COUNT(*) AS order_count
    FROM orders
    WHERE status IN ('PAID', 'SHIPPED')
    GROUP BY customer_id
)
SELECT COUNT(*)                                 AS customers,
       COUNT(*) FILTER (WHERE order_count >= 2) AS repeat_customers,
       ROUND(100.0 * COUNT(*) FILTER (WHERE order_count >= 2) / COUNT(*), 1) AS repeat_rate_pct
FROM order_counts;

-- Q12. The single busiest hour of the day across all orders (hours are in UTC)
SELECT EXTRACT(hour FROM placed_at)::int AS hour,
       COUNT(*)                          AS orders
FROM orders
GROUP BY hour
ORDER BY orders DESC, hour
LIMIT 1;
