import pandas as pd
import pytest

from analyzer import data, metrics


def make_prices(values, start="2024-01-01"):
    idx = pd.date_range(start, periods=len(values), freq="D")
    return pd.Series(values, index=idx, dtype=float)


def test_daily_returns():
    r = metrics.daily_returns(make_prices([100, 110, 99]))
    assert r.iloc[0] == pytest.approx(0.10)
    assert r.iloc[1] == pytest.approx(-0.10)


def test_annualized_return_doubling_in_one_year():
    idx = pd.to_datetime(["2023-01-01", "2024-01-01"])
    prices = pd.Series([100.0, 200.0], index=idx)
    assert metrics.annualized_return(prices) == pytest.approx(1.0, abs=0.01)


def test_annualized_return_needs_two_dates():
    idx = pd.to_datetime(["2024-01-01", "2024-01-01"])
    prices = pd.Series([100.0, 100.0], index=idx)
    with pytest.raises(ValueError):
        metrics.annualized_return(prices)


def test_volatility_of_flat_prices_is_zero():
    r = metrics.daily_returns(make_prices([100, 100, 100, 100]))
    assert metrics.annualized_volatility(r) == 0


def test_max_drawdown():
    assert metrics.max_drawdown(make_prices([100, 120, 60, 90])) == pytest.approx(-0.5)


def test_normalize_weights():
    assert metrics.normalize_weights([50, 30, 20]) == pytest.approx([0.5, 0.3, 0.2])


def test_normalize_weights_rejects_zero_total():
    with pytest.raises(ValueError):
        metrics.normalize_weights([0, 0])


def test_portfolio_growth_equal_weights():
    prices = pd.concat([make_prices([100, 200]), make_prices([100, 100])], axis=1)
    growth = metrics.portfolio_growth(prices, [0.5, 0.5])
    assert growth.iloc[-1] == pytest.approx(150.0)


def test_combine_prices_keeps_common_dates_only():
    a = make_prices([1, 2, 3], start="2024-01-01")
    b = make_prices([4, 5, 6], start="2024-01-02")
    assert len(metrics.combine_prices([a, b])) == 2


def test_sharpe_zero_volatility_is_nan():
    assert pd.isna(metrics.sharpe_ratio(0.1, 0))


def test_database_save_and_load(tmp_path):
    conn = data.get_connection(str(tmp_path / "test.db"))
    original = make_prices([10, 11, 12]).rename("TEST")
    data.save_prices(conn, "TEST", original)
    loaded = data.load_prices(conn, "TEST")
    assert list(loaded.values) == [10, 11, 12]


def test_load_prices_unknown_symbol_is_empty(tmp_path):
    conn = data.get_connection(str(tmp_path / "test.db"))
    assert data.load_prices(conn, "NOPE").empty
