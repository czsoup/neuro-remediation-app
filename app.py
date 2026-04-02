from __future__ import annotations

import json
import os

import joblib
import streamlit as st

from src.config import CFG
from src.ui.neuro_breaker import start_or_continue_session


def _load_css() -> None:
    try:
        css_path = CFG.dataset_path.parent / "assets" / "style.css"
        st.markdown(
            f"<style>{css_path.read_text(encoding='utf-8')}</style>",
            unsafe_allow_html=True,
        )
    except Exception:
        pass


def _models_mtime() -> float:
    """Cache-buster: retourne le max des mtimes des artefacts ML."""
    try:
        return max(
            os.path.getmtime(CFG.classifier_path),
            os.path.getmtime(CFG.regressor_path),
        )
    except Exception:
        return 0.0


@st.cache_resource
def load_models(_mtime: float = 0.0):
    """Chargé une fois par entraînement (cache invalidé si les fichiers changent)."""
    clf = joblib.load(CFG.classifier_path) if CFG.classifier_path.exists() else None
    reg = joblib.load(CFG.regressor_path) if CFG.regressor_path.exists() else None
    meta = None
    if CFG.metadata_path.exists():
        meta = json.loads(CFG.metadata_path.read_text(encoding="utf-8"))
    return clf, reg, meta


st.set_page_config(
    page_title="Remédiation Cognitive",
    page_icon=":material/neurology:",
    layout="wide",
)
_load_css()

clf, reg, meta = load_models(_mtime=_models_mtime())
st.session_state["ml_classifier"] = clf
st.session_state["ml_regressor"] = reg
st.session_state["ml_metadata"] = meta

start_or_continue_session()

pg = st.navigation(
    [
        st.Page("pages/1_Dashboard_Bilan_Cognitif.py", title="Dashboard",    icon=":material/dashboard:", default=True),
        st.Page("pages/2_Neuro_Breaker_Pause.py",      title="Neuro-Breaker", icon=":material/pause_circle:"),
        st.Page("pages/3_Prediction_Test_Risque.py",   title="Prédiction",   icon=":material/science:"),
        st.Page("pages/4_Modele_IA.py",                title="Modèle IA",    icon=":material/smart_toy:"),
    ]
)
pg.run()
