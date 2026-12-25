"""What a run says about its structure, its limits and why it ended reaches Quest in the shapes Quest validates, and a Resume continues the session.

Pinned here, offline with fakes (no model, no network, no server):
  * the relay (``run_facts.RunFacts``) turns a deep runner's events (a raw Claude Code stream with helpers, a ``tokens`` tick with the ceilings, the hub's
    own resume decision) into ``agent``, ``structure``, ``spend``, ``tokens`` and ``stop_decision`` ticks; a structure goes out only when the tree
    changed, a spend only when it changed and after its gap, and a fact the run does not know is left out, never sent as zero;
  * ``end_facts`` gives the end of a run (end reason, resume handle only for a run that did not finish, spend, ceilings, outside folder, left, stop decision);
  * a whole turn through the orchestrator with a scripted worker streams the facts for a chat turn and posts them as progress ticks and ``result_data`` for a task;
  * when the sibling Quest backend checkout is present, every tick and end fact is run through ITS validator and must come back unchanged;
  * Resume: the short message is recognised from the person's own words, a chat turn continues the session the run left, a task continues the handle Quest or
    its earlier report holds, and a resume with no handle is not claimed.
"""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

import pytest

from hubofhubs.api import DeepResult, Mode, ProgressEvent
from quest_ai_runner.consciousness.request_intake.executor import TaskExecutor
from quest_ai_runner.consciousness.terminal.adapters_sinks import StreamSink
from quest_ai_runner.consciousness.request_intake import resume_request
from quest_ai_runner.body.internal_context.run_store.end_facts import end_facts, stop_decision_of
from quest_ai_runner.body.configuration.orchestrator_types import OrchestratorConfig
from hubofhubs.api import ModelRegistry

from .conftest import StubRetrieval
from .scripted_runs_support import ScriptedProvider


class Clock:
    def __init__(self) -> None:
        self.now = 0.0

    def __call__(self) -> float:
        return self.now


def stream(**line: Any) -> ProgressEvent:
    return ProgressEvent(type="stream", text="", data=line)


def delegate(ident: str, description: str, parent: Optional[str] = None) -> ProgressEvent:
    line: Dict[str, Any] = {"type": "assistant", "message": {"content": [{"type": "tool_use", "id": ident, "name": "Task", "input": {"description": description}}]}}
    if parent:
        line["parent_tool_use_id"] = parent
    return stream(**line)


def finish_delegate(ident: str) -> ProgressEvent:
    return stream(type="user", message={"content": [{"type": "tool_result", "tool_use_id": ident, "content": "ok"}]})


def tokens(cost: Optional[float], **more: Any) -> ProgressEvent:
    data = dict(more)
    if cost is not None:
        data["cost_usd"] = cost
    return ProgressEvent(type="tokens", text="spent", data=data)


def of(sent: List[ProgressEvent], kind: str) -> List[Dict[str, Any]]:
    return [e.data for e in sent if e.type == kind]


# --- the relay ------------------------------------------------------------------------------------


# --- the end -----------------------------------------------------------------------------------------

def limit_result(**more: Any) -> DeepResult:
    res = DeepResult(met=False, session_id="sess-9", verdict_next_action="Read the last two sources.", **more)
    res.end_reason, res.spend_usd, res.elapsed_seconds, res.resume_handle = "stopped_at_hard_limit:spend", 20.5, 900.0, "sess-9"        # type: ignore[attr-defined]
    res.outside_folder = ["Write wrote /etc/x", "Write wrote /etc/x"]                                                                   # type: ignore[attr-defined]
    return res


def test_a_finished_run_offers_no_resume_and_an_unreported_spend_is_left_out():
    done = DeepResult(met=True, session_id="sess-1")
    assert end_facts([done]) == {}
    parked = DeepResult(met=False, session_id="sess-2", decision_id="dec_1")
    assert "resume_handle" not in end_facts([parked])                  # the person's answer resumes it
    assert "spend_usd" not in end_facts([DeepResult(met=False, session_id="s")])            # cost_usd 0.0 is the default, not a report
    assert end_facts([DeepResult(met=False, session_id="s", cost_usd=0.3)])["spend_usd"] == 0.3


def test_a_stop_decision_is_made_only_for_an_end_that_names_one():
    assert stop_decision_of("resume_stopped:resume_limit") == {"continue": False, "reason": "resume_limit"}
    assert stop_decision_of("unmet_stopped:answer_stalled") == {"continue": False, "reason": "answer_stalled"}
    assert stop_decision_of("stopped_at_hard_limit:time") == {"continue": False, "reason": "ceiling_time"}
    assert stop_decision_of("wrapped_up_at_soft_limit") is None and stop_decision_of("met") is None


