-- ============================================================
-- SQL practice queries on the stock_prices table
-- Table columns: date, symbol, open, high, low, close, volume
-- One row = one stock on one trading day.
-- Verified results for every query are in query_results.md
-- ============================================================

-- Q1. How much data do we have for each stock?
-- (Basic GROUP BY + aggregate functions)
SELECT symbol,
       COUNT(*)        AS trading_days,
       MIN(date)       AS first_date,
       MAX(date)       AS last_date
FROM stock_prices
GROUP BY symbol
ORDER BY symbol;

-- Q2. What was the highest closing price of each stock, and on which date?
-- (Subquery: first find each stock's max close, then join back to get its date)
SELECT s.symbol, s.date, ROUND(s.close, 2) AS highest_close
FROM stock_prices s
JOIN (
    SELECT symbol, MAX(close) AS max_close
    FROM stock_prices
    GROUP BY symbol
) m ON s.symbol = m.symbol AND s.close = m.max_close
ORDER BY s.symbol;

-- Q3. Which stock is traded the most? Average daily volume per stock.
-- (GROUP BY + AVG, sorted with ORDER BY)
SELECT symbol,
       ROUND(AVG(volume)) AS avg_daily_volume,
       MAX(volume)        AS highest_volume_day
FROM stock_prices
GROUP BY symbol
ORDER BY avg_daily_volume DESC;

-- Q4. Top 5 biggest single-day gains across all stocks.
-- (LAG window function gets the previous day's close for the same stock;
--  PARTITION BY symbol restarts the calculation for each stock)
WITH daily AS (
    SELECT date, symbol, close,
           LAG(close) OVER (PARTITION BY symbol ORDER BY date) AS prev_close
    FROM stock_prices
)
SELECT date, symbol,
       ROUND(prev_close, 2) AS prev_close,
       ROUND(close, 2)      AS close,
       ROUND((close - prev_close) / prev_close * 100, 2) AS gain_pct
FROM daily
WHERE prev_close IS NOT NULL
ORDER BY gain_pct DESC
LIMIT 5;

-- Q5. Top 5 worst single-day falls across all stocks.
-- (Same LAG idea as Q4, sorted the other way)
WITH daily AS (
    SELECT date, symbol, close,
           LAG(close) OVER (PARTITION BY symbol ORDER BY date) AS prev_close
    FROM stock_prices
)
SELECT date, symbol,
       ROUND(prev_close, 2) AS prev_close,
       ROUND(close, 2)      AS close,
       ROUND((close - prev_close) / prev_close * 100, 2) AS change_pct
FROM daily
WHERE prev_close IS NOT NULL
ORDER BY change_pct ASC
LIMIT 5;

-- Q6. How often does each stock close higher than the previous day?
-- (CASE WHEN inside SUM counts only the "up" days)
WITH daily AS (
    SELECT symbol, close,
           LAG(close) OVER (PARTITION BY symbol ORDER BY date) AS prev_close
    FROM stock_prices
)
SELECT symbol,
       COUNT(*) AS total_days,
       SUM(CASE WHEN close > prev_close THEN 1 ELSE 0 END) AS up_days,
       ROUND(100.0 * SUM(CASE WHEN close > prev_close THEN 1 ELSE 0 END) / COUNT(*), 1) AS up_day_pct
FROM daily
WHERE prev_close IS NOT NULL
GROUP BY symbol
ORDER BY up_day_pct DESC;

-- Q7. Monthly average closing price of RELIANCE.
-- (strftime extracts year-month from the date; same idea as
--  DATE_FORMAT in MySQL or DATE_TRUNC in PostgreSQL)
SELECT strftime('%Y-%m', date) AS month,
       ROUND(AVG(close), 2)    AS avg_close,
       ROUND(MIN(close), 2)    AS lowest_close,
       ROUND(MAX(close), 2)    AS highest_close
FROM stock_prices
WHERE symbol = 'RELIANCE'
GROUP BY month
ORDER BY month;

-- Q8. 7-day rolling (moving) average of TCS closing price, latest 10 days.
-- (AVG OVER with ROWS BETWEEN = average of current row + previous 6 rows)
SELECT date,
       ROUND(close, 2) AS close,
       ROUND(AVG(close) OVER (
           PARTITION BY symbol ORDER BY date
           ROWS BETWEEN 6 PRECEDING AND CURRENT ROW
       ), 2) AS rolling_7day_avg
FROM stock_prices
WHERE symbol = 'TCS'
ORDER BY date DESC
LIMIT 10;

-- Q9. Total return of each stock over the full period (first close vs last close).
-- (FIRST_VALUE / LAST_VALUE window functions pick the first and last
--  close in date order for each stock)
WITH bounds AS (
    SELECT DISTINCT symbol,
           FIRST_VALUE(close) OVER w AS first_close,
           LAST_VALUE(close) OVER w  AS last_close
    FROM stock_prices
    WINDOW w AS (
        PARTITION BY symbol ORDER BY date
        ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING
    )
)
SELECT symbol,
       ROUND(first_close, 2) AS first_close,
       ROUND(last_close, 2)  AS last_close,
       ROUND((last_close - first_close) / first_close * 100, 2) AS total_return_pct
FROM bounds
ORDER BY total_return_pct DESC;

-- Q10. Days when trading volume was more than double the stock's own average.
-- (Join each row to its stock's average volume, then filter)
SELECT s.date, s.symbol, s.volume,
       ROUND(a.avg_volume) AS avg_volume,
       ROUND(1.0 * s.volume / a.avg_volume, 2) AS times_average
FROM stock_prices s
JOIN (
    SELECT symbol, AVG(volume) AS avg_volume
    FROM stock_prices
    GROUP BY symbol
) a ON s.symbol = a.symbol
WHERE s.volume > 2 * a.avg_volume
ORDER BY times_average DESC
LIMIT 10;

-- Q11. Average closing price per stock per year.
-- (GROUP BY on two things: symbol and year)
SELECT symbol,
       strftime('%Y', date) AS year,
       COUNT(*)             AS trading_days,
       ROUND(AVG(close), 2) AS avg_close
FROM stock_prices
GROUP BY symbol, year
ORDER BY symbol, year;
