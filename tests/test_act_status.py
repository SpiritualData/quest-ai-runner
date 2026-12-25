"""Status first, then the work, then the metric before and after (``act_status``): an order that takes work beyond one reply sends
two messages in order, a question or a read-only order sends one, and a repeat finds what exists. Offline, scripted."""
from __future__ import annotations

from typing import Any, Dict, List

from hubofhubs.api import EVENT_INTERIM, EVENT_RESULT
from quest_ai_runner.consciousness.terminal.adapters_sinks import StreamSink
from quest_ai_runner.body.configuration.orchestrator_types import OrchestratorConfig
from hubofhubs.api import ModelRegistry
from quest_ai_runner.world.tools.tools import ToolRegistry, ToolResult
from quest_ai_runner.world.tools.tools_status import ToolStatus

from .conftest import StubProvider, StubRetrieval
from .test_tools import make_spec

GOAL = "- g1 [open] due 2026-12-01 (month) for Sam: Launch the app release | Done when: 100 installs. Current value: {value}."


def registry(state: Dict[str, Any], writes: List[Dict[str, Any]], *, existing: bool = False) -> ToolRegistry:
    def read(args, ctx):  # noqa: ARG001
        return ToolResult(ok=True, text="1 matching goals on quest q1\n" + GOAL.format(value=state["value"]))

    def write(args, ctx):  # noqa: ARG001
        if existing:
            return ToolResult(ok=True, status=ToolStatus.NOOP, text="The weekly check-in is already on the quest")
        writes.append(args)
        state["value"] = args["value"]
        return ToolResult(ok=True, text="Updated the goal")

    props = {"type": "object", "properties": {"quest_id": {"type": "string"}, "value": {"type": "string"}}}
    return ToolRegistry([make_spec("list_quest_goals", handler=read, mutates=False, parameters=props),
                         make_spec("update_goal", handler=write, mutates=True, parameters=props)])


def act_plan(intent: str, *calls: Dict[str, Any], rationale: str = "Update the goal now") -> Dict[str, Any]:
    return {"action": "tool", "rationale": rationale, "user_intent": intent, "tool_calls": list(calls)}


READ = {"name": "list_quest_goals", "args": {"quest_id": "q1"}}
WRITE = {"name": "update_goal", "args": {"quest_id": "q1", "value": "15"}}


WORKFLOW_THERE = {"workflowId": "qwf_1", "title": "Weekly check-in: Thursday office hour", "steps": [{
    "stepId": "s1", "status": "pending", "timing": {"kind": "window", "startsAt": "2026-11-12T08:00:00+00:00", "endsAt": "2026-11-13T07:59:00+00:00",
                                                   "repeat": {"freq": "weekly", "interval": 1, "byWeekday": [3]}},
    "window": {"startsAt": "2026-11-12T08:00:00+00:00", "endsAt": "2026-11-13T07:59:00+00:00"}}]}


def test_the_workflow_listing_rows_carry_the_quests_plain_name():
    from quest_ai_runner.body.hands.quest_operations import tools_quest_workflows as ops
    from quest_ai_runner.world.tools.tools import ToolContext
    from .test_create_quest_workflow_tool import PRODUCTION_SHAPED, ListingClient

    class Named(ListingClient):
        def get_my_quest(self, quest_id):
            return {"state": {"outcome": "Launch Signups: reach one thousand paying subscribers by spring"}}
    spec = ops.list_quest_workflows_spec({"QUEST_BASE_URL": "https://example.invalid", "QUEST_API_KEY": "k"}, client_factory=lambda: Named(PRODUCTION_SHAPED))
    rows = spec.handler({}, ToolContext(quest_id="q1")).data
    assert rows[0]["quest_name"] == "Launch Signups"
