"""The collection, account-setting and scheduling-link tools over a fake client, and the undo a quick operation keeps for each write. No model, no network."""
import json

import pytest
from hubofhubs.api import operation_record
from hubofhubs.body.muscle_memory.operation_records import declared_of, undo_operation

from quest_ai_runner.api import ToolContext, record_tool_specs
from quest_ai_runner.body.internal_context.quest.client.quest_client_support import WriteResult
from quest_ai_runner.body.muscle_memory import practiced_outcomes
from quest_ai_runner.body.muscle_memory.operation_actions import original_of
from quest_ai_runner.body.muscle_memory.standard_operations import carry_out_request, standard_operations


class FakeClient:
    def __init__(self):
        self.calls = []
        self.collections = [
            {"id": "c-run", "name": "Run Log", "customFields": [{"id": "distance", "name": "Distance km", "type": "number"},
                                                               {"id": "effort", "name": "Effort", "type": "rating"},
                                                               {"id": "kind", "name": "Kind", "type": "dropdown", "options": ["Easy", "Long"]}]},
            {"id": "c-read", "name": "Reading", "type": "habit", "frequency": {"type": "daily"}, "customFields": []},
            {"id": "c-runs", "name": "Morning Run", "type": "habit", "frequency": {"type": "daily"}, "customFields": []},
        ]
        self.entries = {"c-run": [{"id": "e1", "fieldValues": {"distance": 5, "effort": 2}, "createdAt": "2026-01-02T12:00:00+00:00"},
                                  {"id": "e2", "fieldValues": {"distance": 7, "effort": 4}, "createdAt": "2026-01-03T12:00:00+00:00"}]}
        self.links = [{"id": "l1", "slug": "coffee-abc", "title": "Coffee chat", "bookingUrl": "https://app.example/book/coffee-abc", "durationMinutes": 30,
                       "workingDays": [0, 1, 2, 3, 4], "workingHours": {"start": "09:00", "end": "17:00"}, "isActive": True}]
        self.switch = True

    def list_collections(self):
        return self.collections

    def list_collection_entries(self, collection_id, *, page=0, limit=50):
        return {"items": list(self.entries.get(collection_id, [])), "pagination": {"has_next": False}}

    def create_entry(self, collection_id, field_values, created_at=None, **more):
        self.calls.append(("create_entry", collection_id, dict(field_values), created_at))
        entry = {"id": f"new{len(self.calls)}", "fieldValues": dict(field_values)}
        self.entries.setdefault(collection_id, []).append(entry)
        return WriteResult.from_payload(entry)

    def update_entry(self, collection_id, entry_id, field_values):
        self.calls.append(("update_entry", entry_id, dict(field_values)))
        return WriteResult.from_payload({"id": entry_id})

    def delete_entry(self, collection_id, entry_id):
        self.calls.append(("delete_entry", entry_id))
        return WriteResult.from_payload({"id": entry_id})

    def update_collection(self, collection_id, **fields):
        self.calls.append(("update_collection", collection_id, fields))
        return WriteResult.from_payload({"id": collection_id})

    def read_account_settings(self):
        return {"settings": [{"key": "habit_reminders", "name": "Habit reminders", "aliases": ["goal reminders"], "kind": "on_off", "value": self.switch},
                             {"key": "email_notifications", "name": "Email notifications", "aliases": ["email"], "kind": "on_off", "value": True}],
                "elsewhere": [{"what": "Password", "where": "the sign-in screen"}], "timezone_in_use": "UTC"}

    def change_account_setting(self, key, value, devices=None):
        self.calls.append(("change_account_setting", key, value, devices))
        old, self.switch = self.switch, value in (True, "on")
        return WriteResult.from_payload({"key": key, "old": old, "new": self.switch, "devices": {"d1": old, "d2": True}})

    def list_scheduling_links(self):
        return self.links

    def create_scheduling_link(self, fields):
        self.calls.append(("create_scheduling_link", fields))
        return WriteResult.from_payload({**self.links[0], "id": "l2", "title": fields["title"], "locationType": "google_meet", "windowDays": 14, "minNoticeMinutes": 120})

    def update_scheduling_link(self, link_id, fields):
        self.calls.append(("update_scheduling_link", link_id, fields))
        camel = {"duration_minutes": "durationMinutes", "working_days": "workingDays", "working_hours": "workingHours", "is_active": "isActive"}
        return WriteResult.from_payload({**self.links[0], **{camel.get(k, k): v for k, v in fields.items()}})


