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
