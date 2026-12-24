"""The ``get_schedule`` tool (success, failed read, day passed through, registered as a standard read) and ``start_time`` on the two goal tools
(a valid time makes a day goal with the scheduled fields; a bad time or length is refused and nothing is sent). A fake Quest client stands in for the API."""
import pytest

from quest_ai_runner import api
from quest_ai_runner.body.hands.quest_operations import tools_quest_goals as goals
from quest_ai_runner.body.hands.quest_operations import tools_quest_schedule as schedule
from quest_ai_runner.body.hands.quest_operations import tools_quest_standard as standard
from quest_ai_runner.body.internal_context.quest.client.quest_client_support import WriteResult
from quest_ai_runner.world.tools.tools import ToolContext, build_tool_registry
from quest_ai_runner.world.tools.tools_status import ToolStatus

CREDS = {"QUEST_BASE_URL": "https://example.invalid", "QUEST_API_KEY": "key"}
TEXT = "Tomorrow, Wednesday 9 December:\n09:00-10:00 Write report\nFree: 10:00-12:00"


class ScheduleClient:
    def __init__(self, payload, error=""):
        self.payload, self.last_error, self.days = payload, error, []

    def get_schedule(self, day="today"):
        self.days.append(day)
        return self.payload


def read(client, **args):
    return schedule.get_schedule_spec(CREDS, client_factory=lambda: client).handler(args, ToolContext())


def test_an_empty_day_is_said_to_be_empty():
    payload = {"success": True, "day": "2026-12-15", "label": "Tuesday, December 15, 2026", "relative": "today", "scheduled": [], "unscheduled": [], "gaps": [],
               "text": "Tuesday, December 15, 2026 (today), UTC:\nNothing at a set time."}
    assert read(ScheduleClient(payload)).text == "Nothing is scheduled for Tuesday, December 15, 2026 (today)."


def test_success_returns_the_dict_and_its_text_and_passes_the_day_through():
    payload = {"success": True, "day": "2026-12-09", "scheduled": [], "text": TEXT}
    client = ScheduleClient(payload)
    result = read(client, day="tomorrow")
    assert result.ok and result.data == payload and result.text == TEXT + "\nOverlaps: none"
    assert client.days == ["tomorrow"]
    read(client)
    assert client.days[-1] == "today"
    read(client, day="2026-12-09")
    assert client.days[-1] == "2026-12-09"


def item(name, start, end, **more):
    return {"start": start, "end": end, "name": name, "kind": "goal", **more}


def test_the_tool_states_which_timed_items_overlap_so_the_model_reports_instead_of_judging():
    day = [item("Long run", "07:00", "08:30"), item("Team call", "08:00", "08:30"), item("Write report", "09:00", "10:00"), item("Lunch", "08:30", "09:00")]
    result = read(ScheduleClient({"success": True, "day": "2026-12-09", "scheduled": day, "text": TEXT}))
    assert result.text.splitlines()[-1] == "Overlaps: Long run 07:00-08:30 with Team call 08:00-08:30"
    clear = read(ScheduleClient({"success": True, "day": "2026-12-09", "scheduled": day[2:], "text": TEXT}))
    assert clear.text.splitlines()[-1] == "Overlaps: none"


def test_items_that_only_touch_or_are_marked_free_or_have_no_time_are_not_overlaps():
    from quest_ai_runner.body.hands.quest_operations.tools_quest_schedule import overlaps_of
    assert overlaps_of([item("A", "09:00", "10:00"), item("B", "10:00", "11:00")]) == []
    assert overlaps_of([item("A", "09:00", "10:00"), item("Holiday", "09:30", "11:00", transparent=True)]) == []
    assert overlaps_of([item("A", "09:00", "10:00"), {"name": "B"}, "x", item("C", "xx", "10:30")]) == []
    assert overlaps_of([item("A", "09:00", "11:00"), item("B", "09:30", "10:00"), item("C", "10:30", "12:00")]) == [
        "A 09:00-11:00 with B 09:30-10:00", "A 09:00-11:00 with C 10:30-12:00"]


def test_a_text_that_already_states_its_overlaps_gets_no_second_line_and_a_payload_with_no_list_is_passed_through():
    said = TEXT + "\nOverlaps: none"
    assert read(ScheduleClient({"success": True, "scheduled": [], "text": said})).text == said
    assert read(ScheduleClient({"success": True, "text": TEXT})).text == TEXT


@pytest.mark.parametrize("payload", [None, {"success": False, "error": "I could not read 'x' as a day."}])
def test_a_failed_read_says_nothing_may_be_assumed(payload):
    result = read(ScheduleClient(payload, error="HTTP 500"), day="tomorrow")
    assert not result.ok and "could not be read" in result.text and "Do not assume" in result.text
    assert "HTTP 500" in result.text or "could not read 'x'" in result.text


def test_it_is_a_standard_read_in_the_catalog_and_exported():
    assert api.get_schedule_spec is schedule.get_schedule_spec
    spec = build_tool_registry(CREDS).get("get_schedule")
    assert spec is not None and spec.mutates is False and spec.origin == "standard"
    assert "free" in spec.keywords and "list_quest_goals" in spec.when_not_to_use
    assert [k for k in spec.parameters["properties"]] == ["day"]


