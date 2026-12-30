"""The card of a hand-over names the computer the work goes to and lets it be changed, in a chat of one and in a chat others read."""
from types import SimpleNamespace

from quest_ai_runner.body.hands.system_operations import cards, hand_off
from quest_ai_runner.body.muscle_memory.operation_actions import type_of
from quest_ai_runner.body.muscle_memory.practiced_actions import view_of

WAITING = cards.Waiting("hand_to_environment", {"goal": "Build the report"}, "", "I will hand this to your computer.")


class Runner:
    def __init__(self, *names):
        self.names, self.given = names, {}

    def computers(self):
        return [{"name": name} for name in self.names]

    def run_goal(self, *, goal, brief, environment="", **_):
        self.given = {"environment": environment}
        return SimpleNamespace(output="", decision_id=None, met=True, error=None, deferred=True, session_id="s1")


def record_for(*names):
    changes = [(WAITING.operation, {**WAITING.inputs, **cards.where_it_runs(WAITING, names)})]
    record = cards.record_of("awaiting_approval", changes, "build the report", lambda name: None)
    cards.offer_computers(record, names)
    return record


def shown(record):
    return {p["name"]: p for p in view_of(record)["parameters"]}


def test_the_card_names_the_computer_and_offers_the_others():
    field = shown(record_for("Studio", "Laptop"))["environment"]
    assert type_of("environment", {}) == "environment" and field["label"] == "Where it runs"
    assert field["value"] == "any" and [o["value"] for o in field["options"]] == ["Studio", "Laptop", "any"]
    assert shown(record_for("Studio"))["environment"]["value"] == "Studio"


def test_the_chosen_computer_is_the_one_the_work_goes_to():
    runner = Runner("Studio", "Laptop")
    turn = SimpleNamespace(shared=False, persona="", message="build", cancelled=lambda: False)
    call = SimpleNamespace(inputs={"goal": "Build the report", "environment": "Laptop"}, person="u1", quest_id="")
    receipt = hand_off.hand_work("hand_to_environment", runner, turn, call)
    assert runner.given == {"environment": "Laptop"} and "\u201cLaptop\u201d" in receipt.said
    call.inputs["environment"] = "Gone"
    assert hand_off.hand_work("hand_to_environment", runner, turn, call).state == "refused"


def test_a_card_in_a_shared_chat_is_told_in_words_that_stay_true_after_the_button():
    assert cards.told_of_card(["Create a new quest, \u201cBake bread\u201d?"]) == "I put this on a card for your yes: create a new quest, \u201cBake bread\u201d."


def test_a_change_that_only_asked_for_approval_is_not_shown_as_done():
    record = cards.done_record([("propose_quest", {"outcome": "Bake bread"}, {"decision_id": "dec_1"}, "", {})], "a new quest", lambda name: None)
    assert view_of(record)["askedApproval"] is True
    made = cards.done_record([("propose_quest", {"outcome": "Bake bread"}, {"decision_id": "dec_1", "created": True}, "", {})], "a new quest", lambda name: None)
    assert "askedApproval" not in view_of(made)
