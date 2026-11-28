-- PayQuery schema: a small buy-now-pay-later (BNPL) company.
-- Money is stored as INTEGER cents to avoid floating point errors.
-- Dates are ISO strings (YYYY-MM-DD), which SQLite compares and groups correctly.

CREATE TABLE customers (
    customer_id      INTEGER PRIMARY KEY,
    full_name        TEXT    NOT NULL,
    country          TEXT    NOT NULL,  -- ISO code: US, CA, MX, BR, PE
    signup_date      TEXT    NOT NULL,  -- YYYY-MM-DD
    credit_limit_cents INTEGER NOT NULL
);

CREATE TABLE merchants (
    merchant_id  INTEGER PRIMARY KEY,
    name         TEXT NOT NULL,
    category     TEXT NOT NULL  -- Fashion, Electronics, Beauty, Home, Sports
);

-- One purchase paid in 4 installments, one every 14 days ("pay in 4").
CREATE TABLE orders (
    order_id      INTEGER PRIMARY KEY,
    customer_id   INTEGER NOT NULL REFERENCES customers (customer_id),
    merchant_id   INTEGER NOT NULL REFERENCES merchants (merchant_id),
    order_date    TEXT    NOT NULL,  -- YYYY-MM-DD
    amount_cents  INTEGER NOT NULL
);

CREATE TABLE installments (
    installment_id      INTEGER PRIMARY KEY,
    order_id            INTEGER NOT NULL REFERENCES orders (order_id),
    installment_number  INTEGER NOT NULL,  -- 1 to 4; number 1 is charged at checkout
    due_date            TEXT    NOT NULL,  -- YYYY-MM-DD
    amount_cents        INTEGER NOT NULL,
    paid_date           TEXT,              -- NULL when not paid yet
    status              TEXT    NOT NULL   -- paid_on_time, paid_late, overdue, scheduled
        CHECK (status IN ('paid_on_time', 'paid_late', 'overdue', 'scheduled'))
);

CREATE INDEX idx_orders_customer ON orders (customer_id);
CREATE INDEX idx_orders_merchant ON orders (merchant_id);
CREATE INDEX idx_installments_order ON installments (order_id);
CREATE INDEX idx_installments_status ON installments (status);
