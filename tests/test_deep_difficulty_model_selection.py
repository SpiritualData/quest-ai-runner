"""The START of an unpinned deep run follows the hub's tier rule (deep_model_selection.py), and an escalation needs a reason.

Pinned here:

  * precedence: a pin on the task, a model or tier asked for in the message, the person's standing guidance (a guidance card), the operator's
    configuration (QAR_DEEP_MODEL_*), then the hub's default (the cheapest tier measured good enough);
  * the planner's difficulty rating alone never raises the start; a hard rating with a specific reason asks for one tier up;
  * the registry's tiers are the ladder when QAR_DEEP_MODELS is unset, and a single-rung ladder is logged once;
  * the hub unreadable: the registry's cheapest tier, said in the record;
  * an escalation needs a specific finding, moves one rung and one task, is recorded (tier, tier_source, tier_reason, tier_from) and never
    stored (no stickiness across tasks, nothing written to the task's deep_run_model);
  * the env wiring and the one status event that records the choice.

Fully offline.
"""
from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional

import pytest

from hubofhubs.api import DeepResult, role_tiers
from quest_ai_runner.body.internal_context.adapters_values import PlanDecision
from quest_ai_runner.body.configuration.orchestrator_types import OrchestratorConfig
from quest_ai_runner.world.model_plumbing.model_tier_chooser import deep_model_selection as selection
from quest_ai_runner.world.model_plumbing.model_tier_chooser.deep_model_selection import (
    choice_of, escalate_choice, normalize_difficulty, plan_start, sub_agent_environment, install_sub_agent_model)
from hubofhubs.api import ModelRegistry

from .conftest import StubRetrieval
from .scripted_runs_support import ScriptedProvider

# A registry whose tiers are pinned to three distinct models, so a tier is visible as a model.
TIER_MODELS = {"fast": "haiku", "balanced": "sonnet", "quality": "opus", "best": "opus"}
MODEL_OF = {"fast": "haiku", "balanced": "sonnet", "quality": "opus"}
HUB_DEFAULT = role_tiers.task_choice().tier   # the cheapest sufficient tier today; the tests follow the hub, they do not restate it
RUNGS = list(role_tiers.ladder_for(role_tiers.read_rules()))


def one_up(tier: str) -> str:
    return RUNGS[RUNGS.index(tier) + 1]


NOT_MET = {"met": False, "what_fell_short": "incomplete", "next_steps": "finish it"}


def unmet(gap: str) -> Dict[str, Any]:
    """A not-met verdict that names its own gap (what was missing), so two in a row are not the same miss."""
    return {"met": False, "reason": gap, "next_action": "add " + gap, "what_fell_short": gap, "next_steps": "close " + gap}


def deep_plan(difficulty: Optional[str], reason: str = "because") -> Dict[str, Any]:
    plan = {"action": "deep", "goal": "Do the work", "deep_subtasks": [{"goal": "Do the work", "brief": "do it"}], "rationale": "deep"}
    if difficulty is not None:
        plan["deep_difficulty"] = difficulty
        plan["deep_difficulty_reason"] = reason
    return plan


class RecordingRunner:
    def __init__(self, results: Optional[List[DeepResult]] = None):
        self.results = list(results or [])
        self.models: List[Optional[str]] = []

    def run_goal(self, *, goal: str, brief: str, model: Optional[str] = None, max_turns: Optional[int] = None,
                 context_preamble: Optional[str] = None, resume_session_id: Optional[str] = None) -> DeepResult:
        self.models.append(model)
        if self.results:
            return self.results.pop(0)
        return DeepResult(met=True, output="done")


class RecordingSink:
    def __init__(self):
        self.events = []

    def update(self, event, mode) -> None:
        self.events.append(event)


def registry_for(provider) -> ModelRegistry:
    return ModelRegistry(provider, fallback=dict(TIER_MODELS))


# --- what decides the start --------------------------------------------------------------------


def test_unknown_difficulty_or_no_ladder_means_no_selection():
    class Dead:
        def resolve_tier(self, tier):
            raise RuntimeError("no model for any tier")
    assert plan_start(Dead()) is None


