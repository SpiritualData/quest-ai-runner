"""A receipt or a card says only what happens: undo, targets of a call, drafts, a waiting card, hand-offs and saved words."""
from datetime import datetime

from hubofhubs.api import Receipt

from quest_ai_runner.api import Chat
from quest_ai_runner.body.hands.system_operations import hand_off
from quest_ai_runner.body.hands.system_operations.cards import before_of
from quest_ai_runner.body.hands.system_operations.consent import as_drafts
from quest_ai_runner.body.hands.system_operations.entries import Call, Means, Turn, offer
from quest_ai_runner.body.hands.system_operations.lean import change_goal, send_email, LEAN
from quest_ai_runner.consciousness.request_intake.chat_state import RUN_WAITING, ConversationOperations
from quest_ai_runner.intelligence.critical_thinking.esoi_application.status_snapshot import STANDS_CHARS, stands_text

GOAL = {"title": "Stretch", "scheduled_date": "2026-03-04"}


def test_no_undo_when_a_changed_value_was_not_kept():
    assert before_of("update_goal", {"goal_id": "g", "title": "New"}, GOAL) == {"title": "Stretch"}
    assert before_of("update_goal", {"goal_id": "g", "title": "New", "criteria": "done"}, GOAL) == {}


def test_a_goal_change_offers_no_target_and_an_email_with_no_address_is_missing_to():
    offered = next(e for e in LEAN if e.name == "change_goal").inputs
    assert "target_value" not in offered and "target_unit" not in offered
    assert send_email({"subject": "s", "body": "b"}, lambda name: True, Turn()) == [("file_email_draft", {"subject": "s", "body": "b"})]


def entry(name, run):
    return offer(name, "does", "serves", "not", run, effect="sends")


def test_each_draft_keeps_the_cc():
    got = []

    def draft(call):
        got.append(call.inputs)
        return Receipt("file_email_draft", "waiting", "sends", why="queued")

    as_drafts(entry("send_quest_email", None), entry("file_email_draft", draft)).run(
        Call({"to": ["a@b.co"], "subject": "s", "body": "b", "cc": ["c@d.co"]}, "p", "", "", lambda: []))
    assert got == [{"to": "a@b.co", "subject": "s", "body": "b", "cc": ["c@d.co"]}]


def waiting_system(events):
    record = {"state": "awaiting_approval", "arguments": {"title": {"value": "x"}},
              "proposed_steps": [{"call": "create_quest_goal", "arguments": {"title": "x"}}]}
    chat = Chat(person="p", words="yes", now=datetime(2026, 3, 4), conversation=({"by": "assistant", "text": "?", "record": record},),
                claim_waiting=lambda card: bool(events.append("claim") or True), release_waiting=lambda card: events.append("release"))
    return ConversationOperations(None, chat, Means(), lambda event: None)


def test_a_wrong_name_takes_no_card_and_a_failed_run_gives_it_back(monkeypatch):
    events = []
    system = waiting_system(events)
    assert system.carry_out(RUN_WAITING, {"changes": {"nope": 1}}).state == "refused" and events == []
    monkeypatch.setattr("quest_ai_runner.consciousness.request_intake.chat_state.run_waiting", lambda *a, **k: {"ok": False, "why": "no"})
    assert system.carry_out(RUN_WAITING, {}).state == "failed" and events == ["claim", "release"]


def test_a_long_list_with_no_sentence_break_is_cut_at_a_word():
    text = stands_text({"current_state": "- cap of 3 " * 100})
    assert text and len(text) <= STANDS_CHARS and text.endswith(("-", "cap", "of", "3"))


class Tolerant:
    def run_goal(self, *, goal, brief, **rest):
        raise AssertionError("not called")


class Stoppable:
    def __init__(self):
        self.got = {}

    def run_goal(self, *, goal, brief, cancel_check=None, start=""):
        self.got = {"cancel_check": cancel_check, "start": start}
        raise RuntimeError("stop here")


def test_a_later_start_needs_a_runner_that_names_it_and_stop_reaches_the_worker():
    call = Call({"goal": "g", "start": "2026-12-26"}, "p", "", "", lambda: [])
    assert hand_off.hand_work("hand_to_environment", Tolerant(), Turn(), call).state == "refused"
    runner, stop = Stoppable(), lambda: True
    hand_off.hand_work("hand_to_environment", runner, Turn(cancelled=stop), call)
    assert runner.got == {"cancel_check": stop, "start": "2026-12-26"}


def taken(monkeypatch, result):
    monkeypatch.setattr(hand_off, "invoke_alone", lambda spec, turn, call: result)
    registry = type("R", (), {"get": lambda self, name: object()})()
    return hand_off.take_words(Means(registry=registry), Turn(), Call({}, "p", "", "", lambda: []))


def test_saved_words_say_what_was_not_handed_on_and_a_list_keeps_its_lines(monkeypatch):
    from quest_ai_runner.world.tools.tools import ToolResult

    failed = taken(monkeypatch, ToolResult(ok=True, data={"status": "written", "handed": [{"line": "walk", "error": "no queue"}]}))
    assert failed.state == "failed" and "Not handed on: walk" in failed.why
    listed = taken(monkeypatch, ToolResult(ok=False, data={"status": "all_options", "message": "1. a\n2. b"}))
    assert listed.state == "done" and listed.passages[0].text == "1. a\n2. b"


def test_a_new_habit_is_told_with_how_often_and_how_long_it_is():
    from quest_ai_runner.body.hands.system_operations.sentences import sentences_for, values_of
    told = lambda **inputs: sentences_for("create_quest_habit", values_of({"name": "Listen", **inputs}, {}, "\u201cPortuguese\u201d"))[0]
    assert told(frequency="daily", duration=10) == "The habit \u201cListen\u201d is on \u201cPortuguese\u201d, every day for 10 minutes."
    assert told(days=["Mon", "Thu"], frequency="weekly", time="07:00") == "The habit \u201cListen\u201d is on \u201cPortuguese\u201d, every week on Mon, Thu at 07:00."
    assert told() == "The habit \u201cListen\u201d is on \u201cPortuguese\u201d."
