"""Does a finished piece of work need a person: Quest Decision Requests calls the hub's Judgment Calls and adds only Quest's own rules.

The hub (``hubofhubs`` Judgment Calls, a finished piece of work) decides with small cross-checked structured calls whether the output needs a person and which
question; it knows nothing of Quest. Here Quest adds what is its own: where the person's standing answers and the asks already made are read from (the sink,
``standing_context_for_quest``), and what is done with the answer (the runner files it through ``ask_policy.file_ask``). The model call is the lane's fast tier,
named by the role ``judge-needs-person.view``, never a model name. Structure only in this module: no word of the output is searched.
"""
from __future__ import annotations

from typing import Any, Callable, Dict, Optional

NO_PERSON: Dict[str, Any] = {"person_needed": False, "question": "", "decision": "proceed"}


def judge_finished_output(ask: Callable[[str], str], output: str, brief: str, standing: str = "", asks: str = "", person: str = "") -> Dict[str, Any]:
    """The hub's decision on one finished output (``person_needed``, ``question``, ``decision``), or no person needed when it cannot run. Never raises."""
    if not (output or "").strip():
        return dict(NO_PERSON)
    try:
        from hubofhubs.api import SeverityPolicy
        return dict(SeverityPolicy().decide({"finished": {"output": output, "brief": brief}}, person, {"ask": ask, "standing": standing, "asks": asks}))
    except Exception:  # noqa: BLE001 -- a judgment that cannot run asks nobody
        return dict(NO_PERSON)
