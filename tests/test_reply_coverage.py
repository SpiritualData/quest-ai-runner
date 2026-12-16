"""A reply covers every part of the request: the parts reach the writer, and code checks the reply against them and against the changes the tools made."""
from types import SimpleNamespace

from hubofhubs.api import ExecutionFact
from quest_ai_runner.intelligence.mind.orchestrator import Orchestrator, OrchestratorConfig
from quest_ai_runner.intelligence.mind.planner.orchestrator_decisions import normalize_decision
from quest_ai_runner.intelligence.mind.response_writer import reply_coverage as cov
from quest_ai_runner.intelligence.mind.response_writer.reply_standards import steering
from quest_ai_runner.world.model_plumbing.model_tier_chooser.model_registry import ModelRegistry

from .conftest import StubProvider, StubRetrieval

PARTS = ["track reading 30 pages a day", "track how long I practice piano", "can a habit be a number or a time"]


def test_a_part_with_no_word_in_the_reply_is_named_and_a_covered_one_is_not():
    reply = "Choose the Quantity type for reading: a target of 30 pages. A habit can be a number."
    assert cov.uncovered_parts(reply, PARTS) == ["track how long I practice piano"]
    assert cov.uncovered_parts(reply + " For piano practice choose the Timer type.", PARTS) == []
    assert cov.uncovered_parts("anything", ["only one ask"]) == []


def test_a_landed_change_the_reply_never_touches_is_named_and_a_held_one_is_not():
    record = SimpleNamespace(facts=[
        ExecutionFact(goal="tool create_quest_goal: Created the 2026_W51 goal 'Plan the restart of running' on quest q_fit.", succeeded=True),
        ExecutionFact(goal="tool draft_email_for_approval: raised for approval, not yet done", succeeded=False)])
    assert cov.uncovered_receipts("The email is waiting in Asks for you.", record) == [
        "Created the 2026_W51 goal 'Plan the restart of running' on quest q_fit."]
    assert cov.uncovered_receipts("The goal to plan the restart is created, and the email waits.", record) == []


def test_the_planners_parts_are_kept_on_the_decision_and_junk_is_dropped():
    plan = normalize_decision({"action": "answer", "rationale": "r", "request_parts": ["a", " ", 3, "b"]}, OrchestratorConfig())
    assert plan.request_parts == ["a", "b"]
    assert normalize_decision({"action": "answer", "rationale": "r"}, OrchestratorConfig()).request_parts == []


class PartsProvider(StubProvider):
    """Writes a reply that drops the piano part, then covers it once the steering names it."""

    def answer(self, messages, *, model, system=None):
        super().answer(messages, model=model, system=system)
        said = "\n".join(str(m.get("content", "")) for m in messages)
        return ("Reading 30 pages is a Quantity habit, and a habit can be a number or a time. Piano practice is a Timer habit."
                if "does not address them: track how long I practice piano" in said else
                "Reading 30 pages is a Quantity habit, and a habit can be a number or a time.")


def test_a_reply_that_drops_a_part_is_written_again_once_with_the_part_named():
    provider = PartsProvider(decisions=[{"action": "answer", "rationale": "r", "user_intent": "ask", "model_tier": "sonnet",
                                         "request_parts": PARTS}])
    cfg = OrchestratorConfig()
    cfg.overseer = False
    cfg.verify_claims = False
    res = Orchestrator(retrieval=StubRetrieval(), provider=provider, registry=ModelRegistry(provider), config=cfg).run(
        "I want to track reading 30 pages a day and also how long I practice piano. Can a habit be a number or a time?")
    assert "Piano practice" in res.text, res.text
    directives = "\n".join(["\n".join(str(m.get("content", "")) for m in call) for call in provider.all_answer_messages] + [str(x) for x in provider.answer_systems])
    assert "THE PERSON ASKED FOR 3 THINGS" in directives


def test_parts_listed_by_one_cheap_call_are_cleaned_and_a_bad_reply_is_no_parts():
    assert cov.ask_parts(lambda prompt: 'Here: ["reading 30 pages", "piano time", 7]', "m") == ["reading 30 pages", "piano time"]
    assert cov.ask_parts(lambda prompt: "no list", "m") == []

    def broken(prompt):
        raise RuntimeError("down")
    assert cov.ask_parts(broken, "m") == []


def test_a_reply_that_covers_one_of_two_items_named_in_one_sentence_leaves_the_other_uncovered():
    """Parts split per item, as the prompts now ask, so a reply about reading alone misses the piano part; one part for the whole sentence would pass it."""
    from quest_ai_runner.intelligence.mind.response_writer.reply_coverage import PARTS_PROMPT, uncovered_parts
    assert "one part per item" in PARTS_PROMPT
    reply = "Yes. Choose the Quantity type with a target of 30 pages and log how many pages you read each time."
    assert uncovered_parts(reply, ["track reading 30 pages a day", "track how long I practice piano"]) == ["track how long I practice piano"]
    assert uncovered_parts(reply, ["track reading 30 pages a day and how long I practice piano"]) == []
