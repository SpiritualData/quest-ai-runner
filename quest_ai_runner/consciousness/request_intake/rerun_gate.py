"""The failed-task automated rerun gate: at most two automated reruns of a Quest task that failed, then an ask.

WHY. A task whose run is killed (the lane restarts, the process runs out of memory) is left ``in_progress``, and the poller
hands it back to the queue on its next start (``Poller._recover_orphans``). Nothing limited that: one task was re-queued and
restarted from scratch dozens of times in a week. Joshua's rule (2026-12-01): a failed task gets at most TWO automated reruns
(the original run plus two). After that the runner does not run it again; it asks the person who created the task, and only
their approval runs it once more.

ONE GATE. Every path that re-queues a failed task on the runner's own initiative goes through ``admit_automated_rerun``; today
that is abandoned-``in_progress`` recovery, and a future automatic retry of a failed task must call it too. A continuation of
a task that did not fail (an automatic follow-up round, a usage-limit or outage wait, a person's pause or "Start now") is not
an automated rerun of a failed task and is never counted here.

WHAT THE GATE DOES.
  * Under the limit: count the rerun in the lane's state file (a restart cannot reset it), put a short note on the task's
    progress feed (why it is re-run, which rerun of how many, when), and re-queue the SAME task id. The rerun is told all of
    that through ``earlier_run_block`` (``executor_contracts.py``), so it continues instead of starting blind.
  * At the limit: raise a decision-request (``default_on_silence="hold"``) for the person who created the task, and park the
    task at ``needs_you`` so no lane picks it up. The ask is NOT linked to the task (no ``decision_id`` on the task): Quest
    resumes a linked ``needs_you`` task by creating a NEW child task when its ask is approved, and the rule is that the same
    task runs again. ``settle_asks`` reads the answer on each housekeeping pass instead.
  * Approve: the same task id goes back to the queue with its count at 0. Decline, a pass, or the ask withdrawn: the task is
    dismissed (``cancelled``, Quest's "Dismiss" status for a task, terminal). Silence (open, expired, or an automatic
    resolution): the task stays on hold.
"""
from __future__ import annotations

import logging
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Dict, List, Mapping, Optional

log = logging.getLogger("quest-ai-runner.rerun_gate")

#: Automated reruns a failed task may have before a person decides (the original run plus this many).
MAX_AUTOMATED_RERUNS = 2
#: Quest's terminal status for a dismissed task (the backend's "Dismiss" writes ``cancelled``; ``TASK_STATUSES`` has no other).
DISMISSED_STATUS = "cancelled"
#: The status a task waits at while its ask is open: not ``queued``, so discovery never offers it to a lane.
HOLD_STATUS = "needs_you"
#: The key a rerun note travels under, on a progress event's ``data`` and on the task dict the executor runs.
NOTE_KEY = "automated_rerun"
#: The person's resolutions Quest itself reads as an approval (quest-backend ``_APPROVAL_RESOLUTIONS``). The person's own
#: structured answer, never model output.
APPROVAL_RESOLUTIONS = frozenset({"approve", "approved", "accept", "accepted", "yes", "confirm", "confirmed", "ok", "proceed",
                                  "do it", "go ahead", "run it"})
#: What abandoned-``in_progress`` recovery says about the earlier run.
KILLED_REASON = ("the runner was restarted or stopped (for example killed or out of memory) while this task was running, "
                 "so the run never finished")


@dataclass(frozen=True)
class RerunVerdict:
    """What the gate did: ``requeued`` (rerun ``number`` of ``limit``), ``asked`` (held for a person, ``decision_id`` when the
    ask was raised) or ``failed`` (the re-queue write did not land)."""
    action: str
    number: int
    limit: int
    decision_id: str = ""


def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def note_text(note: Mapping[str, Any]) -> str:
    """The one sentence a person and the rerun both read about an automated rerun."""
    return (f"Automated rerun {note.get('number')} of {note.get('limit')}: the earlier run did not finish because "
            f"{note.get('reason')}. Re-queued {note.get('at')}.")


