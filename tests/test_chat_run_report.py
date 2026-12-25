"""What a person reads from a run started in their chat: a report written for them, a plain line for what the run is doing, no model name in the text, and a
hand-off that says it is still working (never that it stopped). Each is decided from structured facts: where the request came from, the event's tool, the result's exit reason."""
from types import SimpleNamespace

from hubofhubs.api import DeepResult, ProgressEvent

from quest_ai_runner.body.internal_context.run_store.executor_reporting import ReportingMixin
from quest_ai_runner.consciousness.request_intake.executor_support import _model_used_note, run_description


def test_what_a_run_is_doing_is_a_plain_line_never_a_command_or_a_host():
    raw = ProgressEvent(type="exec", text="$ python3 quest.py add_quest_note --kw 'reason=Adds a research note only' 2>&1 | tee run.log", data={"phase": "tool_call"})
    line = run_description(raw, "Research typical costs for retiling a floor, then add a note to this quest.")
    assert line.startswith("Working on: Research typical costs") and "$" not in line and "--kw" not in line
    named = ProgressEvent(type="exec", text="tool add_quest_note", data={"phase": "tool_call", "tool": "add_quest_note"})
    assert run_description(named, "x") == "Adding a note to the quest"
    assert run_description(ProgressEvent(type="token", text="t", data={}), "x") == ""


class Orchestrator:
    def __init__(self):
        self.styles = []

    def synthesize_task_report(self, request, summary, rep_preamble=None, report_style=""):
        self.styles.append(report_style)
        return "Added a note to your quest with a short budget list and the three first steps."

    def report_claims_unbacked(self, *a, **k):
        return False


class Legacy:
    def synthesize_task_report(self, request, summary, rep_preamble=None):      # a brain that has not heard of report styles is called as before
        return "ok report"

    def report_claims_unbacked(self, *a, **k):
        return False


def reporter(orch):
    r = ReportingMixin.__new__(ReportingMixin)
    r._brain = orch
    return r


def test_the_model_that_ran_the_work_is_in_the_run_record_not_in_the_report():
    d = DeepResult(met=True, model="sonnet", resolved_model="claude-x")
    assert "Completed with model" in _model_used_note([d])      # still produced, for the task's own stream
    import inspect
    from quest_ai_runner.body.internal_context.run_store import executor_reporting
    assert "done_report += _model_used_note" not in inspect.getsource(executor_reporting)
