"""A turn's changes under its reply: waiting while "Allow all" is off, undone by the person's own words, and run once from the card. Fakes only."""
import pytest

from quest_ai_runner.body.muscle_memory.practiced_actions import view_of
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
    assert said == ["Creating quest goal \u201cstretch\u201d; Looking up quest goals", "The goal is on Run."]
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
