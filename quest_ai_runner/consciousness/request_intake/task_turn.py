"""One queued task run through the hub's request flow, and what it came to.

Role: the task's brief is the request's words. The flow decides what to do with them; this module gives it the operations, the host and the limits of a task,
and reads the finished record into the result the executor reports. Verifying a goal and going on with it happen inside the worker operation."""
from __future__ import annotations

import logging
from dataclasses import dataclass, replace
from typing import Any, Optional, Tuple

from hubofhubs.api import (
    Asked, Decision, Limits, Parts, Reader, Response, parts_for_tiers, request_flow_STOPPED_BY_PERSON, request_flow_Step, respond_to_request)

from quest_ai_runner.body.hands.system_operations.entries import Means, Turn
from quest_ai_runner.body.hands.system_operations.goal_worker import GoalWorker
from quest_ai_runner.body.hands.system_operations.lean import LeanOperations
from quest_ai_runner.body.hands.system_operations.quest_operations import QuestOperations
from quest_ai_runner.body.hands.system_operations.task_operations import WORKER, TaskOperations
from quest_ai_runner.body.internal_context.run_store.task_result import ANSWER, CANCELLED, CONFIRM, DEEP, TaskResult
from quest_ai_runner.consciousness.request_intake.chat_attachments import WithAttachments, looking_with, reading_first
from quest_ai_runner.consciousness.request_intake.chat_specifications import specified_for
from quest_ai_runner.consciousness.request_intake.chat_events import note_rewrites
from quest_ai_runner.consciousness.request_intake.chat_turn import Models, tokens_of
from quest_ai_runner.consciousness.request_intake.local_time import person_clock
from quest_ai_runner.consciousness.request_intake.task_host import TaskHost

log = logging.getLogger("quest-ai-runner.task_turn")
#: A queued task has nobody waiting on the other end: a worker's run can take hours.
TASK_LIMITS = Limits(rounds=30, seconds=6 * 3600.0, rewrites=1)


@dataclass(frozen=True)
class QueuedTask:
    """One task as the flow takes it. ``brief`` is its whole text with what a run adds to it. ``hand_first`` is a goal that goes to the worker before anything
    is decided (a resumed session, or a task whose text states the work), with no model call."""
    brief: str
    person: str = ""
    quest_id: str = ""
    about: str = ""                      # the quest and conversation the task stands in
    now: str = ""
    voice: str = ""                      # the representative's instructions
    meta: Optional[dict] = None
    hand_first: str = ""
    private_roots: Tuple[str, ...] = ()
    folder: str = ""                     # the folder the worker starts in
    attachments: Tuple[Mapping[str, Any], ...] = ()     # read before anything is decided, so an answer made without the worker has seen them
    changes_wait: bool = False           # files are attached: every change is put up for their yes


def handing_to_worker(parts: Parts, goal: str, words: str) -> Parts:
    """``parts`` whose first decision hands ``goal`` to the worker, with no model call."""
    left = [goal]

    def decide(record: Any, operations: Any) -> Decision:
        if not left:
            return parts.decide(record, operations)
        return Decision((request_flow_Step(WORKER, {"goal": left.pop()}, words),))

    return replace(parts, decide=decide)


#: The operation that puts a question, approval or step to a person.
ASK = "ask_person"
#: What an ask put by a task is judged as, and what every task's words are read with. Judged on the brief alone, a real cheap model refused each ask a task
#: needed, so a task that reached a step only a person can take could not ask for it (2026-12-31). With these it allowed 7 of 8 needed asks and 0 of 12 others.
ASK_NEEDED = "A person is asked for something without which the work ordered cannot be finished."
TASK_AGREEMENT = ("\n\n[Every task they order carries this agreement: where the work ordered cannot be finished without something only a person can do, give or decide "
                  "(a sign-in, a payment, an approval, a choice, a fact), they agree to that person being asked for it. A task that only asks for an answer or a report, "
                  "or says to file, send or change nothing, carries no such agreement.]")


def task_is_asked(parts: Parts) -> Parts:
    """``parts`` for a queued task: the task itself is the request, so handing it to the worker is asked for and is not put to the judge. An ask of a person is
    judged on whether the work can be finished without them; every other change is judged as before."""
    def not_asked_for(said: str, changes: Any, standards: Any) -> Any:
        found = [""] * len(changes)
        others = [index for index, (_, step) in enumerate(changes) if step.operation not in (WORKER, ASK)]
        asks = [index for index, (_, step) in enumerate(changes) if step.operation == ASK]
        for picked, words in ((others, said), (asks, said + TASK_AGREEMENT)):
            if not picked:
                continue
            judged = [(replace(changes[i][0], does=ASK_NEEDED), changes[i][1]) if i in asks else changes[i] for i in picked]
            for index, why in zip(picked, parts.not_asked_for(words, judged, [standards[i] for i in picked]), strict=True):
                found[index] = why
        return found

    return replace(parts, not_asked_for=not_asked_for)


