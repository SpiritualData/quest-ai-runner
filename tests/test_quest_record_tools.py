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

    def create_entry(self, collection_id, field_values, created_at=None):
        self.calls.append(("create_entry", collection_id, dict(field_values)))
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
    assert out.ok and "90 days (was 70 days), so it runs until April 1, 2026" in out.text
    assert client.calls == [("edit_quest_field", "q-1", {"timeline_days": 90})] and out.data["restore"] == {"timeline_days": 70}
    assert call(client, "update_quest_settings", quest_id="q-1", area_of_life="health").ok
    assert client.calls[-1] == ("set_quest_area", "q-1", "cat_health")
    assert not call(client, "update_quest_settings", quest_id="q-1", area_of_life="gardening").ok
    assert call(client, "revert_quest_settings", quest_id="q-1", restore={"timeline_days": 70}).ok
    assert client.calls[-1] == ("edit_quest_field", "q-1", {"timeline_days": 70})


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
    assert asked == [("Walk daily", {"end_date": "2027-03-31", "area": None, "conv_id": "c1"})]
    assert not specs["propose_quest"].handler({}, ToolContext()).ok
