"""Stock list and date range for the whole project.

Every script imports from here, so changing a ticker or a date in this file
changes it everywhere.
"""

# 18 US large-cap stocks: 3 from each of 6 sectors.
# Different sectors move differently, which gives the clustering something to find.
STOCKS = {
    "Technology": ["AAPL", "MSFT", "NVDA"],
    "Financials": ["JPM", "BAC", "GS"],
    "Healthcare": ["JNJ", "PFE", "UNH"],
    "Energy": ["XOM", "CVX", "COP"],
    "Consumer Staples": ["KO", "PG", "WMT"],
    "Consumer Discretionary": ["AMZN", "TSLA", "MCD"],
}

# S&P 500 index, used as the market benchmark (for example to compute beta).
# It is not one of the stocks we cluster or predict.
BENCHMARK = "^GSPC"

# 5 years of daily prices. Fixed dates so every run downloads the same data.
# yfinance treats END as exclusive: the last day downloaded is 2026-11-30.
START_DATE = "2021-12-01"
END_DATE = "2026-12-01"
INTERVAL = "1d"

TICKERS = [t for group in STOCKS.values() for t in group]
SECTOR_OF = {t: sector for sector, group in STOCKS.items() for t in group}
