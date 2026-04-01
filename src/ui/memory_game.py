from __future__ import annotations

import random
from dataclasses import dataclass

import streamlit as st


@dataclass(frozen=True)
class Card:
    id: int
    value: str


DEFAULT_ICONS = ["🔷", "🔶", "⬛", "⬜", "🔺", "⚫", "⚪", "⭐"]


def _init_game_state(n_pairs: int, icons: list[str]) -> None:
    st.session_state["mg_icons"] = icons[:n_pairs]
    values = st.session_state["mg_icons"] * 2
    random.shuffle(values)
    st.session_state["mg_values"] = values
    st.session_state["mg_revealed"] = [False] * (n_pairs * 2)
    st.session_state["mg_selected"] = []
    st.session_state["mg_matched"] = 0
    st.session_state["mg_moves"] = 0


def render_memory_game(*, n_pairs: int = 6) -> None:
    st.subheader("Jeu de mémoire (Memory)")
    st.caption("MVP: icônes simples. Tu pourras remplacer par des SVG/PNG dans `assets/icons/`.")

    icons = DEFAULT_ICONS.copy()
    if n_pairs > len(icons):
        n_pairs = len(icons)

    if st.button("Nouvelle partie", use_container_width=True):
        _init_game_state(n_pairs, icons)

    if "mg_values" not in st.session_state:
        _init_game_state(n_pairs, icons)

    revealed = st.session_state["mg_revealed"]
    selected: list[int] = st.session_state["mg_selected"]
    values: list[str] = st.session_state["mg_values"]

    cols = st.columns(4)
    for idx in range(len(values)):
        col = cols[idx % 4]
        label = values[idx] if revealed[idx] else "?"
        if col.button(label, key=f"mg_{idx}", use_container_width=True):
            if revealed[idx] or (idx in selected) or len(selected) >= 2:
                st.rerun()
            selected.append(idx)
            st.session_state["mg_selected"] = selected
            # reveal selected
            revealed[idx] = True
            st.session_state["mg_revealed"] = revealed
            st.rerun()

    if len(selected) == 2:
        st.session_state["mg_moves"] += 1
        a, b = selected
        if values[a] == values[b]:
            st.session_state["mg_matched"] += 1
            st.session_state["mg_selected"] = []
        else:
            # brief feedback then hide again
            st.info("Pas une paire. Réessaie.")
            st.session_state["mg_selected"] = []
            revealed[a] = False
            revealed[b] = False
            st.session_state["mg_revealed"] = revealed

    st.write(
        f"Paires trouvées: {st.session_state['mg_matched']}/{n_pairs} — Coups: {st.session_state['mg_moves']}"
    )
    if st.session_state["mg_matched"] >= n_pairs:
        st.success("Bravo, toutes les paires sont trouvées.")

