"""The autopilot window gate: an autopilot runs at most ONCE per its frequency window.

Joshua's rule (2026-12-01): an autopilot runs at most once per its specified window (its cadence period: a day, a week, a month, a quarter, a
year; one that declares none, a reactive one included, gets the day). Anything queued for it (answered asks, new events, pending work, a failed
or needs_you outcome, a backlog, a reply) may make it DUE, never a second run inside the same window. If a run in the window produced any
output (a result, notes, files, an ask, whatever status it ended at, needs_you and failed with output included), that run is the window's run.
Only a person or an API caller pressing "Run now" starts an extra one.

Evidence: on 2026-12-01 quest_e8257dd0aa3d had eight runs end needs_you back to back, each dispatched 10 to 32 seconds after the previous stopped,
because the answered asks that made the autopilot due were settled only by a ``done`` run, so a run blocked on a person left them due again.

ONE GATE. Every ``autopilot_run`` task this lane is handed passes ``AutopilotPass._gate_run``, which calls ``admit`` here before any work, so
scheduled runs, reactive-event runs, answered-ask runs, pending-work runs, automatic extras (``reply:``, ``extra:``) and retries of a run all meet it.
The runner creates no autopilot task itself (the backend queues them; passes of the old kind are only retired), so this is the one place a window is
enforced on this side. Manual triggers are exempt through ``MANUAL_KEY_PREFIXES``: "Run now" (UI) and its API both queue the task with an
``occurrence_key`` starting ``run:`` (see ``AutopilotPass._gate_run`` and ``tests/test_autopilot_run.py``). A manual run never takes the window's slot.

WHAT IS STORED. One record per ``(quest, autopilot, window start)`` in the lane's state file, so a restart cannot reset it: ``{"task_id", "state",
"at"}``. ``state`` is ``started`` (a run was admitted and has not ended), ``ran`` (it ended with output: the window is spent). A run that ends with
no output, is skipped, cancelled or waits (usage limit, pause) is released, and the window stays open for the next run. The same task id is always
admitted again (an automated rerun of the same task is not a second run), and a ``started`` record older than ``STALE_AFTER_SECONDS`` is taken over
(a run that died without settling must not hold a window forever).
"""
from __future__ import annotations

import logging
from datetime import datetime, timedelta, timezone
from typing import Any, Callable, Dict, Mapping, Optional

from quest_ai_runner.consciousness.request_intake.local_time import now_in_zone

log = logging.getLogger("quest-ai-runner.autopilot_window")

#: ``occurrence_key`` prefixes of a run a person or an API caller started on purpose ("Run now"). Never gated, never counted.
MANUAL_KEY_PREFIXES = ("run:",)
#: A run admitted and never settled (the lane died) holds its window this long, then another run may take it.
STALE_AFTER_SECONDS = 6 * 3600
#: Task statuses that end a run with something a person can read or act on, when the run also left text or an ask.
OUTPUT_STATUSES = frozenset({"done", "needs_you", "incomplete", "failed"})
CADENCES = ("daily", "weekly", "monthly", "quarterly", "yearly")


def cadence_of(unit: Mapping[str, Any], autopilot_cfg: Optional[Mapping[str, Any]] = None) -> str:
    """The cadence that sets the window: the autopilot's own, else the quest's, else ``daily``. A weekly autopilot that names its days works on each
    of them, so its window is that day; anything not recognised is a day."""
    raw: Any = unit.get("cadence") or (autopilot_cfg or {}).get("cadence") or "daily"
    if isinstance(raw, Mapping):
        raw = raw.get("cadence") or "daily"
    cadence = str(raw).strip().lower()
    if cadence not in CADENCES:
        return "daily"
    if cadence == "weekly" and unit.get("days"):
        return "daily"
    return cadence


