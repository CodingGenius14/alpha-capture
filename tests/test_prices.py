import pytest

from engine.prices import get_engine, get_price


def test_weekend_returns_friday_close():
    engine = get_engine()
    assert get_price(engine, "AAPL", "2026-12-20") == pytest.approx(337.76, abs=0.01) 


def test_missing_day_returns_previous_close():
    engine = get_engine()
    assert get_price(engine, "AAPL", "2026-12-22") == pytest.approx(342.01, abs=0.01)


def test_before_data_returns_none():
    engine = get_engine()
    assert get_price(engine, "AAPL", "2013-10-20") is None