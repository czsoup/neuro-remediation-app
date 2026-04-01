from __future__ import annotations

import json
from datetime import datetime, timezone

import joblib
import pandas as pd

from src.config import CFG
from src.data.load import load_dataset
from src.data.split import train_test_split_df
from src.ml.evaluate import (
    eval_classifier_cv,
    eval_holdout_classifier,
    eval_holdout_regressor,
    eval_regressor_cv,
)
from src.ml.explain import compute_feature_importance, save_feature_importance_plot
from src.ml.pipelines import make_classifier_pipeline, make_regressor_pipeline


def _prepare_xy(df: pd.DataFrame):
    y_reg = df["Addicted_Score"].astype(float)
    # Convert cible binaire en 0/1 pour simplifier métriques (recall) et scoring sklearn.
    # Convention: Yes -> 1 (risque), No -> 0 (pas de risque).
    y_raw = df["Affects_Academic_Performance"].astype(str).str.strip()
    y_clf = y_raw.map({"Yes": 1, "No": 0})
    if y_clf.isna().any():
        bad = sorted(set(y_raw[y_clf.isna()].unique().tolist()))
        raise ValueError(
            "Valeurs inattendues dans Affects_Academic_Performance. Attendu: Yes/No. "
            f"Reçu: {bad}"
        )
    y_clf = y_clf.astype(int)

    # Student_ID est un identifiant artificiel sans valeur prédictive — on le supprime.
    X = df.drop(columns=["Student_ID", "Addicted_Score", "Affects_Academic_Performance"])
    return X, y_reg, y_clf


def main() -> None:
    CFG.models_dir.mkdir(parents=True, exist_ok=True)
    CFG.reports_dir.mkdir(parents=True, exist_ok=True)
    CFG.figures_dir.mkdir(parents=True, exist_ok=True)

    df = load_dataset()
    X, y_reg, y_clf = _prepare_xy(df)

    # Holdout splits
    X_train_r, X_test_r, y_train_r, y_test_r = train_test_split_df(
        X, y_reg, stratify=None
    )
    X_train_c, X_test_c, y_train_c, y_test_c = train_test_split_df(
        X, y_clf, stratify=y_clf
    )

    reg = make_regressor_pipeline(X_train_r)
    clf = make_classifier_pipeline(X_train_c)

    # Fit on train
    reg.fit(X_train_r, y_train_r)
    clf.fit(X_train_c, y_train_c)

    # Metrics
    metrics = {
        "dataset": {"rows": int(df.shape[0]), "cols": int(df.shape[1])},
        "targets": {
            "regression": "Addicted_Score",
            "classification": "Affects_Academic_Performance",
        },
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "classification": {},
        "regression": {},
    }
    metrics["classification"].update(eval_classifier_cv(clf, X, y_clf))
    metrics["classification"].update(eval_holdout_classifier(clf, X_test_c, y_test_c))
    metrics["regression"].update(eval_regressor_cv(reg, X, y_reg))
    metrics["regression"].update(eval_holdout_regressor(reg, X_test_r, y_test_r))

    # Feature importance
    fi_clf = compute_feature_importance(clf)
    fi_reg = compute_feature_importance(reg)
    fi_clf.to_csv(CFG.fi_classifier_path, index=False)
    fi_reg.to_csv(CFG.fi_regressor_path, index=False)

    save_feature_importance_plot(
        fi_clf,
        CFG.figures_dir / "feature_importance_classifier.png",
        "Feature importance (Classifier)",
    )
    save_feature_importance_plot(
        fi_reg,
        CFG.figures_dir / "feature_importance_regressor.png",
        "Feature importance (Regressor)",
    )

    # Export models
    joblib.dump(clf, CFG.classifier_path)
    joblib.dump(reg, CFG.regressor_path)

    metadata = {
        "features": list(X.columns),
        "targets": metrics["targets"],
        "created_at_utc": metrics["created_at_utc"],
        "python": "3.11",
        "label_mapping": {"Affects_Academic_Performance": {"No": 0, "Yes": 1}},
        "notes": "Pipelines Scikit-Learn avec preprocessing intégré (anti data leakage).",
    }
    CFG.metadata_path.write_text(json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8")
    CFG.metrics_path.write_text(json.dumps(metrics, ensure_ascii=False, indent=2), encoding="utf-8")

    print("OK - artefacts générés dans models/ et reports/")


if __name__ == "__main__":
    main()

