"""Fakes the run tests share."""


from typing import Any, Dict, List, Optional
from hubofhubs.api import DeepResult


class ScriptedProvider:
    """plan() replays PLANNER decisions and VERIFIER verdicts, told apart by tool schema name."""

    def __init__(self, plans: List[Dict[str, Any]], verdicts: List[Dict[str, Any]]):
        self._plans = list(plans)
        self._verdicts = list(verdicts)
        self.verify_calls = 0

    def plan(self, prompt: str, *, model: str, tool_schema: Dict[str, Any]) -> Dict[str, Any]:
        if tool_schema.get("name") == "goal_verdict":
            self.verify_calls += 1
            if self._verdicts:
                return self._verdicts.pop(0)
            return {"met": True}
        if self._plans:
            return self._plans.pop(0)
        return {"action": "answer", "rationale": "fallback", "model_tier": "sonnet"}

    def answer(self, messages, *, model, system=None) -> str:
        return "ANSWER"

    def list_models(self) -> List[str]:
        return ["claude-opus-4-8", "claude-sonnet-4-6", "claude-haiku-4-5"]


class RecordingRunner:
    """A DeepRunner that records every run_goal call and returns scripted results per call."""

    def __init__(self, results: Optional[List[DeepResult]] = None):
        self._results = list(results or [])
        self.calls: List[Dict[str, Any]] = []

    def run_goal(self, *, goal: str, brief: str, model: Optional[str] = None,
                 max_turns: Optional[int] = None,
                 context_preamble: Optional[str] = None) -> DeepResult:
        self.calls.append({"goal": goal, "brief": brief, "model": model,
                           "context_preamble": context_preamble})
        if self._results:
            return self._results.pop(0)
        return DeepResult(met=True, output="done")
