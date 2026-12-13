"""The 3 models that predict next-week volatility.

Used by notebooks/prediction.ipynb (card #14) and the evaluation (card #15).

    from models import make_models
    for name, model in make_models().items():
        model.fit(train[MODEL_FEATURES], train[TARGET])
        pred = model.predict(test[MODEL_FEATURES])

Every model is a scikit-learn estimator, so it works with cross_val_score and TimeSeriesSplit.
"""

import sys
from pathlib import Path

import numpy as np
from sklearn.base import BaseEstimator, RegressorMixin
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.pipeline import make_pipeline

sys.path.insert(0, str(Path(__file__).resolve().parent))
from preprocess import MODEL_FEATURES, make_scaler  # noqa: E402

SEED = 42


class NaiveBaseline(BaseEstimator, RegressorMixin):
    """Predicts that next week's volatility equals this week's (the vol_5 feature).

    It learns nothing. A real model is only useful if it beats this.
    """

    def __init__(self, column: str = "vol_5"):
        self.column = column

    def fit(self, X, y=None):
        self.col_index_ = MODEL_FEATURES.index(self.column)
        return self

    def predict(self, X):
        X = X.to_numpy() if hasattr(X, "to_numpy") else np.asarray(X)
        return X[:, self.col_index_]


def make_models() -> dict:
    """Fresh, unfitted copies of the 3 models."""
    return {
        "Baseline (this week)": NaiveBaseline(),
        # scaler inside the pipeline: it is fitted on the training part only, also in cross-validation
        "Linear regression": make_pipeline(make_scaler(), LinearRegression()),
        # trees do not need scaling. min_samples_leaf keeps each leaf at 50+ days, against overfitting
        "Random forest": RandomForestRegressor(
            n_estimators=300, min_samples_leaf=50, max_features=0.5, n_jobs=-1, random_state=SEED
        ),
    }
