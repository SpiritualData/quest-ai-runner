"""What a queued task found out becomes one ask for the person it was done for, and nothing is written before their yes. The model is scripted, Quest is in memory."""
import json

import pytest

from quest_ai_runner.api import Means, Models, findings_to_keep
from quest_ai_runner.body.hands.system_operations.quest_operations import carry_out_approved
from quest_ai_runner.body.internal_context.run_store.task_result import ANSWER, CANCELLED, CONFIRM, TaskResult
from quest_ai_runner.consciousness.request_intake.task_findings import put_up_findings
from quest_ai_runner.intelligence.proactivity.autopilot_gates import GatesMixin
from tests.test_chat_turn import registry_for
from tests.test_quest_operations import HOME
from tests.test_quest_specifications import Settling, SpecifiedQuest, rule

FOUND = "The north gutter is what lets the water in."
REPORT = "I looked at every photo. The north gutter is what lets the water in, not the tiles."


class AskedQuest(SpecifiedQuest):
    """``SpecifiedQuest`` that takes asks and knows whose account the runner has."""

    def __init__(self):
        super().__init__()
        self.asks = []

    def own_user_id(self):
        return "runner"

    def get_quest(self, quest_id):
        return {"name": "Home", "owner_user_ids": ["runner", "ada"], "team_id": "team_1"}

    def create_decision(self, summary, **more):
        self.asks.append({"summary": summary, "status": "open", **more})
        return {"decision_id": f"ask-{len(self.asks)}"}

    def list_open_decisions_for_quest(self, quest_id):
        return list(self.asks)


def finished(quest, kind=ANSWER, meta=None, keep=(rule(FOUND, "The north gutter is what lets the water in"),)):
    vendor = Settling()
    vendor.keep = keep
    return put_up_findings(quest, Models(vendor, lambda tier: tier), HOME, "Always find the leak.", meta if meta is not None else {"requester_user_id": "sam"}, TaskResult(kind, REPORT))


def test_what_a_task_found_is_one_ask_and_the_yes_keeps_it():
    quest = AskedQuest()
    assert finished(quest) and not quest.made
    ask = quest.asks[0]
    assert (ask["assignee_user_id"], ask["team_id"], ask["quest_id"]) == ("sam", "team_1", HOME) and f"- {FOUND}" in ask["summary"] and "An AI found this out" in ask["summary"]
    held = json.loads(json.dumps(ask["executable"]))
    receipt = carry_out_approved(Means(registry=registry_for(quest), client_factory=lambda: quest), held["operation"], held["inputs"], "sam", HOME)
    assert receipt.state == "done" and FOUND in quest.records["r1"]["fields"]["knowledge"] and "person:" not in quest.records["r1"]["fields"]["knowledge"]


def test_a_second_run_asks_nothing_while_the_first_ask_waits_and_no_work_waits_for_it():
    quest = AskedQuest()
    assert finished(quest) and not finished(quest) and len(quest.asks) == 1
    gates = GatesMixin()
    gates._client = quest
    assert not gates._has_open_hold_decision(HOME)
    quest.asks.append({"kind": "approve", "status": "open"})
    assert gates._has_open_hold_decision(HOME)


def test_the_words_of_a_task_are_nobodys_rule():
    quest = AskedQuest()
    assert not finished(quest, keep=(rule("The leak is always looked for first.", "Always find the leak"),)) and not quest.asks


def test_a_run_that_was_stopped_or_waits_puts_up_nothing():
    for kind in (CANCELLED, CONFIRM):
        quest = AskedQuest()
        assert not finished(quest, kind) and not quest.asks


def test_work_nobody_asked_for_goes_to_the_owner_of_the_quest_and_never_to_the_runner_itself():
    quest = AskedQuest()
    assert finished(quest, meta={"requester_user_id": "runner", "task_owner_user_id": "runner"})
    assert quest.asks[0]["assignee_user_id"] == "ada"


def test_a_finding_that_takes_the_place_of_another_shows_which():
    edit = {"edit": {"op": "add", "table": "knowledge", "key": FOUND, "fields": {"claim": FOUND, "replaces": "r1#k1"}}, "made": ""}
    with pytest.raises(ValueError):
        findings_to_keep("keep_what_was_settled", {"edits": [edit], "lines": [FOUND]})
    assert findings_to_keep("keep_what_was_settled", {"edits": [edit], "lines": [f"{FOUND} (instead of: The tiles leak.)"]})


def test_asks_that_quest_refuses_never_fail_the_task():
    quest = AskedQuest()
    quest.create_decision = lambda *args, **more: (_ for _ in ()).throw(RuntimeError("already answered"))
    assert not finished(quest)
