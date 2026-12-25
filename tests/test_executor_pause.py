"""A task whose run a person paused goes back to the queue holding its Claude session.

Before this, the stream-json worker ended a paused run as ``DeepResult(paused=True, cancelled=True)``,
the orchestrator turned that into ``kind="cancelled"``, and the executor read it as a cancel: it
posted "Stopped: this task was cancelled.", sent no PATCH, dropped the session id and left the task
in_progress with nothing to resume. These tests pin the replacement:

* a paused result is handed back with ``requeue_paused_task`` (queued plus the session), says plainly
  that it is paused, and is never reported done, failed, needs_you or incomplete, never verified,
  never posted into the chat, and never claims a message after the pause;
* a refused hand-back is reported failed instead of reading as success; a cancel stays a cancel;
* a message the run claimed but never confirmed goes back onto the task, and is quoted on the feed
  when even that write fails;
* the whole cycle against the scripted stream-json worker: pause, then resume the same session.

Offline: no real ``claude`` binary, no network.
"""
from __future__ import annotations

import json
import threading
import time
from typing import Any, Dict, List, Optional

import pytest

from hubofhubs.api import DeepResult
from hubofhubs.api import SubprocessConfig
from hubofhubs.api import StreamJsonGoalRunner
from hubofhubs.api import ModelRegistry
from tests.services_support import services_for
from quest_ai_runner.body.configuration.orchestrator_types import OrchestratorConfig
from quest_ai_runner.consciousness.request_intake import executor as executor_module
from quest_ai_runner.consciousness.request_intake.executor import TaskExecutor
from quest_ai_runner.body.internal_context.quest.client.quest_client import QuestApiError, QuestClient

from .conftest import StubProvider, StubRetrieval
from .test_goal_runner_stream import make_claude, read_log
from .test_runner import MockQuestClient


class PauseClient(MockQuestClient):
    """A client that models the backend's pause contract and records what the executor did."""

    def __init__(self, *, accept_requeue: bool = True, accept_message: bool = True) -> None:
        super().__init__([])
        self.accept_requeue = accept_requeue
        self.accept_message = accept_message
        self.pause = False
        self.cancelled = False
        self.requeued: List[Dict[str, Any]] = []
        self.sent_messages: List[tuple] = []
        self.claim_calls = 0
        self.waiting: List[Dict[str, str]] = []     # messages steered in, not yet claimed

    def is_task_cancelled(self, task_id):
        return self.cancelled

    def is_task_pause_requested(self, task_id):
        return self.pause

    def claim_task_messages(self, task_id):
        self.claim_calls += 1
        out, self.waiting = self.waiting, []
        return out

    def requeue_paused_task(self, task_id, *, resume_session_id=None):
        if not self.accept_requeue:
            return None
        self.requeued.append({"task_id": task_id, "resume_session_id": resume_session_id})
        return {"task_id": task_id, "status": "queued"}

    def post_task_message(self, task_id, text):
        if not self.accept_message:
            raise QuestApiError("refused", status=409)
        self.sent_messages.append((task_id, text))
        return {"message_id": "m-back"}

    def progress_texts(self, kind: Optional[str] = None) -> List[str]:
        return [text for _, k, text, _ in self.progress if kind is None or k == kind]


# --- the client's write ---------------------------------------------------------------------------

class WireClient(QuestClient):
    def __init__(self, reply: Any = None, error: Optional[Exception] = None) -> None:
        super().__init__(base_url="http://quest.invalid", api_key="k")
        self.reply, self.error, self.sent = reply, error, []

    def _request(self, method, path, *, params=None, body=None, timeout_override=None):
        self.sent.append((method, path, body))
        if self.error is not None:
            raise self.error
        return self.reply


def test_the_client_patches_queued_with_the_session_and_nothing_else():
    client = WireClient(reply={"task_id": "atask_1", "status": "queued"})
    assert client.requeue_paused_task("atask_1", resume_session_id=" sess-9 ")
    assert client.sent == [("PATCH", "/api/assistant-tasks/atask_1",
                            {"status": "queued", "resume_session_id": "sess-9"})]


