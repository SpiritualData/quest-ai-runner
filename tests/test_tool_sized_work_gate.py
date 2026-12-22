"""A deep run is for files, code, long research or many steps. A change to the person's Quest records that a registered tool performs is planned as
tool steps: the planner's structured deep_target and the tool set decide, never a word of the request (hard rule #3)."""
from quest_ai_runner.intelligence.mind.orchestrator import Orchestrator, OrchestratorConfig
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


def orch(provider, tools):
    config = OrchestratorConfig()
    config.overseer = False
    return Orchestrator(retrieval=StubRetrieval(), provider=provider, registry=ModelRegistry(provider), config=config, tools=tools)


def deep(target="quest_data"):
    return {"action": "deep", "goal": "set up the reminder", "deep_brief": "b", "deep_target": target, "user_intent": "act", "rationale": "act", "pending_read": []}


LIST = {"action": "tool", "tool_calls": [{"name": "list_quest_workflows", "args": {}}], "user_intent": "act", "rationale": "read first", "pending_read": []}
WRITE = {"action": "tool", "tool_calls": [{"name": "create_quest_workflow", "args": {"title": "Monday check"}}], "user_intent": "act", "rationale": "write", "pending_read": []}
DONE = {"action": "answer", "user_intent": "act", "rationale": "done", "pending_read": []}


def registry():
    return ToolRegistry([spec("list_quest_workflows", False), spec("create_quest_workflow", True)])


def test_an_act_with_a_tool_available_is_planned_as_tool_steps_not_a_deep_run():
    RAN.clear()
    provider = StubProvider([deep(), LIST, WRITE, DONE])
    res = orch(provider, registry()).run("remind me every monday morning to check the numbers")
    assert [name for name, _ in RAN] == ["list_quest_workflows", "create_quest_workflow"]
    assert res.kind != "deep"
    assert "TOOL-SIZED WORK" in provider.plan_prompts[1]


def test_the_planner_that_still_chooses_deep_after_the_note_is_not_asked_again():
    provider = StubProvider([deep(), deep(), DONE])
    res = orch(provider, registry()).run("remind me every monday morning to check the numbers")
    assert provider.plan_prompts[1].count("TOOL-SIZED WORK") == 1
    assert res is not None and sum("TOOL-SIZED WORK" in p for p in provider.plan_prompts) == len(provider.plan_prompts) - 1


def test_a_code_or_file_job_is_asked_once_and_still_escalates_when_the_planner_insists():
    RAN.clear()
    provider = StubProvider([deep("code_or_files"), deep("code_or_files"), DONE])
    orch(provider, registry()).run("fix the back button in the app")
    assert RAN == [] and sum("CHECK THE DEEP TARGET" in p for p in provider.plan_prompts) >= 1
    assert not any("TOOL-SIZED WORK" in p for p in provider.plan_prompts)


def test_guard_facts():
    from quest_ai_runner.intelligence.mind.planner.orchestrator_decisions import normalize_decision
    plan = normalize_decision(deep(), OrchestratorConfig())
    assert tool_guards.deep_is_tool_sized(plan, registry())
    assert not tool_guards.deep_is_tool_sized(plan, None)
    assert not tool_guards.deep_is_tool_sized(plan, ToolRegistry([spec("list_quest_workflows", False)]))
    plan.deep_subtasks = [{"goal": "a", "brief": "b"}, {"goal": "c", "brief": "d"}]
    assert not tool_guards.deep_is_tool_sized(plan, registry())
    assert tool_guards.deep_is_tool_sized(normalize_decision(deep(None), OrchestratorConfig()), registry())
    code = normalize_decision(deep("code_or_files"), OrchestratorConfig())
    assert tool_guards.deep_is_tool_sized(code, registry())


def answered(**over):
    return {"action": "answer", "user_intent": "act", "rationale": "describe", "pending_read": [], **over}


def test_an_order_answered_with_a_description_is_handed_back_once_to_plan_tool_steps():
    RAN.clear()
    provider = StubProvider([answered(), LIST, WRITE, DONE])
    orch(provider, registry()).run("make progress on the funnel")
    assert [name for name, _ in RAN] == ["list_quest_workflows", "create_quest_workflow"]
    assert "ORDER NOT CARRIED OUT" in provider.plan_prompts[1]


def test_a_question_back_that_only_the_person_can_answer_is_not_handed_back():
    # The planner's structured asks_first says the answer is a fact only the person holds, so no read could settle it: the question stands.
    provider = StubProvider([answered(asks_first=True)])
    orch(provider, registry()).run("make progress on the funnel")
    assert not any("ORDER NOT CARRIED OUT" in p for p in provider.plan_prompts)


def test_an_order_answered_twice_stands_and_a_question_or_decline_is_not_handed_back():
    provider = StubProvider([answered(), answered()])
    orch(provider, registry()).run("make progress on the funnel")
    assert not any("ORDER NOT CARRIED OUT" in p for p in provider.plan_prompts[:1])
    assert provider.plan_prompts[-1].count("ORDER NOT CARRIED OUT: your user_intent") <= 1
    for plan in (answered(user_intent="ask"), answered(act_declined=True), answered(reply_shape="decline")):
        provider = StubProvider([plan])
        orch(provider, registry()).run("what is the funnel?")
        assert not any("ORDER NOT CARRIED OUT" in p for p in provider.plan_prompts)
    provider = StubProvider([answered()])
    orch(provider, None).run("make progress on the funnel")
    assert not any("ORDER NOT CARRIED OUT" in p for p in provider.plan_prompts)


def overseer_provider(plans, signal="escalate_deep"):
    return StubProvider(plans)


def test_escalation_route_from_structured_facts():
    from quest_ai_runner.intelligence.mind.planner.orchestrator_decisions import normalize_decision
    route = tool_guards.escalation_route
    plan = lambda target, **extra: normalize_decision({**answered(), "deep_target": target, **extra}, OrchestratorConfig())
    assert route(plan("draft_in_chat"), "act", registry(), False, False) == "inline"
    assert route(plan("code_or_files"), "act", registry(), False, False) == "deep"
    assert route(plan("quest_data"), "act", registry(), False, False) == "tool"
    assert route(plan("quest_data"), "act", registry(), True, False) == "inline"
    assert route(plan("quest_data"), "act", registry(), False, True) == "inline"
    assert route(plan(None), "act", registry(), False, False) == "tool"
    assert route(plan(None), "ask", registry(), False, False) == "inline"   # a question is answered inline, never a background run (tool_guards.escalation_route)
    assert route(plan("quest_data"), "act", None, False, False) == "deep"
    assert route(plan("other"), "act", registry(), False, False) == "deep"


def test_a_deep_choice_for_text_the_reply_carries_is_answered_inline():
    RAN.clear()
    provider = StubProvider([deep("draft_in_chat"), DONE])
    res = orch(provider, registry()).run("create an instagram post about quest")
    assert res.kind != "deep" and RAN == []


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
