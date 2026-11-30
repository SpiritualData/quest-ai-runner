"""``failed_tasks``: tasks on this quest that ended in failure since this reader last looked.

A failed task used to reach an autopilot only when it was that autopilot's OWN previous run (the "last run" block). A task a
person delegated, or one another autopilot started, could fail and sit there until someone opened the quest, unless the
standing instructions said "check failed tasks". As a source it reaches every reader of the quest with no instruction at all.

Card-scoped (never judged), not an ask (nothing is owed a reply; a retry is new work), watermarked per reader like every
source. A failure that a later run of the same autopilot or the same title already got past is left out: it recovered.
"""
from __future__ import annotations

from typing import Any, Dict, List, Sequence

from quest_ai_runner.body.intake_sources.context_sources_base import _BaseSource
from quest_ai_runner.body.intake_sources.context_update_state import CollectRequest
from quest_ai_runner.body.intake_sources.context_update_types import ContextUpdate, _as_utc, log

MAX_FAILURE_CHARS = 600


def _when(task: Dict[str, Any]):
    return _as_utc(task.get("worked_at") or task.get("updated_at") or task.get("created_at"))


def _label(task: Dict[str, Any]) -> str:
    return " ".join(str(task.get("title") or task.get("text") or "a task").split())[:160]


def _series(task: Dict[str, Any]) -> str:
    return str(task.get("autopilot_id") or "") or _label(task).lower()


class FailedTasksSource(_BaseSource):
    name = "failed_tasks"
    describes = "tasks on this quest that ended in failure since you last looked, unless a later run got past them"
    judge_relevance = False
    tracks_asks = False

    def collect(self, request: CollectRequest) -> Sequence[ContextUpdate]:
        lister = getattr(request.client, "list_tasks", None)
        if not callable(lister) or not request.card_id:
            return []
        key = f"tasks:{request.card_id}"   # the same cached read the notes source makes
        if key not in request.cache:
            try:
                request.cache[key] = list(lister(goal_id=request.card_id, without_progress=True) or [])
            except Exception as e:  # noqa: BLE001 -- history is context, never a reason to fail
                log.info("context updates: could not read tasks for %s (%s)", request.card_id, e)
                request.cache[key] = []
        tasks = [t for t in request.cache[key] if isinstance(t, dict)]
        latest_done: Dict[str, Any] = {}
        for t in tasks:
            if str(t.get("status") or "").lower() == "done" and _when(t):
                s = _series(t)
                latest_done[s] = max(latest_done.get(s, _when(t)), _when(t))
        failed = []
        for t in tasks:
            when = _when(t)
            if str(t.get("status") or "").lower() != "failed" or when is None:
                continue
            if request.since and when <= request.since:
                continue
            recovered = latest_done.get(_series(t))
            if recovered and recovered > when:
                continue
            failed.append((when, t))
        failed.sort(key=lambda p: p[0], reverse=True)
        out: List[ContextUpdate] = []
        for when, t in failed:   # no cap of its own: the bundle cap holds the rest for the next run
            reason = " ".join(str(t.get("result") or t.get("error") or "no reason was recorded").split())
            if len(reason) > MAX_FAILURE_CHARS:
                reason = reason[:MAX_FAILURE_CHARS].rstrip() + " [cut; the full result is on the task]"
            label = _label(t)
            out.append(ContextUpdate(
                source=self.name,
                kind="failed task",
                item_id=str(t.get("id") or t.get("task_id") or ""),
                title=f"A task on this quest failed: {label}",
                body=f"{label}\n      Why it failed: {reason}",
                excerpt=label,
                occurred_at=when,
                location=request.card_label or "this quest",
                how_to_respond=("if it bears on your work, fix its cause or start it again (create_task), or say why it is "
                                "left; do not redo what a later run already finished"),
                needs_response=False,
                raw={"status": "failed", "autopilot_id": str(t.get("autopilot_id") or "")},
            ))
        request.account(len(tasks), "" if out else "no task failed since the last look")
        return out
