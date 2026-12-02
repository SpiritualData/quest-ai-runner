"""StateStore -- JSON-backed signature dedup store, shared by every executor lane.

Extracted from ``runner/poller.py`` (mechanical extraction, no behavior change -- see
``tests/test_statestore_edge_cases.py`` and ``tests/test_state_store_extraction.py``) so a second
lane (``runner/channel_runner.py``, live two-way channels) can dedup inbound messages the SAME
way the task poller dedups due tasks, without a second implementation. ``poller.py`` re-exports
``StateStore`` from here so existing imports (``from quest_ai_runner.consciousness.request_intake.poller import
StateStore``) keep working unchanged.
"""
from __future__ import annotations

import datetime as _dt
import json
import logging
import os
import threading
from pathlib import Path
from typing import Any, Dict, Optional

log = logging.getLogger("quest-ai-runner.state_store")

#: Autopilot window records kept in the state file (the newest; older windows are long closed).
WINDOW_RECORDS_KEPT = 500


class StateStore:
    """JSON-backed signature store (watchdog_state.json generalized; pluggable backend)."""

    def __init__(self, path: Optional[str]):
        self._path = Path(path) if path else None
        # Insertion-ordered set of handled signatures (dict keys preserve insertion order; values
        # are unused). This lets the save-time cap evict the OLDEST entries first instead of an
        # arbitrary subset (a plain ``set`` has no defined iteration order).
        self._handled: Dict[str, None] = {}
        # Tasks this runner has CLAIMED and not yet finished, persisted so a process that dies
        # mid-run leaves a record of what it was holding. See ``take_orphans``.
        self._in_flight: Dict[str, str] = {}
        # Snapshot of ``_in_flight`` as it was found ON DISK at startup: whatever a PREVIOUS
        # process claimed and never released, i.e. exactly the work a crash abandoned.
        self._orphans: Dict[str, str] = {}
        # ``{task_id: record}`` of the failed-task automated rerun gate (``rerun_gate.py``): how many
        # automated reruns a task has had, the note its rerun is told and the ask it waits on. Kept
        # in this file so a lane restart, the very thing that abandons a task, cannot reset it.
        self._reruns: Dict[str, Dict[str, Any]] = {}
        # ``{"<quest>|<autopilot>|<cadence>:<window start>": record}`` of the autopilot window gate
        # (``autopilot_window_gate.py``): which run holds or spent each window. Kept here so a restart cannot reset it.
        self._windows: Dict[str, Dict[str, Any]] = {}
        self._lock = threading.Lock()
        self._load()

    def _load(self):
        if self._path and self._path.exists():
            try:
                data = json.loads(self._path.read_text())
                # Backward compatible: an existing file's "handled" list becomes the dict's keys,
                # in the same (oldest-first) order they were written.
                self._handled = dict.fromkeys(data.get("handled", []))
                stored = data.get("in_flight") or {}
                if isinstance(stored, dict):
                    # Anything still recorded belongs to a process that is no longer running --
                    # this one is only starting now. Keep it as orphans for the caller to
                    # reconcile, and clear the live set so we never "release" another life's work.
                    self._orphans = {str(k): str(v) for k, v in stored.items()}
                reruns = data.get("automated_reruns") or {}
                if isinstance(reruns, dict):
                    self._reruns = {str(k): dict(v) for k, v in reruns.items() if isinstance(v, dict)}
                windows = data.get("autopilot_windows") or {}
                if isinstance(windows, dict):
                    self._windows = {str(k): dict(v) for k, v in windows.items() if isinstance(v, dict)}
            except (json.JSONDecodeError, OSError):
                log.warning("state file corrupt/unreadable; starting fresh")

    def _save(self):
        if not self._path:
            return
        try:
            self._path.parent.mkdir(parents=True, exist_ok=True)
            # Cap the stored set so it can't grow unbounded over a long-running service. Dict keys
            # preserve insertion order, so this drops the OLDEST entries first (not an arbitrary
            # subset), keeping the most-recently-marked 5000 signatures.
            recent = list(self._handled)[-5000:]
            payload = json.dumps({"handled": recent, "in_flight": self._in_flight,
                                  "automated_reruns": self._reruns,
                                  "autopilot_windows": dict(list(self._windows.items())[-WINDOW_RECORDS_KEPT:])}, indent=2)
            # Atomic write: write to a temp file in the same directory, then os.replace() so a
            # crash/interruption mid-write can never leave a corrupt/partial state file — the
            # replace is a single filesystem operation.
            tmp_path = self._path.with_suffix(self._path.suffix + ".tmp")
            tmp_path.write_text(payload)
            os.replace(tmp_path, self._path)
        except OSError as e:
            log.warning("could not persist state: %s", e)

    def seen(self, sig: str) -> bool:
        with self._lock:
            return sig in self._handled

    def mark(self, sig: str):
        with self._lock:
            self._handled[sig] = None
            self._save()

    # --- crash recovery: what this runner was holding when it died ----------------------------

    def claim_in_flight(self, task_id: str) -> None:
        """Record that this runner has claimed ``task_id`` and is about to run it.

        Written through to disk immediately, because the only case this exists for is the one
        where the process does not get to run any more code: an OOM kill, a SIGKILL, a power cut.
        """
        if not task_id:
            return
        with self._lock:
            self._in_flight[str(task_id)] = _dt.datetime.now(_dt.timezone.utc).isoformat()
            self._save()

    def release_in_flight(self, task_id: str) -> None:
        """Record that ``task_id`` reached a terminal state (or failed loudly). Idempotent."""
        if not task_id:
            return
        with self._lock:
            if self._in_flight.pop(str(task_id), None) is not None:
                self._save()

    def take_orphans(self) -> Dict[str, str]:
        """``{task_id: claimed_at}`` abandoned by a previous process, consumed once.

        WHY THIS EXISTS. Claiming a task PATCHes it to ``in_progress`` on the backend, which is
        what stops another worker taking it. That is correct right up until the worker dies: the
        row then says "someone is running this" and nobody is. Nothing on the runner side noticed,
        because the code that would have noticed is the code that was killed. The task sat until a
        backend sweeper timed it out (hours later) and marked it ``failed`` -- and a failed row is
        not mailable, so for an autopilot quest the whole day's work vanished with no output and no
        error anywhere the person could see. Three consecutive days went missing that way before
        anyone could tell autopilot was even involved.

        Consumed once: the returned ids are cleared from the store, so a task that cannot be
        recovered is not retried forever on every restart.
        """
        with self._lock:
            orphans = dict(self._orphans)
            self._orphans = {}
            if orphans:
                self._save()
            return orphans

    # --- the failed-task automated rerun gate's records (see consciousness/request_intake/rerun_gate.py) ------

    def rerun_record(self, task_id: str) -> Dict[str, Any]:
        """A copy of ``task_id``'s gate record (``{}`` when it has none)."""
        with self._lock:
            return dict(self._reruns.get(str(task_id)) or {})

    def rerun_records(self) -> Dict[str, Dict[str, Any]]:
        """A copy of every gate record, ``{task_id: record}``."""
        with self._lock:
            return {k: dict(v) for k, v in self._reruns.items()}

    def put_rerun_record(self, task_id: str, record: Dict[str, Any]) -> None:
        """Replace ``task_id``'s gate record, written through to disk at once (a restart must not lose a count)."""
        if not task_id:
            return
        with self._lock:
            self._reruns[str(task_id)] = dict(record)
            self._save()

    def drop_rerun_record(self, task_id: str) -> None:
        """Forget ``task_id``'s gate record. Idempotent."""
        with self._lock:
            if self._reruns.pop(str(task_id), None) is not None:
                self._save()

    # --- the autopilot window gate's records (see intelligence/proactivity/autopilot_window_gate.py) ------------

    def window_record(self, key: str) -> Dict[str, Any]:
        """A copy of the window's record (``{}`` when no run holds or spent it)."""
        with self._lock:
            return dict(self._windows.get(str(key)) or {})

    def window_records(self) -> Dict[str, Dict[str, Any]]:
        """A copy of every window record."""
        with self._lock:
            return {k: dict(v) for k, v in self._windows.items()}

    def put_window_record(self, key: str, record: Dict[str, Any]) -> None:
        """Replace the window's record, written through to disk at once (a restart must not reopen a spent window)."""
        if not key:
            return
        with self._lock:
            self._windows.pop(str(key), None)       # re-insert last: the cap drops the oldest
            self._windows[str(key)] = dict(record)
            self._save()

    def drop_window_record(self, key: str) -> None:
        """Forget the window's record. Idempotent."""
        with self._lock:
            if self._windows.pop(str(key), None) is not None:
                self._save()
