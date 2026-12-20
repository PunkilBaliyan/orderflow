
-- Makes the database BIG so that indexes matter:
-- +20,000 customers, +400,000 orders, +800,000 order lines.
-- Run it ONLY on a throw-away copy (orderflow_perf), never on normal dev database.
-- Order: schema.sql, then seed.sql, then this file.

BEGIN;

SELECT setseed(0.42);

INSERT INTO customers (email, full_name, created_at)
SELECT 'bulk' || n || '@example.com',
       'Bulk Customer ' || n,
       NOW() - INTERVAL '400 days'
FROM generate_series(1, 20000) AS n;

INSERT INTO orders (customer_id, status, placed_at)
SELECT 1 + floor(random() * (SELECT COUNT(*) FROM customers))::int,
       (ARRAY['SHIPPED', 'SHIPPED', 'SHIPPED', 'PAID', 'CANCELLED'])[1 + floor(random() * 5)::int],
       NOW() - random() * INTERVAL '365 days'
FROM generate_series(1, 400000);

-- two different products per new order (the 13 step guarantees they differ)
INSERT INTO order_items (order_id, product_id, quantity, unit_price)
SELECT o.id,
       p.id,
       1 + (o.id % 3)::int,
       p.price
FROM orders o
CROSS JOIN generate_series(1, 2) AS line
JOIN products p ON p.id = 1 + (o.id * 7 + line * 13) % 50
WHERE o.id > 1000;

UPDATE orders
SET total = t.total
FROM (
    SELECT order_id, SUM(quantity * unit_price) AS total
    FROM order_items
    WHERE order_id > 1000
    GROUP BY order_id
) AS t
WHERE orders.id = t.order_id
  AND orders.id > 1000;

COMMIT;
ANALYZE;

SELECT 'customers' AS table_name, COUNT(*) AS row_count FROM customers
UNION ALL SELECT 'orders', COUNT(*) FROM orders
UNION ALL SELECT 'order_items', COUNT(*) FROM order_items;

-- how to run
-- psql "postgresql://postgres:postgres@localhost:5432/postgres" -c "CREATE DATABASE orderflow_perf;"
-- export PERF_URL="postgresql://postgres:postgres@localhost:5432/orderflow_perf"
-- psql "$PERF_URL" -v ON_ERROR_STOP=1 -f sql/schema.sql
-- psql "$PERF_URL" -v ON_ERROR_STOP=1 -f sql/seed.sql
-- psql "$PERF_URL" -v ON_ERROR_STOP=1 -f sql/perf_data.sql
