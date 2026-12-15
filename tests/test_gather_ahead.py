"""Gathering ahead: before the first plan the read-only operations nearest the request in meaning run in parallel, so the planner's first plan starts with their results.

Drives ``Orchestrator.run`` with a scripted planner, a small tool registry and a stand-in for Quest's vector search; nothing here calls a model or the network."""
import time

import pytest

from quest_ai_runner.intelligence.subconscious.neural_pathways import turn_pathways
from quest_ai_runner.world.tools.tools import ToolSpec, ToolResult

from .test_muscle_memory_and_neural_pathways import ANSWER, CALLED, MemoryLog, build, registry, tool

SCHEDULE_REQUEST = "how does my day look, am I booked solid"


def near(table, delay=0.0):
    """A stand-in search: a request containing a key is near the operation it maps to."""
    def make(operations):
        def search(request, k):
            if delay:
                time.sleep(delay)
            return [{"label": label, "example": "x", "score": score} for key, (label, score) in table.items() if key in request]
        return search
    return make


@pytest.fixture
def schedule_is_near(monkeypatch):
    monkeypatch.setattr(turn_pathways, "declared_search", near({"day look": ("get_schedule", 0.8), "goals": ("list_quest_goals", 0.8), "add": ("add_goal", 0.85)}))


def goals_tool(seen):
    def handler(args, ctx):
        seen.append((dict(args), ctx.quest_id))
        return ToolResult(ok=True, text=f"goals for {ctx.quest_id}")
    return ToolSpec(name="list_quest_goals", description="d", mutates=False, handler=handler, context_args={"quest_id": "quest_id"})


def test_a_declared_read_runs_before_the_first_plan_with_no_log_and_the_planner_sees_it(schedule_is_near):
    CALLED.clear()
    orch, provider = build([ANSWER], muscle_memory_enabled=False, gather_ahead_enabled=True)
    orch.run(SCHEDULE_REQUEST)
    assert CALLED == [("get_schedule", {})]
    assert "get_schedule receipt" in provider.plan_prompts[0] and "Fetched ahead" in provider.plan_prompts[0]


def test_it_is_off_unless_asked_and_off_with_neural_pathways_off(schedule_is_near):
    CALLED.clear()
    for config in ({}, {"gather_ahead_enabled": True, "neural_pathways_enabled": False}):
        orch, _ = build([ANSWER], muscle_memory_enabled=False, **config)
        orch.run(SCHEDULE_REQUEST)
    assert CALLED == []


def test_a_read_that_needs_the_quest_is_skipped_when_the_turn_has_none_and_filled_from_the_pinned_one(schedule_is_near):
    seen = []
    tools = registry(goals_tool(seen), tool("find_quest"))
    orch, _ = build([ANSWER], tools=tools, muscle_memory_enabled=False, gather_ahead_enabled=True)
    orch.run("which goals are left")
    assert seen == []
    orch2, provider = build([ANSWER], tools=registry(goals_tool(seen), tool("find_quest")), muscle_memory_enabled=False, gather_ahead_enabled=True)
    orch2.run("which goals are left", quest_id="q1")
    assert seen == [({"quest_id": "q1"}, "q1")] and "goals for q1" in provider.plan_prompts[0]
    seen.clear()
    orch3, _ = build([ANSWER], tools=registry(goals_tool(seen), tool("find_quest")), muscle_memory_enabled=False, gather_ahead_enabled=True)
    orch3.run("which goals are left", context_meta={"quest_ids": ["q2"]})                  # a conversation pinned to one quest
    assert [args for args, _ in seen] == [{"quest_id": "q2"}]
    seen.clear()
    orch4, _ = build([ANSWER], tools=registry(goals_tool(seen), tool("find_quest")), muscle_memory_enabled=False, gather_ahead_enabled=True)
    orch4.run("which goals are left", context_meta={"quest_ids": ["q2", "q3"]})            # several quests: never one guessed
    assert seen == []


def test_a_request_whose_nearest_operation_writes_gathers_nothing(schedule_is_near):
    CALLED.clear()
    orch, _ = build([ANSWER], muscle_memory_enabled=False, gather_ahead_enabled=True)
    orch.run("add a goal and show how my day look")
    assert CALLED == []


def test_a_slow_search_is_given_up_on_and_the_turn_still_answers(monkeypatch):
    CALLED.clear()
    monkeypatch.setattr(turn_pathways, "declared_search", near({"day look": ("get_schedule", 0.9)}, delay=1.0))
    orch, _ = build([ANSWER], muscle_memory_enabled=False, gather_ahead_enabled=True, gather_ahead_search_seconds=0.05)
    started = time.monotonic()
    res = orch.run(SCHEDULE_REQUEST)
    assert res.kind == "answer" and CALLED == [] and time.monotonic() - started < 0.9


def test_what_was_gathered_from_a_declaration_is_not_recorded_as_a_step_the_turn_took(schedule_is_near):
    CALLED.clear()
    log = MemoryLog()
    orch, _ = build([ANSWER], muscle_memory_enabled=False, gather_ahead_enabled=True, pathway_log=log)
    orch.run(SCHEDULE_REQUEST, context_meta={"pathway_scope": "u1"})
    thread = getattr(orch, "pathway_thread", None)
    if thread is not None:
        thread.join(timeout=5)
    assert CALLED == [("get_schedule", {})] and log.recorded == []


def test_an_operation_whose_tool_the_turn_lacks_is_not_taken_for_a_nearer_write(monkeypatch):
    CALLED.clear()
    monkeypatch.setattr(turn_pathways, "declared_search", near({"day look": ("list_quest_notes", 0.9), "day look ": ("get_schedule", 0.8)}))
    monkeypatch.setattr(turn_pathways, "declared_search", lambda operations: (lambda request, k: [
        {"label": "list_quest_notes", "example": "x", "score": 0.9}, {"label": "get_schedule", "example": "y", "score": 0.8}]))
    orch, _ = build([ANSWER], muscle_memory_enabled=False, gather_ahead_enabled=True)
    orch.run(SCHEDULE_REQUEST)
    assert CALLED == [("get_schedule", {})]
