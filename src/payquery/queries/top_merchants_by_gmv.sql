-- Top 5 merchants by gross merchandise volume (GMV)
SELECT
    m.name                                 AS merchant,
    m.category,
    COUNT(o.order_id)                      AS orders,
    ROUND(SUM(o.amount_cents) / 100.0, 2)  AS gmv_usd
FROM orders AS o
JOIN merchants AS m ON m.merchant_id = o.merchant_id
GROUP BY m.merchant_id, m.name, m.category
ORDER BY gmv_usd DESC
LIMIT 5;
