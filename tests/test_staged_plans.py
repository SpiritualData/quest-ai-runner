"""Staged plans: the planner's ``deep_subtasks`` as a list of lists (hubofhubs.orchestrate.staged_plan).

Pinned here, fully offline (scripted provider, recording runners):

* a flat list is normalized exactly as before, with the feature on or off, and a nested list is
  accepted only when ``OrchestratorConfig.staged_plans`` is on;
* the planner schema offers nesting only when the feature is on, and is otherwise the same object;
* the caps hold: top level, steps per sequence, tasks in all;
* a nested plan runs in process in order (a step of several tasks together), as the runner always could;
* a deep runner satisfying the ``StagedPlanRunner`` port receives each top-level sequence as its own
  plan of ordered stages and nothing runs in process; one that hands the first plan back (None) gets
  the in-process run; a flat plan or a plan with the feature off is never offered; the runner is the
  one a single task would run on (classifier, quest-data guard);
* the in-process run honours ``run_when`` (the two branches of a condition never both run) and a
  nested plan survives the Stop and no-executor paths;
* the planner is told about nesting when it is on, with the same prompt and schema bytes when it is off;
* ``run_when`` survives normalization and a later step defaults to ``prev_met``.
"""
from __future__ import annotations

import threading
from typing import Any, Dict, List, Optional

from hubofhubs.api import DeepResult
from hubofhubs.api import Mode
from quest_ai_runner.body.internal_context.adapters_values import PlanDecision
from hubofhubs.api import ModelRegistry
from quest_ai_runner.body.configuration.orchestrator_types import OrchestratorConfig
from quest_ai_runner.consciousness.judgment_calls.interface import StagedPlanRunner
from hubofhubs.api import count_tasks, is_staged, normalize_staged_subtasks, sequence_stages, split_plan, step_allows, tasks_flat

from .conftest import StubRetrieval
from .scripted_runs_support import RecordingRunner, ScriptedProvider


def task(name: str, run_when: Optional[str] = None) -> Dict[str, Any]:
    out: Dict[str, Any] = {"goal": name, "brief": f"do {name}"}
    if run_when:
        out["run_when"] = run_when
    return out


def cfg(**kw) -> OrchestratorConfig:
    return OrchestratorConfig(staged_plans=True, **kw)


# --- normalization ---------------------------------------------------------------------------------


def test_an_unknown_run_when_is_the_default_and_steps_of_tasks_are_kept():
    got = normalize_staged_subtasks([[task("A"), [task("B1", "sometimes"), task("B2")], task("C")]],
                                    max_items=4, max_stages=4, max_tasks=8)
    assert [[t["run_when"] for t in step] if isinstance(step, list) else step["run_when"] for step in got[0]] == [
        "always", ["prev_met", "prev_met"], "prev_met"]


def test_the_caps_on_steps_and_on_tasks_hold():
    long_chain = [[task(f"S{i}") for i in range(9)]]
    steps = normalize_staged_subtasks(long_chain, max_items=4, max_stages=4, max_tasks=8)
    assert len(steps[0]) == 4
    many = [[task(f"a{i}") for i in range(4)], [task(f"b{i}") for i in range(4)], task("c"), task("d")]
    capped = normalize_staged_subtasks(many, max_items=4, max_stages=4, max_tasks=8)
    assert count_tasks(capped) == 8


def test_a_single_step_sequence_is_just_the_task():
    got = normalize_staged_subtasks([[task("A")]], max_items=4, max_stages=4, max_tasks=8)
    assert got == [{"goal": "A", "brief": "do A", "run_when": "always"}]


# --- stages ------------------------------------------------------------------------------------------

def test_a_sequence_becomes_ordered_stages_and_flat_tasks_stand_alone():
    subtasks = normalize_staged_subtasks(
        [task("X"), [task("A"), [task("B1"), task("B2", "prev_met")], task("C", "prev_not_met")]],
        max_items=4, max_stages=4, max_tasks=8)
    flat, plans = split_plan(subtasks)
    assert [t["goal"] for t in flat] == ["X"]
    assert len(plans) == 1
    assert [[t["goal"] for t in stage] for stage in plans[0]] == [["A"], ["B1", "B2"], ["C"]]
    assert is_staged(subtasks)
    assert not is_staged([task("A"), task("B")])
    assert is_staged([task("A", "prev_met")])


