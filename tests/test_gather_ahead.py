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


# ---- a read gathered ahead is not read again ------------------------------------------------------------------------------------------------------------

def schedule_tool(seen):
    """``get_schedule`` as the standard tool declares it: a ``day`` that is today when left out."""
    def handler(args, ctx):
        seen.append(dict(args))
        return ToolResult(ok=True, text=f"schedule for {args.get('day') or 'today'}")
    return ToolSpec(name="get_schedule", description="d", mutates=False, handler=handler,
                    parameters={"type": "object", "properties": {"day": {"type": "string", "default": "today"}}})


def turn_with(confirmed):
    from types import SimpleNamespace
    return SimpleNamespace(_ctx_meta={}, quest_id=None, practiced_direct_outcome=confirmed)


def test_a_declared_read_takes_the_arguments_the_direct_path_already_filled_and_no_others():
    tools = registry(schedule_tool([]))
    orch = type("Orch", (), {"tools": tools})()
    confirmed = {"direct": False, "candidate": "get_schedule", "calls": [{"call": "get_schedule", "arguments": {"day": "tomorrow", "invented": "x"}},
                                                                          {"call": "create_quest_goal", "arguments": {"title": "t"}}]}
    step = {"kind": "read", "name": "get_schedule", "args": {}}
    assert [s["args"] for s in turn_gathers(orch, confirmed, step)] == [{"day": "tomorrow"}]
    assert [s["args"] for s in turn_gathers(orch, None, step)] == [{}]                              # no direct path this turn: as before
    twice = {"calls": [{"call": "get_schedule", "arguments": {"day": "tomorrow"}}, {"call": "get_schedule", "arguments": {"day": "tomorrow"}}]}
    assert len(turn_gathers(orch, twice, step)) == 1                                              # the same call is not run twice


def turn_gathers(orch, confirmed, step):
    return turn_pathways.fill_declared(orch, turn_with(confirmed), step)


def test_the_planner_asking_for_the_read_that_was_gathered_ahead_gets_the_receipt_not_a_second_read(monkeypatch, schedule_is_near):
    seen = []
    monkeypatch.setattr(turn_pathways, "confirmed_arguments", lambda rs, name: [{"day": "tomorrow"}] if name == "get_schedule" else [])
    again = {"action": "tool", "user_intent": "ask", "rationale": "read it", "tool_calls": [{"name": "get_schedule", "args": {"day": "tomorrow"}}], "pending_read": []}
    orch, provider = build([again, ANSWER], tools=registry(schedule_tool(seen)), muscle_memory_enabled=False, gather_ahead_enabled=True)
    orch.run(SCHEDULE_REQUEST)
    assert seen == [{"day": "tomorrow"}]                                                          # once, by gathering ahead
    assert "schedule for tomorrow" in provider.plan_prompts[0] and "get_schedule" in provider.plan_prompts[0]
    assert any("ALREADY SUCCEEDED" in prompt for prompt in provider.plan_prompts[1:])


def test_a_parameter_left_out_and_the_same_parameter_given_as_its_default_are_one_call(monkeypatch, schedule_is_near):
    seen = []
    monkeypatch.setattr(turn_pathways, "confirmed_arguments", lambda rs, name: [])
    again = {"action": "tool", "user_intent": "ask", "rationale": "read it", "tool_calls": [{"name": "get_schedule", "args": {"day": "today"}}], "pending_read": []}
    orch, _ = build([again, ANSWER], tools=registry(schedule_tool(seen)), muscle_memory_enabled=False, gather_ahead_enabled=True)
    orch.run(SCHEDULE_REQUEST)
    assert seen == [{}]                                                                           # gathered ahead with no day; the planner's "today" is the same read


def test_a_read_for_another_day_still_runs(monkeypatch, schedule_is_near):
    seen = []
    monkeypatch.setattr(turn_pathways, "confirmed_arguments", lambda rs, name: [])
    other = {"action": "tool", "user_intent": "ask", "rationale": "read it", "tool_calls": [{"name": "get_schedule", "args": {"day": "tomorrow"}}], "pending_read": []}
    orch, _ = build([other, ANSWER], tools=registry(schedule_tool(seen)), muscle_memory_enabled=False, gather_ahead_enabled=True)
    orch.run(SCHEDULE_REQUEST)
    assert seen == [{}, {"day": "tomorrow"}]


def test_a_data_operation_read_ahead_is_named_like_one_read_in_the_loop():
    from quest_ai_runner.intelligence.subconscious.neural_pathways.turn_pathways import ahead_locator
    assert ahead_locator('read {"query": {"operation": "get_insights", "args": {"quest_id": "q1"}}}') == "operation(get_insights)"
    assert ahead_locator('list_quest_goals {"quest_id": "q1"}') == 'ahead:list_quest_goals {"quest_id": "q1"}'
