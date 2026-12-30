"""A chat turn answered through the hub's request flow: what is streamed and what may never happen. The model is scripted and Quest is in memory."""
import base64
import json
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

import pytest
from hubofhubs.world.model_plumbing.vendor_model_caller.tool_calling import ModelTurn, ToolCall
from hubofhubs.api import Observation, Receipt

from quest_ai_runner.api import Chat, Means, Models, answer_chat
from quest_ai_runner.consciousness.request_intake.chat_events import ChatHost, asks_of, close, stands_beside
from tests.test_quest_operations import HOME, Quest, registry_for, restore_factory  # noqa: F401  the fixture puts the client factory back

NOW = datetime(2026, 3, 5, 9, 30, tzinfo=timezone(timedelta(hours=-7)))


def calls(*wanted):
    return ModelTurn(calls=[ToolCall(id=f"c{i}-{name}", name=name, args=dict(args)) for i, (name, args) in enumerate(wanted)])


def says(text):
    return ModelTurn(text=text)


class Vendor:
    """Scripted turns for the worker; every check passes, and the second reader would change nothing; a picture is described."""

    def __init__(self, *turns):
        self.turns, self.given, self.pictures = list(turns), [], 0

    def tool_turn(self, transcript, *, model, system="", tools=None):
        if not system and not tools:      # the second reader of a reply, in a conversation of its own
            return says("Nothing.")
        self.given.append(json.dumps(transcript, default=str))
        turn = self.turns.pop(0)
        if isinstance(turn, Exception):
            raise turn
        return turn

    def answer(self, messages, *, model, system=None):
        if isinstance(messages[0]["content"], list):
            self.pictures += 1
            return "A receipt for 12 dollars."
        return json.dumps({"verdicts": [{"n": n, "fails": False, "quote": ""} for n in range(1, 41)], "failing": [], "judged": 40})


def turn(words, vendor, quest=None, pictures=False, **chat):
    quest, events = quest or Quest(), []
    means = Means(registry=registry_for(quest), client_factory=lambda: quest)
    chat.setdefault("quest_ids", (HOME,))
    response = answer_chat(Chat("u1", words, NOW, **chat), means, Models(vendor, lambda tier: tier, sees_pictures=pictures), events.append)
    return response, events, quest


def of(events, type):
    return [e for e in events if e["type"] == type]


ADD_NOTE = ("add_note", {"text": "gutter fixed", "their_words": "note that the gutter is fixed", "else_said": ""})


def test_a_change_is_streamed_as_it_happens_and_told_from_its_receipt():
    response, events, quest = turn("note that the gutter is fixed", Vendor(calls(ADD_NOTE)))
    assert events[0]["type"] == "status" and events[0]["data"]["kind"] == "ack"
    assert [e["data"]["phase"] for e in of(events, "exec")] == ["tool_call", "done"]
    assert of(events, "exec")[1]["data"]["writes"] == ["add_note"]
    result, = of(events, "result")
    assert result["result_kind"] == "answer" and result["data"]["outcome"] == "met" and result["text"] == response.text
    assert result["data"]["changes"][0]["asked_with"] == "note that the gutter is fixed"
    assert quest.notes[HOME][-1]["text"] == "gutter fixed" and events[-1]["type"] == "done"


def test_a_read_says_what_was_read():
    response, events, _ = turn("what do the notes say?", Vendor(calls(("read_notes", {})), says("The roof leaks.")))
    read, = of(events, "read")
    assert read["data"]["reads"] == 1 and read["data"]["sources"] and response.text == "The roof leaks."
    assert "writes" not in of(events, "exec")[1]["data"]


def test_a_plan_that_only_answers_changes_nothing_and_asks_for_a_subscription():
    response, events, quest = turn("note that the gutter is fixed", Vendor(calls(ADD_NOTE), says("Your plan does not make changes.")),
                                   answers_only=True, plan_feature="chat")
    assert of(events, "subscription_required")[0]["data"] == {"feature": "chat"} and len(quest.notes[HOME]) == 1


def test_where_the_plan_opens_only_the_guide_it_is_read_before_any_model_is_asked_with_what_was_said_before():
    asked, vendor = [], Vendor(says("Only Google is, see [the guide](https://example.org/guide)."))
    means = Means(guide=lambda question: asked.append(question) or Observation(kind="query", text="Google is supported. https://example.org/guide"))
    talk = ({"by": "u1", "text": "does it sync with Google?"}, {"by": "assistant", "text": "Yes."})
    response = answer_chat(Chat("u1", "and Outlook?", NOW, docs_only=True, conversation=talk), means, Models(vendor, lambda tier: tier), lambda event: None)
    assert asked == ["does it sync with Google? and Outlook?"] and len(vendor.given) >= 1 and "Google is supported" in vendor.given[0]
    assert [r.operation for r in response.record.receipts] == ["quest_guide"]


