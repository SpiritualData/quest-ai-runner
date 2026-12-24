"""A request whose work lives on a computer the chat cannot reach takes no planner: covered work is queued and then reported, uncovered work gets one writing call."""
import esoi
from types import SimpleNamespace

import pytest

from hubofhubs.api import DeepResult, Mode, ModelRegistry
from quest_ai_runner.intelligence.mind.context_intake.orchestrator_environment_path import EnvironmentPathMixin
from quest_ai_runner.intelligence.mind.orchestrator import Orchestrator
from quest_ai_runner.intelligence.mind.orchestrator_types import OrchestratorConfig
from quest_ai_runner.intelligence.mind.planner.orchestrator_decide_tool import DEFERRED_RUNNER_KEY
from quest_ai_runner.intelligence.mind.request_router import examples_path

ORDER = "The calendar page in our repo falls back to UTC, please fix it on the dev server"
QUESTION = "can you open the budget spreadsheet on my laptop and tell me the total"
COVERED = {"reach": "outside", "covered_by": "dev server", "asks_change": True, "needs_records": False}
UNCOVERED = {"reach": "outside", "covered_by": None, "asks_change": False, "needs_records": False}


class Records:
    def query(self, spec):
        return None


GOAL = "Stop the calendar page falling back to UTC."


class Provider:
    """``writes``: the prompts of the replies written here. The planner is recorded, and stops the turn."""

    def __init__(self):
        self.writes, self.planned = [], []

    def list_models(self):
        return []

    def answer(self, messages, model=None, system=None, **kw):
        prompt = messages[-1]["content"]
        if "somewhere you cannot reach" in str(system):
            self.writes.append(str(system) + str(prompt))
            return "I have not opened it: your laptop is not connected. Attach the file here or paste the numbers."
        if "done-standard" in str(system).lower() or "done-standard" in str(prompt).lower():
            return GOAL
        if "handed the user's request off" in str(prompt):
            self.writes.append(str(prompt))
            return "Queued for the dev server. I will report back here."
        return ""

    def plan(self, *args, **kw):
        self.planned.append(True)
        raise RuntimeError("the planner was reached")


class Queue:
    """The deferred route's runner: confirms the enqueue, or refuses it."""

    starts_background_work = True

    def __init__(self, refuses=False):
        self.refuses, self.asked = refuses, []

    def run_goal(self, *, goal, brief, **kw):
        self.asked.append((goal, brief))
        if self.refuses:
            return DeepResult(met=False, error="AI tasks are off")
        return DeepResult(met=True, deferred=True, output='Queued as task #7: "Fix the calendar time zone".')


@pytest.fixture(autouse=True)
def classifier_arm_selected(monkeypatch):
    monkeypatch.setattr(examples_path.ExamplesPath, "__init__", lambda self, plumbing, labelled=None, k=8: None)
    monkeypatch.setattr(examples_path.ExamplesPath, "route", lambda self, request, context=None: {"path": "external_environment", "route": "action", "reason": "test"})
    with esoi.override("route-a-request", "examples_classifier", scope="quest_ai_runner"):
        yield


def turn(monkeypatch, verdict, message, queue, meta=None):
    monkeypatch.setattr(Orchestrator, "reach_verdict", lambda self, text: verdict)
    provider = Provider()
    orchestrator = Orchestrator(retrieval=Records(), provider=provider, registry=ModelRegistry(provider), deep_runners={DEFERRED_RUNNER_KEY: queue},
                                config=OrchestratorConfig(deferred_deep_queued=True))
    try:
        result = orchestrator.run(message, mode=Mode.LIVE, context_meta=meta)
    except RuntimeError:
        result = None
    return result, provider


def test_covered_work_is_queued_once_and_reported_after_the_queue_confirms(monkeypatch):
    queue = Queue()
    result, provider = turn(monkeypatch, COVERED, ORDER, queue)
    assert result.exit_reason == "handed_over" and result.text.startswith("Queued for the dev server")
    assert len(queue.asked) == 1 and ORDER in queue.asked[0][1]          # the person's own words go with the work
    assert "Work the request above" not in queue.asked[0][1]
    assert len(provider.writes) == 1 and "Queued as task #7" in provider.writes[0] and not provider.planned


def test_uncovered_work_is_one_writing_call_and_queues_nothing(monkeypatch):
    queue = Queue()
    result, provider = turn(monkeypatch, UNCOVERED, QUESTION, queue)
    assert result.exit_reason == "out_of_reach" and "not opened" in result.text
    assert len(provider.writes) == 1 and "attach the file" in provider.writes[0] and not queue.asked and not provider.planned


def test_a_refused_queue_goes_on_to_the_full_flow(monkeypatch):
    queue = Queue(refuses=True)
    result, provider = turn(monkeypatch, COVERED, ORDER, queue)
    assert len(queue.asked) >= 1 and provider.planned and not provider.writes
    assert result is None or result.exit_reason != "handed_over"


@pytest.mark.parametrize("verdict", [{**COVERED, "needs_records": True}, {**COVERED, "asks_change": False}, {**UNCOVERED, "needs_records": True}, None])
def test_a_turn_that_rests_on_records_or_is_not_settled_keeps_the_full_flow(monkeypatch, verdict):
    queue = Queue()
    result, provider = turn(monkeypatch, verdict, ORDER, queue)
    assert provider.planned      # the full flow took the turn; what it does from there is its own
    assert result is None or result.exit_reason not in ("handed_over", "out_of_reach")


def test_guide_sections_the_caller_read_do_not_keep_the_planner(monkeypatch):
    result, provider = turn(monkeypatch, UNCOVERED, QUESTION, Queue(), meta={"pre_reads": [{"locator": "guide", "text": "No section matched."}]})
    assert result.exit_reason == "out_of_reach" and not provider.planned


@pytest.mark.parametrize("only_reads, reads, serves", [(True, [{"name": "web_page", "args": {}}], True), (True, [], False), (False, [{"name": "web_page", "args": {}}], False)])
def test_a_link_that_reading_serves_is_opened_before_it_is_called_out_of_reach(only_reads, reads, serves):
    chosen = SimpleNamespace(only_reads=only_reads, reads=reads)
    host = SimpleNamespace(collect_started=lambda future: future)
    assert EnvironmentPathMixin.reading_serves(host, SimpleNamespace(reads_ahead=chosen)) is serves
    assert EnvironmentPathMixin.reading_serves(host, SimpleNamespace(reads_ahead=None)) is False
