"""A chat carries the solution its quest serves, up to the person's top intent, and never where others read along."""
from types import SimpleNamespace

from quest_ai_runner.body.hands.system_operations.entries import Means, Turn
from quest_ai_runner.body.hands.system_operations.quest_operations import SOLUTION_GUIDE, QuestOperations

FRAME = "Serves: Teaching: People grow\nTop intent, behind everything: My integrated self: I am whole\n- [quest_b] Weekend: Ten people finish"


def system(read, **turn):
    return QuestOperations(Means(client_factory=lambda: SimpleNamespace(get_intent_frame=read)), Turn(**turn))


def test_the_solution_and_the_top_intent_stand_with_the_quest_of_the_chat():
    asked = []
    about = system(lambda quest_id: asked.append(quest_id) or {"text": FRAME}).about("quest_a", "person")
    assert f"{SOLUTION_GUIDE}\n{FRAME}" in about and asked == ["quest_a"]


def test_a_chat_on_no_quest_still_asks_for_the_top_intent():
    assert "My integrated self" in system(lambda quest_id: {"text": "Top intent: My integrated self"} if quest_id == "" else None).about("", "person")


def test_nothing_of_it_where_others_read_or_the_plan_opens_no_records():
    for turn in ({"shared": True}, {"docs_only": True}):
        asked = []
        assert SOLUTION_GUIDE not in system(lambda quest_id: asked.append(quest_id) or {"text": FRAME}, **turn).about("quest_a", "person") and not asked


def test_an_empty_answer_a_failed_read_and_an_older_client_add_nothing():
    def broken(quest_id):
        raise RuntimeError("no answer")
    for read in (lambda quest_id: None, lambda quest_id: {"text": ""}, broken):
        assert SOLUTION_GUIDE not in system(read).about("quest_a", "person")
    assert SOLUTION_GUIDE not in QuestOperations(Means(client_factory=SimpleNamespace)).about("quest_a", "person")
