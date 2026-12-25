"""Three production findings on the Quest chat (eval run of 2026-11-08), offline.

1. A reply must not deny a change a deferred run's write receipt proves landed, even when the goal verifier judged the run "not met"
   (it added a goal where a workflow was asked for): the record marks that run failed, the receipt flag still proves the write.
2. A question for the person who is typing to us is asked in the reply; a decision-request is for someone not in the conversation.
3. The quest-data write-surface instruction names tools; a rung that declares it has none is not told to use them.
"""
from types import SimpleNamespace
from typing import Any, Dict

from hubofhubs.api import DeepResult
from quest_ai_runner.consciousness.judgment_calls import blocked_ask
from quest_ai_runner.body.configuration.orchestrator_types import OrchestratorConfig
from hubofhubs.api import ModelRegistry

from .conftest import StubProvider, StubRetrieval

DENIAL = "Nothing has been changed yet, and I have no tool here that writes to a quest."
RUN_ACCOUNT = "Added the goal Thursday office hour (weekly check-in) to the 1000 subscribers quest."


class OneResultRunner:
    def __init__(self, **fields):
        self.fields = fields

    def run_goal(self, *, goal, brief, model=None, max_turns=None):
        return DeepResult(**self.fields)


class RecordingSink:
    def __init__(self):
        self.filed = []

    def escalate(self, escalation, *a, **k):
        self.filed.append(escalation)
        return "dec_1"


def blocked_verdict():
    return {"blocker": "needs_person", "question": "Should it stay due today or move to the 15th?"}


def test_blocked_question_for_the_person_in_the_chat_is_asked_inline_not_filed():
    sink = RecordingSink()
    orch = SimpleNamespace(escalation=sink, _concise_decision_summary=lambda q: q)
    res = SimpleNamespace(output="", decision_id=None, observations=[], observations_reported=False, coverage=None)
    meta = {"live_user_turn": True, "asker_user_id": "u1", "participants": [{"user_id": "u1", "name": "Joshua"}]}
    filed = blocked_ask.file_blocked_ask(orch.escalation, orch._concise_decision_summary, None, meta, res, blocked_verdict(), question="Should it stay due today or move to the 15th?")
    assert filed is False
    assert sink.filed == []
    assert res.decision_id is None
    assert res.output == "Should it stay due today or move to the 15th?"


def test_blocked_question_with_nobody_attending_is_still_filed():
    sink = RecordingSink()
    orch = SimpleNamespace(escalation=sink, _concise_decision_summary=lambda q: q)
    res = SimpleNamespace(output="", decision_id=None, observations=[], observations_reported=False, coverage=None)
    meta = {"live_user_turn": False, "asker_user_id": "u1", "participants": [{"user_id": "u1", "name": "Joshua"}]}
    assert blocked_ask.file_blocked_ask(orch.escalation, orch._concise_decision_summary, None, meta, res, blocked_verdict(), question="Which source?") is True
    assert len(sink.filed) == 1


def test_blocked_question_for_a_teammate_is_filed_even_in_a_live_chat():
    sink = RecordingSink()
    orch = SimpleNamespace(escalation=sink, _concise_decision_summary=lambda q: q)
    res = SimpleNamespace(output="", decision_id=None, observations=[], observations_reported=False, coverage=None)
    meta = {"live_user_turn": True, "asker_user_id": "u1",
            "participants": [{"user_id": "u1", "name": "Joshua"}, {"user_id": "u2", "name": "Zee"}]}
    verdict = dict(blocked_verdict(), asked_of="member", member_ref="Zee")
    assert blocked_ask.file_blocked_ask(orch.escalation, orch._concise_decision_summary, None, meta, res, verdict, question="Can you send the file?") is True
    assert len(sink.filed) == 1
