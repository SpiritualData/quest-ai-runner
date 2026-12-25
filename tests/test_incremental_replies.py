"""Incremental replies and asks: the pure interim policy, the ask policy, and the goal loop wired to both. Fully
offline: scripted providers, a stub escalation sink, no network, no model.

Run: .venv/bin/python -m pytest tests/test_incremental_replies.py -q -p no:cacheprovider
"""
from __future__ import annotations

from dataclasses import replace
from typing import Any, Dict, List

from hubofhubs.api import ToolOutcome
from hubofhubs.api import DeepResult
from hubofhubs.api import EVENT_DECISION, EVENT_INTERIM, EVENT_RESULT
from quest_ai_runner.consciousness.judgment_calls.blocked_ask import done_text
from quest_ai_runner.consciousness.terminal.adapters_sinks import StreamSink
from quest_ai_runner.consciousness.judgment_calls.ask_policy import (
    Assignee, ask_dedupe_key, blocks_on_person, file_ask, resolve_assignee, stop_reason_of)
from hubofhubs.api import ModelRegistry
from quest_ai_runner.body.configuration.orchestrator_types import OrchestratorConfig

from .conftest import StubRetrieval
from .done_evidence_support import ANALYSIS, LOOKUP, Provider, Runner


# ---- the pure policy


def test_done_comes_from_receipts_and_coverage_and_never_from_the_worker_account():
    done = done_text(receipts=["Added the goal X"], coverage={"processed": 2, "total": 5, "unit": "entries"})
    assert "- Added the goal X" in done and "2 of 5" in done
    assert done_text(receipts=[], coverage=None) == ""   # a worker that reports nothing gives nothing to show


# ---- the ask policy

def test_only_a_person_block_is_an_ask_and_a_platform_fault_is_not():
    fixable = ToolOutcome(tool="t", ok=False, signature="t|403|forbidden")
    fault = ToolOutcome(tool="t", ok=False, signature="t|500|server error")
    assert blocks_on_person("needs_person", "Which account?")
    assert not blocks_on_person("needs_person", "")
    assert blocks_on_person("tool_failure", "no access", [fixable])
    assert not blocks_on_person("tool_failure", "down", [fault])
    assert not blocks_on_person("tool_failure", "down", [])
    assert not blocks_on_person("more_work", "q")
    assert stop_reason_of(exhausted_budget=True, stalled=False, tool_failure=True, attempts_spent=True) == "tool_fault"
    assert stop_reason_of(exhausted_budget=True, stalled=False, tool_failure=False, attempts_spent=True) == "budget"
    assert stop_reason_of(exhausted_budget=False, stalled=True, tool_failure=False, attempts_spent=True) == "stalled"
    assert stop_reason_of(exhausted_budget=False, stalled=False, tool_failure=False, attempts_spent=True) == "attempt_cap"


def test_the_assignee_is_the_asker_unless_a_participant_resolves():
    people = [{"user_id": "u1", "name": "Ana Lopez"}, {"user_id": "u2", "name": "Ben Ito"}]
    assert resolve_assignee("asker", "", people, "u1") == Assignee("u1", "asker")
    assert resolve_assignee("member", "u2", people, "u1") == Assignee("u2", "member")
    assert resolve_assignee("member", "Ben", people, "u1") == Assignee("u2", "member")
    assert resolve_assignee("member", "nobody", people, "u1") == Assignee("u1", "asker", fell_back=True)
    assert resolve_assignee("member", "u1", people, "u1") == Assignee("u1", "asker")


def test_the_dedupe_key_is_stable_per_turn_and_gap():
    assert ask_dedupe_key("t1", "c", "Which  account?") == ask_dedupe_key("t1", "c", "which account?")
    assert ask_dedupe_key("t1", "c", "a") != ask_dedupe_key("t2", "c", "a")


class Sink:
    def __init__(self, fail=False):
        self.fail, self.sent = fail, []

    def escalate(self, escalation):
        if self.fail:
            raise RuntimeError("down")
        self.sent.append(escalation)
        return "d-1"


