from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

import pandas as pd

from src.config import CFG


@dataclass(frozen=True)
class DatasetSchema:
    expected_columns: Sequence[str] = (
        "Student_ID",
        "Age",
        "Gender",
        "Academic_Level",
        "Country",
        "Avg_Daily_Usage_Hours",
        "Most_Used_Platform",
        "Affects_Academic_Performance",
        "Sleep_Hours_Per_Night",
        "Mental_Health_Score",
        "Relationship_Status",
        "Conflicts_Over_Social_Media",
        "Addicted_Score",
    )


SCHEMA = DatasetSchema()


def load_dataset(path=CFG.dataset_path) -> pd.DataFrame:
    df = pd.read_csv(path)
    missing = [c for c in SCHEMA.expected_columns if c not in df.columns]
    if missing:
        raise ValueError(f"Dataset invalide. Colonnes manquantes: {missing}")
    return df

