"""
Load data/stock_prices.csv into a SQLite database (sql/stocks.db)
so the SQL queries in queries.sql can be practised on real data.

SQLite is used because it needs no server or installation —
the whole database is one file. The SQL itself (GROUP BY, JOIN,
window functions like LAG and AVG OVER) is the same SQL used in
MySQL/PostgreSQL interviews.
"""

import sqlite3

import pandas as pd

df = pd.read_csv("data/stock_prices.csv")

conn = sqlite3.connect("sql/stocks.db")
# if_exists="replace" makes this script safe to re-run
df.to_sql("stock_prices", conn, if_exists="replace", index=False)

count = conn.execute("SELECT COUNT(*) FROM stock_prices").fetchone()[0]
print(f"Loaded {count} rows into sql/stocks.db, table: stock_prices")
conn.close()
