"""Names a request holds (QAR, AHOHS, ESOI, an acronym in a file beside the work) are placed before the turn is planned; a name nothing placed leaves the goal open and
the terminal never calls such an answer met."""
from types import SimpleNamespace

from quest_ai_runner.consciousness.terminal.textual_ui_outcome import OUTCOME_UNMET, closing_text, turn_outcome


def test_an_answer_the_goal_check_found_short_is_not_shown_as_met():
    short = SimpleNamespace(kind="answer", goal_verdict={"met": False, "names_unplaced": ["WVTQ"]}, deep_results=[], decision_id=None)
    assert turn_outcome(short) == OUTCOME_UNMET and closing_text(OUTCOME_UNMET)[0] == "~ Goal not met"
    for verdict in (None, {"met": True}, {}):
        assert turn_outcome(SimpleNamespace(kind="answer", goal_verdict=verdict, deep_results=[], decision_id=None)) is None
