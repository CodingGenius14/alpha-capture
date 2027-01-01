import os
import pandas as pd
from datetime import date, timedelta

import yfinance as yf
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

from config import TICKERS, START_DATE


def get_engine():
    load_dotenv()
    url = os.environ["DATABASE_URL"]
    return create_engine(url)


def download_prices():
    data = yf.download(TICKERS, start=START_DATE, end=date.today().isoformat(), auto_adjust=True)
    prices = data["Close"].stack().reset_index()
    prices = prices.rename(columns={"Date": "date", "Ticker": "ticker", 0: "adj_close"})
    prices = prices.dropna()
    return prices


def create_table(engine):
    sql = """
    CREATE TABLE IF NOT EXISTS prices(
        ticker TEXT NOT NULL,
        date DATE NOT NULL,
        adj_close DOUBLE PRECISION NOT NULL,
        PRIMARY KEY (ticker, date)
    )
    """
    with engine.begin() as conn:
        conn.execute(text(sql))


def save_prices(engine, prices):
    sql = """
    INSERT INTO prices (ticker, date, adj_close) 
    VALUES (:ticker, :date, :adj_close)
    ON CONFLICT (ticker, date) DO NOTHING
    """
    rows = prices.to_dict("records")
    with engine.begin() as conn:
        conn.execute(text(sql), rows)
    print(f"Tried to insert {len(rows)} rows")


def get_price(engine, ticker, as_of_date):
    sql = """
    SELECT adj_close FROM prices
    WHERE ticker = :ticker AND date <= :as_of_date
    ORDER BY date DESC
    LIMIT 1
    """
    with engine.connect() as conn:
        result = conn.execute(text(sql), {"ticker": ticker, "as_of_date": as_of_date})
        return result.scalar()


def get_price_history(engine, as_of_date, lookback_days=400):
    start_date = as_of_date - timedelta(days=lookback_days)

    sql = """
    SELECT date, ticker, adj_close FROM prices
    WHERE :start_date < date AND date <= :as_of_date
    ORDER BY date
    """

    with engine.connect() as conn:
        prices = pd.read_sql(text(sql), conn, params={"start_date": start_date, "as_of_date": as_of_date})


    prices["date"] = pd.to_datetime(prices["date"])

    return pd.pivot(prices, index="date", columns="ticker", values="adj_close")

if __name__ == "__main__":
    engine = get_engine()
    prices = download_prices()
    create_table(engine)
    save_prices(engine, prices)