def rerun_note_of(task: Mapping[str, Any]) -> Optional[Dict[str, Any]]:
    """The automated-rerun note this run of ``task`` was re-queued with, or None.

    The lane puts it on the task dict itself (``NOTE_KEY``) when it holds it; otherwise it is read from the task's progress
    feed: the latest note event, provided no run has started since it (a later ``started`` event means that rerun already
    happened, and this is a new run of the task)."""
    direct = task.get(NOTE_KEY)
    if isinstance(direct, dict) and direct.get("number"):
        return dict(direct)
    found: Optional[Dict[str, Any]] = None
    for event in task.get("progress") or []:
        if not isinstance(event, dict):
            continue
        data = event.get("data") if isinstance(event.get("data"), dict) else {}
        if isinstance(data.get(NOTE_KEY), dict):
            found = dict(data[NOTE_KEY])
        elif event.get("kind") == "started":
            found = None
    return found


def approved(row: Mapping[str, Any]) -> bool:
    return str(row.get("resolution") or "").strip().lower() in APPROVAL_RESOLUTIONS


class FailedTaskRerunGate:
    """The failed-task automated rerun gate over one lane's client and state file (see the module docstring)."""

    def __init__(self, client: Any, state: Any, *, limit: int = MAX_AUTOMATED_RERUNS):
        self.client = client
        self.state = state
        self.limit = max(0, int(limit))

    # --- the gate --------------------------------------------------------------------------------------------------

    def admit_automated_rerun(self, task_id: str, reason: str, *, task: Optional[Dict[str, Any]] = None) -> RerunVerdict:
        """THE gate: every automated rerun of a failed task asks here first. Re-queues the same task when it has had fewer
        than ``limit`` automated reruns, otherwise holds it and asks the person who created it. Never raises."""
        record = self.state.rerun_record(task_id)
        done = int(record.get("count") or 0)
        if done >= self.limit:
            return self.hold_for_person(task_id, reason, task=task, count=done)
        note = {"reason": reason, "number": done + 1, "limit": self.limit, "at": utc_now()}
        # Counted BEFORE the write: a lane killed between the two errs toward asking sooner, never toward a rerun too many.
        self.state.put_rerun_record(task_id, {**record, "count": done + 1, "note": note})
        try:
            self.client.update_task(task_id, {"status": "queued"})
        except Exception as e:  # noqa: BLE001 -- the caller logs and goes on to the next task
            log.warning("rerun gate: could not re-queue task %s (%s)", task_id, e)
            return RerunVerdict("failed", done + 1, self.limit)
        self.post_note(task_id, note)
        log.warning("rerun gate: task %s re-queued, automated rerun %d of %d (%s)", task_id, done + 1, self.limit, reason)
        return RerunVerdict("requeued", done + 1, self.limit)

    def post_note(self, task_id: str, note: Dict[str, Any]) -> None:
        """Put the note on the task's progress feed: the person sees it, and any lane's rerun reads it (``rerun_note_of``)."""
        try:
            self.client.report_progress(task_id, "status", text=note_text(note), data={NOTE_KEY: note})
        except Exception:  # noqa: BLE001 -- the lane's own copy in the state file still reaches the rerun
            log.info("rerun gate: could not post the rerun note on task %s", task_id, exc_info=True)

    # --- at the limit: the ask -------------------------------------------------------------------------------------

    def hold_for_person(self, task_id: str, reason: str, *, task: Optional[Dict[str, Any]], count: int) -> RerunVerdict:
        """Park the task at ``needs_you`` and ask its creator whether it should run again."""
        task = task or self.read_task(task_id)
        record = self.state.rerun_record(task_id)
        last = record.pop("note", None) or {}
        record.update({"count": count, "ask": {"reason": reason, "decision_id": "", "at": utc_now(),
                                               "last_rerun_at": str(last.get("at") or "")}})
        self.state.put_rerun_record(task_id, record)
        decision_id = self.raise_ask(task_id, task, reason, count)
        self.put_on_hold(task_id, reason, count)
        log.warning("rerun gate: task %s reached %d automated reruns; held and asked (decision %s)",
                    task_id, count, decision_id or "not raised yet")
        return RerunVerdict("asked", count, self.limit, decision_id)

    def put_on_hold(self, task_id: str, reason: str, count: int) -> bool:
        """PATCH the task to ``needs_you`` (not pickable) and record that it is held. False when the write did not land; the
        next ``settle_asks`` tries again."""
        try:
            self.client.update_task(task_id, {
                "status": HOLD_STATUS,
                "result": (f"On hold: this task already ran {count + 1} times without finishing (the last time because "
                           f"{reason}). It will not run again automatically; its creator has been asked whether to run it "
                           "once more or dismiss it.")})
        except Exception as e:  # noqa: BLE001 -- the task is not re-queued either way
            log.warning("rerun gate: could not put task %s on hold (%s)", task_id, e)
            return False
        record = self.state.rerun_record(task_id)
        record["ask"] = {**(record.get("ask") or {}), "held": True}
        self.state.put_rerun_record(task_id, record)
        return True

    def read_task(self, task_id: str) -> Dict[str, Any]:
        """The whole task (its brief, creator, quest and team), ``{}`` when it cannot be read."""
        try:
            got = self.client.get_task(task_id, slim=False) or {}
        except Exception:  # noqa: BLE001
            log.info("rerun gate: could not read task %s", task_id, exc_info=True)
            return {}
        return dict(got.get("task") or got) if isinstance(got, dict) else {}

    def creator_of(self, task: Mapping[str, Any]) -> str:
        """Who the ask goes to: the task's creator (``created_by``), else its owner (``user_id``), else its quest's owner,
        skipping this runner's own account (an autopilot-created task names the lane as creator). "" when none is known,
        which leaves the client's configured default assignee."""
        own = ""
        try:
            own = str(self.client.own_user_id() or "")
        except Exception:  # noqa: BLE001
            own = ""
        candidates = [str(task.get("created_by") or ""), str(task.get("user_id") or "")]
        quest = str(task.get("quest_id") or task.get("goal_id") or "")
        for person in candidates:
            if person and person != own:
                return person
        if quest:
            try:
                owners = (self.client.get_quest(quest) or {}).get("owner_user_ids") or []
            except Exception:  # noqa: BLE001
                owners = []
            for person in (str(o) for o in owners):
                if person and person != own:
                    return person
        return ""

    def ask_text(self, task_id: str, task: Mapping[str, Any], reason: str, count: int, last_rerun_at: str = "") -> str:
        title = " ".join(str(task.get("title") or task.get("text") or task.get("description") or "").split())[:300]
        named = f'"{title}" ({task_id})' if title else task_id
        return (
            f"Should Quest AI Runner run this task again?\n\n"
            f"Task: {named}.\n\n"
            f"What happened: it has run {count + 1} times without finishing, once as asked and {count} more times "
            f"automatically (automated rerun {count} of {self.limit} was the last one allowed"
            f"{', re-queued ' + last_rerun_at if last_rerun_at else ''}). Each time it was interrupted before it was "
            f"done; the last time because {reason}. Running it now would need another automated rerun, so it waits "
            f"for you.\n\n"
            f"If you approve: this same task goes back in the queue and runs once more, told that earlier runs were "
            f"interrupted so it continues from where they stopped. Its automated rerun count starts again at 0. "
            f"No new task is created.\n\n"
            f"If you decline: the task is dismissed (closed as cancelled) and is not run again.\n\n"
            f"Until you answer, the task stays on hold and the AI does not run it.")

    def raise_ask(self, task_id: str, task: Mapping[str, Any], reason: str, count: int) -> str:
        """Raise the ask (one open per task, by ``dedupe_key``) and record its id. "" when it could not be raised; the next
        ``settle_asks`` tries again."""
        quest = str(task.get("quest_id") or task.get("goal_id") or "") or None
        kwargs = dict(kind="approve", assignee_user_id=self.creator_of(task) or None, default_on_silence="hold",
                      team_id=str(task.get("team_id") or "") or None, dedupe_key=f"qar-rerun-gate:{task_id}",
                      why_only_you="You created this task, so only you can say whether it is still worth running.")
        decision_id = ""
        for quest_id in ([quest, None] if quest else [None]):
            try:
                text = self.ask_text(task_id, task, reason, count, str((self.state.rerun_record(task_id).get("ask") or {})
                                                                        .get("last_rerun_at") or ""))
                got = self.client.create_decision(text, quest_id=quest_id, **kwargs)
                decision_id = str(getattr(got, "id", "") or (got or {}).get("decision_id") or (got or {}).get("id") or "")
                if decision_id:
                    break
            except Exception as e:  # noqa: BLE001 -- retried on the next settle pass
                log.warning("rerun gate: could not raise the ask for task %s (%s)", task_id, e)
        record = self.state.rerun_record(task_id)
        ask = dict(record.get("ask") or {"reason": reason, "at": utc_now()})
        ask["decision_id"] = decision_id
        record["ask"] = ask
        self.state.put_rerun_record(task_id, record)
        return decision_id

    # --- the answer ------------------------------------------------------------------------------------------------

    def settle_asks(self) -> List[str]:
        """Act on the person's answer to every ask this gate holds a task on. Returns the task ids it settled. Never raises."""
        settled: List[str] = []
        for task_id, record in self.state.rerun_records().items():
            ask = record.get("ask")
            if not isinstance(ask, dict):
                continue
            try:
                if self.settle_one(task_id, record, ask):
                    settled.append(task_id)
            except Exception:  # noqa: BLE001 -- one bad row never blocks the others
                log.warning("rerun gate: could not settle the ask for task %s", task_id, exc_info=True)
        return settled

    def settle_one(self, task_id: str, record: Dict[str, Any], ask: Dict[str, Any]) -> bool:
        decision_id = str(ask.get("decision_id") or "")
        reason, count = str(ask.get("reason") or KILLED_REASON), int(record.get("count") or 0)
        if not ask.get("held") and not self.put_on_hold(task_id, reason, count):
            return False
        if not decision_id:
            self.raise_ask(task_id, self.read_task(task_id), reason, count)
            return False
        row = self.client.get_decision(decision_id)
        if not isinstance(row, dict):
            return False                     # unreadable now: try again next pass
        status = str(row.get("status") or "").strip().lower()
        if status == "open":
            # Silence holds, unless the person already settled the task itself (ran it, closed it) from the task page:
            # then the question is moot and is taken back.
            current = self.client.get_task(task_id) or {}
            now = str((current.get("task") or current).get("status") or "").strip().lower() if isinstance(current, dict) else ""
            if now and now != HOLD_STATUS:
                try:
                    self.client.withdraw_decision(decision_id)
                except Exception:  # noqa: BLE001 -- the ask is only left open; the task is the person's now
                    log.info("rerun gate: could not withdraw ask %s", decision_id, exc_info=True)
                self.state.drop_rerun_record(task_id)
                log.info("rerun gate: task %s was moved to %r by hand; its ask %s is withdrawn", task_id, now, decision_id)
                return True
            return False
        if status == "expired" or row.get("auto_resolved"):
            # Nobody answered: the task stays on hold (needs_you, never queued). The person can still run or close it.
            self.state.drop_rerun_record(task_id)
            log.info("rerun gate: the ask for task %s ended unanswered (%s); the task stays on hold", task_id, status)
            return True
        if status == "resolved" and approved(row):
            # The SAME task runs again, its automated rerun count back at 0.
            self.client.update_task(task_id, {"status": "queued"})
            self.state.drop_rerun_record(task_id)
            log.info("rerun gate: task %s approved to run again (decision %s); re-queued", task_id, decision_id)
            return True
        # Declined, passed or withdrawn: dismissed, a terminal status, never pending for the AI.
        answer = str(row.get("resolution") or status or "declined")
        self.client.update_task(task_id, {"status": DISMISSED_STATUS,
                                          "result": f"Dismissed: its creator answered '{answer}' when asked whether to run "
                                                    "it again after it had run without finishing."})
        self.state.drop_rerun_record(task_id)
        log.info("rerun gate: task %s dismissed (decision %s answered %r)", task_id, decision_id, answer)
        return True

    # --- the lane's own bookkeeping --------------------------------------------------------------------------------

    def pending_note(self, task_id: str) -> Optional[Dict[str, Any]]:
        """The note this lane re-queued ``task_id`` with, for its rerun to be told, or None."""
        note = self.state.rerun_record(task_id).get("note")
        return dict(note) if isinstance(note, dict) else None

    def run_ended(self, task_id: str) -> None:
        """A run of ``task_id`` ended on its own terms (reported done, failed, needs you, incomplete or cancelled): the
        failure streak is over, so its count and note are cleared. A task still held on an ask keeps its record."""
        record = self.state.rerun_record(task_id)
        if record and not isinstance(record.get("ask"), dict):
            self.state.drop_rerun_record(task_id)
