from __future__ import annotations

import streamlit as st

from src.ml.predict import predict_from_form


def main() -> None:
    st.title(":material/science: Testeur de Risque — Prédictions IA")
    st.caption("Notre moteur prédictif s'appuie sur une double modélisation en synergie : un modèle de régression qui évalue précisément la sévérité de la dépendance sur une échelle de 1 à 10, couplé à un modèle de classification qui traduit les habitudes de l'étudiant en une alerte binaire claire sur le risque de décrochage académique.")

    clf = st.session_state.get("ml_classifier")
    reg = st.session_state.get("ml_regressor")
    meta = st.session_state.get("ml_metadata") or {}

    if clf is None or reg is None:
        st.warning("Modèles indisponibles. Lance `python -m src.ml.train`, puis relance l'app.")
        st.stop()

    st.subheader("Ton profil")
    c1, c2, c3 = st.columns(3)
    with c1:
        age    = st.number_input("Âge", min_value=12, max_value=80, value=20, step=1)
        gender = st.selectbox("Genre", ["Female", "Male", "Other"])
        level  = st.selectbox("Niveau d'études",
                              ["High School", "Undergraduate", "Graduate", "Other"], index=1)
        country = st.text_input("Pays", value="France")

    with c2:
        avg_daily = st.number_input("Heures/jour sur réseaux", min_value=0.0, max_value=24.0, value=4.0, step=0.1)
        platform  = st.selectbox("Plateforme principale",
                                 ["Instagram", "TikTok", "YouTube", "Twitter", "Facebook", "Other"])
        sleep  = st.number_input("Heures de sommeil / nuit", min_value=0.0, max_value=14.0, value=7.0, step=0.1)
        mental = st.number_input("Score santé mentale (0-10)", min_value=0.0, max_value=10.0, value=6.0, step=0.1)

    with c3:
        rel       = st.selectbox("Statut relationnel",
                                 ["Single", "In Relationship", "Complicated", "Other"])
        conflicts = st.number_input("Conflits liés aux réseaux (0-10)", min_value=0, max_value=10, value=1, step=1)

    form_data = {
        "Age":                       float(age),
        "Gender":                    str(gender),
        "Academic_Level":            str(level),
        "Country":                   str(country),
        "Avg_Daily_Usage_Hours":     float(avg_daily),
        "Most_Used_Platform":        str(platform),
        "Sleep_Hours_Per_Night":     float(sleep),
        "Mental_Health_Score":       float(mental),
        "Relationship_Status":       str(rel),
        "Conflicts_Over_Social_Media": int(conflicts),
    }

    st.divider()
    if st.button("🔮 Obtenir ma prédiction", use_container_width=True, type="primary"):
        preds = predict_from_form(regressor=reg, classifier=clf, form_data=form_data)
        score     = preds.addiction_score
        score_pct = min(score / 10.0, 1.0)
        color     = "#2ecc71" if score < 4 else ("#f1c40f" if score < 7 else "#e74c3c")

        r1, r2_col, r3 = st.columns(3)
        r1.markdown(
            f"""
<div class="neuro-card" style="text-align:center;">
  <div style="font-size:11px;text-transform:uppercase;letter-spacing:1px;
       color:rgba(250,250,250,0.50);margin-bottom:8px;">Score de dépendance</div>
  <div style="font-size:52px;font-weight:900;color:{color};line-height:1;">
    {score:.1f}<span style="font-size:22px;color:rgba(250,250,250,0.40);"> / 10</span>
  </div>
  <div style="background:rgba(255,255,255,0.08);border-radius:99px;
       height:8px;margin-top:14px;overflow:hidden;">
    <div style="width:{score_pct*100:.0f}%;height:100%;
         border-radius:99px;background:{color};"></div>
  </div>
</div>
""",
            unsafe_allow_html=True,
        )

        risk_label = preds.academic_risk_label
        risk_color = "#e74c3c" if risk_label == "Yes" else "#2ecc71"
        risk_text  = "Risque détecté" if risk_label == "Yes" else "Pas de risque"
        risk_icon  = "⚠️" if risk_label == "Yes" else "✅"
        r2_col.markdown(
            f"""
<div class="neuro-card" style="text-align:center;">
  <div style="font-size:11px;text-transform:uppercase;letter-spacing:1px;
       color:rgba(250,250,250,0.50);margin-bottom:8px;">Risque académique</div>
  <div style="font-size:44px;line-height:1;">{risk_icon}</div>
  <div style="font-size:17px;font-weight:700;color:{risk_color};margin-top:10px;">
    {risk_text}
  </div>
</div>
""",
            unsafe_allow_html=True,
        )

        if preds.academic_risk_proba is not None:
            proba_pct = preds.academic_risk_proba * 100
            r3.markdown(
                f"""
<div class="neuro-card" style="text-align:center;">
  <div style="font-size:11px;text-transform:uppercase;letter-spacing:1px;
       color:rgba(250,250,250,0.50);margin-bottom:8px;">Probabilité de risque</div>
  <div style="font-size:52px;font-weight:900;
       background:linear-gradient(135deg,#00D2FF,#7c5cff);
       -webkit-background-clip:text;-webkit-text-fill-color:transparent;
       line-height:1;">
    {proba_pct:.0f}<span style="font-size:24px;">%</span>
  </div>
</div>
""",
                unsafe_allow_html=True,
            )

    with st.expander("Détails du modèle"):
        st.json(meta)


main()
