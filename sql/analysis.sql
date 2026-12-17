-- Business questions answered with SQL.
-- Each query starts with a comment naming the question. Run them all with:  python src/run_sql.py

-- Q1. Market share of each airline in the latest month, ranked
SELECT airline_name, market_share_pct,
       RANK() OVER (ORDER BY market_share_pct DESC) AS rank_in_market
FROM v_monthly_airline
WHERE month_id = (SELECT MAX(month_id) FROM fact_monthly_performance)
ORDER BY rank_in_market;

-- Q2. Total domestic passengers per month and month-on-month growth (%)
SELECT month_start, total_pax_lakhs,
       ROUND(100.0 * (total_pax_lakhs - LAG(total_pax_lakhs) OVER (ORDER BY month_id))
             / LAG(total_pax_lakhs) OVER (ORDER BY month_id), 2) AS mom_growth_pct
FROM v_market_summary
ORDER BY month_id;

-- Q3. Change in market share for each airline: first month vs latest month
WITH bounds AS (
    SELECT MIN(month_id) AS first_month, MAX(month_id) AS last_month FROM fact_monthly_performance
)
SELECT v.airline_name,
       MAX(CASE WHEN v.month_id = b.first_month THEN v.market_share_pct END) AS share_first,
       MAX(CASE WHEN v.month_id = b.last_month  THEN v.market_share_pct END) AS share_latest,
       ROUND(MAX(CASE WHEN v.month_id = b.last_month  THEN v.market_share_pct END)
           - MAX(CASE WHEN v.month_id = b.first_month THEN v.market_share_pct END), 1) AS change_pts
FROM v_monthly_airline v CROSS JOIN bounds b
GROUP BY v.airline_name
ORDER BY change_pts;

-- Q4. 3-month rolling average of passengers for the two largest airlines
SELECT airline_name, month_start, pax_lakhs,
       ROUND(AVG(pax_lakhs) OVER (PARTITION BY airline_name ORDER BY month_id
                                  ROWS BETWEEN 2 PRECEDING AND CURRENT ROW), 2) AS rolling_3m_pax
FROM v_monthly_airline
WHERE airline_name IN ('IndiGo', 'Air India Group')
ORDER BY airline_name, month_id;

-- Q5. Which airlines ran the fullest flights on average? (load factor)
SELECT airline_name, ROUND(AVG(load_factor_pct), 1) AS avg_load_factor_pct,
       ROUND(MIN(load_factor_pct), 1) AS lowest, ROUND(MAX(load_factor_pct), 1) AS highest
FROM v_monthly_airline
GROUP BY airline_name
ORDER BY avg_load_factor_pct DESC;

-- Q6. Service quality scorecard: average OTP, cancellations and complaints per airline
SELECT airline_name,
       ROUND(AVG(otp_pct), 1)               AS avg_otp_pct,
       ROUND(AVG(cancellation_rate_pct), 2) AS avg_cancellation_pct,
       ROUND(AVG(complaints_per_10k), 2)    AS avg_complaints_per_10k
FROM v_monthly_airline
WHERE cancellation_rate_pct IS NOT NULL
GROUP BY airline_name
ORDER BY avg_complaints_per_10k DESC;

-- Q7. Worst on-time performer each month
SELECT month_start, airline_name, otp_pct
FROM (
    SELECT month_start, month_id, airline_name, otp_pct,
           ROW_NUMBER() OVER (PARTITION BY month_id ORDER BY otp_pct ASC) AS rn
    FROM v_monthly_airline
    WHERE otp_pct IS NOT NULL
)
WHERE rn = 1
ORDER BY month_id;

-- Q8. Months where an airline cancelled more than 5% of its flights
SELECT month_start, airline_name, cancellation_rate_pct
FROM v_monthly_airline
WHERE cancellation_rate_pct > 5
ORDER BY cancellation_rate_pct DESC;

-- Q9. Whole-market complaints per 10,000 passengers by month
SELECT month_start, total_complaints, complaints_per_10k
FROM v_market_summary
WHERE total_complaints IS NOT NULL
ORDER BY month_id;

-- Q10. Quarterly passengers and market share by airline
SELECT quarter, year, airline_name,
       ROUND(SUM(pax_lakhs), 2) AS pax_lakhs,
       ROUND(100.0 * SUM(pax_lakhs)
             / SUM(SUM(pax_lakhs)) OVER (PARTITION BY year, quarter), 1) AS quarter_share_pct
FROM v_monthly_airline
GROUP BY year, quarter, airline_name
ORDER BY year, quarter, pax_lakhs DESC;