@pytest.fixture
def client():
    return FakeClient()


def call(client, tool, /, **args):
    specs = {spec.name: spec for spec in record_tool_specs(lambda: client)}
    return specs[tool].handler(args, ToolContext())


def test_reading_computes_the_figures_over_the_entries_returned(client):
    out = call(client, "read_collection", collection="my run log")
    assert out.ok and "Distance km: total 12, average 6 over 2" in out.text and "Effort: average 3" in out.text and "2 entries" in out.text


def test_reading_puts_the_largest_amounts_in_order(client):
    client.collections.append({"id": "c-cost", "name": "Costs", "customFields": [{"id": "item", "name": "Item", "type": "text"}, {"id": "usd", "name": "USD", "type": "number"}]})
    client.entries["c-cost"] = [{"id": f"x{n}", "fieldValues": {"item": item, "usd": usd}, "createdAt": f"2026-01-0{n}T12:00:00+00:00"}
                                for n, (item, usd) in enumerate((("Photos", 300), ("Wax", 420), ("Printer", 900), ("Domain", 45)), 1)]
    assert "Largest USD first: 900 (Printer), 420 (Wax), 300 (Photos)." in call(client, "read_collection", collection="Costs").text


def test_an_unclear_name_an_unknown_field_and_a_bad_value_write_nothing(client):
    assert "Run Log" in call(client, "add_collection_entry", collection="run", values={"Distance km": 1}).text
    assert "Effort" in call(client, "add_collection_entry", collection="Run Log", values={"Pace": 1}).text
    assert "1 to 5" in call(client, "add_collection_entry", collection="Run Log", values={"Effort": 9}).text
    assert "Easy, Long" in call(client, "add_collection_entry", collection="Run Log", values={"Kind": "sprint"}).text
    assert not client.calls


def test_an_entry_is_typed_and_a_habit_day_is_ticked(client):
    out = call(client, "add_collection_entry", collection="run log", values={"distance km": "6 km", "effort": "3", "kind": "easy"})
    assert out.ok and client.calls[-1][2] == {"distance": 6, "effort": 3, "kind": "Easy"} and out.data["undo_mode"] == "delete"
    assert call(client, "add_collection_entry", collection="reading habit", status="done").ok
    assert client.calls[-1][1] == "c-read" and client.calls[-1][2]["completionType"] == "yes"


def test_an_edit_needs_exactly_one_entry(client):
    none = call(client, "update_collection_entry", collection="Run Log", where={"Distance km": 100}, values={"Effort": 1})
    assert not none.ok and not client.calls
    out = call(client, "update_collection_entry", collection="Run Log", where={"Distance km": 7}, values={"Effort": 5})
    assert out.ok and client.calls[-1][:2] == ("update_entry", "e2") and out.data["restore"]["effort"] == 4


def test_one_entry_is_removed_and_said_with_what_is_left(client):
    assert not call(client, "remove_collection_entry", collection="Run Log").ok and not client.calls
    several = call(client, "remove_collection_entry", collection="Run Log", where={"Distance km": 100})
    assert not several.ok and not client.calls
    out = call(client, "remove_collection_entry", collection="Run Log", where={"Distance km": 7})
    assert out.ok and client.calls == [("delete_entry", "e2")] and "Distance km 7" in out.text and "What is left: 1 entry; Distance km total 5." in out.text


def test_an_entry_that_an_undo_could_not_give_back_whole_is_left_to_them(client):
    client.entries["c-run"][0]["fieldValues"]["story"] = "long " * 200
    out = call(client, "remove_collection_entry", collection="Run Log", where={"Distance km": 5})
    assert not out.ok and "themselves" in out.text and not client.calls


def test_a_field_is_added_beside_the_others_and_an_existing_one_is_not_doubled(client):
    assert "already" in call(client, "add_collection_field", collection="Run Log", name="effort", type="number").text
    out = call(client, "add_collection_field", collection="Run Log", name="Weather")
    assert out.ok and [f["id"] for f in client.calls[-1][2]["customFields"]] == ["distance", "effort", "kind", "weather"]


