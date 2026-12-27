"""The claims check also judges SUPPORT: facts and advice stated as certain with nothing behind them.

A reply flagged ``claims_unsupported`` is rewritten once to state its basis, hedge, or drop the claim.
"""
from __future__ import annotations


def test_support_rewrite_keeps_a_standard_fact_that_answers_the_question():
    from quest_ai_runner.self.integrity.prompts.auxiliary_prompts import SUPPORT_REWRITE_STEER
    steer = SUPPORT_REWRITE_STEER.format(reason="a conversion stated as certain", text="350 F is about 175 C.")
    assert "unit conversion" in steer and "never removed" in steer
