"""Standardize features for the models, without leaking test data into training.

Standardizing (z-score) means: subtract the mean and divide by the standard deviation,
so every feature has mean 0 and standard deviation 1. K-means needs this, because it
measures distance and would otherwise be dominated by the feature with the biggest numbers.

The mean and standard deviation must come from the TRAINING data only. If they were
computed on all data, the model would get a hint about the test period.

How to use it in the modeling notebooks:

    from preprocess import MODEL_FEATURES, TARGET, load_features, time_split, standardize

    df = load_features()
    train, test = time_split(df, test_share=0.2)
    X_train, X_test, scaler = standardize(train, test)

For cross-validation, put the scaler inside the pipeline so it is re-fitted on each fold:

    from sklearn.pipeline import make_pipeline
    model = make_pipeline(make_scaler(), LinearRegression())
"""

import sys
from pathlib import Path

import pandas as pd
from sklearn.preprocessing import StandardScaler

sys.path.insert(0, str(Path(__file__).resolve().parent))
from features import HORIZON  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
FEATURES_FILE = ROOT / "data" / "processed" / "features.csv"

# Features for the models. Raw price levels (open, close, ma_5, ...) are left out:
# a $500 stock and a $50 stock would look completely different for no useful reason.
MODEL_FEATURES = [
    "return",
    "log_return",
    "price_to_ma_5",
    "price_to_ma_20",
    "price_to_ma_50",
    "vol_5",
    "vol_20",
    "volume_ratio_20",
    "range_pct",
]
TARGET = "target_vol_next_5"


def load_features(include_benchmark: bool = False, drop_no_target: bool = True) -> pd.DataFrame:
    """Load features.csv. By default: stocks only (no S&P 500) and only rows that have a target."""
    df = pd.read_csv(FEATURES_FILE, parse_dates=["date"])
    if not include_benchmark:
        df = df[df["sector"] != "Benchmark"]
    if drop_no_target:
        df = df[df[TARGET].notna()]
    return df.sort_values(["date", "ticker"]).reset_index(drop=True)


def time_split(df: pd.DataFrame, test_share: float = 0.2) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Split by date: the last test_share of trading days is the test set.

    Never split stock data at random: the model would train on days after the ones it is tested on.
    Rows within HORIZON days before the split are removed from training, because their target
    (next week's volatility) uses prices from the test period.
    """
    dates = df["date"].drop_duplicates().sort_values().reset_index(drop=True)
    split_date = dates.iloc[int(len(dates) * (1 - test_share))]
    gap_start = dates.iloc[max(0, dates[dates == split_date].index[0] - HORIZON)]

    train = df[df["date"] < gap_start].copy()
    test = df[df["date"] >= split_date].copy()
    return train, test


def make_scaler() -> StandardScaler:
    return StandardScaler()


def standardize(
    train: pd.DataFrame, test: pd.DataFrame | None = None, columns: list[str] = MODEL_FEATURES
):
    """Fit the scaler on train only, then apply it to train (and test).

    Returns (X_train, X_test, scaler) as DataFrames with the same index as the input.
    X_test is None if no test set is given.
    """
    scaler = make_scaler().fit(train[columns])
    X_train = pd.DataFrame(scaler.transform(train[columns]), columns=columns, index=train.index)
    X_test = None
    if test is not None:
        X_test = pd.DataFrame(scaler.transform(test[columns]), columns=columns, index=test.index)
    return X_train, X_test, scaler