def test_file_ask_returns_an_id_or_an_honest_failure():
    ok = file_ask(Sink(), question="q", why_only_you="w", done="", options=None, quest_id="Q", conv_id="c", turn_id="t",
                  asker_user_id="u1", assignee=Assignee("u1", "asker"), summary="q")
    assert ok.filed and ok.decision_id == "d-1"
    bad = file_ask(Sink(fail=True), question="q", why_only_you="", done="", options=None, quest_id=None, conv_id="", turn_id="",
                   asker_user_id="", assignee=Assignee("", "asker"), summary="q")
    assert not bad.filed and "down" in bad.error
    assert not file_ask(None, question="q", why_only_you="", done="", options=None, quest_id=None, conv_id="", turn_id="",
                        asker_user_id="", assignee=Assignee("", "asker"), summary="q").filed


# ---- the goal loop


def run(orch, meta=None) -> List[Dict[str, Any]]:
    events: List[Dict[str, Any]] = []
    # nobody reads this thread live: the question is filed as an ask (a live chat asks it in the reply, see test_inline_ask_and_landed_receipt)
    orch.run("do the thing", sink=StreamSink(events.append), context_meta={**(meta or {}), "live_user_turn": False})
    return events


NOT_MET = {"met": False, "reason": "two entries are still missing", "next_action": "read the last two", "blocker": "more_work",
           "progress_gap": "some entries are still missing", "progress_next": "read the rest of them"}


def receipts(text, *lines):
    return DeepResult(met=True, output=text, observations=list(lines), observations_reported=True, has_write_receipt=True)


# ---- the "why more" and "next" are written without the worker's output and checked against stored text

class WriterProvider(Provider):
    """A provider whose ``interim_progress`` call returns a scripted pair and keeps the prompts it was given."""

    def __init__(self, *a, writes, **k):
        super().__init__(*a, **k)
        self.writes = list(writes)

    def plan(self, prompt, *, model, tool_schema):
        if tool_schema.get("name") == "interim_progress":
            self.calls.append("interim_progress")
            self.prompts.setdefault("interim_progress", []).append(prompt)
            return self.writes.pop(0)
        return super().plan(prompt, model=model, tool_schema=tool_schema)


# ---- the team real turn (2026-11-01): two decision-requests for one blocked turn, one of them raised by the worker itself

class KeyedSink(Sink):
    """The backend's contract in memory: one open ask per dedupe key, a repeat returns the open one."""

    def __init__(self):
        super().__init__()
        self.rows = {}

    def escalate(self, escalation):
        self.sent.append(escalation)
        return self.rows.setdefault(escalation.dedupe_key, "d-%d" % (len(self.rows) + 1))


def test_one_blocked_turn_files_one_ask_however_the_gap_is_worded():
    first, second = ask_dedupe_key("t1", "c", "Please release the deposit"), ask_dedupe_key("t1", "c", "Bram must pay 1200 USD")
    assert first == second                                  # a turn has one ask; a reworded gap on a later attempt is the same ask
    assert ask_dedupe_key("t1", "c", "a") != ask_dedupe_key("t2", "c", "a")
    sink = KeyedSink()
    for gap in ("Please release the deposit", "Bram must pay 1200 USD"):
        file_ask(sink, question=gap, why_only_you="", done="", options=None, quest_id=None, conv_id="c", turn_id="t1",
                 asker_user_id="u1", assignee=Assignee("u2", "member"), summary=gap)
    assert len(set(sink.rows.values())) == 1


def test_the_ask_text_tells_the_asker_who_was_asked_and_that_the_answer_comes_back_to_them():
    from quest_ai_runner.consciousness.judgment_calls.ask_policy import ask_text
    text = ask_text("- Made 2 other tool calls", "May the deposit be released?", "Bram")
    assert "Bram" in text and "May the deposit be released?" in text and "answer" in text and "you" in text.lower()
    assert "—" not in text
