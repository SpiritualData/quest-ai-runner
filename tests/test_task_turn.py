"""A queued task run through the request flow by the executor. The model is scripted, the worker and Quest are fakes; nothing calls a model."""
from __future__ import annotations

import ast
from pathlib import Path
import threading
from types import SimpleNamespace

import pytest
from hubofhubs.api import DeepResult
from hubofhubs.api import AuthenticationError, ModelRegistry, Operation, Parts, request_flow_Step, usage_limit

from quest_ai_runner.body.hands.system_operations import goal_worker, task_operations
from quest_ai_runner.consciousness.request_intake import task_edge, task_host, task_turn
from quest_ai_runner.intelligence.subconscious.context_retriever.card_update import CardUpdater
from quest_ai_runner.body.internal_context.run_store.task_result import TaskResult
from quest_ai_runner.consciousness.request_intake.executor import TaskExecutor
from quest_ai_runner.consciousness.request_intake.task_edge import TaskAsks, TaskRun
from quest_ai_runner.consciousness.request_intake.task_host import TaskHost
from tests.services_support import services_for
from quest_ai_runner.body.configuration.orchestrator_types import OrchestratorConfig

from .conftest import StubRetrieval
from .test_async_card_update import RecordingCardStore
from quest_ai_runner.world.tools.tools import ToolRegistry, ToolSpec
from quest_ai_runner.consciousness.request_intake import executor as executor_module
from .test_chat_turn import Vendor, calls, says
from .test_executor_pause import PauseClient


class Provider(Vendor):
    def plan(self, prompt, *, model, tool_schema, **kw):
        if tool_schema.get("name") == "goal_verdict":
            return dict(self.verdict)
        return {}

    def list_models(self):
        return ["claude-opus-4-8", "claude-sonnet-4-6", "claude-haiku-4-5"]

    verdict = {"met": True}


class Worker:
    def __init__(self, result=None):
        self.result, self.calls = result or DeepResult(met=True, output="wrote the report", session_id="s1"), []

    def run_goal(self, *, goal, brief, **kw):
        self.calls.append({"goal": goal, "brief": brief, **kw})
        return DeepResult(**vars(self.result))


def executor(worker, *turns, verdict=None):
    provider = Provider(*turns)
    if verdict:
        provider.verdict = verdict
    orch = services_for(retrieval=StubRetrieval({}), provider=provider, registry=ModelRegistry(provider), deep_runner=worker, config=OrchestratorConfig())
    client = PauseClient()
    return TaskExecutor(client, orch), client, provider


def run(worker, *turns, task=None, **kw):
    ex, client, provider = executor(worker, *turns, **kw)
    outcome = ex.execute({"id": "t1", "text": "Write the weekly report.", "status": "in_progress", **(task or {})})
    return outcome, client, provider


@pytest.fixture(autouse=True)
def flow(monkeypatch, tmp_path):
    monkeypatch.setattr(task_edge, "needs_person", lambda *args, **kwargs: {"person_needed": False})
    monkeypatch.setenv("QAR_TOOL_LEDGER_DIR", str(tmp_path))
    usage_limit.reset_for_tests()      # a limit one test records is the whole process's
    yield
    usage_limit.reset_for_tests()


TOLD = "The work \u201cThe weekly report is written\u201d is done."
HAND = ("hand_to_deep_worker", {"goal": "The weekly report is written", "their_words": "Write the weekly report."})


def test_a_task_the_worker_finishes_is_reported_done_by_the_flow():
    worker = Worker()
    outcome, _, _ = run(worker, calls(HAND), says(TOLD))
    assert outcome.status == "done" and len(worker.calls) == 1
    assert "Write the weekly report." in worker.calls[0]["brief"]


def test_work_that_is_not_verified_is_never_reported_done():
    outcome, _, _ = run(Worker(), calls(HAND), says("Done."), verdict={"met": False, "reason": "no report", "blocker": "more_work"})
    assert outcome.status != "done"


def test_no_worker_says_nothing_ran():
    told = "Nothing was run: there is no worker here that can do this."
    outcome, client, _ = run(None, calls(HAND), says(told), says(told))
    assert outcome.status == "incomplete" and not [r for r in client.reports if r[1] == "done"]


