from __future__ import annotations

from dataclasses import dataclass

import pandas as pd
from sklearn.model_selection import StratifiedKFold, train_test_split


@dataclass(frozen=True)
class SplitConfig:
    test_size: float = 0.2
    random_state: int = 42
    n_splits: int = 5


SPLIT_CFG = SplitConfig()


def train_test_split_df(
    X: pd.DataFrame, y, *, stratify=None, cfg: SplitConfig = SPLIT_CFG
):
    return train_test_split(
        X,
        y,
        test_size=cfg.test_size,
        random_state=cfg.random_state,
        stratify=stratify,
    )


def make_stratified_kfold(cfg: SplitConfig = SPLIT_CFG) -> StratifiedKFold:
    return StratifiedKFold(n_splits=cfg.n_splits, shuffle=True, random_state=cfg.random_state)