def test_a_setting_outside_the_list_says_where_it_is_changed(client):
    out = call(client, "change_account_setting", setting="password", value="x")
    assert not out.ok and "the sign-in screen" in out.text and not client.calls
    out = call(client, "change_account_setting", setting="goal reminders", value="off")
    assert out.ok and "on your account and 2 devices" in out.text and client.calls[-1][1:3] == ("habit_reminders", "off")


def test_a_booking_link_takes_only_what_was_said(client):
    out = call(client, "create_scheduling_link", title="Office hours", days="Tue and Thu", start="1pm")
    assert out.ok and client.calls[-1][1] == {"title": "Office hours", "working_days": [1, 3], "working_hours": {"start": "13:00"}}
    assert "/book/" in out.text and "did not say" in out.text
    assert call(client, "update_scheduling_link", link="coffee chats", active="off").ok
    out = call(client, "update_scheduling_link", link="coffee chat", end="3pm", days="Monday to Wednesday")
    assert out.ok and client.calls[-1][2] == {"working_days": [0, 1, 2], "working_hours": {"start": "09:00", "end": "15:00"}}


@pytest.mark.parametrize("operation, arguments, undone_by", [
    ("add_collection_entry", {"collection": "Run Log", "values": {"Effort": 3}}, "delete_entry"),
    ("update_collection_entry", {"collection": "Run Log", "where": {"Distance km": 7}, "values": {"Effort": 5}}, "update_entry"),
    ("remove_collection_entry", {"collection": "Run Log", "where": {"Distance km": 7}}, "create_entry"),
    ("change_account_setting", {"setting": "habit reminders", "value": "off"}, "change_account_setting"),
    ("update_scheduling_link", {"link": "coffee chat", "active": "off"}, "update_scheduling_link"),
    ("create_scheduling_link", {"title": "Office hours"}, "update_scheduling_link"),
])
def test_each_write_can_be_taken_back_from_what_it_recorded(client, operation, arguments, undone_by):
    written = call(client, operation, **arguments)
    assert written.ok, written.text
    declared = next(row for row in standard_operations() if row["name"] == operation)
    step = {"call": operation, "arguments": arguments, "ok": True, "text": written.text, "data": written.data}
    record = operation_record({"direct": True, "state": "done", "operation": operation, "steps": [step], "declared": declared_of(declared), "request": "do it",
                               "arguments": {name: {"value": value, "source": "stated"} for name, value in arguments.items()}}, original_of)
    ran = []

    def run_step(name, args):
        ran.append((name, args))
        out = call(client, name, **args)
        return {"ok": out.ok, "text": out.text, "data": out.data}

    undone = undo_operation(record, run_step)
    assert undone["ok"], undone
    assert client.calls[-1][0] == undone_by
    if operation == "change_account_setting":
        assert client.calls[-1][2] is True and client.calls[-1][3] == {"d1": True, "d2": True}
    if operation == "create_scheduling_link":
        assert client.calls[-1][2] == {"is_active": False}


@pytest.mark.parametrize("operation, request_text, arguments", [
    ("add_collection_entry", "log a 6 km run", {"collection": "Run Log", "values": {"Distance km": 6}}),
    ("add_collection_entry", "mark my reading habit done", {"collection": "reading habit", "values": {"status": "done"}}),
    ("add_collection_field", "add a Weather field to my run log", {"collection": "Run Log", "name": "Weather"}),
    ("update_collection_entry", "that 7 km run was effort 5", {"collection": "Run Log", "where": {"Distance km": 7}, "values": {"Effort": 5}}),
    ("update_collection_entry", "that run on 3 January was effort 5", {"collection": "Run Log", "where": {"date": "2026-01-03"}, "values": {"Effort": 5}}),
    ("create_scheduling_link", "make me a booking link called Office hours", {"title": "Office hours"}),
    ("update_scheduling_link", "turn off my coffee chat link", {"link": "coffee chat", "active": "off"}),
])
def test_a_request_takes_the_direct_path_without_asking_for_what_it_did_not_need(client, operation, request_text, arguments, tmp_path, monkeypatch):
    monkeypatch.setattr(practiced_outcomes, "DEFAULT_PATH", str(tmp_path / "outcomes.jsonl"))
    declared = next(row for row in standard_operations() if row["name"] == operation)
    replies = [json.dumps({"operation": operation, "confidence": 0.95, "whole_request": True, "calls": [{"call": operation, "arguments": arguments}]})]

    def run_step(name, args):
        out = call(client, name, **args)
        return {"ok": out.ok, "text": out.text, "data": out.data}

    out = carry_out_request(request_text, None, None, lambda prompt: replies.pop(0), run_step, context="Today is Friday.", found=[dict(declared, score=0.9)])
    assert out["direct"] and out.get("state", "done") == "done", out
    assert client.calls