def specified_of_task(task: QueuedTask, means: Means, models: Models) -> Any:
    """What is specified for the task's quest, read only: a task's words can be an AI's own, and only a person settles something. What the work
    found is put up for their yes once it is finished (``task_findings``)."""
    if not task.quest_id or means.client_factory is None:
        return None
    return specified_for(task.quest_id, means.client_factory(), models.vendor, models.reading_tiers(), reads_only=True)


def run_task(task: QueuedTask, means: Means, models: Models, host: TaskHost, worker: GoalWorker, limits: Limits = TASK_LIMITS) -> TaskResult:
    """Run ``task`` and say what it came to. A model call that fails before any work is raised, so the executor holds or fails the task and never saves it as
    an answer; one that fails after a worker ran keeps the worker's results."""
    turn = Turn(message=task.brief, meta=task.meta or {}, persona=task.voice, cancelled=host.stopped, from_files=task.changes_wait)
    quest = QuestOperations(replace(means, deep_worker=worker if worker.able else None, environment=None, ask_model=None), turn)
    system = TaskOperations(LeanOperations(quest), quest, task.folder)
    parts = task_is_asked(parts_for_tiers(models.vendor, models.resolve_tier, Reader(voice=task.voice, private_roots=task.private_roots), models.worker,
                                          models.checker))
    if task.hand_first and worker.able:
        parts = handing_to_worker(parts, task.hand_first, task.brief)
    if task.attachments:
        look = looking_with(models.vendor, models.resolve_tier(models.worker)) if models.sees_pictures else None
        system = WithAttachments(system, task.attachments, look)
        parts = reading_first(parts, task.attachments, limits.steps_at_once)
    asked = Asked(task.brief, person=task.person, subject=task.quest_id, about=task.about, now=task.now, changes_wait=task.changes_wait)
    used = tokens_of(models.vendor)

    def spent(result: TaskResult) -> TaskResult:
        now = tokens_of(models.vendor)
        return replace(result, tokens_in=now["tokens_in"] - used["tokens_in"], tokens_out=now["tokens_out"] - used["tokens_out"])

    try:
        with person_clock(task.now):
            response = respond_to_request(asked, system, parts, limits, host, specified_of_task(task, means, models))
    except Exception:
        if not worker.results:
            raise
        log.warning("the request failed after its worker ran; the worker's results are reported", exc_info=True)
        return spent(TaskResult(DEEP, deep_results=tuple(worker.results), goals=tuple(worker.goals)))
    note_rewrites(response.record)
    return spent(replace(result_of(response, worker), record=response.record))


def result_of(response: Response, worker: GoalWorker) -> TaskResult:
    """The report a finished request calls for, read from its receipts and the worker's results."""
    runs, goals = tuple(worker.results), tuple(worker.goals)
    stopped = response.stopped == request_flow_STOPPED_BY_PERSON or any(r.cancelled or r.paused for r in runs)
    if stopped:
        return TaskResult(CANCELLED, deep_results=runs, goals=goals)
    record = response.record
    others = [r for r in record.not_done() if not (runs and r.operation == WORKER)]      # a run's own results say how it went
    short = bool(others or response.stopped)
    verdict = {"reason": "; ".join(r.why for r in others) or response.stopped, "next_action": "; ".join(r.why for r in others)} if short else None
    waiting = next((r for r in record.receipts if r.state == "waiting" and r.reference), None)
    if runs and waiting and not any(r.decision_id for r in runs):
        # A card of theirs still waits beside the worker's work: the task is not done until they answer. The reply says what was done and what waits.
        return TaskResult(CONFIRM, response.text, question=response.text.strip() or waiting.why, decision_id=waiting.reference,
                          deep_results=runs, goals=goals, worked=True)
    if runs:
        done = all(r.met for r in runs)
        if done and short:
            return TaskResult(ANSWER, response.text, exit_reason="max_turns", goal_verdict=verdict, goals=goals, worked=True)
        return TaskResult(DEEP, response.text, deep_results=runs, goals=goals, worked=True)
    if waiting and not runs:
        return TaskResult(CONFIRM, response.text, question=waiting.why, decision_id=waiting.reference)
    return TaskResult(ANSWER, response.text, exit_reason="max_turns" if short else "", goal_verdict=verdict, worked=bool(record.changed()))
