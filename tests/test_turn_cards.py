"""A turn's changes under its reply: waiting while "Allow all" is off, undone by the person's own words, and run once from the card. Fakes only."""
import pytest

from quest_ai_runner.body.muscle_memory.practiced_actions import view_of
from quest_ai_runner.body.muscle_memory.reply_presentation import Names
from quest_ai_runner.api import Means, ToolRegistry, ToolSpec, practiced_run, run_step_of
from quest_ai_runner.body.hands.system_operations.cards import back_of_step, changes_in, done_record, record_of, take_backs_of
from quest_ai_runner.body.hands.system_operations.quest_operations import QuestOperations, Turn
from quest_ai_runner.world.tools.tools import ToolResult

PERSON = "person-1"


def registry(calls):
    def handler(name):
        def run(args, ctx):
            calls.append((name, args))
            return ToolResult(True, f"{name} done", data={"id": "goal_9"})
        return run

    spec = lambda name, *required, optional=(): ToolSpec(name=name, description=name, handler=handler(name),      # noqa: E731
                                            parameters={"type": "object", "required": list(required), "properties": {key: {"type": "string"} for key in (*required, *optional)}})
    return ToolRegistry([spec("create_quest_goal", "title", optional=("start_time",)), spec("delete_quest_goal", "goal_id")])


def test_a_change_that_waits_goes_on_the_card_and_runs_once_the_button_is_pressed():
    calls = []
    means = Means(registry=registry(calls))
    system = QuestOperations(means, Turn(message="add stretch", cards=True))

    receipt = system.hold("create_quest_goal", {"title": "stretch"}, PERSON)

    assert receipt.state == "waiting" and calls == [] and len(system.waiting) == 1
    record = record_of("awaiting_approval", [(w.operation, w.inputs) for w in system.waiting], "add stretch", means.registry.get)
    ran = practiced_run(record, {}, run_step_of(means, PERSON, "add stretch"))
    assert ran["ok"] and [name for name, _ in calls] == ["create_quest_goal"] and ran["view"]["undoable"]


def test_a_card_that_holds_two_changes_gives_each_only_its_own_values():
    calls = []
    means = Means(registry=registry(calls))
    record = record_of("awaiting_approval", [("create_quest_goal", {"title": "rise", "start_time": "07:00"}), ("create_quest_goal", {"title": "curtains"})], "add two", means.registry.get)

    by_words = practiced_run(record, {}, run_step_of(means, PERSON, "add two"))
    by_button = practiced_run(record, {"1.title": "rise early", "2.title": "curtains"}, run_step_of(means, PERSON, "add two"))

    assert by_words["ok"] and by_button["ok"]
    assert "rise early" in by_button["reply"] and "curtains" in by_button["reply"] and by_button["view"]["undoable"]      # both are told, and both can be taken back
    assert by_button["record"]["edited"] == ["Title: rise early"] and "set this themselves" in " ".join(changes_in(by_button["record"]))
    assert [back["arguments"]["goal_id"] for step in by_words["record"]["steps"] for back in back_of_step(step)] == ["goal_9", "goal_9"]
    assert {p["name"]: p["group"] for p in view_of(record)["parameters"]}["2.title"] == "2"
    assert [args for _, args in calls] == [{"title": "rise", "start_time": "07:00"}, {"title": "curtains"}, {"title": "rise early", "start_time": "07:00"}, {"title": "curtains"}]


def test_a_plan_the_reply_explained_stays_readable_once_it_ran_and_was_taken_back():
    means = Means(registry=registry([]))
    record = {**record_of("awaiting_approval", [("create_quest_goal", {"title": "rise"}), ("create_quest_goal", {"title": "curtains"})], "", means.registry.get), "told": True}
    ran = practiced_run(record, {}, run_step_of(means, PERSON))

    for view in (ran["view"], view_of({**ran["record"], "state": "undone"})):
        assert view["told"] and [p["value"] for p in view["parameters"] if p["name"].endswith(".title")] == ["rise", "curtains"]
    assert not ran["view"]["correctable"] and "told" not in view_of({**record, "told": False})


