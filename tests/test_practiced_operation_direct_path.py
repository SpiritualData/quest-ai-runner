"""The direct path (hub's ``carry_out``, wired at the top of a turn): a confirmed practiced operation is carried out itself, with the
turn's own governed tool path, and the Neural Pathways turn-end record runs for it too. Nothing here calls a model or the network."""
from quest_ai_runner.intelligence.mind.orchestrator import Orchestrator, OrchestratorConfig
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


def build(ask_replies, plan_decisions=(ANSWER,), tools=None, pathway_log=None, **config):
    provider = ScriptedProvider(ask_replies, plan_decisions)
    config.setdefault("practiced_operations_recall", "wording")      # the scripted model cannot be asked, and no test touches the vector store
    cfg = OrchestratorConfig(**config)
    cfg.overseer = False
    cfg.pathway_log = pathway_log
    orch = Orchestrator(retrieval=StubRetrieval(), provider=provider, registry=ModelRegistry(provider), config=cfg, tools=tools or registry())
    return orch, provider


def test_a_direct_read_takes_one_model_call_and_never_reaches_the_planner():
    orch, provider = build([CONFIRM_SCHEDULE])
    res = orch.run("what's on my schedule tomorrow?", context_meta={"user_id": "u1"})
    assert res.exit_reason == "practiced"
    assert provider.plan_calls == 0
    assert provider.call_count == 1


def test_a_direct_write_naming_a_quest_takes_one_model_call_after_the_quests_are_read():
    orch, provider = build([CONFIRM_ADD_GOAL])
    CALLED.clear()
    res = orch.run("add a goal to run 5k on my fitness quest", context_meta={"user_id": "u1"})
    assert res.exit_reason == "practiced"
    assert provider.plan_calls == 0
    assert provider.call_count == 1
    assert [name for name, _ in CALLED] == ["find_quest", "create_quest_goal"] and CALLED[1][1]["quest_id"] == "q1"


def test_a_general_question_takes_the_normal_path():
    orch, provider = build([NONE], plan_decisions=[ANSWER])
    res = orch.run("how should I plan a week with three kids?", context_meta={"user_id": "u1"})
    assert res.exit_reason != "practiced"
    assert provider.plan_calls >= 1


def test_an_unreadable_confirmation_falls_back_to_the_normal_path():
    orch, provider = build(["not json"], plan_decisions=[ANSWER])
    res = orch.run("what's on my schedule tomorrow?", context_meta={"user_id": "u1"})
    assert res.exit_reason != "practiced"
    assert provider.plan_calls >= 1


def test_a_failing_tool_falls_back_to_the_normal_path():
    broken = registry(ToolSpec(name="get_schedule", description="d",
                               handler=lambda args, ctx: ToolResult(ok=False, text="down")))
    orch, provider = build([CONFIRM_SCHEDULE], plan_decisions=[ANSWER], tools=broken)
    res = orch.run("what's on my schedule tomorrow?", context_meta={"user_id": "u1"})
    assert res.exit_reason != "practiced"
    assert provider.plan_calls >= 1


def test_a_direct_turn_still_records_the_neural_pathways_turn_end_entry():
    log = MemoryLog()
    orch, provider = build([CONFIRM_SCHEDULE], pathway_log=log)
    res = orch.run("what's on my schedule tomorrow?", context_meta={"user_id": "u1", "pathway_scope": "u1"})
    assert res.exit_reason == "practiced"
    thread = getattr(orch, "pathway_thread", None)
    if thread is not None:
        thread.join(timeout=5)
    assert log.recorded, "the direct turn's steps were never recorded to the pathway log"
    scope, entry = log.recorded[0]
    assert scope == "u1"
    assert entry["steps"] == [{"kind": "tool", "name": "get_schedule", "args": {"day": "tomorrow"}}]


def order_of_starts(orch, message):
    """The order in which the turn starts the understanding's judgments and tries the direct path."""
    events = []
    start, direct = orch.start_understanding_ahead, orch._practiced_operation_fast_path
    orch.start_understanding_ahead = lambda rs: (events.append("judgments"), start(rs))[1]
    orch._practiced_operation_fast_path = lambda *a, **k: (events.append("direct"), direct(*a, **k))[1]
    orch.run(message, context_meta={"user_id": "u1"})
    return events


def test_a_request_with_a_candidate_starts_no_judgment_before_the_direct_path_and_none_when_it_takes_the_turn():
    orch, provider = build([CONFIRM_SCHEDULE])
    assert order_of_starts(orch, "what's on my schedule tomorrow?") == ["direct"]
    assert provider.call_count == 1 and provider.plan_calls == 0                    # only the direct path's own call: nothing thrown away


def test_a_request_with_a_candidate_starts_the_judgments_only_when_the_direct_path_declines():
    orch, provider = build([NONE], plan_decisions=[ANSWER])
    assert order_of_starts(orch, "what's on my schedule tomorrow?") == ["direct", "judgments"]


