"""The asks a run raised, kept by the runner's own tool, never read from a worker's text.

A worker raises an ask through the lane's ``create_decision`` operation, from its shell or in process. That operation records the ask it filed (or the open
one it found already standing for this task) against the task id, else the run id, in the same folder as the tool-call ledger. The runner reads back the asks
recorded since the attempt began. No output is searched, no marker line is looked for and no "first new ask" is guessed: an ask belongs to a run because the
run's own call filed it. A reader still checks the ask exists and is open (``real_decision_id``).
"""
from __future__ import annotations

import os
import time
from typing import Any, Dict, List, Mapping, Optional

from hubofhubs.api import FileToolLedger

PREFIX = "asks-"


def store(env: Optional[Mapping[str, str]] = None) -> Any:
    """The per-key JSON-lines files (the tool ledger's own folder, ``QAR_TOOL_LEDGER_DIR`` or the default)."""
    source = env if env is not None else os.environ
    return FileToolLedger(source.get("QAR_TOOL_LEDGER_DIR") or None, name="qar-tool-ledger").files


def record_run_ask(key: Optional[str], decision_id: str, *, run_id: str = "", summary: str = "", env: Optional[Mapping[str, str]] = None) -> bool:
    """Append one ask to the run's record; False when there is no key or no id (nothing to attribute)."""
    if not key or not decision_id:
        return False
    return bool(store(env).append(PREFIX + str(key), {"decision_id": str(decision_id), "run_id": str(run_id or ""), "summary": str(summary or "")[:500], "at": time.time()}))


def mark(key: Optional[str], env: Optional[Mapping[str, str]] = None) -> int:
    """How many asks the key has recorded so far: the start of the next window."""
    return len(store(env).read(PREFIX + str(key))) if key else 0


def run_asks_since(key: Optional[str], start: int, *, run_id: str = "", env: Optional[Mapping[str, str]] = None) -> List[Dict[str, Any]]:
    """The asks recorded after the first ``start`` of them. When both the row and the caller name a run id they must be the same run's."""
    if not key:
        return []
    rows = store(env).read(PREFIX + str(key))[max(0, start):]
    return [r for r in rows if r.get("decision_id") and (not run_id or not r.get("run_id") or r.get("run_id") == run_id)]
