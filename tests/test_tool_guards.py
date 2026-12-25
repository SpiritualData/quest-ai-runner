"""Checks the code makes on a tool call before it runs: an id the turn never saw, a change nobody ordered, a read that owes its
companion. Offline; no model."""
from types import SimpleNamespace

from hubofhubs.api import ExecutionRecord

from quest_ai_runner.world.tools import tool_guards
from hubofhubs.api import ModelRegistry
from quest_ai_runner.world.tools.tools import ToolContext, ToolRegistry, ToolResult, ToolSpec

from .conftest import StubProvider, StubRetrieval

LISTING = ("The person's quests:\n"
           "- q_fit: Sub-50 10K. Outcome: Run a sub-50 10K at the Riverside 10K on 22 Nov 2026.\n"
           "- q_biz: Tiny Blue Mug candle shop. Outcome: Launch the candle shop and reach 100 orders.\n"
           "- q_home: Bathroom renovation. Outcome: Finish the retile by 20 Dec.\n"
           "Note: Wax 210 (materials).")


def quest_tool(name, mutates=False, companions=()):
    return ToolSpec(name=name, description="d", mutates=mutates, handler=lambda args, ctx: ToolResult(ok=True, text=f"{name} ran"),
                    parameters={"type": "object", "properties": {"quest_id": {"type": "string"}}},
                    context_args={"quest_id": "quest_id"}, read_companions=companions)


class Silent:
    def status(self, *a, **k): pass
    def emit(self, *a, **k): pass


def run_calls(orch, calls, evidence=LISTING, order_gate=None, gathered=None, signatures=None):
    gathered = [] if gathered is None else gathered
    orch.run_tool_calls(calls, gathered=gathered, exec_record=ExecutionRecord(), tool_ok_signatures={} if signatures is None else signatures,
                        emit=Silent(), steps=1, ctx=ToolContext(), evidence=lambda: evidence, order_gate=order_gate)
    return gathered


def test_an_invented_id_is_mapped_to_the_one_listed_quest_its_words_name():
    spec = quest_tool("list_quest_goals")
    assert tool_guards.check_quest_ids(spec, {"quest_id": "q_riverside_10k"}, LISTING).args["quest_id"] == "q_fit"
    assert tool_guards.check_quest_ids(spec, {"quest_id": "q_candle_launch"}, LISTING).args["quest_id"] == "q_biz"


def test_an_invented_id_that_names_nothing_listed_is_refused_with_the_valid_ids():
    verdict = tool_guards.check_quest_ids(quest_tool("list_quest_goals"), {"quest_id": "q_garden_beds"}, LISTING)
    assert verdict.refusal and "q_fit" in verdict.refusal and "q_biz" in verdict.refusal and "q_home" in verdict.refusal


def test_an_id_the_turn_saw_the_pinned_id_and_an_id_with_nothing_to_judge_against_pass():
    spec = quest_tool("list_quest_goals")
    assert tool_guards.check_quest_ids(spec, {"quest_id": "q_biz"}, LISTING).refusal is None
    assert tool_guards.check_quest_ids(spec, {"quest_id": "q_zzz"}, "no ids here at all", pinned="q_zzz").refusal is None
    verdict = tool_guards.check_quest_ids(spec, {"quest_id": "q_zzz"}, "no ids here at all")
    assert verdict.refusal is None and verdict.args["quest_id"] == "q_zzz"


def test_a_tied_match_is_refused_not_guessed():
    both = LISTING + "\n- q_cafe: Candle cafe. Outcome: Open a candle cafe."
    assert tool_guards.resolve_unknown("q_candle_shop", {"q_biz": "Tiny Blue Mug candle shop", "q_cafe": "Candle shop cafe"}) is None
    assert tool_guards.check_quest_ids(quest_tool("t"), {"quest_id": "q_candle"}, both).refusal


def test_the_message_names_the_quests_whose_listing_shares_its_words():
    message = "How many days until my Riverside 10K, and how much of my candle launch budget is left?"
    assert sorted(tool_guards.named_quests(message, LISTING)) == ["q_biz", "q_fit"]
    assert tool_guards.named_quests("What is on my plate today?", LISTING) == []
    assert "Note" not in tool_guards.listed_quests(LISTING)


