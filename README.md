# Indian Stock Market Data Analysis

An analysis of 2 years of daily price data for 5 large NSE stocks —
**RELIANCE, TCS, INFY, HDFCBANK and ITC** — using Python (Pandas) and SQL.
Built as a Data Analyst portfolio project: data cleaning, returns,
volatility, drawdown, correlation, visualisation, and SQL window functions.

## Business questions

1. Which stock gave the best return over the period, and which the worst?
2. Which stock was the riskiest (most volatile), and which the calmest?
3. How far did each stock fall from its peak (max drawdown)?
4. How closely do these stocks move together (correlation)? Would holding
   all five actually diversify risk?
5. Were gains/losses steady, or concentrated in a few months?

## Data

- **Source:** Yahoo Finance, via the `yfinance` Python library
  (tickers `RELIANCE.NS`, `TCS.NS`, `INFY.NS`, `HDFCBANK.NS`, `ITC.NS`),
  downloaded on **21 December 2026** by `fetch_data.py`.
- **Period:** 23 December 2024 – 18 December 2026 (493 trading days per
  stock, 2,465 rows total). The incomplete current trading day
  (21 Dec 2026, market still open at download time) was removed.
- **Columns:** `date, symbol, open, high, low, close, volume`.
  Prices are adjusted for splits and dividends.
- Raw data saved in `data/stock_prices.csv`; no missing values and no
  duplicates were found during cleaning.

## Tools

Python, Pandas, NumPy, Matplotlib, Seaborn, SQLite (SQL), Jupyter Notebook.

## Key findings

1. **Only 2 of 5 stocks ended higher than they started.** RELIANCE was the
   best performer at **+2.82%** (Rs 1,211.83 → Rs 1,246.00), followed by
   HDFCBANK at **+0.28%** (Rs 874.03 → Rs 876.45). The other three fell
   heavily: ITC **−27.54%**, TCS **−34.06%**, and INFY worst at **−38.56%**
   (Rs 1,788.43 → Rs 1,098.90). This was a weak 2-year period for these
   large-cap names, especially IT.
2. **INFY was both the worst performer and the riskiest.** Its annualised
   volatility was **29.27%**, the highest of the five, followed by TCS at
   **26.51%**. ITC was the calmest at **20.01%** — but calm did not mean
   profitable, since ITC still lost 27.54%.
3. **Peak-to-trough falls were severe.** Max drawdown was **−50.66%** for
   TCS and **−47.31%** for INFY — meaning buying either at its peak would
   have meant sitting on a loss of roughly half the investment at the
   worst point. Even the best performer, RELIANCE, had a **−26.94%**
   drawdown along the way.
4. **The two IT stocks move together.** Daily-return correlation between
   TCS and INFY is **0.77**, by far the highest pair — holding both gives
   little diversification. All other pairs are between **0.12 and 0.39**;
   the next highest is HDFCBANK–RELIANCE at 0.39, and the lowest is
   INFY–ITC at 0.12.
5. **Single days can be extreme.** The biggest one-day gain was RELIANCE
   **+11.60% on 2 Nov 2026** (Rs 1,164.90 → Rs 1,300.00, on volume of
   88.1 million shares vs its ~13.3 million daily average). The biggest
   one-day fall was ITC **−9.71% on 1 Jan 2026**. On 4 Feb 2026 both IT
   stocks fell together (INFY −7.26%, TCS −7.01%) — the correlation in
   finding 4 showing up in real life.
6. **Losses came in bad months, not evenly.** February 2026 was brutal for
   IT (INFY averaged −1.13%/day, TCS −0.82%/day) and March 2026 was the
   worst month for HDFCBANK (−0.99%/day average). November 2026 was the
   strongest broad month (HDFCBANK +1.25%/day, RELIANCE +0.94%/day,
   ITC +0.84%/day on average). RELIANCE also ended the period below both
   its 50-day (Rs 1,279.95) and 200-day (Rs 1,310.26) moving averages at
   Rs 1,246.00, i.e. in a short-term downtrend despite its positive
   2-year return.
7. **HDFCBANK is the most heavily traded** of the five, averaging
   **27.58 million shares/day**, while TCS averages only **3.41 million**
   — share volume alone says nothing about value traded, since TCS's
   price per share is much higher.

## Charts

![Closing price trends](charts/01_price_trends.png)
![Cumulative returns](charts/02_cumulative_returns.png)
![Rolling volatility](charts/03_rolling_volatility.png)
![RELIANCE moving averages](charts/04_reliance_moving_averages.png)
![Correlation heatmap](charts/05_correlation_heatmap.png)
![Monthly average daily returns](charts/06_monthly_avg_returns.png)

## SQL analysis

The same CSV is loaded into SQLite (`sql/stocks.db`, table `stock_prices`)
and analysed with 11 commented queries in `sql/queries.sql` — GROUP BY
aggregations, a self-referencing subquery join for each stock's highest
close, `LAG()` window functions for day-over-day gains and up-day counts,
a 7-day rolling average with `ROWS BETWEEN`, `FIRST_VALUE`/`LAST_VALUE`
for total return, and a volume-vs-average filter. Verified outputs are in
`sql/query_results.md` (for example, RELIANCE closed higher than the
previous day on 49.8% of days, TCS on only 44.1%).

## How to run

```bash
pip install -r requirements.txt
python fetch_data.py          # optional: re-download fresh data
python analysis.py            # prints findings, saves charts + summary CSVs
python sql/load_to_sqlite.py  # build sql/stocks.db from the CSV
python sql/run_queries.py     # run all SQL queries, save sql/query_results.md
```

Or open `analysis.ipynb` and run it cell by cell — it is the same analysis
with explanations between steps.

## Folder structure

```
stock-market-analysis/
├── README.md
├── requirements.txt
├── fetch_data.py            # downloads data from Yahoo Finance
├── analysis.ipynb           # step-by-step notebook (executed, with outputs)
├── analysis.py              # same analysis as a script
├── summary_by_stock.csv     # per-stock return/volatility/drawdown table
├── correlation.csv
├── monthly_avg_returns.csv
├── data/
│   └── stock_prices.csv     # raw downloaded data (2,465 rows)
├── charts/                  # 6 PNG charts
└── sql/
    ├── load_to_sqlite.py
    ├── queries.sql          # 11 commented SQL queries
    ├── run_queries.py
    ├── query_results.md     # verified query outputs
    └── stocks.db            # SQLite database
```

## What I learned

- Why analysis uses **returns (%)** instead of prices when comparing stocks
  with very different price levels.
- How to measure risk three ways: daily volatility, annualised volatility,
  and max drawdown — and why they tell different stories.
- Correlation of daily returns and what it means for diversification
  (TCS + INFY at 0.77 is nearly the same bet twice).
- Rolling windows in both Pandas (`rolling()`) and SQL
  (`AVG() OVER (... ROWS BETWEEN ...)`), and `LAG()` for previous-day
  comparisons in SQL.
- Data hygiene: checking missing values/duplicates, correct date types,
  sorting before computing returns, and removing an incomplete
  current trading day.

## Future improvements

- Add a benchmark (NIFTY 50 index) to judge performance against the market.
- Add more sectors/stocks and a longer history (5 years).
- Build a Power BI / Tableau dashboard on top of the same data.
- Compute risk-adjusted return (e.g. Sharpe ratio) and beta vs the index.
- Automate a weekly data refresh.

*Disclaimer: this is a learning/portfolio project, not investment advice.
Past performance does not guarantee future returns.*