def test_only_talking_changes_nothing():
    _, _, quest = turn("note that the gutter is fixed", Vendor(calls(ADD_NOTE), says("Nothing was changed.")), only_talk=True)
    assert len(quest.notes[HOME]) == 1


def test_with_several_quests_none_is_guessed():
    _, events, quest = turn("note that the gutter is fixed", Vendor(calls(ADD_NOTE), says("Which quest?")), quest_ids=(HOME, "quest_run"))
    assert of(events, "exec")[1]["data"]["status"] == "refused" and len(quest.notes[HOME]) == 1


def test_a_text_file_reaches_the_model_and_a_picture_that_cannot_be_seen_is_said():
    notes = {"filename": "list.txt", "mime_type": "text/plain", "data": base64.b64encode(b"buy 3 hinges").decode()}
    photo = {"filename": "photo.png", "mime_type": "image/png", "data": "aGk="}
    vendor = Vendor(says("It says to buy 3 hinges. I could not look at the picture."))
    response, events, _ = turn("what is in these?", vendor, attachments=(notes, photo))
    assert "buy 3 hinges" in vendor.given[0] and "photo.png was not looked at" in vendor.given[0] and vendor.pictures == 0
    assert [e["data"]["phase"] for e in of(events, "exec")] == ["tool_call", "tool_call", "done", "failed"]


def test_a_picture_is_described_where_the_model_takes_pictures():
    vendor = Vendor(says("It is a receipt."))
    turn("what is this?", vendor, pictures=True, attachments=({"filename": "photo.png", "mime_type": "image/png", "data": "aGk="},))
    assert vendor.pictures == 1 and "A receipt for 12 dollars." in vendor.given[0]


def test_a_picture_handed_over_as_bytes_reaches_the_model_as_the_same_picture():
    from quest_ai_runner.consciousness.request_intake.chat_attachments import read_item
    seen = []
    look = lambda media, data: seen.append((media, data)) or "a receipt"
    for data in (b"hi", "aGk="):
        assert read_item({"filename": "photo.png", "mime_type": "image/png", "data": data}, look).passages[0].text == "a receipt"
    assert seen == [("image/png", "aGk=")] * 2
    assert read_item({"filename": "a.txt", "mime_type": "text/plain", "data": b"oil"}, None).passages[0].text == "oil"


def test_a_file_kept_from_before_is_named_and_read_only_when_it_is_needed():
    kept = {"filename": "plan.txt", "mime_type": "text/plain", "text": "the shed is 4 by 6", "earlier": True}
    vendor = Vendor(says("Good morning!"))
    turn("good morning", vendor, attachments=(kept,))
    assert "4 by 6" not in vendor.given[0] and "Nothing arrived with this message." in vendor.given[0]
    vendor = Vendor(calls(("read_attachment", {"number": 1})), says("It is 4 by 6."))
    turn("how big is the shed in the plan I sent?", vendor, attachments=(kept,))
    assert "4 by 6" in vendor.given[1]


def test_where_they_are_is_known_and_stays_out_where_others_read():
    for shared, known in ((False, True), (True, False)):
        vendor = Vendor(says("Hello."))
        turn("hello", vendor, place="Lisbon", shared=shared)
        assert ("near Lisbon" in vendor.given[0]) is known


def test_where_others_read_a_file_the_host_did_not_open_to_all_is_left_out():
    item = {"filename": "diary.txt", "mime_type": "text/plain", "text": "a private day"}
    vendor = Vendor(says("I can't use that file here."))
    turn("what is in this?", vendor, shared=True, attachments=(item,))
    assert "a private day" not in vendor.given[0] and "left out" in vendor.given[0]


def test_words_typed_while_it_runs_reach_the_worker():
    typed, events = [["and tomorrow too"], []], []
    quest, vendor = Quest(), Vendor(says("Done."))
    answer_chat(Chat("u1", "what is due?", NOW, quest_ids=(HOME,)), Means(registry=registry_for(quest), client_factory=lambda: quest),
                Models(vendor, lambda tier: tier), events.append, drain=lambda: typed.pop(0) if typed else [])
    assert "and tomorrow too" in vendor.given[0]


def test_a_stopped_turn_gives_no_reply():
    events, quest = [], Quest()
    answer_chat(Chat("u1", "what do the notes say?", NOW, quest_ids=(HOME,)), Means(registry=registry_for(quest), client_factory=lambda: quest),
                Models(Vendor(calls(("read_notes", {}))), lambda tier: tier), events.append, cancelled=lambda: True)
    assert not of(events, "result") and events[-1]["type"] == "done"


def test_a_model_that_fails_is_a_failed_turn_and_no_reply():
    events, quest = [], Quest()
    with pytest.raises(RuntimeError):
        answer_chat(Chat("u1", "hello", NOW), Means(registry=registry_for(quest), client_factory=lambda: quest),
                    Models(Vendor(RuntimeError("out")), lambda tier: tier), events.append)
    assert of(events, "turn_health")[0]["data"]["failed"] and not of(events, "result")


