-- OrderFlow seed data: 50 products, 200 customers, 1000 orders, with realistic skew.
-- Safe to re-run: it empties the tables first.
-- Run it with:  psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f sql/seed.sql

BEGIN;

TRUNCATE stock_movements, order_items, orders, products, customers RESTART IDENTITY CASCADE;

SELECT setseed(0.42);  -- makes random() repeatable: same seed, same data every run

-- 1. Products: a fixed catalogue of 50 (5 categories x 10)
INSERT INTO products (sku, name, category, price)
VALUES
    ('SKU00001', 'Wireless Mouse',               'electronics',  799.00),
    ('SKU00002', 'USB-C Charger',                'electronics', 1299.00),
    ('SKU00003', 'Bluetooth Speaker',            'electronics', 2499.00),
    ('SKU00004', 'Noise-Cancelling Headphones',  'electronics', 5999.00),
    ('SKU00005', 'Power Bank 20000mAh',          'electronics', 1899.00),
    ('SKU00006', 'Mechanical Keyboard',          'electronics', 3499.00),
    ('SKU00007', 'Webcam 1080p',                 'electronics', 2199.00),
    ('SKU00008', 'Smart Watch',                  'electronics', 4999.00),
    ('SKU00009', 'Portable SSD 1TB',             'electronics', 6499.00),
    ('SKU00010', 'LED Desk Lamp',                'electronics', 1199.00),
    ('SKU00011', 'Python Crash Course',          'books',        699.00),
    ('SKU00012', 'Clean Code',                   'books',        799.00),
    ('SKU00013', 'The Pragmatic Programmer',     'books',        749.00),
    ('SKU00014', 'Designing Data-Intensive Apps','books',       1499.00),
    ('SKU00015', 'Atomic Habits',                'books',        399.00),
    ('SKU00016', 'Deep Work',                    'books',        449.00),
    ('SKU00017', 'The Alchemist',                'books',        299.00),
    ('SKU00018', 'Sapiens',                      'books',        499.00),
    ('SKU00019', 'Rich Dad Poor Dad',            'books',        299.00),
    ('SKU00020', 'Thinking, Fast and Slow',      'books',        549.00),
    ('SKU00021', 'Cotton Bedsheet Set',          'home',        1499.00),
    ('SKU00022', 'Memory Foam Pillow',           'home',         999.00),
    ('SKU00023', 'Ceramic Dinner Set',           'home',        2799.00),
    ('SKU00024', 'Steel Water Bottle',           'home',         499.00),
    ('SKU00025', 'Non-stick Frying Pan',         'home',         899.00),
    ('SKU00026', 'Air Fryer',                    'home',        5499.00),
    ('SKU00027', 'Wall Clock',                   'home',         649.00),
    ('SKU00028', 'Cushion Cover Pack',           'home',         599.00),
    ('SKU00029', 'Storage Organizer',            'home',         799.00),
    ('SKU00030', 'Table Fan',                    'home',        1999.00),
    ('SKU00031', 'Cotton T-Shirt',               'clothing',     499.00),
    ('SKU00032', 'Slim Fit Jeans',               'clothing',    1799.00),
    ('SKU00033', 'Hooded Sweatshirt',            'clothing',    1499.00),
    ('SKU00034', 'Running Shorts',               'clothing',     699.00),
    ('SKU00035', 'Formal Shirt',                 'clothing',    1299.00),
    ('SKU00036', 'Winter Jacket',                'clothing',    3499.00),
    ('SKU00037', 'Wool Socks 3-Pack',            'clothing',     349.00),
    ('SKU00038', 'Leather Belt',                 'clothing',     899.00),
    ('SKU00039', 'Canvas Sneakers',              'clothing',    1999.00),
    ('SKU00040', 'Baseball Cap',                 'clothing',     399.00),
    ('SKU00041', 'Yoga Mat',                     'sports',       899.00),
    ('SKU00042', 'Dumbbell Set 10kg',            'sports',      2499.00),
    ('SKU00043', 'Skipping Rope',                'sports',       249.00),
    ('SKU00044', 'Football Size 5',              'sports',      1199.00),
    ('SKU00045', 'Badminton Racket',             'sports',      1499.00),
    ('SKU00046', 'Resistance Bands',             'sports',       599.00),
    ('SKU00047', 'Cycling Gloves',               'sports',       549.00),
    ('SKU00048', 'Protein Shaker',               'sports',       349.00),
    ('SKU00049', 'Cricket Bat',                  'sports',      2999.00),
    ('SKU00050', 'Gym Duffel Bag',               'sports',      1299.00);

-- 2. Customers: 200 random names, all created 1 to 2 years ago
INSERT INTO customers (email, full_name, created_at)
SELECT lower(first_name || '.' || last_name || n) || '@example.com',
       first_name || ' ' || last_name,
       NOW() - INTERVAL '1 day' * (365 + floor(random() * 365))
FROM (
    SELECT n,
           (ARRAY['Aarav','Vivaan','Aditya','Arjun','Ishaan','Kabir','Rohan','Sai','Vihaan','Reyansh',
                  'Ananya','Diya','Isha','Kavya','Meera','Neha','Priya','Riya','Saanvi','Tara']
           )[1 + floor(random() * 20)::int] AS first_name,
           (ARRAY['Sharma','Verma','Gupta','Singh','Kumar','Patel','Reddy','Nair','Iyer','Mehta',
                  'Joshi','Chauhan','Malhotra','Bansal','Agarwal','Kapoor','Khanna','Bhatia','Saxena','Tyagi']
           )[1 + floor(random() * 20)::int] AS last_name
    FROM generate_series(1, 200) AS n
) AS names;

