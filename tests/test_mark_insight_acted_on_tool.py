"""The mark_insight_acted_on tool: ticks one of the quest's insights in its own collection, only with a note."""
from quest_ai_runner.body.hands.quest_operations.tools_quest_ops import mark_insight_acted_on_spec
from quest_ai_runner.world.tools.tools import ToolContext


class Client:
    def __init__(self):
        self.marked = []

    def list_quest_insights(self, quest_id, limit=10, include_acted=False):
        return {"collection_id": "mine", "items": [
            {"id": "e1", "collectionId": "theirs", "fieldValues": {"insight": "Golden dataset to 50 cases"}},
            {"id": "e2", "fieldValues": {"insight": "Compare models past the confidence interval"}}]}

    def mark_insight_acted_on(self, entry_id, collection_id, action_taken_description=""):
        self.marked.append((entry_id, collection_id, action_taken_description))
        return {"ok": True}


def _call(args):
    client = Client()
    spec = mark_insight_acted_on_spec({}, client_factory=lambda: client)
    return spec.handler({"quest_id": "q1", **args}, ToolContext()), client


def test_ticks_by_words_in_the_entrys_own_collection():
    res, client = _call({"insight": "golden dataset", "note": "built 52 cases"})
    assert res.ok and client.marked == [("e1", "theirs", "built 52 cases")]


def test_falls_back_to_the_callers_collection_and_needs_a_note():
    res, client = _call({"insight": "e2", "note": ""})
    assert not res.ok and "note is required" in res.text and client.marked == []
    res, client = _call({"insight": "e2", "note": "added the CI rule"})
    assert res.ok and client.marked == [("e2", "mine", "added the CI rule")]


def test_an_unknown_insight_lists_the_ones_there_are():
    res, client = _call({"insight": "nothing like this", "note": "x"})
    assert not res.ok and "e1:" in res.text and client.marked == []
