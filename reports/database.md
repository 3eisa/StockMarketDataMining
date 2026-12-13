# Database

Script: `src/load_db.py`. Output: `data/stocks.db` (SQLite, about 10 MB), rebuilt from scratch on every run.

## Tables

| Table | Rows | Content |
|---|---|---|
| `stocks` | 19 | Ticker, sector, and whether it is the benchmark (S&P 500) |
| `prices_raw` | 23,826 | Prices as downloaded |
| `prices_clean` | 23,826 | Prices after cleaning, with the `extreme_move` flag |
| `features` | 22,895 | Features and the next-week volatility target |

## Design choices

- **Primary key (ticker, date)** in every price table, so a stock can never have the same day twice. Tested: inserting a duplicate day is rejected.
- **`stocks` table** holds the sector once per ticker, instead of repeating it on every row. The other tables link to it through `ticker`.
- **Raw and clean prices are both kept**, so the effect of cleaning can be checked with a query.
- **Dates are stored as text (YYYY-MM-DD)**, which SQLite sorts and compares correctly.
- **Indexes on `date`** make queries over a time period fast.
- The row count of every table is checked against its CSV file after loading.

## Example results

Average yearly volatility per sector (from the `features` table):

| Sector | Volatility |
|---|---|
| Consumer Discretionary | 36.2% |
| Technology | 33.7% |
| Energy | 26.9% |
| Financials | 25.1% |
| Healthcare | 23.3% |
| Consumer Staples | 18.3% |

The 2 biggest daily moves (log returns) were NVDA +27.4% (2026-11-23) and UNH -25.3% (2025-04-17).

The queries are in the README under "Database".
