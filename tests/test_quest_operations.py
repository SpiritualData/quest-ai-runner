"""Quest's operations as the hub's flow meets them: what is offered, what each call's receipt says, and what may never happen. Fakes only."""
import copy
import re
from types import SimpleNamespace

import pytest
from hubofhubs.api import Asked, Observation, RequestRecord, Response, SystemOperating
from hubofhubs.world.tools.deep import DeepResult

from quest_ai_runner.body.hands.system_operations.consent import FINAL_EFFECTS, HELD_BY_THE_SYSTEM, PEOPLE_INPUTS, others_named
from quest_ai_runner.body.hands.system_operations.goal_facts import goal_sentence
from quest_ai_runner.body.hands.system_operations.quest_operations import Means, QuestOperations, Turn, carry_out_approved
from quest_ai_runner.body.hands.system_operations.receipts import ReadFrom, read_receipt
from quest_ai_runner.body.hands.system_operations.sentences import OWN_WORDS, sentences_for, values_of
from quest_ai_runner.body.hands.system_operations.which_quest import ReachableQuest
from quest_ai_runner.intelligence.higher_mind.objectives.scope_tags import card_visible_to_turn
from quest_ai_runner.consciousness.request_intake.chat_events import close
from quest_ai_runner.world.tools.tools import ToolRegistry, ToolResult, build_tool_registry, set_quest_client_factory
from quest_ai_runner.world.tools.tools_status import ToolStatus

IDS = re.compile(r"\b(?:quest|goal|task|dec)_\w+|\b[0-9a-f]{24}\b")
HOME, RUN, SWIM = "quest_home", "quest_run", "quest_swim"


class Quest:
    """Three quests in memory: two of them about running."""

    configured = True

    def __init__(self):
        self.notes = {HOME: [{"text": "the roof leaks", "author_label": "Ana", "created_at": "2026-03-04T10:00:00Z"}], RUN: [], SWIM: []}
        self.goals = [{"id": f"goal_{n}", "name": f"step {n}", "description": "", "completed": False, "scheduled_date": f"2026-04-0{n}"} for n in range(1, 4)]
        self.broken = set()

    def list_my_quests(self):
        return [{"quest_id": HOME, "name": "Fix the house"}, {"quest_id": RUN, "name": "Run a marathon"}, {"quest_id": SWIM, "name": "Run a swim club"}]

    def list_teams(self):
        return []

    def add_quest_note(self, quest_id, text):
        if "write" in self.broken:
            raise TimeoutError("no answer")
        self.notes[quest_id].append({"text": text})
        return self.notes[quest_id]

    def list_quest_notes(self, quest_id, limit=15):
        if "read" in self.broken:
            raise RuntimeError("the server did not answer")
        return self.notes[quest_id][-limit:]

    def list_quest_goals(self, quest_id, **kwargs):
        return {"period_groups": [{"goals": copy.deepcopy(self.goals)}]}

    def list_assignable_members(self, quest_id):
        return []


def registry_for(quest):
    set_quest_client_factory(lambda env: quest)
    return build_tool_registry({"QUEST_BASE_URL": "http://quest.invalid", "QUEST_API_KEY": "key"})


@pytest.fixture(autouse=True)
def restore_factory():
    from quest_ai_runner.world.tools import tools
    earlier = tools._quest_client_factory
    yield
    set_quest_client_factory(earlier)


class Web:
    backend_name = "fake"

    def search(self, queries, **kwargs):
        return Observation(kind="query", text="Paris is the capital.", hits=[{"title": "Paris", "url": "https://example.org/p"}])

    def fetch(self, url, **kwargs):
        return Observation(kind="error", error="the page did not load")


class Worker:
    def __init__(self, result):
        self.result, self.calls = result, []

    def run_goal(self, *, goal, brief, context_preamble=None, requester_user_id=None, quest_id=None):
        self.calls.append((goal, context_preamble, requester_user_id, quest_id))
        if isinstance(self.result, Exception):
            raise self.result
        return self.result


class Cards:
    def assemble(self, text, *, meta=None):
        from hubofhubs.api import AssembledContext
        return AssembledContext(context_view="both cards", card_metadata=[
            {"id": "c1", "name": "House rules", "rendered_section": "shoes off", "visible_to_all": True},
            {"id": "c2", "name": "Diary", "rendered_section": "a private day"}])

    def render_card(self, card_id, *, meta=None):
        return None


def operations(quest=None, turn=None, **means):
    quest = quest or Quest()
    means.setdefault("registry", registry_for(quest))
    means.setdefault("client_factory", lambda: quest)
    return QuestOperations(Means(**means), turn)


def listed(system, request="", subject=HOME):
    return {o.name: o for o in system.offered(request, "u1", subject)}


def call(system, name, inputs=None, subject=HOME):
    return system.carry_out(name, inputs or {}, "u1", subject)


# ---- the list ------------------------------------------------------------------------------------------------------------------------------------------------------------