def test_reading_without_a_name_lists_the_collections_with_their_fields(client):
    out = call(client, "read_collection")
    assert out.ok and "Run Log: Distance km (number); Effort (rating 1 to 5); Kind (choice: Easy, Long)" in out.text and "Reading (habit)" in out.text


def test_a_field_named_by_part_of_its_name_is_found_when_only_one_has_those_words(client):
    assert call(client, "add_collection_entry", collection="Run Log", values={"distance": 4}).ok
    assert client.calls[-1][2] == {"distance": 4}


class QuestClientFake:
    """A quest's settings and the areas of life."""

    def __init__(self):
        self.calls = []

    def get_my_quest(self, quest_id):
        return {"state": {"timeline_days": 70, "start_date": "2026-01-01", "category": "Career", "category_id": "cat_career"}}

    def edit_quest_field(self, quest_id, fields, **kwargs):
        self.calls.append(("edit_quest_field", quest_id, fields))
        return WriteResult.from_payload({"quest_id": quest_id})

    def list_areas(self):
        return [{"id": "cat_career", "name": "Career"}, {"id": "cat_health", "name": "Health"}]

    def set_quest_area(self, quest_id, category_id):
        self.calls.append(("set_quest_area", quest_id, category_id))
        return WriteResult.from_payload({"quest_id": quest_id})


def test_a_quests_timeline_and_area_change_and_can_be_put_back():
    client = QuestClientFake()
    out = call(client, "update_quest_settings", quest_id="q-1", timeline_days=90, area_of_life=[], start_date=[])
    assert out.ok and "90 days (was 70 days), counted from its start on January 1, 2026, so it runs until April 1, 2026" in out.text
    assert client.calls == [("edit_quest_field", "q-1", {"timeline_days": 90})] and out.data["restore"] == {"timeline_days": 70}
    assert call(client, "update_quest_settings", quest_id="q-1", area_of_life="health").ok
    assert client.calls[-1] == ("set_quest_area", "q-1", "cat_health")
    assert not call(client, "update_quest_settings", quest_id="q-1", area_of_life="gardening").ok
    assert call(client, "revert_quest_settings", quest_id="q-1", restore={"timeline_days": 70}).ok
    assert client.calls[-1] == ("edit_quest_field", "q-1", {"timeline_days": 70})


def test_a_quest_is_archived_brought_back_and_marked_as_reached():
    class Quest(QuestClientFake):
        archived = reached = False

        def get_my_quest(self, quest_id):
            return {"state": {"id": quest_id, "archived": self.archived, "goal_achieved": self.reached}}

        def set_quest_state(self, quest_id, state):
            self.calls.append(("set_quest_state", quest_id, state))
            self.archived, self.reached = state == "archived", state == "completed"
            return WriteResult.from_payload({"quest_id": quest_id})

    client = Quest()
    out = call(client, "update_quest_settings", quest_id="q-1", state="archived")
    assert out.ok and "archived" in out.text and "everything in it kept" in out.text and out.data["restore"] == {"state": "active"}
    again = call(client, "update_quest_settings", quest_id="q-1", state="archived")
    assert again.ok and "already" in again.text and len(client.calls) == 1
    assert call(client, "revert_quest_settings", quest_id="q-1", restore=out.data["restore"]).ok and not client.archived
    done = call(client, "update_quest_settings", quest_id="q-1", state="completed")
    assert done.ok and "marked as reached" in done.text and not done.data["restore"]
    refused = call(client, "update_quest_settings", quest_id="q-1", state="active")
    assert not refused.ok and "cannot be made active" in refused.text and client.reached


