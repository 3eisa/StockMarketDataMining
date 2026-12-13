# Features

Script: `src/features.py`. Input `data/processed/prices_clean.csv`, output `data/processed/features.csv`.

All features are built per stock from `adj_close` (the price adjusted for dividends and splits).

## Feature list

| Feature | Meaning |
|---|---|
| `return` | Daily % change in price |
| `log_return` | Daily log return, ln(price today / price yesterday). Used for volatility because log returns add up over days. |
| `ma_5`, `ma_20`, `ma_50` | Moving average of the price over 5, 20 and 50 trading days (1 week, 1 month, about 1 quarter) |
| `price_to_ma_5`, `_20`, `_50` | How far the price is above or below each moving average, in %. Unlike the raw averages, this can be compared between a $50 stock and a $500 stock. |
| `vol_5`, `vol_20` | Volatility: standard deviation of daily log returns over the last 5 and 20 days |
| `volume_ratio_20` | Today's volume divided by the 20-day average volume. Above 1 means unusually busy trading. |
| `range_pct` | (high - low) / close: how far the price moved within the day |

## Target

`target_vol_next_5`: the standard deviation of daily log returns over the **next 5 trading days** (t+1 to t+5). This is the "next-week volatility" we predict.

Volatility here is daily, not annualized. Multiply by √252 (about 15.9) to get the yearly figure often quoted in finance. Average next-week volatility across all stocks is 0.0156, about 25% a year.

## No future data in the features

Each feature on day t uses only prices up to day t's close. Only the target looks forward.

We tested this: changing every price after day 500 left all features up to day 500 unchanged, while the target on day 500 changed, as it should. The target was also checked against a manual calculation.

## Rows

| | Rows |
|---|---|
| Clean prices in | 23,826 |
| Warm-up rows dropped (first 49 days per stock, before the 50-day average exists) | 931 |
| Rows out (1,205 per ticker) | 22,895 |
| Rows without a target (the last 5 days, no "next week" yet) | 95 |

The 95 rows without a target are kept in the file, but models must skip them.

## Standardization

Code: `src/preprocess.py`. The models import it; it is not a separate step to run.

**What:** each model feature is turned into a z-score: (value - mean) / standard deviation, so every feature has mean 0 and standard deviation 1. K-means measures distances, so without this the feature with the biggest numbers would decide the clusters on its own.

**Features used by the models (9):** `return`, `log_return`, `price_to_ma_5`, `price_to_ma_20`, `price_to_ma_50`, `vol_5`, `vol_20`, `volume_ratio_20`, `range_pct`. Raw price levels (`open`, `close`, `ma_5`, ...) are left out, because they mostly say how expensive a share is, not how it behaves.

**No leaking test data:**

- The data is split by date, never at random. The last 20% of trading days (2025-12-09 to 2026-11-20) is the test set.
- The 5 trading days before the split are removed from training. Their target (next week's volatility) would use prices from the test period.
- The mean and standard deviation come from the training data only, then the same numbers are applied to the test data.
- In cross-validation the scaler sits inside the model pipeline, so it is re-fitted on each fold's training part.

**Checked:** the scaler's means match the training data and not the full data; scaled training features have mean 0 and standard deviation 1; there are 6 trading days between the last training day and the first test day.

| Set | Dates | Rows |
|---|---|---|
| Train | 2022-02-10 to 2025-12-01 | 17,190 |
| Test | 2025-12-09 to 2026-11-20 | 4,320 |

(18 stocks; the S&P 500 is left out of the models, and the last 5 days have no target.)