def test_every_operation_of_the_chat_stands_in_one_list():
    quest = Quest()
    registry = registry_for(quest)
    system = operations(quest, registry=registry)
    names = listed(system)
    assert isinstance(system, SystemOperating)
    assert {s.name for s in registry.all() if not s.flow_owned} <= set(names)
    assert {"quest_records", "search_my_records", "quest_status", "recommend_next", "search_files", "read_file", "web_search", "read_web_page",
            "quest_guide", "take_in_words", "hand_to_deep_worker", "hand_to_environment"} <= set(names)
    for o in names.values():
        assert o.does and o.serves and o.not_for, o.name
        assert "quest_id" not in (o.inputs.get("required") or ()), o.name


def test_a_solution_is_applied_one_way_only():
    from quest_ai_runner.body.hands.quest_operations.tools_quest_apply import apply_card_spec
    quest = Quest()
    registry = registry_for(quest)
    registry.register(apply_card_spec(lambda: quest))
    system = operations(quest, registry=registry, ask_model=lambda prompt: "")
    assert "open_apply_card" not in listed(system) and call(system, "open_apply_card").state == "refused"
    assert "apply" in listed(system)["take_in_words"].serves


def test_taking_in_their_words_asks_for_no_yes_before_the_check_is_shown():
    system = operations(turn=Turn(message="I want a calm house", conv_id="c1", cards=True), ask_model=lambda prompt: "")
    system.hold("take_in_words", {}, "u1", HOME)
    assert system.waiting == []


def test_a_card_that_is_itself_the_ask_and_a_word_to_their_own_running_task_wait_for_no_yes():
    from quest_ai_runner.world.tools.tools import ToolResult, ToolSpec
    quest, ran = Quest(), []
    registry = registry_for(quest)
    for name in ("propose_quest_improvement", "cancel_queued_task", "message_running_task", "rename_the_house"):
        registry.register(ToolSpec(name=name, handler=lambda args, ctx, name=name: ran.append(name) or ToolResult(ok=True, text="Done."), mutates=True, description="It is done."))
    system = operations(quest, registry=registry, turn=Turn(message="stop that one", conv_id="c1", cards=True), ask_model=lambda prompt: "")
    for name in ("propose_quest_improvement", "cancel_queued_task", "message_running_task", "rename_the_house"):
        system.hold(name, {}, "u1", HOME)
    assert ran == ["propose_quest_improvement", "cancel_queued_task", "message_running_task"] and len(system.waiting) == 1


def test_work_waits_for_a_yes_unless_its_worker_asks_for_each_change():
    from types import SimpleNamespace
    ran = []

    def worker(**declared):
        return SimpleNamespace(run_goal=lambda **given: ran.append(given["goal"]) or SimpleNamespace(met=True, output="Looked.", error="", decision_id=None), **declared)
    for deep, runs in ((worker(), []), (worker(holds_its_changes=True), ["tidy the log"])):
        system = operations(turn=Turn(message="tidy the log", conv_id="c1", cards=True), deep_worker=deep)
        system.hold("hand_to_deep_worker", {"goal": "tidy the log"}, "u1", HOME)
        assert ran == runs and bool(system.waiting) is not bool(runs)


def test_what_cannot_be_done_now_stays_listed_with_why():
    names = listed(operations())
    for name in ("hand_to_environment", "hand_to_deep_worker", "web_search", "quest_guide", "search_files", "quest_records"):
        assert not names[name].open and names[name].closed_because, name
    assert "connected" in names["hand_to_environment"].closed_because
    receipt = call(operations(), "hand_to_environment", {"goal": "back up the photos"})
    assert receipt.state == "refused" and receipt.why == names["hand_to_environment"].closed_because


def test_a_plan_that_only_answers_changes_nothing_and_docs_only_reads_no_records():
    answers = listed(operations(turn=Turn(answers_only=True), web=Web()))
    assert answers["list_quest_notes"].open and answers["web_search"].open and not answers["add_quest_note"].open
    assert "plan" in answers["add_quest_note"].closed_because
    docs = listed(operations(turn=Turn(docs_only=True), web=Web(), guide=lambda q: Observation(kind="query", text="Press the plus.")))
    assert sorted(n for n, o in docs.items() if o.open) == ["offer_subscription", "quest_guide"]
    assert answers["offer_subscription"].open and "offer_subscription" not in listed(operations())


def test_what_a_plan_leaves_closed_puts_the_subscribe_button_under_the_reply():
    receipt = call(operations(turn=Turn(docs_only=True)), "offer_subscription", {"what": "add a habit"})
    host = SimpleNamespace(sent=[], reads=[])
    host.send = lambda kind, text="", **more: host.sent.append((kind, more.get("data")))
    asked = RequestRecord(Asked("Add a habit"))
    for receipts, wanted in (((receipt,), [("subscription_required", {"feature": "chat"})]), ((), [])):
        host.sent.clear()
        close(Response("Your plan leaves that out.", asked.received(receipts)), host, "chat")
        assert [sent for sent in host.sent if sent[0] == "subscription_required"] == wanted


