"""The reads of what a quest keeps, answered with the dates and figures counted in code: an ask's age, notes and goals in a window, and the progress of
the measurable outcomes. No model call, no network."""
from datetime import date, datetime, timezone

import pytest

from quest_ai_runner.body.hands.quest_operations import tools_quest_ops as ops
from quest_ai_runner.body.hands.quest_operations.tools_quest_outcomes import list_quest_outcomes_spec
from quest_ai_runner.world.tools.tools import ToolContext

CREDS = {"QUEST_BASE_URL": "https://example.invalid", "QUEST_API_KEY": "key"}
TODAY = date(2026, 10, 16)


@pytest.fixture(autouse=True)
def fixed_today(monkeypatch):
    monkeypatch.setattr(ops, "today_date", lambda: TODAY)


class FakeClient:
    def __init__(self, notes=(), goals=(), outcomes=()):
        self.notes, self.goals, self.outcomes = list(notes), list(goals), outcomes

    def list_quest_notes(self, quest_id, limit=15):
        return self.notes[-limit:]

    def list_quest_goals(self, quest_id):
        return {"quest_id": quest_id, "period_groups": [{"time_scope": "week", "goals": self.goals}]}

    def list_assignable_members(self, quest_id):
        return []

    def list_quest_outcomes(self, quest_id):
        return self.outcomes


def note(day, text):
    return {"author_label": "ai", "created_at": f"{day}T10:00:00+00:00", "text": text}


def goal(name, done_on=None, added_on="2026-10-01"):
    return {"id": name, "name": name, "description": None, "time_scope": "week", "period": "2026_W42", "deadline": None, "scheduled_date": None,
            "completed": bool(done_on), "completed_at": f"{done_on}T09:00:00" if done_on else None, "created_at": f"{added_on}T09:00:00",
            "parent_goal_id": None, "assigned_to_user_id": None, "abandoned": False}


def test_an_ask_line_counts_the_days_open_from_when_it_was_first_seen_in_elapsed_days():
    now = datetime(2026, 10, 16, 6, 0, tzinfo=timezone.utc)
    assert ops.ask_days_open({"first_seen_at": "2026-09-15T08:00:00+00:00"}, now) == 30
    assert ops.ask_days_open({"first_seen_at": "2026-09-15T05:00:00Z"}, now) == 31
    assert ops.ask_days_open({"occurred_at": "2026-10-16T01:00:00"}, now) == 0
    assert ops.ask_days_open({"history": [{"at": "2026-10-14T06:00:00+00:00"}]}, now) == 2
    assert ops.ask_days_open({"text": "undated"}, now) is None


def test_an_ask_line_says_how_long_it_has_waited_and_on_whom():
    line = ops.ask_line({"key": "k1", "state": "open", "kind": "request", "text": "Send the route map", "first_seen_at": "2020-01-01T00:00:00+00:00", "assignee_id": "someone@example.org"})
    assert "Send the route map" in line and "days ago" in line and "waiting on someone@example.org" in line
    assert "raised" not in ops.ask_line({"key": "k2", "text": "undated"})


def read_notes(**args):
    spec = ops.list_quest_notes_spec(CREDS, client_factory=lambda: FakeClient(notes=[note("2026-09-01", "Old idea"), note("2026-10-12", "Mid note"), note("2026-10-15", "Fresh note")]))
    return spec.handler(args, ToolContext(quest_id="q1"))


def test_notes_without_a_window_are_the_newest_and_with_one_only_those_written_in_it():
    assert "Old idea" in read_notes().text
    windowed = read_notes(since_days=7)
    assert "Fresh note" in windowed.text and "Mid note" in windowed.text and "Old idea" not in windowed.text and "last 7 days" in windowed.text
    assert "Mid note" not in read_notes(since_days=2).text
    assert "Fresh note" in read_notes(since_days=1).text and "Mid note" not in read_notes(since_days=1).text
    spec = ops.list_quest_notes_spec(CREDS, client_factory=lambda: FakeClient(notes=[note("2026-09-01", "Old idea")]))
    assert "has no notes from the last 7 days" in spec.handler({"since_days": 7}, ToolContext(quest_id="q1")).text


def read_goals(**args):
    goals = [goal("Finished lately", done_on="2026-10-14"), goal("Finished long ago", done_on="2026-08-01", added_on="2026-07-01"), goal("Added lately", added_on="2026-10-15"),
             goal("Old and open", added_on="2026-06-01")]
    spec = ops.list_quest_goals_spec(CREDS, client_factory=lambda: FakeClient(goals=goals))
    return spec.handler(args, ToolContext(quest_id="q1"))


def test_goals_changed_within_days_are_those_marked_done_or_added_in_the_window_done_ones_included():
    result = read_goals(changed_within_days=7)
    names = [r["title"] for r in result.data]
    assert sorted(names) == ["Added lately", "Finished lately"]
    assert "[done 2026-10-14]" in result.text and "(added 2026-10-15)" in result.text


def test_goals_without_a_window_are_unchanged_open_ones_only():
    assert sorted(r["title"] for r in read_goals().data) == ["Added lately", "Old and open"]


def test_the_outcomes_read_gives_each_outcome_its_percentage_values_and_note():
    rows = [{"text": "Finish the half marathon", "progress_pct": 40.0, "current_value": 40.0, "target_value": 100.0, "progress_note": "base block done"},
            {"text": "Weekly long run", "progress_pct": 75.0, "completed": False}, {"text": "Not started"}]
    spec = list_quest_outcomes_spec(CREDS, client_factory=lambda: FakeClient(outcomes=rows))
    text = spec.handler({}, ToolContext(quest_id="q1")).text
    assert "Finish the half marathon: 40% of the way, 40 of 100 | base block done" in text
    assert "Weekly long run: 75% of the way" in text and "Not started: no progress recorded" in text


def test_the_outcomes_read_is_honest_when_the_quest_could_not_be_read_or_has_none():
    unread = list_quest_outcomes_spec(CREDS, client_factory=lambda: FakeClient(outcomes=None)).handler({}, ToolContext(quest_id="q1"))
    assert not unread.ok and "do not assume" in unread.text
    none = list_quest_outcomes_spec(CREDS, client_factory=lambda: FakeClient(outcomes=[])).handler({}, ToolContext(quest_id="q1"))
    assert none.ok and "no measurable outcomes" in none.text
    assert not list_quest_outcomes_spec(CREDS, client_factory=lambda: FakeClient()).handler({}, ToolContext()).ok


def test_notes_with_a_window_of_zero_are_the_newest_with_no_window():
    assert "Old idea" in read_notes(since_days=0).text and "last" not in read_notes(since_days="0").text.splitlines()[0]
    assert "Old idea" not in read_notes(since_days="7").text


def test_the_notes_entry_asks_for_no_window_by_default_so_a_plain_request_for_the_notes_is_still_carried_out_directly():
    from quest_ai_runner.body.muscle_memory.standard_operations import standard_operations
    entry = next(op for op in standard_operations() if op["name"] == "list_quest_notes")
    window = next(field for field in entry["fields"] if field["name"] == "since_days")
    assert window["default"] == "0" and not window["required"]
    assert "since_days" in entry["steps"][0]["arguments"]