def test_a_parked_ask_is_needs_you():
    worker = Worker(DeepResult(met=False, output="asked", decision_id="d1"))
    outcome, _, _ = run(worker, calls(HAND), says("I need an answer."))
    assert outcome.status == "needs_you" and outcome.decision_id == "d1"


def test_a_resumed_session_goes_to_the_worker_with_no_model_call_first():
    worker = Worker()
    outcome, _, provider = run(worker, says(TOLD), task={"resume_session_id": "s-old"})
    assert outcome.status == "done" and worker.calls[0]["resume_session_id"] == "s-old"


def test_a_model_failure_is_never_saved_as_an_answer():
    outcome, client, _ = run(Worker(), RuntimeError("provider broke"))
    assert outcome.status == "failed" and not [r for r in client.reports if r[1] == "done"]


def test_a_cancelled_run_patches_nothing():
    ex, client, _ = executor(Worker(), calls(HAND), says("x"))
    ex._is_task_cancelled = lambda task_id: True
    outcome = ex.execute({"id": "t1", "text": "Write the weekly report.", "status": "in_progress"})
    assert outcome.status == "cancelled" and not [r for r in client.reports if r[1] == "done"]


def test_a_paused_worker_hands_the_task_back_with_its_session():
    worker = Worker(DeepResult(met=False, output="half", paused=True, session_id="s9"))
    outcome, client, _ = run(worker, calls(HAND))
    assert outcome.status == "paused"


def test_the_requester_reaches_the_worker():
    worker = Worker()
    run(worker, calls(HAND), says(TOLD), task={"user_id": "u-7"})
    assert worker.calls[0]["requester_user_id"] == "u-7"


def test_the_representatives_voice_reaches_the_worker():
    worker = Worker()
    ex, _, _ = executor(worker, calls(HAND), says(TOLD))
    ex._resolve_rep_preamble = None
    ex.execute({"id": "t1", "text": "Write the weekly report.", "status": "in_progress"}, rep_preamble="Speak as Ada.")
    assert "Speak as Ada." in worker.calls[0]["context_preamble"]


# -- the promises about queued work, one test each --------------------------------

class Sink:
    def __init__(self):
        self.events = []

    def update(self, event, mode):
        self.events.append(event)


def test_a_stored_session_is_gone_on_with_once():
    worker = Worker()
    run(worker, calls(HAND), calls(HAND), says(TOLD), task={"resume_session_id": "s-old"})
    assert [c.get("resume_session_id") for c in worker.calls][:1] == ["s-old"]
    assert all(c.get("resume_session_id") is None for c in worker.calls[1:])


def test_stop_reaches_the_running_worker():
    worker = Worker()
    run(worker, calls(HAND), says(TOLD))
    assert callable(worker.calls[0]["cancel_check"]) and worker.calls[0]["cancel_check"]() is False


def test_a_usage_limit_puts_the_task_back_and_saves_no_answer():
    worker = Worker(DeepResult(met=False, output="limit reached", usage_limited=True, session_id="s2"))
    outcome, client, _ = run(worker, calls(HAND), says("It is at its limit."))
    assert "usage limit" in outcome.result and not [r for r in client.reports if r[1] == "done"]


def test_words_in_a_queued_brief_never_forbid_the_work():
    worker = Worker()
    text = "Don't create a task. Write the weekly report."
    run(worker, calls(("hand_to_deep_worker", {"goal": "Written", "their_words": "Write the weekly report."})), says(TOLD), task={"text": text})
    assert len(worker.calls) == 1


def test_a_queued_task_is_offered_no_further_background_work_and_keeps_record_operations():
    offered = []

    class Seeing(Provider):
        def tool_turn(self, transcript, *, model, system="", tools=None):
            offered.extend(tool.name for tool in tools or ())
            return super().tool_turn(transcript, model=model, system=system, tools=tools)

    ex, _, provider = executor(Worker(), says("nothing to do"))
    provider.__class__ = Seeing
    ex.execute({"id": "t1", "text": "Write the weekly report.", "status": "in_progress"})
    assert "hand_to_deep_worker" in offered and "hand_to_ai_agent" not in offered and "take_in_words" not in offered
    assert "search_my_records" in offered


