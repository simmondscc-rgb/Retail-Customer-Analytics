-- name: monthly_revenue_mom
WITH monthly AS (
  SELECT substr(order_date,1,7) AS month, ROUND(SUM(revenue),2) AS revenue, COUNT(DISTINCT order_id) AS orders
  FROM orders WHERE status = 'Delivered' GROUP BY month)
SELECT month, revenue, orders,
       ROUND(100.0*(revenue - LAG(revenue) OVER (ORDER BY month)) / LAG(revenue) OVER (ORDER BY month), 2) AS mom_pct
FROM monthly ORDER BY month;

-- name: category_share
SELECT category, ROUND(SUM(revenue),2) AS revenue,
       ROUND(100.0*SUM(revenue)/SUM(SUM(revenue)) OVER (),2) AS share_pct,
       RANK() OVER (ORDER BY SUM(revenue) DESC) AS rnk
FROM orders WHERE status = 'Delivered' GROUP BY category ORDER BY rnk;

-- name: return_rate_by_category
SELECT category, COUNT(*) AS order_lines,
       ROUND(100.0*SUM(status = 'Returned')/COUNT(*),2) AS return_rate_pct
FROM orders GROUP BY category ORDER BY return_rate_pct DESC;

-- name: cohort_retention
WITH first_order AS (SELECT customer_id, MIN(substr(order_date,1,7)) AS cohort FROM orders GROUP BY customer_id),
activity AS (SELECT DISTINCT customer_id, substr(order_date,1,7) AS active_month FROM orders),
joined AS (
  SELECT f.cohort, a.customer_id,
    (CAST(substr(a.active_month,1,4) AS INT) - CAST(substr(f.cohort,1,4) AS INT))*12
    + CAST(substr(a.active_month,6,2) AS INT) - CAST(substr(f.cohort,6,2) AS INT) AS month_index
  FROM first_order f JOIN activity a USING (customer_id)),
sizes AS (SELECT cohort, COUNT(*) AS cohort_size FROM first_order GROUP BY cohort)
SELECT j.cohort, j.month_index, COUNT(DISTINCT j.customer_id) AS active_customers, s.cohort_size,
       ROUND(100.0*COUNT(DISTINCT j.customer_id)/s.cohort_size,1) AS retention_pct
FROM joined j JOIN sizes s USING (cohort)
WHERE j.month_index BETWEEN 0 AND 3 GROUP BY j.cohort, j.month_index ORDER BY j.cohort, j.month_index;

-- name: setup_rfm
CREATE TABLE rfm AS
WITH base AS (
  SELECT customer_id,
         CAST(julianday('2025-12-31') - julianday(MAX(order_date)) AS INT) AS recency_days,
         COUNT(DISTINCT order_id) AS frequency, ROUND(SUM(revenue),2) AS monetary
  FROM orders WHERE status = 'Delivered' GROUP BY customer_id),
scored AS (
  SELECT *, NTILE(4) OVER (ORDER BY recency_days DESC) AS r,
         CASE WHEN frequency >= 10 THEN 4 WHEN frequency >= 5 THEN 3 WHEN frequency >= 2 THEN 2 ELSE 1 END AS f,
         NTILE(4) OVER (ORDER BY monetary) AS m
  FROM base)
SELECT *, CASE WHEN r >= 3 AND f >= 3 THEN 'Champions'
               WHEN f >= 3 THEN 'Loyal'
               WHEN r >= 3 THEN 'Recent / Promising'
               WHEN r = 1 AND f <= 2 THEN 'At Risk / Lost'
               ELSE 'Needs Attention' END AS segment
FROM scored;

-- name: segment_summary
SELECT segment, COUNT(*) AS customers, ROUND(SUM(monetary),2) AS revenue,
       ROUND(100.0*COUNT(*)/SUM(COUNT(*)) OVER (),1) AS customer_share_pct,
       ROUND(100.0*SUM(monetary)/SUM(SUM(monetary)) OVER (),1) AS revenue_share_pct
FROM rfm GROUP BY segment ORDER BY revenue DESC;
