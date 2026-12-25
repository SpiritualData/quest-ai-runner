"""General advice that read none of the person's records keeps its figures; a reply that had records stays checked."""
from types import SimpleNamespace

from hubofhubs.api import strip_unsupported


def test_the_figure_cut_still_removes_an_unsupported_claim_about_the_person():
    text = "Try 10 minutes a day. You logged 12 sessions last month."
    cut, dropped = strip_unsupported(text, "walks of 10 minutes; run log: 3 sessions")
    assert dropped == ["12"] and "12 sessions" not in cut and "10 minutes" in cut
