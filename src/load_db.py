"""Build the SQLite database from the CSV files.

Run from the repo root (after collect.py, clean.py and features.py):
    python src/load_db.py

Output: data/stocks.db, rebuilt from scratch on every run.

Tables:
  stocks        one row per ticker: its sector and whether it is the benchmark
  prices_raw    prices as downloaded (data/raw/prices.csv)
  prices_clean  prices after cleaning (data/processed/prices_clean.csv)
  features      features and target (data/processed/features.csv)

Every price/feature table has the primary key (ticker, date), so a stock can never
have the same day twice. Dates are stored as text, YYYY-MM-DD.
"""

import sqlite3
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DB_FILE = ROOT / "data" / "stocks.db"
SOURCES = {
    "prices_raw": ROOT / "data" / "raw" / "prices.csv",
    "prices_clean": ROOT / "data" / "processed" / "prices_clean.csv",
    "features": ROOT / "data" / "processed" / "features.csv",
}

PRICE_COLUMNS = """
    ticker     TEXT NOT NULL REFERENCES stocks(ticker),
    date       TEXT NOT NULL,
    open       REAL NOT NULL,
    high       REAL NOT NULL,
    low        REAL NOT NULL,
    close      REAL NOT NULL,
    adj_close  REAL NOT NULL,
    volume     INTEGER NOT NULL"""

SCHEMA = f"""
CREATE TABLE stocks (
    ticker        TEXT PRIMARY KEY,
    sector        TEXT NOT NULL,
    is_benchmark  INTEGER NOT NULL CHECK (is_benchmark IN (0, 1))
);

CREATE TABLE prices_raw ({PRICE_COLUMNS},
    PRIMARY KEY (ticker, date)
);

CREATE TABLE prices_clean ({PRICE_COLUMNS},
    extreme_move  INTEGER NOT NULL CHECK (extreme_move IN (0, 1)),
    PRIMARY KEY (ticker, date)
);

CREATE TABLE features ({PRICE_COLUMNS},
    extreme_move       INTEGER NOT NULL,
    return             REAL NOT NULL,
    log_return         REAL NOT NULL,
    ma_5               REAL NOT NULL,
    price_to_ma_5      REAL NOT NULL,
    ma_20              REAL NOT NULL,
    price_to_ma_20     REAL NOT NULL,
    ma_50              REAL NOT NULL,
    price_to_ma_50     REAL NOT NULL,
    vol_5              REAL NOT NULL,
    vol_20             REAL NOT NULL,
    volume_ratio_20    REAL NOT NULL,
    range_pct          REAL NOT NULL,
    target_vol_next_5  REAL,          -- empty for the last 5 days (no next week yet)
    PRIMARY KEY (ticker, date)
);

CREATE INDEX idx_prices_clean_date ON prices_clean(date);
CREATE INDEX idx_features_date ON features(date);
"""


def read_csv(path: Path) -> pd.DataFrame:
    if not path.exists():
        raise SystemExit(f"Missing {path.relative_to(ROOT)}. Run the earlier scripts first (see README).")
    df = pd.read_csv(path, parse_dates=["date"])
    df["date"] = df["date"].dt.strftime("%Y-%m-%d")
    if "extreme_move" in df:
        df["extreme_move"] = df["extreme_move"].astype(int)
    return df


def main() -> None:
    frames = {name: read_csv(path) for name, path in SOURCES.items()}

    stocks = (frames["prices_raw"][["ticker", "sector"]].drop_duplicates()
              .assign(is_benchmark=lambda d: (d["sector"] == "Benchmark").astype(int)))

    DB_FILE.unlink(missing_ok=True)  # always rebuild from scratch
    with sqlite3.connect(DB_FILE) as con:
        con.execute("PRAGMA foreign_keys = ON")
        con.executescript(SCHEMA)
        stocks.to_sql("stocks", con, if_exists="append", index=False)
        for name, df in frames.items():
            df.drop(columns=["sector"]).to_sql(name, con, if_exists="append", index=False, chunksize=5000)

        print(f"Built {DB_FILE.relative_to(ROOT)}")
        for table in ["stocks", *frames]:
            n = con.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
            csv_rows = len(stocks) if table == "stocks" else len(frames[table])
            status = "ok" if n == csv_rows else f"MISMATCH (csv has {csv_rows:,})"
            print(f"  {table:<13} {n:>7,} rows  {status}")


if __name__ == "__main__":
    main()
