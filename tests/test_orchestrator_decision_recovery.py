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


def stub_model(monkeypatch, replies):
    from quest_ai_runner.consciousness.judgment_calls import finished_work_judgment as ou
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
