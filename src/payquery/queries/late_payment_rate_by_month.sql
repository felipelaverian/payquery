-- Share of due installments paid late or still overdue, by due month
SELECT
    strftime('%Y-%m', due_date) AS due_month,
    COUNT(*) AS installments_due,
    SUM(CASE WHEN status IN ('paid_late', 'overdue') THEN 1 ELSE 0 END) AS late_or_overdue,
    ROUND(
        100.0 * SUM(CASE WHEN status IN ('paid_late', 'overdue') THEN 1 ELSE 0 END) / COUNT(*),
        2
    ) AS late_rate_pct
FROM installments
WHERE status <> 'scheduled'  -- only installments whose due date already passed
GROUP BY due_month
ORDER BY due_month;
