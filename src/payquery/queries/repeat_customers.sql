-- Top 10 repeat customers (10+ orders) and how often they pay late
WITH customer_orders AS (
    SELECT customer_id, COUNT(*) AS orders, SUM(amount_cents) AS spent_cents
    FROM orders
    GROUP BY customer_id
),
customer_lateness AS (
    SELECT
        o.customer_id,
        SUM(CASE WHEN i.status IN ('paid_late', 'overdue') THEN 1 ELSE 0 END) AS late_installments
    FROM installments AS i
    JOIN orders AS o ON o.order_id = i.order_id
    GROUP BY o.customer_id
)
SELECT
    c.customer_id,
    c.full_name,
    co.orders,
    ROUND(co.spent_cents / 100.0, 2) AS spent_usd,
    cl.late_installments
FROM customer_orders AS co
JOIN customers AS c          ON c.customer_id = co.customer_id
JOIN customer_lateness AS cl ON cl.customer_id = co.customer_id
WHERE co.orders >= 10
ORDER BY co.orders DESC, spent_usd DESC
LIMIT 10;
