"""The chat's one operation for a quest's own fields writes each named field through the governed route and reports what Quest answered."""
from quest_ai_runner.api import ToolContext, ToolRegistry, WriteResult, quest_fields_tool


class Client:
    def __init__(self, answer=None):
        self.writes, self.answer = [], answer or {}

    def edit_quest_field(self, quest_id, fields, **kwargs):
        self.writes.append((quest_id, fields, kwargs))
        return WriteResult.from_payload({"quest_id": quest_id, **self.answer})


def test_each_named_field_is_written_and_found_by_its_name():
    client = Client()
    tool = quest_fields_tool(lambda: client)
    result = tool.handler({"quest_id": "q1", "fields": {"preferences": "Evenings only"}, "user_asked_for_this_field": True}, ToolContext())
    assert result.ok and client.writes[0][:2] == ("q1", {"preferences": "Evenings only"}) and client.writes[0][2]["user_requested"] is True
    assert tool in ToolRegistry([tool]).search("put this in the quest's preferences")


def test_an_unknown_field_writes_nothing():
    client = Client()
    assert not quest_fields_tool(lambda: client).handler({"quest_id": "q1", "fields": {"budget": "1"}}, ToolContext()).ok
    assert client.writes == []


def test_a_field_given_in_the_shape_it_is_read_in_is_written_as_its_text():
    client = Client()
    tool = quest_fields_tool(lambda: client)
    for given in ({"beliefs": "Weak: subjunctive", "strategy_type": None, "notification_email": True}, ["Weak: subjunctive"], " Weak: subjunctive "):
        assert tool.handler({"quest_id": "q1", "fields": {"preferences": given}, "user_asked_for_this_field": True}, ToolContext()).ok
    assert [w[1] for w in client.writes] == [{"preferences": "Weak: subjunctive"}] * 3


def test_a_value_with_no_single_text_is_refused_with_what_to_send():
    client = Client()
    tool = quest_fields_tool(lambda: client)
    for given, says in (({"beliefs": "a", "story_theme": "b"}, "beliefs, story_theme"), ({}, "none"), ("", "an empty value"), (3, "type int")):
        result = tool.handler({"quest_id": "q1", "fields": {"preferences": given}}, ToolContext())
        assert not result.ok and says in result.text and "as a string" in result.text
    assert client.writes == []
