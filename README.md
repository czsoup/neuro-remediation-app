# Application de Remédiation Cognitive (MVP Streamlit)
https://neurofocus.streamlit.app/

Ce projet est un MVP Streamlit qui :
- visualise une **charge cognitive estimée** (simulation) liée au scrolling,
- applique un **Neuro-Breaker** (blocage après 10 min de session continue, pause 5 min),
- propose des exercices de pause (respiration 4-7-8 + jeu de mémoire),
- prédit un **score de dépendance** (régression) et un **risque académique** (classification),
- fournit une page **Under the Hood** (anti data leakage, métriques, importance des variables).

## Prérequis

- Python **3.11**

## Installation (Windows / PowerShell)

```bash
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## Build ML (offline, recommandé)

Entraîne les 2 modèles et génère les artefacts attendus par l’app :

```bash
python -m src.ml.train
```

Artefacts produits :
- `models/classifier.joblib`
- `models/regressor.joblib`
- `models/metadata.json`
- `reports/metrics.json`
- `reports/feature_importance_*.csv`
- `reports/figures/*.png`

## Lancer l’app Streamlit

```bash
streamlit run app.py
```

## Démo

- Le dashboard permet de **simuler** une session de scrolling (minutes) et déclenche le Neuro-Breaker à 10 minutes.
- La page “Pause” propose respiration 4-7-8 et un jeu memory.
- La page “Prédiction” utilise les modèles pré-entraînés (après build ML).
- La page “Under the Hood” affiche les métriques et outputs générés dans `reports/`.

## Déploiement (Streamlit Community Cloud)

- Pousser le dépôt sur GitHub.
- Configurer l’app sur **`app.py`**.
- Vérifier `requirements.txt` et `runtime.txt`.
- Les dossiers `models/` et `reports/` doivent être présents (modèles pré-entraînés).

