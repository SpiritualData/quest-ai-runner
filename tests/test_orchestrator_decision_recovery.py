"""A deep run that needs a person is found by structure and by a judge, never by words in its output.

1. The ask THIS run filed through its own create_decision call is recorded against the task (``run_asks``); the runner reads that record, and the ask must exist.
2. A new ask somewhere on the quest is NOT assumed to be this run's (no before/after "attach the first" guess).
3. With no ask filed, the hub's Judgment Calls (stubbed here) decides whether the output needs a person and which question; the runner files it through ask_policy.file_ask.
"""
from __future__ import annotations

import json
from types import SimpleNamespace
from typing import Any, FrozenSet, List

from quest_ai_runner.body.internal_context.adapters_values import Escalation
from quest_ai_runner.consciousness.judgment_calls import run_asks
from quest_ai_runner.intelligence.mind.planner.orchestrator_understanding import UnderstandingMixin


class Sink:
    def __init__(self, existing=("dec_1",)):
        self.existing, self.raised = set(existing), []

    def escalate(self, escalation: Escalation) -> str:
        self.raised.append(escalation)
        return "dec_new"

    def decision_exists(self, decision_id):
        return decision_id in self.existing

    def standing_context_for_quest(self, quest_id):
        return "The person said: routine letters need no approval.", "Open asks:\n- Which list?"


def orch(sink):
    return SimpleNamespace(escalation=sink, real_decision_id=lambda i: UnderstandingMixin.real_decision_id(SimpleNamespace(escalation=sink), i))


def test_the_ask_this_run_filed_is_found_by_its_record(tmp_path, monkeypatch):
    monkeypatch.setenv("QAR_TOOL_LEDGER_DIR", str(tmp_path))
    start = run_asks.mark("task_1")
    run_asks.record_run_ask("task_1", "dec_1", run_id="run_a", summary="Approve the letter?")
    found = UnderstandingMixin.run_filed_ask_id(orch(Sink()), "task_1", start, "run_a")
    assert found == "dec_1"


def test_an_earlier_attempts_ask_and_another_runs_ask_are_not_this_attempts(tmp_path, monkeypatch):
    monkeypatch.setenv("QAR_TOOL_LEDGER_DIR", str(tmp_path))
    run_asks.record_run_ask("task_1", "dec_1", run_id="run_a")
    start = run_asks.mark("task_1")
    assert UnderstandingMixin.run_filed_ask_id(orch(Sink()), "task_1", start, "run_a") is None
    run_asks.record_run_ask("task_1", "dec_1", run_id="run_other")
    assert UnderstandingMixin.run_filed_ask_id(orch(Sink()), "task_1", start, "run_a") is None


def test_a_recorded_ask_quest_has_no_row_for_is_no_stop(tmp_path, monkeypatch):
    monkeypatch.setenv("QAR_TOOL_LEDGER_DIR", str(tmp_path))
    run_asks.record_run_ask("task_2", "dec_gone", run_id="run_a")
    assert UnderstandingMixin.run_filed_ask_id(orch(Sink(existing=())), "task_2", 0, "run_a") is None


def test_the_guess_that_attached_the_first_new_ask_is_gone():
    assert not hasattr(UnderstandingMixin, "find_new_decision_id")


class FakeOrch:
    """Just what judge_needs_person uses; the model is a stub that answers the hub's view prompts."""
    registry = SimpleNamespace(resolve_role=lambda role: "fast-model")
    get_provider_for_model = staticmethod(lambda model: "provider")

    def __init__(self, sink):
        self.escalation = sink
        self.standing_context_for = lambda quest_id: UnderstandingMixin.standing_context_for(self, quest_id)


def stub_model(monkeypatch, replies):
    from quest_ai_runner.intelligence.mind.planner import orchestrator_understanding as ou
    seen = []

    def fake(provider, messages, **kw):
        prompt = messages[0]["content"]
        seen.append(prompt)
        if "Write the ONE question" in prompt:
            return json.dumps({"question": "May the letter go to the board?"})
        for marker, (pick, quote) in replies.items():
            if marker in prompt:
                return json.dumps({"pick": pick, "quote": quote})
        return json.dumps({"pick": "ABSTAIN", "quote": ""})
    monkeypatch.setattr(ou, "answer_with_reasoning", fake)
    return seen


def test_the_judge_files_the_question_when_the_output_needs_a_person(monkeypatch):
    seen = stub_model(monkeypatch, {"OUTPUT:": ("person", "I need the signer's approval")})
    got = UnderstandingMixin.judge_needs_person(FakeOrch(Sink()), "Drafted the letter. I need the signer's approval before sending.", "send the letter", "q1", "u1")
    assert got["person_needed"] and got["question"] == "May the letter go to the board?" and got["decision"] == "ask"
    joined = "\n".join(seen)
    assert "routine letters need no approval" in joined and "Which list?" in joined and "send the letter" in joined   # standing answers, open asks and the brief reach the views


def test_the_judge_says_no_person_for_finished_work_and_never_raises(monkeypatch):
    stub_model(monkeypatch, {"OUTPUT:": ("done", "Sent the letter")})
    assert not UnderstandingMixin.judge_needs_person(FakeOrch(Sink()), "Sent the letter to the board.", "b", "q1")["person_needed"]
    from quest_ai_runner.intelligence.mind.planner import orchestrator_understanding as ou

    def boom(*a, **k):
        raise RuntimeError("down")
    monkeypatch.setattr(ou, "answer_with_reasoning", boom)
    assert not UnderstandingMixin.judge_needs_person(FakeOrch(Sink()), "I need approval.", "b", "q1")["person_needed"]


def test_create_decision_records_the_ask_against_the_task_and_run(tmp_path, monkeypatch):
    """The structural link: the worker's own tool call records the ask it filed, keyed by the task, carrying the run id."""
    from quest_ai_runner.body.hands.quest_operations.tools_quest_ops import create_decision_spec
    from quest_ai_runner.world.tools.tools import ToolContext
    env = {"QAR_TOOL_LEDGER_DIR": str(tmp_path)}

    class Client:
        def list_open_decisions_for_quest(self, quest_id):
            return []

        def list_assignable_members(self, quest_id):
            return []

        def create_decision(self, summary, **kw):
            return {"decision_id": "dec_77"}

    ctx = ToolContext(user_id="u1", task_id="task_9", meta={"asker_user_id": "u1", "quest_id": "quest_1", "run_id": "run_9"})
    start = run_asks.mark("task_9", env)
    result = create_decision_spec(env, client_factory=Client).handler({"summary": "Approve the letter?", "quest_id": "quest_1"}, ctx)
    assert result.ok
    rows = run_asks.run_asks_since("task_9", start, run_id="run_9", env=env)
    assert [r["decision_id"] for r in rows] == ["dec_77"]
    assert run_asks.run_asks_since("task_9", start, run_id="run_other", env=env) == []
