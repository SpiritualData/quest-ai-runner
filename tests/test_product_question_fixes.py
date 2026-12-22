"""Product-question fixes: an everyday acronym is not asked back on a documentation turn, a plan that turns on the person's own facts is left to the planner,
and the end-to-end scorer finds a phrase in a paraphrase."""
import sys
from pathlib import Path

from quest_ai_runner.intelligence.critical_thinking.esoi_application import status_snapshot
from quest_ai_runner.self.role_understanding.terms import open_names_unless_documented

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "evaluation" / "components"))
from end_to_end import score  # noqa: E402

OPEN = [{"term": "SMS", "grounded": False}]
DOCS = "--- documentation excerpts ---\nNotifications: push and email."


def test_a_name_nothing_placed_is_open_on_a_plain_turn_and_not_on_a_documentation_turn():
    assert open_names_unless_documented(OPEN, "some context", "") == ["SMS"]
    assert open_names_unless_documented(OPEN, DOCS, "") == []
    assert open_names_unless_documented(OPEN, None, "product_docs") == []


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


def test_the_parts_call_reports_a_wish_with_no_goal_and_still_reads_a_bare_array():
    from quest_ai_runner.intelligence.mind.response_writer.reply_coverage import ask_parts, ask_parts_and_wish
    assert ask_parts_and_wish(lambda p: '{"parts": ["a", "b"], "wish_only": true}', "m") == (["a", "b"], True)
    assert ask_parts_and_wish(lambda p: 'Sure: {"parts": [], "wish_only": false}', "m") == ([], False)
    assert ask_parts(lambda p: '["x", "y"]', "m") == ["x", "y"]
    assert ask_parts_and_wish(lambda p: "no json", "m") == ([], False)

    def broken(prompt):
        raise RuntimeError("down")
    assert ask_parts_and_wish(broken, "m") == ([], False)


def test_a_long_quoted_sample_request_is_not_first_person_words_copied_from_a_record():
    from quest_ai_runner.intelligence.mind.response_writer.reply_standards import copied_first_person
    example = "Overnight, research the best standing desks under $400 and draft me a comparison."
    evidence = [f'A request such as "{example}" becomes a Web search task.']
    assert copied_first_person(f'Example: "{example}"', evidence) == []
    assert copied_first_person("Awaiting my preview before it goes out.", ["The note says: awaiting my preview before it goes out"]) == ["my preview before"]


def test_a_quoted_sample_phrase_is_not_an_unsupported_name_on_a_documentation_turn():
    from quest_ai_runner.intelligence.mind.response_writer.reply_standards import EvidenceIndex, unsupported_values
    draft = 'Track runs with a habit such as "Run 3 times per week".'
    assert unsupported_values(draft, EvidenceIndex.of("--- documentation excerpts ---\nA habit can be 'Complete 3 times per week'.", None, None)) == []
    assert unsupported_values(draft, EvidenceIndex.of("Goals: Plan the week", None, None)) == ["Run 3 times per week"]
