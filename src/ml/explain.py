from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.pipeline import Pipeline


def _get_feature_names(pipeline: Pipeline) -> list[str]:
    pre = pipeline.named_steps["preprocess"]
    names = pre.get_feature_names_out()
    return [str(n) for n in names]


def _get_importances(pipeline: Pipeline) -> np.ndarray:
    model = pipeline.named_steps["model"]
    if not hasattr(model, "feature_importances_"):
        raise ValueError("Le modèle ne fournit pas feature_importances_.")
    return model.feature_importances_


def compute_feature_importance(pipeline: Pipeline, top_k: int | None = None) -> pd.DataFrame:
    names = _get_feature_names(pipeline)
    importances = _get_importances(pipeline)
    df = pd.DataFrame({"feature": names, "importance": importances})
    df = df.sort_values("importance", ascending=False).reset_index(drop=True)
    if top_k is not None:
        df = df.head(top_k).copy()
    return df


def save_feature_importance_plot(fi: pd.DataFrame, out_path: Path, title: str) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    k = min(20, len(fi))
    fi = fi.head(k).iloc[::-1]  # reverse for horizontal bar plot

    plt.figure(figsize=(10, 7))
    plt.barh(fi["feature"], fi["importance"])
    plt.title(title)
    plt.tight_layout()
    plt.savefig(out_path, dpi=200)
    plt.close()

