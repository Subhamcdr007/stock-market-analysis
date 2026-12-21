"""
Indian Stock Market Data Analysis
=================================

Question: How did 5 large NSE stocks (RELIANCE, TCS, INFY, HDFCBANK, ITC)
perform over roughly the last 2 years — which gave the best return, which
was the riskiest (most volatile), how far did each fall from its peak
(max drawdown), and how closely do they move together (correlation)?

Data: data/stock_prices.csv — real daily prices downloaded from Yahoo
Finance by fetch_data.py (tickers RELIANCE.NS, TCS.NS, INFY.NS,
HDFCBANK.NS, ITC.NS). Prices are adjusted for splits/dividends.

Run:  python analysis.py
It prints the key numbers and saves charts into charts/.
The same code, step by step with explanations, is in analysis.ipynb.
"""

import matplotlib

matplotlib.use("Agg")  # save charts to files instead of opening windows
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

sns.set_theme(style="whitegrid")
plt.rcParams["figure.figsize"] = (11, 5.5)

# ----------------------------------------------------------------------
# 1. Load and inspect the data
# WHY: before analysing anything, check what we actually have —
# how many rows, which columns, any missing values, what date range.
# ----------------------------------------------------------------------

df = pd.read_csv("data/stock_prices.csv")

print("Shape (rows, columns):", df.shape)
print("\nFirst 5 rows:")
print(df.head())
print("\nColumn types:")
print(df.dtypes)
print("\nMissing values per column:")
print(df.isna().sum())
print("\nRows per stock:")
print(df["symbol"].value_counts())

# ----------------------------------------------------------------------
# 2. Cleaning
# WHY: calculations like returns need correct types and correct order.
# - date must be a real date, not text, so sorting/plotting works
# - rows must be sorted by stock and date, otherwise "previous day"
#   comparisons (daily returns) would compare wrong rows
# - duplicate or incomplete rows would distort averages
# ----------------------------------------------------------------------

df["date"] = pd.to_datetime(df["date"])
for col in ["open", "high", "low", "close", "volume"]:
    df[col] = pd.to_numeric(df[col], errors="coerce")

before = len(df)
df = df.drop_duplicates(subset=["date", "symbol"])
df = df.dropna(subset=["date", "symbol", "close"])
df = df[df["close"] > 0]  # a zero/negative price is a data error
df = df.sort_values(["symbol", "date"]).reset_index(drop=True)
print(f"\nCleaning removed {before - len(df)} rows; {len(df)} rows remain.")
print("Date range:", df["date"].min().date(), "to", df["date"].max().date())

# Round prices to 2 decimals for readable output (paise level)
for col in ["open", "high", "low", "close"]:
    df[col] = df[col].round(2)

# Wide format: one column per stock, one row per date.
# Most calculations (returns, correlation) are easier in this shape.
close = df.pivot(index="date", columns="symbol", values="close")
print("\nClose-price table shape:", close.shape)

# ----------------------------------------------------------------------
# 3. Price trends (chart 1)
# WHY: a first look at how each stock's price moved over time.
# Note: stocks have very different price levels (TCS ~Rs 2,500+,
# ITC ~Rs 300-400), so this chart shows levels, not performance.
# Performance comparison comes in the cumulative-returns chart.
# ----------------------------------------------------------------------

close.plot(title="Daily closing price (Rs) — 5 NSE stocks")
plt.ylabel("Close price (Rs)")
plt.xlabel("Date")
plt.tight_layout()
plt.savefig("charts/01_price_trends.png", dpi=150)
plt.close()

# ----------------------------------------------------------------------
# 4. Daily returns and cumulative returns
# Daily return = today's close vs yesterday's close, in %.
# WHY returns, not prices: a Rs 50 move means very different things
# for a Rs 300 stock and a Rs 3,000 stock. Percentages make stocks
# comparable. Cumulative return = growth of Rs 100 invested on day 1.
# ----------------------------------------------------------------------

daily_returns = close.pct_change() * 100  # in percent
cumulative_returns = (close / close.iloc[0] - 1) * 100  # in percent

print("\nDaily returns summary (%):")
print(daily_returns.describe().round(2))

cumulative_returns.plot(title="Cumulative return (%) — growth since start of period")
plt.ylabel("Cumulative return (%)")
plt.xlabel("Date")
plt.axhline(0, color="black", linewidth=0.8)
plt.tight_layout()
plt.savefig("charts/02_cumulative_returns.png", dpi=150)
plt.close()

# ----------------------------------------------------------------------
# 5. Summary per stock: total return, volatility, best/worst day,
#    and max drawdown
# Volatility = standard deviation of daily returns. Higher volatility
# means bigger daily swings = more risk. Annualised volatility =
# daily std x sqrt(252), because there are ~252 trading days a year.
# Max drawdown = the biggest fall from a previous peak to a later low.
# Example: price goes 100 -> 120 -> 90. Drawdown from peak = -25%.
# It answers: "in the worst case, how much would I have lost if I had
# bought at the top?"
# ----------------------------------------------------------------------


def max_drawdown(prices):
    """Biggest peak-to-trough fall, in percent (negative number)."""
    running_peak = prices.cummax()          # highest price seen so far
    drawdown = (prices / running_peak - 1) * 100
    return drawdown.min()


summary_rows = []
for symbol in close.columns:
    prices = close[symbol].dropna()
    returns = daily_returns[symbol].dropna()
    summary_rows.append(
        {
            "symbol": symbol,
            "start_close": prices.iloc[0],
            "end_close": prices.iloc[-1],
            "total_return_%": (prices.iloc[-1] / prices.iloc[0] - 1) * 100,
            "avg_daily_return_%": returns.mean(),
            "daily_volatility_%": returns.std(),
            "annualised_volatility_%": returns.std() * np.sqrt(252),
            "best_day_%": returns.max(),
            "best_day_date": returns.idxmax().date(),
            "worst_day_%": returns.min(),
            "worst_day_date": returns.idxmin().date(),
            "max_drawdown_%": max_drawdown(prices),
            "avg_daily_volume": df.loc[df["symbol"] == symbol, "volume"].mean(),
        }
    )