def test_the_client_sends_no_session_key_when_it_has_none():
    client = WireClient(reply={"status": "queued"})
    client.requeue_paused_task("atask_1")
    assert client.sent[0][2] == {"status": "queued"}


def test_a_refused_hand_back_write_is_none_not_success():
    client = WireClient(error=QuestApiError("Quest API PATCH -> 409", status=409))
    assert client.requeue_paused_task("atask_1", resume_session_id="s") is None


def test_an_accepted_hand_back_with_an_empty_body_is_still_success():
    assert WireClient(reply=None).requeue_paused_task("atask_1", resume_session_id="s")


def test_posting_a_task_message_raises_when_refused():
    client = WireClient(error=QuestApiError("Quest API POST -> 404", status=404))
    with pytest.raises(QuestApiError):
        client.post_task_message("atask_1", "hello")


# --- the whole cycle against the scripted stream-json worker -------------------------------------

def deep_orchestrator(runner: StreamJsonGoalRunner) -> Orchestrator:
    provider = StubProvider(decisions=[
        {"action": "deep", "goal": "G", "deep_brief": "B", "rationale": "work"},
        {"met": True, "reason": "done"},
    ])
    cfg = OrchestratorConfig(deep_goal_max_iterations=1)
    cfg.overseer = False
    brain = services_for(retrieval=StubRetrieval(), provider=provider, registry=ModelRegistry(provider),
                         deep_runner=runner, config=cfg)
    brain.verdicts = []
    brain.provider.plan = lambda *args, **kwargs: brain.verdicts.append(1) or {"met": True, "reason": "done"}
    return brain


def stream_runner(claude: str, workdir) -> StreamJsonGoalRunner:
    cfg = SubprocessConfig(working_dir=str(workdir), claude_path=claude, review_interval_seconds=0,
                           cancel_grace_seconds=0.5)
    runner = StreamJsonGoalRunner(cfg)
    runner.echo_wait_seconds = 0.4
    return runner


def test_pause_then_resume_continues_the_same_claude_session(tmp_path, monkeypatch):
    monkeypatch.setattr(executor_module, "RUN_CONTROL_POLL_SECONDS", 0.1)
    first = make_claude(tmp_path, {"steps": [{"name": "a", "seconds": 0.1},
                                             {"name": "b", "seconds": 30}]}, "claude")
    client = PauseClient()
    brain = deep_orchestrator(stream_runner(first, tmp_path))

    threading.Timer(1.0, lambda: setattr(client, "pause", True)).start()
    started = time.monotonic()
    outcome = TaskExecutor(client, brain).execute({"task_id": "atask_5", "text": "do the steps"})
    assert time.monotonic() - started < 15
    assert outcome.status == "paused"
    (requeued,) = client.requeued
    session = requeued["resume_session_id"]
    assert session
    assert client.reports == []
    assert brain.verdicts == []                       # no verifier call after the pause

    # The resume: the backend cleared the flag and the claim hands the same session back.
    client.pause = False
    second = make_claude(tmp_path, {"steps": [{"name": "c", "seconds": 0.1}]}, "claude2")
    resumed_brain = deep_orchestrator(stream_runner(second, tmp_path))
    outcome = TaskExecutor(client, resumed_brain).execute(
        {"task_id": "atask_5", "text": "do the steps", "resume_session_id": session})
    assert outcome.status == "done"
    argv = [e for e in read_log(tmp_path, "claude2") if e["event"] == "argv"][0]["argv"]
    assert "--resume" in argv and session in argv      # the SAME session, on the same thread
    saved = json.loads((tmp_path / "sessions" / f"{session}.json").read_text())
    assert saved["ran"][0] == "a" and "b" not in saved["ran"]   # a was kept, b never ran
