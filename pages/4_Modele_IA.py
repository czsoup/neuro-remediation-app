from __future__ import annotations

import json

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from src.config import CFG


def _read_json(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return None


def _kpi_card(label: str, value: str, sub: str, icon_html: str, accent: str) -> str:
    return f"""
<div class="neuro-card" style="height:100%;">
  <div style="display:flex;justify-content:space-between;align-items:flex-start;">
    <div>
      <div style="font-size:12px;color:rgba(250,250,250,0.50);letter-spacing:0.5px;
           text-transform:uppercase;margin-bottom:6px;">{label}</div>
      <div style="font-size:38px;font-weight:900;
           background:linear-gradient(135deg,{accent},{accent}99);
           -webkit-background-clip:text;-webkit-text-fill-color:transparent;
           line-height:1.1;">{value}</div>
      <div style="font-size:12px;color:rgba(250,250,250,0.45);margin-top:6px;">{sub}</div>
    </div>
    <div style="width:44px;height:44px;border-radius:50%;
         background:{accent}22;display:flex;align-items:center;
         justify-content:center;font-size:20px;flex-shrink:0;">
      {icon_html}
    </div>
  </div>
</div>
"""


def _metric_bar(label: str, value: float, color: str = "#00D2FF") -> str:
    pct = min(value * 100, 100.0)
    return f"""
<div style="margin-bottom:14px;">
  <div style="display:flex;justify-content:space-between;margin-bottom:5px;">
    <span style="font-size:14px;color:rgba(250,250,250,0.75);">{label}</span>
    <span style="font-size:14px;font-weight:700;color:rgba(250,250,250,0.90);">{pct:.1f}%</span>
  </div>
  <div style="background:rgba(255,255,255,0.08);border-radius:99px;
       height:10px;overflow:hidden;">
    <div style="width:{pct:.1f}%;height:100%;border-radius:99px;
         background:linear-gradient(90deg,{color}66,{color});"></div>
  </div>
</div>
"""


def _info_row(label: str, value: str) -> str:
    return f"""
<div style="display:flex;justify-content:space-between;align-items:center;
     padding:11px 0;border-bottom:1px solid rgba(255,255,255,0.07);">
  <span style="font-size:13px;color:rgba(250,250,250,0.50);">{label}</span>
  <span style="font-size:13px;font-weight:600;color:rgba(250,250,250,0.90);">{value}</span>
</div>
"""


def _fi_chart(fi: pd.DataFrame, title: str, accent: str) -> go.Figure:
    top = fi.head(12).iloc[::-1].copy()
    max_val = top["importance"].max()
    # Couleurs par barre selon l'importance (pas de colorscale — liste de rgba valides)
    colors = [
        f"rgba({int(accent[1:3],16)},{int(accent[3:5],16)},{int(accent[5:7],16)}"
        f",{0.35 + 0.65 * v / max_val:.2f})"
        for v in top["importance"]
    ]
    fig = go.Figure(
        go.Bar(
            x=top["importance"],
            y=top["feature"],
            orientation="h",
            marker=dict(color=colors, line=dict(width=0)),
            hovertemplate="%{y}: %{x:.4f}<extra></extra>",
        )
    )
    fig.update_layout(
        title=dict(text=title, font=dict(size=14, color="rgba(250,250,250,0.80)")),
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=0, r=12, t=40, b=0),
        xaxis=dict(
            title="Importance",
            gridcolor="rgba(255,255,255,0.07)",
            color="rgba(250,250,250,0.55)",
        ),
        yaxis=dict(gridcolor="rgba(0,0,0,0)", color="rgba(250,250,250,0.70)"),
        height=420,
        font=dict(color="rgba(250,250,250,0.70)"),
    )
    return fig


