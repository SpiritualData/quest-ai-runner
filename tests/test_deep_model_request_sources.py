"""What a person picks for a task's deep run reaches the run, from every source, as a START TIER or a PIN.

A tier (a task's ``model``, a conversation's or autopilot's tier, a per-run override's tier) is the person's requested start: it beats the standing guidance
and the default, it reaches the deep run, and an escalation may still move one rung from it. A specific model (``deep_run_model``, an autopilot Claude
model, a model named in the message) is a pin: it starts that model alone. The environment's default is standing guidance (below a card), and its allowed
list applies to both paths. Each test follows one task payload (the fields the backend stamps) to the run's resolved start.

Fully offline.
"""
from __future__ import annotations

import pytest

from hubofhubs.api import role_tiers
from quest_ai_runner.world.model_plumbing.model_tier_chooser.work_model import (
    DeepModelAsk, deep_model_ask, default_effective, rung_allowed, split_requested)

from .test_deep_difficulty_model_selection import HUB_DEFAULT, MODEL_OF, RUNGS, NOT_MET, RecordingRunner, deep_plan, registry_for, unmet
from .scripted_runs_support import ScriptedProvider


def effective_view(allowed=("haiku", "sonnet", "opus"), default="sonnet"):
    def entry(model):
        return {"provider": "anthropic", "model": model, "tier": "standard"}
    return {"default_model": entry(default), "allowed_models": [entry(m) for m in allowed], "excluded_tiers": [], "reported_models": None}


# --- the split of a task's fields -------------------------------------------------------------------------

@pytest.mark.parametrize("deep_run_model,model,expected", [
    (None, None, (None, None)),
    ("opus", None, ("opus", None)),                              # a family word in the deep field is a pin
    ("claude-opus-4-8", None, ("claude-opus-4-8", None)),        # so is a versioned id
    (None, "quality", (None, "quality")),                        # a tier in model is the start tier
    (None, "opus", (None, "quality")),                           # the legacy family words read as their tier in ``model``
    ("balanced", None, (None, "balanced")),                      # a tier word in the deep field is a tier too
    ("opus", "fast", ("opus", None)),                            # both: the pin is the more specific
    (None, "science", (None, None)),                             # not a deep tier: no request
    (None, "claude-opus-4-8", ("claude-opus-4-8", None)),        # a literal id in ``model`` is a pin
])
def test_split_requested(deep_run_model, model, expected):
    assert split_requested(deep_run_model, model) == expected


# --- each source: modal task, conversation, autopilot, per-run override (all arrive as task fields) ---------


def test_an_autopilot_claude_model_is_a_pin_and_its_tier_is_a_start_tier():
    # The autopilot's own create path is pinned in test_autopilot.py; this is the shared split it calls.
    assert split_requested("opus", None) == ("opus", None) and split_requested("balanced", None) == (None, "balanced")


# --- standing guidance: the environment's default sits below a card and above the operator -----------------


# --- the environment's allowed list applies to both paths ---------------------------------------------------


def test_rung_allowed_judges_a_rung_by_its_family():
    assert rung_allowed("claude-opus-4-8", ["opus"]) and not rung_allowed("claude-opus-4-8", ["haiku", "sonnet"])
    assert rung_allowed("sonnet", ["claude-sonnet-5-5"]) and rung_allowed("some-other-model", ["haiku"]) and rung_allowed("opus", None)


# --- through the run: the context meta reaches the deep run -------------------------------------------------


# --- no task kind is invented -----------------------------------------------------------------------------


def test_deep_model_ask_is_a_plain_value():
    ask = deep_model_ask(None, "balanced", default_effective(), configured=False)
    assert isinstance(ask, DeepModelAsk) and ask.hint == "balanced" and ask.meta()["deep_allowed_models"]
