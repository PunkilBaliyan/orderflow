# OrderFlow query performance

# OrderFlow query performance

## Setup
PostgreSQL 16 in Docker. orderflow_perf database: 401,000 orders, 802,027 order lines,
20,200 customers. Times are the median of several runs after a warm-up run.

## All 12 queries before any index
Time: 163.274 ms
Time: 127.327 ms
Time: 390.188 ms
Time: 419.499 ms
Time: 2.669 ms
Time: 610.356 ms
Time: 382.506 ms
Time: 3014.876 ms (00:03.015)
Time: 260.391 ms
Time: 569.498 ms
Time: 166.425 ms
Time: 214.770 ms

## Fixed by an index
### 1. Latest orders of a customer
Query: SELECT * FROM orders WHERE customer_id = 42 ORDER BY placed_at DESC LIMIT 10;
Before: Parallel Seq Scan on orders, Sort. 25.5 ms.
Index: CREATE INDEX idx_orders_customer_placed ON orders (customer_id, placed_at DESC);
After: Index Scan, no sort. 0.16 ms (about 300x).
Why: (your explanation)

### 2. Q9 running total this month  (260 ms -> 114 ms)
### 3. Q10 rolling average  (569 ms -> 530 ms)
(same layout: before plan, index, after plan, why)

## Queries an index cannot fix
Q8, Q6, Q4: they read most of both big tables, so a Seq Scan is the right plan.
I tried four indexes and none helped. (Optional: the Q8 rewrite, 589 -> 339 ms.)

## What indexes cost
24 MB and 17 MB of disk; inserting 100,000 orders went from 487 ms to 944 ms.

## All 12 quaries after any index
Time: 620.714 ms
Time: 135.253 ms
Time: 313.492 ms
Time: 290.205 ms
Time: 3.865 ms
Time: 398.366 ms
Time: 298.356 ms
Time: 2536.533 ms (00:02.537)
Time: 114.227 ms
Time: 530.635 ms
Time: 281.905 ms
Time: 295.471 ms
command to chechk performance :- psql "$PERF_URL" -c '\timing on' -f sql/queries.sql | grep '^Time'
