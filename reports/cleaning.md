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
