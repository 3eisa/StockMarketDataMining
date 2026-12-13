# Data Cleaning, Features and Database

*Ali. Code: `src/clean.py`, `src/features.py`, `src/preprocess.py`, `src/load_db.py`. Notes: `reports/cleaning.md`, `reports/features.md`, `reports/database.md`.*

## Cleaning

The raw data was already in good shape, but every check ran anyway, so the cleaning script would also catch problems in a future download.

| Check | What we did | Found |
|---|---|---|
| Duplicate rows, or the same stock twice on one day | Remove, keeping the latest row | 0 |
| Trading days missing for a stock | Give every stock a row for every trading day, so gaps show up | 0: all 19 tickers share the same 1,254 days |
| Zero volume | Treat as missing | 1 (S&P 500, 24 May 2023) |
| Zero or negative prices, or a high below the open or close | Treat as missing | 0 |
| Missing values | Copy the previous day's value, for at most 3 days in a row; drop longer gaps | 1 value filled, 0 rows dropped |

We filled gaps from the previous day because the last known price is the best guess for a missing one. An average over the whole period would mix in prices from other years. Filling only forward also means no information from the future enters the data. The cleaned data has 23,826 rows, the same as the raw data, with no missing values and no duplicates. Every column was also given a fixed type: dates as dates, prices as decimal numbers and volume as whole numbers.

## Outliers

We looked for extreme days using each stock's daily return and its z-score, the number of standard deviations a day is from that stock's average day. A move beyond 5 standard deviations counted as extreme. There were 47.

An extreme day can be a real market event or a data error. A data error usually jumps and snaps back the next day, so a day was treated as an error if the next day undid at least 70% of the move. None of the 47 did. They are real events, such as the tariff sell-off on 3 April 2025, the rebound on 9 April and UNH's 22% fall on 17 April 2025. We tested the rule on a fake price series with one bad +50% day, and it replaced that day and flagged nothing else.

We kept all 47 moves. The project predicts volatility, and removing the biggest moves would remove part of what we are trying to predict. Each one is marked in an `extreme_move` column instead, so charts and models can find them.

## Features

From the adjusted close price of each stock we built 12 features for every trading day:

| Feature | Meaning |
|---|---|
| `return`, `log_return` | Today's price change, as a percentage and as a log return |
| `ma_5`, `ma_20`, `ma_50` | Average price over the last 5, 20 and 50 trading days |
| `price_to_ma_5`, `_20`, `_50` | How far the price is above or below each average, in % |
| `vol_5`, `vol_20` | Volatility: standard deviation of daily log returns over the last 5 and 20 days |
| `volume_ratio_20` | Today's volume divided by the 20-day average volume |
| `range_pct` | The day's high minus its low, divided by the close |

The target is `target_vol_next_5`, the volatility of the next 5 trading days. Its average is 0.0156 a day, about 25% a year.

Every feature on a given day uses only prices up to that day's close; only the target looks forward. We tested this by changing all prices after day 500 of a stock: none of the features up to day 500 changed, while the target did, as it should. The first 49 days of each stock were dropped because the 50-day average does not exist yet, which leaves 22,895 rows (1,205 per ticker).

## Standardization and the train/test split

The models use 9 of the features. Raw price levels such as `ma_5` are left out, because they mostly show how expensive a share is. Each feature is standardized to mean 0 and standard deviation 1, because linear regression would otherwise give too much weight to the features with the biggest numbers. The clustering uses the same scaler on its own per-stock measures.

To keep test data out of training, the data is split by date. The last 20% of trading days (9 December 2025 to 20 November 2026) is the test set, and the 5 days before it are left out, because their target would use prices from the test period. The standardization uses the mean and standard deviation of the training data only. Training has 17,190 rows and the test set 4,320.

## Database

All data is stored in a SQLite database, `data/stocks.db`, which `src/load_db.py` rebuilds from scratch on every run.

| Table | Rows | Content |
|---|---|---|
| `stocks` | 19 | Each ticker with its sector, and whether it is the benchmark |
| `prices_raw` | 23,826 | Prices as downloaded |
| `prices_clean` | 23,826 | Prices after cleaning, with the `extreme_move` flag |
| `features` | 22,895 | Features and the next-week volatility target |

Each price table has the key (ticker, date), so a stock can never appear twice on the same day; inserting a duplicate is rejected. The sector is stored once per ticker in `stocks` instead of on every row. Keeping both raw and clean prices lets anyone check the effect of cleaning with a query. After loading, the script compares every table's row count with its source file.

A query on the `features` table shows the average yearly volatility per sector, from 18.3% for consumer staples to 36.2% for consumer discretionary stocks. Example queries are in the README.
