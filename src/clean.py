"""Clean the raw prices downloaded by collect.py.

Run from the repo root:
    python src/clean.py

Input:  data/raw/prices.csv
Output: data/processed/prices_clean.csv

Steps:
  1. Remove duplicate rows
  2. Put every ticker on the same trading calendar, so missing days show up as empty rows
  3. Set the correct data type for every column
  4. Treat impossible values as missing: zero volume, zero or negative prices,
     and days where high/low do not match open/close
  5. Fill short gaps (up to MAX_FILL_DAYS) from the previous day; drop anything longer
  6. Find extreme daily moves. A move that jumps and reverses the next day is a data
     error and gets replaced; any other extreme move is real and is kept, with a flag.
"""

from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW_FILE = ROOT / "data" / "raw" / "prices.csv"
OUT_FILE = ROOT / "data" / "processed" / "prices_clean.csv"

PRICE_COLS = ["open", "high", "low", "close", "adj_close"]
VALUE_COLS = PRICE_COLS + ["volume"]
MAX_FILL_DAYS = 3  # longer gaps are dropped, not invented
OUTLIER_Z = 5.0  # a daily return this many standard deviations from the stock's mean is "extreme"
REVERSAL_SHARE = 0.3  # next day undoes at least 70% of the move -> treated as a data error


def load_raw() -> pd.DataFrame:
    return pd.read_csv(RAW_FILE, parse_dates=["date"])


def fix_types(df: pd.DataFrame) -> pd.DataFrame:
    """Dates as datetime, text as string, prices as float. Volume stays float
    until gaps are filled (an int column cannot hold missing values)."""
    df["date"] = pd.to_datetime(df["date"])
    df["ticker"] = df["ticker"].astype("string")
    df["sector"] = df["sector"].astype("string")
    df[VALUE_COLS] = df[VALUE_COLS].apply(pd.to_numeric, errors="coerce").astype("float64")
    return df


def remove_duplicates(df: pd.DataFrame, log: dict) -> pd.DataFrame:
    before = len(df)
    df = df.drop_duplicates()  # fully identical rows
    log["exact duplicate rows removed"] = before - len(df)

    before = len(df)
    df = df.drop_duplicates(subset=["date", "ticker"], keep="last")  # same day twice, keep latest
    log["duplicate (date, ticker) rows removed"] = before - len(df)
    return df


def align_calendar(df: pd.DataFrame, log: dict) -> pd.DataFrame:
    """Give every ticker a row for every trading day that any ticker has.

    A day that is missing for one ticker becomes a row with empty values,
    so the next step can see it and handle it.
    """
    sectors = df.drop_duplicates("ticker").set_index("ticker")["sector"]
    full_index = pd.MultiIndex.from_product(
        [sorted(df["date"].unique()), sorted(df["ticker"].unique())], names=["date", "ticker"]
    )
    before = len(df)
    df = df.set_index(["date", "ticker"]).reindex(full_index).reset_index()
    df["sector"] = df["ticker"].map(sectors)
    log["missing trading days added as empty rows"] = len(df) - before
    return df


def mark_impossible_as_missing(df: pd.DataFrame, log: dict) -> pd.DataFrame:
    zero_volume = df["volume"] == 0
    bad_price = (df[PRICE_COLS] <= 0).any(axis=1)
    inconsistent = (
        (df["high"] < df[["open", "close"]].max(axis=1))
        | (df["low"] > df[["open", "close"]].min(axis=1))
        | (df["high"] < df["low"])
    )
    log["zero-volume values set to missing"] = int(zero_volume.sum())
    log["rows with zero/negative price set to missing"] = int(bad_price.sum())
    log["rows with high/low not matching open/close"] = int((inconsistent & ~bad_price).sum())
    df.loc[zero_volume, "volume"] = float("nan")
    df.loc[bad_price | inconsistent, PRICE_COLS] = float("nan")
    return df


def fill_short_gaps(df: pd.DataFrame, log: dict) -> pd.DataFrame:
    log["missing values before filling"] = int(df[VALUE_COLS].isna().sum().sum())
    df = df.sort_values(["ticker", "date"])
    df[VALUE_COLS] = df.groupby("ticker")[VALUE_COLS].ffill(limit=MAX_FILL_DAYS)

    still_missing = df[VALUE_COLS].isna().any(axis=1)
    log["rows dropped (gap longer than 3 days)"] = int(still_missing.sum())
    df = df[~still_missing].copy()
    df["volume"] = df["volume"].round().astype("int64")
    return df


def daily_log_return(df: pd.DataFrame) -> pd.Series:
    return df.groupby("ticker")["adj_close"].transform(lambda s: np.log(s).diff())


def handle_outliers(df: pd.DataFrame, log: dict) -> pd.DataFrame:
    """Flag extreme daily moves; replace the ones that look like data errors."""
    df = df.sort_values(["ticker", "date"]).reset_index(drop=True)
    ret = daily_log_return(df)
    z = ret.groupby(df["ticker"]).transform(lambda s: (s - s.mean()) / s.std())
    next_ret = ret.groupby(df["ticker"]).shift(-1)

    extreme = z.abs() > OUTLIER_Z
    reverses = (np.sign(ret) != np.sign(next_ret)) & ((ret + next_ret).abs() < REVERSAL_SHARE * ret.abs())
    data_error = extreme & reverses
    # the day after a bad tick is just the price coming back, not a real move
    snap_back = data_error.groupby(df["ticker"]).shift(1, fill_value=False)
    real_move = extreme & ~data_error & ~snap_back

    log["extreme daily moves (|z| > 5)"] = int(extreme.sum())
    log["  of which data errors (jump and reverse)"] = int(data_error.sum())
    log["  of which real moves, kept and flagged"] = int(real_move.sum())

    if data_error.any():  # replace the bad day with the previous day's prices
        df.loc[data_error, PRICE_COLS] = float("nan")
        df[PRICE_COLS] = df.groupby("ticker")[PRICE_COLS].ffill(limit=1)

    df["extreme_move"] = real_move
    return df


def main() -> None:
    log: dict = {}
    df = load_raw()
    log["raw rows"] = len(df)

    df = remove_duplicates(df, log)
    df = align_calendar(df, log)
    df = fix_types(df)
    df = mark_impossible_as_missing(df, log)
    df = fill_short_gaps(df, log)
    df = handle_outliers(df, log)

    df = df.sort_values(["ticker", "date"]).reset_index(drop=True)
    log["clean rows"] = len(df)

    OUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT_FILE, index=False)

    width = max(len(k) for k in log)
    for step, value in log.items():
        print(f"{step:<{width}}  {value:>6,}")
    print(f"Saved to {OUT_FILE.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
