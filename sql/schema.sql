-- OrderFlow schema.
-- WARNING: this script DROPS and recreates every table, so it deletes all the data.
-- Run it with: psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f sql/schema.sql

BEGIN;

DROP TABLE IF EXISTS stock_movements, order_items, orders, products, customers CASCADE;

CREATE TABLE customers(
    id          BIGSERIAL       PRIMARY KEY,
    email       VARCHAR(255)    NOT NULL UNIQUE,
    full_name   VARCHAR(120)    NOT NULL,
    created_at  TIMESTAMPTZ     NOT NULL DEFAULT NOW()
);

CREATE TABLE products (
    id         BIGSERIAL     PRIMARY KEY,
    sku        CHAR(8)       NOT NULL UNIQUE,
    name       VARCHAR(200)  NOT NULL,
    price      NUMERIC(12,2) NOT NULL CHECK (price >= 0),
    stock      INTEGER       NOT NULL DEFAULT 0 CHECK (stock >= 0),
    category   VARCHAR(50)   NOT NULL,
    is_active  BOOLEAN       NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ   NOT NULL DEFAULT NOW()
);

CREATE TABLE orders(
    id          BIGSERIAL       PRIMARY KEY,
    customer_id BIGINT          NOT NULL REFERENCES customers(id) ON DELETE RESTRICT,
    status      VARCHAR(20)     NOT NULL DEFAULT 'PENDING',
    total       NUMERIC(12,2)    NOT NULL DEFAULT 0 CHECK (total >=0),
    placed_at   TIMESTAMPTZ     NOT NULL DEFAULT NOW()
    CONSTRAINT chk_status CHECK (status IN ('PENDING', 'PAID', 'SHIPPED', 'CANCELLED'))

);

CREATE TABLE order_items(
    id          BIGSERIAL           PRIMARY KEY,
    order_id    BIGINT              NOT NULL REFERENCES orders(id)    ON DELETE CASCADE,
    product_id  BIGINT              NOT NULL REFERENCES products(id) ON DELETE RESTRICT,
    quantity    INTEGER             NOT NULL CHECK (quantity>0),
    unit_price  NUMERIC(12,2)       NOT NULL CHECK (unit_price >= 0),
    UNIQUE (order_id, product_id)
);

CREATE TABLE stock_movements (
    id              BIGSERIAL       PRIMARY KEY,
    product_id      BIGINT          NOT NULL REFERENCES products (id) ON DELETE RESTRICT,
    order_id        BIGINT          REFERENCES orders(id)   ON DELETE SET NULL,
    quantity_change INTEGER         NOT NULL CHECK ( quantity_change <> 0),
    stock_after     INTEGER         NOT NULL CHECK (stock_after>=0),
    reason          VARCHAR(20)     NOT NULL,
    created_at      TIMESTAMPTZ     NOT NULL DEFAULT NOW(),
    CONSTRAINT  chk_reason CHECK (reason IN ('RESTOCK', 'SALE', 'ADJUSTMENT'))

);
INSERT INTO customers (email, full_name) VALUES ('a@x.com', 'Asha');
INSERT INTO products (sku, name, price, stock, category) VALUES ('SKU00001', 'Ghee 500ml', 450.00, 10, 'dairy');
INSERT INTO orders (customer_id, status, total) VALUES (1, 'PAID', 900.00);
INSERT INTO order_items (order_id, product_id, quantity, unit_price) VALUES (1, 1, 2, 450.00);
INSERT INTO stock_movements (product_id, order_id, quantity_change, stock_after, reason) VALUES (1, 1, -2, 8, 'SALE');

DELETE FROM customers WHERE id = 1;

COMMIT;