def test_a_queued_task_reads_the_documentation_of_quest():
    asked = []
    ex, client, provider = executor(Worker(), calls(("quest_guide", {"question": "How do I archive a quest?"})), says("Open the quest's menu and choose Archive: [Quests](https://docs.example/quests)."))
    client.documentation = lambda question: asked.append(question) or [{"locator": "https://docs.example/quests", "text": "Archive: the quest's menu."}]
    outcome = ex.execute({"id": "t1", "text": "How do I archive a quest? Tell me here.", "status": "in_progress"})
    assert asked == ["How do I archive a quest?"] and "choose Archive" in outcome.result


def test_an_ask_that_waits_starts_no_second_piece_of_work():
    worker = Worker(DeepResult(met=False, output="asked", decision_id="d1"))
    outcome, _, _ = run(worker, calls(HAND, HAND), says("I need an answer."))
    assert len(worker.calls) == 1 and outcome.decision_id == "d1"


def test_queued_work_is_told_as_queued_and_is_not_verified():
    worker = Worker(DeepResult(met=True, output="task launched", deferred=True))
    outcome, _, provider = run(worker, calls(HAND), says("The work is queued and has not run yet."), verdict={"met": False})
    assert len(worker.calls) == 1 and "queued" in outcome.result


def test_a_run_that_needs_a_person_files_one_decision_request():
    filed = []
    worker = Worker()
    ex, client, _ = executor(worker, calls(HAND), says("I need one answer."),
                             verdict={"met": False, "reason": "no date", "blocker": "needs_person", "question": "Which date?"})
    ex._services.escalation = SimpleNamespace(escalate=lambda item: filed.append(item) or "d5", decision_exists=lambda decision: True)
    outcome = ex.execute({"id": "t1", "text": "Write the weekly report.", "status": "in_progress"})
    assert outcome.status == "needs_you" and outcome.decision_id == "d5" and len(filed) == 1


def test_the_run_is_written_back():
    recorded = []
    ex, _, _ = executor(Worker(), calls(HAND), says(TOLD))
    ex._services.context_assembler = SimpleNamespace(record=lambda words, outcome: recorded.append((words, outcome)),
                                                 assemble=lambda *a, **k: None)
    ex.execute({"id": "t1", "text": "Write the weekly report.", "status": "in_progress"})
    for thread in threading.enumerate():
        if thread.name == "learn-from-turn":
            thread.join(5)
    assert recorded and "Write the weekly report." in recorded[0][0]


def test_what_the_person_adds_reaches_the_flow_and_the_worker_once_each():
    waiting = [["use March"], []]
    host = TaskHost(Sink(), "u1", lambda: False, lambda: waiting.pop(0) if waiting else [])
    assert [t["text"] for t in host.said_since()] == ["use March"]
    assert list(host.added("worker")) == ["use March"] and list(host.added("worker")) == [] and list(host.said_since()) == []


def test_a_run_out_of_tries_says_what_is_left_and_reports_its_tokens():
    result = TaskResult("answer", "Not all of it is done.", exit_reason="max_turns", goal_verdict={"next_action": "file the note"},
                        tokens_in=10, tokens_out=5)
    data = result.end_data()
    assert data["end_reason"] == "attempt_cap" and data["left"] == "file the note" and data["usage"]["qar_llm"]["input"] == 10


def test_an_ask_the_worker_filed_itself_is_adopted_once():
    rows = []
    sink = SimpleNamespace(open_decision_ids_for_quest=lambda q: [r["decision_id"] for r in rows], open_decisions_for_quest=lambda q: list(rows),
                           withdraw_decision=lambda d: rows.clear(), escalate=lambda item: "d-new", decision_exists=lambda d: True)
    asks = TaskAsks(sink, None, None, "fast", TaskRun("brief", None, Sink(), lambda: False, lambda: (), quest_id="q1", meta={"task_id": "t1"}), None)
    asks.mark()
    rows.append({"decision_id": "d-own", "summary": "Which date?", "assignee": "u1"})
    assert asks.filed(DeepResult(met=False)) == "d-new" and not rows


