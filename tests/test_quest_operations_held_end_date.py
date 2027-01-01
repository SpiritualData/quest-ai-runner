"""A held timeline change is shown to the person as the day the quest would end."""
from types import SimpleNamespace

from quest_ai_runner.body.hands.quest_operations.tools_quest_records import update_quest_settings_spec
from quest_ai_runner.body.hands.system_operations.held import lines_of


class Client:
    def __init__(self, quest):
        self.quest = quest

    def get_my_quest(self, quest_id):
        return self.quest


CALL = SimpleNamespace(quest_id="q1", subject="q1")


def test_a_new_timeline_says_the_end_date():
    lines = lines_of(Client({"start_date": "2027-01-01"}), CALL, {"timeline_days": 104}, ())
    assert lines == ["End date: April 15, 2027 (the timeline becomes 104 days)"]


def test_a_new_start_date_moves_the_end_date():
    lines = lines_of(Client({"start_date": "2027-01-01"}), CALL, {"timeline_days": 10, "start_date": "2027-02-01"}, ())
    assert lines[0] == "End date: February 11, 2027 (the timeline becomes 10 days)"


def test_an_end_date_is_said_as_a_date():
    lines = lines_of(Client({}), CALL, {"end_date": "2027-04-15"}, ())
    assert lines == ["End date: April 15, 2027"]


def test_without_a_readable_start_only_the_days_are_said():
    assert lines_of(Client({}), CALL, {"timeline_days": 104}, ()) == ["Timeline days: 104"]


def test_the_settings_tool_turns_an_end_date_into_the_timeline():
    class Writer(Client):
        written = {}

        def edit_quest_field(self, quest_id, fields, **how):
            self.written.update(fields)
            return {"ok": True}

    client = Writer({"start_date": "2027-01-01", "timeline_days": 90})
    spec = update_quest_settings_spec({}, lambda: client)
    result = spec.handler({"quest_id": "q1", "end_date": "2027-04-15"}, SimpleNamespace(quest_id="q1"))
    assert result.data["new"] == {"timeline_days": 104}, result.text
    assert "April 15, 2027" in result.text


def test_the_card_asks_in_words_not_in_inputs():
    from quest_ai_runner.body.hands.system_operations.sentences import sentences_for, values_of
    aim = sentences_for("update_quest_settings", values_of({"end_date": "2027-04-15"}, {}, "\u201cBake bread\u201d"))[1]
    assert aim == "change the settings of \u201cBake bread\u201d"