def test_an_empty_message_asks_again_with_no_model_call():
    response, events, _ = turn("  ", Vendor())
    assert "catch" in response.text and [e["type"] for e in events] == ["result", "done"]


def test_a_check_that_comes_with_other_changes_is_shown_beside_the_reply():
    taken = Receipt("take_in_words", "done", "changes", said="Your words are saved on Home.", reference="dec_1")
    noted = Receipt("save_answer", "done", "changes", said="Kept.", reference="a1")
    for receipts, beside in (([taken], False), ([taken, noted], True)):
        events = []
        close(SimpleNamespace(text="Both are kept.", record=SimpleNamespace(receipts=receipts), stopped=""), ChatHost(events.append, "u1", lambda: False, lambda: ()))
        ask, = of(events, "decision")
        assert stands_beside(ask) is beside and ask["decision_id"] == "dec_1"
        assert (of(events, "result")[0]["data"]["outcome"] == "met") is beside and of(events, "result")[0]["text"] == "Both are kept."


def test_their_words_taken_in_end_the_turn_on_the_check_that_shows_them():
    taken = Receipt("take_in_words", "done", "changes", said="Your words are saved on Home. What was understood is on a card for you to check.", reference="dec_1")
    noted = Receipt("add_note", "done", "adds", said="Noted.", reference="n1")
    assert asks_of([taken]) == [taken]
    assert asks_of([taken, noted]) == [taken] and asks_of([noted]) == []
    assert asks_of([Receipt("take_in_words", "done", "changes", said="Your words are saved on Home.")]) == []


def test_words_written_beside_a_card_are_the_reply_and_not_the_cards_own_sentence():
    from types import SimpleNamespace as made

    from quest_ai_runner.consciousness.request_intake.chat_events import close
    sent, waits = [], made(state="waiting", effect="adds", operation="add_goal", said="", why="Create the goal? Nothing changes until you say yes.", reference="", passages=(), inputs={}, shown=False, words="")
    host = made(send=lambda kind, **more: sent.append(more), reads=[], shared=True)
    for text in ("Noor comes first.", waits.why):
        close(made(record=made(receipts=(waits,)), text=text, stopped=""), host, records={"sentence": "Create the goal?", "practiced": {"title": "Add"}, "practiced_record": {}})
    replies = [more for more in sent if more.get("text")]
    assert [more["text"] for more in replies] == ["Noor comes first.", "Create the goal?"]

    del sent[:]
    close(made(record=made(receipts=(waits,)), text=waits.why, stopped=""), host, records={"sentence": "Create the goal?", "sentence_that_stays_true": "I put this on a card for your yes: create the goal."})
    assert [more["text"] for more in sent if more.get("text")] == ["I put this on a card for your yes: create the goal."]
    assert [more["data"]["practiced"].get("told") for more in replies] == [True, None]      # only words of its own stay once the card is answered


def test_what_a_team_has_agreed_reaches_the_worker_in_its_chat():
    vendor = Vendor(says("Friday is out: you agreed never to launch on a Friday."))
    turn("shall we launch friday?", vendor, shared=True, agreed="What the team has agreed:\n- We never launch on a Friday.")
    assert "We never launch on a Friday" in vendor.given[0]


def test_a_turn_that_stopped_short_says_why_as_it_is_time_as_time_and_rounds_as_how_far_one_reply_goes():
    from types import SimpleNamespace

    from quest_ai_runner.consciousness.request_intake.chat_events import close

    for stopped, facts in (("out of time", {"stop_reason": "budget", "end_reason": "stopped_at_hard_limit:time"}), ("out of rounds", {"stop_reason": "attempt_cap"})):
        events = []
        close(SimpleNamespace(text="The state is written. The schedule is not.", record=SimpleNamespace(receipts=()), stopped=stopped), ChatHost(events.append, "u1", lambda: False, lambda: ()))
        data = next(event for event in events if event["type"] == "result")["data"]
        assert {key: data.get(key) for key in ("outcome", *facts)} == {"outcome": "stopped", **facts} and ("end_reason" in facts) == ("end_reason" in data)


def test_no_operation_name_reaches_a_person():
    from quest_ai_runner.body.hands.system_operations.sentences import sentences_for, values_of
    from quest_ai_runner.consciousness.request_intake.chat_progress import doing, kind_of

    said = [*sentences_for("quick_write_current_state", values_of({"value": "Signing in works."}, {}, "Bread")), *sentences_for("added_by_a_deployment", values_of({}, {}, "Bread")),
            doing("quick_write_current_state", {}), doing("added_by_a_deployment", {})]
    assert not [line for line in said if "_" in line or "quick" in line.lower() or "deployment" in line.lower()]
    assert said[0] == "The current state of Bread is updated: \u201cSigning in works\u201d."
    assert said[-2] == "Preparing a change to current state" and kind_of(["quick_write_current_state"]) == "changing"
