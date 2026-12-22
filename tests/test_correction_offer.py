"""A correction in the person's own words becomes one offered change to the record that allowed it: recognised by the hub, asked once in words code wrote, parked with the person's words, and
never written here. A port that gives no previous reply leaves the turn exactly as it was, with no model call."""
import json
from types import SimpleNamespace

from quest_ai_runner.intelligence.mind.response_writer.correction_offer import candidates, offer_correction

RECORDS = {"ideals": {"i": {"name": "Fast finish", "principle": "Speed is what matters in a run."}}, "problems": {"p": {"description": "Runs feel like a test."}},
           "solutions": {"s": {"name": "Run three times a week", "purpose": "Make running a habit.", "problem_ids": ["p"], "ideal_ids": ["i"]}}}
MESSAGE = "That's not what I meant, running is about calm for me, not speed"


class Port:
    def __init__(self, reply="Aim for a faster 5k each week.", records=RECORDS, mode="auto", declined=()):
        self.reply, self.records, self.mode, self.refused, self.parked = reply, records, mode, list(declined), []

    def previous_reply(self, conversation_id):
        return self.reply

    def read(self, subject):
        return self.records

    def write_mode(self, subject):
        return self.mode

    def declined(self, subject):
        return self.refused

    def park_offer(self, subject, conversation_id, offer, reply):
        self.parked.append((subject, conversation_id, offer, reply))
        return "o"


def model(correction=True, target="i", field="principle", value="A run is good when it leaves me calm."):
    calls = []

    def ask(prompt):
        calls.append(prompt)
        if "is_correction" in prompt:
            return json.dumps({"is_correction": correction, "correction": "Calm matters, not speed." if correction else "", "confidence": 0.9})
        return json.dumps({"specification_id": target, "field": field, "value": value, "knowledge": "k"})
    ask.calls = calls
    return ask


def turn(port, ask, message=MESSAGE, **state):
    rs = SimpleNamespace(**dict({"_ctx_meta": {"quest_ids": ["q"], "conversation_id": "c"}, "message_is_user_turn": True, "user_message": message, "structure": None}, **state))
    res = SimpleNamespace(kind="answer", text="Then let us plan for calm.")
    return offer_correction(SimpleNamespace(cfg=SimpleNamespace(structure_records=port)), rs, res, ask), res


def test_a_correction_ends_the_reply_with_the_text_now_and_the_text_proposed_and_waits():
    port, ask = Port(), model()
    added, res = turn(port, ask)
    assert added and res.text.startswith("Then let us plan for calm.\n\n") and "Speed is what matters in a run." in res.text and "leaves me calm" in res.text and len(ask.calls) == 2
    (subject, conversation, offer, _), = port.parked
    assert (subject, conversation, offer["words"]) == ("q", "c", MESSAGE) and offer["edit"] == {"kind": "ideal_edit", "target": "i", "field": "principle", "value": "A run is good when it leaves me calm."}


def test_what_corrects_nothing_or_cannot_be_placed_adds_nothing():
    for port, ask in ((Port(), model(correction=False)), (Port(), model(target="other")), (Port(), model(field="milestones")), (Port(mode=""), model()),
                      (Port(), model(value="Speed is what matters in a run.")), (Port(records={}), model()),
                      (Port(records=dict(RECORDS, ideals={"i": dict(RECORDS["ideals"]["i"], principle="A long text that was cut...")})), model()),
                      (Port(declined=["correction:i:principle:A run is good when it leaves me calm."]), model()), (Port(), lambda prompt: "not json")):
        added, res = turn(port, ask)
        assert not added and res.text == "Then let us plan for calm." and not port.parked


def test_no_previous_reply_or_another_offer_makes_no_call():
    for port, state in ((Port(reply=""), {}), (SimpleNamespace(read=None), {}), (Port(), {"offer_receipt": "Done."}), (Port(), {"structure": SimpleNamespace(offer={"key": "k"})}),
                        (Port(), {"message_is_user_turn": False})):
        ask = model()
        assert turn(port, ask, **state)[0] is False and not ask.calls


def test_the_model_is_shown_a_few_records_never_the_whole_specification():
    many = {"solutions": {f"s{n}": {"name": f"Solution {n}", "purpose": f"Purpose number {n}"} for n in range(60)}, "ideals": {f"i{n}": {"name": f"Ideal {n}"} for n in range(60)}}
    assert len(candidates(many, "solution 7 purpose number 7")) <= 8
