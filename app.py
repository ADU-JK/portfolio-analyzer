"""Portfolio Analyzer - run with:  streamlit run app.py"""
import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

from analyzer import data, metrics

st.set_page_config(page_title="Portfolio Analyzer", layout="wide")
st.title("Portfolio Analyzer")
st.write(
    "Add your holdings, then click **Analyze**. Use **stock** for tickers like "
    "`AAPL` or `RELIANCE.NS`, and **mf** for Indian mutual fund scheme codes "
    "(find them at mfapi.in)."
)

default = pd.DataFrame(
    {"symbol": ["AAPL", "MSFT", "RELIANCE.NS"],
     "type": ["stock", "stock", "stock"],
     "amount": [50000.0, 30000.0, 20000.0]}
)
holdings = st.data_editor(
    default,
    num_rows="dynamic",
    column_config={
        "type": st.column_config.SelectboxColumn(options=["stock", "mf"], required=True),
        "amount": st.column_config.NumberColumn("amount invested", min_value=0.0),
    },
    use_container_width=True,
)

if st.button("Analyze"):
    holdings = holdings.dropna()
    if holdings.empty:
        st.error("Please add at least one holding.")
        st.stop()

    conn = data.get_connection()
    series, errors = [], []
    for _, row in holdings.iterrows():
        symbol = str(row["symbol"]).strip()
        try:
            series.append(data.get_prices(conn, symbol, row["type"]).rename(symbol))
        except Exception as exc:
            errors.append(f"{symbol}: {exc}")

    for e in errors:
        st.warning(e)
    if not series:
        st.error("No data could be loaded.")
        st.stop()

    prices = metrics.combine_prices(series)
    if len(prices) < 30:
        st.error("Not enough overlapping dates between these holdings.")
        st.stop()

    kept = list(prices.columns)
    amounts = holdings[holdings["symbol"].str.strip().isin(kept)].set_index(
        holdings["symbol"].str.strip())["amount"].reindex(kept).tolist()
    weights = metrics.normalize_weights(amounts)

    # Per-asset table
    rets = metrics.daily_returns(prices)
    rows = []
    for col in kept:
        r, v = metrics.annualized_return(prices[col]), metrics.annualized_volatility(rets[col])
        rows.append({
            "Symbol": col,
            "Annual return": f"{r:.1%}",
            "Volatility": f"{v:.1%}",
            "Sharpe": f"{metrics.sharpe_ratio(r, v):.2f}",
            "Max drawdown": f"{metrics.max_drawdown(prices[col]):.1%}",
        })
    st.subheader("Each holding")
    st.dataframe(pd.DataFrame(rows), use_container_width=True)

    # Whole portfolio
    growth = metrics.portfolio_growth(prices, weights)
    port_ret = metrics.annualized_return(growth)
    port_vol = metrics.annualized_volatility(metrics.daily_returns(growth))
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Annual return", f"{port_ret:.1%}")
    c2.metric("Volatility", f"{port_vol:.1%}")
    c3.metric("Sharpe ratio", f"{metrics.sharpe_ratio(port_ret, port_vol):.2f}")
    c4.metric("Max drawdown", f"{metrics.max_drawdown(growth):.1%}")

    # Charts
    left, right = st.columns(2)
    fig1, ax1 = plt.subplots()
    ax1.pie(weights, labels=kept, autopct="%1.0f%%")
    ax1.set_title("Allocation")
    left.pyplot(fig1)

    fig2, ax2 = plt.subplots()
    ax2.plot(growth.index, growth.values)
    ax2.set_title("Growth of 100 invested")
    ax2.set_ylabel("Value")
    fig2.autofmt_xdate()
    right.pyplot(fig2)