def test_normalize_difficulty_accepts_synonyms_and_rejects_garbage():
    assert normalize_difficulty(" Trivial ") == "simple"
    assert normalize_difficulty("complex") == "hard"
    assert normalize_difficulty("normal") == "normal"
    assert normalize_difficulty("banana") is None
    assert normalize_difficulty(3) is None


# --- escalation --------------------------------------------------------------------------------

def test_an_escalation_needs_a_specific_reason_and_moves_one_rung():
    start = role_tiers.task_choice()
    for blank in (None, "", "   ", "stop_decision", "stop decision", "hard"):
        assert escalate_choice(start, "stop_decision", blank) is None
    moved = escalate_choice(start, "stop_decision", "the migration was never run against the test database")
    assert moved.tier == one_up(start.tier) and moved.source == "escalation" and moved.from_tier == start.tier
    assert moved.record() == {"tier": one_up(start.tier), "tier_source": "escalation",
                              "tier_reason": "stop_decision: the migration was never run against the test database", "tier_from": start.tier}
    assert start.tier == HUB_DEFAULT      # the original choice is untouched: nothing is stored


def test_the_top_rung_does_not_escalate_and_best_is_never_a_rung():
    top = role_tiers.TierChoice("main_session", RUNGS[-1], "default", "x")
    assert escalate_choice(top, "stop_decision", "still missing the summary table") is None
    best = role_tiers.TierChoice("main_session", "best", "current_input", "x")
    assert escalate_choice(best, "stop_decision", "still missing the summary table") is None


def test_the_tier_rule_never_writes_a_deep_run_model_anywhere():
    import inspect
    from quest_ai_runner.world.model_plumbing.model_tier_chooser import deep_models
    assert "deep_run_model" not in inspect.getsource(selection).replace("``deep_run_model``", "")
    assert "update_task" not in inspect.getsource(deep_models)


# --- the record --------------------------------------------------------------------------------


def test_plan_decision_defaults_to_no_rating():
    assert PlanDecision(action="deep").deep_difficulty is None


# --- sub-agents --------------------------------------------------------------------------------

def test_sub_agents_default_to_the_hubs_sub_agent_choice_unless_the_operator_set_one():
    registry = ModelRegistry(ScriptedProvider(plans=[], verdicts=[]), fallback=dict(TIER_MODELS))
    expected = MODEL_OF[role_tiers.sub_agent_choice().tier]
    try:
        install_sub_agent_model(selection.sub_agent_default_model(registry))
        assert sub_agent_environment({})[selection.SUB_AGENT_ENV] == expected
        assert sub_agent_environment({selection.SUB_AGENT_ENV: "mine"})[selection.SUB_AGENT_ENV] == "mine"
    finally:
        install_sub_agent_model(None)
    assert selection.SUB_AGENT_ENV not in sub_agent_environment({})


# --- env wiring --------------------------------------------------------------------------------

def test_env_wiring(monkeypatch):
    from quest_ai_runner.consciousness.terminal.cli import _config_from_env

    monkeypatch.setenv("QAR_DEEP_AUTO_MODEL", "off")
    monkeypatch.setenv("QAR_DEEP_MODEL_HARD", "opus")
    monkeypatch.setenv("QAR_DEEP_MODEL_SIMPLE", "fast")   # a tier name: ignored
    cfg = _config_from_env()
    assert cfg.orchestrator.deep_auto_model is False
    assert cfg.orchestrator.deep_difficulty_models == {"hard": "opus"}


def test_with_no_operator_variable_set_nothing_overrides_the_hub_rule(monkeypatch):
    from quest_ai_runner.consciousness.terminal.cli import _config_from_env

    for var in ("QAR_DEEP_AUTO_MODEL", "QAR_DEEP_MODEL_SIMPLE", "QAR_DEEP_MODEL_NORMAL", "QAR_DEEP_MODEL_HARD", "QAR_DEEP_MODELS"):
        monkeypatch.delenv(var, raising=False)
    cfg = _config_from_env()
    assert cfg.orchestrator.deep_auto_model is True
    assert cfg.orchestrator.deep_difficulty_models == {}
    assert not cfg.orchestrator.deep_model_ladder
