"""Run on the request flow with fakes and print every module of the old request loop that got loaded, with what first asked for it.

Run as a module in a fresh interpreter (``test_mind_free``), so nothing another test imported counts."""
from __future__ import annotations

import importlib.abc
import json
import sys
import traceback

OLD = "quest_ai_runner.intelligence.mind"
asked_by = {}


class Watch(importlib.abc.MetaPathFinder):
    def find_spec(self, name, path=None, target=None):
        if name == OLD or name.startswith(OLD + "."):
            frames = [f for f in traceback.extract_stack()[:-1] if "quest_ai_runner" in f.filename or "/tests/" in f.filename]
            asked_by.setdefault(name, f"{frames[-1].filename.split('quest_ai_runner/')[-1]}:{frames[-1].lineno}" if frames else "?")
        return None


class Client:
    """A Quest client that records what the executor reports and answers nothing else."""

    def __init__(self):
        self.reports = []

    def __getattr__(self, name):
        return lambda *args, **kwargs: self.reports.append(name)


def chat_turn() -> str:
    from tests.test_chat_turn import Vendor, says, turn
    return "answered" if turn("what is due?", Vendor(says("Nothing is due."))) else "nothing"


def queued_task() -> str:
    from types import SimpleNamespace

    from hubofhubs.api import DeepResult, ModelRegistry

    from quest_ai_runner.consciousness.request_intake.executor import TaskExecutor
    from quest_ai_runner.body.configuration.config import RunnerConfig
    from quest_ai_runner.self.assembler.resolve import resolve
    from tests.conftest import StubRetrieval
    from tests.test_chat_turn import Vendor, calls, says

    class Provider(Vendor):
        def plan(self, prompt, *, model, tool_schema, **kwargs):
            return {"met": True} if tool_schema.get("name") == "goal_verdict" else {}

        def list_models(self):
            return ["claude-sonnet-4-6", "claude-haiku-4-5"]

    class Worker:
        def run_goal(self, *, goal, brief, **kwargs):
            return DeepResult(met=True, output="wrote the report")

    cfg = RunnerConfig().orchestrator
    provider = Provider(calls(("hand_to_deep_worker", {"goal": "The report is written", "their_words": "Write the report."})), says("The work \u201cThe report is written\u201d is done."))
    orch = SimpleNamespace(cfg=cfg, provider=provider, registry=ModelRegistry(provider), retrieval=StubRetrieval({}), deep_runner=Worker(), tools=None,
                           escalation=None, web=None, goal_iteration=resolve("run-applies-esoi")(), run=lambda **kwargs: None, cheap_decision=lambda prompt: "")
    return TaskExecutor(Client(), orch).execute({"id": "t1", "text": "Write the report.", "status": "in_progress"}).status


def terminal_turn() -> str:
    from quest_ai_runner.consciousness.request_intake.host_turn import HostTurn
    from tests.flow_host_support import Runner, brain_with, hand, says

    brain, _, _ = brain_with(hand("fix the gutter"), says("The work \u201cfix the gutter\u201d is done."), runner=Runner())
    return list(brain.stream(HostTurn("fix the gutter", conv_id="c1")))[-1].kind


if __name__ == "__main__":
    sys.meta_path.insert(0, Watch())
    import quest_ai_runner.api  # noqa: F401  importing the package is one of the runs

    ran = {"imported": "ok", "chat": chat_turn(), "task": queued_task(), "terminal": terminal_turn()}
    print(json.dumps({"ran": ran, "loaded": asked_by}))
