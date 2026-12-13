# Data Collection

*Ogoluwa. Code: `src/config.py`, `src/collect.py`. Notes: `reports/data_source.md`.*

## Choosing the stocks

We picked 18 large US companies, three from each of six sectors:

| Sector | Stocks |
|---|---|
| Technology | AAPL, MSFT, NVDA |
| Financials | JPM, BAC, GS |
| Healthcare | JNJ, PFE, UNH |
| Energy | XOM, CVX, COP |
| Consumer Staples | KO, PG, WMT |
| Consumer Discretionary | AMZN, TSLA, MCD |

Spreading the stocks across sectors gives the clustering step real differences to find. Large, heavily traded companies also have clean, complete price histories. We added the S&P 500 index (`^GSPC`) as a benchmark for the market as a whole. It is used to measure how closely each stock follows the market, and it is left out of the clustering and the prediction models.

The date range is fixed at 1 December 2021 to 30 November 2026, five full years. Fixing the dates in `src/config.py` means every run downloads the same period, and every later script reads the stock list and dates from that one file.

## Data source

The prices come from Yahoo Finance through `yfinance` (version 1.8.0), an open-source Python library that reads Yahoo's public price data. Yahoo does not make the library, and it needs no API key. The data was downloaded on 13 December 2026.

For each stock and trading day we collected the open, high, low and close price, the adjusted close and the number of shares traded. The adjusted close corrects past prices for dividends and stock splits, so returns calculated from it are not distorted by a split or a dividend payment. All later analysis uses the adjusted close.

## The collection script

`src/collect.py` downloads one ticker at a time and saves everything to a single file, `data/raw/prices.csv`, with one row per stock and day. It waits one second between requests and retries a failed download up to three times. A full run makes about 20 requests and takes about 30 seconds.

The result was 1,254 trading days for each of the 19 tickers, 23,826 rows in total. A first check found no missing values, no duplicate rows and no zero or negative prices. One row had zero trading volume: the S&P 500 on 24 May 2023, which is a gap in Yahoo's index data rather than a real zero. We left it for the cleaning step.

## Terms of use

Yahoo Finance data is meant for personal, non-commercial use, and we used it only for this course project. Yahoo does not publish a request limit, so the script keeps its requests slow and few. We also do not share the raw prices: the `data/` folder is excluded from the repository, and anyone who needs the data runs `src/collect.py` to download it. Because the prices come from a free source, they may contain errors, so the cleaning step checks them before any analysis.