def test_detail_reads_are_the_companions_a_registry_declares():
    registry = ToolRegistry([quest_tool("list_quest_goals", companions=("list_quest_notes",)), quest_tool("list_quest_notes")])
    assert tool_guards.detail_reads(registry) == ["list_quest_notes"]


# --- near-duplicate writes in one step ------------------------------------------------------------------------------------------

def write_tool(name):
    return quest_tool(name, mutates=True)


def merged(calls, mutating=("add_quest_note", "create_quest_goal"), pinned="q_fit"):
    return tool_guards.merge_near_duplicates(calls, lambda n: n in mutating, pinned)


def note(text, quest="q_fit", name="add_quest_note"):
    return {"name": name, "args": {"quest_id": quest, "text": text}}


def test_a_note_saved_twice_in_other_words_runs_once():
    first = note("Physio cleared easy cycling from Monday; no running until the 10 days are up.")
    second = note("The physio cleared easy cycling from Monday, no running until the 10 days are up.")
    kept, dropped = merged([first, second])
    assert kept == [first] and len(dropped) == 1 and dropped[0][0] == "add_quest_note"


def test_two_different_goals_in_one_message_are_both_written():
    plumbing = {"name": "create_quest_goal", "args": {"quest_id": "q_home", "title": "Plumbing visit", "period": "2026_11"}}
    tiling = {"name": "create_quest_goal", "args": {"quest_id": "q_home", "title": "Tile the walls", "period": "2026_12"}}
    assert merged([plumbing, tiling])[0] == [plumbing, tiling]


def test_goals_that_share_a_template_or_differ_in_a_figure_stay_two():
    run3 = {"name": "create_quest_goal", "args": {"quest_id": "q_fit", "title": "Run three times this week"}}
    swim3 = {"name": "create_quest_goal", "args": {"quest_id": "q_fit", "title": "Swim three times this week"}}
    assert merged([run3, swim3])[0] == [run3, swim3]
    five = note("Run the long route on Sunday for about 5 km at an easy pace")
    ten = note("Run the long route on Sunday for about 10 km at an easy pace")
    assert merged([five, ten])[0] == [five, ten]


def test_the_same_text_on_another_quest_another_tool_or_a_read_is_not_merged():
    text = "Physio cleared easy cycling from Monday; no running until the 10 days are up."
    other_quest = note(text, quest="q_home")
    assert len(merged([note(text), other_quest])[0]) == 2
    assert len(merged([note(text), note(text, name="create_quest_goal")])[0]) == 2
    assert len(merged([note(text, name="list_notes"), note(text + " ok", name="list_notes")])[0]) == 2


def test_a_text_too_short_to_judge_is_compared_for_equality_only():
    assert len(merged([note("Buy shoes"), note("Buy new shoes")])[0]) == 2


# --- a question about the world right now is read from the web ------------------------------------------------------------------

WORLD = {"reach": "world", "covered_by": None}


def test_a_world_verdict_with_web_configured_and_no_web_read_owes_a_search():
    owed = tool_guards.web_read_owed(WORLD, True, [], "How much does a Duolingo Super subscription cost right now?")
    assert owed == {"web": "How much does a Duolingo Super subscription cost right now?"}


def test_no_search_is_owed_without_web_without_a_world_verdict_or_after_a_web_read():
    message = "What does it cost right now?"
    assert tool_guards.web_read_owed(WORLD, False, [], message) is None
    assert tool_guards.web_read_owed(None, True, [], message) is None
    assert tool_guards.web_read_owed({"reach": "inside"}, True, [], message) is None
    assert tool_guards.web_read_owed({"reach": "outside", "covered_by": None}, True, [], message) is None
    assert tool_guards.web_read_owed(WORLD, True, [{"kind": "query", "rel_path": "web_search:price"}], message) is None
    assert tool_guards.web_read_owed(WORLD, True, [{"locator": "web extract: https://x.example"}], message) is None
    assert tool_guards.web_read_owed(WORLD, True, [], "   ") is None


# --- an inside verdict vetoes a web read -----------------------------------------------------------------------------------------

