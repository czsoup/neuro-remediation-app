from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parents[1]


@dataclass(frozen=True)
class AppConfig:
    dataset_path: Path = ROOT_DIR / "dataset.csv"
    models_dir: Path = ROOT_DIR / "models"
    reports_dir: Path = ROOT_DIR / "reports"
    figures_dir: Path = ROOT_DIR / "reports" / "figures"

    classifier_path: Path = ROOT_DIR / "models" / "classifier.joblib"
    regressor_path: Path = ROOT_DIR / "models" / "regressor.joblib"
    metadata_path: Path = ROOT_DIR / "models" / "metadata.json"

    metrics_path: Path = ROOT_DIR / "reports" / "metrics.json"
    fi_classifier_path: Path = ROOT_DIR / "reports" / "feature_importance_classifier.csv"
    fi_regressor_path: Path = ROOT_DIR / "reports" / "feature_importance_regressor.csv"

    neuro_breaker_minutes: int = 10
    forced_break_minutes: int = 5


CFG = AppConfig()

