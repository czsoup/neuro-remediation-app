from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import pandas as pd


@dataclass(frozen=True)
class Predictions:
    addiction_score: float
    academic_risk_label: str
    academic_risk_proba: float | None


def predict_from_form(
    *,
    regressor,
    classifier,
    form_data: dict[str, Any],
    proba_positive_label: int = 1,
) -> Predictions:
    X = pd.DataFrame([form_data])

    addiction_score = float(regressor.predict(X)[0])

    pred_val = classifier.predict(X)[0]
    # Affichage UI: on reconvertit 0/1 en No/Yes
    try:
        pred_int = int(pred_val)
        academic_risk_label = "Yes" if pred_int == 1 else "No"
    except Exception:
        academic_risk_label = str(pred_val)
    academic_risk_proba = None
    if hasattr(classifier, "predict_proba"):
        proba = classifier.predict_proba(X)[0]
        classes = list(getattr(classifier, "classes_", []))
        if proba_positive_label in classes:
            idx = classes.index(proba_positive_label)
            academic_risk_proba = float(proba[idx])

    return Predictions(
        addiction_score=addiction_score,
        academic_risk_label=academic_risk_label,
        academic_risk_proba=academic_risk_proba,
    )