def test_an_inside_verdict_drops_web_reads_and_keeps_the_rest():
    reads = [{"web": "race date"}, {"tool": "list_quest_notes"}, {"web_page": "https://x.example"}]
    kept, dropped = tool_guards.drop_web_reads_for_own_records({"reach": "inside"}, reads)
    assert kept == [{"tool": "list_quest_notes"}]
    assert len(dropped) == 2


def test_other_verdicts_and_no_verdict_keep_every_web_read():
    reads = [{"web": "price"}]
    for verdict in (None, {}, WORLD, {"reach": "outside", "covered_by": None}):
        assert tool_guards.drop_web_reads_for_own_records(verdict, reads) == (reads, [])


def test_a_tool_or_operation_name_is_never_a_quest_id_even_when_the_catalog_shows_it():
    spec = quest_tool("list_quest_notes")
    seen = LISTING + "\nOperations:\nget_reflection_context: the person's review"
    verdict = tool_guards.check_quest_ids(spec, {"quest_id": "get_reflection_context"}, seen, not_quest_ids=["list_quest_goals"])
    assert verdict.refusal and "not a quest" in verdict.refusal and "q_fit" in verdict.refusal
    assert tool_guards.check_quest_ids(spec, {"quest_id": "list_quest_goals"}, "", not_quest_ids=["list_quest_goals"]).refusal
    assert tool_guards.check_quest_ids(spec, {"quest_id": "q_biz"}, seen, not_quest_ids=["list_quest_goals"]).refusal is None


def test_the_operation_names_are_the_adapters_operations():
    from quest_ai_runner.body.internal_context.quest.quest_retrieval_adapter import QuestRetrievalAdapter
    lines = QuestRetrievalAdapter.list_operations(object.__new__(QuestRetrievalAdapter)).text.splitlines()
    assert {l.split(":")[0] for l in lines if l[:1].islower() and ": " in l} == set(tool_guards.RETRIEVAL_OPERATION_NAMES)


# --- research for a quest belongs to the investigation tool ----------------------------------------------------------------------

def research_registry():
    spec = ToolSpec(name="investigate_for_quest", handler=lambda a, c: ToolResult(ok=True, text="x"), description="d", when_to_use="w", parameters={"type": "object"}, mutates=True)
    return ToolRegistry([spec])


def test_a_web_read_for_an_order_about_a_quest_is_handed_back_to_the_research_tool_once_and_only_when_it_is_listed():
    plan = SimpleNamespace(action="read", reads=[{"web": "research on practice length", "purpose": "research"}])
    reg = research_registry()
    assert tool_guards.research_by_tool_owed(plan, "act", reg, [], "quest_1")
    assert not tool_guards.research_by_tool_owed(plan, "ask", reg, [], "quest_1")                      # a question is answered
    assert not tool_guards.research_by_tool_owed(plan, "act", reg, [], None)                           # no quest pinned
    assert not tool_guards.research_by_tool_owed(plan, "act", ToolRegistry([]), [], "quest_1")         # no research tool listed
    assert not tool_guards.research_by_tool_owed(SimpleNamespace(action="read", reads=[{"entries": "q"}]), "act", reg, [], "quest_1")
    assert not tool_guards.research_by_tool_owed(plan, "act", reg, [{"rel_path": "web_search:x"}], "quest_1")
    for plain in ({"web": "when registration closes"}, {"web": "when registration closes", "purpose": "fact"}):   # a lookup feeding an order is no investigation
        assert not tool_guards.research_by_tool_owed(SimpleNamespace(action="read", reads=[plain]), "act", reg, [], "quest_1")


def test_an_investigation_that_ran_counts_as_the_turns_web_research_and_a_refused_one_does_not():
    assert tool_guards.web_was_read([{"locator": "tool:investigate_for_quest", "tool_status": "ok"}])
    assert not tool_guards.web_was_read([{"locator": "tool:investigate_for_quest", "tool_status": "refused"}])
    assert not tool_guards.web_was_read([{"locator": "tool:add_quest_note", "tool_status": "ok"}])


def test_an_investigation_is_not_the_change_an_order_asked_for():
    reg = research_registry()
    entry = {"locator": "tool:investigate_for_quest", "tool_status": "applied"}
    assert not tool_guards.mutating_tool_ran([entry], reg)