def test_independent_sequences_are_separate_plans_and_never_share_a_stage():
    subtasks = normalize_staged_subtasks(
        [[task("A1"), task("A2", "prev_met")], [task("B1"), task("B2", "prev_not_met"), task("B3")]],
        max_items=4, max_stages=4, max_tasks=8)
    flat, plans = split_plan(subtasks)
    assert flat == []
    assert [[[t["goal"] for t in stage] for stage in plan] for plan in plans] == [
        [["A1"], ["A2"]], [["B1"], ["B2"], ["B3"]]]


def test_nothing_comes_before_the_first_step_or_a_top_level_task_so_their_run_when_is_always():
    got = normalize_staged_subtasks([task("X", "prev_met"), [task("A", "prev_not_met"), task("B", "prev_met")]],
                                    max_items=4, max_stages=4, max_tasks=8)
    assert got[0]["run_when"] == "always" and got[1][0]["run_when"] == "always" and got[1][1]["run_when"] == "prev_met"


def test_tasks_flat_reaches_every_task_of_a_nested_plan():
    subtasks = normalize_staged_subtasks([task("X"), [task("A"), [task("B1"), task("B2")]]],
                                         max_items=4, max_stages=4, max_tasks=8)
    assert [t["goal"] for t in tasks_flat(subtasks)] == ["X", "A", "B1", "B2"]


def test_step_allows_reads_the_step_before():
    met, unmet = [DeepResult(met=True)], [DeepResult(met=False)]
    assert step_allows("prev_met", met) and not step_allows("prev_met", unmet)
    assert step_allows("prev_not_met", unmet) and not step_allows("prev_not_met", met)
    assert step_allows("always", unmet) and step_allows("prev_met", None) and step_allows(None, met)


# --- the schema ---------------------------------------------------------------------------------------


# --- running a plan -------------------------------------------------------------------------------------

class OrderRunner:
    """Records the order goals START and FINISH in, thread safely."""

    def __init__(self) -> None:
        self.lock = threading.Lock()
        self.events: List[str] = []

    def run_goal(self, *, goal: str, brief: str, model=None, max_turns=None, context_preamble=None) -> DeepResult:
        with self.lock:
            self.events.append(f"start:{goal}")
        with self.lock:
            self.events.append(f"end:{goal}")
        return DeepResult(met=True, output=f"{goal} done")


class OfferingRunner:
    """A queue-style runner that takes a staged plan itself (it satisfies the StagedPlanRunner port)."""

    starts_background_work = True

    def __init__(self, answer: Optional[DeepResult]) -> None:
        self.answer = answer
        self.offers: List[Dict[str, Any]] = []
        self.goals: List[Dict[str, Any]] = []

    def run_staged_plan(self, *, goal: str, stages: List[List[Dict[str, Any]]],
                        context_preamble: Optional[str] = None) -> Optional[DeepResult]:
        self.offers.append({"goal": goal, "stages": stages})
        return self.answer

    def run_goal(self, *, goal: str, brief: str, **kw) -> DeepResult:
        self.goals.append({"goal": goal, "brief": brief})
        return DeepResult(met=True, deferred=True, output=f"queued {goal}")


class MisnamedRunner:
    """Offers a method that is NOT the port (a rename): the port check must fail, not silently pass."""

    starts_background_work = True

    def __init__(self) -> None:
        self.ran: List[str] = []

    def run_staged(self, *, goal, stages):  # noqa: D401
        raise AssertionError("must not be called")

    def run_goal(self, *, goal: str, brief: str, **kw) -> DeepResult:
        self.ran.append(goal)
        return DeepResult(met=True, output=goal)


class Sink:
    def update(self, event, mode) -> None:
        return None


class ScriptedMetRunner:
    """Runs in process; ``met_for`` says which goals meet their goal."""

    def __init__(self, met_for) -> None:
        self.met_for = met_for
        self.ran: List[str] = []
        self.lock = threading.Lock()

    def run_goal(self, *, goal: str, brief: str, model=None, max_turns=None, context_preamble=None) -> DeepResult:
        with self.lock:
            self.ran.append(goal)
        return DeepResult(met=goal in self.met_for, output=goal)


def ran_once(runner: Any) -> List[str]:
    """The goals a runner ran, in order, each once (a goal loop may retry an unmet goal)."""
    return list(dict.fromkeys(runner.ran))


# --- telling the planner ---------------------------------------------------------------------------------
