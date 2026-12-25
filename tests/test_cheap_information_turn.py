"""Offline tests for the cheap information turn: a plain question answered from records spends few model calls.

Covers: the structured test for an information turn; the explanation panel built without its prose call; the goal-verifier loop skipped
(and kept on the other arm); tool arguments the tool does not have dropped for a read and refused for a write; the keyword and turn-history
context stores skipping their model filter on the cheap path.
"""
from typing import Any, Dict, List

from hubofhubs.api import OVERSEE_TOOL, Mode, with_retrieve_depth

from .conftest import StubProvider, StubRetrieval
from .explanation_support import RecordingSink, SAMPLE_EXPLANATION, ExplainingProvider
from quest_ai_runner.body.internal_context.adapters_values import PlanDecision
from quest_ai_runner.intelligence.higher_mind.long_term_memory.turn_context_store import TurnContextStore
from quest_ai_runner.body.configuration.orchestrator_types import OrchestratorConfig
from quest_ai_runner.world.tools.tools import ToolContext, ToolRegistry, ToolSpec


def information_provider():
    return ExplainingProvider(
        decisions=[{"action": "read", "reads": [{"rel_path": "README.md"}], "rationale": "look", "user_intent": "ask"},
                   {"action": "answer", "rationale": "have it", "user_intent": "ask"}],
        explanation=SAMPLE_EXPLANATION)


def make_tool(mutates: bool, seen: List[Dict[str, Any]]):
    return ToolSpec(name="list_things", description="lists", handler=lambda args, ctx: (seen.append(dict(args)) or "ok"),
                    when_to_use="x", when_not_to_use="y", mutates=mutates,
                    parameters={"type": "object", "properties": {"limit": {"type": "integer"}}})


def test_a_read_tool_drops_an_argument_it_does_not_have_and_still_reads():
    seen: List[Dict[str, Any]] = []
    result = ToolRegistry([make_tool(False, seen)]).invoke("list_things", {"limit": 3, "open_only": True}, ToolContext())
    assert result.ok and seen == [{"limit": 3}]
    assert "open_only" in result.text and "Ignored" in result.text


def test_a_tool_that_changes_something_still_refuses_an_unknown_argument():
    seen: List[Dict[str, Any]] = []
    result = ToolRegistry([make_tool(True, seen)]).invoke("list_things", {"limit": 3, "open_only": True}, ToolContext())
    assert not result.ok and seen == [] and "unknown argument" in result.text


class FilterCounting:
    def __init__(self):
        self.calls = 0

    def answer(self, messages, *, model=None, system=None):
        self.calls += 1
        return '{"cards": []}'

    def list_models(self):
        return ["m"]


def test_the_turn_history_store_skips_its_model_filter_on_the_cheap_path_and_when_there_is_no_choice(tmp_path):
    provider = FilterCounting()
    store = TurnContextStore(turns_dir=str(tmp_path / "turns"), provider=provider, model="m", max_older=2)
    for i in range(6):
        store.record(f"question about priority topic{i}", {"response": f"answer{i}"})
    store.assemble("priority topic", meta=with_retrieve_depth(None))
    assert provider.calls == 0                                 # the cheap path never filters
    store.assemble("priority topic")
    assert provider.calls >= 1                                 # six matches, two kept: the filter has a choice to make
    few = TurnContextStore(turns_dir=str(tmp_path / "few"), provider=FilterCounting(), model="m", max_older=4)
    few.record("question about priority", {"response": "a"})
    few.assemble("priority")
    assert few._provider.calls == 0                            # one match, four kept: nothing to choose between


class OverseerCounting(StubProvider):
    def __init__(self, decisions):
        super().__init__(decisions=decisions)
        self.consults = 0

    def plan(self, prompt, *, model, tool_schema):
        if (tool_schema or {}).get("name") == OVERSEE_TOOL["name"]:
            self.consults += 1
            return {"signal": "proceed", "reason": "ok"}
        return super().plan(prompt, model=model, tool_schema=tool_schema)
