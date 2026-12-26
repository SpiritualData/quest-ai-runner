"""The operations the request flow offers: one for each thing a person can do, within a size, each call still carried out by the declared operation behind it."""
import json
from unittest import mock

from hubofhubs.api import tool_of

from quest_ai_runner.body.hands.quest_operations.tools_quest_ops import goal_line, goal_row
from quest_ai_runner.body.hands.quest_operations.tools_quest_work import delete_quest_goal_spec
from quest_ai_runner.body.hands.system_operations.cards import done_record, last_change_of, take_backs_of
from quest_ai_runner.body.hands.system_operations.lean import BUDGET_CHARS, LEAN, NOT_OFFERED, UNDO, LeanOperations
from quest_ai_runner.body.hands.system_operations.quest_operations import Means, QuestOperations, Turn
from quest_ai_runner.intelligence.critical_thinking.esoi_application import status_snapshot
from tests.test_quest_operations import HOME, RUN, Quest, registry_for


class Day(Quest):
    def create_goal(self, title, period=None, quest_id=None, **fields):
        goal = {"id": f"goal_{len(self.goals) + 1}", "name": title, "title": title, "period": period, "completed": False, **fields}
        self.goals.append(goal)
        return goal

    def update_goal(self, goal_id, fields):
        goal = next(g for g in self.goals if g["id"] == goal_id)
        goal.update(fields)
        return goal

    def delete_goal(self, goal_id):
        self.goals[:] = [g for g in self.goals if g["id"] != goal_id]
        return {"deleted": True}


def lean(quest=None, turn=None, last=None):
    quest = quest or Day()
    registry = registry_for(quest)
    return LeanOperations(QuestOperations(Means(registry=registry, client_factory=lambda: quest), turn or Turn(message="do it")), last_change=last), quest


def size(operations):
    tools = [tool_of(operation) for operation in operations]      # the closed ones too: the most the list can be
    return sum(len(tool.description) + len(json.dumps(tool.schema)) for tool in tools)


def test_the_whole_tool_list_stays_within_its_size():
    system, _ = lean(last=("It was: a change.", []))

    assert size(system.offered()) <= BUDGET_CHARS, size(system.offered())


def test_every_declared_operation_is_offered_through_one_of_them_or_is_named_as_no_tool():
    system, _ = lean()
    covered = {target for entry in LEAN for target in entry.targets} | NOT_OFFERED

    assert [name for name in system.quest.entries() if name not in covered] == []


def test_a_goal_is_added_and_moved_and_each_receipt_says_all_that_is_now_so():
    system, quest = lean()

    added = system.carry_out("add_goal", {"title": "stretch", "when": "2026-12-24", "time": "15:00", "quest": "Run a marathon"}, "u1", "")
    moved = system.carry_out("change_goal", {"goal_id": quest.goals[-1]["id"], "time": "16:00", "quest": "Run a marathon"}, "u1", "")

    assert (added.operation, added.state) == ("add_goal", "done")
    assert "stretch" in added.said and "Run a marathon" in added.said and "Thursday 24 December 2026 at 3 pm" in added.said
    assert "4 pm (was 3 pm)" in moved.said and moved.operation == "change_goal"


def test_the_last_change_is_taken_back_by_the_calls_it_recorded():
    system, quest = lean(turn=Turn(message="add it"))
    system.carry_out("add_goal", {"title": "stretch", "when": "2026-12-24", "time": "15:00"}, "u1", RUN)
    system.carry_out("change_goal", {"goal_id": quest.goals[-1]["id"], "time": "16:00"}, "u1", RUN)
    record = done_record(system.turn.made[-1:], "make it 4", system.quest.means.registry.get, RUN)
    last = last_change_of(({"by": "assistant", "text": "Done.", "record": record},))
    again, _ = lean(quest, Turn(message="undo that"), last)

    offered = next(operation for operation in again.offered() if operation.name == UNDO)
    undone = again.carry_out(UNDO, {}, "u1", RUN)

    assert "4 pm (was 3 pm)" in offered.does
    assert undone.state == "done" and "T15:00" in quest.goals[-1]["scheduled_start"]
    assert last_change_of(({"by": "assistant", "text": "Undone.", "record": {**record, "state": "undone"}},)) is None