def test_one_day_held_under_two_names_is_shown_once():
    means = Means(registry=ToolRegistry([ToolSpec(name="create_quest_goal", description="", handler=lambda args, ctx: ToolResult(True, ""), parameters={"type": "object", "required": ["title"],
                  "properties": {"title": {"type": "string"}, "period": {"type": "string"}, "due_date": {"type": "string"}}})]))
    shown = lambda **inputs: [p["name"] for p in view_of(record_of("awaiting_approval", [("create_quest_goal", {"title": "swim", **inputs})], "", means.registry.get))["parameters"]]      # noqa: E731

    assert shown(period="2026-12-26", due_date="2026-12-26") == ["title", "due_date"] and shown(period="2026_52") == ["title", "period"]


def test_with_no_card_and_no_asks_a_change_that_waits_is_not_made():
    calls = []
    receipt = QuestOperations(Means(registry=registry(calls)), Turn()).hold("create_quest_goal", {"title": "stretch"}, PERSON)

    assert receipt.state == "refused" and calls == []


def test_a_later_turn_takes_back_what_was_made_without_another_yes():
    calls = []
    means = Means(registry=registry(calls))
    record = done_record([("create_quest_goal", {"title": "stretch"}, {"id": "goal_9"}, "", {})], "add stretch", means.registry.get)
    take_backs = take_backs_of([{"by": "assistant", "text": "Added.", "record": record}])

    QuestOperations(means, Turn(take_backs=take_backs)).carry_out("delete_quest_goal", {"goal_id": "goal_9"}, PERSON)
    other = QuestOperations(means, Turn(take_backs=take_backs)).carry_out("delete_quest_goal", {"goal_id": "goal_1"}, PERSON)

    assert calls[0][0] == "delete_quest_goal" and len(calls) == 1 and other.state == "refused"


def test_what_a_change_replaced_is_what_takes_it_back():
    step = {"call": "update_goal", "arguments": {"goal_id": "goal_9", "start_time": "16:00"}, "before": {"start_time": "15:00", "due_date": "2026-03-04"}}

    assert back_of_step(step) == [{"call": "update_goal", "arguments": {"goal_id": "goal_9", "start_time": "15:00", "due_date": "2026-03-04"}}]


def test_a_goal_named_without_its_quest_is_looked_up_by_itself():
    from quest_ai_runner.body.hands.system_operations.cards import goal_row

    class Client:
        def get_goal(self, goal_id):
            return {"id": goal_id, "title": "Run", "quest_id": "q1"} if goal_id == "g1" else {}

    assert goal_row(Client, {"goal_id": "g1"}, "")["quest_id"] == "q1"
    assert goal_row(Client, {"goal_id": "g2"}, "") is None and goal_row(Client, {}, "") is None and goal_row(object, {"goal_id": "g1"}, "") is None


def test_progress_says_what_is_being_done_and_only_a_receipt_says_done():
    from hubofhubs.api import Passage, Receipt, request_flow_Step
    from quest_ai_runner.consciousness.request_intake.chat_events import ChatHost

    events = []
    host = ChatHost(events.append, PERSON, lambda: False, lambda: (), "shared")
    steps = [request_flow_Step("create_quest_goal", {"title": "stretch"}), request_flow_Step("list_quest_goals", {})]
    host.tell(steps, ())
    host.tell(steps, [Receipt("list_quest_goals", "done", passages=(Passage("private words", where="My secret plan", open_to_all=True),)),
                      Receipt("create_quest_goal", "done", "adds", said="The goal is on Run.")])

    said = [e["text"] for e in events if e["type"] == "status"]
    host.busy("answering")
    assert [e["data"]["doing"] for e in events if e["type"] == "status"] == ["changing", "working", "answering"]      # by which a screen in another language says it
    assert said == ["Preparing goal \u201cstretch\u201d, looking at your goals", "The goal is on Run."]
    trace = next(e["data"] for e in events if e["type"] == "work_trace")
    assert trace["counts"]["read"] == 1 and "My secret plan" not in str(trace)


def chat_with(conversation=(), **kept):
    from datetime import datetime
    from quest_ai_runner.api import Chat

    return Chat(person=PERSON, words="yes", now=datetime(2026, 3, 4, 9, 0), conversation=conversation, cards=True, changes_wait=True, **kept)