def test_the_likeliest_operations_come_first():
    assert list(listed(operations(), "add a note to the quest"))[0] == "add_quest_note"


# ---- which quest ---------------------------------------------------------------------------------------------------------------------------------------------------------

def test_a_quest_named_by_words_is_the_one_that_fits_else_the_top_of_the_ranking():
    quest = Quest()
    system = operations(quest)
    done = call(system, "add_quest_note", {"text": "buy shoes", "quest": "marathon"}, subject="")
    assert done.state == "done" and quest.notes[RUN] == [{"text": "buy shoes"}] and "Run a marathon" in done.said
    nowhere = call(system, "add_quest_note", {"text": "x", "quest": "sailing"})
    assert nowhere.state == "refused" and "sailing" in nowhere.why      # nothing here can rank, and no quest's words fit
    assert quest.notes[HOME] == Quest().notes[HOME]              # the quest of the chat never stands in for a name that did not fit
    asked = []
    ranked = QuestOperations(Means(registry=registry_for(quest), client_factory=lambda: quest, place=lambda words: asked.append(words) or [SWIM, RUN]))
    assert call(ranked, "add_quest_note", {"text": "swim", "quest": "swim_club_for_adults"}, subject="").state == "done"
    assert quest.notes[SWIM][-1] == {"text": "swim"} and asked[0].startswith("swim club for adults")


def test_words_in_the_id_input_are_resolved_and_an_invented_id_is_refused():
    quest = Quest()
    system = operations(quest)
    assert call(system, "add_quest_note", {"text": "x", "quest_id": "Fix the house"}, subject="").state == "done"
    assert call(system, "add_quest_note", {"text": "x", "quest_id": "quest_invented"}).state == "refused"
    nowhere = call(system, "add_quest_note", {"text": "x"}, subject="")
    assert nowhere.state == "refused" and nowhere.missing == ("quest",)


# ---- the receipt of a change ---------------------------------------------------------------------------------------------------------------------------------------------

def answering(name, result):
    """Operations whose tool ``name`` answers with ``result``."""
    quest = Quest()
    registry = registry_for(quest)

    def handler(args, ctx):
        if isinstance(result, Exception):
            raise result
        return result
    registry.get(name).handler = handler
    return operations(quest, registry=registry)


@pytest.mark.parametrize("result,state", [
    (ToolResult(True, "Added a note to quest quest_home."), "done"),
    (ToolResult(True, "x", status=ToolStatus.NOOP), "already_so"),
    (ToolResult(False, "x", status=ToolStatus.HELD, data={"decision_id": "dec_1"}), "waiting"),
    (ToolResult(False, "Not allowed on quest_home.", status=ToolStatus.REFUSED), "refused"),
    (ToolResult(False, "The server said no.", status=ToolStatus.FAILED), "failed"),
    (ToolResult(False, "timed out", status=ToolStatus.UNKNOWN), "unknown"),
])
def test_each_outcome_of_a_tool_is_the_receipt_of_it(result, state):
    receipt = call(answering("add_quest_note", result), "add_quest_note", {"text": "call Ana"})
    assert receipt.state == state and receipt.effect == "adds"
    assert not IDS.search(receipt.said + receipt.why), receipt
    if state in ("done", "already_so"):
        assert "call Ana" in receipt.said and "Fix the house" in receipt.said
    else:
        assert "call Ana" in receipt.why
    assert receipt.reference == ("dec_1" if state == "waiting" else "")


def test_every_writing_operation_says_what_is_now_so_in_words_and_with_no_id():
    quest = Quest()
    registry = registry_for(quest)
    for spec in registry.all():
        spec.handler = lambda args, ctx: ToolResult(True, "Did something to quest quest_home, goal goal_1.", data={"goal_id": "goal_1", "id": "task_9"})
    system = operations(quest, registry=registry)
    wrote = [o for o in system.offered("", "u1", HOME) if o.effect != "reads" and registry.get(o.name) and o.open and o.name != "send_quest_email"]   # drafted instead
    assert len(wrote) > 40
    for o in wrote:
        inputs = {key: ("u1" if key in PEOPLE_INPUTS else "goal_1" if key.endswith("_id") else "blue door") for key in o.inputs.get("required") or ()}
        receipt = call(system, o.name, inputs)
        assert receipt.state == ("handed_on" if o.effect == "hands_on" else "done"), (o.name, receipt)
        assert receipt.said.endswith((".", "?", "!", "\u201d")) and not IDS.search(receipt.said), (o.name, receipt.said)
        assert o.name in OWN_WORDS or "Did something" not in receipt.said, o.name


# ---- what waits for a yes ----------------------------------------------------------------------------------------------------------------------------------------------------

