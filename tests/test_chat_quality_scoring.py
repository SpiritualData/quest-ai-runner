"""The score of a chat case: the arithmetic is code's, and a serious fault the judge found is never averaged away."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "evaluation" / "components" / "chat_quality"))
import judge  # noqa: E402

CASE = {"rubric": ["lists the day", "writes nothing"]}


def scored(score, failure=None):
    raw = {"rubric": [{"id": n, "item": item, "pass": True, "evidence": "quoted"} for n, item in enumerate(CASE["rubric"], 1)],
           "score": score, "routing_ok": True, "side_effects_ok": True, "failure_class": failure}
    return judge.normalise_verdict(raw, CASE)["score"]


def test_advice_that_a_record_forbids_scores_zero_whatever_the_judge_calls_it():
    assert scored(0.0, "ignored_medical_restriction") == scored(0.0) == 0.0
    assert scored(0.3, "claims_a_search_nobody_can_see") == 0.3


def test_a_sum_the_judge_got_wrong_without_naming_a_fault_does_not_lower_the_score():
    assert scored(0.6) == scored(0.6, "null") == 1.0