def test_a_yes_runs_the_waiting_change_once_and_the_earlier_card_says_so():
    from quest_ai_runner.consciousness.request_intake.chat_state import RUN_WAITING, ConversationOperations

    calls, taken = [], []
    means = Means(registry=registry(calls))
    record = record_of("awaiting_approval", [("create_quest_goal", {"title": "stretch"})], "add stretch", means.registry.get)
    chat = chat_with(({"by": "assistant", "text": "Create it?", "record": record},), claim_waiting=lambda card: not taken and not taken.append(1))
    system = ConversationOperations(QuestOperations(means, Turn(cards=True)), chat, means, lambda event: None)

    offered = next(o for o in system.offered() if o.name == RUN_WAITING)
    first = system.hold(RUN_WAITING, {"changes": {"title": "stretch more"}}, PERSON)
    again = system.hold(RUN_WAITING, {}, PERSON)

    assert "stretch" in offered.does and first.state == "done" and again.state == "already_so"
    assert [args["title"] for _, args in calls] == ["stretch more"] and system.target["record"]["state"] == "done"


def test_a_detail_they_take_off_the_card_is_not_asked_for():
    from quest_ai_runner.consciousness.request_intake.chat_state import RUN_WAITING, ConversationOperations

    calls = []
    means = Means(registry=registry(calls))
    record = record_of("awaiting_approval", [("create_quest_goal", {"title": "speak", "start_time": "07:00"})], "speak at seven", means.registry.get)
    chat = chat_with(({"by": "assistant", "text": "Speak at seven?", "record": record},), claim_waiting=lambda card: True, release_waiting=lambda card: None)
    system = ConversationOperations(QuestOperations(means, Turn(cards=True)), chat, means, lambda event: None)

    receipt = system.hold(RUN_WAITING, {"changes": {"title": "speak right after dinner", "start_time": ""}}, PERSON)

    assert receipt.state == "done" and [(args["title"], args.get("start_time")) for _, args in calls] == [("speak right after dinner", None)]


def test_brainstorming_is_switched_by_an_operation_and_what_an_unfinished_request_did_is_known():
    from quest_ai_runner.consciousness.request_intake.chat_state import BRAINSTORMING, ConversationOperations
    from quest_ai_runner.consciousness.request_intake.chat_turn import done_before_stopping

    events = []
    system = ConversationOperations(QuestOperations(Means(), Turn()), chat_with(mode="brainstorm"), Means(), events.append)
    assert next(o for o in system.offered() if o.name == BRAINSTORMING).ends_only_talk
    assert system.carry_out(BRAINSTORMING, {}, PERSON).state == "done" and events == [{"type": "mode_signal", "data": {"signal": "exit_brainstorm"}}]

    step = {"call": "create_quest_goal", "arguments": {"title": "stretch"}}
    reply = {"by": "assistant", "text": "Out of time.", "record": {"state": "done", "unfinished": "add two", "steps": [step]}}
    assert done_before_stopping((reply,)) == (("create_quest_goal", {"title": "stretch"}),)


def test_learning_runs_behind_the_reply_and_not_for_a_chat_others_read():
    from hubofhubs.api import Asked, Receipt, RequestRecord
    from quest_ai_runner.consciousness.request_intake.chat_learning import learn_after

    learned = []

    class Cards:
        def record(self, words, outcome):
            learned.append((words, outcome["response"]))

    record = RequestRecord(Asked("yes")).received((Receipt("list_quest_goals", "done"),))
    learn_after(chat_with(), record, "Done.", Cards(), None).join(timeout=5)

    assert learned == [("yes", "Done.")] and learn_after(chat_with(shared=True), record, "Done.", Cards(), None) is None


def test_a_card_under_an_earlier_reply_is_corrected_where_it_waits():
    from quest_ai_runner.consciousness.request_intake.chat_state import RUN_WAITING, ConversationOperations

    calls = []
    means = Means(registry=registry(calls))
    record = record_of("awaiting_approval", [("create_quest_goal", {"title": "stretch"})], "add stretch", means.registry.get)
    conversation = ({"by": "assistant", "id": "m1", "text": "Create it?", "record": record}, {"by": "person", "text": "Swimming, not stretching."},
                    {"by": "assistant", "id": "m2", "text": "Swimming it is."})
    system = ConversationOperations(QuestOperations(means, Turn(cards=True)), chat_with(conversation), means, lambda event: None)

    run = next(o for o in system.offered() if o.name == RUN_WAITING)
    receipt = system.hold(RUN_WAITING, {"changes": {"title": "swim"}}, PERSON)      # "yes, change that too" is a yes to the change of the card

    assert "last spoken of" in run.not_for.lower() and receipt.state == "done" and "swim" in receipt.said and calls == []
    assert system.target["message_id"] == "m1" and system.target["record"]["state"] == "awaiting_approval"
    assert system.target["record"]["proposed_steps"][0]["arguments"]["title"] == "swim"

    assert system.hold(RUN_WAITING, {"changes": {"title": "swim"}}, PERSON).state == "done" and [args["title"] for _, args in calls] == ["swim"]      # the card says so already: only the yes is new


