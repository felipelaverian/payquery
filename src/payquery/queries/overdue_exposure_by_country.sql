-- Overdue money by customer country
SELECT
    c.country,
    COUNT(*)                               AS overdue_installments,
    COUNT(DISTINCT c.customer_id)          AS customers,
    ROUND(SUM(i.amount_cents) / 100.0, 2)  AS overdue_usd
FROM installments AS i
JOIN orders AS o    ON o.order_id = i.order_id
JOIN customers AS c ON c.customer_id = o.customer_id
WHERE i.status = 'overdue'
GROUP BY c.country
ORDER BY overdue_usd DESC;
