"""What an attended session hands the request flow for one message, the same for every screen."""
from __future__ import annotations

from typing import Any, Callable, Mapping, Optional, Sequence

from quest_ai_runner.consciousness.request_intake.host_turn import HostTurn, conversation_of


def session_turn(session: Any, words: str, *, voice: Optional[str], meta: Optional[Mapping[str, Any]], model: Optional[str],
                 drain: Optional[Callable[[], Sequence[str]]], cancelled: Callable[[], bool], run_control: Any = None, resume_session_id: str = "",
                 deep_goal: str = "") -> HostTurn:
    """The turn of ``session``: its recent conversation and the quest the person chose. A quest the message only matched stays in ``meta``, so it binds nothing."""
    chosen = session.bound_quest_id()
    talk = conversation_of(session._session_history, getattr(session, "_records_by_turn", {}), session._brain.person)
    return HostTurn(words, conv_id=session._conv_id or "", conversation=talk, quest_ids=(chosen,) if chosen else (), voice=voice or "",
                    meta=dict(meta or {}), model=model or "", drain=drain, cancelled=cancelled, run_control=run_control,
                    resume_session_id=resume_session_id or "", deep_goal=deep_goal or "")
