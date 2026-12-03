"""Portfolio maths. Every function here is pure, so it is easy to test."""
import numpy as np
import pandas as pd

TRADING_DAYS = 252


def combine_prices(series_list):
    """Join many price Series into one table, keeping only common dates."""
    return pd.concat(series_list, axis=1).dropna()


def daily_returns(prices):
    """Percentage change from one day to the next."""
    return prices.pct_change().dropna()


def annualized_return(prices):
    """CAGR: the yearly growth rate that turns the first price into the last."""
    days = (prices.index[-1] - prices.index[0]).days
    if days <= 0:
        raise ValueError("Need at least two different dates.")
    total = prices.iloc[-1] / prices.iloc[0]
    return total ** (365.25 / days) - 1


def annualized_volatility(returns):
    """Standard deviation of daily returns, scaled to one year."""
    return returns.std() * np.sqrt(TRADING_DAYS)


def sharpe_ratio(ann_return, ann_vol, risk_free=0.06):
    """Return earned per unit of risk (risk-free default 6%, similar to Indian bonds)."""
    if ann_vol == 0:
        return float("nan")
    return (ann_return - risk_free) / ann_vol


def max_drawdown(prices):
    """Biggest fall from a previous peak (a negative number)."""
    running_peak = prices.cummax()
    drawdown = prices / running_peak - 1
    return drawdown.min()


def normalize_weights(amounts):
    """Turn money amounts into weights that add up to 1."""
    total = sum(amounts)
    if total <= 0:
        raise ValueError("Total investment must be greater than zero.")
    return [a / total for a in amounts]


def portfolio_growth(prices, weights, initial=100.0):
    """Value over time of a buy-and-hold portfolio that starts at `initial`."""
    normalized = prices / prices.iloc[0]
    return (normalized * weights).sum(axis=1) * initial