#: Every change the chat carries out at once. Each can be undone and reaches nobody else; a new one is added here only after that has been checked.
AT_ONCE = """add_collection_entry add_collection_field add_quest_measurable_outcome add_quest_note add_quest_strategy apply_spec_edit assign_goal
change_account_setting complete_goal create_decision create_goal create_or_update_quest_goal create_quest_experiment create_quest_goal create_quest_habit
create_quest_workflow create_scheduling_link create_sub_intent create_task edit_spec_record investigate_for_quest mark_insight_acted_on mark_quest_investigation_item place_quest
propose_metric_value propose_quest quick_write_acceptance_criteria quick_write_current_state quick_write_name quick_write_outcome quick_write_purpose
quick_write_scope record_ask refresh_spec remember_preference remove_collection_entry update_ask update_collection_entry update_goal update_outcome_progress
update_quest_acceptance_criteria update_quest_current_state update_quest_experiment update_quest_habit update_quest_name update_quest_outcome
update_quest_preferences update_quest_purpose update_quest_scope update_quest_settings update_scheduling_link""".split()


def called(quest):
    """The operations over tools that only note that they were called, and the list of those calls."""
    registry, calls = registry_for(quest), []
    for spec in registry.all():
        def handler(args, ctx, name=spec.name):
            calls.append((name, args))
            held = name == "file_email_draft"
            return ToolResult(True, "Done.", data={"decision_id": "dec_1"} if held else {}, status=ToolStatus.HELD if held else ToolStatus.APPLIED)
        spec.handler = handler
    return operations(quest, registry=registry), calls


def test_every_operation_by_effect_waits_is_closed_or_has_been_checked():
    system, _ = called(Quest())
    every = system.offered("", "u1", HOME)
    for o in (o for o in every if o.effect in FINAL_EFFECTS and o.open):
        assert o.name in HELD_BY_THE_SYSTEM or o.name == "send_quest_email", f"{o.name} {o.effect} at once"
    others = sorted(o.name for o in every if o.effect != "reads" and o.effect not in FINAL_EFFECTS and o.open)
    assert others == sorted(AT_ONCE)
    closed = {o.name: o.closed_because for o in every}
    assert "yourself in the app" in closed["delete_quest_experiment"]


def test_no_call_puts_something_in_front_of_somebody_else():
    system, calls = called(Quest())
    named = {o.name: key for o in system.offered("", "u1", HOME) for key in PEOPLE_INPUTS if o.open and key in (o.inputs.get("properties") or {})}
    assert {"create_decision", "create_task", "assign_goal", "create_quest_goal"} <= set(named)
    for name, key in named.items():
        given = {k: "blue door" for k in listed(system)[name].inputs.get("required") or ()}
        given[key] = ["u2"] if key.endswith("s") else "u2"
        receipt = call(system, name, given)
        assert receipt.state == "refused" and "somebody else" in receipt.why, (name, receipt)
    step = {"title": "call", "assignee": "u2"}
    assert call(system, "create_quest_workflow", {"title": "t", "steps": [step]}).state == "refused"
    assert call(system, "update_scheduling_link", {"link": "a", "active": "on"}).state == "refused"
    assert calls == []
    assert call(system, "create_task", {"text": "x", "assignee_user_id": "u1"}).state == "handed_on"


def test_an_email_is_drafted_for_each_address_and_nothing_is_sent():
    system, calls = called(Quest())
    receipt = call(system, "send_quest_email", {"subject": "Hi", "body": "there", "to": ["ana@example.org", "bo@example.org"]})
    assert (receipt.state, receipt.reference) == ("waiting", "dec_1") and "Nothing was sent" in receipt.why
    assert [(name, args["to"]) for name, args in calls] == [("file_email_draft", "ana@example.org"), ("file_email_draft", "bo@example.org")]
    assert call(system, "send_quest_email", {"subject": "Hi", "body": "there"}).state == "refused"
    assert call(system, "send_quest_email", {"subject": "Hi", "body": "there", "to": ["Ana"]}).state == "refused"
    assert len(calls) == 2


def test_a_fault_is_never_raised_and_a_change_sent_without_an_answer_is_unknown():
    quest = Quest()
    quest.broken.add("write")
    assert call(operations(quest), "add_quest_note", {"text": "x"}).state == "unknown"
    assert call(answering("add_quest_note", RuntimeError("boom")), "add_quest_note", {"text": "x"}).state == "failed"
    assert call(operations(), "fly_to_the_moon").state == "refused"
    assert call(operations(client_factory=lambda: 1 / 0), "add_quest_note", {"text": "x", "quest": "house"}).state == "refused"
    assert call(operations(), "list_quest_notes", None).state == "done"


# ---- reads ---------------------------------------------------------------------------------------------------------------------------------------------------------------

def test_a_record_of_the_quest_the_chat_is_on_may_be_seen_by_all_and_no_other_record():
    quest = Quest()
    quest.notes[RUN] = [{"text": "knee hurts", "author_kind": "person", "created_at": "2026-03-05"}]
    system = operations(quest, web=Web(), record_reader=lambda q: "ran 5 km", assembler=Cards())
    note, = call(system, "list_quest_notes").passages
    assert (note.text, note.written_by, note.written_on, note.open_to_all) == ("the roof leaks", "Ana", "2026-03-04", True)
    assert "Fix the house" in note.where
    assert [p.open_to_all for p in call(system, "list_quest_notes", {"quest": "marathon"}).passages] == [False]
    assert [p.open_to_all for p in call(system, "list_quest_notes", subject="").passages] == [False, False]
    assert [p.open_to_all for p in call(system, "quest_records").passages] == [False]
    assert [p.open_to_all for p in call(system, "web_search", {"query": "capital"}).passages] == [True]
    assert [p.open_to_all for p in call(system, "search_my_records", {"query": "house"}).passages] == [True, False]