def test_of_two_cards_that_wait_only_the_one_meant_is_changed_and_a_call_that_does_not_say_is_refused():
    from quest_ai_runner.consciousness.request_intake.chat_state import CANCEL_WAITING, EDIT_WAITING, RUN_WAITING, ConversationOperations

    calls = []
    means = Means(registry=registry(calls))
    card = lambda title: record_of("awaiting_approval", [("create_quest_goal", {"title": title})], title, means.registry.get)      # noqa: E731
    conversation = ({"by": "assistant", "id": "m1", "text": "?", "record": card("rise at seven")}, {"by": "assistant", "id": "m2", "text": "?", "record": card("buy curtains")})
    system = ConversationOperations(QuestOperations(means, Turn(cards=True)), chat_with(conversation), means, lambda event: None)

    unsaid = system.hold(EDIT_WAITING, {"changes": {"title": "rise at six"}}, PERSON)
    edited = system.hold(EDIT_WAITING, {"card": "rise at seven", "changes": {"title": "rise at six"}}, PERSON)
    system.hold(CANCEL_WAITING, {"card": "Buy curtains"}, PERSON)      # as the screen writes it

    assert unsaid.state == "refused" and edited.state == "done" and "rise at seven" in edited.said
    misnamed = system.hold(EDIT_WAITING, {"card": "rise at seven", "changes": {"heading": "rise at six"}}, PERSON)
    assert misnamed.state == "refused" and "title" in misnamed.why
    of_changes = next(o for o in system.offered() if o.name == EDIT_WAITING).inputs["properties"]["changes"]
    assert set(of_changes["properties"]) == {"title"} and of_changes["additionalProperties"] is False
    assert next(o for o in system.offered() if o.name == RUN_WAITING).inputs["required"] == ["card", "said_of_card"]
    became = {t["message_id"]: t["record"] for t in (system.target, *system.target["others"])}
    assert became["m1"]["proposed_steps"][0]["arguments"]["title"] == "rise at six" and became["m2"]["state"] == "cancelled" and calls == []


def test_what_was_changed_at_once_stays_with_the_card_beside_it_and_can_be_taken_back():
    from quest_ai_runner.api import practiced_run
    from quest_ai_runner.body.hands.system_operations.cards import finished, last_change_of, taken_back_record

    means = Means(registry=registry([]))
    quest = QuestOperations(means, Turn(message="stretch, and add swim", cards=True))
    quest.carry_out("create_quest_goal", {"title": "stretch"}, PERSON)
    quest.hold("create_quest_goal", {"title": "swim"}, PERSON)
    out = finished(chat_with(), means, quest)

    assert out["practiced"]["state"] == "awaiting_approval" and out["practiced"]["also"]["state"] == "done"
    entry = {"by": "assistant", "id": "m1", "text": "", "record": out["practiced_record"]}
    assert take_backs_of((entry,)) == {("delete_quest_goal", "goal_9")} and last_change_of((entry,)) is not None
    where, record = taken_back_record((entry,), [("delete_quest_goal", {"goal_id": "goal_9"})])
    assert where["id"] == "m1" and record["state"] == "awaiting_approval" and record["also"]["state"] == "undone"
    assert practiced_run(out["practiced_record"], {}, run_step_of(means, PERSON, ""))["view"]["also"]["state"] == "done"


