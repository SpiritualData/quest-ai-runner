"""A deep run is for files, code, long research or many steps. A change to the person's Quest records that a registered tool performs is planned as
tool steps: the planner's structured deep_target and the tool set decide, never a word of the request (hard rule #3)."""
from quest_ai_runner.body.configuration.orchestrator_types import OrchestratorConfig
from hubofhubs.api import ModelRegistry
from quest_ai_runner.world.tools import tool_guards
from quest_ai_runner.world.tools.tools import ToolRegistry, ToolResult, ToolSpec

from .conftest import StubProvider, StubRetrieval

RAN = []


def spec(name, mutates):
    def handler(args, ctx):
        RAN.append((name, args))
        return ToolResult(ok=True, text=f"{name} ok")
    return ToolSpec(name=name, description="d", mutates=mutates, handler=handler)


def deep(target="quest_data"):
    return {"action": "deep", "goal": "set up the reminder", "deep_brief": "b", "deep_target": target, "user_intent": "act", "rationale": "act", "pending_read": []}


LIST = {"action": "tool", "tool_calls": [{"name": "list_quest_workflows", "args": {}}], "user_intent": "act", "rationale": "read first", "pending_read": []}
WRITE = {"action": "tool", "tool_calls": [{"name": "create_quest_workflow", "args": {"title": "Monday check"}}], "user_intent": "act", "rationale": "write", "pending_read": []}
DONE = {"action": "answer", "user_intent": "act", "rationale": "done", "pending_read": []}


def registry():
    return ToolRegistry([spec("list_quest_workflows", False), spec("create_quest_workflow", True)])


def answered(**over):
    return {"action": "answer", "user_intent": "act", "rationale": "describe", "pending_read": [], **over}


def overseer_provider(plans, signal="escalate_deep"):
    return StubProvider(plans)


def test_mutating_tool_ran_reads_the_receipts():
    reg = registry()
    assert tool_guards.mutating_tool_ran([{"locator": "tool:create_quest_workflow"}], reg)
    assert not tool_guards.mutating_tool_ran([{"locator": "tool:list_quest_workflows"}, {"locator": "x"}], reg)


def test_a_run_the_planner_still_asks_for_after_the_hand_back_is_not_dropped():
    """A host with a write tool but none for this change (a quest field, a collection's shape): the second choice stands, so the change is not lost."""
    from types import SimpleNamespace

    from quest_ai_runner.world.tools import tool_guards

    registry = SimpleNamespace(all=lambda: [SimpleNamespace(mutates=True)])
    still = SimpleNamespace(deep_target="quest_data", deep_subtasks=None, action="answer", deferred_deep={"goal": "write the preferences"})
    assert tool_guards.escalation_route(still, "act", registry, True, False) == tool_guards.ROUTE_DEEP
    assert tool_guards.escalation_route(still, "act", registry, False, False) == tool_guards.ROUTE_TOOL
    assert tool_guards.escalation_route(still, "act", registry, True, True) == tool_guards.ROUTE_INLINE
    answered = SimpleNamespace(deep_target="quest_data", deep_subtasks=None, action="answer", deferred_deep=None)
    assert tool_guards.escalation_route(answered, "act", registry, True, False) == tool_guards.ROUTE_INLINE
