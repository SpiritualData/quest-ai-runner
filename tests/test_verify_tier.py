"""The goal-verification JUDGE tier and its risk-managed fallback.

``_verify_goal`` is the run's risk gate: its verdict decides done vs needs_you/failed and whether a
reply's completion claims are honest. It now runs at ``OrchestratorConfig.verify_tier`` (default
"balanced", same as the planner; set "best" to spend the strong model on judgment), and if the strong-tier call fails or returns an
unusable verdict it retries ONCE at ``planner_tier`` (the previous judge) instead of silently
degrading to "no verification". The answer goal loop also verifies against the turn's DERIVED GOAL
CONDITION (the checkable done-standard from Step 1 / Fix 13), not just the plan's goal restatement.

Also covers the CLI env wiring for the overseer (the simulated-conscious judge) and the verify
tier, which previously could not be configured from the environment at all.

Offline, no network.
"""
from typing import Any, Dict, List

from quest_ai_runner.world.model_plumbing.model_tier_chooser.call_roles import tier_for_call
from hubofhubs.api import ModelRegistry
from quest_ai_runner.body.configuration.orchestrator_types import OrchestratorConfig

from .conftest import StubProvider, StubRetrieval


class _PlanRecordingProvider(StubProvider):
    """Records every model id passed to plan(); optionally raises for chosen models."""

    def __init__(self, decisions: List[Dict[str, Any]], raise_for_models: List[str] | None = None,
                 answer_replies: List[str] | None = None):
        super().__init__(decisions=decisions)
        self.plan_models: List[str] = []
        self.raise_for_models = list(raise_for_models or [])
        self._answer_replies = list(answer_replies or [])
        self.answer_models: List[str] = []

    def plan(self, prompt: str, *, model: str, tool_schema: Dict[str, Any]) -> Dict[str, Any]:
        self.plan_models.append(model)
        if model in self.raise_for_models:
            self.plan_calls += 1
            self.plan_prompts.append(prompt)
            raise RuntimeError(f"provider cannot serve {model}")
        return super().plan(prompt, model=model, tool_schema=tool_schema)

    def answer(self, messages, *, model, system=None) -> str:
        self.answer_models.append(model)
        if self._answer_replies:
            self.answer_calls += 1
            return self._answer_replies.pop(0)
        return super().answer(messages, model=model, system=system)


def test_env_wiring_for_overseer_and_verify_tier(monkeypatch):
    from quest_ai_runner.consciousness.terminal.cli import _config_from_env

    for var in ("QAR_OVERSEER", "QAR_OVERSEER_TIER", "QAR_OVERSEER_MAX_SIGNALS",
                "QAR_VERIFY_TIER"):
        monkeypatch.delenv(var, raising=False)
    cfg = _config_from_env()
    assert cfg.orchestrator.overseer is True           # library default: ON (the run's safety net)
    assert cfg.orchestrator.verify_tier == tier_for_call("verify-goal.verdict")  # library default: the hub table's tier for the call

    monkeypatch.setenv("QAR_OVERSEER", "true")
    monkeypatch.setenv("QAR_OVERSEER_TIER", "quality")
    monkeypatch.setenv("QAR_OVERSEER_MAX_SIGNALS", "5")
    monkeypatch.setenv("QAR_VERIFY_TIER", "balanced")
    cfg = _config_from_env()
    assert cfg.orchestrator.overseer is True
    assert cfg.orchestrator.overseer_tier == "quality"
    assert cfg.orchestrator.overseer_max_signals == 5
    assert cfg.orchestrator.verify_tier == "balanced"

    monkeypatch.setenv("QAR_OVERSEER", "off")
    monkeypatch.setenv("QAR_OVERSEER_MAX_SIGNALS", "not-a-number")
    cfg = _config_from_env()
    assert cfg.orchestrator.overseer is False
    assert cfg.orchestrator.overseer_max_signals == 3  # bad int ignored, default kept