def window_start(unit: Mapping[str, Any], autopilot_cfg: Optional[Mapping[str, Any]], now: datetime) -> str:
    """The first day of the calendar period ``now`` falls in, in the quest's zone, as ``<cadence>:<YYYY-MM-DD>`` (the window's key part)."""
    zone = unit.get("run_timezone") or unit.get("time_zone") or (autopilot_cfg or {}).get("run_timezone")
    local = now_in_zone(str(zone or "") or None, now).date()
    cadence = cadence_of(unit, autopilot_cfg)
    if cadence == "weekly":
        local = local - timedelta(days=local.weekday())
    elif cadence == "monthly":
        local = local.replace(day=1)
    elif cadence == "quarterly":
        local = local.replace(month=3 * ((local.month - 1) // 3) + 1, day=1)
    elif cadence == "yearly":
        local = local.replace(month=1, day=1)
    return f"{cadence}:{local.isoformat()}"


def is_manual(task: Mapping[str, Any]) -> bool:
    """Whether a person or an API caller queued this run on purpose ("Run now"); such a run is exempt from the window."""
    return str(task.get("occurrence_key") or "").startswith(MANUAL_KEY_PREFIXES)


def human_moment(raw: Any, zone: Optional[str], now: Optional[datetime] = None) -> str:
    """A stored ISO time as a person says it in the quest's zone: "today at 8:55 PM", "yesterday at 8:55 PM", "on Dec 3 at 8:55 PM". Empty when unreadable."""
    parsed = _parse(raw)
    if parsed is None:
        return ""
    local = now_in_zone(zone, parsed)
    today = now_in_zone(zone, now or datetime.now(timezone.utc)).date()
    clock = f"{local.hour % 12 or 12}:{local.minute:02d} {'AM' if local.hour < 12 else 'PM'}"
    if local.date() == today:
        return f"today at {clock}"
    if local.date() == today - timedelta(days=1):
        return f"yesterday at {clock}"
    return f"on {local.strftime('%b')} {local.day} at {clock}"


def _parse(raw: Any) -> Optional[datetime]:
    try:
        parsed = datetime.fromisoformat(str(raw).replace("Z", "+00:00"))
    except ValueError:
        return None
    return parsed if parsed.tzinfo else parsed.replace(tzinfo=timezone.utc)


class AutopilotWindowGate:
    """The window gate over the lane's state file (``StateStore.window_record``, ``put_window_record``, ``drop_window_record``, ``window_records``)."""

    def __init__(self, state: Any, now: Optional[Callable[[], datetime]] = None):
        self.state = state
        self._now = now or (lambda: datetime.now(timezone.utc))

    def key_of(self, quest_id: str, autopilot_id: str, unit: Mapping[str, Any], autopilot_cfg: Optional[Mapping[str, Any]]) -> str:
        return f"{quest_id}|{autopilot_id}|{window_start(unit, autopilot_cfg, self._now())}"

    def admit(self, task: Mapping[str, Any], unit: Mapping[str, Any], autopilot_cfg: Optional[Mapping[str, Any]], quest_id: str) -> Optional[str]:
        """THE gate. None when the run may go ahead (the window's slot is now held for it), else the reason it is skipped. A manual run is admitted
        without taking the slot. Never raises: a state fault admits the run (a lost window is better than a lost run)."""
        if is_manual(task):
            return None
        task_id = str(task.get("id") or task.get("task_id") or "")
        autopilot_id = str(unit.get("id") or task.get("autopilot_id") or "")
        try:
            key = self.key_of(quest_id, autopilot_id, unit, autopilot_cfg)
            record = self.state.window_record(key)
            now = self._now()
            if record and record.get("task_id") != task_id:
                taken = _parse(record.get("at"))
                if record.get("state") == "ran":
                    return self._reason(record, unit, autopilot_cfg, "already ran")
                if taken is not None and (now - taken).total_seconds() < STALE_AFTER_SECONDS:
                    return self._reason(record, unit, autopilot_cfg, "is still working")
                log.warning("autopilot window: taking over %s from task %s, which never settled", key, record.get("task_id"))
            self.state.put_window_record(key, {"task_id": task_id, "state": "started", "at": now.isoformat()})
            return None
        except Exception:  # noqa: BLE001 -- the gate must never stop a run by failing
            log.warning("autopilot window: could not read or write the window record for task %s; admitting it", task_id, exc_info=True)
            return None

    @staticmethod
    def _reason(record: Mapping[str, Any], unit: Mapping[str, Any], autopilot_cfg: Optional[Mapping[str, Any]], what: str) -> str:
        """The skip reason a person reads: capitalised full sentences, a human time in the quest's zone, no task id, no colon, no semicolon."""
        cadence = cadence_of(unit, autopilot_cfg)
        period = {"daily": "day", "weekly": "week", "monthly": "month", "quarterly": "quarter", "yearly": "year"}[cadence]
        zone = unit.get("run_timezone") or unit.get("time_zone") or (autopilot_cfg or {}).get("run_timezone")
        when = human_moment(record.get("at"), str(zone or "") or None)
        if what == "is still working":
            lead = "This autopilot is still working on its latest run" + (f", which started {when}." if when else ".")
        else:
            lead = "This autopilot already ran" + (f" {when}." if when else f" this {period}.")
        return f"{lead} It runs at most once per {period}, so what made it due waits for the next {period}. Use Run now to start an extra run."

    # --- what the run ended with -------------------------------------------------------------------------------------

    def _key_of_task(self, task_id: str) -> str:
        for key, record in self.state.window_records().items():
            if record.get("task_id") == task_id:
                return key
        return ""

    def release(self, task_id: str) -> bool:
        """The run produced nothing (skipped, cancelled, paused, waiting, dry): its slot is the window's again. True when a slot was held."""
        key = self._key_of_task(task_id) if task_id else ""
        if not key or self.state.window_record(key).get("state") == "ran":
            return False
        self.state.drop_window_record(key)
        return True

    def keep(self, task_id: str) -> bool:
        """The run produced something a person can read or act on: it is the window's run. True when a slot was held."""
        key = self._key_of_task(task_id) if task_id else ""
        if not key:
            return False
        record = self.state.window_record(key)
        self.state.put_window_record(key, {**record, "state": "ran", "at": record.get("at") or self._now().isoformat()})
        return True

    def settle(self, task_id: str, status: str, text: str = "", decision_id: str = "") -> bool:
        """The executor's word on how a run ended: any ``OUTPUT_STATUSES`` status with text or an ask keeps the window, anything else releases it."""
        has_output = str(status or "") in OUTPUT_STATUSES and bool(str(text or "").strip() or decision_id)
        return self.keep(task_id) if has_output else self.release(task_id)
