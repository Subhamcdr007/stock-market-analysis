"""
Fetch real historical daily price data for 5 NSE stocks from Yahoo Finance.

Run this once to (re)download the raw data into data/stock_prices.csv.
The analysis notebook then works from that saved CSV, so it can be
re-run any time without internet.
"""

import pandas as pd
import yfinance as yf

# 5 well-known NSE stocks from different sectors:
# RELIANCE (energy/conglomerate), TCS (IT), INFY (IT),
# HDFCBANK (banking), ITC (FMCG)
TICKERS = {
    "RELIANCE.NS": "RELIANCE",
    "TCS.NS": "TCS",
    "INFY.NS": "INFY",
    "HDFCBANK.NS": "HDFCBANK",
    "ITC.NS": "ITC",
}

frames = []
for yahoo_ticker, symbol in TICKERS.items():
    print(f"Downloading {yahoo_ticker} ...")
    # period="2y" = roughly the last 2 years of daily data
    # auto_adjust=True adjusts prices for splits/dividends
    hist = yf.Ticker(yahoo_ticker).history(period="2y", auto_adjust=True)
    if hist.empty:
        raise SystemExit(f"No data returned for {yahoo_ticker}")
    hist = hist.reset_index()
    hist["Symbol"] = symbol
    frames.append(hist)

df = pd.concat(frames, ignore_index=True)

# Keep only the columns we need and give them simple names
df = df[["Date", "Symbol", "Open", "High", "Low", "Close", "Volume"]]
df.columns = ["date", "symbol", "open", "high", "low", "close", "volume"]

# Date from Yahoo includes a timezone; keep just the calendar date
df["date"] = pd.to_datetime(df["date"]).dt.date

# If we download during market hours, today's row is incomplete
# (the market has not closed yet), so drop today's date.
import datetime

today = datetime.date.today()
if df["date"].max() == today:
    print(f"Dropping incomplete current trading day: {today}")
    df = df[df["date"] < today]

df = df.sort_values(["symbol", "date"]).reset_index(drop=True)
df.to_csv("data/stock_prices.csv", index=False)

print(df.groupby("symbol").size())
print("Date range:", df["date"].min(), "to", df["date"].max())
print("Saved data/stock_prices.csv with", len(df), "rows")
