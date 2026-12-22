SELECT segment,
       COUNT(*)                        AS customers,
       AVG(visit)                      AS visit_rate,
       AVG(conversion)                 AS conversion_rate,
       AVG(spend)                      AS spend_per_customer,
       SUM(spend) / NULLIF(SUM(conversion), 0) AS avg_order_value
FROM customers
GROUP BY segment;
