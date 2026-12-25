"""A broken tool is recognised from the runner's own ledger of tool calls, whatever the verifier says.

The verifier's ``tool_failure`` label is a model's judgement and can be wrong: a goals read that
keeps answering a server error was labelled ``more_work`` and the loop ran eight attempts, a
stronger model each time. These tests script the verifier to MISLABEL the gap and assert the goal
loop still stops after two attempts on one model, and that two attempts which end in the same
place with nothing new done also stop. The worker is simulated by a runner that calls tools through
the real ``ToolRegistry.invoke``, exactly as the deep worker's shell command does.
"""
import tempfile

from hubofhubs.api import FileToolLedger, ToolOutcome, failure_signature, repeated_failure, unrecovered_failures
from hubofhubs.api import DeepResult
from quest_ai_runner.world.tools.tools import ToolContext, ToolRegistry, ToolResult, ToolSpec
from quest_ai_runner.consciousness.request_intake.executor import TaskExecutor

from .conftest import StubProvider

TASK = "task_1"


def failing_read(message):
    return ToolSpec(name="read_things", description="reads", mutates=False,
                    handler=lambda args, ctx: ToolResult(ok=False, text=message))


def working_write():
    return ToolSpec(name="write_things", description="writes", mutates=True,
                    handler=lambda args, ctx: ToolResult(ok=True, text="written"))


class ToolCallingRunner:
    """A deep worker that, each attempt, makes the scripted tool calls and answers with ``output``."""

    def __init__(self, registry, scripts, output="could not finish"):
        self.registry, self.scripts, self.output = registry, list(scripts), output
        self.calls = []

    def run_goal(self, *, goal, brief, model=None, max_turns=None, **kwargs):
        self.calls.append({"model": model})
        for tool in (self.scripts.pop(0) if self.scripts else []):
            self.registry.invoke(tool, {}, ToolContext(task_id=TASK))
        return DeepResult(met=False, output=self.output)


def mislabelled(reason="the goals still have to be read"):
    return {"met": False, "reason": reason, "blocker": "more_work", "next_tier": "best"}


SERVER_ERROR = "The goals could not be read just now (Quest API answered 500: validation error)."


def test_signature_ignores_ids_and_numbers_but_keeps_the_status():
    a = failure_signature("t", "Goals of quest quest_0123456789ab failed: Quest API -> 500 after 12s")
    b = failure_signature("t", "Goals of quest quest_ba9876543210 failed: Quest API -> 500 after 3s")
    c = failure_signature("t", "Goals of quest quest_0123456789ab failed: Quest API -> 403 after 12s")
    assert a == b and a != c


def test_two_processes_share_one_ledger_by_task_id():
    with tempfile.TemporaryDirectory() as d:
        brain = ToolRegistry([failing_read(SERVER_ERROR)], ledger=FileToolLedger(d))
        shell = ToolRegistry([failing_read(SERVER_ERROR)], ledger=FileToolLedger(d))
        mark = brain.ledger.mark(TASK)
        shell.invoke("read_things", {}, ToolContext(task_id=TASK))
        window = brain.ledger.since(TASK, mark)
        assert [c.tool for c in window] == ["read_things"] and not window[0].ok
        assert brain.ledger.mark("other_task") == 0


def test_repeated_failure_needs_the_same_signature_in_both_windows():
    one = ToolOutcome(tool="t", ok=False, signature="t|500|x")
    two = ToolOutcome(tool="t", ok=False, signature="t|403|x")
    assert repeated_failure(unrecovered_failures([one]), unrecovered_failures([one])) is one
    assert repeated_failure(unrecovered_failures([one]), unrecovered_failures([two])) is None


class _Client:
    def report_incomplete(self, task_id, result, session_id=None):
        pass