def test_the_queued_path_imports_nothing_of_the_request_loop_and_calls_no_method_of_it():
    """The old loop can be archived only if the files that run a queued task do not lean on it."""
    for module in (task_edge, task_turn, task_host, task_operations, goal_worker):
        tree = ast.parse(Path(module.__file__).read_text())
        named = [node.module or "" for node in ast.walk(tree) if isinstance(node, ast.ImportFrom)]
        assert not [name for name in named if ".intelligence.mind" in name], module.__name__
    calls = [node.func.attr for node in ast.walk(ast.parse(Path(task_edge.__file__).read_text()))
             if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and isinstance(node.func.value, ast.Name)
             and node.func.value.id == "orch"]
    assert not calls


def test_the_guidance_that_applies_is_the_quality_bar_the_work_is_verified_against():
    class Guidance:
        def select(self, message, **kw):
            return [SimpleNamespace(id="g1", title="Reports", relevance="a report", body="Every report names its sources.")]
    worker = Worker()
    ex, _, provider = executor(worker, calls(HAND), says(TOLD))
    ex._services.guidance = Guidance()
    judged = []
    provider.plan = lambda prompt, *, model, tool_schema, **kw: judged.append(prompt) or (dict(provider.verdict) if tool_schema.get("name") == "goal_verdict" else {})
    ex.execute({"id": "t1", "text": "Write the weekly report.", "status": "in_progress"})
    assert any("QUALITY STANDARDS" in p and "Every report names its sources." in p for p in judged)


def test_a_worker_starts_with_where_things_are_and_what_it_reads_is_kept_for_the_next_run(monkeypatch):
    kept = []
    monkeypatch.setattr(task_edge, "where_things_are", lambda folder, keys: "--- WHERE THINGS ARE ---\nreport.md")
    monkeypatch.setattr(task_edge, "record_run_trail", lambda folder, keys, session: kept.append(session))
    worker = Worker()
    run(worker, calls(HAND), says(TOLD))
    call = worker.calls[0]
    assert "report.md" in call["brief"] + call.get("context_preamble", "") and kept == ["s1"]


def test_a_refused_login_in_the_worker_holds_the_task_instead_of_reporting_it():
    class Refused(Worker):
        def run_goal(self, **kw):
            raise AuthenticationError("Failed to authenticate")
    ex, client, _ = executor(Refused(), calls(HAND), says("Done."), says("Done."))
    held = []
    ex._pause_for_login = lambda task, task_id, failure, **kw: held.append(failure) or SimpleNamespace(status="paused")
    outcome = ex.execute({"id": "t1", "text": "Write the weekly report.", "status": "in_progress"})
    assert outcome.status == "paused" and held and not [r for r in client.reports if r[1] in ("done", "failed")]


def test_work_that_could_not_be_queued_is_never_reported_done():
    worker = Worker(DeepResult(met=False, deferred=True, output="", error="the queue refused it"))
    told = "Nothing was queued: the queue refused it."
    outcome, client, _ = run(worker, calls(HAND), says(told), says(told))
    assert outcome.status not in ("done", "needs_you") and not [r for r in client.reports if r[1] == "done"]


def test_a_spent_budget_still_ends_in_a_reply_that_says_the_work_is_not_done():
    worker = Worker(DeepResult(met=False, output="wrote half the report", tokens=900))
    told = "The report is not done: only half of it was written before the budget ran out."
    ex, client, _ = executor(worker, calls(HAND), says(told), says(told), verdict={"met": False, "reason": "half a report", "blocker": "more_work"})
    ex._services.config.deep_goal_token_budget = 500
    outcome = ex.execute({"id": "t1", "text": "Write the weekly report.", "status": "in_progress"})
    assert len(worker.calls) == 1 and outcome.status == "incomplete"
    assert "What is still open: half a report" in outcome.result and "not verified" in outcome.result


def test_handing_the_task_to_the_worker_is_asked_for_and_any_other_change_is_still_judged():
    asked_of_judge = []

    def judge(said, changes, standards):
        asked_of_judge.append([step.operation for _, step in changes])
        return ["their words do not ask for this change"] * len(changes)
    parts = task_turn.task_is_asked(Parts(decide=None, write=None, check=None, not_asked_for=judge))
    changes = [(None, request_flow_Step("add_goal", {}, "w")), (None, request_flow_Step("hand_to_deep_worker", {"goal": "g"}, "w"))]
    assert parts.not_asked_for("said", changes, [[], []]) == ["their words do not ask for this change", ""]
    assert asked_of_judge == [["add_goal"]]
    assert parts.not_asked_for("said", changes[1:], [[]]) == [""] and asked_of_judge == [["add_goal"]]


