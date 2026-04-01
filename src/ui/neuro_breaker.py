from __future__ import annotations

import time
from dataclasses import dataclass

import streamlit as st

from src.config import CFG


@dataclass(frozen=True)
class BreakState:
    session_start_ts: float | None
    is_blocked: bool
    blocked_until_ts: float | None


def _now() -> float:
    return time.time()


def init_break_state() -> None:
    st.session_state.setdefault("session_start_ts", None)
    st.session_state.setdefault("is_blocked", False)
    st.session_state.setdefault("blocked_until_ts", None)


def start_or_continue_session() -> None:
    init_break_state()
    if st.session_state.get("session_start_ts") is None:
        st.session_state["session_start_ts"] = _now()


def reset_session_timer() -> None:
    init_break_state()
    st.session_state["session_start_ts"] = _now()
    st.session_state["is_blocked"] = False
    st.session_state["blocked_until_ts"] = None


def force_block_now(*, minutes: int = CFG.forced_break_minutes) -> None:
    init_break_state()
    st.session_state["is_blocked"] = True
    st.session_state["blocked_until_ts"] = _now() + minutes * 60


def update_blocking(*, neuro_breaker_minutes: int = CFG.neuro_breaker_minutes) -> BreakState:
    init_break_state()

    if st.session_state.is_blocked:
        if st.session_state.blocked_until_ts is not None and _now() >= st.session_state.blocked_until_ts:
            # unblock, restart session
            reset_session_timer()
        return BreakState(
            session_start_ts=st.session_state.session_start_ts,
            is_blocked=st.session_state.is_blocked,
            blocked_until_ts=st.session_state.blocked_until_ts,
        )

    # not blocked: check time since session start
    if st.session_state.session_start_ts is None:
        return BreakState(None, False, None)

    elapsed_s = _now() - float(st.session_state.session_start_ts)
    if elapsed_s >= neuro_breaker_minutes * 60:
        force_block_now(minutes=CFG.forced_break_minutes)

    return BreakState(
        session_start_ts=st.session_state.session_start_ts,
        is_blocked=st.session_state.is_blocked,
        blocked_until_ts=st.session_state.blocked_until_ts,
    )


def remaining_block_seconds() -> int:
    if not st.session_state.get("is_blocked", False):
        return 0
    until = st.session_state.get("blocked_until_ts")
    if until is None:
        return 0
    return max(0, int(until - _now()))

