"""What the consumer's ask sink can tell about a quest's asks, read without ever breaking a run.

Role: structured lookups on the escalation sink and the run's own record of the asks it filed. It reads no output text and guesses nothing."""
from __future__ import annotations

import logging
from typing import Any, FrozenSet, Optional, Tuple

from quest_ai_runner.consciousness.judgment_calls.run_asks import run_asks_since

log = logging.getLogger("quest-ai-runner.ask_lookups")


def open_ids_for_quest(sink: Any, quest_id: Optional[str]) -> FrozenSet[str]:
    """The quest's open decision ids, or empty when there is no sink or it cannot say. Used to find rows a worker filed itself (a before/after
    difference of ids, structure only); it does not say a run needs a person."""
    probe = getattr(sink, "open_decision_ids_for_quest", None) if sink is not None else None
    if not quest_id or not callable(probe):
        return frozenset()
    try:
        return frozenset(probe(quest_id) or ())
    except Exception:  # noqa: BLE001 -- a failed probe must never break the run
        return frozenset()


def existing_id(sink: Any, decision_id: Optional[str]) -> Optional[str]:
    """``decision_id`` when it names an ask that exists, else None. When the sink cannot tell, the id stands."""
    if not decision_id or not str(decision_id).strip():
        return None
    probe = getattr(sink, "decision_exists", None) if sink is not None else None
    if callable(probe):
        try:
            if probe(str(decision_id)) is False:
                log.warning("decision %r does not exist in Quest; the run is not treated as blocked on it", decision_id)
                return None
        except Exception:  # noqa: BLE001 -- a failed probe leaves the id standing
            pass
    return str(decision_id).strip()


def run_filed_id(sink: Any, key: Optional[str], start: int, run_id: str = "") -> Optional[str]:
    """The latest ask THIS run filed that exists, by the run's own record (``run_asks``), or None: by the task id from ``start``, and by the run's
    own id (a fresh id, so its whole record is this run's)."""
    rows = run_asks_since(key, start, run_id=run_id) + (run_asks_since(run_id, 0, run_id=run_id) if run_id and run_id != key else [])
    for row in reversed(rows):
        real = existing_id(sink, row.get("decision_id"))
        if real:
            return real
    return None


def standing_context(sink: Any, quest_id: Optional[str]) -> Tuple[str, str]:
    """The person's standing answers, and the asks already put to them, as the sink reads them from Quest; empty when it cannot."""
    probe = getattr(sink, "standing_context_for_quest", None) if sink is not None else None
    if not quest_id or not callable(probe):
        return "", ""
    try:
        standing, asks = probe(quest_id)
        return str(standing or ""), str(asks or "")
    except Exception:  # noqa: BLE001 -- a failed read judges with less context, never breaks the run
        return "", ""