def main() -> None:
    st.markdown(
        """
<div style="display:flex;align-items:center;gap:14px;margin-bottom:4px;">
  <div style="width:40px;height:40px;border-radius:10px;
       background:linear-gradient(135deg,#00D2FF,#7c5cff);
       display:flex;align-items:center;justify-content:center;font-size:20px;">🤖</div>
  <div>
    <div style="font-size:24px;font-weight:800;color:rgba(250,250,250,0.92);">Modèle IA</div>
    <div style="font-size:13px;color:rgba(250,250,250,0.50);">
      Performance · Explicabilité · Architecture du pipeline
    </div>
  </div>
</div>
""",
        unsafe_allow_html=True,
    )
    st.divider()

    metrics = _read_json(CFG.metrics_path)
    if metrics is None:
        st.warning("Métriques introuvables. Lance `python -m src.ml.train`.")
        st.stop()

    clf_m = metrics.get("classification", {})
    reg_m = metrics.get("regression", {})
    acc      = clf_m.get("holdout_accuracy",  clf_m.get("cv_accuracy_mean", 0.0))
    rec      = clf_m.get("holdout_recall",    clf_m.get("cv_recall_mean",   0.0))
    r2       = reg_m.get("cv_r2_mean",        0.0)
    r2_hold  = reg_m.get("holdout_r2",        0.0)

    tab1, tab2, tab3 = st.tabs([":material/dashboard: Performance", ":material/visibility: Explicabilité", ":material/build: Pipeline"])

    # ── TAB 1 : PERFORMANCE ──────────────────────────────────────────────────
    with tab1:
        st.markdown(
            f"""
<div style="background:linear-gradient(135deg,#0d1640,#1a2a7a);
     border-radius:12px;padding:16px 24px;margin-bottom:24px;
     border:1px solid rgba(0,210,255,0.20);">
  <div style="display:flex;align-items:center;gap:8px;margin-bottom:6px;">
    <span style="font-size:16px;">ℹ️</span>
    <span style="font-weight:700;font-size:15px;color:#fff;">Résumé de l'analyse</span>
  </div>
  <div style="font-size:13px;color:rgba(255,255,255,0.82);line-height:1.65;">
    Deux modèles <strong>Random Forest</strong> (Scikit-Learn) évalués en
    <strong>5-fold StratifiedKFold</strong>.
    Preprocessing intégré au pipeline (anti data leakage).
    R² CV : <strong style="color:#00D2FF;">{r2:.3f}</strong> ·
    Accuracy CV : <strong style="color:#00D2FF;">{acc:.1%}</strong>
  </div>
</div>
""",
            unsafe_allow_html=True,
        )

        k1, k2, k3 = st.columns(3)
        k1.markdown(_kpi_card("Accuracy", f"{acc:.1%}", "Validation croisée 5-fold", "✅", "#2ecc71"), unsafe_allow_html=True)
        k2.markdown(_kpi_card("Recall",   f"{rec:.1%}", "Sensibilité classification", "📈", "#00D2FF"), unsafe_allow_html=True)
        k3.markdown(_kpi_card("R² Score", f"{r2:.3f}",  "Régression score dépendance", "〰️", "#7c5cff"), unsafe_allow_html=True)

        st.markdown("<div style='height:20px'></div>", unsafe_allow_html=True)

        left, right = st.columns(2, gap="large")
        with left:
            bars = (
                _metric_bar("Accuracy holdout",  acc,                              "#00D2FF")
                + _metric_bar("Recall holdout",  rec,                              "#7c5cff")
                + _metric_bar("Accuracy CV moy", clf_m.get("cv_accuracy_mean", 0), "#2ecc71")
                + _metric_bar("Recall CV moy",   clf_m.get("cv_recall_mean",   0), "#2ecc71")
                + "<div style='height:14px'></div>"
                + "<div style='font-size:14px;font-weight:700;color:rgba(250,250,250,0.80);"
                  "margin-bottom:14px;'>Régression</div>"
                + _metric_bar("R² Holdout",  min(r2_hold, 1.0), "#f1c40f")
                + _metric_bar("R² CV moyen", min(r2,      1.0), "#f1c40f")
            )
            st.markdown(
                f"<div class='neuro-card'>"
                "<div style='font-size:15px;font-weight:700;color:rgba(250,250,250,0.88);"
                "margin-bottom:18px;'>Métriques de classification</div>"
                f"{bars}</div>",
                unsafe_allow_html=True,
            )

        with right:
            rows = (
                _info_row("Algorithme",        "Random Forest")
                + _info_row("Tâche 1",         "Classification binaire")
                + _info_row("Tâche 2",         "Régression (score 0-10)")
                + _info_row("Équilibrage",      "class_weight='balanced'")
                + _info_row("Validation",       "5-fold StratifiedKFold")
                + _info_row("Dataset",
                            f"{metrics['dataset']['rows']} lignes · "
                            f"{metrics['dataset']['cols']} colonnes")
                + _info_row("Anti data leakage", "Pipeline Scikit-Learn ✓")
            )
            st.markdown(
                f"<div class='neuro-card'>"
                "<div style='font-size:15px;font-weight:700;color:rgba(250,250,250,0.88);"
                "margin-bottom:6px;'>Informations du modèle</div>"
                f"{rows}</div>",
                unsafe_allow_html=True,
            )

    # ── TAB 2 : EXPLICABILITÉ ────────────────────────────────────────────────
    with tab2:
        fi_clf_ok = CFG.fi_classifier_path.exists()
        fi_reg_ok = CFG.fi_regressor_path.exists()

        if not fi_clf_ok and not fi_reg_ok:
            st.warning("Fichiers feature importance introuvables. Lance `python -m src.ml.train`.")
            st.stop()

        col1, col2 = st.columns(2, gap="large")
        if fi_clf_ok:
            fi_clf = pd.read_csv(CFG.fi_classifier_path)
            col1.plotly_chart(
                _fi_chart(fi_clf, "Variables — Classification", "#00D2FF"),
                use_container_width=True,
            )
        if fi_reg_ok:
            fi_reg = pd.read_csv(CFG.fi_regressor_path)
            col2.plotly_chart(
                _fi_chart(fi_reg, "Variables — Régression", "#7c5cff"),
                use_container_width=True,
            )

        st.caption("Méthode: impureté de Gini (Random Forest). Plus la barre est longue, plus la variable est déterminante.")

    # ── TAB 3 : PIPELINE ─────────────────────────────────────────────────────
    with tab3:
        steps = [
            ("1", "Chargement & nettoyage",  "Pandas · suppression colonnes ID et cibles · validation schéma"),
            ("2", "Train / Test split",       "80 / 20 · Stratifié (StratifiedKFold n=5) pour la classification"),
            ("3", "ColumnTransformer",        "StandardScaler (numériques) + OneHotEncoder handle_unknown='ignore' (catégorielles)"),
            ("4", "RandomForestClassifier",   "n_estimators=400 · class_weight='balanced' · cible: Affects_Academic_Performance"),
            ("5", "RandomForestRegressor",    "n_estimators=500 · cible: Addicted_Score (continu 0-10)"),
            ("6", "Évaluation",               "Accuracy, Recall, R² · validation croisée + holdout"),
            ("7", "Export artefacts",         "models/*.joblib · reports/metrics.json · feature_importance*.csv"),
        ]
        for num, title, desc in steps:
            st.markdown(
                f"""
<div style="display:flex;gap:14px;align-items:flex-start;margin-bottom:12px;">
  <div style="width:30px;height:30px;border-radius:50%;flex-shrink:0;
       background:linear-gradient(135deg,#00D2FF,#7c5cff);
       display:flex;align-items:center;justify-content:center;
       font-size:12px;font-weight:700;color:#fff;">{num}</div>
  <div class="neuro-card" style="flex:1;padding:12px 16px;">
    <div style="font-size:14px;font-weight:700;
         color:rgba(250,250,250,0.90);margin-bottom:4px;">{title}</div>
    <div style="font-size:13px;color:rgba(250,250,250,0.55);">{desc}</div>
  </div>
</div>
""",
                unsafe_allow_html=True,
            )


main()
