"""A per-task model REQUEST names a model, and the deep worker must run that model.

The live failure: a quest pinned ``fable`` (its ``autopilot.model``), every deep task ran on the
deployment's balanced model instead, and the runner logged the substitution as though it were the
request being honoured ("pinned to 'sonnet' (explicit per-task model request)"). Nothing said the
name had been thrown away.

The cause was an impedance mismatch, not a typo. One field carries EITHER a tier name ("best") OR a
concrete model id ("fable"), and it was resolved as if it were always a tier: ``resolve_tier``
understands the four tiers plus the legacy haiku/sonnet/opus aliases and silently rewrites anything
else to "balanced". The deep ladder then pinned that rewritten value, so the configured
``deep_model_ladder`` was never consulted either.

Pinned here: a model id survives verbatim to the worker, a tier name still resolves through the
registry exactly as before, and the silent substitution now says so in the log.

Fully offline.
"""
from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional

from hubofhubs.api import DeepResult
from hubofhubs.api import ModelRegistry
from quest_ai_runner.body.configuration.orchestrator_types import OrchestratorConfig

from .conftest import StubRetrieval
from .scripted_runs_support import ScriptedProvider

PLAN = {"action": "deep", "goal": "Do the work",
        "deep_subtasks": [{"goal": "Write the brief", "brief": "write it"}],
        "rationale": "deep"}


class RecordingRunner:
    def __init__(self, results: Optional[List[DeepResult]] = None):
        self._results = list(results or [])
        self.calls: List[Dict[str, Any]] = []

    def run_goal(self, *, goal: str, brief: str, model: Optional[str] = None,
                 max_turns: Optional[int] = None, context_preamble: Optional[str] = None,
                 resume_session_id: Optional[str] = None) -> DeepResult:
        self.calls.append({"model": model})
        if self._results:
            return self._results.pop(0)
        return DeepResult(met=True, output="done")


# --- what the registry does, and now admits to doing --------------------------------------------

def test_is_tier_name_separates_a_tier_from_a_model_id():
    assert ModelRegistry.is_tier_name("best") is True
    assert ModelRegistry.is_tier_name("balanced") is True
    # The legacy provider-specific aliases are TIER names: "opus" means "the quality tier here".
    assert ModelRegistry.is_tier_name("opus") is True
    assert ModelRegistry.is_tier_name("SONNET") is True
    # These are model ids. Resolving them as tiers is what silently substituted a different model.
    assert ModelRegistry.is_tier_name("fable") is False
    assert ModelRegistry.is_tier_name("claude-opus-4-8") is False
    assert ModelRegistry.is_tier_name(None) is False
    assert ModelRegistry.is_tier_name("  ") is False


def test_resolving_a_model_id_as_a_tier_now_warns_once(caplog):
    reg = ModelRegistry(ScriptedProvider(plans=[], verdicts=[]))
    with caplog.at_level(logging.WARNING, logger="hubofhubs.model_registry"):
        first = reg.resolve_tier("fable")
        reg.resolve_tier("fable")
        reg.resolve_tier("fable")

    assert first == reg.resolve_tier("balanced"), "the substitution itself is unchanged"
    warnings = [r for r in caplog.records if "fable" in r.getMessage()]
    assert len(warnings) == 1, "named once, not on every call"
    assert "is not a known tier" in warnings[0].getMessage()


def test_a_real_tier_name_never_warns(caplog):
    reg = ModelRegistry(ScriptedProvider(plans=[], verdicts=[]))
    with caplog.at_level(logging.WARNING, logger="hubofhubs.model_registry"):
        for tier in ("fast", "balanced", "quality", "best", "haiku", "sonnet", "opus", None):
            reg.resolve_tier(tier)

    assert not caplog.records


# --- what the deep worker is actually launched with ---------------------------------------------


# --- a model the person names in their own message --------------------------------------------

def _typed(request, **extra):
    return {**PLAN, "deep_model_request": request, **extra}
