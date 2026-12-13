"""Clean the raw prices downloaded by collect.py.

Run from the repo root:
    python src/clean.py

Input:  data/raw/prices.csv
Output: data/processed/prices_clean.csv

Steps so far:
  1. Remove duplicate rows
  2. Put every ticker on the same trading calendar, so missing days show up as empty rows
  3. Treat impossible values (zero volume, zero or negative prices) as missing
  4. Fill short gaps (up to MAX_FILL_DAYS) from the previous day; drop anything longer
"""

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW_FILE = ROOT / "data" / "raw" / "prices.csv"
OUT_FILE = ROOT / "data" / "processed" / "prices_clean.csv"

PRICE_COLS = ["open", "high", "low", "close", "adj_close"]
VALUE_COLS = PRICE_COLS + ["volume"]
MAX_FILL_DAYS = 3  # longer gaps are dropped, not invented


def load_raw() -> pd.DataFrame:
    return pd.read_csv(RAW_FILE, parse_dates=["date"])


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
    log["zero-volume values set to missing"] = int(zero_volume.sum())
    log["rows with zero/negative price set to missing"] = int(bad_price.sum())
    df.loc[zero_volume, "volume"] = pd.NA
    df.loc[bad_price, PRICE_COLS] = pd.NA
    return df


def fill_short_gaps(df: pd.DataFrame, log: dict) -> pd.DataFrame:
    log["missing values before filling"] = int(df[VALUE_COLS].isna().sum().sum())
    df = df.sort_values(["ticker", "date"])
    df[VALUE_COLS] = df.groupby("ticker")[VALUE_COLS].ffill(limit=MAX_FILL_DAYS)

    still_missing = df[VALUE_COLS].isna().any(axis=1)
    log["rows dropped (gap longer than 3 days)"] = int(still_missing.sum())
    df = df[~still_missing].copy()
    df["volume"] = df["volume"].astype("int64")
    return df


def main() -> None:
    log: dict = {}
    df = load_raw()
    log["raw rows"] = len(df)

    df = remove_duplicates(df, log)
    df = align_calendar(df, log)
    df = mark_impossible_as_missing(df, log)
    df = fill_short_gaps(df, log)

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
