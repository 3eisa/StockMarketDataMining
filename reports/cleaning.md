# Data Cleaning

Script: `src/clean.py`. Input `data/raw/prices.csv`, output `data/processed/prices_clean.csv`.

## Missing values and duplicates

| Check | Decision | Result |
|---|---|---|
| Exact duplicate rows | Remove | 0 found |
| Same ticker on the same day twice | Keep the latest row | 0 found |
| Trading days missing for a ticker | Give every ticker a row for every trading day, so gaps become visible | 0 found: all 19 tickers have the same 1,254 days |
| Zero volume | Treat as missing (a traded index or stock never has 0 volume) | 1 found: `^GSPC` on 2023-05-24 |
| Zero or negative prices | Treat as missing | 0 found |
| Filling missing values | Copy the previous day's value, for at most 3 days in a row. Longer gaps are dropped, because filling them would invent prices. | 1 value filled, 0 rows dropped |

Result: 23,826 rows in and 23,826 rows out, with no missing values and no duplicates.

**Why forward fill and not the average:** a price is closest to the last known price. An average over the whole period would put prices from other years into the gap. We only fill forward (from the past), never backward, so no future information leaks into the data.

## Data types

| Column | Type |
|---|---|
| `date` | datetime |
| `ticker`, `sector` | text |
| `open`, `high`, `low`, `close`, `adj_close` | decimal number (float) |
| `volume` | whole number (int) |
| `extreme_move` | true/false |

## Outliers

**Price checks.** A day where the high is below the open or close (or the low is above them) is impossible, so its prices are treated as missing and filled from the previous day. Found: 0.

**Extreme daily moves.** We compute each stock's daily log return from `adj_close` and its z-score (how many standard deviations the day is from that stock's average day). A move with |z| > 5 is extreme. Found: 47.

**Real move or data error?** A data error usually jumps and then snaps back the next day. If the next day undoes at least 70% of the move, the day is replaced with the previous day's prices. Otherwise the move is real and is kept.

| Result | Count |
|---|---|
| Extreme moves | 47 |
| Data errors (jump and snap back) | 0 |
| Real moves, kept | 47 |

All 47 are real market events, for example the tariff sell-off on 2025-04-03 and the rebound on 2025-04-09 (several stocks and the S&P 500), and UNH falling 22% on 2025-04-17 (a daily log return of -25%).

**Why we keep them:** our target is volatility. Removing or capping the biggest moves would remove the thing we are trying to predict. Instead, each one is marked in the `extreme_move` column, so charts and models can find them.

The data-error rule was tested on a fake series with one +50% bad tick: the tick was replaced with the previous day's price and nothing else was flagged.
