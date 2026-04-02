from __future__ import annotations

import streamlit as st
import streamlit.components.v1 as components

from src.config import CFG
from src.ui.breathing_478 import render_breathing_478
from src.ui.memory_game import render_memory_game
from src.ui.neuro_breaker import remaining_block_seconds, update_blocking


def _countdown_html(remaining: int) -> str:
    mins, secs = divmod(remaining, 60)
    return f"""
<div style="display:flex;justify-content:center;margin:0 0 28px 0;">
  <div style="text-align:center;padding:22px 52px;min-width:240px;
       background:#1A1D24;border-radius:16px;
       border:1px solid rgba(255,255,255,0.07);
       box-shadow:0 8px 28px rgba(0,0,0,0.45);">
    <div style="font-size:11px;letter-spacing:2px;text-transform:uppercase;
         color:rgba(250,250,250,0.45);margin-bottom:8px;">Temps restant</div>
    <div id="cd" style="font-size:58px;font-weight:900;
         background:linear-gradient(135deg,#00D2FF,#7c5cff);
         -webkit-background-clip:text;-webkit-text-fill-color:transparent;
         line-height:1;font-variant-numeric:tabular-nums;">
      {mins:02d}:{secs:02d}
    </div>
    <div style="font-size:12px;color:rgba(250,250,250,0.40);margin-top:8px;">
      Navigation débloquée automatiquement
    </div>
  </div>
</div>
<script>
(function(){{
  var rem = {remaining};
  function fmt(n){{ return String(n).padStart(2,'0'); }}
  function tick(){{
    if(rem <= 0){{
      window.parent.location.reload();
      return;
    }}
    rem--;
    var el = window.parent.document.getElementById
      ? null
      : document.getElementById('cd');
    var el2 = document.getElementById('cd');
    if(el2) el2.textContent = fmt(Math.floor(rem/60))+':'+fmt(rem%60);
    setTimeout(tick, 1000);
  }}
  setTimeout(tick, 1000);
}})();
</script>
"""


def main() -> None:
    break_state = update_blocking()

    if not break_state.is_blocked:
        st.title(":material/pause_circle: Neuro-Breaker — Pause")
        st.success("Aucune pause active. Va sur le Dashboard et simule > 10 min.")
        st.stop()

    remaining = remaining_block_seconds()

    # Bannière alerte
    st.markdown(
        f"""
<div style="background:linear-gradient(135deg,#1a1060,#3b2fa8);
     border-radius:14px;padding:20px 28px;margin-bottom:20px;
     border:1px solid rgba(124,92,255,0.35);">
  <div style="font-size:17px;font-weight:700;color:#fff;margin-bottom:6px;">
    ⚡ Alerte neurologique — Session interrompue
  </div>
  <div style="font-size:13px;color:rgba(255,255,255,0.80);line-height:1.65;">
    Ton cerveau est en surcharge (ondes Delta anormales à l'éveil).<br>
    Navigation bloquée pendant <strong>{CFG.forced_break_minutes} minutes</strong>.
    Profite de cette pause pour te ressourcer.
  </div>
</div>
""",
        unsafe_allow_html=True,
    )

    # Compte à rebours (JS client-side, mis à jour chaque seconde)
    components.html(_countdown_html(remaining), height=155)

    # Exercices
    tab1, tab2 = st.tabs(["🫁  Respiration 4-7-8", "🧠  Jeu de mémoire"])
    with tab1:
        render_breathing_478(cycles=4)
    with tab2:
        render_memory_game(n_pairs=6)


main()
