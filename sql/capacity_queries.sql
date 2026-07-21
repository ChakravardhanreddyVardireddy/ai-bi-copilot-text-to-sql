-- capacity_queries.sql
-- Annotated SQL queries against data/airline.db (table: monthly_capacity)
-- Built from BTS T-100 Segment Summary by Carrier data. All results verified
-- against the local SQLite database with Python's sqlite3 module.

-- 1. Portfolio overview: how many carriers/rows/months are covered.
SELECT COUNT(DISTINCT carrier) AS n_carriers, COUNT(*) AS n_rows,
       MIN(reporting_month) AS earliest, MAX(reporting_month) AS latest
FROM monthly_capacity;

-- 2. Industry-wide departures, passengers, and average load factor by year
--    (2019-2025) - shows the pandemic collapse and multi-year recovery.
SELECT year, SUM(total_departures) AS departures, SUM(total_passengers) AS passengers,
       ROUND(AVG(total_load_factor), 1) AS avg_load_factor
FROM monthly_capacity
WHERE year BETWEEN 2019 AND 2025
GROUP BY year
ORDER BY year;

-- 3. Carrier ranking by 2025 passenger volume, with departures and average
--    load factor - the core "who's biggest and how efficiently are they
--    flying" view.
SELECT carrier_short, SUM(total_departures) AS departures, SUM(total_passengers) AS passengers,
       ROUND(AVG(total_load_factor), 1) AS avg_load_factor
FROM monthly_capacity
WHERE year = 2025
GROUP BY carrier_short
ORDER BY passengers DESC;

-- 4. International passenger share by carrier (2025) - identifies which
--    carriers are most exposed to international network performance.
SELECT carrier_short,
       SUM(total_passengers) AS total_pax,
       SUM(intl_passengers) AS intl_pax,
       ROUND(100.0 * SUM(intl_passengers) / SUM(total_passengers), 1) AS intl_pct
FROM monthly_capacity
WHERE year = 2025
GROUP BY carrier_short
ORDER BY intl_pct DESC;

-- 5. Seasonality: average load factor by calendar month across all carriers
--    and years - reveals the industry's demand cycle (summer peak, spring
--    trough).
SELECT CAST(strftime('%m', reporting_month) AS INTEGER) AS month,
       ROUND(AVG(total_load_factor), 1) AS avg_load_factor
FROM monthly_capacity
GROUP BY month
ORDER BY month;

-- 6. Load factor spread across carriers in 2025 - highlights the gap
--    between the most and least capacity-efficient major carriers.
SELECT carrier_short, ROUND(AVG(total_load_factor), 1) AS avg_load_factor
FROM monthly_capacity
WHERE year = 2025
GROUP BY carrier_short
ORDER BY avg_load_factor DESC;

-- 7. Single-carrier trend example: Southwest's average load factor in 2019
--    (pre-pandemic) vs. 2025 - illustrates how to drill into one carrier's
--    year-over-year trend.
SELECT year, ROUND(AVG(total_load_factor), 1) AS avg_load_factor
FROM monthly_capacity
WHERE carrier_short = 'Southwest' AND year IN (2019, 2025)
GROUP BY year;
