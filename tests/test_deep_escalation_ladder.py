"""WS3: the deep-worker model ESCALATION LADDER must do something real, even on a deployment
whose primary/session model is not Claude (the deep worker is always Claude Code, so it can only
ever run Claude models -- see HANDS_FREE_QUEST_AI_DESIGN.md section 2, point 4).

Covers:
  * ``QAR_DEEP_MODELS`` env wiring builds an explicit ladder (cli.py's ``_config_from_env``),
    and is left unset (None) rather than defaulting to bare tier names that are never
    Claude-runnable.
  * ``Orchestrator._deep_models`` uses a configured ``deep_model_ladder`` as-is.
  * When no ladder is configured and the resolved ``fallback`` model is not Claude-runnable,
    ``_deep_models`` extends the ladder with any Claude-runnable id it can resolve from the
    "quality"/"best" tiers (e.g. an operator override like QAR_MODEL_BEST=claude-opus-4-8).
  * A WARNING is logged when the resolved (non-pinned) ladder still comes out length <= 1.

Offline, no network.
"""
import logging

from hubofhubs.api import ModelRegistry
from quest_ai_runner.body.configuration.orchestrator_types import OrchestratorConfig

from .conftest import StubProvider, StubRetrieval

ORCH_LOGGER = "quest-ai-runner.orchestrator"


# --- cli.py env wiring -------------------------------------------------------------------------

def test_qar_deep_models_env_builds_explicit_ladder(monkeypatch):
    from quest_ai_runner.consciousness.terminal.cli import _config_from_env

    monkeypatch.setenv("QAR_DEEP_MODELS", "claude-sonnet-4-6, claude-opus-4-8")
    cfg = _config_from_env()
    assert cfg.orchestrator.deep_model_ladder == ["claude-sonnet-4-6", "claude-opus-4-8"]


def test_qar_deep_models_unset_leaves_ladder_none(monkeypatch):
    from quest_ai_runner.consciousness.terminal.cli import _config_from_env

    monkeypatch.delenv("QAR_DEEP_MODELS", raising=False)
    cfg = _config_from_env()
    # Must NOT default to bare semantic tier names ("fast,balanced,quality,best") -- those are
    # never Claude-runnable and used to make the ladder silently inert. Left unset entirely so
    # Orchestrator._deep_models resolves a real one at run time.
    assert cfg.orchestrator.deep_model_ladder is None


# --- Orchestrator._deep_models ------------------------------------------------------------------
