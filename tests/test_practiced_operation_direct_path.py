"""The direct path (hub's ``carry_out``, wired at the top of a turn): a confirmed practiced operation is carried out itself, with the
turn's own governed tool path, and the Neural Pathways turn-end record runs for it too. Nothing here calls a model or the network."""
from quest_ai_runner.body.configuration.orchestrator_types import OrchestratorConfig
from hubofhubs.api import ModelRegistry
from quest_ai_runner.world.tools.tools import ToolRegistry, ToolResult, ToolSpec

from .conftest import StubRetrieval
from .test_muscle_memory_and_neural_pathways import ANSWER, CALLED, MemoryLog, registry

CONFIRM_SCHEDULE = ('{"operation": "get_schedule", "confidence": 0.95, "whole_request": true, '
                   '"calls": [{"call": "get_schedule", "arguments": {"day": "tomorrow"}}]}')
CONFIRM_ADD_GOAL = ('{"operation": "add_goal", "confidence": 0.95, "whole_request": true, "calls": [{"call": "create_quest_goal", "arguments": '
                    '{"quest_id": "q1", "title": "run 5k", "period": "2026_W50", "user_asked_for_this_field": "true"}}]}')
NONE = '{"operation": "", "confidence": 0.9, "whole_request": false, "calls": []}'


class ScriptedProvider:
    """A model provider whose ``answer`` replays scripted replies in order for carry_out's ``ask``, and plans with a scripted planner
    decision when the direct path does not take the turn."""

    def __init__(self, ask_replies, plan_decisions=(ANSWER,)):
        self.ask_replies = list(ask_replies)
        self.plan_decisions = list(plan_decisions)
        self.tokens_in = 0
        self.tokens_out = 0
        self.call_count = 0
        self.plan_calls = 0
        self.plan_prompts = []

    def answer(self, messages, *, model, system=None):
        self.call_count += 1
        if self.ask_replies:
            return self.ask_replies.pop(0)
        return "STUB ANSWER"

    def plan(self, prompt, *, model, tool_schema):
        self.plan_calls += 1
        self.plan_prompts.append(prompt)
        if self.plan_decisions:
            return self.plan_decisions.pop(0)
        return {"action": "answer", "rationale": "fallback"}


def order_of_starts(orch, message):
    """The order in which the turn starts the understanding's judgments and tries the direct path."""
    events = []
    start, direct = orch.start_understanding_ahead, orch._practiced_operation_fast_path
    orch.start_understanding_ahead = lambda rs: (events.append("judgments"), start(rs))[1]
    orch._practiced_operation_fast_path = lambda *a, **k: (events.append("direct"), direct(*a, **k))[1]
    orch.run(message, context_meta={"user_id": "u1"})
    return events


def test_every_stated_write_declares_it_writes_only_inside_quests_and_the_confirming_call_reads_that():
    """A request that puts an item on a calendar or in an email is beyond a write that only creates a goal: the declared scope is in the text the
    confirming call is shown for each stated write, and a confirmation that says the request goes beyond it stops the direct path with nothing run."""
    from quest_ai_runner.body.muscle_memory.standard_operations import WRITE_SCOPE, carry_out_request, standard_operations
    writes = [op for op in standard_operations() if op["property"] == "write_stated"]
    assert writes and all(WRITE_SCOPE in op["when"] for op in writes)
    prompts, ran = [], []

    def ask(prompt):
        prompts.append(prompt)
        if len(prompts) == 1:
            return ('{"operation": "place_goal_at_time", "confidence": 0.9, "whole_request": false, "calls": []}')
        return '{"beyond": "a calendar block"}'

    def run_step(call, arguments):
        ran.append(call)
        return {"ok": True, "text": "- q_fit: Sub-50 10K", "data": {}}

    outcome = carry_out_request("Put a 30 minute check-in on my calendar for Friday at 5pm.", None, None, ask, run_step, recall="wording")
    assert outcome["direct"] is False
    assert "another target for the item (a calendar" in prompts[0]
    assert "create_quest_goal" not in ran


def scripted_path(monkeypatch, orch, verdict):
    """The turn's path judgment answers ``verdict`` only when the direct path asks right before writing (the earlier skip is left out, so the write gate alone is tested)."""
    asked = []
    orch._practiced_operation_fast_path, direct = (lambda *a, **k: direct(*a, **{**k, "may_write": lambda: asked.append(1) or verdict})), orch._practiced_operation_fast_path
    return asked


def test_with_no_quest_pinned_and_no_quest_settled_the_confirming_call_is_told_to_ask_and_nothing_is_written():
    """Two quests or none fit: the confirming call is told never to pick, and a write whose quest it left out is asked about instead of run."""
    from quest_ai_runner.body.muscle_memory.standard_operations import carry_out_request
    prompts, ran = [], []
    replies = ['{"operation": "add_goal", "confidence": 0.95, "whole_request": true, "calls": [{"call": "create_quest_goal", "arguments": '
               '{"title": "run 5k", "period": "2026_W50", "user_asked_for_this_field": "true"}}]}', "{}"]

    def ask(prompt):
        prompts.append(prompt)
        return replies.pop(0) if replies else "{}"

    def run_step(call, arguments):
        ran.append(call)
        return {"ok": True, "text": "- q_a: Run a 10K\n- q_b: Run a half marathon" if call == "find_quest" else "", "data": {}}

    outcome = carry_out_request("add a goal to run 5k on my running quest", None, None, ask, run_step, recall="wording")
    assert "fit more than one of theirs, or none" in prompts[0] and "never pick one" in prompts[0]
    assert "create_quest_goal" not in ran
    assert outcome.get("state") == "asking" or not outcome.get("direct"), outcome
    assert "?" in str(outcome.get("reply") or "?")


def test_with_no_quest_pinned_a_name_in_place_of_an_id_asks_which_one_and_writes_nothing():
    from quest_ai_runner.body.muscle_memory.standard_operations import carry_out_request
    moved = ('{"operation": "move_goal_to_period", "confidence": 0.95, "whole_request": true, "calls": [{"call": "update_goal", "arguments": '
             '{"goal_id": "my long run", "period": "2026_W53"}}]}')
    written = []

    def run_step(call, arguments):
        if call == "find_quest":
            return {"ok": True, "text": "- q_a: Run a 10K\n- q_b: Run a half marathon"}
        if call == "list_quest_goals":
            return {"ok": True, "text": f"- g_{arguments['quest_id']} [open] due no date (week) for Sam: Do a long run"}
        if call in ("update_goal", "complete_goal", "create_quest_goal", "add_quest_note"):
            written.append(call)
        return {"ok": True, "text": ""}

    outcome = carry_out_request("push my long run to next week", None, None, lambda prompt: moved, run_step, recall="wording")
    assert written == []
    assert outcome["state"] == "asking"
    assert outcome["reply"] == "Which goal do you mean? Do a long run (Run a 10K); Do a long run (Run a half marathon). Nothing has been changed."