def test_an_existing_habit_is_changed_only_in_what_was_said_and_can_be_put_back():
    changed = []

    class Habits:
        def list_collections(self):
            return [{"id": "h1", "name": "Spanish practice", "type": "habit", "description": "Speak aloud", "frequency": {"type": "daily", "duration_minutes": 10}}]

        def update_habit(self, habit_id, **changes):
            changed.append((habit_id, changes))
            return WriteResult.from_payload({"id": habit_id})

    specs = {spec.name: spec for spec in record_tool_specs(Habits)}
    out = specs["update_quest_habit"].handler({"habit": "spanish practice", "duration": 15, "cue": "after dinner"}, ToolContext())
    assert out.ok, out.text
    assert changed[0] == ("h1", {"duration": 15, "description": "Speak aloud\nWhen: after dinner"})
    assert out.data["restore"] == {"duration": 10, "description": "Speak aloud"}
    assert specs["revert_quest_habit"].handler({"habit_id": "h1", "restore": out.data["restore"]}, ToolContext()).ok
    assert changed[1][1] == out.data["restore"]
    assert not specs["update_quest_habit"].handler({"habit": "spanish practice"}, ToolContext()).ok


def test_a_new_quest_is_only_ever_proposed():
    asked = []

    class Proposals:
        def propose_quest(self, outcome, **kwargs):
            asked.append((outcome, kwargs))
            return WriteResult.from_payload({"decision_id": "dec_1", "area": "Health", "end_date": "2027-03-31"})

    specs = {spec.name: spec for spec in record_tool_specs(Proposals)}
    out = specs["propose_quest"].handler({"outcome": "Walk daily", "end_date": "2027-03-31", "area_of_life": []}, ToolContext(meta={"conv_id": "c1"}))
    assert out.ok and "It is not created yet" in out.text and "March 31, 2027" in out.text and out.data["decision_id"] == "dec_1"
    assert asked == [("Walk daily by March 31, 2027", {"end_date": "2027-03-31", "area": None, "conv_id": "c1"})]
    assert not specs["propose_quest"].handler({}, ToolContext()).ok

    class Pressed(Proposals):
        def propose_quest(self, outcome, **kwargs):
            return WriteResult.from_payload({"decision_id": "dec_2", "created": True, "area": "Health", "end_date": "2027-03-31"})

    made = {spec.name: spec for spec in record_tool_specs(Pressed)}["propose_quest"].handler({"outcome": "Walk daily", "end_date": "2027-03-31"}, ToolContext())
    assert made.text.startswith("Created your new quest") and "not created" not in made.text


class HabitsFake:
    """One weekly habit and one monthly habit, and the writes made to them."""

    def __init__(self):
        self.calls = []

    def list_collections(self):
        return [{"id": "h1", "name": "Spanish practice", "type": "habit", "frequency": {"type": "weekly", "days": ["Mon"], "time": "08:00"}},
                {"id": "h2", "name": "Pay bills", "type": "habit", "frequency": {"type": "monthly", "days": ["1"]}}]

    def update_habit(self, habit_id, **changes):
        self.calls.append(("update_habit", habit_id, changes))
        return WriteResult.from_payload({"id": habit_id})

    def create_habit(self, quest_id, strategy_id, name, **fields):
        self.calls.append(("create_habit", name, fields))
        return WriteResult.from_payload({"id": "h3"})


def habit_tool(client, tool, **args):
    from quest_ai_runner.body.hands.quest_operations.tools_quest_standard import create_quest_habit_spec
    spec = create_quest_habit_spec({}, client_factory=lambda: client) if tool == "create_quest_habit" else {s.name: s for s in record_tool_specs(lambda: client)}[tool]
    return spec.handler(args, ToolContext())


