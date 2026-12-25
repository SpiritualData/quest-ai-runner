"""Critical data: what a request depends on is read before the mind plans, an unrelated request reads nothing, and a turn is met only after the check passed."""
import json
from types import SimpleNamespace

from quest_ai_runner.body.internal_context.quest import quest_ask_cards

QUEST = "quest_x1"
SOURCE = quest_ask_cards.asks_card_id(QUEST)
ASKS = [{"decision_id": "d1", "summary": "Where should the prep brief be saved?", "kind": "blocker", "assignee_name": "Ana", "created_at": "2026-11-05T14:10:21", "overdue": False},
        {"decision_id": "d2", "summary": "Approve the webinar page copy", "kind": "approve", "assignee_name": "Ben", "created_at": "2026-11-06T09:00:00", "overdue": True}]


class Store:
    def __init__(self):
        self.cards = {}

    def write_card(self, card_id, card):
        self.cards[card_id] = card
        return True

    def get_card(self, card_id):
        return self.cards.get(card_id)

    get_listed_card = get_card


class Client:
    def __init__(self, rows):
        self.rows = rows

    def open_decisions_or_none(self, quest_id):
        return self.rows


def orchestrator(store, asks=None, judge=None):
    """Answers the hub's two narrow questions: which offered source the request depends on, and whether the reply addresses it."""
    asked = []

    def cheap(prompt):
        asked.append(prompt)
        if "These sources are available" in prompt:      # the two views of the hub's declaration, both naming the source for a request about blockers
            named = [SOURCE] if "blocker" in prompt.split("A person asked:")[1].split("These sources")[0] else []
            return json.dumps({"needed": named} if "WITHOUT reading" in prompt else {"about": named})
        return json.dumps(judge(prompt) if judge else {"answers_request": True})
    assembler = SimpleNamespace(write_card=store.write_card, get_card=store.get_card)
    return SimpleNamespace(cheap_decision=cheap, context_assembler=assembler, asked=asked)


def turn(message, text="A reply."):
    rs = SimpleNamespace(user_message=message, goal_condition=message, gathered=[], context_view="", message_is_user_turn=True, text=text, critical_data=[])
    rs._gen_answer = lambda steer: "Rewritten from the asks."
    return rs


META = {"critical_sources": [{"id": SOURCE, "what": quest_ask_cards.ASKS_SOURCE_WHAT}]}


def test_the_card_names_each_open_ask_and_a_failed_read_leaves_it_alone():
    store = Store()
    assert quest_ask_cards.sync_open_asks_card(store, Client(ASKS), QUEST, "Growth", force=True)
    text = store.cards[SOURCE]["content"][0]["locator"]["text"]
    assert "waiting on Ana" in text and "Approve the webinar page copy" in text and "OVERDUE" in text
    assert store.cards[SOURCE]["scope_tags"] == ["quest:" + QUEST]
    before = dict(store.cards[SOURCE])
    assert not quest_ask_cards.sync_open_asks_card(store, Client(None), QUEST, "Growth", force=True)      # a failed read: None, never "nothing is waiting"
    assert store.cards[SOURCE] == before
    quest_ask_cards.sync_open_asks_card(store, Client([]), QUEST, "Growth", force=True)
    assert "nothing is waiting on a person" in store.cards[SOURCE]["content"][0]["locator"]["text"]