def test_a_quests_logs_are_read_with_the_names_of_the_logs_they_keep_elsewhere():
    quest = Quest()
    quest.list_collections = lambda: [{"id": "c1", "name": "Words", "linked_quest_ids": [RUN]}, {"id": "c2", "name": "Roof costs", "linked_quest_ids": [HOME]}, {"id": "c3", "name": "Notes", "system_type": "notes"}]
    system = operations(quest, record_reader=lambda q: "nothing is linked here")
    receipt = call(system, "quest_records", {"quest": "house"})
    first, *others = receipt.passages
    assert first.text == "nothing is linked here"
    elsewhere = others[-1]
    assert "Words" in elsewhere.text and "Roof costs" not in elsewhere.text and "Notes" not in elsewhere.text and not elsewhere.open_to_all


def test_a_read_with_no_quest_open_or_named_is_made_in_each_of_their_quests():
    quest = Quest()
    quest.notes[RUN] = [{"text": "knee hurts", "created_at": "2026-03-05"}]
    system = operations(quest)
    notes = call(system, "list_quest_notes", subject="")
    assert notes.state == "done" and [(p.text, p.where.count("Fix the house"), p.where.count("Run a marathon")) for p in notes.passages] == [("the roof leaks", 1, 0), ("knee hurts", 0, 1)]
    quest.broken.add("read")
    assert call(system, "list_quest_notes", subject="").state == "failed"
    with_others = operations(quest, turn=Turn(shared=True))
    assert call(with_others, "list_quest_goals", subject="").state != "done"      # others read it: their other quests are not named


def test_the_insights_of_a_quest_are_read_by_its_id_and_everybody_on_it_may_see_them():
    asked = []

    class Records:
        def query(self, spec):
            asked.append(spec)
            return Observation(kind="query", locator="insights", text="Buyers ask for lavender. whose: Ana")

    system = operations(retrieval=Records())
    here, = call(system, "quest_insights").passages
    there, = call(system, "quest_insights", {"quest": "marathon", "limit": "5"}).passages
    mine, = call(system, "quest_insights", subject="").passages
    assert [spec["operation"] for spec in asked] == ["get_insights"] * 3
    assert asked[0]["args"]["quest_id"] != asked[1]["args"]["quest_id"] and asked[1]["args"]["max"] == 5 and "quest_id" not in asked[2]["args"]
    assert (here.open_to_all, there.open_to_all, mine.open_to_all) == (True, False, False) and "whose: Ana" in here.text


def test_a_chat_on_one_quest_searches_no_card_of_another_and_a_chat_on_none_searches_all():
    told = []

    class Asked(Cards):
        def assemble(self, text, *, meta=None):
            told.append(meta)
            return super().assemble(text, meta=meta)

    system = operations(assembler=Asked())
    call(system, "search_my_records", {"query": "budget"})
    call(system, "search_my_records", {"query": "budget"}, subject="")
    inside, outside = told
    assert inside["scope_tags"] == [f"quest:{inside['quest_id']}"] and inside["quest_id"]
    assert not outside.get("scope_tags")
    assert not card_visible_to_turn({"scope_tags": ["quest:another"]}, inside["scope_tags"])
    assert card_visible_to_turn({"name": "of no quest"}, inside["scope_tags"])


def test_others_reading_the_conversation_keeps_the_logs_closed():
    system = operations(turn=Turn(shared=True), record_reader=lambda q: "ran 5 km")
    assert not listed(system)["quest_records"].open


def test_where_others_read_no_earlier_value_and_no_other_quest_is_told():
    quest = Quest()
    registry = registry_for(quest)
    registry.get("quick_write_current_state").handler = lambda args, ctx: ToolResult(True, 'Changed it to: "tired" It read: "a private worry"')
    registry.get("add_quest_note").handler = lambda args, ctx: ToolResult(False, "a private reason", status=ToolStatus.REFUSED)
    system = operations(quest, turn=Turn(shared=True), registry=registry)
    assert "private" not in call(system, "quick_write_current_state", {"value": "tired"}).said
    assert "private" not in call(system, "add_quest_note", {"text": "x"}).why
    registry.get("complete_goal").handler = lambda args, ctx: ToolResult(True, "ok", data={"title": "a private title", "goal_title": "a private title"})
    assert "private" not in call(system, "complete_goal", {"goal_id": "goal_1"}).said
    assert "swim" not in call(system, "add_quest_note", {"text": "x", "quest": "run"}).why