def test_two_goals_made_at_once_on_a_quest_and_on_none_are_both_taken_back():
    system, quest = lean(turn=Turn(message="add both"))
    before = len(quest.goals)
    system.carry_out("add_goal", {"title": "stretch", "when": "2026-12-24", "quest": "Run a marathon"}, "u1", RUN)
    system.carry_out("add_goal", {"title": "buy curtains", "when": "2026-12-24", "of_no_quest": True}, "u1", "")
    record = done_record(system.turn.made, "add both", system.quest.means.registry.get, RUN)
    talk = ({"by": "assistant", "text": "Done.", "record": record},)
    again, _ = lean(quest, Turn(message="take those back", take_backs=take_backs_of(talk)), last_change_of(talk))
    again.quest.means.registry.register(delete_quest_goal_spec({}, client_factory=lambda: quest))

    assert len(quest.goals) == before + 2
    undone = again.carry_out(UNDO, {}, "u1", RUN)

    assert undone.state == "done" and len(quest.goals) == before, undone.why


def test_several_fields_of_a_quest_are_one_call_and_one_receipt():
    system, quest = lean()
    quest.edit_quest_text = lambda field, value, **kwargs: {"revision_id": "r1", "where": f"the quest's {field}", "before": ""}

    receipt = system.carry_out("change_quest", {"name": "Marathon", "purpose": "to be fit"}, "u1", HOME)

    assert receipt.operation == "change_quest" and "Marathon" in receipt.said and "to be fit" in receipt.said


def test_a_goal_that_has_a_time_is_listed_with_it():
    row = goal_row({"id": "g1", "name": "Run", "scheduled_date": "2026-12-26", "scheduled_start": "2026-12-26T07:00:00", "scheduled_duration": 30}, {})
    assert "due 2026-12-26 at 07:00 for 30 minutes" in goal_line(row)
    assert " at " not in goal_line(goal_row({"id": "g2", "name": "Rest", "scheduled_date": "2026-12-26"}, {}))


def test_a_goal_of_a_week_and_a_quest_text_carry_their_standard_and_a_goal_of_a_day_none():
    of = lean()[0].standards
    assert of("add_goal", {"title": "Stretch", "when": "2026-12-26"}) == []
    week = of("add_goal", {"title": "Write my book", "when": "week"})
    assert [(s["input"], s["their_words_stand"]) for s in week] == [("title", True)] and "WEEK goal" in week[0]["standard"]
    outcome = of("change_quest", {"outcome": "I run marathons.", "start_date": "2027-01-01"})
    assert [s["input"] for s in outcome] == ["outcome"] and "end state" in outcome[0]["standard"]


def test_a_goal_with_no_quest_open_or_named_is_refused_with_the_quests_to_ask_about():
    receipt = lean()[0].carry_out("add_goal", {"title": "Buy supplies", "when": "week"}, "u1", "")
    assert receipt.state == "refused" and receipt.missing == ("quest",) and "ask them which quest" in receipt.why and "\u201c" in receipt.why


def test_no_em_dash_is_written_whatever_operation_writes():
    quest = Quest()
    lean(quest)[0].carry_out("add_goal", {"title": "Rest \u2014 then run", "when": "2026-12-26"}, "u1", RUN)
    assert "\u2014" not in json.dumps(quest.goals, ensure_ascii=False)


def test_work_for_an_ai_agent_goes_to_the_connected_queue_and_to_the_task_list_for_a_teammate():
    route = next(entry for entry in LEAN if entry.name == "hand_to_ai_agent").route
    work = {"goal": "A draft to the supplier exists, nothing sent", "start": "2026-12-25T07:30"}
    assert route(work, lambda target: True, Turn()) == [("hand_to_environment", work)]
    assert route({**work, "related_goal_id": "g1"}, lambda target: target != "create_task", Turn()) == [("hand_to_environment", work)]      # no task list here: the work still goes on
    name, given = route({**work, "brief": "Ask for the date.", "assignee_user_id": "u2"}, lambda target: True, Turn())[0]
    assert name == "create_task" and (given["scheduled_date"], given["scheduled_time"], given["assignee_user_id"]) == ("2026-12-25", "07:30", "u2")
    assert given["text"].startswith("Ask for the date.") and "nothing sent" in given["text"]


def test_where_one_quest_stands_includes_what_was_logged_on_it():
    quest = Day()
    system = LeanOperations(QuestOperations(Means(registry=registry_for(quest), client_factory=lambda: quest, record_reader=lambda quest_id: "Knee hurt, no running."),
                                            Turn(message="I missed a run")))
    assert any("Knee hurt" in passage.text for passage in system.carry_out("quest_status", {}, "u1", RUN).passages)


