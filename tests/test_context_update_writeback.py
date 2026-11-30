"""A finished run's receipt is recorded where each item lives in Quest, and only when nothing more is owed.

Seen is per reader; applied is per item. These pin which dispositions write, to what, and that a run that applied nothing,
or a source with no place in Quest for "applied", writes nothing.
"""
import base64

from quest_ai_runner.body.intake_sources.context_update_writeback import (
    quest_note_ask_key, write_back)
from quest_ai_runner.body.intake_sources.context_updates import parse_dispositions


class Client:
    def __init__(self, pending=("teamdec_a1",)):
        self.insights, self.decisions, self.asks = [], [], []
        self.pending = list(pending)

    def list_quest_insights(self, quest_id, limit=10, include_acted=False):
        return {"collection_id": "col1", "items": [{"id": "ent2", "collectionId": "teammate_col"}]}

    def mark_insight_acted_on(self, entry_id, collection_id, action_taken_description=""):
        self.insights.append((entry_id, collection_id, action_taken_description))
        return {"ok": True}

    def list_decisions_for_quest(self, quest_id):
        return [{"decision_id": d, "quest_id": quest_id, "status": "resolved", "resolution": "approve",
                 "ai_action_status": "pending"} for d in self.pending]

    def mark_decisions_acted(self, ids, task_id=None):
        self.decisions.append((list(ids), task_id))
        return {"acted": list(ids), "skipped": []}

    def update_ask(self, item_key, state=None, note="", *, kind=None, question=""):
        self.asks.append((item_key, state, note, kind))
        return {"key": item_key}


OFFERED = [("U1", "insights", "ent1"), ("U2", "insights", "ent2"), ("U3", "decisions", "teamdec_a1"),
           ("U4", "quest_notes", "note9"), ("U5", "reflections", "2026-11-28"), ("U6", "decisions", "teamdec_open")]


def _run(text, client=None, **kw):
    client = client or Client()
    written = write_back(client, "q1", OFFERED, parse_dispositions(text), task_id="t1", **kw)
    return client, written


def test_done_ticks_the_insight_with_the_runs_own_words_and_nothing_less_does():
    client, written = _run("Context used:\n  [U1] done: created the goal Draft chapter two\n"
                           "  [U2] partial: started the outline")
    assert client.insights == [("ent1", "col1", "created the goal Draft chapter two")]
    assert [w.item_id for w in written if w.source == "insights"] == ["ent1"]


def test_a_teammates_insight_is_ticked_in_their_own_collection():
    client, _ = _run("Context used:\n  [U2] done: filed the bug")
    assert client.insights == [("ent2", "teammate_col", "filed the bug")]


def test_an_insight_left_for_the_person_stays_unticked():
    for line in ("standing: followed it", "noted: background", "declined: not ours", "blocked: needs access",
                 "asked: which one", "not used"):
        client, _ = _run(f"Context used:\n  [U1] {line}")
        assert client.insights == [], line


def test_an_answered_ask_the_run_dealt_with_is_marked_acted_on_only_when_quest_still_waits_on_it():
    client, written = _run("Context used:\n  [U3] done: restarted the backend\n  [U6] done: asked again")
    assert client.decisions == [(["teamdec_a1"], "t1")]
    assert [w.item_id for w in written if w.source == "decisions"] == ["teamdec_a1"]


def test_a_noted_answer_also_clears_the_ask_but_partial_does_not():
    client, _ = _run("Context used:\n  [U3] noted: approval recorded")
    assert client.decisions == [(["teamdec_a1"], "t1")]
    client, _ = _run("Context used:\n  [U3] partial: half of it")
    assert client.decisions == []


def test_a_note_claim_lands_on_the_notes_own_ask_in_quest():
    client, _ = _run("Context used:\n  [U4] done: added the Status column; standing: report it every time")
    key = quest_note_ask_key("q1", "note9")
    assert base64.urlsafe_b64decode(key + "=" * (-len(key) % 4)).decode() == "q1|quest_note|note9"
    assert client.asks == [(key, "done", "added the Status column", None)]


def test_a_standing_note_is_sorted_as_standing_without_a_state():
    client, _ = _run("Context used:\n  [U4] standing: page numbers in every report")
    assert client.asks == [(quest_note_ask_key("q1", "note9"), None, "page numbers in every report", "standing")]


def test_a_source_with_no_place_for_applied_and_a_skipped_source_write_nothing():
    client, written = _run("Context used:\n  [U5] done: read it\n  [U3] done: x", skip_sources=("decisions",))
    assert written == [] and client.decisions == [] and client.insights == []


def test_a_failing_write_never_raises_and_the_rest_still_go():
    class Broken(Client):
        def mark_insight_acted_on(self, *a, **k):
            raise RuntimeError("503")
    client, written = _run("Context used:\n  [U1] done: a\n  [U4] done: b", client=Broken())
    assert [w.source for w in written] == ["quest_notes"]


def test_no_client_or_no_card_writes_nothing():
    assert write_back(None, "q1", OFFERED, {"U1": [("done", "x")]}) == []
    assert write_back(Client(), "", OFFERED, {"U1": [("done", "x")]}) == []


def test_the_autopilot_receipt_path_writes_back_through_the_executor(tmp_path):
    """End of an autopilot-composed run: the pass left its offer with the ledger; the receipt records it in Quest too."""
    from quest_ai_runner.consciousness.feedback_learning.feedback_ledger import FeedbackLedger
    from quest_ai_runner.consciousness.request_intake.executor import TaskExecutor

    ledger = FeedbackLedger(str(tmp_path / "ledger.json"))
    ledger.remember_offer("t1", "q1", [("U1", "insights", "ent1"), ("U3", "decisions", "teamdec_a1")])

    class Engine:
        _ledger = ledger

    ex = TaskExecutor.__new__(TaskExecutor)
    ex._context_bundle = None
    ex._update_engine = Engine()
    ex._receipt_task_id = "t1"
    ex._client = Client()
    ex._guidance_manager = None
    ex._record_dispositions("did it\n\nContext used:\n  [U1] done: made the goal\n  [U3] done: restarted it")
    assert ex._client.insights == [] and ex._client.decisions == []      # held until the run is known to be done
    assert ex.flush_write_back("other_task", "done") == []                # never written for another task
    ex._record_dispositions("did it\n\nContext used:\n  [U1] done: made the goal\n  [U3] done: restarted it")
    ex.flush_write_back("t1", "done")
    assert ex._client.insights == [("ent1", "col1", "made the goal")]
    assert ex._client.decisions == [(["teamdec_a1"], "t1")]


def test_an_incomplete_run_writes_nothing_back(tmp_path):
    from quest_ai_runner.consciousness.feedback_learning.feedback_ledger import FeedbackLedger
    from quest_ai_runner.consciousness.request_intake.executor import TaskExecutor

    ledger = FeedbackLedger(str(tmp_path / "ledger.json"))
    ledger.remember_offer("t1", "q1", [("U1", "insights", "ent1")])

    class Engine:
        _ledger = ledger

    ex = TaskExecutor.__new__(TaskExecutor)
    ex._context_bundle, ex._update_engine, ex._receipt_task_id = None, Engine(), "t1"
    ex._client, ex._guidance_manager = Client(), None
    ex._record_dispositions("Context used:\n  [U1] done: made the goal")
    assert ex.flush_write_back("t1", "incomplete") == [] and ex._client.insights == []
    assert ex.flush_write_back("t1", "done") == []                       # the hold was dropped, not kept