def test_a_habits_days_and_time_are_stored_the_way_quest_stores_them():
    client = HabitsFake()
    assert habit_tool(client, "update_quest_habit", habit="spanish practice", days=["weekdays"], time="7am").ok
    assert client.calls[-1][2] == {"days": ["Mon", "Tue", "Wed", "Thu", "Fri"], "time": "07:00"}
    assert habit_tool(client, "update_quest_habit", habit="pay bills", days=["1st", "15"]).ok
    assert client.calls[-1][2] == {"days": ["1", "15"]}
    assert habit_tool(client, "create_quest_habit", quest_id="q-1", strategy_id="s-1", name="Stretch", days=["tuesday", "Thursdays"], time="2:30 pm",
                      user_asked_for_this_field=True).ok
    assert client.calls[-1][2]["days"] == ["Tue", "Thu"] and client.calls[-1][2]["time"] == "14:30"


@pytest.mark.parametrize("values", [{"days": ["someday"]}, {"time": "after lunch"}, {"time": "25:00"}, {"days": ["Mon"], "time": "early"}])
def test_a_habit_value_that_cannot_be_read_is_refused_and_nothing_is_stored(values):
    client = HabitsFake()
    changed = habit_tool(client, "update_quest_habit", habit="spanish practice", duration=15, **values)
    made = habit_tool(client, "create_quest_habit", quest_id="q-1", strategy_id="s-1", name="Stretch", user_asked_for_this_field=True, **values)
    assert not changed.ok and not made.ok and changed.text and made.text.startswith("Nothing was created") and client.calls == []
    assert not habit_tool(client, "update_quest_habit", habit="pay bills", days=["Monday"]).ok and client.calls == []


class PartlyWritingQuest(QuestClientFake):
    """``outcomes`` says, per setting, how its write ends: a payload, or an error."""

    def __init__(self, **outcomes):
        super().__init__()
        self.outcomes = outcomes

    def end(self, key):
        outcome = self.outcomes.get(key, {"ok": True})
        if isinstance(outcome, Exception):
            raise outcome
        return WriteResult.from_payload(outcome)

    def edit_quest_field(self, quest_id, fields, **kwargs):
        super().edit_quest_field(quest_id, fields)
        return self.end(next(iter(fields)))

    def set_quest_area(self, quest_id, category_id):
        super().set_quest_area(quest_id, category_id)
        return self.end("area_of_life")


def settings(client, **args):
    return call(client, "update_quest_settings", quest_id="q-1", **args)


def test_a_failed_area_write_says_what_did_change_and_keeps_its_undo():
    client = PartlyWritingQuest(area_of_life=RuntimeError("Quest did not answer."))
    out = settings(client, timeline_days=90, start_date="2026-02-01", area_of_life="health")
    assert out.ok and out.text.startswith("Only part of this was changed.") and "The area of life was not changed: Quest did not answer." in out.text
    assert "90 days (was 70 days)" in out.text and "start date is now 2026-02-01" in out.text and "Nothing was changed" not in out.text
    assert out.data["restore"] == {"timeline_days": 70, "start_date": "2026-01-01"} and "area_of_life" not in out.data["new"]


def test_a_held_write_is_not_overwritten_by_the_next_one():
    held = {"applied": False, "pending_approval": True, "decision_id": "d-1"}
    out = settings(PartlyWritingQuest(start_date=held), timeline_days=90, start_date="2026-02-01", area_of_life="health")
    assert out.ok and "change to the start date is waiting" in out.text and "start date is now" not in out.text and "runs until April 1, 2026" in out.text
    assert out.data["restore"] == {"timeline_days": 70, "area_of_life": "cat_career"}
    waiting = settings(PartlyWritingQuest(timeline_days=held), timeline_days=90)
    assert not waiting.ok and waiting.status.value == "held" and waiting.data is None


def test_when_no_write_lands_nothing_is_reported_as_changed():
    broken = RuntimeError("Quest is down")
    out = settings(PartlyWritingQuest(timeline_days=broken, area_of_life=broken), timeline_days=90, area_of_life="health")
    assert not out.ok and "now" not in out.text and "Only part" not in out.text and "The timeline was not changed" in out.text


