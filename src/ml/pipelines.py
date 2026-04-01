from __future__ import annotations

import pandas as pd
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.pipeline import Pipeline

from src.features.preprocess import make_preprocessor


def make_classifier_pipeline(X: pd.DataFrame) -> Pipeline:
    pre = make_preprocessor(X)
    clf = RandomForestClassifier(
        n_estimators=400,
        random_state=42,
        class_weight="balanced",
        n_jobs=-1,
    )
    return Pipeline([("preprocess", pre), ("model", clf)])


def make_regressor_pipeline(X: pd.DataFrame) -> Pipeline:
    pre = make_preprocessor(X)
    reg = RandomForestRegressor(
        n_estimators=500,
        random_state=42,
        n_jobs=-1,
    )
    return Pipeline([("preprocess", pre), ("model", reg)])

