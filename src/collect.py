"""Download daily prices for every stock in config.py with yfinance.

Run from the repo root:
    python src/collect.py

Output: data/raw/prices.csv, one row per (date, ticker).
The raw data is saved as downloaded. Cleaning happens later, in a separate step.
"""

import sys
import time
from pathlib import Path

import pandas as pd
import yfinance as yf

sys.path.insert(0, str(Path(__file__).resolve().parent))
from config import BENCHMARK, END_DATE, INTERVAL, SECTOR_OF, START_DATE, TICKERS  # noqa: E402

OUT_FILE = Path(__file__).resolve().parent.parent / "data" / "raw" / "prices.csv"
PAUSE_SECONDS = 1.0  # wait between requests so we don't overload the API
MAX_TRIES = 3

COLUMNS = {
    "Open": "open",
    "High": "high",
    "Low": "low",
    "Close": "close",
    "Adj Close": "adj_close",
    "Volume": "volume",
}


def download_one(ticker: str) -> pd.DataFrame:
    """Download one ticker. Retries a few times if the request fails or comes back empty."""
    for attempt in range(1, MAX_TRIES + 1):
        try:
            df = yf.Ticker(ticker).history(
                start=START_DATE, end=END_DATE, interval=INTERVAL, auto_adjust=False
            )
            if not df.empty:
                break
            print(f"  {ticker}: empty result (try {attempt}/{MAX_TRIES})")
        except Exception as err:  # network errors, rate limits
            print(f"  {ticker}: {err} (try {attempt}/{MAX_TRIES})")
        time.sleep(PAUSE_SECONDS * 2 * attempt)
    else:
        raise RuntimeError(f"Could not download {ticker} after {MAX_TRIES} tries")

    df = df[list(COLUMNS)].rename(columns=COLUMNS)
    df.index = df.index.tz_localize(None).normalize()  # plain dates, no time zone
    df.index.name = "date"
    df = df.reset_index()
    df.insert(1, "ticker", ticker)
    df.insert(2, "sector", SECTOR_OF.get(ticker, "Benchmark"))
    return df


def main() -> None:
    all_tickers = TICKERS + [BENCHMARK]
    print(f"Downloading {len(all_tickers)} tickers, {START_DATE} to {END_DATE} (end excluded)")

    frames = []
    for i, ticker in enumerate(all_tickers, start=1):
        df = download_one(ticker)
        print(f"[{i:2}/{len(all_tickers)}] {ticker:6} {len(df):5} rows  "
              f"{df['date'].min().date()} -> {df['date'].max().date()}")
        frames.append(df)
        time.sleep(PAUSE_SECONDS)

    prices = pd.concat(frames, ignore_index=True)
    OUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    prices.to_csv(OUT_FILE, index=False)
    print(f"Saved {len(prices):,} rows to {OUT_FILE.relative_to(OUT_FILE.parents[2])}")


if __name__ == "__main__":
    main()
