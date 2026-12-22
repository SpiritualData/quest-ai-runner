"""The operation that opens the app's apply card: it says what the card opens on and writes nothing."""
from quest_ai_runner.body.hands.quest_operations.tools_quest_apply import apply_card_spec
from quest_ai_runner.world.tools.tools import ToolRegistry

OFFERED = [{"origin": "own:i1/s1", "solution_id": "s1", "name": "Weekly long run", "purpose": "Build distance"}]


class Client:
    def __init__(self, offered=OFFERED):
        self.offered = offered

    def apply_choices(self, quest_id):
        return self.offered


def opened(client=None, **args):
    return ToolRegistry([apply_card_spec(lambda: client or Client())]).invoke("open_apply_card", {"quest_id": "q1", **args})


def test_a_named_solution_opens_its_own_card():
    assert opened(solution="weekly long run").data == {"apply_card": {"quest_id": "q1", "origin": "own:i1/s1"}}


def test_no_solution_named_opens_the_choice():
    result = opened()
    assert result.data == {"apply_card": {"quest_id": "q1", "application_id": "choice|q1"}}
    assert "Weekly long run" in result.text


def test_an_unread_list_opens_nothing():
    assert not opened(Client(None)).ok