summary = pd.DataFrame(summary_rows).set_index("symbol")
summary = summary.sort_values("total_return_%", ascending=False)
print("\nSummary per stock (sorted by total return):")
print(summary.round(2).to_string())
summary.round(2).to_csv("summary_by_stock.csv")

best_stock = summary.index[0]
worst_stock = summary.index[-1]
print(f"\nBest performer:  {best_stock} ({summary.loc[best_stock, 'total_return_%']:.2f}%)")
print(f"Worst performer: {worst_stock} ({summary.loc[worst_stock, 'total_return_%']:.2f}%)")
print(
    "Most volatile:   "
    f"{summary['annualised_volatility_%'].idxmax()} "
    f"({summary['annualised_volatility_%'].max():.2f}% annualised)"
)
print(
    "Least volatile:  "
    f"{summary['annualised_volatility_%'].idxmin()} "
    f"({summary['annualised_volatility_%'].min():.2f}% annualised)"
)

# ----------------------------------------------------------------------
# 6. Rolling volatility (chart 3)
# WHY: risk is not constant. A 30-day rolling standard deviation of
# daily returns shows WHEN each stock was calm or jumpy.
# ----------------------------------------------------------------------

rolling_vol = daily_returns.rolling(window=30).std() * np.sqrt(252)
rolling_vol.plot(title="30-day rolling volatility (annualised, %)")
plt.ylabel("Annualised volatility (%)")
plt.xlabel("Date")
plt.tight_layout()
plt.savefig("charts/03_rolling_volatility.png", dpi=150)
plt.close()

# ----------------------------------------------------------------------
# 7. Moving averages for RELIANCE (chart 4)
# A 50-day moving average = average close of the last 50 trading days;
# the 200-day is the same over 200 days. They smooth out daily noise
# so the underlying trend is visible. Traders watch whether the price
# is above/below these lines and whether the 50-day crosses the 200-day.
# ----------------------------------------------------------------------

reliance = close["RELIANCE"].copy()
ma50 = reliance.rolling(window=50).mean()
ma200 = reliance.rolling(window=200).mean()

plt.figure()
plt.plot(reliance.index, reliance, label="RELIANCE close", linewidth=1)
plt.plot(ma50.index, ma50, label="50-day moving average", linewidth=1.5)
plt.plot(ma200.index, ma200, label="200-day moving average", linewidth=1.5)
plt.title("RELIANCE — close price with 50-day and 200-day moving averages")
plt.ylabel("Price (Rs)")
plt.xlabel("Date")
plt.legend()
plt.tight_layout()
plt.savefig("charts/04_reliance_moving_averages.png", dpi=150)
plt.close()

print(
    f"\nRELIANCE latest close: Rs {reliance.iloc[-1]:.2f}, "
    f"50-day MA: Rs {ma50.iloc[-1]:.2f}, 200-day MA: Rs {ma200.iloc[-1]:.2f}"
)

# ----------------------------------------------------------------------
# 8. Correlation between stocks (chart 5)
# Correlation of DAILY RETURNS (not prices) between -1 and +1:
# +1 = always move together, 0 = no relation, -1 = opposite.
# WHY it matters: if two stocks move together, holding both does not
# reduce risk much. Low correlation = better diversification.
# TCS and INFY are both IT companies, so expect them to be correlated.
# ----------------------------------------------------------------------

correlation = daily_returns.corr()
print("\nCorrelation of daily returns:")
print(correlation.round(2).to_string())
correlation.round(2).to_csv("correlation.csv")

plt.figure(figsize=(7, 6))
sns.heatmap(correlation, annot=True, fmt=".2f", cmap="RdYlGn", vmin=-1, vmax=1)
plt.title("Correlation of daily returns")
plt.tight_layout()
plt.savefig("charts/05_correlation_heatmap.png", dpi=150)
plt.close()

# ----------------------------------------------------------------------
# 9. Monthly average daily returns (chart 6 + table)
# WHY: grouping by month shows whether gains/losses came steadily or
# in a few strong/weak months, and which months were bad for everyone.
# ----------------------------------------------------------------------

df["daily_return_%"] = df.groupby("symbol")["close"].pct_change() * 100
df["month"] = df["date"].dt.to_period("M").astype(str)

monthly = (
    df.groupby(["month", "symbol"])["daily_return_%"]
    .mean()
    .unstack()
    .round(3)
)
print("\nMonthly average daily return (%):")
print(monthly.to_string())
monthly.to_csv("monthly_avg_returns.csv")

plt.figure(figsize=(9, 8))
sns.heatmap(monthly, annot=True, fmt=".2f", cmap="RdYlGn", center=0)
plt.title("Monthly average daily return (%) by stock")
plt.xlabel("Stock")
plt.ylabel("Month")
plt.tight_layout()
plt.savefig("charts/06_monthly_avg_returns.png", dpi=150)
plt.close()

# Best and worst single month (by average daily return) per stock
for symbol in monthly.columns:
    best_month = monthly[symbol].idxmax()
    worst_month = monthly[symbol].idxmin()
    print(
        f"{symbol}: best month {best_month} ({monthly.loc[best_month, symbol]:.2f}%/day avg), "
        f"worst month {worst_month} ({monthly.loc[worst_month, symbol]:.2f}%/day avg)"
    )

print("\nDone. Charts saved in charts/, tables saved as CSV files.")
