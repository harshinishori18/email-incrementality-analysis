-- Row counts, missing values and impossible records
SELECT segment,
       COUNT(*)                                             AS customers,
       SUM(CASE WHEN spend IS NULL THEN 1 ELSE 0 END)       AS missing_spend,
       SUM(CASE WHEN conversion = 1 AND visit = 0 THEN 1 ELSE 0 END) AS bought_without_visit,
       SUM(CASE WHEN conversion = 0 AND spend > 0 THEN 1 ELSE 0 END) AS spend_without_purchase
FROM customers
GROUP BY segment;
