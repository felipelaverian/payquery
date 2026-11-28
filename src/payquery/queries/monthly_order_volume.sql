-- Orders and gross merchandise volume (GMV) per month
SELECT
    strftime('%Y-%m', order_date)        AS month,
    COUNT(*)                             AS orders,
    ROUND(SUM(amount_cents) / 100.0, 2)  AS gmv_usd,
    ROUND(AVG(amount_cents) / 100.0, 2)  AS avg_order_usd
FROM orders
GROUP BY month
ORDER BY month;