def test_a_bare_yes_makes_only_the_card_the_newest_reply_was_about():
    from hubofhubs.intelligence.mind.one_worker.tools import tool_of
    from quest_ai_runner.consciousness.request_intake.chat_state import EDIT_WAITING, LAST_SPOKEN_OF, NAMED, ONLY_THE_CHANGE, RUN_WAITING, ConversationOperations

    calls = []
    means = Means(registry=registry(calls))
    card = lambda title: record_of("awaiting_approval", [("create_quest_goal", {"title": title})], title, means.registry.get)      # noqa: E731
    talk = [{"by": "assistant", "id": "m1", "text": "?", "record": card("rise at seven")}, {"by": "assistant", "id": "m2", "text": "?", "record": card("buy curtains")}]
    turn = lambda conversation: ConversationOperations(QuestOperations(means, Turn(cards=True)), chat_with(tuple(conversation)), means, lambda event: None)      # noqa: E731

    corrected = turn(talk)
    corrected.hold(EDIT_WAITING, {"card": "rise at seven", "changes": {"title": "rise at six"}}, PERSON)
    talk[0] = {**talk[0], "record": corrected.target["record"]}
    after = turn([*talk, {"by": PERSON, "text": "At six."}, {"by": "assistant", "id": "m3", "text": "The card is changed."}])
    yes = {"said_of_card": LAST_SPOKEN_OF}
    assert "said_of_card" in tool_of(next(o for o in after.offered() if o.name == RUN_WAITING)).schema["required"]      # its own inputs don't clash with those every change has

    assert after.current == {"rise at six"}
    assert after.hold(RUN_WAITING, {"card": "buy curtains", **yes}, PERSON).state == "refused" and calls == []
    assert after.hold(RUN_WAITING, {"card": "rise at six", "said_of_card": ONLY_THE_CHANGE}, PERSON).state == "already_so" and calls == []
    assert after.hold(RUN_WAITING, {"card": "rise at six", **yes}, PERSON).state == "done" and [args["title"] for _, args in calls] == ["rise at six"]
    assert after.hold(RUN_WAITING, {"card": "buy curtains", "said_of_card": NAMED}, PERSON).state == "done"
    since = turn([*talk, {"by": "assistant", "id": "m3", "text": "The card is changed."}, {"by": "assistant", "id": "m4", "text": "Wrens trill."}])
    assert since.current == frozenset() and since.hold(RUN_WAITING, {"card": "rise at six", **yes}, PERSON).state == "refused"


def test_a_goal_of_their_life_beside_the_quests_needs_no_quest():
    calls = []

    class Quests:
        def create_goal(self, title, *, period, quest_id=None, **fields):
            calls.append((title, quest_id))
            return {"id": "goal_1", "name": title}
    from quest_ai_runner.body.hands.quest_operations.tools_quest_standard import create_quest_goal_spec
    means = Means(registry=ToolRegistry([create_quest_goal_spec({}, Quests)]))
    given = {"title": "See a friend", "period": "2099-01-04", "user_asked_for_this_field": True}
    system = QuestOperations(means, Turn(cards=True))
    assert system.hold("create_quest_goal", given, PERSON).state == "refused" and not system.waiting
    waits = system.hold("create_quest_goal", {**given, "of_no_quest": True}, PERSON, "quest-1")
    record = record_of("awaiting_approval", [(w.operation, w.inputs) for w in system.waiting], "", means.registry.get)
    assert "your own days" in waits.why and "of_no_quest" not in str(view_of(record)["parameters"])
    assert practiced_run(record, {}, run_step_of(means, PERSON, ""))["ok"] and calls == [("See a friend", None)]


def test_a_plan_nobody_asked_for_can_be_proposed_only_where_a_card_shows_it():
    from quest_ai_runner.body.hands.system_operations.lean import PROPOSABLE, LeanOperations

    offered = lambda cards: {o.name for o in LeanOperations(QuestOperations(Means(registry=registry([])), Turn(cards=cards))).offered() if o.proposable}      # noqa: E731
    assert offered(True) and offered(True) <= PROPOSABLE and offered(False) == set()


def test_a_change_that_holds_a_record_as_a_value_is_drawn():
    record = done_record([("create_quest_goal", {"title": "swim", "start_time": {"hour": 7}, "due_date": "2026-12-26"}, {"id": "goal_9"}, "", {}, "Made.")], "", registry([]).get)
    assert "start_time" in [p["name"] for p in view_of(record)["parameters"]]