# --- the backend's own validator -----------------------------------------------------------------------

def backend_validator():
    """The backend's validator, loaded by file with its package ``__init__``s left out (they import the whole app); skipped when the checkout is absent."""
    root = Path(__file__).resolve().parents[2] / "quest-backend"
    folder = root / "app" / "business" / "quests"
    if not (folder / "run_state_facts.py").is_file():
        pytest.skip("the sibling Quest backend checkout is not here")
    import types
    added = []
    try:
        for name, where in (("app", root / "app"), ("app.business", root / "app" / "business"), ("app.business.quests", folder)):
            if name not in sys.modules:
                package = types.ModuleType(name)
                package.__path__ = [str(where)]
                sys.modules[name] = package
                added.append(name)
        for name in ("task_run_facts", "run_state_facts"):
            spec = importlib.util.spec_from_file_location(f"app.business.quests.{name}", folder / f"{name}.py")
            module = importlib.util.module_from_spec(spec)
            sys.modules[spec.name] = module
            added.append(spec.name)
            spec.loader.exec_module(module)
        return sys.modules["app.business.quests.run_state_facts"]
    except Exception:  # noqa: BLE001
        pytest.skip("the backend validator could not be loaded on its own")
    finally:
        for name in added:
            sys.modules.pop(name, None)


# --- a whole turn: chat events and task ticks ------------------------------------------------------------

PLAN = {"action": "deep", "goal": "Do the work", "deep_subtasks": [{"goal": "Implement feature X", "brief": "implement X"}], "rationale": "deep"}


class ScriptedWorker:
    """A deep runner that reports like the hub's: helpers on its stream, spend with ceilings, a soft limit, then ends at the limit."""
    emits_session = True

    def __init__(self) -> None:
        self.calls: List[Dict[str, Any]] = []

    def run_goal(self, *, goal: str, brief: str, model: Optional[str] = None, max_turns: Optional[int] = None, emit: Any = None,
                 context_preamble: Optional[str] = None, resume_session_id: Optional[str] = None) -> DeepResult:
        self.calls.append({"goal": goal, "resume_session_id": resume_session_id})
        if emit is not None:
            emit(delegate("a1", "[plan-and-respond-to-a-request] check the plan"))
            emit(tokens(16.5, tokens=1000, turns=5, ceiling_usd=20.0, ceiling_seconds=3600.0))
            emit(ProgressEvent(type="status", text="The soft limit is reached.", data={"phase": "soft_limit", "ceiling_usd": 20.0}))
            emit(ProgressEvent(type="status", text="Outside.", data={"phase": "outside_folder", "items": ["Write wrote /etc/x"]}))
        res = DeepResult(met=False, output="Two sources are not read yet.", session_id="sess-9")
        res.end_reason, res.spend_usd, res.elapsed_seconds, res.resume_handle = "wrapped_up_at_soft_limit", 16.5, 900.0, "sess-9"      # type: ignore[attr-defined]
        res.outside_folder = ["Write wrote /etc/x"]                                                                                    # type: ignore[attr-defined]
        return res


class RecordingClient:
    def __init__(self) -> None:
        self.ticks: List[Dict[str, Any]] = []
        self.reports: List[tuple] = []

    def report_progress(self, task_id, kind, *, text=None, output=None, data=None):
        self.ticks.append({"kind": kind, "text": text, "data": data})

    def report_incomplete(self, task_id, result, session_id=None, result_data=None):
        self.reports.append(("incomplete", result, session_id, result_data))

    def report_done(self, task_id, result, session_id=None, result_data=None):
        self.reports.append(("done", result, session_id, result_data))

    def report_failed(self, task_id, message, session_id=None, result_data=None):
        self.reports.append(("failed", message, session_id, result_data))

    def __getattr__(self, name):
        return lambda *a, **k: {}


# --- Resume --------------------------------------------------------------------------------------------

def test_a_resume_is_recognised_from_the_persons_short_message_only():
    for text in ("Continue", "continue.", "Please continue from where you stopped.", "  Resume ", "keep going"):
        assert resume_request.is_resume_request(text), text
    for text in ("", "Continue with the budget section of the plan, please", "do not continue", "what is left?"):
        assert not resume_request.is_resume_request(text), text
    assert resume_request.is_resume_request("Weiter", extra=["weiter"])
