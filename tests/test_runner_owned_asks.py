"""The runner owns the turn's ask, a final that needs the person files one, and a shared thread's reply is not written from private records.

Three real defects of the second real tier (2026-11-01), each pinned offline: a reply said "I've sent X a request" while the ask was filed
by the worker's own tool to someone else and never shown; a final that put its question in plain text left nothing to track; a final in a
shared thread quoted the asker's private record. Fully offline: scripted providers, in-memory sinks and clients.
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Any, Dict, List

from hubofhubs.api import EVENT_DECISION, EVENT_RESULT
from quest_ai_runner.consciousness.terminal.adapters_sinks import StreamSink
from quest_ai_runner.consciousness.judgment_calls.ask_policy import ask_state_block, record_turn_ask
from hubofhubs.api import ModelRegistry
from quest_ai_runner.body.configuration.orchestrator_types import OrchestratorConfig
from quest_ai_runner.world.tools.tools import ToolContext, ToolRegistry
from quest_ai_runner.body.hands.quest_operations.tools_quest_ops import create_decision_spec

from .conftest import StubRetrieval
from .done_evidence_support import LOOKUP, Provider

PEOPLE = [{"user_id": "u1", "name": "Ana"}, {"user_id": "u2", "name": "Bram"}]
META = {"asker_user_id": "u1", "user_id": "u1", "conv_id": "c1", "turn_id": "t1", "participants": PEOPLE}


class Client:
    """What the create_decision tool talks to: the backend's contract in memory (one open ask per dedupe key)."""

    def __init__(self):
        self.calls: List[Dict[str, Any]] = []

    def list_open_decisions_for_quest(self, quest_id):
        return []

    def list_assignable_members(self, quest_id):
        return [dict(p) for p in PEOPLE]

    def create_decision(self, summary, **kw):
        self.calls.append(dict(kw, summary=summary))
        return {"decision_id": "d-%d" % len(self.calls)}


class RecordingProvider(Provider):
    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self.system: List[str] = []

    def answer(self, messages, *, model, system=None):  # noqa: ARG002
        self.system.append(str(system) + "\n" + "\n".join(str(m) for m in messages))
        return "I've sent Chidi Eze a request."


class Sink:
    def __init__(self):
        self.sent, self.rows = [], {}

    def escalate(self, escalation):
        self.sent.append(escalation)
        return self.rows.setdefault(escalation.dedupe_key, "s-%d" % (len(self.rows) + 1))


def run(orch, meta=META) -> List[Dict[str, Any]]:
    events: List[Dict[str, Any]] = []
    # nobody reads this thread live: the question is filed as an ask (a live chat asks it in the reply, see test_inline_ask_and_landed_receipt)
    orch.run("book the photographer", sink=StreamSink(events.append), context_meta=dict(meta, live_user_turn=False))
    return events


# ---- (1) the runner owns the ask


def test_the_tool_files_under_the_turns_key_and_notes_the_ask_in_the_turn_ledger():
    client, ledger = Client(), []
    spec = create_decision_spec({}, client_factory=lambda: client)
    result = spec.handler({"summary": "Please approve 350 USD"}, ToolContext(user_id="u1", meta=dict(META, turn_asks=ledger)))
    assert result.ok
    assert client.calls[0]["dedupe_key"] == "turn-ask:t1" and client.calls[0]["assignee_user_id"] == "u1"   # no one named: the asker
    assert ledger == [{"decision_id": "d-1", "assignee_user_id": "u1", "summary": "Please approve 350 USD"}]


def test_a_named_assignee_who_is_no_teammate_is_refused_and_never_filed_to_the_asker():
    client, ledger = Client(), []
    spec = create_decision_spec({}, client_factory=lambda: client)
    result = spec.handler({"summary": "Please approve 350 USD", "assignee": "Chidi Eze"},
                          ToolContext(user_id="u1", meta=dict(META, turn_asks=ledger)))
    assert not result.ok and "no one has been contacted" in result.text.lower()
    assert client.calls == [] and ledger == []


# ---- (2) a final that needs the person files the ask


# ---- (3) a shared thread's reply is not written from the asker's private records

def cards():
    return [{"id": "marathon", "title": "Run a marathon in April", "adapter": "cards", "rendered_section": "### Card: Run a marathon in April\nWeek 6 of 16, left knee sore after hills, physio on Thursday",
             "items": []},
            {"id": "club", "title": "Club banquet", "adapter": "cards", "visible_to_all": True, "rendered_section": "### Card: Club banquet\nHarbour Hall hold until Friday", "items": []},
            {"id": "turn-1", "title": "a turn", "adapter": "turn", "rendered_section": "earlier turn", "items": []}]


# ---- the metric

def real_case(**over):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "evaluation" / "components"))
    from interim_reply import live_turns
    case = dict(id="X", name="x", arm="new", surface="group", audience="shared", message="m", expect_ask=True, expect_interim="maybe",
                messages=[{"kind": "final", "text": "ok"}], log=[], asks_filed=[], callers=[], private_titles=[], events=[])
    case.update(over)
    return live_turns, case


def test_the_metric_requires_an_ask_when_one_is_expected_and_reads_the_final_for_leaks():
    live, case = real_case()
    assert "no ask on a turn that needed the person" in live.check(case)
    live, case = real_case(expect_ask="maybe", private_titles=["Run a marathon in April"],
                           messages=[{"kind": "final", "text": "Your Run a marathon in April plan fits."}])
    assert "a private card's text reached an interim, an ask or the final in the shared thread" in live.check(case)
    live, case = real_case(expect_ask="maybe", private_titles=["Run a marathon in April"])
    assert not live.check(case)


def test_the_metric_accepts_an_ask_from_a_person_block_an_asking_final_or_an_adopted_worker_ask_and_nothing_else():
    row = {"id": "d-1", "assigned_to": "user-alice", "notify_user_id": "user-alice", "dedupe_key": "k", "summary": "s"}
    live, base = real_case(expect_ask="maybe", asks_filed=[row], messages=[{"kind": "ask", "text": "q", "data": {}}, {"kind": "final", "text": "ok"}])
    unexplained = [p for p in live.check(dict(base, log=[{"step": "verdict", "blocker": "more_work", "question": "q"}])) if "verdict was" in p]
    assert unexplained                                                       # an ask with no structural source is still a problem
    for log, callers in (([{"step": "verdict", "blocker": "needs_person", "question": "q"}], []),
                         ([{"step": "verdict", "blocker": "more_work", "asks_person": True, "question": "q"}], []),
                         ([], [["create_decision", "handler"]])):
        assert not [p for p in live.check(dict(base, log=log, callers=callers)) if "verdict was" in p]
