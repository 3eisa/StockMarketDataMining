"""Build features and the prediction target from the cleaned prices.

Run from the repo root:
    python src/features.py

Input:  data/processed/prices_clean.csv
Output: data/processed/features.csv

Every feature on day t uses only prices up to and including day t's close.
Only the target looks forward (the next 5 trading days), because it is what we predict.
"""

from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
IN_FILE = ROOT / "data" / "processed" / "prices_clean.csv"
OUT_FILE = ROOT / "data" / "processed" / "features.csv"

MA_WINDOWS = [5, 20, 50]  # moving averages: 1 week, 1 month, ~1 quarter of trading days
VOL_WINDOWS = [5, 20]  # rolling volatility: 1 week, 1 month
HORIZON = 5  # target: volatility over the next 5 trading days (next week)


def add_features(g: pd.DataFrame) -> pd.DataFrame:
    """Features for one ticker. g is sorted by date."""
    g = g.copy()
    price = g["adj_close"]

    # returns
    g["return"] = price.pct_change()
    g["log_return"] = np.log(price).diff()

    # moving averages, plus price relative to each one (comparable across stocks)
    for w in MA_WINDOWS:
        g[f"ma_{w}"] = price.rolling(w).mean()
        g[f"price_to_ma_{w}"] = price / g[f"ma_{w}"] - 1

    # rolling volatility: standard deviation of daily log returns
    for w in VOL_WINDOWS:
        g[f"vol_{w}"] = g["log_return"].rolling(w).std()

    # trading activity: today's volume compared with the last 20 days
    g["volume_ratio_20"] = g["volume"] / g["volume"].rolling(20).mean()

    # day's range as a share of the close (another sign of how wild the day was)
    g["range_pct"] = (g["high"] - g["low"]) / g["close"]

    # TARGET: volatility of the next 5 trading days (days t+1 .. t+5)
    g["target_vol_next_5"] = g["log_return"].rolling(HORIZON).std().shift(-HORIZON)
    return g


def main() -> None:
    df = pd.read_csv(IN_FILE, parse_dates=["date"]).sort_values(["ticker", "date"])
    rows_in = len(df)

    df = df.groupby("ticker", group_keys=False)[df.columns].apply(add_features)

    feature_cols = [c for c in df.columns if c.startswith(
        ("return", "log_return", "ma_", "price_to_ma_", "vol_", "volume_ratio", "range_pct"))]

    # The first 49 days of each ticker have no 50-day average yet (and no return on day 1): drop them.
    warmup = df[feature_cols].isna().any(axis=1)
    df = df[~warmup].reset_index(drop=True)

    # The last 5 days have no "next week" yet: target stays empty, models skip these rows.
    no_target = int(df["target_vol_next_5"].isna().sum())

    OUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT_FILE, index=False)

    print(f"rows in                          {rows_in:>7,}")
    print(f"warm-up rows dropped (first 49)  {int(warmup.sum()):>7,}")
    print(f"rows out                         {len(df):>7,}")
    print(f"rows without target (last 5)     {no_target:>7,}")
    print(f"features ({len(feature_cols)}): {', '.join(feature_cols)}")
    print(f"Saved to {OUT_FILE.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