MEMBERS = [{"user_id": "u1", "name": "Ann Example", "email": "ann@example.invalid"}]


class GoalClient:
    def __init__(self):
        self.calls = []

    def list_assignable_members(self, quest_id):
        return MEMBERS

    def list_quest_goals(self, quest_id, **kw):
        return {"period_groups": [{"goals": []}]}

    def create_goal(self, title, **kw):
        self.calls.append((title, kw))
        return WriteResult({"id": "g_new", "title": title, "period": kw.get("period")}, id="g_new")


def create(client, **over):
    args = {"title": "Write report", "period": "2026_W50", "quest_id": "q1", "user_asked_for_this_field": True, **over}
    return standard.create_quest_goal_spec(CREDS, client_factory=lambda: client).handler(args, ToolContext(quest_id="q1"))


def ensure(client, **over):
    args = {"title": "Write report", "quest_id": "q1", **over}
    return goals.create_or_update_quest_goal_spec(CREDS, client_factory=lambda: client).handler(args, ToolContext(quest_id="q1"))


def test_create_with_start_time_is_a_day_goal_with_the_scheduled_fields():
    client = GoalClient()
    assert create(client, due_date="2026-12-09", start_time="09:00", duration_minutes=60).ok
    title, kw = client.calls[0]
    assert kw["period"] == "2026-12-09" and kw["scheduled_date"] == "2026-12-09"
    assert kw["scheduled_start"] == "2026-12-09T09:00:00" and kw["scheduled_duration"] == 60


def test_duration_defaults_to_30_and_a_day_period_can_stand_for_the_day():
    client = GoalClient()
    assert create(client, period="2026-12-09", start_time="7:05").ok
    kw = client.calls[0][1]
    assert kw["period"] == "2026-12-09" and kw["scheduled_start"] == "2026-12-09T07:05:00" and kw["scheduled_duration"] == 30


def test_without_start_time_nothing_scheduled_is_sent():
    client = GoalClient()
    assert create(client, due_date="2026-12-09").ok
    kw = client.calls[0][1]
    assert kw["period"] == "2026_W50" and "scheduled_start" not in kw and "scheduled_duration" not in kw


@pytest.mark.parametrize("over", [
    {"start_time": "25:00"}, {"start_time": "9am"}, {"start_time": "09:60"},
    {"start_time": "09:00", "duration_minutes": 4}, {"start_time": "09:00", "duration_minutes": 1441},
    {"start_time": "09:00", "duration_minutes": "soon"}, {"duration_minutes": 30},
    {"start_time": "09:00"}])        # the last has no day: a week period and no due_date
def test_create_refuses_a_bad_time_length_or_missing_day_and_sends_nothing(over):
    client = GoalClient()
    result = create(client, **({"due_date": "2026-12-09"} if over != {"start_time": "09:00"} else {}), **over)
    assert not result.ok and result.status is ToolStatus.REFUSED and "nothing was written" in result.text
    assert client.calls == []


def test_ensure_goal_with_start_time_writes_a_day_goal_at_that_time():
    client = GoalClient()
    result = ensure(client, due_date="2026-12-09", start_time="14:30", duration_minutes=45)
    assert result.ok
    title, kw = client.calls[0]
    assert kw["period"] == "2026-12-09" and kw["scheduled_start"] == "2026-12-09T14:30:00" and kw["scheduled_duration"] == 45
    assert kw["scheduled_date"] == "2026-12-09"


def test_ensure_refuses_a_bad_time_and_writes_nothing():
    client = GoalClient()
    result = ensure(client, due_date="2026-12-09", start_time="noon")
    assert not result.ok and client.calls == []
    result = ensure(client, due_date="2026-12-09", start_time="09:00", duration_minutes=2000)
    assert not result.ok and client.calls == []


def test_a_goal_placed_over_something_says_what_it_overlaps_and_the_next_free_time():
    from quest_ai_runner.body.muscle_memory.standard_operations import with_clash
    day = {"day": "2026-01-08", "scheduled": [{"start": "13:45", "end": "15:00", "name": "Dentist"}, {"start": "15:10", "end": "16:00", "name": "Team call"},
                                              {"start": "14:00", "end": "17:00", "name": "Reading week", "transparent": True}]}
    days = {}
    with_clash("get_schedule", {"day": "tomorrow"}, {"ok": True, "data": day}, days)
    placed = with_clash("create_quest_goal", {"due_date": "2026-01-08", "start_time": "14:00", "duration_minutes": 30}, {"ok": True, "data": {"id": "g1"}}, days)
    assert placed["data"]["clash"] == "It overlaps Dentist (1:45 PM to 3:00 PM). The next free time is 4:00 PM, if you want me to move it." and placed["data"]["id"] == "g1"
    clear = {"ok": True, "data": {"id": "g2"}}
    assert with_clash("create_quest_goal", {"due_date": "2026-01-08", "start_time": "12:00", "duration_minutes": 30}, clear, days) is clear
    assert with_clash("create_quest_goal", {"due_date": "2026-01-09", "start_time": "14:00"}, clear, days) is clear
