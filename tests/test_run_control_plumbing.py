"""The run's control channel reaches a deep worker that declares it, and only that run's worker.

* the goal work hands ``run_control`` to a runner whose ``run_goal`` NAMES ``control``;
* the executor builds a control bound to its own task id: claims come from that task, seen is
  reported for that task, and a stop is read from that task.
"""
from typing import Any, List

from hubofhubs.api import DeepResult
from hubofhubs.api import ModelRegistry
from tests.services_support import services_for
from quest_ai_runner.intelligence.critical_thinking.goal_completion.worked_goal import WorkPorts, WorkRules, work_until_met
from hubofhubs.api import ControlMessage, RunControl
from quest_ai_runner.consciousness.request_intake.executor import TaskExecutor

from .conftest import StubProvider, StubRetrieval
from .test_runner import MockQuestClient


class ControlAwareRunner:
    def __init__(self) -> None:
        self.controls: List[Any] = []

    def run_goal(self, *, goal, brief, model=None, max_turns=None, control=None) -> DeepResult:
        self.controls.append(control)
        return DeepResult(met=True, output="done")


def work(runner, control=None):
    """Work one goal with ``runner``, handing it the run's control the way a task's run does."""
    work_until_met("G", "B", WorkPorts(runners=(runner,), verify=lambda *_: {"met": True}, options={"control": control} if control else {}),
                   WorkRules(models=("fast",), max_iterations=1))


def test_a_runner_that_declares_control_receives_this_runs_control():
    runner = ControlAwareRunner()
    control = RunControl(label="run-1")
    work(runner, control)
    assert runner.controls == [control]


def test_no_control_is_passed_when_the_caller_gave_none():
    runner = ControlAwareRunner()
    work(runner)
    assert runner.controls == [None]


class ControlClient(MockQuestClient):
    def __init__(self) -> None:
        super().__init__([])
        self.claimed_for: List[str] = []
        self.seen_calls: List[tuple] = []
        self.pending = [{"message_id": "m1", "text": "  also check the logs  "},
                        {"message_id": "m2", "text": ""}]
        self.cancelled = False
        self.pause = False

    def claim_task_messages(self, task_id):
        self.claimed_for.append(task_id)
        out, self.pending = self.pending, []
        return out

    def mark_task_messages_seen(self, task_id, message_ids, where="planner"):
        self.seen_calls.append((task_id, list(message_ids), where))
        return []

    def is_task_cancelled(self, task_id):
        return self.cancelled

    def is_task_pause_requested(self, task_id):
        return self.pause


def test_the_executor_builds_a_control_bound_to_its_own_task():
    client = ControlClient()
    provider = StubProvider(decisions=[{"action": "answer", "rationale": "ok"}])
    ex = TaskExecutor(client, services_for(retrieval=StubRetrieval(), provider=provider,
                                           registry=ModelRegistry(provider)))
    control = ex._build_run_control("task-7")
    messages = control.claim_inputs()
    assert messages == [ControlMessage(id="m1", text="also check the logs")]   # blank text dropped
    assert client.claimed_for == ["task-7"]
    assert control.claim_inputs() == []                  # handed over once
    control.mark_seen(["m1"], "deep_worker")
    assert client.seen_calls == [("task-7", ["m1"], "deep_worker")]
    assert control.cancel_requested() is False and control.pause_requested() is False
    client.cancelled = True
    client.pause = True
    assert control.pause_requested() is True


def test_a_client_without_the_new_methods_still_gives_a_safe_control():
    client = MockQuestClient([])
    provider = StubProvider(decisions=[{"action": "answer", "rationale": "ok"}])
    ex = TaskExecutor(client, services_for(retrieval=StubRetrieval(), provider=provider,
                                           registry=ModelRegistry(provider)))
    control = ex._build_run_control("task-8")
    assert control.claim_inputs() == []
    control.mark_seen(["x"], "deep_worker")             # no such client method: nothing raised
    assert control.pause_requested() is False


def test_message_claims_are_throttled_but_never_lost(monkeypatch):
    import quest_ai_runner.consciousness.request_intake.executor as exmod
    now = [1000.0]
    monkeypatch.setattr(exmod.time, "monotonic", lambda: now[0])
    client = ControlClient()
    provider = StubProvider(decisions=[{"action": "answer", "rationale": "ok"}])
    ex = TaskExecutor(client, services_for(retrieval=StubRetrieval(), provider=provider,
                                           registry=ModelRegistry(provider)))
    control = ex._build_run_control("task-9")
    assert control.claim_inputs() == [ControlMessage(id="m1", text="also check the logs")]
    now[0] += 2
    control.claim_inputs()
    assert client.claimed_for == ["task-9"]                  # inside the window: no call
    now[0] += exmod.RUN_CONTROL_CLAIM_SECONDS
    control.claim_inputs()
    assert client.claimed_for == ["task-9", "task-9"]        # next window: claims again