class PreferenceClient:
    """What the server keeps: remembered texts, one per line, added and never written over."""

    def __init__(self, saved="Longhand drafts first."):
        self.saved = saved
        self.calls = []

    def find_quest(self, *args, **kwargs):
        return [{"quest_id": "q1", "name": "Methods chapter"}]

    def remember_preference(self, text, quest_id="", replace=False):
        self.calls.append(("remember", text, quest_id, replace))
        before, duplicate = self.saved, text.lower() in self.saved.lower()
        if not duplicate:
            self.saved = text if replace or not before else f"{before}\n{text}"
        return WriteResult.from_payload({"added": "" if duplicate else text, "before": before, "where": "the preferences of Methods chapter", "duplicate": duplicate})


def preference_tool(client, name):
    spec = next(spec for spec in record_tool_specs(lambda: client) if spec.name == name)
    return lambda args: spec.handler(args, ToolContext())


def test_a_remembered_preference_is_added_skipped_when_said_and_replaced_only_on_request():
    client = PreferenceClient()
    remember = preference_tool(client, "remember_preference")
    added = remember({"text": "Writing before 10.", "quest_id": "q1", "about": "quest"})
    assert added.ok and "Methods chapter" in added.text and client.saved == "Longhand drafts first.\nWriting before 10."
    again = remember({"text": "Writing before 10.", "quest_id": "q1", "about": "quest"})
    assert again.ok and "already saved" in again.text and client.saved.count("Writing before 10.") == 1
    remember({"text": "Audio only.", "quest_id": "q1", "about": "quest", "replace": True})
    assert client.saved == "Audio only."
    remember({"text": "No calls on Fridays.", "quest_id": "q1", "about": "schedule"})
    assert not client.calls[-1][2], "a preference about the week in general is kept with no quest"


def test_the_quick_preference_operations_never_write_the_whole_value():
    by = {operation["name"]: operation for operation in standard_operations()}
    for name in ("remember_preference", "update_quest_preferences"):
        assert [step["call"] for step in by[name]["steps"]] == ["remember_preference"]
        assert by[name]["undo"]["steps"][0]["call"] == "revert_quest_text"


def test_a_new_length_also_replaces_the_timer_target_and_the_minutes_the_description_states():
    class Timer(FakeClient):
        def __init__(self):
            super().__init__()
            self.collections = [{"id": "h1", "name": "Speaking", "type": "habit", "description": "speaking aloud, 20 minutes",
                                 "frequency": {"type": "daily", "durationGoalMinutes": 20}, "customFields": []}]

        def update_habit(self, habit_id, **changes):
            self.calls.append(("update_habit", habit_id, changes))
            return WriteResult.from_payload({"id": habit_id})

    client = Timer()
    spec = next(spec for spec in record_tool_specs(lambda: client) if spec.name == "update_quest_habit")
    assert spec.handler({"habit": "Speaking", "duration": 10, "cue": "after dinner"}, ToolContext()).ok
    changes = client.calls[-1][2]
    assert changes["duration"] == 10 and changes["duration_goal_minutes"] == 10
    assert changes["description"] == "speaking aloud, 10 minutes\nWhen: after dinner"


LONG = "We tried a morning routine and it lapsed. " * 60      # far longer than a chat record keeps


class TextClient:
    """The server's side of a quest text: add or replace, keeping the earlier text whole under a revision id."""

    def __init__(self):
        self.text, self.revisions = LONG, {}

    def find_quest(self, *args, **kwargs):
        return [{"quest_id": "q1", "name": "Methods chapter"}]

    def edit_quest_text(self, field, value, *, quest_id="", add=True, user_requested=False, human_statement=""):
        before, revision = self.text, f"qt_{len(self.revisions) + 1}"
        self.text = f"{before}\n{value}" if add else value
        self.revisions[revision] = before
        return WriteResult.from_payload({"where": "the current state of Methods chapter", "before": before, "duplicate": False, "revision_id": revision})

    def restore_quest_text(self, revision_id):
        self.text = self.revisions[revision_id]
        return WriteResult.from_payload({})


@pytest.mark.parametrize("field,change,added", [("current_state", "add", True), ("current_state", "", True), ("current_state", "replace", False),
                                                ("acceptance_criteria", "add", True), ("name", "add", False), ("outcome", "", False)])
