"""Per-idea threading, where THE IDEA IS THE CARD: the orchestrator wiring around the hub's card_thread module.

The pure parts (the fail-safe parse, the duplicate guard, the blending) are tested in the hub (tests/test_recall_card_thread.py).
What these tests pin, in the order the design demands it:

  1. OFF BY DEFAULT. With ``card_thread_enabled`` unset, the planner prompt carries no TOPIC block,
     the decide-tool schema has no ``card_thread`` field, a stray ``card_thread`` in a response is
     ignored, no EVENT_CARD_THREAD is emitted, and the result carries no thread. Another consumer
     cannot be affected by a feature it never asked for.
  2. ZERO EXTRA LLM CALLS. The topic rides the planning call the orchestrator already makes, and the
     candidate PRIOR is built from the cards this turn's retrieval already scored.
  3. THE FAIL-SAFE. Any parse failure, any ambiguity, any unknown card id: CONTINUE the current card.
  4. PRIORITY BLENDING, NOT ISOLATION. This card's floor plus a small global floor; other ideas stay
     reachable behind a penalty.
  5. A TOPIC SWITCH IS NEVER A MODE SIGNAL. The brainstorm latch does not move when the idea does.
"""
import pytest

from quest_ai_runner.body.internal_context.adapters_values import PlanDecision
from quest_ai_runner.self.integrity.prompts.context_doctrine import CARD_THREAD_GATE
from hubofhubs.api import ModelRegistry
from quest_ai_runner.body.configuration.orchestrator_types import OrchestratorConfig

from .conftest import StubProvider, StubRetrieval


# --------------------------------------------------------------------------------------------
# 1 + 2 + 5: the orchestrator wiring, driven through a stub provider (no network).
# --------------------------------------------------------------------------------------------

class _StubAssembler:
    """The turn's retrieval. Its card_metadata IS the prior: no second search is ever made."""

    def __init__(self, card_metadata):
        self.card_metadata = card_metadata
        self.calls = 0
        self.meta_seen: dict = {}

    def assemble(self, task_text, *, meta=None):
        from hubofhubs.api import AssembledContext
        self.calls += 1
        self.meta_seen = dict(meta or {})
        return AssembledContext(context_view="## cards\n(the assembled cards)",
                                card_metadata=[dict(c) for c in self.card_metadata])

    def record(self, task_text, outcome):
        pass


class _CollectSink:
    """A ProgressSink that keeps every event (see core.adapters_bases.ProgressSinkBase.update)."""

    def __init__(self):
        self.events = []

    def update(self, event, mode):
        self.events.append(event)


CARDS = [{"id": "topic:launch-plan", "title": "Launch plan", "card_type": "topic"}]


# --------------------------------------------------------------------------------------------
# THE INDEPENDENT-RECALL TEST -- a sub-decision inside a plan (pricing, timeline, a vendor pick)
# often SOUNDS like its own subject without BEING independently recallable. This pins the gate's
# doctrine text to the concrete test (not a "match on meaning" vibe) and a couple of its worked
# examples end to end, so a future edit cannot silently drop the test or water it back down.
# --------------------------------------------------------------------------------------------

def test_the_gate_text_states_the_independent_recall_test_not_a_meaning_match_vibe():
    """PINNED: the vague 'match on meaning, not on shared words' instruction was replaced by a
    concrete test (would this still be worth looking up if the current card were deleted), because
    it gave no real answer for a sub-decision that sounds like its own subject (pricing, timeline)
    without being one. Guard both the removal and the replacement."""
    assert "match on meaning" not in CARD_THREAD_GATE.lower()
    assert "card were deleted" in CARD_THREAD_GATE
    assert "sub-decision" in CARD_THREAD_GATE
    assert "its own future" in CARD_THREAD_GATE
    # The worked examples that motivated the fix are present as few-shot guidance.
    assert "charge for the launch" in CARD_THREAD_GATE
    assert "Sarah's onboarding" in CARD_THREAD_GATE
    assert "Q3 budget" in CARD_THREAD_GATE
