"""A card in a shared chat is the asker's. Where somebody else's AI answers (the turn runs as its owner), a yes in words, Edit and undo still run as the
asker, and nothing of theirs is put into the words everyone reads."""
from datetime import datetime
from types import SimpleNamespace

from hubofhubs.api import Receipt

from quest_ai_runner.api import Chat
from quest_ai_runner.body.hands.system_operations import cards
from quest_ai_runner.body.hands.system_operations.entries import Means
from quest_ai_runner.consciousness.request_intake import chat_state, chat_turn
from quest_ai_runner.consciousness.request_intake.chat_events import close

RECORD = {"state": "awaiting_approval", "arguments": {"title": {"value": "x"}}, "proposed_steps": [{"call": "create_quest_goal", "arguments": {"title": "x"}}]}


def chat(**kept):
    return Chat(person="owner", words="yes", now=datetime(2026, 3, 4), conversation=({"by": "assistant", "text": "?", "record": RECORD},), **kept)


def test_a_yes_in_words_runs_as_the_one_the_card_is_for(monkeypatch):
    ran = []
    monkeypatch.setattr(chat_state, "run_waiting", lambda record, parameters, run_step: ran.append(run_step) or {"ok": False, "why": "no"})
    theirs = object()
    system = chat_state.ConversationOperations(None, chat(card_run_step=lambda record: theirs, shared=True), Means(), lambda event: None)
    system.carry_out(chat_state.RUN_WAITING, {}, "owner")
    assert ran == [theirs]


def test_an_earlier_change_is_not_taken_back_at_once_by_somebody_elses_turn():
    made = {"state": "done", "steps": [{"call": "create_quest_goal", "arguments": {}, "ok": True, "data": {"id": "g1"}, "before": {}}], "declared": {}}
    conversation = ({"by": "assistant", "text": "Done", "record": made},)
    theirs = Chat(person="owner", words="undo that", now=datetime(2026, 3, 4), conversation=conversation, card_run_step=lambda record: None)
    assert chat_turn.turn_of(theirs).take_backs == frozenset() and chat_turn.turn_of(Chat(person="owner", words="undo that", now=theirs.now, conversation=conversation)).take_backs


def test_a_yes_in_words_names_no_computer_where_others_read(monkeypatch):
    seen = []
    monkeypatch.setattr("quest_ai_runner.body.hands.system_operations.quest_operations.carry_out_approved",
                        lambda means, call, given, person, quest_id, turn: seen.append(turn.shared) or Receipt(call, "done", said="ok"))
    cards.run_step_of(Means(), "p", "yes", shared=True)("hand_to_environment", {"goal": "g"})
    assert seen == [True]


def test_a_shared_chat_is_told_only_that_a_card_waits():
    assert cards.told_of_card(["Create the goal \u201cSee the oncologist\u201d on my Health quest?"]) == "I put this on a card for your yes. Only you can see it."
    task = cards.told_of_card(["Queue the oncologist notes?"], task=True, reports_back=True)
    assert task == "I have a task ready for this. It starts only when you choose Run on its card, which only you can see. Its result is posted in this chat when it finishes."
    assert "oncologist" not in task and "posted" not in cards.told_of_card(["x"], task=True)
    sent = []
    waits = SimpleNamespace(state="waiting", effect="adds", operation="add_goal", said="", why="Create the goal \u201cSee the oncologist\u201d?", reference="", passages=(), inputs={}, shown=False, words="")
    done = SimpleNamespace(state="done", effect="adds", operation="add_note", said="The note is saved.", why="", reference="", passages=(), inputs={}, shown=False, words="")
    host = SimpleNamespace(send=lambda kind, **more: sent.append(more), reads=[], shared=True)
    close(SimpleNamespace(record=SimpleNamespace(receipts=(done, waits)), text=f"{done.said} {waits.why}", stopped=""), host,
          records={"sentence": waits.why, cards.TOLD_SENTENCE: cards.told_of_card([waits.why]), "practiced": {"title": "Add"}, "practiced_record": {}})
    assert not any("oncologist" in str(more.get("text")) for more in sent)