def test_where_one_quest_stands_includes_the_current_state_written_on_it():
    quest = Day()
    registry = registry_for(quest)
    rows = status_snapshot.reachable_quests(registry)
    with mock.patch.object(status_snapshot, "reachable_quests", lambda registry: [{**row, "stands": "About 2,400 words written."} for row in rows]):
        system = LeanOperations(QuestOperations(Means(registry=registry, client_factory=lambda: quest), Turn(message="How many words?")))
        assert any("2,400 words" in passage.text for passage in system.carry_out("quest_status", {}, "u1", RUN).passages)


def test_a_specification_is_read_from_the_quest_when_no_search_over_many_is_connected_and_a_named_record_comes_whole():
    problem = {"name": "Damp cellar", "description": "Water stands in the cellar", "impediment": "the drain is blocked"}
    records = {"problems": {"p1": problem, "p2": {"name": "Cold rooms"}}}
    system, quest = lean()
    from quest_ai_runner.body.internal_context.quest.spec_records import QuestSpecRecords
    connected = system.has
    system.has = lambda name: name not in ("find_specs", "show_spec", "search_cards_and_specs", "get_spec") and connected(name)

    with mock.patch.object(QuestSpecRecords, "read", lambda self, quest_id: records):
        searched = system.carry_out("read_spec", {"request": "budget"}, "u1", HOME)
        one = system.carry_out("read_spec", {"id": "p1"}, "u1", HOME)
        plain = system.carry_out("read_spec", {}, "u1", HOME)
        absent = system.carry_out("read_spec", {"id": "p9"}, "u1", HOME)

    assert [searched.state, plain.state] == ["done", "done"]
    assert "Damp cellar" in searched.passages[0].text and "drain" not in searched.passages[0].text and len(searched.passages) == 2
    assert [("drain is blocked" in p.text) for p in one.passages] == [True]
    assert not absent.passages and "No record there" in absent.said


def test_a_long_specification_says_how_much_of_it_was_not_read():
    from quest_ai_runner.body.hands.system_operations.receipts import SPEC_CHARS, spec_passages, ReadFrom
    rows = {f"p{i}": {"name": "n" * 200} for i in range(200)}
    passages, count = spec_passages({"problems": rows}, ReadFrom("read_spec_records", HOME, HOME))
    assert count == 200 and 0 < len(passages) < 200 and sum(len(p.text) for p in passages) <= SPEC_CHARS


def test_a_new_booking_link_is_not_turned_on_as_if_others_had_it():
    """ "Make me a link ..." came with active "on", which an existing link needs a yes for, so a link they had asked for in every detail only waited."""
    from quest_ai_runner.body.hands.system_operations.lean import set_booking_link
    assert set_booking_link({"duration_minutes": 30, "active": "on"}, None, None) == [("create_scheduling_link", {"duration_minutes": 30})]
    assert set_booking_link({"link": "coffee", "active": "on"}, None, None) == [("update_scheduling_link", {"link": "coffee", "active": "on"})]


def test_work_that_comes_back_is_queued_with_its_rhythm_and_said_so():
    from quest_ai_runner.body.hands.system_operations.entries import Call, Turn
    from quest_ai_runner.body.hands.system_operations.hand_off import hand_work, recurrence_of

    class Runner:
        def run_goal(self, *, goal, brief, start="", recurrence=None):
            self.got = (start, recurrence)
            return type("R", (), {"output": "", "decision_id": "", "met": True, "error": "", "deferred": True, "session_id": "t"})()

    class Once:
        def run_goal(self, *, goal, brief, start="", **more):
            raise AssertionError("it would run once")

    call = Call({"goal": "The spending is totaled", "start": "2026-12-28T08:00", "repeat": "weekly"}, "p1", "", "", lambda: ())
    runner = Runner()
    receipt = hand_work("hand_to_environment", runner, Turn(), call)
    assert runner.got == ("2026-12-28T08:00", {"frequency": "weekly", "days": ["Mon"], "time": "08:00"})
    assert "again every week on Monday," in receipt.said
    assert hand_work("hand_to_environment", Once(), Turn(), call).state == "refused"
    assert recurrence_of("") == {} and recurrence_of("daily", (), "2026-12-28") == {"frequency": "daily"}
