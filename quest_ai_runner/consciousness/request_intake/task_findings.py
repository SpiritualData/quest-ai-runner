"""What a queued task found out, put up for the yes of the person it was done for, so that nobody has to find it out again.

Role: a task's words can be an AI's own, so nothing in them is settled by anyone and nothing is written after it. What its work found is read from its report by the same solution that reads a chat, and
goes into the person's asks as one ask, which writes it with their yes. While one such ask is open on a quest no second one is raised, so work that runs every day never piles them up."""
from __future__ import annotations

import hashlib
import json
import logging
from typing import Any, Mapping

from quest_ai_runner.body.hands.system_operations.entries import Held
from quest_ai_runner.body.internal_context.quest.quest_specification_draft import FINDINGS_KIND, findings_to_keep
from quest_ai_runner.body.internal_context.run_store.task_result import ANSWER, DEEP, TaskResult
from quest_ai_runner.consciousness.request_intake.chat_specifications import specified_for
from quest_ai_runner.consciousness.request_intake.chat_turn import Models

log = logging.getLogger("quest-ai-runner.task_findings")
EXECUTABLE_KIND = "declared_operation"      # how Quest calls an ask that carries out one declared call once it is approved


def quest_of(client: Any, quest_id: str) -> Mapping[str, Any]:
    """What Quest says of the quest, empty where it can't be read."""
    try:
        return client.get_quest(quest_id) or {}
    except Exception:      # noqa: BLE001
        log.info("the quest %s could not be read", quest_id, exc_info=True)
        return {}


def person_behind(client: Any, *people: str, quest_id: str = "") -> str:
    """The first of ``people``, else the first owner of the quest, that is not this runner's own account. "" when none is known, which leaves the client's configured default."""
    try:
        own = str(client.own_user_id() or "")
    except Exception:      # noqa: BLE001
        own = ""
    named = next((person for person in people if person and person != own), "")
    if named or not quest_id:
        return named
    return next((str(owner) for owner in quest_of(client, quest_id).get("owner_user_ids") or () if owner and str(owner) != own), "")


def put_up(client: Any, held: Held, person: str, team_id: str = "") -> str:
    """The id of the ask that holds the call. Quest refuses it when they said no to the same findings lately."""
    executable = {"kind": EXECUTABLE_KIND, "operation": held.operation, "inputs": findings_to_keep(held.operation, held.inputs), "quest_id": held.quest_id}
    made = client.create_decision(held.words, kind=FINDINGS_KIND, quest_id=held.quest_id, assignee_user_id=person or None, team_id=team_id or None, default_on_silence="hold", executable=executable)
    return str(getattr(made, "id", "") or (made or {}).get("decision_id") or "")


def put_up_change(client: Any, held: Held, person: str, task_id: str) -> str:
    """The id of the ask that holds one change of a task with attached files, "" when Quest would not file it, so the change is not made."""
    executable = {"kind": EXECUTABLE_KIND, "operation": held.operation, "inputs": dict(held.inputs), "quest_id": held.quest_id, "task_id": task_id}
    same = json.dumps(executable, sort_keys=True, default=str)      # one ask for one change, and similar changes stay apart
    try:
        made = client.create_decision(held.words, kind="approve", quest_id=held.quest_id or None, assignee_user_id=person or None, default_on_silence="hold",
                                      executable=executable, dedupe_key="task-files:" + hashlib.sha256(same.encode()).hexdigest()[:32])
        return str(getattr(made, "id", "") or (made or {}).get("decision_id") or "")
    except Exception:      # noqa: BLE001
        log.warning("a change of task %s could not be put up for a yes", task_id, exc_info=True)
        return ""


def waits_already(client: Any, quest_id: str) -> bool:
    """Whether findings on this quest wait for a yes already."""
    try:
        return any(row.get("kind") == FINDINGS_KIND for row in client.list_open_decisions_for_quest(quest_id) or ())
    except Exception:      # noqa: BLE001
        log.info("the open asks of quest %s could not be read", quest_id, exc_info=True)
        return False


def put_up_findings(client: Any, models: Models, quest_id: str, words: str, meta: Mapping[str, Any], result: TaskResult) -> bool:
    """Whether what the finished run found is put up. A run that was stopped or waits for somebody puts up nothing, and nothing here fails the task."""
    report = "\n\n".join(text for text in (*(str(run.output or "") for run in result.deep_results), str(result.text or "")) if text.strip())
    if result.kind not in (ANSWER, DEEP) or not quest_id or not report or waits_already(client, quest_id):
        return False
    quest = quest_of(client, quest_id)
    person = person_behind(client, str(meta.get("requester_user_id") or ""), str(meta.get("task_owner_user_id") or ""), quest_id=quest_id)
    specified = specified_for(quest_id, client, models.vendor, models.reading_tiers(), str(quest.get("name") or ""), str(quest.get("outcome") or ""),
                              hold=lambda held: put_up(client, held, person, str(quest.get("team_id") or "")), found=True)
    return bool(specified is not None and specified.settle({"words": words, "by": "ai", "report": report}, "settled_offered"))
