-- Star schema for India Aviation Analytics
-- One fact table (numbers) surrounded by dimension tables (descriptions).

DROP VIEW IF EXISTS v_monthly_airline;
DROP VIEW IF EXISTS v_market_summary;
DROP TABLE IF EXISTS fact_monthly_performance;
DROP TABLE IF EXISTS dim_airline;
DROP TABLE IF EXISTS dim_month;

-- Dimension: one row per airline
CREATE TABLE dim_airline (
    airline_id   INTEGER PRIMARY KEY,
    airline_name TEXT NOT NULL UNIQUE,
    airline_size TEXT NOT NULL          -- 'Major' or 'Regional', based on average market share
);

-- Dimension: one row per month
CREATE TABLE dim_month (
    month_id    INTEGER PRIMARY KEY,    -- e.g. 202610 for October 2026
    year        INTEGER NOT NULL,
    month       INTEGER NOT NULL,
    month_name  TEXT NOT NULL,          -- 'Oct'
    quarter     TEXT NOT NULL,          -- 'Q4'
    month_start DATE NOT NULL           -- '2026-10-01', handy for Tableau
);

-- Fact: one row per airline per month
CREATE TABLE fact_monthly_performance (
    month_id               INTEGER NOT NULL REFERENCES dim_month(month_id),
    airline_id             INTEGER NOT NULL REFERENCES dim_airline(airline_id),
    pax_lakhs              REAL,
    market_share_pct       REAL,
    load_factor_pct        REAL,
    complaints             INTEGER,
    complaints_per_10k     REAL,        -- our own calculation (DGCA's printed value is sometimes wrong)
    cancellation_rate_pct  REAL,
    otp_pct                REAL,        -- only reported for the 5 largest airlines
    PRIMARY KEY (month_id, airline_id)
);

-- View: the fact table with names instead of ids (what Tableau and most queries use)
CREATE VIEW v_monthly_airline AS
SELECT m.month_id, m.year, m.month, m.month_name, m.quarter, m.month_start,
       a.airline_name, a.airline_size,
       f.pax_lakhs, f.market_share_pct, f.load_factor_pct,
       f.complaints, f.complaints_per_10k, f.cancellation_rate_pct, f.otp_pct
FROM fact_monthly_performance f
JOIN dim_month   m ON m.month_id   = f.month_id
JOIN dim_airline a ON a.airline_id = f.airline_id;

-- View: whole-market totals per month
CREATE VIEW v_market_summary AS
SELECT month_id, year, month, month_start,
       ROUND(SUM(pax_lakhs), 2)                                   AS total_pax_lakhs,
       SUM(complaints)                                            AS total_complaints,
       ROUND(SUM(complaints) / (SUM(pax_lakhs) * 10), 2)          AS complaints_per_10k,
       ROUND(SUM(load_factor_pct * pax_lakhs) / SUM(pax_lakhs), 1) AS weighted_load_factor_pct
FROM v_monthly_airline
GROUP BY month_id, year, month, month_start;
