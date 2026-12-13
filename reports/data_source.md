# Data Source and Terms of Use

## Source

| | |
|---|---|
| Provider | Yahoo Finance |
| Access | `yfinance` Python library, version 1.8.0 |
| Script | `src/collect.py` |
| Stocks and dates | `src/config.py` |
| Downloaded on | 2026-12-13 |

`yfinance` is an open-source library that reads Yahoo Finance's public price data. It is not made by Yahoo and has no official API key.

## What we collected

- 18 US stocks (3 from each of 6 sectors) and the S&P 500 index (`^GSPC`) as a benchmark
- Daily prices from 2021-12-01 to 2026-11-30: 1,254 trading days per ticker
- 23,826 rows in total, saved to `data/raw/prices.csv`

## Columns

| Column | Meaning |
|---|---|
| `date` | Trading day |
| `ticker` | Stock symbol, e.g. `AAPL` |
| `sector` | Sector from `config.py` (`Benchmark` for the S&P 500) |
| `open`, `high`, `low`, `close` | Prices for the day in US dollars |
| `adj_close` | Close price adjusted for dividends and stock splits. Use this one for returns. |
| `volume` | Number of shares traded that day |

## First look at the raw data

- No missing values and no duplicate (date, ticker) rows
- No zero or negative prices
- One row with zero volume: `^GSPC` on 2023-05-24. This is a gap in Yahoo's index volume, not a real zero. It is left for the cleaning step.

## Terms of use

- Yahoo Finance data is meant for personal, non-commercial use. We use it only for this course project.
- We do not share the raw data. `data/` is in `.gitignore`, so prices are never committed. Anyone who needs the data runs `src/collect.py` themselves.
- Yahoo does not publish a request limit. The script sends one request per ticker, waits 1 second between them and retries at most 3 times, so a full run is about 20 requests.
- Prices come from Yahoo and may contain errors. The cleaning step checks for them before any analysis.
