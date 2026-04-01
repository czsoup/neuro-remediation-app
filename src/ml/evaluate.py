from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator
from sklearn.metrics import accuracy_score, r2_score, recall_score
from sklearn.model_selection import cross_val_predict, cross_val_score

from src.data.split import make_stratified_kfold


@dataclass(frozen=True)
class EvalResults:
    metrics: dict[str, Any]


def eval_classifier_cv(model: BaseEstimator, X: pd.DataFrame, y: pd.Series) -> dict[str, Any]:
    cv = make_stratified_kfold()
    acc = cross_val_score(model, X, y, cv=cv, scoring="accuracy")
    rec = cross_val_score(model, X, y, cv=cv, scoring="recall")
    y_pred = cross_val_predict(model, X, y, cv=cv)
    return {
        "cv_accuracy_mean": float(np.mean(acc)),
        "cv_accuracy_std": float(np.std(acc)),
        "cv_recall_mean": float(np.mean(rec)),
        "cv_recall_std": float(np.std(rec)),
        "cv_accuracy_per_fold": [float(v) for v in acc],
        "cv_recall_per_fold": [float(v) for v in rec],
        "cv_pred_preview": {
            "n": int(min(10, len(y_pred))),
            "y_true": [str(v) for v in y.iloc[: min(10, len(y))].tolist()],
            "y_pred": [str(v) for v in y_pred[: min(10, len(y_pred))].tolist()],
        },
    }


def eval_regressor_cv(model: BaseEstimator, X: pd.DataFrame, y: pd.Series) -> dict[str, Any]:
    # For regression, plain KFold is fine; cross_val_score defaults to KFold when cv is int.
    r2 = cross_val_score(model, X, y, cv=5, scoring="r2")
    return {
        "cv_r2_mean": float(np.mean(r2)),
        "cv_r2_std": float(np.std(r2)),
        "cv_r2_per_fold": [float(v) for v in r2],
    }


def eval_holdout_classifier(model: BaseEstimator, X_test: pd.DataFrame, y_test: pd.Series) -> dict[str, Any]:
    y_pred = model.predict(X_test)
    return {
        "holdout_accuracy": float(accuracy_score(y_test, y_pred)),
        "holdout_recall": float(recall_score(y_test, y_pred)),
    }


def eval_holdout_regressor(model: BaseEstimator, X_test: pd.DataFrame, y_test: pd.Series) -> dict[str, Any]:
    y_pred = model.predict(X_test)
    return {"holdout_r2": float(r2_score(y_test, y_pred))}