def test_a_request_with_no_candidate_starts_the_judgments_at_once():
    orch, provider = build([NONE], plan_decisions=[ANSWER])
    assert order_of_starts(orch, "what is the capital of France?")[0] == "judgments"


def test_a_multi_part_request_shows_the_planner_the_tools_of_the_operations_it_is_offered_even_one_offered_only_on_request():
    """"Move my long run tomorrow to 9am" is a part the planner is offered ``move_goal`` for; its tool ``update_goal`` is offered only on request, so without a
    pin the planner's tool list does not hold it and the planner says it has no tool to move the goal."""
    from quest_ai_runner.world.tools.tools import build_tool_registry
    registry_all = build_tool_registry({"QUEST_BASE_URL": "https://quest.example", "QUEST_API_KEY": "key"})
    orch, provider = build([NONE], plan_decisions=[ANSWER], tools=registry_all)
    orch.run("Add 'Buy stamps' to my Spanish quest today and move my long run tomorrow to 9am, then tell me what is left on my plate.",
             context_meta={"user_id": "u1", "quest_ids": ["quest_1"]})
    assert provider.plan_prompts and "- update_goal (" in provider.plan_prompts[0]
    assert "update_goal" not in [s.name for s in registry_all.select("tell me what is left on my plate")]      # the pin is what shows it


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


def test_a_turn_judged_to_be_declined_writes_nothing_on_the_direct_path(monkeypatch):
    orch, provider = build([CONFIRM_ADD_GOAL], plan_decisions=[ANSWER])
    asked = scripted_path(monkeypatch, orch, False)
    CALLED.clear()
    res = orch.run("add a goal to run 5k on my fitness quest", context_meta={"user_id": "u1"})
    assert asked == [1]
    assert res.exit_reason != "practiced"
    assert "create_quest_goal" not in [name for name, _ in CALLED]


def test_a_read_goes_on_without_asking_the_path_judgment(monkeypatch):
    orch, provider = build([CONFIRM_SCHEDULE])
    asked = scripted_path(monkeypatch, orch, False)
    res = orch.run("what's on my schedule tomorrow?", context_meta={"user_id": "u1"})
    assert res.exit_reason == "practiced"
    assert asked == []


def test_a_turn_judged_to_be_declined_writes_nothing_when_it_is_split_into_parts(monkeypatch):
    split = '{"requests": [{"request": "add a goal to run 5k on my fitness quest", "changes": true}, {"request": "add a goal to run 5k on my running quest", "changes": true}]}'
    orch, provider = build([NONE, split, CONFIRM_ADD_GOAL, CONFIRM_ADD_GOAL], plan_decisions=[ANSWER])
    asked = scripted_path(monkeypatch, orch, False)
    CALLED.clear()
    res = orch.run("add a goal to run 5k on my fitness quest, and also add a goal to run 5k on my running quest", context_meta={"user_id": "u1"})
    assert asked == [1]                                                             # both parts were confirmed, and the gate was asked once, before the first write
    assert res.exit_reason != "practiced"
    assert "create_quest_goal" not in [name for name, _ in CALLED]


def test_tokens_already_billed_to_the_turn_stay_counted_on_a_direct_turn():
    """The path judgment is collected, and billed, before the direct path runs: the direct path must not wipe it."""
    orch, provider = build([CONFIRM_SCHEDULE])
    direct = orch._practiced_operation_fast_path

    def billed_first(*a, **k):
        provider.tokens_in += 7
        return direct(*a, **k)

    orch._practiced_operation_fast_path = billed_first
    res = orch.run("what's on my schedule tomorrow?", context_meta={"user_id": "u1"})
    assert res.exit_reason == "practiced" and res.tokens_in == 7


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


def test_a_short_message_is_read_with_this_conversation_alone_when_the_host_says_which_it_is():
    """A new chat's transcript may hold other conversations: a short message must not be taken as answering one of them."""
    orch, provider = build([CONFIRM_SCHEDULE])
    prompts, scripted = [], provider.answer
    provider.answer = lambda messages, **k: (prompts.append(messages[0]["content"]), scripted(messages, **k))[1]
    orch.run("what's on my schedule tomorrow?", transcript="user: add a goal to run 5k", context_meta={"user_id": "u1", "current_conversation": ""})
    assert "add a goal to run 5k" not in prompts[0]


def test_a_direct_write_is_never_made_again_when_reporting_it_fails(monkeypatch):
    from quest_ai_runner.intelligence.mind.planner import orchestrator_recipes

    def broken(*args, **kwargs):
        raise RuntimeError("cannot count the outcome")
    monkeypatch.setattr(orchestrator_recipes, "count_outcome", broken)
    orch, provider = build([CONFIRM_ADD_GOAL])
    CALLED.clear()
    res = orch.run("add a goal to run 5k on my fitness quest", context_meta={"user_id": "u1"})
    assert res.exit_reason == "practiced" and provider.plan_calls == 0
    assert [name for name, _ in CALLED].count("create_quest_goal") == 1