def test_a_card_that_cannot_be_drawn_costs_no_reply_unless_a_change_waits_on_it(monkeypatch):
    from types import SimpleNamespace

    from quest_ai_runner.consciousness.request_intake import chat_turn

    def broken(*args):
        raise TypeError("no card")
    monkeypatch.setattr(chat_turn, "finished", broken)
    assert chat_turn.drawn(None, None, SimpleNamespace(waiting=[])) == {}
    with pytest.raises(TypeError):
        chat_turn.drawn(None, None, SimpleNamespace(waiting=["a change"]))


def test_a_change_that_would_meet_something_is_handed_back_once_with_what_it_meets():
    spec = ToolSpec(name="create_quest_goal", description="", handler=lambda args, ctx: ToolResult(True, ""),
                    parameters={"type": "object", "required": ["title"], "properties": {key: {"type": "string"} for key in ("title", "due_date", "start_time", "duration_minutes")}})
    system = QuestOperations(Means(registry=ToolRegistry([spec])), Turn(message="plan it", cards=True))
    system.busy = [{"day": "2099-12-28", "start": 600, "end": 780, "name": "Glaze bowls", "goal_id": "g1"}]
    put = lambda title, hour: system.hold("create_quest_goal", {"title": title, "due_date": "2099-12-28", "start_time": hour}, PERSON)      # noqa: E731

    met = put("call the landlord", "11:00")

    assert met.state == "refused" and "Glaze bowls" in met.why and "10:00 to 13:00" in met.why and not system.waiting
    assert put("call the landlord", "13:00").state == "waiting"
    assert "call the landlord" in put("rest", "13:10").why      # what was proposed in this turn takes its hour too
    assert put("rest", "13:10").state == "waiting"              # the same hour again is meant


def test_a_change_that_leaves_the_regular_days_of_its_quest_is_handed_back_once():
    spec = ToolSpec(name="reschedule_goal", description="", handler=lambda args, ctx: ToolResult(True, ""), parameters={"type": "object", "required": ["goal_id"], "properties": {key: {"type": "string"} for key in ("goal_id", "due_date")}})
    system = QuestOperations(Means(registry=ToolRegistry([spec])), Turn(message="lighten it", cards=True))
    system.regular = [{"quest_id": "q1", "days": [1, 3], "said": "Tuesday and Thursday", "goals": ["g1"]}]

    assert system.leaves({"goal_id": "g1", "due_date": "2099-12-28"}) == "Tuesday and Thursday" and not system.leaves({"title": "breakfast", "due_date": "2099-12-28"})      # a Monday
    assert not system.leaves({"goal_id": "g1", "due_date": "2099-12-29"}) and not system.leaves({"goal_id": "g2", "due_date": "2099-12-28"}) and not system.leaves({"goal_id": "g1"})
    system.busy = [{"goal_id": "g1", "day": "2099-12-28", "start": 540, "end": 720, "name": "Long run"}]
    assert not system.leaves({"goal_id": "g1", "due_date": "2099-12-28"})      # it stands there already: what was refused once cost whoever waited a whole turn


def test_a_search_comes_with_its_first_pages_and_a_page_that_never_answers_holds_nobody_up(monkeypatch):
    import threading
    from types import SimpleNamespace as Found

    from quest_ai_runner.body.hands.system_operations import reads
    from quest_ai_runner.body.hands.system_operations.entries import Call
    never = threading.Event()

    class Web:
        def search(self, query):
            return Found(kind="query", text="Three pages.", error="", hits=[{"url": f"https://{n}.example"} for n in ("slow", "one", "two")])

        def fetch(self, url, focus=None):
            if "slow" in url:
                never.wait(5)
            return Found(kind="read", text=f"{url} on {focus}", error="", hits=[])
    monkeypatch.setattr(reads, "BESIDE_SECONDS", 0.3)
    monkeypatch.setattr(reads, "PAGE_SECONDS", 0.1)
    means = Means(registry=ToolRegistry([]), web=Web())
    got = reads.web_search(means, Call({"query": "knee"}, PERSON, "", "", tuple))
    late = reads.read_web_page(means, Call({"url": "https://slow.example"}, PERSON, "", "", tuple))
    never.set()
    assert [p.reference for p in got.passages[1:]] == ["https://one.example", "https://two.example"] and all(p.open_to_all for p in got.passages)
    assert late.state == "failed" and "in time" in late.why