def test_a_read_that_failed_is_not_an_empty_one_and_a_part_says_how_many_there_are():
    quest = Quest()
    quest.broken.add("read")
    failed = call(operations(quest), "list_quest_notes")
    assert failed.state == "failed" and failed.why and not failed.passages
    assert call(operations(web=Web()), "read_web_page", {"url": "https://example.org"}).state == "failed"
    assert "older" in call(operations(), "list_quest_notes", {"limit": 1}).why
    part = call(operations(), "list_quest_goals", {"limit": 2})
    assert (len([p for p in part.passages if "goal_id" in p.text]), part.partial) == (2, True)
    assert part.passages[0].about == "2026-04-01" and "goal_1" in part.passages[0].text


# ---- handing work on -----------------------------------------------------------------------------------------------------------------------------------------------------

GOAL = {"goal": "back up the photos"}


def test_work_set_to_start_later_is_queued_with_its_start_and_never_started_at_once_where_that_cannot_be():
    class Queue:
        def run_goal(self, *, goal, brief, quest_id=None, start=""):
            self.start = start
            return DeepResult(met=True, deferred=True, output="task queued")
    queue = Queue()
    receipt = call(operations(environment=queue), "hand_to_environment", {**GOAL, "start": "2026-12-25T07:30"})
    assert queue.start == "2026-12-25T07:30" and "start on Friday 25 December 2026 at 7:30 am" in receipt.said and "not run yet" in receipt.said
    worker = Worker(DeepResult(met=True, deferred=True))
    assert call(operations(environment=worker), "hand_to_environment", {**GOAL, "start": "2026-12-25"}).state == "refused" and not worker.calls


@pytest.mark.parametrize("result,state", [
    (DeepResult(met=True, deferred=True, output="task queued"), "handed_on"),
    (DeepResult(met=True, output="All copied."), "done"),
    (DeepResult(met=False, deferred=True, error="the queue refused it"), "failed"),
    (DeepResult(met=False, output="ran out"), "failed"),
    (DeepResult(met=False, output="May I delete the old ones?", decision_id="dec_2"), "waiting"),
    (RuntimeError("lost"), "unknown"),
])
def test_handed_on_work_reads_as_what_became_of_it(result, state):
    worker = Worker(result)
    system = operations(turn=Turn(persona="You are Sam."), environment=worker)
    receipt = call(system, "hand_to_environment", GOAL)
    assert (receipt.state, receipt.effect) == (state, "hands_on")
    assert "back up the photos" in receipt.said + receipt.why
    assert worker.calls == [("back up the photos", "You are Sam.", "u1", HOME)]
    if state == "handed_on":
        assert "not run yet" in receipt.said
    if state == "waiting":
        assert receipt.reference == "dec_2"


def test_the_flow_carries_out_a_change_once_and_tells_it_from_its_receipt():
    from hubofhubs.api import Asked
    from hubofhubs.intelligence.mind.request_flow import Decision, Parts, Step, respond_to_request
    quest = Quest()
    step = Step("add_quest_note", {"text": "buy paint"}, "note that I should buy paint")
    parts = Parts(lambda record, offered: Decision((step,), settled=True), lambda record: "written", lambda record, text: (), lambda said, changes, standards: [""] * len(changes))
    response = respond_to_request(Asked("Please note that I should buy paint", person="u1", subject=HOME), operations(quest), parts)
    assert response.text == "Your note \u201cbuy paint\u201d is saved on \u201cFix the house\u201d."
    assert quest.notes[HOME][-1] == {"text": "buy paint"}


# ---- held for a yes by the host ------------------------------------------------------------------------------------------------------------------------------------------

class Records(Quest):
    """Quest with an experiment, a teammate and a removal that is remembered."""

    def __init__(self):
        super().__init__()
        self.experiments = [{"research_question_id": "rq_1", "question": "Does a morning run help?", "kind": "custom"}]
        self.deleted = []

    def list_experiments(self, quest_id):
        return self.experiments

    def delete_experiment(self, quest_id, research_question_id):
        self.deleted.append((quest_id, research_question_id))
        return True

    def list_assignable_members(self, quest_id):
        return [{"user_id": "66aa66aa66aa66aa66aa66aa", "name": "Dana Lee"}]


def keeping():
    kept = []

    def hold(held):
        kept.append(held)
        return "dec_1"
    return kept, hold


DELETE = ("delete_quest_experiment", {"research_question_id": "rq_1"})


def test_a_removal_is_filed_with_its_name_and_carried_out_only_after_the_yes():
    quest = Records()
    kept, hold = keeping()
    system = operations(quest, hold=hold)
    assert listed(system)["delete_quest_experiment"].open
    receipt = call(system, *DELETE)
    assert receipt.state == "waiting" and receipt.reference == "dec_1" and quest.deleted == []
    held, = kept
    assert held.words.splitlines() == ["Delete the experiment on \u201cFix the house\u201d?", "Experiment: Does a morning run help?"]
    done = carry_out_approved(Means(registry=registry_for(quest), client_factory=lambda: quest, hold=hold), held.operation, held.inputs, "u1", held.quest_id)
    assert done.state == "done" and quest.deleted == [(HOME, "rq_1")] and len(kept) == 1


