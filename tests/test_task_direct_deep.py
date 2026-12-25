"""A queued task's first run can go straight to a deep run, with no planner call.

``task_direct_deep`` (env ``QAR_TASK_DIRECT_DEEP``) makes the task executor pass the task's own
text as ``deep_goal``. The planner call is the largest prompt of a background run, so skipping it is
the saving; the deep worker reads what it needs and the goal check still judges the result.
Offline: a recording provider and a stub deep runner.
"""
from __future__ import annotations

from types import SimpleNamespace
from typing import Any, Dict, List, Optional

from hubofhubs.api import DeepResult
from hubofhubs.api import Mode
from hubofhubs.api import ModelRegistry
from quest_ai_runner.body.configuration.orchestrator_types import OrchestratorConfig

from .conftest import StubRetrieval


class RecordingProvider:
    def __init__(self):
        self.schemas: List[Optional[str]] = []

    def plan(self, prompt: str, *, model: str, tool_schema: Dict[str, Any], **kw) -> Dict[str, Any]:
        self.schemas.append(tool_schema.get("name"))
        if tool_schema.get("name") == "goal_verdict":
            return {"met": True}
        return {"action": "deep", "goal": "Do the work", "rationale": "deep", "user_intent": "act",
                "deep_subtasks": [{"goal": "Do the work", "brief": "do it"}]}

    def answer(self, messages, *, model, system=None, **kw) -> str:
        return "ANSWER"

    def list_models(self) -> List[str]:
        return ["claude-opus-4-8", "claude-sonnet-4-6", "claude-haiku-4-5"]


class Runner:
    def run_goal(self, **kw) -> DeepResult:
        return DeepResult(met=True, output="done")


def test_the_setting_defaults_to_off():
    assert OrchestratorConfig().task_direct_deep is False


# -- a long caller goal is condensed into a done-standard, with no planner call ------------------

class CondensingProvider(RecordingProvider):
    def __init__(self, condensed: str):
        super().__init__()
        self.condensed = condensed
        self.answers = 0

    def answer(self, messages, *, model, system=None, **kw) -> str:
        self.answers += 1
        return self.condensed


class GoalRunner(Runner):
    def __init__(self):
        self.goals: List[str] = []

    def run_goal(self, **kw) -> DeepResult:
        self.goals.append(kw.get("goal") or "")
        return DeepResult(met=True, output="done")
