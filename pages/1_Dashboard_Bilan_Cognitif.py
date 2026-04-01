from __future__ import annotations

import plotly.graph_objects as go
import streamlit as st

from src.config import CFG
from src.ui.neuro_breaker import force_block_now, update_blocking


def _cognitive_load_indicator(minutes: float) -> tuple[str, float, str, str]:
    if minutes < 5:
        return "Ondes Alpha stables — activité cognitive normale", 0.25, "#2ecc71", "success"
    if minutes < 10:
        return "Fatigue cognitive en hausse — concentration réduite", 0.6, "#f1c40f", "warning"
    return "Ondes Delta anormales à l'éveil — épuisement neuronal", 0.95, "#e74c3c", "error"


def main() -> None:
    st.title(" Dashboard — Bilan Cognitif")
    st.caption("Visualise ta charge mentale et simule le déclenchement du Neuro-Breaker.")

    break_state = update_blocking()
    if break_state.is_blocked:
        st.switch_page("pages/2_Neuro_Breaker_Pause.py")

    left, right = st.columns([1, 1], gap="large")

    with left:
        st.subheader("Simulation de session de scrolling")
        minutes = st.slider(
            "Minutes de scrolling (session continue)",
            0.0, 20.0, 3.0, 0.5,
            help="Dépasse 10 min pour déclencher le Neuro-Breaker automatiquement.",
        )
        apps = ["Instagram", "TikTok", "YouTube", "Twitter", "Autre"]
        app  = st.selectbox("Application simulée", apps)

        label, level, color, kind = _cognitive_load_indicator(minutes)

        st.markdown(
            f"""
<div class="neuro-card" style="margin-top:16px;margin-bottom:16px;">
  <div style="font-size:12px;color:rgba(250,250,250,0.50);margin-bottom:10px;
       text-transform:uppercase;letter-spacing:0.5px;">
    Charge cognitive estimée — {app}
  </div>
  <div style="background:rgba(255,255,255,0.07);border-radius:99px;
       height:12px;overflow:hidden;margin-bottom:12px;">
    <div style="width:{level*100:.0f}%;height:100%;border-radius:99px;
         background:linear-gradient(90deg,{color}88,{color});"></div>
  </div>
  <div style="font-size:14px;font-weight:600;color:{color};">{label}</div>
</div>
""",
            unsafe_allow_html=True,
        )

        # Déclenchement automatique
        if minutes >= CFG.neuro_breaker_minutes:
            force_block_now(minutes=CFG.forced_break_minutes)
            st.switch_page("pages/2_Neuro_Breaker_Pause.py")

        st.divider()
        st.caption(
            f"Déclencheur: **{CFG.neuro_breaker_minutes} min** · Pause: **{CFG.forced_break_minutes} min**"
        )
        if st.button("⚡ Simuler dépassement (démo rapide)", use_container_width=True):
            force_block_now(minutes=CFG.forced_break_minutes)
            st.switch_page("pages/2_Neuro_Breaker_Pause.py")

    with right:
        st.subheader("Répartition d'usage ")
        platforms    = ["Instagram", "TikTok", "YouTube", "Twitter", "Facebook"]
        mins_data    = [42, 35, 18, 12, 8]
        bar_colors   = ["#00D2FF", "#7c5cff", "#2ecc71", "#f1c40f", "#e74c3c"]

        fig = go.Figure(
            go.Bar(
                x=platforms,
                y=mins_data,
                marker_color=bar_colors,
                marker_line_width=0,
            )
        )
        fig.update_layout(
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
            margin=dict(l=0, r=0, t=8, b=0),
            yaxis=dict(
                title="Minutes",
                gridcolor="rgba(255,255,255,0.07)",
                color="rgba(250,250,250,0.60)",
            ),
            xaxis=dict(
                gridcolor="rgba(0,0,0,0)",
                color="rgba(250,250,250,0.60)",
            ),
            height=260,
            font=dict(color="rgba(250,250,250,0.70)"),
        )
        st.plotly_chart(fig, use_container_width=True)

        st.markdown(
            """
<div class="neuro-card">
  <div style="font-size:13px;font-weight:600;color:rgba(250,250,250,0.88);margin-bottom:8px;">
    Base neuroscientifique
  </div>
  <div style="font-size:13px;color:rgba(250,250,250,0.65);line-height:1.65;">
    Après ~10 min de consommation continue, les études montrent une
    <strong style="color:#00D2FF;">chute des ondes Alpha</strong>
    (relaxation) et une hausse anormale des
    <strong style="color:#e74c3c;">ondes Delta</strong>
    (normalement liées au sommeil).
    Le Neuro-Breaker interrompt cette boucle dopaminergique.
  </div>
</div>
""",
            unsafe_allow_html=True,
        )


main()
