"""The metric record in the deep goal loop: values kept by code, checked by the flow, handed to every consumer as data.

ESOI's rule for work is "what the relevant metric result was before and after your change". Here the goal loop is run for
real (only the verifier's verdict is scripted) with a worker that calls the real tool registry the way the deep worker's
shell command does, and the tests pin what the FLOW does with the ledger: the one request to record a result when a change
has none (once, never a loop, only where the runner's own records say something changed), the measured and the recorded
rows kept side by side, the payload on the result, the events and the text, and that nothing in all of it asks a model.

Offline: no model, no network, no real worker. The arm under the loop is the selected one (slice-and-writeback) unless a test
names another; with no specification records around, it reads nothing, so the gate tests below stand under it as they did.
"""
from __future__ import annotations

import re
import threading
from types import SimpleNamespace
from typing import Any, Dict, List, Optional

import pytest
from esoi import scaffold

from esoi import AFTER, BEFORE, EVERY_MOMENT
from esoi import NOT_RECORDED_LINE, MetricResult
from hubofhubs.api import DeepResult
from hubofhubs.api import EVENT_MILESTONE, EVENT_RESULT, EVENT_STATUS, Mode
from quest_ai_runner.intelligence.critical_thinking.goal_iteration import DoctrineOnly, SliceAndWriteback, SliceOnly
from quest_ai_runner.intelligence.critical_thinking.metric_translation.goal_metrics import NUDGE_BRIEF
from hubofhubs.api import ModelRegistry
from quest_ai_runner.body.configuration.orchestrator_types import OrchestratorConfig
from quest_ai_runner.self.assembler.resolve import default_name, names, resolve
from quest_ai_runner.world.tools.tools import ToolContext, ToolResult, ToolSpec, build_tool_registry

from .conftest import StubProvider, StubRetrieval
from .test_fast_edit_ladder import _cfg
from .scripted_runs_support import ScriptedProvider

TASK = "task_1"
GREETING = "make the greeting function greet a person by name in the standard form"


class Timeline:
    """Everything the person was shown, in order."""

    def __init__(self) -> None:
        self.events: List[Any] = []
        self.lock = threading.Lock()

    def update(self, event, mode) -> None:
        with self.lock:
            self.events.append(event)

    def statuses(self) -> List[str]:
        return [e.text for e in self.events if e.type == EVENT_STATUS]


class Worker:
    """A deep worker that does its scripted steps through the REAL tool registry, as the shell command does.

    ``steps`` is one list per attempt: ``"change"`` (a tool that acts, which the tool-call ledger sees),
    ``("record", args)`` and ``("na", reason)`` (calls to record_metric_result, keyed by the run id the brief told it)."""

    def __init__(self, registry, steps, *, output="Changed the file.", session_id: Optional[str] = "sess-1",
                 working_dir: Optional[str] = None, write_receipt: bool = False, timeline: Optional[Timeline] = None,
                 landed: int = 0, task_id: Optional[str] = TASK):
        self.registry, self.steps, self.output, self.session_id = registry, list(steps), output, session_id
        self.write_receipt, self.timeline = write_receipt, timeline
        self.landed, self.task_id = landed, task_id   # file changes counted as landed; the id the worker's calls carry
        self.cfg = SimpleNamespace(working_dir=working_dir)
        self.calls: List[Dict[str, Any]] = []
        self.run_id: Optional[str] = None

    def run_goal(self, *, goal, brief, model=None, max_turns=None, resume_session_id=None, **kwargs):
        self.calls.append({"brief": brief, "resume": resume_session_id, "model": model})
        if self.timeline is not None:
            self.timeline.events.append(SimpleNamespace(type="worker", text=goal))
        found = re.search(r"--run (\w+)", brief)
        self.run_id = self.run_id or (found.group(1) if found else None)
        for step in (self.steps.pop(0) if self.steps else []):
            if step == "change":
                assert self.registry.invoke("write_things", {}, ToolContext(task_id=self.task_id,
                                                                            meta={"run_id": self.run_id})).ok
            elif step[0] == "record":
                out = self.registry.invoke("record_metric_result", step[1],
                                           ToolContext(task_id=self.task_id, meta={"run_id": self.run_id}))
                assert out.ok, out.text
            elif step[0] == "na":
                out = self.registry.invoke("record_metric_result", {"not_applicable": True, "reason": step[1]},
                                           ToolContext(task_id=self.task_id, meta={"run_id": self.run_id}))
                assert out.ok, out.text
        resumed = len(self.calls) > 1 and resume_session_id
        return DeepResult(met=True, output="Recorded it." if resumed else self.output, session_id=self.session_id,
                          has_write_receipt=self.write_receipt and not resumed,
                          changes_landed=0 if resumed else self.landed)


class FixedMeter:
    """A meter that answers from a list, one value per reading. ``cheap`` says whether a reading takes no time, ``serves``
    which moments (before the work, after it) it can answer."""
    name = "fixed"

    def __init__(self, *values, cheap: bool = False, serves=EVERY_MOMENT):
        self.values = list(values)
        self.reads = 0
        self.cheap = cheap
        self.serves = serves

    def measure(self, spec_slice, working_dir=None):
        self.reads += 1
        return self.values.pop(0) if self.values else None


@pytest.fixture
def world(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)   # a bare folder: no specification records around unless a test makes some
    monkeypatch.setenv("HOME", str(tmp_path))
    registry = build_tool_registry({"QAR_METRIC_LEDGER_DIR": str(tmp_path / "metrics"),
                                    "QAR_TOOL_LEDGER_DIR": str(tmp_path / "tools")})
    registry.register(ToolSpec(name="write_things", description="writes", mutates=True,
                               handler=lambda args, ctx: ToolResult(ok=True, text="written")))
    return SimpleNamespace(registry=registry, tmp_path=tmp_path)


def sources(done):
    return [m["source"] for m in done.metric_results]


# -- the gate: a change with no metric result is asked for once -------------------------------------


# -- the facts come from the ledger, never from the words ----------------------------------------------


# -- the arms ------------------------------------------------------------------------------------------

@pytest.fixture
def repo(world):
    root = world.tmp_path / "repo"
    scaffold.init(root, "demo_pkg", say=lambda *_: None)
    return root


# -- selection through resolve -------------------------------------------------------------------------

def test_the_deep_run_arms_and_the_quest_specification_arm_are_declared_and_the_runners_own_measuring_is_selected():
    assert default_name("run-applies-esoi") == "slice-and-writeback"
    assert default_name("apply-changes-to-esoi-specifications") == "quest_spec_records"
    assert names("run-applies-esoi") == ["generic-doctrine", "slice-and-writeback", "slice-only"]
    assert names("apply-changes-to-esoi-specifications") == ["append_to_description", "derived_flag", "metric_source", "quest_spec_records", "record_field_edit"]
    assert resolve("run-applies-esoi") is SliceAndWriteback
    assert resolve("run-applies-esoi", "slice-only") is SliceOnly
    assert resolve("run-applies-esoi", "generic-doctrine") is DoctrineOnly


# -- what every consumer is handed ---------------------------------------------------------------------

def deep_plan() -> Dict[str, Any]:
    return {"action": "deep", "goal": "Do the work",
            "deep_subtasks": [{"goal": "Do the work", "brief": "do it"}], "rationale": "deep"}
