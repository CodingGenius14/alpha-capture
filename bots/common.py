import pandas as pd
from sqlalchemy import text

from config import BENCHMARK


def get_rebalance_dates(engine, lookback_days=400):
    sql = """
    SELECT date FROM prices
    WHERE ticker = :ticker
    ORDER BY date
    """

    with engine.connect() as conn:
        prices = pd.read_sql(text(sql), conn, params={"ticker": BENCHMARK})

    prices["date"] = pd.to_datetime(prices["date"])

    cutoff = prices["date"].min() + pd.Timedelta(days=lookback_days)
    prices = prices[prices["date"] >= cutoff]

    dates = prices["date"]

    weekly_dates = dates.groupby(dates.dt.to_period("W")).max()

    return list(weekly_dates.dt.date)
