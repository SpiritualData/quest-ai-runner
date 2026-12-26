"""Which week, month or quarter a goal is for is worked out in code, and none is planned for a period that is over."""
from datetime import date

import pytest

from quest_ai_runner.body.hands.quest_operations.goal_links import normalize_period, over, period_days
from quest_ai_runner.body.hands.quest_operations.tools_quest_goals import create_or_update_quest_goal_spec
from quest_ai_runner.body.hands.quest_operations.tools_quest_ops import create_goal_spec, update_goal_spec
from quest_ai_runner.body.hands.system_operations.goal_facts import period_words
from quest_ai_runner.world.tools.tools import ToolContext
from quest_ai_runner.world.tools.tools_status import ToolStatus

TODAY = date(2026, 12, 25)


@pytest.mark.parametrize("said, period", [
    ("this week", "2026_W52"), ("week", "2026_W52"), ("", "2026_W52"), ("next week", "2026_W53"), ("Next_Month", "2027_01"), ("this quarter", "2026_Q4"), ("next quarter", "2027_Q1"),
    ("next year", "2027"), ("week of 2027-01-02", "2026_W53"), ("tomorrow", "2026-12-26"), ("2026_W51", "2026_W51"), ("2027-01-04", "2027-01-04")])
def test_a_period_said_in_words_is_worked_out(said, period):
    assert normalize_period(said, TODAY) == period


def test_the_days_of_a_period():
    assert period_days("2026_W51") == (date(2026, 12, 14), date(2026, 12, 20))
    assert period_days("2026_Q4") == (date(2026, 10, 1), date(2026, 12, 31)) and period_days("2028_02")[1] == date(2028, 2, 29)
    assert period_days("2026_W60") is None and period_days("soon") is None


def test_a_period_that_is_over_is_told_with_the_one_that_runs():
    assert over("2026_W51", TODAY) == "2026_W51 (2026-12-14 to 2026-12-20) is over. This week is 2026_W52 (2026-12-21 to 2026-12-27)"
    assert not over("2026_W52", TODAY) and not over("2026-12-20", TODAY) and "2026_12" in over("2026_11", TODAY)


@pytest.mark.parametrize("build, args", [(create_or_update_quest_goal_spec, {"title": "Swim twice"}), (create_goal_spec, {"title": "Swim twice"}), (update_goal_spec, {"goal_id": "g1"})])
def test_no_goal_is_written_into_a_week_that_is_over(build, args):
    def client():
        raise AssertionError("nothing may be written")
    result = build({}, client).handler({"quest_id": "q1", "period": "2020_W10", **args}, ToolContext(quest_id="q1"))
    assert result.status == ToolStatus.REFUSED and "is over" in result.text


def test_a_week_is_told_by_its_monday():
    assert period_words("2026_W52") == "the week of Monday 21 December 2026"