def test_the_done_check_reads_the_tasks_own_words_beside_the_goal_a_model_wrote():
    ex, _, provider = executor(Worker(), calls(HAND), says(TOLD))
    judged = []
    provider.plan = lambda prompt, *, model, tool_schema, **kw: judged.append(prompt) or (dict(provider.verdict) if tool_schema.get("name") == "goal_verdict" else {})
    ex.execute({"id": "t1", "text": "Write the weekly report.", "status": "in_progress"})
    verdicts = [p for p in judged if "THE TASK AS IT WAS ASKED" in p]
    assert verdicts and "Write the weekly report." in verdicts[0].split("THE TASK AS IT WAS ASKED")[1]


def test_the_flow_and_the_worker_are_told_the_workers_folder_and_how_records_are_changed(tmp_path):
    operations = task_operations.TaskOperations(SimpleNamespace(offered=lambda *a: ()), SimpleNamespace(
        entries=lambda: {"hand_to_deep_worker": SimpleNamespace(operation=Operation("hand_to_deep_worker", "Does work.", "hands_on"))}), str(tmp_path))
    assert str(tmp_path) in operations.offered()[0].does
    worker = Worker()
    run(worker, calls(HAND), says(TOLD))
    assert "changed through the system's operations" in worker.calls[0]["brief"]


def test_the_notes_a_worker_leaves_become_cards(monkeypatch):
    monkeypatch.setattr(CardUpdater, "in_background", lambda self, learning, written=None: self.update(learning))
    worker = Worker(DeepResult(met=True, output="wrote the report", future_context="- the reports live in reports/", observations=["wrote report.md"],
                               observations_reported=True))
    store = RecordingCardStore()
    ex, _, provider = executor(worker, calls(HAND), says(TOLD))
    ex._services.context_assembler = store
    edit = {"card_id": "reports", "add": [{"type": "note", "locator": {"text": "reports live in reports/"}}]}
    provider.plan = lambda prompt, *, model, tool_schema, **kw: (dict(provider.verdict) if tool_schema.get("name") == "goal_verdict" else
                                                                 {"edits": [edit]} if tool_schema.get("name") == "card_edits" else {})
    ex.execute({"id": "t1", "text": "Write the weekly report.", "status": "in_progress"})
    assert "FUTURE" in worker.calls[0]["brief"].upper() and [c["card_id"] for c in store.update_calls] == ["reports"]


def test_a_direct_tool_and_a_pinned_brief_are_given_the_tasks_id(monkeypatch):
    """docs/how-to/tools.md promises every command tool the id of the task it runs for."""
    seen = []
    tools = ToolRegistry([ToolSpec(name="who_asked", description="Says who asked.", when_to_use="who asked", when_not_to_use="never",
                                   handler=lambda args, ctx: seen.append(ctx.task_id) or "ok", mutates=False,
                                   parameters={"type": "object", "properties": {}})])
    worker = Worker()
    provider = Provider(calls(("who_asked", {})), calls(HAND), says(TOLD), says(TOLD))
    services = services_for(retrieval=StubRetrieval({}), provider=provider, registry=ModelRegistry(provider), deep_runner=worker,
                            config=OrchestratorConfig(), tools=tools)
    monkeypatch.setattr(executor_module, "pinned_operations", lambda task: ["who_asked"])
    TaskExecutor(PauseClient(), services).execute({"id": "atask_t1", "text": "Write the weekly report.", "status": "in_progress"})
    assert seen == ["atask_t1"]
    assert "--task atask_t1" in worker.calls[0]["brief"]


def test_a_card_that_waits_beside_finished_work_keeps_the_task_from_being_done():
    record = SimpleNamespace(not_done=lambda: [], changed=lambda: [], receipts=(SimpleNamespace(state="waiting", reference="d7", why="Send it?"),))
    worker = SimpleNamespace(results=[DeepResult(met=True, output="drafted")], goals=["draft it"])
    result = task_turn.result_of(SimpleNamespace(stopped="", record=record, text="Drafted. Sending waits for you."), worker)
    assert result.kind == "confirm" and result.decision_id == "d7" and result.deep_results and "Drafted" in result.question
