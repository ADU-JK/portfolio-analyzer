# Portfolio Analyzer

A web app that takes your stock and mutual fund holdings, downloads their price history, and shows returns, risk, and allocation with charts.

<!-- Add a screenshot here after you run the app: ![App screenshot](screenshot.png) -->

## Features
- Fetches stock/ETF prices (via `yfinance`) and Indian mutual fund NAVs (via mfapi.in)
- Caches data in **SQLite** so the APIs are not called on every run
- Calculates annualized return, volatility, Sharpe ratio, and max drawdown
- Shows portfolio allocation (pie chart) and growth over time (line chart)
- Unit tests for the maths and the database layer (`pytest`)

## Tech stack
Python, pandas, NumPy, SQLite, Streamlit, Matplotlib, requests, pytest

## Project structure
```
portfolio-analyzer/
├── app.py                 # Streamlit user interface
├── analyzer/
│   ├── data.py            # API calls + SQLite caching
│   └── metrics.py         # return, volatility, Sharpe, drawdown
└── tests/
    └── test_metrics.py
```

## How to run
```bash
git clone https://github.com/<your-username>/portfolio-analyzer.git
cd portfolio-analyzer
python -m venv .venv
# Windows: .venv\Scripts\activate    Mac/Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## Run the tests
```bash
pytest
```

## How the numbers are calculated
- **Annualized return (CAGR):** `(last price / first price) ^ (365.25 / days) - 1`
- **Volatility:** standard deviation of daily returns × √252
- **Sharpe ratio:** `(return - risk-free rate) / volatility` (risk-free rate set to 6%)
- **Max drawdown:** the largest fall from a previous peak

## Future improvements
- Compare the portfolio against an index (e.g. Nifty 50)
- Add SIP (monthly investment) simulation
