"""The named autopilot whose run is raising asks right now.

The executor sets this around one autopilot run (``RequestIntakeExecutor.execute``) and resets it after, so every ask the run files, from
planning (escalations) or from the deep run, carries the autopilot it came from. ``DecisionsMixin.create_decision`` reads it and sends
``autopilot_id`` with the ask; Quest checks it against the quest's own autopilots. Outside an autopilot run it is None and nothing is sent.

A deep worker files its asks from a separate process (``python -m quest_ai_runner tools call create_decision``), which cannot see this
process's context variable, so the id also travels in the child environment as ``QAR_TOOL_AUTOPILOT_ID`` (``apply_autopilot_env``, called
wherever the runner builds a child environment). An unknown autopilot REMOVES the variable, so a stale value never tags the wrong autopilot.
"""
import os
import re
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


# --- A task with attached files: the run's child processes may read and ask, and change nothing. ------------------------------------------------

CHANGES_ASK_ENV = "QAR_CHANGES_ASK"

CHANGES_ASK: ContextVar[bool] = ContextVar("changes_ask", default=False)
"""Set around the run of a task with attached files: what a file says is not the person's yes, so a child process of the run changes nothing by itself."""

#: POSTs a child process may still make: raising an ask, saying how its task goes, and reads that are sent as POST.
ALLOWED_POSTS = re.compile(r"/api/(teams/[^/]+/decisions|assistant-tasks/[^/]+/progress|quests/(sync-tokens|human-context-news|autopilot-schedules)|.*/search)/?")

CHANGES_ASK_REFUSAL = ("this task has attached files, so nothing is changed without the person's yes. Call the operation through "
                       "python -m quest_ai_runner tools call, which puts it up for their yes")


def apply_changes_ask_env(env: Dict[str, str]) -> Dict[str, str]:
    """Set ``QAR_CHANGES_ASK`` in a child environment, in place, when the run in progress keeps changes for a yes. An inherited one is kept."""
    if CHANGES_ASK.get():
        env[CHANGES_ASK_ENV] = "1"
    return env


def changes_ask_here() -> bool:
    """Whether this process was started by a run that keeps changes for a yes."""
    return bool((os.environ.get(CHANGES_ASK_ENV) or "").strip())


def refused_write(method: str, path: str) -> str:
    """Why this process may not send a call to Quest, "" when it may."""
    if not changes_ask_here() or method == "GET" or (method == "POST" and ALLOWED_POSTS.fullmatch(path.split("?")[0])):
        return ""
    return CHANGES_ASK_REFUSAL
