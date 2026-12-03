"""Fetching price data from APIs and caching it in SQLite."""
import sqlite3
from datetime import date, timedelta

import pandas as pd
import requests

DB_PATH = "prices.db"


def get_connection(db_path=DB_PATH):
    """Open the database and create the prices table if it is missing."""
    conn = sqlite3.connect(db_path)
    conn.execute(
        """CREATE TABLE IF NOT EXISTS prices (
               symbol TEXT NOT NULL,
               date   TEXT NOT NULL,
               close  REAL NOT NULL,
               PRIMARY KEY (symbol, date)
           )"""
    )
    return conn


def save_prices(conn, symbol, series):
    """Store a pandas Series (index = dates, values = prices)."""
    rows = [(symbol, d.strftime("%Y-%m-%d"), float(v)) for d, v in series.items()]
    conn.executemany("INSERT OR REPLACE INTO prices VALUES (?, ?, ?)", rows)
    conn.commit()


def load_prices(conn, symbol):
    """Read cached prices for one symbol as a pandas Series."""
    df = pd.read_sql_query(
        "SELECT date, close FROM prices WHERE symbol = ? ORDER BY date",
        conn,
        params=(symbol,),
    )
    if df.empty:
        return pd.Series(dtype=float, name=symbol)
    return pd.Series(df["close"].values, index=pd.to_datetime(df["date"]), name=symbol)


def fetch_stock(symbol, years=3):
    """Download daily closing prices for a stock/ETF using yfinance."""
    import yfinance as yf

    df = yf.download(symbol, period=f"{years}y", progress=False, auto_adjust=True)
    if df.empty:
        raise ValueError(f"No data found for '{symbol}'. Check the ticker.")
    close = df["Close"]
    if isinstance(close, pd.DataFrame):  # newer yfinance returns a DataFrame
        close = close.iloc[:, 0]
    return close.dropna()


def fetch_mutual_fund(scheme_code):
    """Download NAV history of an Indian mutual fund from mfapi.in."""
    resp = requests.get(f"https://api.mfapi.in/mf/{scheme_code}", timeout=15)
    resp.raise_for_status()
    data = resp.json().get("data", [])
    if not data:
        raise ValueError(f"No data found for scheme code '{scheme_code}'.")
    df = pd.DataFrame(data)
    df["date"] = pd.to_datetime(df["date"], format="%d-%m-%Y")
    df["nav"] = df["nav"].astype(float)
    return pd.Series(df["nav"].values, index=df["date"]).sort_index()


def get_prices(conn, symbol, kind="stock"):
    """Return prices from the cache; refresh from the API if data is old."""
    cached = load_prices(conn, symbol)
    is_fresh = (not cached.empty) and cached.index[-1].date() >= date.today() - timedelta(days=4)
    if is_fresh:
        return cached
    try:
        fresh = fetch_stock(symbol) if kind == "stock" else fetch_mutual_fund(symbol)
        save_prices(conn, symbol, fresh)
        return load_prices(conn, symbol)
    except Exception:
        if not cached.empty:  # API failed, but old data is better than none
            return cached
        raise
