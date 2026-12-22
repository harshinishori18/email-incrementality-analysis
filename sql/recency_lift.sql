WITH banded AS (
    SELECT CASE WHEN recency <= 3 THEN '1: 1-3 months'
                WHEN recency <= 6 THEN '2: 4-6 months'
                ELSE '3: 7-12 months' END AS recency_band,
           segment, visit, conversion, spend
    FROM customers
),
agg AS (
    SELECT recency_band, segment, COUNT(*) AS n,
           AVG(visit) AS visit_rate,
           AVG(conversion) AS conv_rate,
           AVG(spend) AS spend_pc
    FROM banded
    GROUP BY recency_band, segment
)
SELECT t.recency_band, t.segment AS campaign,
       t.n AS treated_n, c.n AS control_n,
       t.visit_rate - c.visit_rate AS visit_lift,
       t.conv_rate  - c.conv_rate  AS conversion_lift,
       t.spend_pc   - c.spend_pc   AS spend_lift
FROM agg t
JOIN agg c ON c.recency_band = t.recency_band
          AND c.segment = 'No E-Mail'
WHERE t.segment <> 'No E-Mail'
ORDER BY t.recency_band, campaign;