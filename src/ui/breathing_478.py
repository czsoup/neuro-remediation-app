from __future__ import annotations

import time
from dataclasses import dataclass

import streamlit as st


@dataclass(frozen=True)
class Phase:
    name: str
    label: str
    seconds: int


PHASES = [
    Phase("Inspiration", "Inspire",  4),
    Phase("Rétention",   "Retiens",  7),
    Phase("Expiration",  "Expire",   8),
]


def _circle_svg(*, progress: float, label: str, seconds_left: int, cycle_num: int, total_cycles: int) -> str:
    progress = max(0.0, min(1.0, float(progress)))
    r_min, r_max = 52, 108
    r = r_min + (r_max - r_min) * progress

    if label == "Inspire":
        stroke = "#00D2FF"
        glow   = "rgba(0,210,255,0.18)"
        text_c = "#00D2FF"
    elif label == "Retiens":
        stroke = "#2ecc71"
        glow   = "rgba(46,204,113,0.18)"
        text_c = "#2ecc71"
    else:
        stroke = "#7c5cff"
        glow   = "rgba(124,92,255,0.18)"
        text_c = "#a78bff"

    return f"""
<div style="display:flex;flex-direction:column;align-items:center;gap:10px;padding:6px 0;">
  <svg width="290" height="290" viewBox="0 0 290 290">
    <defs>
      <radialGradient id="rg" cx="50%" cy="50%" r="50%">
        <stop offset="0%"   stop-color="{stroke}" stop-opacity="0.12"/>
        <stop offset="100%" stop-color="{stroke}" stop-opacity="0.00"/>
      </radialGradient>
    </defs>
    <!-- Fond dégradé -->
    <circle cx="145" cy="145" r="138" fill="url(#rg)"/>
    <!-- Anneau de référence fixe -->
    <circle cx="145" cy="145" r="128" fill="none"
      stroke="rgba(255,255,255,0.07)" stroke-width="1.5"/>
    <!-- Cercle animé -->
    <circle cx="145" cy="145" r="{r:.1f}"
      fill="{glow}"
      stroke="{stroke}"
      stroke-width="2.5"/>
    <!-- Phase -->
    <text x="145" y="132" text-anchor="middle"
      font-size="20" font-weight="700"
      fill="{text_c}">{label}</text>
    <!-- Compteur -->
    <text x="145" y="168" text-anchor="middle"
      font-size="44" font-weight="900"
      fill="rgba(250,250,250,0.92)">{seconds_left}</text>
    <text x="145" y="190" text-anchor="middle"
      font-size="13" fill="rgba(250,250,250,0.45)">secondes</text>
    <!-- Cycle -->
    <text x="145" y="228" text-anchor="middle"
      font-size="12" fill="rgba(250,250,250,0.35)">
      Cycle {cycle_num} / {total_cycles}
    </text>
  </svg>
</div>
"""


@st.dialog("Cohérence cardiaque 4-7-8", width="large")
def _breathing_dialog(*, cycles: int = 4) -> None:
    st.caption("Inspire 4s · Retiens 7s · Expire 8s · Ferme les yeux entre les cycles.")
    placeholder = st.empty()

    for c in range(1, cycles + 1):
        for phase in PHASES:
            fps          = 8
            total_frames = phase.seconds * fps
            for frame in range(total_frames, 0, -1):
                seconds_left = int((frame + fps - 1) / fps)
                t = 1.0 - (frame - 1) / max(1, total_frames - 1)
                if phase.name == "Inspiration":
                    progress = t
                elif phase.name == "Expiration":
                    progress = 1.0 - t
                else:
                    progress = 1.0
                placeholder.markdown(
                    _circle_svg(
                        progress=progress,
                        label=phase.label,
                        seconds_left=seconds_left,
                        cycle_num=c,
                        total_cycles=cycles,
                    ),
                    unsafe_allow_html=True,
                )
                time.sleep(1.0 / fps)

    placeholder.empty()
    st.success("✓ Exercice terminé. Observe le calme dans ton corps.")


def render_breathing_478(*, cycles: int = 4) -> None:
    st.markdown(
        """
<div style="text-align:center;padding:20px 0 12px 0;">
  <div style="font-size:14px;color:rgba(250,250,250,0.60);line-height:1.7;">
    Le cercle <strong style="color:#00D2FF;">grandit</strong> à l'inspiration,
    reste plein à la rétention,
    puis <strong style="color:#7c5cff;">rétrécit</strong> à l'expiration.<br>
    Synchronise ta respiration avec l'animation.
  </div>
</div>
""",
        unsafe_allow_html=True,
    )
    col = st.columns([1, 2, 1])[1]
    if col.button("▶  Démarrer l'exercice guidé", use_container_width=True, type="primary"):
        _breathing_dialog(cycles=cycles)