-- 3. Orders: 1000, skewed towards recent days, evening hours and a few loyal customers
INSERT INTO orders (customer_id, status, placed_at)
SELECT customer_id,
       CASE WHEN days_ago > 10 AND roll < 0.92 THEN 'SHIPPED'
            WHEN days_ago > 10                 THEN 'CANCELLED'
            WHEN roll < 0.20                   THEN 'PENDING'
            WHEN roll < 0.60                   THEN 'PAID'
            WHEN roll < 0.90                   THEN 'SHIPPED'
            ELSE 'CANCELLED'
       END,
       LEAST(
           date_trunc('day', NOW()) - days_ago * INTERVAL '1 day'
               + hour * INTERVAL '1 hour' + random() * INTERVAL '1 hour',
           NOW() - INTERVAL '1 minute')
FROM (
    SELECT 1 + floor(200 * power(random(), 2.4))::int         AS customer_id,
           floor(365 * power(random(), 1.5))::int             AS days_ago,
           CASE WHEN slot < 0.55 THEN 18 + floor(random() * 5)::int
                WHEN slot < 0.85 THEN 11 + floor(random() * 4)::int
                ELSE floor(random() * 24)::int
           END                                                AS hour,
           random()                                           AS roll
    FROM (SELECT random() AS slot FROM generate_series(1, 1000)) AS slots
) AS raw;

-- 4. Order items: 1 to 8 lines per order (mostly 1 or 2), popular products sell more
INSERT INTO order_items (order_id, product_id, quantity, unit_price)
SELECT lines.order_id,
       p.id,
       lines.quantity,
       ROUND(p.price * lines.discount, 2)
FROM (
    SELECT o.id AS order_id,
           1 + (floor(50 * power(random(), 1.7))::int * 17) % 50   AS product_id,
           1 + floor(power(random(), 3) * 4)::int                    AS quantity,
           CASE WHEN random() < 0.2 THEN 0.9 ELSE 1.0 END            AS discount
    FROM (SELECT id, 1 + floor(7 * power(random(), 4))::int AS line_count FROM orders) AS o
    CROSS JOIN generate_series(1, 8) AS line_no
    WHERE line_no <= o.line_count
) AS lines
JOIN products p ON p.id = lines.product_id
ON CONFLICT (order_id, product_id) DO NOTHING;

-- 5. Each order's total = sum of its items
UPDATE orders
SET total = t.total
FROM (
    SELECT order_id, SUM(quantity * unit_price) AS total
    FROM order_items
    GROUP BY order_id
) AS t
WHERE orders.id = t.order_id;

-- 6. Stock history: replay every non-cancelled sale in time order, product by product.
--    We reorder when stock gets low (below 5), but about 1 restock in 5 is "late":
--    that cycle is allowed to run all the way down, so stock can hit zero.
--    A restock gets the same timestamp as the sale that needed it, and is inserted first,
--    so ordering by (created_at, id) always replays events correctly.
--    This DO block is a small program that runs inside the database.
DO $$
DECLARE
    item        RECORD;
    level       INTEGER := 0;
    current_id  BIGINT  := 0;
    run_to_zero BOOLEAN := FALSE;
    restock     INTEGER;
BEGIN
    FOR item IN
        SELECT oi.product_id, oi.quantity, o.id AS order_id, o.placed_at
        FROM order_items oi
        JOIN orders o ON o.id = oi.order_id
        WHERE o.status <> 'CANCELLED'
        ORDER BY oi.product_id, o.placed_at
    LOOP
        IF item.product_id <> current_id THEN   -- we reached the next product
            current_id := item.product_id;
            level := 0;
            run_to_zero := FALSE;
        END IF;

        IF level < item.quantity OR (level - item.quantity < 5 AND NOT run_to_zero) THEN
            restock := GREATEST(item.quantity - level, 0) + 20 + floor(random() * 40)::int;
            level := level + restock;
            run_to_zero := random() < 0.2;
            INSERT INTO stock_movements (product_id, quantity_change, stock_after, reason, created_at)
            VALUES (item.product_id, restock, level, 'RESTOCK', item.placed_at);
        END IF;

        level := level - item.quantity;
        INSERT INTO stock_movements (product_id, order_id, quantity_change, stock_after, reason, created_at)
        VALUES (item.product_id, item.order_id, -item.quantity, level, 'SALE', item.placed_at);
    END LOOP;
END $$;

-- 7. A product's current stock is the stock_after of its latest movement (0 if it has none)
UPDATE products p
SET stock = COALESCE(
    (SELECT m.stock_after
     FROM stock_movements m
     WHERE m.product_id = p.id
     ORDER BY m.created_at DESC, m.id DESC
     LIMIT 1),
    0);

COMMIT;
ANALYZE;

SELECT 'customers' AS table_name, COUNT(*) AS row_count FROM customers
UNION ALL SELECT 'products', COUNT(*) FROM products
UNION ALL SELECT 'orders', COUNT(*) FROM orders
UNION ALL SELECT 'order_items', COUNT(*) FROM order_items
UNION ALL SELECT 'stock_movements', COUNT(*) FROM stock_movements;