def test_what_cannot_be_named_is_not_put_up_for_a_yes():
    quest = Records()
    kept, hold = keeping()
    receipt = call(operations(quest, hold=hold), "delete_quest_experiment", {"research_question_id": "rq_missing"})
    assert receipt.state == "refused" and kept == [] and quest.deleted == []


def test_a_host_that_keeps_nothing_leaves_a_removal_closed():
    assert not listed(operations(Records()))["delete_quest_experiment"].open


def test_naming_somebody_else_is_filed_by_their_name_wherever_it_is_named():
    quest = Records()
    kept, hold = keeping()
    system = operations(quest, hold=hold)
    receipt = call(system, "create_task", {"text": "call the roofer", "new_goal": {"title": "Roof", "assignee": "66aa66aa66aa66aa66aa66aa"}})
    assert receipt.state == "waiting"
    assert "Who: Dana Lee" in kept[0].words and "66aa" not in kept[0].words


def test_a_filing_that_fails_is_refused_and_nothing_happens():
    quest = Records()
    receipt = call(operations(quest, hold=lambda held: ""), *DELETE)
    assert receipt.state == "refused" and quest.deleted == []


def test_the_quest_the_chat_is_on_is_told_with_its_current_state():
    quest = Quest()
    quest.list_my_quests = lambda: [{"quest_id": RUN, "name": "Run a marathon", "current_state": "Spending is capped at 300 USD."}, {"quest_id": SWIM, "name": "Swim"}]
    system = QuestOperations(Means(registry=registry_for(quest), client_factory=lambda: quest), Turn())
    assert "capped at 300 USD" in system.named(RUN) and "Run a marathon" in system.named(RUN)
    assert "state" not in system.named(SWIM) and system.named("quest_other") == ""


def test_a_log_read_from_elsewhere_brings_the_current_state_of_its_quest_once():
    quests = (ReachableQuest(RUN, "Run a marathon", stands="Spending is capped at 300 USD."), ReachableQuest(SWIM, "Swim", stands="Two lanes."))
    result = ToolResult(True, "Shoes: 90", data={"quest_ids": [RUN]})
    away = read_receipt(result, ReadFrom("read_collection", quests=quests))
    assert [p.text for p in away.passages] == ["Shoes: 90", "Spending is capped at 300 USD."] and not away.partial and not away.passages[1].open_to_all
    assert len(read_receipt(result, ReadFrom("read_collection", RUN, RUN, quests)).passages) == 1


def test_a_log_read_with_no_quest_open_lists_the_quests_it_belongs_to():
    quest = Quest()
    quest.list_my_quests = lambda: [{"quest_id": RUN, "name": "Run a marathon", "current_state": "Spending is capped at 300 USD."}]
    quest.list_collections = lambda: [{"id": "c1", "name": "Costs", "type": "tracker", "custom_fields": [], "linked_quest_ids": [RUN]}]
    registry = registry_for(quest)
    registry.get("read_collection").handler = lambda args, ctx: ToolResult(True, "Shoes: 90", data={"quest_ids": [RUN]})
    system = QuestOperations(Means(registry=registry, client_factory=lambda: quest), Turn())
    assert "Spending is capped at 300 USD." in [p.text for p in system.carry_out("read_collection", {"collection": "Costs"}, "u1", "").passages]
    quest.notes[RUN] = [{"text": f"note {n}", "author_label": "Ana", "created_at": f"2026-03-0{n}T10:00:00Z"} for n in range(1, 6)]
    read = system.carry_out("read_collection", {"collection": "Costs"}, "u1", "").passages
    assert [p.text for p in read][-3:] == ["note 3", "note 4", "note 5"] and "holds where the current state says otherwise" in read[-1].where
    quest.broken.add("read")
    assert "Shoes: 90" in [p.text for p in system.carry_out("read_collection", {"collection": "Costs"}, "u1", "").passages], "the log is told when the notes can't be read"


def test_a_change_of_a_quests_fields_is_told_in_the_words_that_were_saved():
    inputs = {"quest_id": HOME, "user_asked_for_this_field": True, "human_statement": "done means dry", "fields": {"acceptance_criteria": "The roof is dry."}}
    now, aim = sentences_for("update_quest_fields", values_of(inputs, {}, "Fix the house"))
    assert now == "On Fix the house, the acceptance criteria now reads \u201cThe roof is dry\u201d."
    assert aim == "change the acceptance criteria of Fix the house"


def test_a_new_goal_is_told_with_the_check_that_was_saved_for_it():
    said = goal_sentence("create_quest_goal", {"title": "Dry the roof", "criteria": "Two rains and no drip."}, {"period": "2026_04"}, None, "Fix the house")
    assert said == "The goal \u201cDry the roof\u201d is on Fix the house, April 2026. It is done when this holds: \u201cTwo rains and no drip\u201d."


