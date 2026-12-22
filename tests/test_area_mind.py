"""The Mind area: its members answer offline by the strict definition, and the composition arm runs over them."""
import pytest
from esoi import Pending

import quest_ai_runner
from quest_ai_runner.intelligence.mind.interface import StepReasoning
from quest_ai_runner.intelligence.mind.response_writer.interim_policy import EXAMPLE_STATE
from tests.conftest import StubProvider

AREA_IDS = ("plan-and-respond-to-a-request", "call-a-vendors-model", "choose-a-model-for-each-tier", "merge-context-into-one-view", "quest-self",
            "plan-a-request-into-pieces", "replay-known-operations", "reply-in-steps", "quest-work-shown")




def strict_outcome(solution_id):
    from esoi import targets
    example = {sid: example for sid, level, kind, example in targets(quest_ai_runner.assembler())}[solution_id]
    try:
        quest_ai_runner.run(solution_id, example, environ={})
    except Pending as pending:
        kinds = {reason.kind for reason in pending.reasons}
        assert kinds <= {"key", "install", "needs"}, (solution_id, pending.lines)
        return "pending"
    return "ok"


@pytest.mark.parametrize("solution_id", AREA_IDS)
def test_each_id_of_the_area_answers_offline(solution_id):
    assert strict_outcome(solution_id) in ("ok", "pending")


def test_the_members_that_need_no_model_return_a_value_offline():
    for solution_id in ("choose-a-model-for-each-tier", "merge-context-into-one-view", "replay-known-operations", "reply-in-steps", "quest-work-shown"):
        assert strict_outcome(solution_id) == "ok"


def test_the_area_pends_on_the_model_program_only():
    with pytest.raises(Pending) as caught:
        quest_ai_runner.run("plan-and-respond-to-a-request", {"request": "What should I work on first this week?"}, environ={})
    assert {reason.kind for reason in caught.value.reasons} == {"install"}


class Recorder:
    """An emit target that keeps events."""

    def __init__(self):
        self.events = []

    def emit(self, event):
        self.events.append(event)


class ScriptedModel(StubProvider):
    """A scripted model that cannot search the web."""

    supports_web_search = False

    def web_search(self, *args, **kwargs):
        raise NotImplementedError


#: These tests count the model's calls, so an answer kept from an earlier run (``esoi`` reuses the answer of an unchanged event solution) must not stand in.
NO_KEPT_ANSWERS = {"ESOI_REUSE": "never"}


def scripted(*decisions):
    return ScriptedModel(list(decisions) or [{"action": "answer", "rationale": "known", "model_tier": "sonnet"}], answer_text="Start with the outline.")


def test_think_runs_one_turn_of_the_loop_and_returns_the_minds_mapping():
    provider = scripted()
    got = quest_ai_runner.run("plan-and-respond-to-a-request", {"request": "What should I work on first this week?"}, environ=NO_KEPT_ANSWERS, provided={"call-a-vendors-model": provider})
    assert "Start with the outline." in got["text"] and got["pieces"] == [] and got["results"] == [] and got["kind"] == "answer"
    assert provider.answer_calls >= 1


def test_the_model_asked_at_a_tier_is_model_plumbings_ask_over_qars_vendor_caller_and_tier_chooser():
    provider = scripted()
    text = quest_ai_runner.run("send-model-calls-through-one-path", {"prompt": "Reply with the single word: ok", "tier": "cheap"}, environ=NO_KEPT_ANSWERS,
                               provided={"call-a-vendors-model": provider})
    assert "Start with the outline." in text and provider.answer_calls == 1


def test_a_step_starts_on_the_model_the_tier_chooser_measured_best_for_the_tier():
    area = quest_ai_runner.run(StepReasoning, environ={}, provided={"call-a-vendors-model": scripted()})
    assert area.starts_on("fast") and area.starts_on("not-a-tier") == "not-a-tier"


def test_the_composition_hands_each_part_of_a_step_to_its_member():
    provider = scripted({"action": "answer", "rationale": "known", "model_tier": "sonnet"})
    area = quest_ai_runner.run(StepReasoning, environ={}, provided={"call-a-vendors-model": provider})
    assert "PLANNER" in area.step_prompt("What should I work on first this week?")
    assert area.interim(EXAMPLE_STATE).send is True
    assert list(area.replayable("Add a note that the launch moves to Friday")) == []
    sink = Recorder()
    assert area.trail(sink, {"work_trace": {"audience": "owner", "trace_id": "t1"}}) is not None
    assert area.trail(sink, None) is None
