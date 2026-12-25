"""Offline tests for the Orchestrator's wiring of the WARM recent-context fallback
(see core/recent_context.py): scoped loading + gating recent cards each turn (and each deep goal),
merging survivors into context_view/EVENT_CONTEXT ahead of or alongside fresh assembly, threading
the item-usage hint into fresh assembly's meta, writing the merged selection back to the store
under every applicable scope, and doing all of that identically under Mode.BACKGROUND. Uses the
same StubProvider/StubRetrieval/StubDeepRunner doubles as test_orchestrator.py and a real
FileRecentContextStore rooted at tmp_path (no real paths/ids).

NOTE ON KEYS: the Orchestrator builds scope keys itself (see ``_recent_scope_keys``) as
``"quest:<quest_id>"`` / ``"conv:<conv_id>"`` / ``"global"``. Tests that seed the store directly
(bypassing the orchestrator) use ``quest_scope_key(...)``/``conv_scope_key(...)`` so the seeded key
matches exactly what the orchestrator will look up.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional

from hubofhubs.api import AssembledContext
from hubofhubs.api import ModelRegistry
from quest_ai_runner.body.configuration.orchestrator_types import OrchestratorConfig
from quest_ai_runner.intelligence.higher_mind.long_term_memory.recent_context import FileRecentContextStore, conv_scope_key, quest_scope_key

from .conftest import StubDeepRunner, StubProvider, StubRetrieval


class _CapturingSink:
    """A minimal ProgressSink that records every event the orchestrator emits."""

    def __init__(self):
        self.events: List[Any] = []

    def update(self, event, mode):
        self.events.append(event)


class _FixedCardAssembler:
    """A ContextAssembler stub that returns a fixed set of card_metadata."""

    def __init__(self, card_metadata: List[Dict[str, Any]]):
        self._card_metadata = card_metadata

    def assemble(self, task_text: str, *, meta: Optional[Dict[str, Any]] = None) -> AssembledContext:
        return AssembledContext(context_view="ASSEMBLED CONTEXT", card_metadata=self._card_metadata)

    def record(self, task_text: str, outcome: dict) -> None:
        pass


class _CapturingMetaAssembler:
    """A ContextAssembler stub that records the ``meta`` it was called with (and returns nothing)."""

    def __init__(self):
        self.last_meta: Optional[Dict[str, Any]] = None
        self.calls = 0

    def assemble(self, task_text: str, *, meta: Optional[Dict[str, Any]] = None) -> AssembledContext:
        self.calls += 1
        self.last_meta = meta
        return AssembledContext()

    def record(self, task_text: str, outcome: dict) -> None:
        pass


class _RaisingAssembler:
    """A ContextAssembler stub whose assemble() always raises.

    The Orchestrator runs assemble() in a background thread and collects it with
    ``future.result(timeout=5.0)``; an exception raised inside the thread is re-raised at
    collection time and caught by the same except-branch a real timeout would hit, so this
    exercises the identical "no fresh context available" code path as a timeout without an
    actual multi-second sleep in the test suite.
    """

    def assemble(self, task_text: str, *, meta: Optional[Dict[str, Any]] = None) -> AssembledContext:
        raise RuntimeError("boom - simulated assembler failure")

    def record(self, task_text: str, outcome: dict) -> None:
        pass


def _one_answer_provider() -> StubProvider:
    """A provider that answers the request directly (no reads/deep/confirm/verification)."""
    return StubProvider(decisions=[{"action": "answer", "model_tier": "sonnet", "rationale": "answer"}])


def _pricing_card(adapter: str = "keyword", preview: str = "We offer three pricing tiers.") -> Dict[str, Any]:
    return {
        "id": "pricing-card",
        "title": "Pricing tiers",
        "adapter": adapter,
        "relevance_score": 0.8,
        "files": [],
        "rendered_section": preview,
    }


# ---------------------------------------------------------------------------
# (a) Turn 1 records the cards selected by fresh assembly, under the quest scope.
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# (b) A follow-up turn 2 gets recent cards in EVENT_CONTEXT, even when the fresh
#     assembler is None or raises (same code path a timeout takes).
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# (c) An unrelated (non-follow-up, no-overlap) turn 2 gets no recent cards.
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# (d) A card id present in fresh assembly is not duplicated by the recent-turn merge.
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# (e) recent_context_enabled=False disables both load and record.
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# (f) Scope keys: conv + quest + global all consulted; the disabled-global knob.
# ---------------------------------------------------------------------------


def test_disabled_global_knob_env_wiring(monkeypatch):
    from quest_ai_runner.consciousness.terminal.cli import _config_from_env

    monkeypatch.delenv("QAR_RECENT_CONTEXT_GLOBAL", raising=False)
    cfg = _config_from_env()
    assert cfg.orchestrator.recent_context_global_enabled is True  # library default: on

    monkeypatch.setenv("QAR_RECENT_CONTEXT_GLOBAL", "false")
    cfg = _config_from_env()
    assert cfg.orchestrator.recent_context_global_enabled is False

    monkeypatch.setenv("QAR_RECENT_CONTEXT_GLOBAL", "true")
    cfg = _config_from_env()
    assert cfg.orchestrator.recent_context_global_enabled is True


# ---------------------------------------------------------------------------
# (g) BACKGROUND mode: the SAME warm load/merge/record path runs identically, and a second
#     background task on the SAME quest (no conv_id at all) warm-starts from the first.
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# (h) _assemble_for_goal_with_cards: per-goal warm merge + item-usage hint threading.
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# scope_tags derived onto _ctx_meta from quest_id/quest_ids (see core/scope_tags.py).
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# (i) A completed deep goal records its context back to the store (under the quest scope), so a
#     LATER goal on the same quest warm-starts.
# ---------------------------------------------------------------------------
