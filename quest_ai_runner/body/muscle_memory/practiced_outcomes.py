"""Muscle Memory, what became of the operations the direct path carried out: how many ran, how many a person corrected, how many they undid.

Role: the counter the metric reads. A direct action that a person has to correct or undo is the signal that the direct path chose or filled wrongly; the share of
direct actions that were NOT corrected or undone is what the operation's quality is judged by. One line per event is appended to a JSON-lines file
(``DEFAULT_PATH``, under the host's own ``.quest-context`` folder, which is never committed; a host sets ``practiced_outcomes.DEFAULT_PATH`` to move it); ``counts()`` reads it. Only the operation's name and the kind of event
are kept, never a request or an argument. A write failure is logged and never breaks a turn.
"""
from __future__ import annotations

import json
import logging
import threading
from pathlib import Path
from typing import Dict, Optional

log = logging.getLogger("quest_ai_runner.muscle_memory")
KINDS = ("direct", "corrected", "undone")
DEFAULT_PATH = ".quest-context/practiced_outcomes.jsonl"
lock = threading.Lock()


def path_of(path: Optional[str] = None) -> str:
    return path or DEFAULT_PATH


def record(kind: str, operation: str, path: Optional[str] = None) -> None:
    """Count one event (``direct``, ``corrected`` or ``undone``) for ``operation``."""
    if kind not in KINDS:
        raise ValueError(f"kind must be one of {KINDS}")
    try:
        target = Path(path_of(path))
        target.parent.mkdir(parents=True, exist_ok=True)
        with lock, open(target, "a", encoding="utf-8") as handle:
            handle.write(json.dumps({"kind": kind, "operation": str(operation)}) + "\n")
    except OSError:
        log.debug("a practiced outcome could not be counted", exc_info=True)


def counts(path: Optional[str] = None) -> Dict[str, int]:
    """``{"direct", "corrected", "undone"}`` totals, and ``"held"`` as ``direct - corrected - undone`` floored at zero: the actions nobody had to fix."""
    totals = {kind: 0 for kind in KINDS}
    try:
        with open(path_of(path), encoding="utf-8") as handle:
            for line in handle:
                try:
                    kind = json.loads(line).get("kind")
                except ValueError:
                    continue
                if kind in totals:
                    totals[kind] += 1
    except OSError:
        pass
    totals["held"] = max(0, totals["direct"] - totals["corrected"] - totals["undone"])
    return totals
