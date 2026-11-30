"""The named autopilot whose run is raising asks right now.

The executor sets this around one autopilot run (``RequestIntakeExecutor.execute``) and resets it after, so every ask the run files, from
planning (escalations) or from the deep run, carries the autopilot it came from. ``DecisionsMixin.create_decision`` reads it and sends
``autopilot_id`` with the ask; Quest checks it against the quest's own autopilots. Outside an autopilot run it is None and nothing is sent.

A deep worker files its asks from a separate process (``python -m quest_ai_runner tools call create_decision``), which cannot see this
process's context variable, so the id also travels in the child environment as ``QAR_TOOL_AUTOPILOT_ID`` (``apply_autopilot_env``, called
wherever the runner builds a child environment). An unknown autopilot REMOVES the variable, so a stale value never tags the wrong autopilot.
"""
import os
from contextvars import ContextVar
from typing import Dict, Optional

AUTOPILOT_ID_ENV = "QAR_TOOL_AUTOPILOT_ID"

ASK_AUTOPILOT_ID: ContextVar[Optional[str]] = ContextVar("ask_autopilot_id", default=None)
"""An ask raised during a named autopilot's run carries that autopilot's id; an ask outside a run does not."""


def current_autopilot_id() -> Optional[str]:
    """The autopilot whose run is raising asks: this process's run, else the run that spawned this process (its environment)."""
    return ASK_AUTOPILOT_ID.get() or (os.environ.get(AUTOPILOT_ID_ENV) or "").strip() or None


def apply_autopilot_env(env: Dict[str, str]) -> Dict[str, str]:
    """Set (or clear) ``QAR_TOOL_AUTOPILOT_ID`` in a child environment, in place, from the run in progress."""
    autopilot_id = ASK_AUTOPILOT_ID.get()
    if autopilot_id:
        env[AUTOPILOT_ID_ENV] = autopilot_id
    else:
        env.pop(AUTOPILOT_ID_ENV, None)
    return env
