-- Lift of each email over the control group, inside each customer segment
WITH long AS (
    SELECT 'Newbie' AS dimension, CASE newbie WHEN 1 THEN 'New' ELSE 'Existing' END AS value, * FROM customers
    UNION ALL
    SELECT 'Channel', channel, * FROM customers
    UNION ALL
    SELECT 'Area', zip_code, * FROM customers
    UNION ALL
    SELECT 'Past spend quartile',
           'Q' || NTILE(4) OVER (ORDER BY history, customer_id), * FROM customers
),
agg AS (
    SELECT dimension, value, segment,
           COUNT(*) AS n, AVG(visit) AS visit_rate,
           AVG(conversion) AS conv_rate, AVG(spend) AS spend_pc
    FROM long
    GROUP BY dimension, value, segment
)
SELECT t.dimension, t.value, t.segment AS campaign,
       t.n AS treated_n, c.n AS control_n,
       t.visit_rate - c.visit_rate AS visit_lift,
       t.conv_rate  - c.conv_rate  AS conversion_lift,
       t.spend_pc   - c.spend_pc   AS spend_lift
FROM agg t
JOIN agg c ON c.dimension = t.dimension AND c.value = t.value AND c.segment = 'No E-Mail'
WHERE t.segment <> 'No E-Mail'
ORDER BY t.dimension, t.value, campaign;
