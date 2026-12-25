"""Fakes the run tests share."""
from __future__ import annotations

from typing import Dict, List
from hubofhubs.api import DeepResult


ANALYSIS = {"action": "deep", "goal": "Answer from every entry", "rationale": "deep",
            "deep_subtasks": [{"goal": "Answer from every entry", "brief": "analyse the log"}],
            "work_shape": "analysis", "done_evidence": ["covers all 344 entries", "method stated"]}


LOOKUP = {"action": "answer", "rationale": "a count", "work_shape": "lookup", "done_evidence": ["ignored"]}


class Provider:
    """Replays planner decisions, verdicts and pre-flight verdicts, told apart by tool schema name; records every call."""

    def __init__(self, plans, verdicts=(), preflights=()):
        self.plans, self.verdicts, self.preflights = list(plans), list(verdicts), list(preflights)
        self.calls: List[str] = []
        self.prompts: Dict[str, List[str]] = {}

    def plan(self, prompt, *, model, tool_schema):  # noqa: ARG002
        name = tool_schema.get("name")
        self.calls.append(name)
        self.prompts.setdefault(name, []).append(prompt)
        if name == "decide":
            return self.plans.pop(0) if self.plans else {"action": "answer", "rationale": "done"}
        if name == "goal_verdict":
            return self.verdicts.pop(0) if self.verdicts else {"met": True}
        if name == "plan_sufficiency":
            return self.preflights.pop(0) if self.preflights else {"sufficient": True}
        return {"signal": "proceed", "reason": ""}

    def answer(self, messages, *, model, system=None):  # noqa: ARG002
        return "ANSWER"

    def list_models(self):
        return ["claude-opus-4-8", "claude-sonnet-4-6", "claude-haiku-4-5"]


class Runner:
    """A deep runner that returns scripted results and keeps every brief it was handed."""

    def __init__(self, results):
        self.results, self.briefs = list(results), []

    def run_goal(self, *, goal, brief, model=None, max_turns=None, context_preamble=None):  # noqa: ARG002
        self.briefs.append(brief)
        return self.results.pop(0) if self.results else DeepResult(met=True, output="done")
