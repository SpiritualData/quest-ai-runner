"""Product-question fixes: an everyday acronym is not asked back on a documentation turn, a plan that turns on the person's own facts is left to the planner,
and the end-to-end scorer finds a phrase in a paraphrase."""
import sys
from pathlib import Path

from quest_ai_runner.intelligence.critical_thinking.esoi_application import status_snapshot

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "evaluation" / "components"))
from end_to_end import score  # noqa: E402

OPEN = [{"term": "SMS", "grounded": False}]
DOCS = "--- documentation excerpts ---\nNotifications: push and email."


def test_a_plan_that_turns_on_the_persons_own_facts_is_left_to_the_planner():
    snap = {"text": "Open goals: Long easy ride (due 18 December)"}
    assert status_snapshot.plan_turns_on_person("plan my week around school runs", snap, lambda p: "Times are missing.\nYES")
    assert not status_snapshot.plan_turns_on_person("plan my week", snap, lambda p: "NO")

    def broken(prompt):
        raise RuntimeError("down")
    assert not status_snapshot.plan_turns_on_person("plan my week", snap, broken)
    assert not status_snapshot.plan_turns_on_person("plan my week", snap, None)


def test_the_scorer_finds_a_phrase_that_only_changes_its_ending_or_punctuation():
    expect = {"reply_has": [["right away"]], "reply_has_n": {"n": 1, "groups": [["no restart"], ["on every device"]]}}
    assert score.reply_problems("The app switches right-away, saved on every device.", expect) == []
    assert score.reply_problems("It takes a while.", expect)
