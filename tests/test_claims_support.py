"""The claims check also judges SUPPORT: facts and advice stated as certain with nothing behind them.

It rides the SAME goal verdict call as the completed-change honesty check (no extra call). A reply
the verifier flags ``claims_unsupported`` is rewritten ONCE to state its basis, hedge, or drop the
claim; the rewrite is bounded, never starts a deep run, and the check can be switched off.
"""
from __future__ import annotations

from typing import Any, Dict, List

from hubofhubs.api import ModelRegistry
from quest_ai_runner.body.configuration.orchestrator_types import OrchestratorConfig

from .conftest import StubRetrieval
from .test_guard import GuardProvider, SucceedingDeepRunner

UNSUPPORTED = {"met": False, "claims_unsupported": True,
               "reason": "states that 8 hours of sleep cures anxiety as certain, no source"}
ADVICE = "Sleeping eight hours will cure your anxiety, so go to bed early."
REWRITTEN = "Sleep is linked to anxiety in research, though I have no evidence it cures it for you."


class SupportProvider(GuardProvider):
    """GuardProvider that also recognizes the support rewrite steer."""

    def __init__(self, **kw):
        super().__init__(**kw)
        self.support_rewrites = 0

    def answer(self, messages, *, model, system=None) -> str:
        joined = "\n".join(m["content"] if isinstance(m["content"], str) else "" for m in messages)
        if "claims that nothing from this turn supports" in joined:
            self.support_rewrites += 1
            return REWRITTEN
        return super().answer(messages, model=model, system=system)


def test_support_rewrite_keeps_a_standard_fact_that_answers_the_question():
    from quest_ai_runner.self.integrity.prompts.auxiliary_prompts import SUPPORT_REWRITE_STEER
    steer = SUPPORT_REWRITE_STEER.format(reason="a conversion stated as certain", text="350 F is about 175 C.")
    assert "unit conversion" in steer and "never removed" in steer


BIO = ("Dana teaches gentle morning yoga and has a PhD from Oxford. Her classes start slowly and build over an hour. "
       "Everyone is welcome to join her, and no experience is needed.")
BIO_SHORT = "Dana teaches gentle morning yoga."
BIO_FIXED = ("Dana teaches gentle morning yoga. Her classes start slowly and build over an hour. "
             "Everyone is welcome to join her, and no experience is needed.")


class DraftProvider(SupportProvider):
    """A drafted bio, a support rewrite that shrinks it, and a keep-whole retry (never restores the flagged claim)."""

    def __init__(self, retry_text: str, **kw):
        super().__init__(**kw)
        self.retry_text = retry_text
        self.keep_whole_retries = 0

    def answer(self, messages, *, model, system=None) -> str:
        joined = "\n".join(m["content"] if isinstance(m["content"], str) else "" for m in messages)
        if "cut the requested text far shorter" in joined:
            self.keep_whole_retries += 1
            return self.retry_text
        if "claims that nothing from this turn supports" in joined:
            self.support_rewrites += 1
            return BIO_SHORT
        return super().answer(messages, model=model, system=system)
