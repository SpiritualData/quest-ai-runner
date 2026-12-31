"""The overlapping-request and dependent-work suites: they load, their new fields are refused in a wrong shape, and their checks tell
a good chat from a bad one (no network, no model)."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import case_setup  # noqa: E402
import dependency  # noqa: E402
import overlap  # noqa: E402
import runner  # noqa: E402

BASE = {"id": "X-1", "area": "a", "rubric": ["r"], "message": "hi", "dataset": "implicit"}


@pytest.mark.parametrize("suite, prefix", [("overlapping_chat", "OC"), ("dependent_work", "DW")])
def test_each_suite_loads_thirty_cases(suite, prefix):
    cases = runner.load_cases(suite)
    assert [c["id"] for c in cases] == [f"{prefix}-{n:03d}" for n in range(1, 31)]
    assert all(c["suite"] == suite for c in cases)
    assert all(case_setup.needs_serial(c) for c in cases if c.get("followups") or "expect_tasks" in c)


@pytest.mark.parametrize("extra", [
    {"followups": []}, {"followups": [{"message": "x", "stop": 0}], "expect_overlap": {"ai_replies": 1}},
    {"followups": [{"stop": 2}], "expect_overlap": {"ai_replies": 1}}, {"followups": [{"message": "x", "from": "Nobody"}], "expect_overlap": {"ai_replies": 1}},
    {"followups": [{"message": "x"}], "expect_overlap": {"relations": {"1": "beside"}}}, {"followups": [{"message": "x"}]},
    {"expect_tasks": [{"name": "b", "match": ["b"], "needs": ["a"]}]}, {"finish": []},
    {"expect_tasks": [{"name": "a", "match": ["a"]}], "finish": [{"task": "a", "status": "lost", "expect": {"a": "held"}}]}])
def test_a_wrong_shape_is_refused(extra):
    assert case_setup.case_problems({**BASE, **extra})


def chat(**changes):
    observed = {"messages": [{"index": 0, "stored": 1, "position": 0}, {"index": 1, "stored": 1, "position": 1}],
                "replies": [{"to": 0, "text": "a", "by": "Quest AI", "position": 2, "note": False},
                            {"to": 1, "text": "b", "by": "Quest AI", "position": 3, "note": False}],
                "relations": {"1": ["waits"]}, "overlapped": {"1": True}, "stops": {}}
    return {**observed, **changes}


def failed(observed):
    case = {"followups": [{"message": "then"}], "expect_overlap": {"ai_replies": 2, "relations": {"1": "waits"}, "reply_order": [0, 1]}}
    return [c["name"] for c in overlap.checks(case, observed) if not c["ok"]]


def test_overlap_checks():
    assert failed(chat()) == []
    assert failed(chat(overlapped={"1": False})) == ["sent while a reply was still being written"]
    assert failed(chat(relations={})) == ["relation of message 1 in ['waits']"]
    swapped = [dict(r, position=5 - r["position"]) for r in chat()["replies"]]
    assert failed(chat(replies=swapped)) == ["reply_order [0, 1]"]
    assert "each reply linked to its question" in failed(chat(replies=[dict(r, to=None) for r in chat()["replies"]]))


def test_stored_replies_links_by_id_and_leaves_out_short_lines():
    rows = [{"id": "h0", "text": "one", "ai": False, "by": "me", "to": "", "kind": None},
            {"id": "h1", "text": "two", "ai": False, "by": "me", "to": "", "kind": None},
            {"id": "a0", "text": "Added.", "ai": True, "by": "Quest AI", "to": "", "kind": None},
            {"id": "a1", "text": "answer", "ai": True, "by": "Quest AI", "to": "h0", "kind": None}]
    messages, replies = overlap.stored_replies([(0, "h0", "one"), (1, "h1", "two")], rows, {"a0": 1}, {"Added."})
    assert [(m["index"], m["stored"], m["position"]) for m in messages] == [(0, 1, 0), (1, 1, 1)]
    assert [(r["to"], r["note"]) for r in replies] == [(1, True), (0, False)]


def test_dependency_checks_compare_the_order_not_the_ids():
    case = {"expect_tasks": [{"name": "find", "match": ["supplier"]}, {"name": "draft", "match": ["draft"], "needs": ["find"]}]}
    find = {"id": "t1", "text": "Research a supplier", "needs": None, "run_when": "always", "state": "released"}
    draft = {"id": "t2", "text": "Draft an enquiry", "needs": ["t1"], "run_when": "prev_met", "state": "held"}

    def failed_checks(*tasks):
        return [c["name"] for c in dependency.checks(case, {"tasks": list(tasks), "finish": []}) if not c["ok"]]
    assert failed_checks(find, draft) == []
    assert failed_checks(find, dict(draft, needs=[], state="released"))
    assert failed_checks(find) and failed_checks(find, draft, dict(find, id="t3"))