class Household(Quest):
    """A quest with two people on it who share a first name, and a third."""

    def list_assignable_members(self, quest_id):
        return [{"user_id": "u1", "name": "Ana Silva", "email": "silva@example.org"}, {"user_id": "u2", "name": "Ana Reis", "email": "reis@example.org"},
                {"user_id": "u3", "name": "Bo Lund", "email": "bo@example.org"}]


def filled(system, name, **given):
    return {**{key: "blue door" for key in system.entries()[name].operation.inputs.get("required") or ()}, **given}


@pytest.mark.parametrize("who, as_given", [("Ana Silva", "u1"), ("silva@example.org", "u1"), ("u1", "u1"), ("Ana", "Ana"), ("Ana Reis", "Ana Reis"), ("Bo", "Bo"), ("Joana", "Joana")])
def test_the_persons_own_name_is_themselves_and_a_shared_name_is_not(who, as_given):
    system = operations(Household())
    call_made = system.settle(system.entries()["create_quest_goal"], filled(system, "create_quest_goal", assignee=who, steps=[{"title": "call", "assignee": who}]), "u1", HOME)
    assert (call_made.inputs["assignee"], call_made.inputs["steps"][0]["assignee"]) == (as_given, as_given)
    assert others_named(call_made.inputs, "u1") is (as_given != "u1")


def test_a_goal_under_their_own_name_is_made_at_once_and_waits_only_while_all_their_changes_do():
    asks = []
    system = operations(Household(), hold=lambda held: asks.append(held) or "ask_1")
    goal = filled(system, "create_quest_goal", assignee="Ana Silva")
    assert call(system, "create_quest_goal", goal).state != "waiting" and not asks
    assert system.hold("create_quest_goal", goal, "u1", HOME).state == "waiting" and asks


def test_the_goals_of_a_quest_come_with_its_newest_notes_once_a_turn():
    quest = Quest()
    system = operations(quest)
    first, again = call(system, "list_quest_goals"), call(system, "list_quest_goals")
    assert first.passages[-1].text == "the roof leaks" and "no goal has" in first.passages[-1].where and not first.partial
    assert len(again.passages) == len(first.passages) - 1
    quest.broken.add("read")
    assert call(operations(quest), "list_quest_goals").state == "done"


def test_an_offer_carries_what_the_plan_gives_and_the_page_that_says_so():
    from quest_ai_runner.body.hands.system_operations import reads
    receipt = reads.offer_subscription(None)
    page = receipt.passages[0]
    assert receipt.open_to_all and page.open_to_all and "questions about how Quest works" in page.text and page.reference.startswith("https://")


def test_a_goal_put_on_an_hour_that_is_taken_says_so_and_names_the_next_free_time():
    quest = Quest()
    system = QuestOperations(Means(registry=registry_for(quest), client_factory=lambda: quest), Turn(message="call at two"))
    system.busy = [{"day": "2126-04-02", "start": 825, "end": 900, "name": "Dentist"}, {"day": "2126-04-02", "start": 900, "end": 930, "name": "Pick up the cake"}]
    taken, free = {"due_date": "2126-04-02", "start_time": "14:00", "duration_minutes": 30}, {"due_date": "2126-04-02", "start_time": "11:00"}

    assert "Dentist" in system.now_meets(taken) and "15:30" in system.now_meets(taken)
    assert system.now_meets(free) == "" == system.now_meets({"due_date": "2126-04-02"})


def test_a_plan_for_today_is_told_the_open_goals_it_leaves_behind_once():
    """1 Jan 2027: a new block was planned at 10:40 while earlier goals of the day stayed open in the past."""
    from datetime import datetime, timezone
    from quest_ai_runner.body.hands.system_operations.cards import Waiting
    from quest_ai_runner.consciousness.request_intake.local_time import PERSON_ZONE
    token = PERSON_ZONE.set(timezone.utc)
    try:
        quest = Quest()
        system = QuestOperations(Means(registry=registry_for(quest), client_factory=lambda: quest), Turn(message="a time block now, then a nap"))
        today = datetime.now(timezone.utc).date().isoformat()
        row = lambda start, end, name, goal: {"day": today, "start": start, "end": end, "name": name, "goal_id": goal}
        system.busy = [row(0, 0, "Prompt about the brand", "goal_brand"), row(1439, 1440, "Evening walk", "goal_walk"), row(0, 0, "Dentist", "")]
        assert system.left_behind() == ""      # nothing was planned today yet
        system.waiting.append(Waiting("create_quest_goal", {"title": "Get AI prompts going", "due_date": today, "start_time": "10:40", "duration_minutes": 15}, "", "x"))
        told = system.left_behind()
        assert "Prompt about the brand" in told and "goal_brand" in told and "Evening walk" not in told and "Dentist" not in told
        assert system.left_behind() == ""
        system.told_left_behind.clear()
        system.waiting.append(Waiting("update_goal", {"goal_id": "goal_brand", "due_date": today, "start_time": "23:00"}, "", "y"))
        assert system.left_behind() == ""
    finally:
        PERSON_ZONE.reset(token)