def test_an_answer_the_ai_suggests_waits_on_the_card_and_what_they_said_of_themselves_does_not():
    ran = []

    def spec(name, *inputs):
        return ToolSpec(name=name, handler=lambda args, ctx: ran.append(name) or ToolResult(ok=True, text="Kept."), description=name, mutates=True, origin="standard",
                        parameters={"type": "object", "properties": {key: {"type": "string"} for key in inputs}})

    system = QuestOperations(Means(registry=ToolRegistry([spec("suggest_answer", "question_id", "question", "answer"), spec("remember_preference", "text", "about")])), Turn(message="short please", cards=True))
    held = system.hold("suggest_answer", {"question_id": "ab12", "question": "Which debt first?", "answer": "The 24% card"}, PERSON)
    assert held.state == "waiting" and "The 24% card" in held.why and "ab12" not in held.why and ran == []
    assert system.hold("remember_preference", {"text": "Short", "about": "replies"}, PERSON).state == "done" and ran == ["remember_preference"]
    system.hold("suggest_answer", {"question_id": "ab12", "question": "Which debt first?", "answer": "The smallest card"}, PERSON)
    system.hold("suggest_answer", {"question_id": "cd34", "question": "Which day?", "answer": "Friday"}, PERSON)
    assert [w.inputs["answer"] for w in system.waiting] == ["The smallest card", "Friday"]      # a second thought takes the place of the first
    assert Names().show("days", ["Mon", "Thu"]) == "Mon, Thu"


def test_every_change_that_gives_back_what_was_there_can_be_undone():
    """The undo of an entry, a setting, a habit or a booking link puts back what the change itself said was there before."""
    from quest_ai_runner.body.hands.system_operations.cards import done_record, last_change_of
    gave = {
        "add_collection_entry": ({"collection_id": "c1", "entry_id": "e1", "undo_mode": "delete", "old": None}, {"collection_id": "c1", "entry_id": "e1", "mode": "delete"}),
        "update_collection_entry": ({"collection_id": "c1", "entry_id": "e1", "undo_mode": "restore", "restore": {"cost": 100}},
                                    {"collection_id": "c1", "entry_id": "e1", "mode": "restore", "restore": {"cost": 100}}),
        "update_quest_habit": ({"habit_id": "h1", "restore": {"duration": 10}}, {"habit_id": "h1", "restore": {"duration": 10}}),
        "change_account_setting": ({"key": "emails", "old": True, "new": False}, {"key": "emails", "value": True}),
        "update_scheduling_link": ({"link_id": "l1", "restore": {"is_active": True}}, {"link_id": "l1", "restore": {"is_active": True}}),
    }
    for operation, (data, arguments) in gave.items():
        record = done_record([(operation, {}, data, "", {}, "It is so now.")], "their words", lambda name: None)
        said, calls = last_change_of([{"by": "assistant", "text": "Done.", "record": record}])
        assert said == "It was: It is so now." and [c["arguments"] for c in calls] == [arguments], operation


def test_a_change_that_cannot_say_all_that_was_there_offers_no_undo():
    from quest_ai_runner.body.hands.system_operations.cards import done_record, last_change_of
    for operation, data in (("update_quest_habit", {"habit_id": "h1", "restore": {}}), ("add_collection_entry", {"collection_id": "c1", "entry_id": "e1"})):
        record = done_record([(operation, {}, data, "", {}, "It is so now.")], "their words", lambda name: None)
        assert last_change_of([{"by": "assistant", "text": "Done.", "record": record}]) is None


def test_a_change_on_the_card_can_be_taken_off_until_the_card_is_drawn_and_put_back():
    from quest_ai_runner.consciousness.request_intake.chat_state import ConversationOperations

    means = Means(registry=registry([]))
    quest = QuestOperations(means, Turn(message="add stretch", cards=True))
    system = ConversationOperations(quest, chat_with(()), means, lambda event: None)
    first, second = system.hold("create_quest_goal", {"title": "stretch"}, PERSON), system.hold("create_quest_goal", {"title": "walk"}, PERSON)

    assert system.unshown((first, second)) == (first, second)
    put_back = system.set_aside((first,))
    assert [w.inputs["title"] for w in quest.waiting] == ["walk"]
    system.hold("create_quest_goal", {"title": "swim"}, PERSON)
    put_back()
    assert [w.inputs["title"] for w in quest.waiting] == ["stretch", "walk"]
