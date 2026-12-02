"""An ask's dedupe key never makes unrelated work share one ask (2026-12-02).

A fixed 'turn-ask:none' key let one open ask stand in for every task that filed an ask with no
turn or conversation id. A named turn keeps one ask per turn; an unnamed one gets its own key; a
task run is named by its task id.
"""
from types import SimpleNamespace

from quest_ai_runner.consciousness.judgment_calls.ask_policy import ask_dedupe_key
from quest_ai_runner.intelligence.mind.delegation.worker_ask_adoption import adopt_worker_asks


def test_named_turn_keeps_one_key():
    assert ask_dedupe_key("t1", "c") == ask_dedupe_key("t1", "", "other words")
    assert ask_dedupe_key("", "c") == "turn-ask:c"


def test_unnamed_asks_never_share_a_key():
    first, second = ask_dedupe_key("", ""), ask_dedupe_key("", "")
    assert first != second and "turn-ask:none" in first


def test_task_run_ask_row_under_the_task_key_is_not_adopted_again():
    row = {"decision_id": "d1", "summary": "Which list?", "dedupe_key": "turn-ask:task_9"}
    sink = SimpleNamespace(open_decisions_for_quest=lambda quest_id: [row], withdraw_decision=lambda i: None)
    assert adopt_worker_asks(sink, quest_id="q1", before=frozenset(), meta={"task_id": "task_9"}) == []
