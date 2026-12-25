"""A turn's changes under its reply: waiting while "Allow all" is off, undone by the person's own words, and run once from the card. Fakes only."""
from quest_ai_runner.api import Means, ToolRegistry, ToolSpec, practiced_run, run_step_of
from quest_ai_runner.body.hands.system_operations.cards import back_of_step, done_record, record_of, take_backs_of
from quest_ai_runner.body.hands.system_operations.quest_operations import QuestOperations, Turn
from quest_ai_runner.world.tools.tools import ToolResult

PERSON = "person-1"


def registry(calls):
    def handler(name):
        def run(args, ctx):
            calls.append((name, args))
            return ToolResult(True, f"{name} done", data={"id": "goal_9"})
        return run

    spec = lambda name, *required: ToolSpec(name=name, description=name, handler=handler(name),      # noqa: E731
                                            parameters={"type": "object", "required": list(required), "properties": {key: {"type": "string"} for key in required}})
    return ToolRegistry([spec("create_quest_goal", "title"), spec("delete_quest_goal", "goal_id")])


def test_a_change_that_waits_goes_on_the_card_and_runs_once_the_button_is_pressed():
    calls = []
    means = Means(registry=registry(calls))
    system = QuestOperations(means, Turn(message="add stretch", cards=True))

    receipt = system.hold("create_quest_goal", {"title": "stretch"}, PERSON)

    assert receipt.state == "waiting" and calls == [] and len(system.waiting) == 1
    record = record_of("awaiting_approval", [(w.operation, w.inputs) for w in system.waiting], "add stretch", means.registry.get)
    ran = practiced_run(record, {}, run_step_of(means, PERSON, "add stretch"))
    assert ran["ok"] and [name for name, _ in calls] == ["create_quest_goal"] and ran["view"]["undoable"]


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
    assert said == ["Create quest goal \u201cstretch\u201d; Looking up quest goals", "The goal is on Run."]
    trace = next(e["data"] for e in events if e["type"] == "work_trace")
    assert trace["counts"]["read"] == 1 and "My secret plan" not in str(trace)