def test_a_quest_text_is_added_to_or_replaced_and_a_long_earlier_text_comes_back_whole(field, change, added):
    client = TextClient()
    specs = {spec.name: spec for spec in record_tool_specs(lambda: client)}
    written = specs[f"quick_write_{field}"].handler({"quest_id": "q1", "value": "Sleep came back.", "change": change, "user_asked_for_this_field": True}, ToolContext())
    assert written.ok, written.text
    assert client.text == (f"{LONG}\nSleep came back." if added else "Sleep came back.")
    assert written.data["new"] == "Sleep came back." and written.data["old"].startswith("We tried")
    operation = f"update_quest_{field}"
    before = original_of(operation, {}, [{"call": f"quick_write_{field}", "data": written.data}])
    assert before == {"revision_id": "qt_1"}
    step = {op["name"]: op for op in standard_operations()}[operation]["undo"]["steps"][0]
    assert step["call"] == "revert_quest_text"
    assert specs["revert_quest_text"].handler({"revision_id": before["revision_id"]}, ToolContext()).ok
    assert client.text == LONG


def test_every_quest_text_operation_is_direct_in_a_chat_and_undoable():
    offered = {spec.name for spec in record_tool_specs(TextClient)}
    by = {operation["name"]: operation for operation in standard_operations()}
    for field in ("outcome", "name", "purpose", "current_state", "acceptance_criteria", "scope"):
        operation = by[f"update_quest_{field}"]
        assert [step["call"] for step in operation["steps"]] == [f"quick_write_{field}"] and f"quick_write_{field}" in offered
        assert operation["undo"]["requires"] == ["before.revision_id"]
    assert not any(spec.name.startswith("quick_write_") for spec in record_tool_specs(TextClient, reads_only=True))


def test_a_quest_text_request_is_carried_out_directly_in_a_chat():
    client = TextClient()
    specs = {spec.name: spec for spec in record_tool_specs(lambda: client)}
    confirm = json.dumps({"operation": "update_quest_current_state", "confidence": 0.95, "whole_request": True, "calls": [{"call": "quick_write_current_state", "arguments": {
        "quest_id": "q1", "value": "Sleep came back", "change": "add", "user_asked_for_this_field": True}}]})

    def run_step(name, arguments):
        if name == "find_quest":
            return {"ok": True, "text": "- q1: Methods chapter", "data": [{"quest_id": "q1", "name": "Methods chapter"}]}
        result = specs[name].handler(dict(arguments), ToolContext())
        return {"ok": result.ok, "text": result.text, "data": result.data}

    out = carry_out_request("add to the current state of my methods chapter quest that sleep came back", None, [*specs, "find_quest"], lambda prompt: confirm, run_step)
    assert out["direct"] and out["state"] == "done" and out["practiced"]["undoable"], out.get("why")
    assert client.text == f"{LONG}\nSleep came back"


def test_news_that_changes_what_the_text_says_is_left_to_be_rewritten_and_writes_nothing():
    client = TextClient()
    specs = {spec.name: spec for spec in record_tool_specs(lambda: client)}
    result = specs["quick_write_current_state"].handler({"quest_id": "q1", "value": "The date slipped.", "change": "merge", "user_asked_for_this_field": True}, ToolContext())
    assert not result.ok and client.text == LONG and not client.revisions


def test_a_booking_link_nobody_named_gets_a_name_from_its_length(client):
    out = call(client, "create_scheduling_link", duration_minutes=30, days="Tue and Thu")
    assert out.ok and client.calls[-1][1]["title"] == "30 minute meeting"


def test_a_list_read_by_part_of_its_name_is_the_one_collection_sharing_that_word():
    from quest_ai_runner.body.hands.quest_operations.tools_quest_collections import only_sharing_a_word
    rows = [{"id": "1", "name": "Bathroom Tasks"}, {"id": "2", "name": "Run Log"}, {"id": "3", "name": "Reading"}]
    assert only_sharing_a_word("bathroom list", rows)["id"] == "1"
    assert only_sharing_a_word("kitchen list", rows) is None
    assert only_sharing_a_word("bathroom reading", rows) is None


def test_an_entry_is_read_with_its_year():
    from quest_ai_runner.body.hands.quest_operations.tools_quest_collections import day_label, day_read
    assert day_read("2026-12-05") == "Sat Dec 5, 2026" and day_label("2026-12-05") == "Sat Dec 5" and day_read("") == "no date" and day_read("soon") == "soon"
