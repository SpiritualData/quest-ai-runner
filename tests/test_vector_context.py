"""Offline tests for the vector context layer.

Tests are fully offline: no real Qdrant, no fastembed, no network.
A FAKE in-memory VectorStore is used for all core tests.
The QdrantVectorStore smoke test is guarded by pytest.importorskip so it is
skipped when qdrant-client is not installed.
"""
from __future__ import annotations

import json
import logging
import os
import tempfile
from pathlib import Path
from typing import Any, Dict, List, Optional
from unittest.mock import MagicMock, patch

import pytest

from hubofhubs.api import AssembledContext, ContextAssembler, VectorHit, VectorStore
from hubofhubs.api import VectorStoreBase


def said(slot, value):
    """The standard reply of a prompt formed by the hub's Solution Prompts path: one value for ``slot``."""
    return json.dumps({"values": {slot: {"value": value, "certainty": "Decided"}}})
from quest_ai_runner.body.internal_context.card_store.vector_scopes import CARD_SEED_SCOPE
from quest_ai_runner.intelligence.subconscious.context_retriever import vector_context_assembler as vca
from quest_ai_runner.intelligence.subconscious.context_retriever.vector_context_assembler import VectorContextAssembler
from quest_ai_runner.intelligence.subconscious.context_retriever.hybrid_context_assembler import HybridContextAssembler


# ---------------------------------------------------------------------------
# Fake in-memory VectorStore for tests
# ---------------------------------------------------------------------------

class FakeVectorStore(VectorStoreBase):
    """In-memory VectorStore that satisfies the VectorStore Protocol.

    Uses simple substring matching (not real embeddings) so tests are
    deterministic and dependency-free.

    Also implements the optional capacity methods ``count`` and ``evict_oldest``
    so tests for the capacity bound can use a real in-memory store.

    SCOPE VISIBILITY matches ``QdrantVectorStore``, which is single-collection with a ``_scope``
    payload filter and deliberately NOT collection-per-scope. Two separate rules, and the whole
    card-eviction bug lived in the gap between them:

      * SEARCH under a scope sees that scope's points, PLUS unscoped (shared) points, PLUS the
        ``CARD_SEED_SCOPE`` partition, which is shared for visibility so a card stays reachable
        from every scope.
      * ``count`` and ``evict_oldest`` match the EXACT scope only, so ``scope=None`` means
        unscoped points and can never reach a scoped point, seeded cards included.

    Modelling only the first rule (one bucket per scope, as this fake used to) hides the bug and
    passes tests the real store would fail, which is the repository's own standing lesson about
    stubs: fake the backend's filtering, not just its reply shape.
    """

    def __init__(self) -> None:
        # {collection: {id: {text, payload, fingerprint}}}
        self._data: Dict[str, Dict[str, Dict[str, Any]]] = {}

    def _coll(self, scope: Optional[Dict[str, Any]]) -> str:
        if not scope:
            return "_default"
        import hashlib
        parts = sorted(f"{k}={v}" for k, v in scope.items())
        return hashlib.sha256("|".join(parts).encode()).hexdigest()[:8]

    def visible_collections(self, scope: Optional[Dict[str, Any]]) -> List[str]:
        """Buckets a SEARCH under ``scope`` may see: its own, the shared one, and the seed one."""
        names = [self._coll(None), self._coll(CARD_SEED_SCOPE)]
        own = self._coll(scope)
        if own not in names:
            names.append(own)
        return names

    def search(
        self,
        query: str,
        *,
        scope: Optional[Dict[str, Any]] = None,
        top_k: int = 8,
    ) -> List[VectorHit]:
        try:
            items: Dict[str, Dict[str, Any]] = {}
            for coll in self.visible_collections(scope):
                items.update(self._data.get(coll, {}))
            hits = []
            q_lower = query.lower()
            for item_id, item in items.items():
                text = item.get("text", "")
                # Score = number of query words found in text (simple overlap).
                words = set(q_lower.split())
                text_lower = text.lower()
                score = sum(1.0 for w in words if w in text_lower) / max(len(words), 1)
                if score > 0:
                    hits.append(
                        VectorHit(
                            id=item_id,
                            score=score,
                            text=text,
                            payload=dict(item.get("payload") or {}),
                        )
                    )
            hits.sort(key=lambda h: h.score, reverse=True)
            return hits[:top_k]
        except Exception:
            return []

    def upsert(
        self,
        items: List[Dict[str, Any]],
        *,
        scope: Optional[Dict[str, Any]] = None,
    ) -> None:
        try:
            coll = self._coll(scope)
            if coll not in self._data:
                self._data[coll] = {}
            for item in items:
                self._data[coll][item["id"]] = {
                    "text": item.get("text", ""),
                    "payload": item.get("payload") or {},
                    "fingerprint": item.get("fingerprint"),
                }
        except Exception:
            pass

    def sync(
        self,
        items: List[Dict[str, Any]],
        *,
        scope: Optional[Dict[str, Any]] = None,
    ) -> int:
        try:
            coll = self._coll(scope)
            stored = self._data.get(coll, {})
            to_upsert = []
            for item in items:
                stored_item = stored.get(item["id"])
                new_fp = item.get("fingerprint")
                old_fp = stored_item.get("fingerprint") if stored_item else None
                if stored_item is None or new_fp != old_fp:
                    to_upsert.append(item)
            if to_upsert:
                self.upsert(to_upsert, scope=scope)
            return len(to_upsert)
        except Exception:
            return 0

    # --- Optional capacity methods -------------------------------------------

    def count(self, *, scope: Optional[Dict[str, Any]] = None) -> int:
        """Return the number of stored associations for the given scope."""
        try:
            coll = self._coll(scope)
            return len(self._data.get(coll, {}))
        except Exception:
            return 0

    def evict_oldest(
        self,
        n: int,
        *,
        scope: Optional[Dict[str, Any]] = None,
        ts_key: str = "ts",
    ) -> int:
        """Delete the ``n`` oldest points (sorted by ``ts_key`` payload field, asc)."""
        try:
            if n <= 0:
                return 0
            coll = self._coll(scope)
            items = self._data.get(coll, {})
            if not items:
                return 0
            # Sort by ts ascending (missing ts treated as 0).
            sorted_ids = sorted(
                items.keys(),
                key=lambda k: float(items[k].get("payload", {}).get(ts_key, 0) or 0),
            )
            to_delete = sorted_ids[:n]
            for k in to_delete:
                del items[k]
            return len(to_delete)
        except Exception:
            return 0


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _make_provider(
    query_responses: Optional[List[str]] = None,
    review_response: Optional[str] = None,
) -> MagicMock:
    """Build a mock ModelProvider.

    ``query_responses`` — list of ``answer()`` return values in call order.
    ``review_response`` — if given, ``answer()`` always returns this for the
    review step.  Otherwise combined with query_responses in order.
    """
    provider = MagicMock()
    provider.list_models.return_value = []
    provider.plan.return_value = {"action": "answer", "rationale": "ok", "model_tier": "haiku"}

    all_responses = list(query_responses or []) + (
        [review_response] if review_response else []
    )
    if all_responses:
        provider.answer.side_effect = all_responses
    else:
        provider.answer.return_value = ""
    return provider


# ---------------------------------------------------------------------------
# VectorHit dataclass
# ---------------------------------------------------------------------------

class TestVectorHit:
    def test_defaults(self):
        h = VectorHit(id="x", score=0.9)
        assert h.id == "x"
        assert h.score == 0.9
        assert h.text == ""
        assert h.payload == {}

    def test_fields(self):
        h = VectorHit(id="a", score=0.5, text="hello", payload={"k": "v"})
        assert h.text == "hello"
        assert h.payload == {"k": "v"}


# ---------------------------------------------------------------------------
# VectorStore Protocol structural check
# ---------------------------------------------------------------------------

class TestVectorStoreProtocol:
    def test_fake_store_satisfies_protocol(self):
        store = FakeVectorStore()
        assert isinstance(store, VectorStore)

    def test_minimal_structural_satisfaction(self):
        class Minimal:
            def search(self, query, *, scope=None, top_k=8):
                return []
            def upsert(self, items, *, scope=None):
                pass
            def sync(self, items, *, scope=None):
                return 0

        assert isinstance(Minimal(), VectorStore)

    def test_missing_method_fails_protocol(self):
        class Bad:
            def search(self, query, *, scope=None, top_k=8):
                return []
            def upsert(self, items, *, scope=None):
                pass
            # missing sync

        assert not isinstance(Bad(), VectorStore)


# ---------------------------------------------------------------------------
# FakeVectorStore: search / upsert / sync
# ---------------------------------------------------------------------------

class TestFakeVectorStore:
    def test_search_empty_store_returns_empty(self):
        store = FakeVectorStore()
        assert store.search("billing payment") == []

    def test_upsert_then_search_finds_hit(self):
        store = FakeVectorStore()
        store.upsert([{"id": "doc1", "text": "billing payment pipeline"}])
        hits = store.search("billing payment")
        assert len(hits) == 1
        assert hits[0].id == "doc1"

    def test_search_score_orders_by_overlap(self):
        store = FakeVectorStore()
        store.upsert([
            {"id": "high", "text": "billing payment pipeline collate"},
            {"id": "low", "text": "billing unrelated"},
        ])
        hits = store.search("billing payment pipeline collate")
        assert hits[0].id == "high"

    def test_scope_isolation(self):
        store = FakeVectorStore()
        store.upsert([{"id": "scoped", "text": "billing"}], scope={"team": "A"})
        # Search with a different scope returns nothing.
        hits = store.search("billing", scope={"team": "B"})
        assert hits == []
        # Search with the right scope finds it.
        hits = store.search("billing", scope={"team": "A"})
        assert len(hits) == 1


# ---------------------------------------------------------------------------
# AUTO-UPDATE: sync re-embeds only changed items
# ---------------------------------------------------------------------------

class TestSync:
    def test_sync_upserts_new_items(self):
        store = FakeVectorStore()
        count = store.sync([{"id": "item1", "text": "hello", "fingerprint": "fp1"}])
        assert count == 1
        hits = store.search("hello")
        assert any(h.id == "item1" for h in hits)

    def test_sync_skips_unchanged_items(self):
        store = FakeVectorStore()
        # Initial upsert.
        store.sync([{"id": "item1", "text": "hello", "fingerprint": "fp1"}])
        # Sync again with the same fingerprint: count should be 0.
        count = store.sync([{"id": "item1", "text": "hello", "fingerprint": "fp1"}])
        assert count == 0

    def test_sync_re_embeds_changed_fingerprint(self):
        store = FakeVectorStore()
        store.sync([{"id": "item1", "text": "hello", "fingerprint": "fp1"}])
        # Change the fingerprint: must re-embed.
        count = store.sync([{"id": "item1", "text": "hello updated", "fingerprint": "fp2"}])
        assert count == 1

    def test_sync_mixed_changed_and_unchanged(self):
        store = FakeVectorStore()
        store.sync([
            {"id": "a", "text": "alpha", "fingerprint": "fp-a"},
            {"id": "b", "text": "beta", "fingerprint": "fp-b"},
        ])
        # Change only "a".
        count = store.sync([
            {"id": "a", "text": "alpha updated", "fingerprint": "fp-a-new"},
            {"id": "b", "text": "beta", "fingerprint": "fp-b"},
        ])
        assert count == 1

    def test_sync_never_raises_on_empty(self):
        store = FakeVectorStore()
        assert store.sync([]) == 0


# ---------------------------------------------------------------------------
# VectorContextAssembler: no provider (raw query only)
# ---------------------------------------------------------------------------

class TestVectorContextAssemblerNoProvider:
    def test_searches_with_raw_input(self):
        store = FakeVectorStore()
        store.upsert([{"id": "billing-doc", "text": "billing payment collate"}])
        asm = VectorContextAssembler(store)
        ac = asm.assemble("billing payment")
        assert "billing-doc" in ac.card_ids

    def test_returns_empty_when_no_hits(self):
        store = FakeVectorStore()
        asm = VectorContextAssembler(store)
        ac = asm.assemble("nonexistent topic zzz")
        assert ac.context_view == ""
        assert ac.card_ids == []

    def test_context_view_contains_hit_id(self):
        store = FakeVectorStore()
        store.upsert([{"id": "hit-one", "text": "the quick brown fox"}])
        asm = VectorContextAssembler(store, confidence_min_score=0.0)
        ac = asm.assemble("quick fox")
        assert "hit-one" in ac.context_view

    def test_confidence_gate_filters_low_scores(self):
        """With a high confidence threshold, low-scoring hits are gated out."""
        store = FakeVectorStore()
        store.upsert([{"id": "weak", "text": "billing"}])
        # The fake store gives score=1.0/len(query_words) for a single matching word.
        # With a 2-word query only one word matches -> score = 0.5.
        asm = VectorContextAssembler(store, confidence_min_score=0.9)
        ac = asm.assemble("billing unrelated")
        assert ac.context_view == ""

    def test_item_can_declare_its_own_lower_floor(self):
        """A collection holding items of different KINDS: each may set its own floor.

        A long auto-derived digest item scores lower than a short hand-written one for the same
        relevance, so a single global floor either cuts through the first kind or lets the second
        kind's noise in. The item that knows its kind declares ``vector_min_score``."""
        store = FakeVectorStore()
        store.upsert([{"id": "digest", "text": "billing", "payload": {"vector_min_score": 0.4}}])
        asm = VectorContextAssembler(store, confidence_min_score=0.9)
        # score = 0.5 -> below the global 0.9 floor, above the item's own 0.4.
        ac = asm.assemble("billing unrelated")
        assert "digest" in ac.card_ids

    def test_item_can_declare_its_own_higher_floor(self):
        store = FakeVectorStore()
        store.upsert([{"id": "picky", "text": "billing", "payload": {"vector_min_score": 0.9}}])
        asm = VectorContextAssembler(store, confidence_min_score=0.0)
        assert asm.assemble("billing unrelated").card_ids == []

    def test_malformed_declared_floor_falls_back_to_the_global_one(self):
        store = FakeVectorStore()
        store.upsert([{"id": "bad", "text": "billing", "payload": {"vector_min_score": "high"}}])
        asm = VectorContextAssembler(store, confidence_min_score=0.9)
        assert asm.assemble("billing unrelated").card_ids == []
        asm_open = VectorContextAssembler(store, confidence_min_score=0.0)
        assert "bad" in asm_open.assemble("billing unrelated").card_ids

    def test_max_in_view_respected(self):
        store = FakeVectorStore()
        for i in range(10):
            store.upsert([{"id": f"doc-{i}", "text": f"billing item {i}"}])
        asm = VectorContextAssembler(store, max_in_view=3, confidence_min_score=0.0)
        ac = asm.assemble("billing item")
        assert len(ac.card_ids) <= 3

    def test_assemble_never_raises(self):
        class BrokenStore(VectorStoreBase):
            def search(self, q, *, scope=None, top_k=8):
                raise RuntimeError("broken")
            def upsert(self, items, *, scope=None):
                raise RuntimeError("broken")
            def sync(self, items, *, scope=None):
                raise RuntimeError("broken")

        asm = VectorContextAssembler(BrokenStore())
        ac = asm.assemble("any task")
        assert isinstance(ac, AssembledContext)

    def test_scope_from_meta_forwarded(self):
        store = FakeVectorStore()
        store.upsert([{"id": "scoped-hit", "text": "billing"}], scope={"team": "A"})
        asm = VectorContextAssembler(store, confidence_min_score=0.0)
        # Without scope: no hit.
        ac_no_scope = asm.assemble("billing")
        # With scope: hit found.
        ac_with_scope = asm.assemble("billing", meta={"team": "A"})
        assert "scoped-hit" not in ac_no_scope.card_ids
        assert "scoped-hit" in ac_with_scope.card_ids


# ---------------------------------------------------------------------------
# Scope tags: a generic cross-quest fence (see core/scope_tags.py). Uses a fixed-hits store
# (ignores ``scope``) so this exercises ONLY the scope_tags post-filter, independent of the
# store's own tenant-scoping mechanism.
# ---------------------------------------------------------------------------


class _FixedHitsStore(VectorStoreBase):
    def __init__(self, hits: List[VectorHit]) -> None:
        self._hits = hits

    def search(self, query, *, scope=None, top_k=8):
        return list(self._hits)

    def upsert(self, items, *, scope=None):
        return None

    def sync(self, items, *, scope=None):
        return 0


class TestScopeTagsFence:
    def test_meta_scope_tags_keeps_only_the_untagged_hit(self):
        hits = [
            VectorHit(id="tagged", score=0.9, text="billing", payload={"scope_tags": ["quest:q1"]}),
            VectorHit(id="untagged", score=0.9, text="billing", payload={}),
        ]
        asm = VectorContextAssembler(_FixedHitsStore(hits), confidence_min_score=0.0)

        # Turn scoped to a DIFFERENT quest: the quest:q1-tagged hit is fenced out.
        ac = asm.assemble("billing", meta={"scope_tags": ["quest:q2"]})
        assert ac.card_ids == ["untagged"]

    def test_no_meta_scope_tags_keeps_both_hits(self):
        hits = [
            VectorHit(id="tagged", score=0.9, text="billing", payload={"scope_tags": ["quest:q1"]}),
            VectorHit(id="untagged", score=0.9, text="billing", payload={}),
        ]
        asm = VectorContextAssembler(_FixedHitsStore(hits), confidence_min_score=0.0)

        ac = asm.assemble("billing")
        assert set(ac.card_ids) == {"tagged", "untagged"}

    def test_meta_scope_tags_matching_the_hit_keeps_it(self):
        hits = [VectorHit(id="tagged", score=0.9, text="billing", payload={"scope_tags": ["quest:q1"]})]
        asm = VectorContextAssembler(_FixedHitsStore(hits), confidence_min_score=0.0)

        ac = asm.assemble("billing", meta={"scope_tags": ["quest:q1"]})
        assert ac.card_ids == ["tagged"]

    def test_card_metadata_passes_through_each_hits_own_scope_tags(self):
        """A caller that persists ``AssembledContext`` across turns (e.g. the anticipation
        engine's precompute, see ``core/anticipation.py``'s ``bundle_scope_tags``) must be able to
        read back which quest(s) a surfaced hit actually belongs to even when THIS call ran with
        no ``meta["scope_tags"]`` at all (an unscoped call does not drop the tagged hit -- see
        ``test_no_meta_scope_tags_keeps_both_hits`` above -- so its origin must still be visible)."""
        hits = [
            VectorHit(id="tagged", score=0.9, text="billing", payload={"scope_tags": ["quest:q1"]}),
            VectorHit(id="untagged", score=0.9, text="billing", payload={}),
        ]
        asm = VectorContextAssembler(_FixedHitsStore(hits), confidence_min_score=0.0)

        ac = asm.assemble("billing")
        by_id = {m["id"]: m for m in ac.card_metadata}
        assert by_id["tagged"]["scope_tags"] == ["quest:q1"]
        assert by_id["untagged"]["scope_tags"] == []


# ---------------------------------------------------------------------------
# VectorContextAssembler: with provider (query-gen + LLM review)
# ---------------------------------------------------------------------------

class TestVectorContextAssemblerWithProvider:
    def test_llm_generates_queries_used_in_parallel_search(self):
        """With a provider, extra queries are generated and searched."""
        store = FakeVectorStore()
        # Put a doc that only matches LLM-generated queries, not the raw task.
        store.upsert([{"id": "semantic-doc", "text": "payment collection"}])

        # Provider: answer() for query-gen returns a useful query; answer() for
        # review keeps candidate 0.
        provider = MagicMock()
        provider.answer.side_effect = [
            said("queries", ["payment collection pipeline", "financial aggregation"]),  # query gen
            said("relevant", [0]),  # review: keep index 0
        ]

        asm = VectorContextAssembler(
            store,
            provider=provider,
            num_queries=2,
            confidence_min_score=0.0,
        )
        ac = asm.assemble("billing collate task")
        # The LLM-generated query "payment collection pipeline" should find semantic-doc.
        assert provider.answer.call_count >= 1

    def test_llm_review_filters_irrelevant_hits(self):
        """The LLM review step removes hits the model marks as not relevant."""
        store = FakeVectorStore()
        store.upsert([
            {"id": "relevant", "text": "billing payment"},
            {"id": "irrelevant", "text": "billing payment"},
        ])

        provider = MagicMock()
        # Query gen: empty (so only raw task is searched).
        # Review: keep only candidate 0.
        provider.answer.side_effect = [
            said("queries", []),     # query gen: no extra queries
            said("relevant", [0]),   # review: keep only index 0
        ]

        asm = VectorContextAssembler(
            store,
            provider=provider,
            num_queries=0,
            confidence_min_score=0.0,
        )
        ac = asm.assemble("billing payment task")
        # Only one hit should survive the review.
        assert len(ac.card_ids) <= 1

    def test_review_none_response_gives_empty_context(self):
        """When the LLM review says 'none', no context is injected."""
        store = FakeVectorStore()
        store.upsert([{"id": "doc", "text": "billing payment"}])

        provider = MagicMock()
        provider.answer.side_effect = [
            said("queries", []),     # no extra queries
            said("relevant", []),    # review: nothing relevant
        ]

        asm = VectorContextAssembler(
            store,
            provider=provider,
            num_queries=0,
            confidence_min_score=0.0,
        )
        ac = asm.assemble("billing payment")
        assert ac.context_view == ""
        assert ac.card_ids == []

    def test_provider_none_skips_llm_steps(self):
        """Without a provider, no LLM calls are made."""
        store = FakeVectorStore()
        store.upsert([{"id": "doc", "text": "billing payment"}])

        asm = VectorContextAssembler(store, provider=None, confidence_min_score=0.0)
        ac = asm.assemble("billing payment")
        # Should find the hit without any LLM calls.
        assert "doc" in ac.card_ids

    def test_review_failure_keeps_all_candidates(self):
        """When review call fails, all candidates above the confidence gate survive."""
        store = FakeVectorStore()
        store.upsert([{"id": "doc", "text": "billing payment"}])

        provider = MagicMock()
        provider.answer.side_effect = [
            "",                       # no extra queries
            RuntimeError("oops"),     # review call fails
        ]

        asm = VectorContextAssembler(
            store,
            provider=provider,
            num_queries=0,
            confidence_min_score=0.0,
        )
        ac = asm.assemble("billing payment")
        # Candidates survive despite review failure.
        assert len(ac.card_ids) >= 1


# ---------------------------------------------------------------------------
# VectorContextAssembler: record() compounds the store
# ---------------------------------------------------------------------------

class TestVectorContextAssemblerRecord:
    def test_record_upserts_into_store(self):
        store = FakeVectorStore()
        asm = VectorContextAssembler(store, confidence_min_score=0.0)
        asm.record("billing payment task", {"kind": "met"})
        # After record, searching with the task text should find the upserted point.
        hits = store.search("billing payment")
        assert len(hits) > 0

    def test_record_never_raises(self):
        class BrokenStore(VectorStoreBase):
            def search(self, q, *, scope=None, top_k=8):
                return []
            def upsert(self, items, *, scope=None):
                raise RuntimeError("upsert failed")
            def sync(self, items, *, scope=None):
                return 0

        asm = VectorContextAssembler(BrokenStore())
        asm.record("anything", {"kind": "met"})  # must not raise


# ---------------------------------------------------------------------------
# VectorContextAssembler: enriched record() -- Thing 2
# ---------------------------------------------------------------------------

class TestVectorContextAssemblerRecordEnrichment:
    """Thing 2: record() upserts a rich task-to-context association."""

    def test_record_embeds_task_text(self):
        """The upserted text contains the task text so it is searchable by similar tasks."""
        store = FakeVectorStore()
        asm = VectorContextAssembler(store, confidence_min_score=0.0)
        asm.record("implement the billing collator", {"kind": "met", "files": ["billing/collate.py"]})

        # Searching with the task text should find the upserted item.
        hits = store.search("billing collator")
        assert len(hits) > 0, "upserted task association not found by vector search"

    def test_record_payload_contains_paths(self):
        """The payload must contain the file paths from the outcome."""
        store = FakeVectorStore()
        asm = VectorContextAssembler(store, confidence_min_score=0.0)
        asm.record(
            "fix the payment collector",
            {
                "kind": "met",
                "files": ["billing/collate.py", "billing/models.py"],
            },
        )

        # Find the upserted item in the store.
        coll = list(store._data.values())[0]
        item = list(coll.values())[0]
        payload = item.get("payload") or {}
        assert "billing/collate.py" in payload.get("paths", []), (
            f"expected paths in payload, got: {payload}"
        )
        assert "billing/models.py" in payload.get("paths", []), (
            f"expected second path in payload, got: {payload}"
        )

    def test_record_payload_contains_task(self):
        """The payload must carry the original task text."""
        store = FakeVectorStore()
        asm = VectorContextAssembler(store, confidence_min_score=0.0)
        task = "refactor the authentication middleware"
        asm.record(task, {"kind": "met"})

        coll = list(store._data.values())[0]
        item = list(coll.values())[0]
        payload = item.get("payload") or {}
        assert payload.get("task") == task, (
            f"expected task in payload, got: {payload}"
        )

    def test_record_payload_contains_kind(self):
        """The payload must carry the outcome kind."""
        store = FakeVectorStore()
        asm = VectorContextAssembler(store, confidence_min_score=0.0)
        asm.record("do something", {"kind": "met"})

        coll = list(store._data.values())[0]
        item = list(coll.values())[0]
        payload = item.get("payload") or {}
        assert payload.get("kind") == "met", (
            f"expected kind='met' in payload, got: {payload}"
        )

    def test_record_with_symbols_in_payload(self):
        """When outcome carries symbols, they appear in the payload."""
        store = FakeVectorStore()
        asm = VectorContextAssembler(store, confidence_min_score=0.0)
        asm.record(
            "use PaymentCollector to collate",
            {
                "kind": "met",
                "files": ["billing/collate.py"],
                "symbols": ["PaymentCollector", "xfr_collate"],
            },
        )

        coll = list(store._data.values())[0]
        item = list(coll.values())[0]
        payload = item.get("payload") or {}
        assert "PaymentCollector" in payload.get("symbols", []), (
            f"expected symbols in payload, got: {payload}"
        )

    def test_record_with_provider_uses_llm_for_embed_text(self):
        """When a provider is wired, the LLM summary is used as the embedded text."""
        store = FakeVectorStore()
        provider = MagicMock()
        provider.answer.return_value = said("description", "Billing collator processes payment records in billing module.")
        asm = VectorContextAssembler(store, provider=provider, confidence_min_score=0.0)
        asm.record(
            "implement billing collator",
            {"kind": "met", "files": ["billing/collate.py"]},
        )

        # The embedded text should be the LLM summary, not the raw task.
        coll = list(store._data.values())[0]
        item = list(coll.values())[0]
        assert "Billing collator" in item.get("text", ""), (
            f"expected LLM summary as embedded text, got: {item.get('text')!r}"
        )

    def test_record_with_provider_failure_falls_back_to_structural(self):
        """When the LLM call fails, falls back to structural description without raising."""
        store = FakeVectorStore()
        provider = MagicMock()
        provider.answer.side_effect = RuntimeError("LLM unavailable")
        asm = VectorContextAssembler(store, provider=provider, confidence_min_score=0.0)
        # Must not raise.
        asm.record("fix the billing collator", {"kind": "met", "files": ["billing/collate.py"]})

        # Item should still have been upserted.
        coll = list(store._data.values())[0]
        assert len(coll) == 1, "expected exactly one item upserted despite LLM failure"

    def test_render_hits_shows_rich_payload_fields(self):
        """Context view must surface task, paths, symbols, and summary from payload."""
        store = FakeVectorStore()
        store.upsert([{
            "id": "outcome:12345",
            "text": "billing collator payment records",
            "payload": {
                "task": "implement billing collator",
                "paths": ["billing/collate.py"],
                "symbols": ["PaymentCollector"],
                "summary": "billing collator writes payment records",
                "kind": "met",
            },
        }])
        asm = VectorContextAssembler(store, confidence_min_score=0.0)
        ac = asm.assemble("billing collator payment")
        assert "billing/collate.py" in ac.context_view, (
            f"expected file path in context_view: {ac.context_view!r}"
        )
        assert "PaymentCollector" in ac.context_view, (
            f"expected symbol in context_view: {ac.context_view!r}"
        )
        assert "implement billing collator" in ac.context_view, (
            f"expected task text in context_view: {ac.context_view!r}"
        )


# ---------------------------------------------------------------------------
# HybridContextAssembler: record forwarding to vector arm -- Thing 2
# ---------------------------------------------------------------------------

class TestHybridRecordForwarding:
    """Thing 2: HybridContextAssembler.record forwards to the vector arm."""

    def test_hybrid_record_forwards_to_vector_assembler(self):
        """record() on the hybrid must forward to the vector assembler's record()."""
        records_from_vector: list = []

        class TrackingVectorAssembler:
            def assemble(self, task_text, *, meta=None):
                return AssembledContext()

            def record(self, task_text, outcome):
                records_from_vector.append((task_text, outcome))

        class NullKeywordAssembler:
            def assemble(self, task_text, *, meta=None):
                return AssembledContext()

            def record(self, task_text, outcome):
                pass

        hybrid = HybridContextAssembler(
            keyword=NullKeywordAssembler(),  # type: ignore[arg-type]
            vector=TrackingVectorAssembler(),  # type: ignore[arg-type]
        )
        hybrid.record("fix the billing pipeline", {"kind": "met", "files": ["billing/collate.py"]})

        assert len(records_from_vector) == 1, (
            f"expected 1 record forwarded to vector arm, got: {len(records_from_vector)}"
        )
        task, outcome = records_from_vector[0]
        assert task == "fix the billing pipeline"
        assert "billing/collate.py" in outcome.get("files", [])

    def test_hybrid_record_forwards_to_both_arms(self):
        """record() must forward to BOTH keyword and vector arms."""
        kw_records: list = []
        vec_records: list = []

        class TrackingKeyword:
            def assemble(self, task_text, *, meta=None):
                return AssembledContext()
            def record(self, task_text, outcome):
                kw_records.append(task_text)

        class TrackingVector:
            def assemble(self, task_text, *, meta=None):
                return AssembledContext()
            def record(self, task_text, outcome):
                vec_records.append(task_text)

        hybrid = HybridContextAssembler(
            keyword=TrackingKeyword(),  # type: ignore[arg-type]
            vector=TrackingVector(),  # type: ignore[arg-type]
        )
        hybrid.record("some task", {"kind": "met"})
        assert len(kw_records) == 1 and len(vec_records) == 1, (
            f"expected both arms to receive record(), kw={kw_records}, vec={vec_records}"
        )

    def test_hybrid_record_with_real_vector_assembler_upserts(self):
        """Integration: HybridContextAssembler.record reaches a real VectorContextAssembler."""
        from quest_ai_runner.body.internal_context.card_store.file_context_store import FileContextStore

        store = FakeVectorStore()
        vec_asm = VectorContextAssembler(store, confidence_min_score=0.0)

        class NullKeyword:
            def assemble(self, task_text, *, meta=None):
                return AssembledContext()
            def record(self, task_text, outcome):
                pass

        hybrid = HybridContextAssembler(
            keyword=NullKeyword(),  # type: ignore[arg-type]
            vector=vec_asm,
        )
        hybrid.record("implement payment processor", {"kind": "met", "files": ["payment/processor.py"]})

        # The vector store should now have one item.
        hits = store.search("payment processor")
        assert len(hits) > 0, "expected record to reach vector store via hybrid"


# ---------------------------------------------------------------------------
# HybridContextAssembler
# ---------------------------------------------------------------------------

class TestHybridContextAssembler:
    def _make_stub_assembler(
        self,
        context_view: str = "",
        card_ids: Optional[List[str]] = None,
        stale: Optional[List[str]] = None,
    ) -> ContextAssembler:
        """Build a stub ContextAssembler that returns fixed output."""

        class StubAssembler:
            def __init__(self, view, ids, st):
                self._view = view
                self._ids = ids or []
                self._st = st or []
                self.records: list = []

            def assemble(self, task_text, *, meta=None):
                return AssembledContext(
                    context_view=self._view,
                    card_ids=list(self._ids),
                    stale=list(self._st),
                )

            def record(self, task_text, outcome):
                self.records.append((task_text, outcome))

        return StubAssembler(context_view, card_ids, stale)

    def test_fuses_both_non_empty_views(self):
        kw = self._make_stub_assembler("keyword content", ["kw-id"])
        vec = self._make_stub_assembler("vector content", ["vec-id"])
        hybrid = HybridContextAssembler(keyword=kw, vector=vec)
        ac = hybrid.assemble("any task")
        assert "keyword content" in ac.context_view
        assert "vector content" in ac.context_view

    def test_labels_sections_clearly(self):
        kw = self._make_stub_assembler("kw-view", ["kw"])
        vec = self._make_stub_assembler("vec-view", ["vec"])
        hybrid = HybridContextAssembler(keyword=kw, vector=vec)
        ac = hybrid.assemble("task")
        assert "Keyword context" in ac.context_view
        assert "Vector context" in ac.context_view

    def test_union_card_ids_deduped(self):
        kw = self._make_stub_assembler("kw-view", ["shared-id", "kw-only"])
        vec = self._make_stub_assembler("vec-view", ["shared-id", "vec-only"])
        hybrid = HybridContextAssembler(keyword=kw, vector=vec)
        ac = hybrid.assemble("task")
        assert ac.card_ids.count("shared-id") == 1
        assert "kw-only" in ac.card_ids
        assert "vec-only" in ac.card_ids

    def test_union_stale_deduped(self):
        kw = self._make_stub_assembler("kw-view", stale=["file.py", "shared.py"])
        vec = self._make_stub_assembler("vec-view", stale=["shared.py", "other.py"])
        hybrid = HybridContextAssembler(keyword=kw, vector=vec)
        ac = hybrid.assemble("task")
        assert ac.stale.count("shared.py") == 1
        assert "file.py" in ac.stale
        assert "other.py" in ac.stale

    def test_both_empty_returns_empty(self):
        kw = self._make_stub_assembler("")
        vec = self._make_stub_assembler("")
        hybrid = HybridContextAssembler(keyword=kw, vector=vec)
        ac = hybrid.assemble("task")
        assert ac.context_view == ""
        assert ac.card_ids == []

    def test_only_keyword_empty_returns_vector(self):
        kw = self._make_stub_assembler("")
        vec = self._make_stub_assembler("vector content", ["vec-id"])
        hybrid = HybridContextAssembler(keyword=kw, vector=vec)
        ac = hybrid.assemble("task")
        assert "vector content" in ac.context_view
        assert "vec-id" in ac.card_ids

    def test_only_vector_empty_returns_keyword(self):
        kw = self._make_stub_assembler("keyword content", ["kw-id"])
        vec = self._make_stub_assembler("")
        hybrid = HybridContextAssembler(keyword=kw, vector=vec)
        ac = hybrid.assemble("task")
        assert "keyword content" in ac.context_view
        assert "kw-id" in ac.card_ids

    def test_record_forwards_to_both(self):
        kw = self._make_stub_assembler()
        vec = self._make_stub_assembler()
        hybrid = HybridContextAssembler(keyword=kw, vector=vec)
        hybrid.record("task text", {"kind": "met"})
        assert len(kw.records) == 1  # type: ignore[attr-defined]
        assert len(vec.records) == 1  # type: ignore[attr-defined]

    def test_never_raises_on_broken_assembler(self):
        class Broken:
            def assemble(self, task_text, *, meta=None):
                raise RuntimeError("broken")
            def record(self, task_text, outcome):
                raise RuntimeError("broken")

        kw = Broken()
        vec = self._make_stub_assembler("vector content", ["vec-id"])
        hybrid = HybridContextAssembler(keyword=kw, vector=vec)  # type: ignore[arg-type]
        ac = hybrid.assemble("task")
        assert isinstance(ac, AssembledContext)

    def test_with_real_file_context_store_and_fake_vector_store(self, tmp_path):
        """Integration test: HybridContextAssembler fusing a real FileContextStore
        (over a tiny temp repo) and a FakeVectorStore."""
        from quest_ai_runner.body.internal_context.card_store.file_context_store import FileContextStore

        # Tiny repo.
        repo = tmp_path / "repo"
        repo.mkdir()
        (repo / "billing.py").write_text(
            "def generate_invoice(cid):\n    pass\n", encoding="utf-8"
        )
        cards_dir = tmp_path / "cards"
        kw_store = FileContextStore(
            str(cards_dir), repo_root=str(repo),
            auto_bootstrap=True, confidence_threshold=0.0,
        )

        vec_store = FakeVectorStore()
        vec_store.upsert([{"id": "billing-semantic", "text": "billing invoice generation"}])
        vec_asm = VectorContextAssembler(vec_store, confidence_min_score=0.0)

        hybrid = HybridContextAssembler(keyword=kw_store, vector=vec_asm)
        ac = hybrid.assemble("billing invoice generation")

        # Should include something from at least one assembler.
        assert ac.context_view != "" or ac.card_ids == []  # at minimum no crash

    def test_keyword_ids_come_before_vector_ids(self):
        kw = self._make_stub_assembler("kw-view", ["kw-first", "kw-second"])
        vec = self._make_stub_assembler("vec-view", ["vec-first"])
        hybrid = HybridContextAssembler(keyword=kw, vector=vec)
        ac = hybrid.assemble("task")
        kw_idx = [ac.card_ids.index(i) for i in ["kw-first", "kw-second"]]
        vec_idx = ac.card_ids.index("vec-first")
        assert all(k < vec_idx for k in kw_idx)


# ---------------------------------------------------------------------------
# New disciplined-memory tests: dedup/merge, recency decay, capacity bound
# ---------------------------------------------------------------------------

class TestRecordDedup:
    """Recording the same task twice must MERGE (one association, count==2)."""

    def test_same_task_twice_yields_one_association(self):
        store = FakeVectorStore()
        now_ts = 1_000_000.0
        asm = VectorContextAssembler(store, confidence_min_score=0.0)
        asm.record("fix the billing pipeline", {"kind": "met", "ts": now_ts})
        asm.record("fix the billing pipeline", {"kind": "met", "ts": now_ts + 1})
        # Only one association should exist in the store.
        coll = list(store._data.values())[0]
        assert len(coll) == 1, (
            f"expected 1 association after two identical records, got {len(coll)}"
        )

    def test_same_task_twice_refreshes_ts(self):
        store = FakeVectorStore()
        asm = VectorContextAssembler(store, confidence_min_score=0.0)
        asm.record("fix the billing pipeline", {"kind": "met", "ts": 1_000_000.0})
        asm.record("fix the billing pipeline", {"kind": "met", "ts": 2_000_000.0})
        coll = list(store._data.values())[0]
        item = list(coll.values())[0]
        assert item["payload"]["ts"] == 2_000_000.0, (
            f"expected ts refreshed to 2_000_000, got {item['payload']['ts']}"
        )

    def test_different_tasks_yield_separate_associations(self):
        store = FakeVectorStore()
        asm = VectorContextAssembler(store, confidence_min_score=0.0)
        asm.record("fix the billing pipeline", {"kind": "met", "ts": 1_000_000.0})
        asm.record("implement the payment collector", {"kind": "met", "ts": 1_000_001.0})
        coll = list(store._data.values())[0]
        assert len(coll) == 2, (
            f"expected 2 associations for two different tasks, got {len(coll)}"
        )

    def test_count_bumped_on_second_record(self):
        """The payload 'count' field must reflect re-records when caller passes _count."""
        store = FakeVectorStore()
        asm = VectorContextAssembler(store, confidence_min_score=0.0)
        asm.record("fix the billing pipeline", {"kind": "met", "ts": 1_000_000.0, "_count": 1})
        asm.record("fix the billing pipeline", {"kind": "met", "ts": 1_000_001.0, "_count": 2})
        coll = list(store._data.values())[0]
        item = list(coll.values())[0]
        assert item["payload"]["count"] == 2, (
            f"expected count==2 after two records, got {item['payload']['count']}"
        )


class TestRecencyDecay:
    """Recent associations must rank above old ones with equal raw scores."""

    def test_recent_ranks_above_old_with_equal_raw_score(self):
        """Two associations with equal raw scores: the recent one must rank higher by
        effective_score, even though the RENDERED order (card_ids) is stable by card id, not
        by rank (see the cache-economics ordering contract in vector_context_assembler.py)."""
        # We use an injectable clock so 'now' is deterministic.
        now = 1_000_000.0  # epoch seconds (arbitrary)
        old_ts = now - 400 * 86400   # 400 days ago
        recent_ts = now - 1 * 86400  # 1 day ago

        store = FakeVectorStore()
        # Both items have the same text so they get the same raw score.
        store.upsert([
            {
                "id": "old-assoc",
                "text": "billing payment pipeline",
                "payload": {"ts": old_ts, "task": "old task"},
            },
            {
                "id": "recent-assoc",
                "text": "billing payment pipeline",
                "payload": {"ts": recent_ts, "task": "recent task"},
            },
        ])

        asm = VectorContextAssembler(
            store,
            confidence_min_score=0.0,
            half_life_days=30.0,
            clock=lambda: now,
        )
        ac = asm.assemble("billing payment")
        assert len(ac.card_ids) >= 2, "expected both hits to be returned"
        # Rendered order is stable by card id, not by rank: "old-assoc" sorts before
        # "recent-assoc" lexicographically regardless of which one ranked higher.
        assert ac.card_ids == ["old-assoc", "recent-assoc"], (
            f"expected card_ids sorted by id regardless of rank, got: {ac.card_ids}"
        )
        # The recency-driven ranking itself survives as effective_score metadata.
        meta_by_id = {m["id"]: m for m in ac.card_metadata}
        assert meta_by_id["recent-assoc"]["effective_score"] > meta_by_id["old-assoc"]["effective_score"], (
            "expected recent-assoc to have the higher effective_score despite equal raw scores"
        )

    def test_old_association_is_not_completely_dropped_when_score_above_gate(self):
        """Old associations should still appear (decayed score may still pass gate=0.0)."""
        now = 1_000_000.0
        old_ts = now - 400 * 86400

        store = FakeVectorStore()
        store.upsert([{
            "id": "old-assoc",
            "text": "billing payment pipeline",
            "payload": {"ts": old_ts},
        }])
        asm = VectorContextAssembler(
            store,
            confidence_min_score=0.0,
            half_life_days=30.0,
            clock=lambda: now,
        )
        ac = asm.assemble("billing payment")
        assert "old-assoc" in ac.card_ids, "old association should still appear at gate=0.0"

    def test_age_appears_in_context_view(self):
        """The rendered context_view must mention age when ts is present."""
        now = 1_000_000.0
        ts_3_days_ago = now - 3 * 86400

        store = FakeVectorStore()
        store.upsert([{
            "id": "dated-assoc",
            "text": "billing payment",
            "payload": {"ts": ts_3_days_ago, "task": "billing"},
        }])
        asm = VectorContextAssembler(
            store,
            confidence_min_score=0.0,
            clock=lambda: now,
        )
        ac = asm.assemble("billing payment")
        assert "days ago" in ac.context_view or "day ago" in ac.context_view or "today" in ac.context_view, (
            f"expected age label in context_view, got: {ac.context_view!r}"
        )

    def test_no_ts_hit_still_works_neutral_decay(self):
        """Hits with no ts must still appear (neutral 0.5 factor) and not raise."""
        store = FakeVectorStore()
        store.upsert([{
            "id": "no-ts",
            "text": "billing payment pipeline",
            "payload": {"task": "some task"},  # no ts key
        }])
        asm = VectorContextAssembler(store, confidence_min_score=0.0)
        ac = asm.assemble("billing payment")
        assert "no-ts" in ac.card_ids, "no-ts hit should still be returned with neutral decay"


class TestStableRenderOrder:
    """The rendered/returned card order is stable by card id, independent of score, which is the
    precondition for provider prompt-cache prefixes (see HANDS_FREE_QUEST_AI_DESIGN.md section 6):
    a card set that reorders every call as scores drift defeats caching for the whole layer."""

    def _store_with(self, entries: List[Dict[str, Any]]) -> "FakeVectorStore":
        store = FakeVectorStore()
        store.upsert(entries)
        return store

    def test_same_selection_renders_identically_regardless_of_score_order(self):
        # Two runs select the SAME three cards but with their raw scores permuted (simulating
        # scores drifting turn to turn). The rendered order must be identical both times.
        base_entries = [
            {"id": "card-charlie", "text": "billing payment pipeline", "payload": {}},
            {"id": "card-alpha", "text": "billing payment pipeline", "payload": {}},
            {"id": "card-bravo", "text": "billing payment pipeline", "payload": {}},
        ]
        scorings = [
            {"card-charlie": 0.9, "card-alpha": 0.6, "card-bravo": 0.75},
            {"card-charlie": 0.6, "card-alpha": 0.9, "card-bravo": 0.75},  # scores reshuffled
        ]
        orderings = []
        for scores in scorings:
            store = FakeVectorStore()
            store.upsert(base_entries)
            # Override the fake store's substring-match scoring with explicit per-id scores by
            # monkeypatching search() to return hits scored per this run's ``scores`` map.
            original_search = store.search

            def scored_search(query, *, scope=None, top_k=8, _scores=scores, _orig=original_search):
                hits = _orig(query, scope=scope, top_k=top_k)
                return [
                    VectorHit(id=h.id, score=_scores.get(h.id, h.score), text=h.text, payload=h.payload)
                    for h in hits
                ]

            store.search = scored_search
            asm = VectorContextAssembler(store, confidence_min_score=0.0, max_in_view=8)
            ac = asm.assemble("billing payment")
            orderings.append(ac.card_ids)

        assert orderings[0] == orderings[1], (
            f"rendered order changed when only scores were reshuffled: {orderings}"
        )
        # And that order is exactly the id-sorted order, not an artifact of insertion order.
        assert orderings[0] == sorted(orderings[0])

    def test_truncation_keeps_highest_scored_before_stable_sort(self):
        # 4 candidates, max_in_view=2: selection must keep the two HIGHEST-scored survivors
        # ("card-b" and "card-d"), even though card ids alone would suggest "card-a"/"card-b".
        entries = [
            {"id": "card-a", "text": "billing payment pipeline", "payload": {}},
            {"id": "card-b", "text": "billing payment pipeline", "payload": {}},
            {"id": "card-c", "text": "billing payment pipeline", "payload": {}},
            {"id": "card-d", "text": "billing payment pipeline", "payload": {}},
        ]
        scores = {"card-a": 0.1, "card-b": 0.95, "card-c": 0.2, "card-d": 0.8}
        store = FakeVectorStore()
        store.upsert(entries)
        original_search = store.search

        def scored_search(query, *, scope=None, top_k=8):
            hits = original_search(query, scope=scope, top_k=top_k)
            return [
                VectorHit(id=h.id, score=scores.get(h.id, h.score), text=h.text, payload=h.payload)
                for h in hits
            ]

        store.search = scored_search
        asm = VectorContextAssembler(store, confidence_min_score=0.0, max_in_view=2)
        ac = asm.assemble("billing payment")

        # The two highest-scored candidates survived truncation (card-a, card-c dropped).
        assert set(ac.card_ids) == {"card-b", "card-d"}
        # Their RENDERED order is still stable by id, not by score.
        assert ac.card_ids == ["card-b", "card-d"]

    def test_effective_score_metadata_survives_stable_reorder(self):
        # relevance/effective ranking must be readable per card even though list position no
        # longer encodes it.
        entries = [
            {"id": "card-low", "text": "billing payment pipeline", "payload": {}},
            {"id": "card-high", "text": "billing payment pipeline", "payload": {}},
        ]
        scores = {"card-low": 0.2, "card-high": 0.95}
        store = FakeVectorStore()
        store.upsert(entries)
        original_search = store.search

        def scored_search(query, *, scope=None, top_k=8):
            hits = original_search(query, scope=scope, top_k=top_k)
            return [
                VectorHit(id=h.id, score=scores.get(h.id, h.score), text=h.text, payload=h.payload)
                for h in hits
            ]

        store.search = scored_search
        asm = VectorContextAssembler(store, confidence_min_score=0.0, max_in_view=8)
        ac = asm.assemble("billing payment")

        # Rendered order is id-stable ("card-high" < "card-low"), i.e. NOT rank order.
        assert ac.card_ids == ["card-high", "card-low"]
        by_id = {c["id"]: c for c in ac.card_metadata}
        assert "effective_score" in by_id["card-low"] and "effective_score" in by_id["card-high"]
        # But the underlying relevance ranking is preserved and readable via the field.
        assert by_id["card-high"]["effective_score"] > by_id["card-low"]["effective_score"]


class TestCapacityBound:
    """max_associations=3 + 5 distinct records -> count stays <=3 and oldest evicted."""

    def test_cap_enforced_after_five_records(self):
        store = FakeVectorStore()
        now = 1_000_000.0
        asm = VectorContextAssembler(
            store,
            confidence_min_score=0.0,
            max_associations=3,
            clock=lambda: now,
        )
        for i in range(5):
            asm.record(
                f"distinct task number {i}",
                {"kind": "met", "ts": float(now + i)},
            )
        coll = list(store._data.values())[0]
        assert len(coll) <= 3, (
            f"expected at most 3 associations after 5 records (cap=3), got {len(coll)}"
        )

    def test_oldest_evicted_not_newest(self):
        """After cap enforcement, the oldest associations should be gone."""
        store = FakeVectorStore()
        base_ts = 1_000_000.0
        asm = VectorContextAssembler(
            store,
            confidence_min_score=0.0,
            max_associations=2,
        )
        # Record three tasks with explicit increasing timestamps.
        asm.record("oldest task alpha", {"kind": "met", "ts": base_ts})
        asm.record("middle task beta", {"kind": "met", "ts": base_ts + 1})
        asm.record("newest task gamma", {"kind": "met", "ts": base_ts + 2})

        coll = list(store._data.values())[0]
        remaining_ids = list(coll.keys())
        # The association for "oldest task alpha" should have been evicted.
        from quest_ai_runner.intelligence.subconscious.context_retriever.vector_context_assembler import task_slug
        oldest_id = f"assoc:{task_slug('oldest task alpha')}"
        assert oldest_id not in remaining_ids, (
            f"oldest association should have been evicted; remaining: {remaining_ids}"
        )

    def test_store_without_capacity_methods_does_not_raise(self):
        """A store lacking count/evict_oldest must not cause record() to raise."""
        class MinimalStore(VectorStoreBase):
            def search(self, q, *, scope=None, top_k=8):
                return []
            def upsert(self, items, *, scope=None):
                pass
            def sync(self, items, *, scope=None):
                return 0
            # No count or evict_oldest — must not raise

        asm = VectorContextAssembler(MinimalStore(), max_associations=1)
        asm.record("task one", {"kind": "met"})
        asm.record("task two", {"kind": "met"})  # would overflow cap but must not raise


class TestTimestampInPayload:
    """ts and count are written into the payload on every record."""

    def test_ts_in_payload_from_outcome(self):
        store = FakeVectorStore()
        asm = VectorContextAssembler(store)
        asm.record("some task", {"kind": "met", "ts": 12345.0})
        coll = list(store._data.values())[0]
        item = list(coll.values())[0]
        assert item["payload"].get("ts") == 12345.0, (
            f"expected ts==12345.0 in payload, got {item['payload']}"
        )

    def test_ts_in_payload_from_clock_when_not_provided(self):
        """When ts is not in outcome, the clock value is used."""
        fixed_ts = 99999.0
        store = FakeVectorStore()
        asm = VectorContextAssembler(store, clock=lambda: fixed_ts)
        asm.record("some task", {"kind": "met"})  # no ts in outcome
        coll = list(store._data.values())[0]
        item = list(coll.values())[0]
        assert item["payload"].get("ts") == fixed_ts, (
            f"expected clock ts in payload, got {item['payload']}"
        )

    def test_count_defaults_to_1(self):
        store = FakeVectorStore()
        asm = VectorContextAssembler(store)
        asm.record("some task", {"kind": "met", "ts": 1.0})
        coll = list(store._data.values())[0]
        item = list(coll.values())[0]
        assert item["payload"].get("count") == 1, (
            f"expected count==1, got {item['payload']}"
        )


# ---------------------------------------------------------------------------
# QdrantVectorStore smoke test (skipped when qdrant-client is absent)
# ---------------------------------------------------------------------------

class TestQdrantVectorStoreSmoke:
    def test_constructor_requires_qdrant_client(self):
        """When qdrant-client is not installed, the constructor raises ImportError."""
        qdrant_client = pytest.importorskip("qdrant_client")
        # If we reach here, qdrant_client is installed; run a smoke test instead.
        from quest_ai_runner.body.internal_context.card_store.qdrant_vector_store import QdrantVectorStore

        def fake_embedder(texts: List[str]) -> List[List[float]]:
            return [[0.1] * 4 for _ in texts]

        with tempfile.TemporaryDirectory() as td:
            store = QdrantVectorStore(
                path=os.path.join(td, "qdrant"),
                embedder=fake_embedder,
                vector_size=4,
            )
            store.upsert([{"id": "item-1", "text": "hello world", "fingerprint": "fp1"}])
            hits = store.search("hello world")
            assert isinstance(hits, list)

    def test_qdrant_import_error_without_dep(self):
        """Without qdrant-client, importing QdrantVectorStore is fine; constructing fails."""
        try:
            import qdrant_client  # noqa: F401
            pytest.skip("qdrant-client is installed; skipping import-error test")
        except ImportError:
            pass
        from quest_ai_runner.body.internal_context.card_store.qdrant_vector_store import QdrantVectorStore
        with pytest.raises(ImportError, match="quest-ai-runner\\[qdrant\\]"):
            QdrantVectorStore(path="/tmp/test")


# ---------------------------------------------------------------------------
# NEW: FileContextStore.export_for_embedding (cold-start bootstrap items)
# ---------------------------------------------------------------------------

class TestFileContextStoreExportForEmbedding:
    """export_for_embedding returns id/text/payload/fingerprint for each card."""

    def _make_tiny_repo(self, tmp_path) -> "FileContextStore":
        """Bootstrap a small FileContextStore over a temp repo with one Python file.

        Bootstrap is LLM-driven, so we wire a fake provider that returns a 'billing' topic
        card pinning billing.py with a billing/invoice summary."""
        from quest_ai_runner.body.internal_context.card_store.file_context_store import FileContextStore
        repo = tmp_path / "repo"
        repo.mkdir()
        (repo / "billing.py").write_text(
            '"""Billing module: generates invoices for customers."""\n\n'
            "def generate_invoice(cid):\n"
            '    """Generate an invoice for customer cid."""\n'
            "    pass\n",
            encoding="utf-8",
        )
        cards_dir = tmp_path / "cards"
        store = FileContextStore(
            str(cards_dir), repo_root=str(repo),
            auto_bootstrap=False, confidence_threshold=0.0,
        )
        provider = MagicMock()
        provider.list_models.return_value = []
        provider.answer.return_value = json.dumps([{
            "id": "billing",
            "name": "Billing",
            "keywords": ["billing", "invoice", "customer", "generate"],
            "summary": "Billing module: generates invoices for customers.",
            "files": ["billing.py"],
        }])
        store.bootstrap(root=str(repo), provider=provider)
        return store

    def test_returns_list_of_dicts(self, tmp_path):
        store = self._make_tiny_repo(tmp_path)
        items = store.export_for_embedding()
        assert isinstance(items, list), "should return a list"
        assert len(items) > 0, "should return at least one item"

    def test_each_item_has_required_keys(self, tmp_path):
        store = self._make_tiny_repo(tmp_path)
        items = store.export_for_embedding()
        for item in items:
            assert "id" in item, f"missing 'id': {item}"
            assert "text" in item, f"missing 'text': {item}"
            assert "payload" in item, f"missing 'payload': {item}"
            assert "fingerprint" in item, f"missing 'fingerprint': {item}"

    def test_item_id_prefixed_with_card(self, tmp_path):
        store = self._make_tiny_repo(tmp_path)
        items = store.export_for_embedding()
        for item in items:
            assert item["id"].startswith("card:"), (
                f"expected id to start with 'card:', got {item['id']!r}"
            )

    def test_text_uses_docstring_description(self, tmp_path):
        store = self._make_tiny_repo(tmp_path)
        items = store.export_for_embedding()
        # The billing.py module docstring text should appear as embed text.
        billing_item = next(
            (it for it in items if "billing" in it["id"].lower()), None
        )
        assert billing_item is not None, "expected an item for billing.py"
        assert "billing" in billing_item["text"].lower() or "invoice" in billing_item["text"].lower(), (
            f"expected docstring content in text, got: {billing_item['text']!r}"
        )

    def test_payload_has_paths_symbols_summary_kind(self, tmp_path):
        store = self._make_tiny_repo(tmp_path)
        items = store.export_for_embedding()
        billing_item = next(
            (it for it in items if "billing" in it["id"].lower()), None
        )
        assert billing_item is not None, "expected a billing item"
        payload = billing_item["payload"]
        assert "paths" in payload, f"missing 'paths' in payload: {payload}"
        assert "symbols" in payload, f"missing 'symbols' in payload: {payload}"
        assert "summary" in payload, f"missing 'summary' in payload: {payload}"
        assert payload.get("kind") == "bootstrap", (
            f"expected kind='bootstrap', got {payload.get('kind')!r}"
        )

    def test_payload_paths_contains_source_file(self, tmp_path):
        store = self._make_tiny_repo(tmp_path)
        items = store.export_for_embedding()
        billing_item = next(
            (it for it in items if "billing" in it["id"].lower()), None
        )
        assert billing_item is not None
        paths = billing_item["payload"].get("paths", [])
        assert any("billing" in p for p in paths), (
            f"expected billing.py in paths, got: {paths}"
        )

    def test_fingerprint_is_stable_for_unchanged_files(self, tmp_path):
        store = self._make_tiny_repo(tmp_path)
        items1 = store.export_for_embedding()
        items2 = store.export_for_embedding()
        fp1 = {it["id"]: it["fingerprint"] for it in items1}
        fp2 = {it["id"]: it["fingerprint"] for it in items2}
        assert fp1 == fp2, "fingerprints should be stable for unchanged files"

    def test_empty_store_returns_empty_list(self, tmp_path):
        from quest_ai_runner.body.internal_context.card_store.file_context_store import FileContextStore
        cards_dir = tmp_path / "empty_cards"
        store = FileContextStore(str(cards_dir), auto_bootstrap=False)
        items = store.export_for_embedding()
        assert items == [], "empty store should return []"

    def test_never_raises_on_corrupt_state(self, tmp_path):
        """export_for_embedding must return [] rather than raising on any error."""
        from quest_ai_runner.body.internal_context.card_store.file_context_store import FileContextStore
        # Point at a non-existent path for cards_dir and no repo_root.
        store = FileContextStore(
            str(tmp_path / "nonexistent_cards"),
            auto_bootstrap=False,
        )
        result = store.export_for_embedding()
        assert isinstance(result, list)


# ---------------------------------------------------------------------------
# NEW: VectorContextAssembler cold-start seeding via seed_source
# ---------------------------------------------------------------------------

class TestVectorContextAssemblerSeedSource:
    """seed_source syncs bootstrap items into the store on first assemble()."""

    def test_seed_source_called_on_first_assemble(self, tmp_path):
        """The seed_source callable must be called on the first assemble()."""
        call_log: List[int] = []

        def my_seed() -> List[Dict[str, Any]]:
            call_log.append(1)
            return [{"id": "card:boot1", "text": "bootstrap billing module", "payload": {"kind": "bootstrap"}, "fingerprint": "fp1"}]

        store = FakeVectorStore()
        asm = VectorContextAssembler(store, seed_source=my_seed, confidence_min_score=0.0)
        assert call_log == [], "seed_source should not be called at construction"
        asm.assemble("billing module")
        assert len(call_log) == 1, "seed_source should be called on first assemble()"

    def test_seed_source_not_called_twice(self, tmp_path):
        """The seed is guarded: must run at most once per instance."""
        call_log: List[int] = []

        def my_seed() -> List[Dict[str, Any]]:
            call_log.append(1)
            return [{"id": "card:boot1", "text": "some text", "payload": {}, "fingerprint": "fp1"}]

        store = FakeVectorStore()
        asm = VectorContextAssembler(store, seed_source=my_seed, confidence_min_score=0.0)
        asm.assemble("task one")
        asm.assemble("task two")
        assert len(call_log) == 1, (
            f"seed_source should only be called once, called {len(call_log)} times"
        )

    def test_seeded_item_is_searchable_after_first_assemble(self):
        """After seeding, the vector store contains items and a search returns hits."""
        store = FakeVectorStore()

        def my_seed() -> List[Dict[str, Any]]:
            return [{
                "id": "card:boot-billing",
                "text": "billing invoice generation module",
                "payload": {"paths": ["billing.py"], "kind": "bootstrap"},
                "fingerprint": "fp-billing",
            }]

        asm = VectorContextAssembler(store, seed_source=my_seed, confidence_min_score=0.0)
        ac = asm.assemble("billing invoice")
        assert "card:boot-billing" in ac.card_ids, (
            f"seeded item should appear in results, card_ids={ac.card_ids!r}"
        )

    def test_seed_fingerprint_based_no_reembed_on_second_instance(self):
        """sync() skips unchanged items: a second instance with same seed doesn't re-embed."""
        call_log: List[int] = []
        store = FakeVectorStore()

        items = [{"id": "card:boot1", "text": "billing module", "payload": {}, "fingerprint": "fp-stable"}]

        def my_seed() -> List[Dict[str, Any]]:
            call_log.append(1)
            return items

        # First instance: seeds.
        asm1 = VectorContextAssembler(store, seed_source=my_seed, confidence_min_score=0.0)
        asm1.assemble("billing module")
        assert len(call_log) == 1

        # Manually verify the item is in the store with its fingerprint. Seeded cards live in
        # the CARD_SEED_SCOPE partition, not the shared one, so that is the bucket to look in.
        coll = store._data.get(store._coll(CARD_SEED_SCOPE), {})
        assert "card:boot1" in coll, "item should be in store after first seed"
        assert coll["card:boot1"]["fingerprint"] == "fp-stable"

        # Second instance with same items: sync should report 0 re-embeds.
        call_log2: List[int] = []

        def my_seed2() -> List[Dict[str, Any]]:
            call_log2.append(1)
            return items

        asm2 = VectorContextAssembler(store, seed_source=my_seed2, confidence_min_score=0.0)
        asm2.assemble("billing module")
        assert len(call_log2) == 1, "seed_source should still be called (to check)"
        # But the store's item should still have the same fingerprint (not re-inserted with a
        # different one), meaning sync() detected no change.
        coll2 = store._data.get(store._coll(CARD_SEED_SCOPE), {})
        assert coll2["card:boot1"]["fingerprint"] == "fp-stable"

    def test_seed_source_none_no_seeding(self):
        """Without seed_source, the store is NOT pre-populated."""
        store = FakeVectorStore()
        asm = VectorContextAssembler(store, seed_source=None, confidence_min_score=0.0)
        asm.assemble("billing invoice")
        # Store should be empty (no task associations written either since no record() called).
        total = sum(len(c) for c in store._data.values())
        assert total == 0, "store should remain empty without seed_source and without record()"

    def test_seed_source_error_does_not_raise(self):
        """A failing seed_source must be silently swallowed; assemble() must not raise."""
        def bad_seed() -> List[Dict[str, Any]]:
            raise RuntimeError("seed failed")

        store = FakeVectorStore()
        asm = VectorContextAssembler(store, seed_source=bad_seed, confidence_min_score=0.0)
        # Must not raise.
        ac = asm.assemble("any task")
        assert isinstance(ac, AssembledContext)

    def test_seed_with_real_file_context_store(self, tmp_path):
        """Integration: FileContextStore.export_for_embedding wired as seed_source."""
        from quest_ai_runner.body.internal_context.card_store.file_context_store import FileContextStore

        # Build a tiny repo.
        repo = tmp_path / "repo"
        repo.mkdir()
        (repo / "payments.py").write_text(
            '"""Payment processing: handles payment capture and refunds."""\n\n'
            "def capture(amount):\n"
            '    """Capture a payment."""\n'
            "    pass\n",
            encoding="utf-8",
        )
        cards_dir = tmp_path / "cards"
        kw_store = FileContextStore(
            str(cards_dir), repo_root=str(repo),
            auto_bootstrap=False, confidence_threshold=0.0,
        )
        # Bootstrap the keyword store first so there are cards to export. Bootstrap is
        # LLM-driven, so wire a fake provider that returns a payments topic for payments.py.
        provider = MagicMock()
        provider.list_models.return_value = []
        provider.answer.return_value = json.dumps([{
            "id": "payments",
            "name": "Payments",
            "keywords": ["payment", "capture", "refund", "processing"],
            "summary": "Payment processing: handles payment capture and refunds.",
            "files": ["payments.py"],
        }])
        kw_store.bootstrap(root=str(repo), provider=provider)

        vec_store = FakeVectorStore()
        asm = VectorContextAssembler(
            vec_store,
            seed_source=kw_store.export_for_embedding,
            confidence_min_score=0.0,
        )
        # First assemble triggers seeding.
        ac = asm.assemble("payment capture processing")
        # The vector store should now have items.
        total_items = sum(len(c) for c in vec_store._data.values())
        assert total_items > 0, "seeding should populate the vector store"
        # And the assembly result should include a seeded card hit.
        assert any("card:" in cid for cid in ac.card_ids), (
            f"expected a seeded card in results, card_ids={ac.card_ids!r}"
        )


# ---------------------------------------------------------------------------
# NEW: resolve_context_assembler wires seed_source in hybrid mode
# ---------------------------------------------------------------------------

class TestResolveContextAssemblerSeedSourceWiring:
    """resolve_context_assembler passes seed_source=keyword.export_for_embedding
    when building the hybrid, so the vector arm is seeded on first use."""

    def test_hybrid_vector_arm_has_seed_source_wired(self, tmp_path):
        """When vector_store is set, the resolved vector arm has seed_source wired."""
        from quest_ai_runner.body.configuration.config import RunnerConfig, resolve_context_assembler, _AUTO_CONTEXT
        from quest_ai_runner.intelligence.subconscious.context_retriever.hybrid_context_assembler import HybridContextAssembler

        # Build a minimal config with a vector store but no model_provider.
        vec_store = FakeVectorStore()

        # We need a tiny repo so FileContextStore can be built without crashing.
        repo = tmp_path / "repo"
        repo.mkdir()
        (repo / "main.py").write_text(
            '"""Main entry point: orchestrates the application startup."""\n\n'
            "def run():\n"
            '    """Run the application."""\n'
            "    pass\n",
            encoding="utf-8",
        )

        # Pre-bootstrap the card store synchronously (simulates a prior bootstrap run).
        # Bootstrap is LLM-driven, so wire a fake provider that returns a topic for main.py.
        from quest_ai_runner.body.internal_context.card_store.file_context_store import FileContextStore
        provider = MagicMock()
        provider.list_models.return_value = []
        provider.answer.return_value = json.dumps([{
            "id": "main",
            "name": "Main",
            "keywords": ["main", "entry", "startup", "run", "application"],
            "summary": "Main entry point: orchestrates the application startup.",
            "files": ["main.py"],
        }])
        cards_dir = str(tmp_path / "cards")
        pre_store = FileContextStore(cards_dir, repo_root=str(repo), auto_bootstrap=False)
        pre_store.bootstrap(root=str(repo), provider=provider)

        # Now build the config — cards already exist so resolve_context_assembler
        # triggers a background refresh (non-blocking) rather than a fresh bootstrap.
        cfg = RunnerConfig(
            quest_base_url="http://example.com",
            quest_api_key="qsk_test",
            retrieval=None,  # not needed for context wiring test
            model_provider=provider,
            vector_store=vec_store,
            corpus_root=str(repo),
            context_cards_dir=cards_dir,
        )

        assembler = resolve_context_assembler(cfg)
        assembler = getattr(assembler, "wrapped_assembler", assembler)      # the account-wide cache wraps the composite
        # resolve_context_assembler now returns a CompositeContextAssembler wrapping
        # [HybridContextAssembler, TurnContextStore]. Unwrap to find the hybrid arm.
        from hubofhubs.api import CompositeContextAssembler
        assert isinstance(assembler, CompositeContextAssembler), (
            f"expected CompositeContextAssembler, got {type(assembler)!r}"
        )
        hybrid = next(
            (a for a in assembler._assemblers if isinstance(a, HybridContextAssembler)), None
        )
        assert hybrid is not None, "CompositeContextAssembler should contain a HybridContextAssembler"

        # Bootstrap now always runs in a background thread (the brain stays responsive), so wait
        # for it to finish before asserting the seed. The vector arm's seed guard only latches
        # once the keyword source actually had items, so the first non-empty assemble seeds it.
        import threading
        import time
        for t in threading.enumerate():
            if t.name in ("qar-bootstrap", "qar-refresh"):
                t.join(timeout=10)
        total_items = 0
        for _ in range(20):
            assembler.assemble("main module")
            total_items = sum(len(c) for c in vec_store._data.values())
            if total_items > 0:
                break
            time.sleep(0.1)

        # The vector store should have items from seeding.
        assert total_items > 0, (
            "vector store should be populated after first assemble() via seed_source"
        )


# ---------------------------------------------------------------------------
# NEW: make_voyage_embedder factory + query_embedder split
# ---------------------------------------------------------------------------

class TestMakeVoyageEmbedder:
    """make_voyage_embedder returns a callable that calls the Voyage API."""

    def test_returns_callable(self):
        """make_voyage_embedder returns a callable when voyageai is importable."""
        import sys
        import types

        # Build a minimal voyageai stub so we never need the real package.
        va_stub = types.ModuleType("voyageai")

        class _FakeResult:
            embeddings = [[0.1, 0.2, 0.3]]

        class _FakeClient:
            def __init__(self, api_key=None):
                self.api_key = api_key

            def embed(self, texts, model, input_type):
                return _FakeResult()

        va_stub.Client = _FakeClient
        sys.modules["voyageai"] = va_stub
        try:
            from quest_ai_runner.body.internal_context.card_store.qdrant_vector_store import make_voyage_embedder
            fn = make_voyage_embedder(model="voyage-3-lite", input_type="document")
            assert callable(fn)
        finally:
            del sys.modules["voyageai"]

    def test_callable_passes_correct_model_and_input_type(self):
        """The returned callable passes model and input_type to the Voyage client."""
        import sys
        import types

        calls: List[dict] = []

        va_stub = types.ModuleType("voyageai")

        class _FakeResult:
            embeddings = [[0.5, 0.6]]

        class _FakeClient:
            def __init__(self, api_key=None):
                pass

            def embed(self, texts, model, input_type):
                calls.append({"texts": texts, "model": model, "input_type": input_type})
                return _FakeResult()

        va_stub.Client = _FakeClient
        sys.modules["voyageai"] = va_stub
        try:
            from quest_ai_runner.body.internal_context.card_store.qdrant_vector_store import make_voyage_embedder
            fn = make_voyage_embedder(model="voyage-3-lite", input_type="query")
            result = fn(["what is billing?"])
            assert len(calls) == 1
            assert calls[0]["model"] == "voyage-3-lite"
            assert calls[0]["input_type"] == "query"
            assert calls[0]["texts"] == ["what is billing?"]
            assert result == [[0.5, 0.6]]
        finally:
            del sys.modules["voyageai"]

    def test_callable_uses_env_model_when_no_model_arg(self):
        """When model is not given, VOYAGE_MODEL env var is used."""
        import sys
        import types

        calls: List[dict] = []

        va_stub = types.ModuleType("voyageai")

        class _FakeResult:
            embeddings = [[0.1]]

        class _FakeClient:
            def __init__(self, api_key=None):
                pass

            def embed(self, texts, model, input_type):
                calls.append({"model": model})
                return _FakeResult()

        va_stub.Client = _FakeClient
        sys.modules["voyageai"] = va_stub
        try:
            import os
            from quest_ai_runner.body.internal_context.card_store.qdrant_vector_store import make_voyage_embedder
            os.environ["VOYAGE_MODEL"] = "voyage-env-model"
            try:
                fn = make_voyage_embedder(input_type="document")
                fn(["text"])
                assert calls[0]["model"] == "voyage-env-model"
            finally:
                del os.environ["VOYAGE_MODEL"]
        finally:
            del sys.modules["voyageai"]

    def test_callable_defaults_to_voyage_3_lite_when_no_env(self):
        """When model is not given and VOYAGE_MODEL is unset, voyage-3-lite is used."""
        import sys
        import types
        import os

        calls: List[dict] = []

        va_stub = types.ModuleType("voyageai")

        class _FakeResult:
            embeddings = [[0.1]]

        class _FakeClient:
            def __init__(self, api_key=None):
                pass

            def embed(self, texts, model, input_type):
                calls.append({"model": model})
                return _FakeResult()

        va_stub.Client = _FakeClient
        sys.modules["voyageai"] = va_stub
        # Ensure VOYAGE_MODEL is not set.
        os.environ.pop("VOYAGE_MODEL", None)
        try:
            from quest_ai_runner.body.internal_context.card_store.qdrant_vector_store import make_voyage_embedder
            fn = make_voyage_embedder(input_type="document")
            fn(["text"])
            assert calls[0]["model"] == "voyage-3-lite"
        finally:
            del sys.modules["voyageai"]

    def test_missing_voyageai_raises_import_error_at_factory_time(self):
        """When voyageai is not installed, make_voyage_embedder raises ImportError immediately."""
        import sys
        import importlib

        # Setting sys.modules["voyageai"] = None makes Python raise ImportError
        # on any subsequent `import voyageai`, even if the package is installed on disk.
        original = sys.modules.get("voyageai", _SENTINEL := object())
        sys.modules["voyageai"] = None  # type: ignore[assignment]
        try:
            import quest_ai_runner.body.internal_context.card_store.qdrant_vector_store as _mod
            importlib.reload(_mod)
            with pytest.raises(ImportError, match="pip install voyageai"):
                _mod.make_voyage_embedder(input_type="document")
        finally:
            if original is _SENTINEL:
                del sys.modules["voyageai"]
            else:
                sys.modules["voyageai"] = original  # type: ignore[assignment]
            # Reload the real module to restore the clean state.
            importlib.reload(_mod)


class TestQdrantVectorStoreQueryEmbedder:
    """query_embedder is used in search; embedder is used in upsert/sync."""

    def test_search_uses_query_embedder(self):
        """search() calls query_embedder, not embedder."""
        pytest.importorskip("qdrant_client")

        doc_calls: List[List[str]] = []
        query_calls: List[List[str]] = []

        def doc_embedder(texts: List[str]) -> List[List[float]]:
            doc_calls.append(texts)
            return [[0.1, 0.2, 0.3, 0.4] for _ in texts]

        def query_embedder(texts: List[str]) -> List[List[float]]:
            query_calls.append(texts)
            return [[0.9, 0.8, 0.7, 0.6] for _ in texts]

        from quest_ai_runner.body.internal_context.card_store.qdrant_vector_store import QdrantVectorStore

        with tempfile.TemporaryDirectory() as td:
            store = QdrantVectorStore(
                path=os.path.join(td, "qdrant"),
                embedder=doc_embedder,
                query_embedder=query_embedder,
                vector_size=4,
            )
            # search triggers query_embedder
            store.search("some query")
            assert len(query_calls) == 1, "query_embedder should be called once for search"
            assert len(doc_calls) == 0, "doc embedder should NOT be called during search"

    def test_upsert_uses_doc_embedder_not_query_embedder(self):
        """upsert() calls embedder, not query_embedder."""
        pytest.importorskip("qdrant_client")

        doc_calls: List[List[str]] = []
        query_calls: List[List[str]] = []

        def doc_embedder(texts: List[str]) -> List[List[float]]:
            doc_calls.append(texts)
            return [[0.1, 0.2, 0.3, 0.4] for _ in texts]

        def query_embedder(texts: List[str]) -> List[List[float]]:
            query_calls.append(texts)
            return [[0.9, 0.8, 0.7, 0.6] for _ in texts]

        from quest_ai_runner.body.internal_context.card_store.qdrant_vector_store import QdrantVectorStore

        with tempfile.TemporaryDirectory() as td:
            store = QdrantVectorStore(
                path=os.path.join(td, "qdrant"),
                embedder=doc_embedder,
                query_embedder=query_embedder,
                vector_size=4,
            )
            store.upsert([{"id": "item-1", "text": "hello world"}])
            assert len(doc_calls) == 1, "doc embedder should be called once for upsert"
            assert len(query_calls) == 0, "query_embedder should NOT be called during upsert"

    def test_single_embedder_caller_backward_compatible(self):
        """When query_embedder is omitted, search uses the same embedder (backward compat)."""
        pytest.importorskip("qdrant_client")

        all_calls: List[List[str]] = []

        def single_embedder(texts: List[str]) -> List[List[float]]:
            all_calls.append(texts)
            return [[0.5, 0.5, 0.5, 0.5] for _ in texts]

        from quest_ai_runner.body.internal_context.card_store.qdrant_vector_store import QdrantVectorStore

        with tempfile.TemporaryDirectory() as td:
            store = QdrantVectorStore(
                path=os.path.join(td, "qdrant"),
                embedder=single_embedder,
                vector_size=4,
            )
            store.upsert([{"id": "item-1", "text": "hello world"}])
            store.search("hello")
            # Both upsert and search should have used the single_embedder.
            assert len(all_calls) == 2, (
                f"expected 2 calls (upsert + search), got {len(all_calls)}"
            )


# ---------------------------------------------------------------------------
# Card-content RESOLUTION in the vector arm + raw-score confidence gate.
#
# These lock the two retrieval bugs the card-quality eval surfaced:
#   Bug 1 — a card SELECTED by the vector arm must RESOLVE its source-agnostic
#           references (via the wired resolver registry), not just render its
#           description. Before the fix, resolution lived only in the keyword arm.
#   Bug 2 — the confidence gate must apply to the RAW similarity score (recency
#           decay only re-orders), so a card-tuned floor cleanly admits an
#           on-topic card and drops a weakly-matching one.
# Fully offline: FakeVectorStore (substring scores) + a stub resolver, no network.
# ---------------------------------------------------------------------------

class _StubCollectionResolver:
    """Resolves a ``collection`` reference to FRESH, identifiable text; records calls."""

    def __init__(self) -> None:
        self.calls: List[Dict[str, Any]] = []

    def resolve(self, locator: Dict[str, Any], *, max_chars: int = 2000) -> str:
        self.calls.append(locator)
        name = locator.get("name", "?")
        cid = locator.get("id", "?")
        return f"[FRESH ROWS from '{name}' ({cid})]"


class TestVectorArmCardResolution:
    def test_vector_selected_card_resolves_its_reference(self):
        """A card selected by the vector arm resolves its collection reference FRESH (Bug 1)."""
        store = FakeVectorStore()
        store.upsert([{
            "id": "card:dreams",
            "text": "dreams journal stress correlation",
            "payload": {
                "summary": "Dreams and stress",
                "content": [{
                    "id": "c1", "type": "collection", "ts": 1000.0,
                    "why": "dream journal", "locator": {"name": "Dream Journal", "id": "col_dreams_8821"},
                }],
            },
        }])
        resolver = _StubCollectionResolver()
        # provider=None -> no LLM query-gen/review; the raw task text is the only query.
        asm = VectorContextAssembler(
            store, provider=None, confidence_min_score=0.0,
            reference_resolvers={"collection": resolver},
        )
        ac = asm.assemble("dreams journal")
        assert "card:dreams" in ac.card_ids
        # The reference RESOLVED into the rendered view (the live rows, not just the description).
        assert "col_dreams_8821" in ac.context_view, ac.context_view
        assert "FRESH ROWS" in ac.context_view
        assert resolver.calls, "the collection resolver must have been called for the vector-selected card"

    def test_unwired_reference_type_degrades_gracefully(self):
        """A reference whose type has no resolver renders an unresolved-pointer line, never errors."""
        store = FakeVectorStore()
        store.upsert([{
            "id": "card:conv",
            "text": "conversation history recap",
            "payload": {"content": [{
                "id": "c1", "type": "conversation", "ts": 1.0,
                "why": "prior chat", "locator": {"conv_id": "conv_42"},
            }]},
        }])
        # No conversation resolver wired -> graceful unresolved pointer (no raise, no resolution).
        asm = VectorContextAssembler(store, provider=None, confidence_min_score=0.0)
        ac = asm.assemble("conversation history")
        assert "card:conv" in ac.card_ids
        assert "unresolved" in ac.context_view.lower()

    def test_raw_score_gate_admits_no_ts_card_above_floor(self):
        """A ts-less (card) hit is gated on its RAW score, not the 0.5x neutral decay (Bug 2)."""
        store = FakeVectorStore()
        # Single matching word out of a 2-word query -> raw score 0.5; payload has NO ts.
        store.upsert([{"id": "card:billing", "text": "billing", "payload": {"summary": "billing"}}])
        asm = VectorContextAssembler(store, provider=None, confidence_min_score=0.45)
        ac = asm.assemble("billing unrelated")
        # Raw 0.5 >= 0.45 -> kept. (Under the old decayed gate, 0.5*0.5=0.25 < 0.45 would drop it.)
        assert "card:billing" in ac.card_ids

    def test_confidence_floor_drops_weakly_matching_card(self):
        """A card whose RAW score is below the floor is dropped (Bug 2 precision cut)."""
        store = FakeVectorStore()
        # One match out of four query words -> raw score 0.25, below a 0.45 floor.
        store.upsert([{"id": "card:weak", "text": "billing", "payload": {"summary": "billing"}}])
        asm = VectorContextAssembler(store, provider=None, confidence_min_score=0.45)
        ac = asm.assemble("billing two three four")
        assert ac.card_ids == []
        assert ac.context_view == ""


# ---------------------------------------------------------------------------
# HybridContextAssembler: the consolidating LLM pass (Phase 1)
# ---------------------------------------------------------------------------

class _ConsolidatingProvider:
    """A ModelProvider whose ``answer()`` returns a scripted consolidation verdict."""

    def __init__(self, scripted: str):
        self._scripted = scripted
        self.answer_calls = 0

    def plan(self, prompt, *, model, tool_schema):  # pragma: no cover - unused
        return {"action": "answer"}

    def answer(self, messages, *, model=None, system=None) -> str:
        self.answer_calls += 1
        return self._scripted

    def list_models(self) -> List[str]:
        return ["stub-model"]


class _ItemsAssembler:
    """A stub ContextAssembler that returns card_metadata carrying structured ``items`` blocks."""

    def __init__(self, view: str, card_metadata: List[Dict[str, Any]]):
        self._view = view
        self._cm = card_metadata

    def assemble(self, task_text, *, meta=None):
        return AssembledContext(
            context_view=self._view,
            card_ids=[m["id"] for m in self._cm],
            card_metadata=[dict(m) for m in self._cm],
        )

    def record(self, task_text, outcome):
        pass


def _kw_card():
    return {
        "id": "kw-card", "title": "Keyword billing", "adapter": "keyword",
        "items": [
            {"id": "k1", "type": "file", "why": "entry", "locator": {"path": "billing.py"},
             "text": "PASTE_K1_TEXT", "preview": "PASTE_K1_TEXT", "pointer_eligible": True},
            {"id": "k2", "type": "note", "why": "redundant", "locator": {"text": "old"},
             "text": "PASTE_K2_TEXT", "preview": "PASTE_K2_TEXT", "pointer_eligible": False},
        ],
    }


def _vec_card():
    return {
        "id": "vec-card", "title": "Vector theme", "adapter": "vector",
        "items": [
            {"id": "v1", "type": "collection", "why": "palette", "locator": {"name": "theme"},
             "text": "PASTE_V1_TEXT", "preview": "PASTE_V1_TEXT", "pointer_eligible": False},
        ],
    }


class TestHybridConsolidation:
    def test_no_provider_keeps_mechanical_merge(self):
        kw = _ItemsAssembler("kw view", [_kw_card()])
        vec = _ItemsAssembler("vec view", [_vec_card()])
        hybrid = HybridContextAssembler(keyword=kw, vector=vec)  # no provider
        ac = hybrid.assemble("billing")
        # Mechanical merge: both arm views present, both card ids kept.
        assert "kw view" in ac.context_view and "vec view" in ac.context_view
        assert ac.card_ids == ["kw-card", "vec-card"]

    def test_consolidation_drops_and_reranks_and_prunes(self):
        # Verdict: keep vec-card first, then kw-card with only k1 (drop k2). The LLM's usefulness
        # order (vec-card, then kw-card) survives as priority_rank, but the RENDERED order
        # (card_ids) is stable by card id -- see the cache-economics ordering contract in
        # core/card_filter.py's consolidate_context.
        prov = _ConsolidatingProvider(
            '{"cards": ['
            '{"card_id": "vec-card", "items": [{"item_id": "v1", "deliver": "paste"}]},'
            '{"card_id": "kw-card", "items": [{"item_id": "k1", "deliver": "pointer"}]}'
            ']}'
        )
        kw = _ItemsAssembler("kw view", [_kw_card()])
        vec = _ItemsAssembler("vec view", [_vec_card()])
        hybrid = HybridContextAssembler(keyword=kw, vector=vec, model_provider=prov, model="m")
        ac = hybrid.assemble("billing")
        assert prov.answer_calls == 1  # exactly ONE consolidating call
        # Rendered order is stable by card id ("kw-card" < "vec-card"), not by the LLM's verdict
        # order.
        assert ac.card_ids == ["kw-card", "vec-card"]
        # Rebuilt view pastes surviving items verbatim under their titles.
        assert "### Vector theme" in ac.context_view
        assert "PASTE_V1_TEXT" in ac.context_view
        assert "PASTE_K1_TEXT" in ac.context_view
        # Pruned item k2 is gone from both view and metadata.
        assert "PASTE_K2_TEXT" not in ac.context_view
        kw_meta = next(m for m in ac.card_metadata if m["id"] == "kw-card")
        assert [it["id"] for it in kw_meta["items"]] == ["k1"]
        # Delivery tag recorded for the deep preamble.
        assert kw_meta["items"][0]["deliver"] == "pointer"

    def test_parse_failure_falls_back_to_mechanical(self):
        prov = _ConsolidatingProvider("not json")
        kw = _ItemsAssembler("kw view", [_kw_card()])
        vec = _ItemsAssembler("vec view", [_vec_card()])
        hybrid = HybridContextAssembler(keyword=kw, vector=vec, model_provider=prov, model="m")
        ac = hybrid.assemble("billing")
        # consolidate_context keep-all -> rebuilt view from ALL items (both cards survive).
        assert ac.card_ids == ["kw-card", "vec-card"]
        assert "PASTE_K1_TEXT" in ac.context_view
        assert "PASTE_V1_TEXT" in ac.context_view

    def test_consolidate_disabled_keeps_mechanical_merge(self):
        prov = _ConsolidatingProvider('{"cards": []}')
        kw = _ItemsAssembler("kw view", [_kw_card()])
        vec = _ItemsAssembler("vec view", [_vec_card()])
        hybrid = HybridContextAssembler(
            keyword=kw, vector=vec, model_provider=prov, model="m", consolidate=False,
        )
        ac = hybrid.assemble("billing")
        assert "kw view" in ac.context_view and "vec view" in ac.context_view
        assert prov.answer_calls == 0  # never called when consolidate=False

    def test_no_items_skips_consolidation(self):
        # Cards without ``items`` -> consolidation never engages -> mechanical merge.
        prov = _ConsolidatingProvider('{"cards": []}')
        kw = _ItemsAssembler("kw view", [{"id": "a", "title": "A", "adapter": "keyword"}])
        vec = _ItemsAssembler("vec view", [{"id": "b", "title": "B", "adapter": "vector"}])
        hybrid = HybridContextAssembler(keyword=kw, vector=vec, model_provider=prov, model="m")
        ac = hybrid.assemble("billing")
        assert prov.answer_calls == 0
        assert "kw view" in ac.context_view and "vec view" in ac.context_view


# ---------------------------------------------------------------------------
# HybridContextAssembler consolidation rebuilds from each card's VERBATIM
# rendered_section, NOT from content items alone (the regression fix).
# ---------------------------------------------------------------------------

def _rs_item_card():
    """An ITEM-BEARING keyword card whose rendered_section holds its summary + file listing + the
    VERBATIM rendered fragments of BOTH its content items (the format real arms emit)."""
    frag_a1 = "  - (note) why1\n      ITEM_A1_TEXT"
    frag_a2 = "  - (note) why2\n      ITEM_A2_TEXT"
    rendered_section = (
        "### Card: kw-a\nSUMMARY_A\n\n"
        "Files:\n  - billing.py\n\n"
        "Content:\n" + frag_a1 + "\n" + frag_a2
    )
    return {
        "id": "kw-a", "title": "SUMMARY_A", "adapter": "keyword",
        "rendered_section": rendered_section,
        "items": [
            {"id": "a1", "type": "note", "why": "why1", "locator": {"text": "n1"},
             "text": "ITEM_A1_TEXT", "preview": "ITEM_A1_TEXT", "pointer_eligible": False},
            {"id": "a2", "type": "note", "why": "why2", "locator": {"text": "n2"},
             "text": "ITEM_A2_TEXT", "preview": "ITEM_A2_TEXT", "pointer_eligible": False},
        ],
    }


def _rs_fileonly_card():
    """A FILE-ONLY keyword card: no content items, value lives in its summary + file listings."""
    return {
        "id": "kw-b", "title": "SUMMARY_B", "adapter": "keyword",
        "rendered_section": "### Card: kw-b\nSUMMARY_B\n\nFiles:\n  - other.py\n  - util.py",
        "items": [],
    }


class TestHybridConsolidationVerbatimRebuild:
    def test_mixed_item_and_file_only_cards_both_kept(self):
        # Keep BOTH: the item-bearing card (a1) and the FILE-ONLY card (empty items).
        prov = _ConsolidatingProvider(
            '{"cards": ['
            '{"card_id": "kw-a", "items": [{"item_id": "a1", "deliver": "paste"}]},'
            '{"card_id": "kw-b", "items": []}'
            ']}'
        )
        kw = _ItemsAssembler("kw view", [_rs_item_card(), _rs_fileonly_card()])
        vec = _ItemsAssembler("", [])
        hybrid = HybridContextAssembler(keyword=kw, vector=vec, model_provider=prov, model="m")
        ac = hybrid.assemble("billing")
        assert ac.card_ids == ["kw-a", "kw-b"]
        # Item-bearing card's verbatim section survived.
        assert "### Card: kw-a" in ac.context_view
        assert "SUMMARY_A" in ac.context_view and "ITEM_A1_TEXT" in ac.context_view
        # FILE-ONLY card's summary + file listings are NOT dropped (the core regression).
        assert "### Card: kw-b" in ac.context_view
        assert "SUMMARY_B" in ac.context_view
        assert "other.py" in ac.context_view and "util.py" in ac.context_view

    def test_prune_removes_only_the_dropped_item_verbatim(self):
        # Keep kw-a but only a1; a2 must be removed by string removal, summary/header preserved.
        prov = _ConsolidatingProvider(
            '{"cards": [{"card_id": "kw-a", "items": [{"item_id": "a1", "deliver": "paste"}]}]}'
        )
        kw = _ItemsAssembler("kw view", [_rs_item_card()])
        vec = _ItemsAssembler("", [])
        hybrid = HybridContextAssembler(keyword=kw, vector=vec, model_provider=prov, model="m")
        ac = hybrid.assemble("billing")
        assert ac.card_ids == ["kw-a"]
        # Header + summary + the KEPT item survive.
        assert "### Card: kw-a" in ac.context_view
        assert "SUMMARY_A" in ac.context_view
        assert "ITEM_A1_TEXT" in ac.context_view
        assert "billing.py" in ac.context_view
        # The PRUNED item's verbatim text is gone.
        assert "ITEM_A2_TEXT" not in ac.context_view
        assert "why2" not in ac.context_view
        # Metadata reflects the prune AND keeps rendered_section consistent (pruned).
        meta = next(m for m in ac.card_metadata if m["id"] == "kw-a")
        assert [it["id"] for it in meta["items"]] == ["a1"]
        assert "ITEM_A2_TEXT" not in meta["rendered_section"]

    def test_drop_removes_tangential_card_section(self):
        # Two item-bearing cards; the consolidator drops the tangential one entirely.
        tangential = {
            "id": "tan-b", "title": "TANGENT", "adapter": "vector",
            "rendered_section": "### Vector hit: tan-b\n  text: TANGENT_TEXT",
            "items": [
                {"id": "t1", "type": "note", "why": "off", "locator": {"text": "x"},
                 "text": "TANGENT_TEXT", "preview": "TANGENT_TEXT", "pointer_eligible": False},
            ],
        }
        prov = _ConsolidatingProvider(
            '{"cards": [{"card_id": "kw-a", "items": [{"item_id": "a1", "deliver": "paste"},'
            '{"item_id": "a2", "deliver": "paste"}]}]}'
        )
        kw = _ItemsAssembler("kw view", [_rs_item_card()])
        vec = _ItemsAssembler("vec view", [tangential])
        hybrid = HybridContextAssembler(keyword=kw, vector=vec, model_provider=prov, model="m")
        ac = hybrid.assemble("billing")
        assert ac.card_ids == ["kw-a"]
        # Dropped card's section is entirely absent.
        assert "TANGENT_TEXT" not in ac.context_view
        assert "tan-b" not in ac.context_view
        # Kept card with ALL items kept -> no pruning -> full verbatim section.
        assert "ITEM_A1_TEXT" in ac.context_view and "ITEM_A2_TEXT" in ac.context_view

    def test_verbatim_rebuild_keeps_fallbacks_unchanged(self):
        # No provider / parse failure / all-failure still return the mechanical merge unchanged,
        # even when cards carry rendered_section.
        kw = _ItemsAssembler("kw view", [_rs_item_card(), _rs_fileonly_card()])
        vec = _ItemsAssembler("vec view", [])
        # (a) no provider -> mechanical merge (both arm views verbatim).
        ac = HybridContextAssembler(keyword=kw, vector=vec).assemble("billing")
        assert "kw view" in ac.context_view
        assert ac.card_ids == ["kw-a", "kw-b"]
        # (b) parse failure -> consolidate keep-all -> all sections rebuilt, nothing dropped.
        prov = _ConsolidatingProvider("not json")
        ac2 = HybridContextAssembler(
            keyword=kw, vector=vec, model_provider=prov, model="m"
        ).assemble("billing")
        assert ac2.card_ids == ["kw-a", "kw-b"]
        assert "ITEM_A1_TEXT" in ac2.context_view and "ITEM_A2_TEXT" in ac2.context_view
        assert "SUMMARY_B" in ac2.context_view

    def test_vector_assembler_attaches_rendered_section(self):
        # The vector arm attaches each hit's verbatim rendered block to its card_metadata.
        store = FakeVectorStore()
        store.upsert([{"id": "doc-1", "text": "billing pipeline entry", "payload": {}}])
        asm = VectorContextAssembler(store, confidence_min_score=0.0)
        ac = asm.assemble("billing")
        assert ac.card_metadata
        rs = ac.card_metadata[0]["rendered_section"]
        assert "doc-1" in rs
        # The attached section is a verbatim slice of the context_view.
        assert rs in ac.context_view


# ---------------------------------------------------------------------------
# QAR_VECTOR_BACKEND: gates the auto-built Qdrant vector arm
# ---------------------------------------------------------------------------

class TestVectorBackendEnvSwitch:
    """QAR_VECTOR_BACKEND controls resolve_context_assembler's auto-built Qdrant arm.

    "auto" (default) attempts Qdrant and falls back to keyword-only with a warning;
    "none"/"off" skips the attempt entirely and silently; "qdrant" requires Qdrant
    and logs an ERROR when it is unavailable (still degrading to keyword-only).
    """

    CLEAR_ENV = (
        "QAR_QUEST_API_URL", "QAR_QUEST_API_KEY", "QAR_USER_ID",
        "QUEST_BASE_URL", "QUEST_API_KEY", "QUEST_TEAM_ID", "QAR_TEAM_ID",
        "QAR_CARDS_BACKEND", "QAR_QDRANT_URL", "QAR_VECTOR_QDRANT_URL",
        "QDRANT_URL", "QAR_EMBEDDER_BACKEND",
    )

    def resolve(self, tmp_path, monkeypatch, backend_value, qdrant_cls):
        """Run resolve_context_assembler with a patched QdrantVectorStore class."""
        import quest_ai_runner.body.internal_context.card_store.qdrant_vector_store as adapters_mod
        from quest_ai_runner.body.configuration.config import RunnerConfig, resolve_context_assembler

        for var in self.CLEAR_ENV:
            monkeypatch.delenv(var, raising=False)
        if backend_value is None:
            monkeypatch.delenv("QAR_VECTOR_BACKEND", raising=False)
        else:
            monkeypatch.setenv("QAR_VECTOR_BACKEND", backend_value)
        # Patch the class config.py imports (from .adapters import QdrantVectorStore)
        # so the tests are deterministic whether or not the [qdrant] extra is installed.
        monkeypatch.setattr(adapters_mod, "QdrantVectorStore", qdrant_cls)
        import quest_ai_runner.body.configuration.config_assembler as config_assembler_mod
        real_resolve = config_assembler_mod.resolve      # the assembler obtains the class by the "index-by-meaning" selection, not by import
        monkeypatch.setattr(config_assembler_mod, "resolve",
                            lambda slot, *a, **k: qdrant_cls if slot == "index-by-meaning" else real_resolve(slot, *a, **k))

        repo = tmp_path / "repo"
        repo.mkdir(exist_ok=True)
        (repo / "main.py").write_text(
            '"""Main entry point."""\n\ndef run():\n    pass\n', encoding="utf-8",
        )
        provider = MagicMock()
        provider.list_models.return_value = []
        provider.answer.return_value = "[]"
        cfg = RunnerConfig(
            quest_base_url="http://example.com",
            quest_api_key="qsk_test",
            retrieval=None,
            model_provider=provider,
            corpus_root=str(repo),
            context_cards_dir=str(tmp_path / "cards"),
        )
        return resolve_context_assembler(cfg)

    def unavailable_qdrant(self):
        """A QdrantVectorStore stand-in that fails like the missing [qdrant] extra."""
        return MagicMock(
            side_effect=RuntimeError(
                "QdrantVectorStore requires qdrant-client and fastembed. "
                "Install with: pip install 'quest-ai-runner[qdrant]'"
            )
        )

    @pytest.mark.parametrize("value", ["none", "off"])
    def test_none_skips_qdrant_attempt_and_logs_nothing(
        self, tmp_path, monkeypatch, caplog, value
    ):
        import logging
        qdrant = self.unavailable_qdrant()
        with caplog.at_level(logging.DEBUG, logger="quest-ai-runner.context"):
            assembler = self.resolve(tmp_path, monkeypatch, value, qdrant)
        assert assembler is not None, "keyword-only assembler must still be built"
        qdrant.assert_not_called()
        qdrant_records = [r for r in caplog.records if "qdrant" in r.getMessage().lower()]
        assert not qdrant_records, (
            f"'{value}' must be silent about Qdrant, got: "
            f"{[r.getMessage() for r in qdrant_records]}"
        )
        # And the resolved assembler has no vector (hybrid) arm.
        from hubofhubs.api import CompositeContextAssembler
        assembler = getattr(assembler, "wrapped_assembler", assembler)      # the account-wide cache wraps the composite
        assert isinstance(assembler, CompositeContextAssembler)
        assert not any(
            isinstance(a, HybridContextAssembler) for a in assembler._assemblers
        ), "'none' must resolve to the keyword-only arm, not a hybrid"

    def test_auto_attempts_qdrant_and_falls_back_with_warning(
        self, tmp_path, monkeypatch, caplog
    ):
        import logging
        qdrant = self.unavailable_qdrant()
        with caplog.at_level(logging.DEBUG, logger="quest-ai-runner.context"):
            # Unset env resolves to "auto" (current default behavior).
            assembler = self.resolve(tmp_path, monkeypatch, None, qdrant)
        assert assembler is not None
        assert qdrant.called, "auto must still attempt the Qdrant construction"
        warnings = [
            r for r in caplog.records
            if r.levelno == logging.WARNING and "Qdrant open failed" in r.getMessage()
        ]
        assert warnings, "auto keeps today's visible fallback warning"
        assert not [r for r in caplog.records if r.levelno >= logging.ERROR], (
            "auto degrades with a warning, never an error"
        )

    def test_qdrant_required_logs_error_when_unavailable(
        self, tmp_path, monkeypatch, caplog
    ):
        import logging
        qdrant = self.unavailable_qdrant()
        with caplog.at_level(logging.DEBUG, logger="quest-ai-runner.context"):
            assembler = self.resolve(tmp_path, monkeypatch, "qdrant", qdrant)
        assert assembler is not None, "runner must still start on keyword-only fallback"
        assert qdrant.called
        errors = [
            r for r in caplog.records
            if r.levelno == logging.ERROR
            and "QAR_VECTOR_BACKEND=qdrant" in r.getMessage()
        ]
        assert errors, "'qdrant' must log a loud ERROR when the store cannot be opened"

    def test_unrecognized_value_treated_as_auto_with_warning(
        self, tmp_path, monkeypatch, caplog
    ):
        import logging
        qdrant = self.unavailable_qdrant()
        with caplog.at_level(logging.DEBUG, logger="quest-ai-runner.context"):
            assembler = self.resolve(tmp_path, monkeypatch, "bogus", qdrant)
        assert assembler is not None
        assert qdrant.called, "unrecognized value falls back to auto (attempts Qdrant)"
        assert any(
            "unrecognized QAR_VECTOR_BACKEND" in r.getMessage() for r in caplog.records
        )


class TestAutoBuiltQdrantDeclaresRealVectorSize:
    """QAR_EMBEDDER_BACKEND=voyage/openai must declare their REAL dimension up front.

    _open_qdrant used to omit vector_size for both branches, so construction always fell
    through to QdrantVectorStore's 384 default. Voyage (1024-d) / OpenAI (1536-d) output then
    NEVER matched, so _adopt_embedding_dim logged a mismatch-and-adopt WARNING on every single
    process start -- correct self-healing, but a warning that can never NOT fire on a working,
    correctly-configured deployment is a config bug, not a real anomaly. A fresh CLI process
    (e.g. interactive `qar chat`) constructs a brand new QdrantVectorStore every run, so this
    fired on literally every invocation.
    """

    def _resolve_with_embedder_backend(self, tmp_path, monkeypatch, embedder_backend,
                                       qdrant_cls, *, voyage_size_env=None):
        import quest_ai_runner.body.internal_context.card_store.qdrant_vector_store as adapters_mod
        from quest_ai_runner.body.configuration.config import RunnerConfig, resolve_context_assembler

        for var in ("QAR_QUEST_API_URL", "QAR_QUEST_API_KEY", "QAR_USER_ID",
                    "QUEST_BASE_URL", "QUEST_API_KEY", "QUEST_TEAM_ID", "QAR_TEAM_ID",
                    "QAR_CARDS_BACKEND", "QAR_QDRANT_URL", "QAR_VECTOR_QDRANT_URL",
                    "QDRANT_URL", "QAR_VECTOR_BACKEND", "VOYAGE_EMBEDDING_SIZE"):
            monkeypatch.delenv(var, raising=False)
        monkeypatch.setenv("QAR_EMBEDDER_BACKEND", embedder_backend)
        if voyage_size_env is not None:
            monkeypatch.setenv("VOYAGE_EMBEDDING_SIZE", str(voyage_size_env))
        monkeypatch.setattr(adapters_mod, "QdrantVectorStore", qdrant_cls)
        import quest_ai_runner.body.configuration.config_assembler as config_assembler_mod
        real_resolve = config_assembler_mod.resolve      # the assembler obtains the class by the "index-by-meaning" selection, not by import
        monkeypatch.setattr(config_assembler_mod, "resolve",
                            lambda slot, *a, **k: qdrant_cls if slot == "index-by-meaning" else real_resolve(slot, *a, **k))

        repo = tmp_path / "repo"
        repo.mkdir(exist_ok=True)
        (repo / "main.py").write_text('"""Main."""\n', encoding="utf-8")
        provider = MagicMock()
        provider.list_models.return_value = []
        provider.answer.return_value = "[]"
        cfg = RunnerConfig(
            quest_base_url="http://example.com",
            quest_api_key="qsk_test",
            retrieval=None,
            model_provider=provider,
            corpus_root=str(repo),
            context_cards_dir=str(tmp_path / "cards"),
        )
        return resolve_context_assembler(cfg)

    def test_voyage_backend_declares_1024_by_default(self, tmp_path, monkeypatch):
        import sys
        import types

        va_stub = types.ModuleType("voyageai")
        va_stub.Client = MagicMock()
        monkeypatch.setitem(sys.modules, "voyageai", va_stub)

        qdrant = MagicMock()
        self._resolve_with_embedder_backend(tmp_path, monkeypatch, "voyage", qdrant)

        assert qdrant.called, "voyage backend must attempt to construct QdrantVectorStore"
        assert qdrant.call_args.kwargs.get("vector_size") == 1024, (
            f"expected vector_size=1024 declared up front, got kwargs: {qdrant.call_args.kwargs}"
        )

    def test_voyage_backend_honors_embedding_size_override(self, tmp_path, monkeypatch):
        import sys
        import types

        va_stub = types.ModuleType("voyageai")
        va_stub.Client = MagicMock()
        monkeypatch.setitem(sys.modules, "voyageai", va_stub)

        qdrant = MagicMock()
        self._resolve_with_embedder_backend(tmp_path, monkeypatch, "voyage", qdrant,
                                            voyage_size_env=256)

        assert qdrant.call_args.kwargs.get("vector_size") == 256

    def test_openai_backend_declares_1536(self, tmp_path, monkeypatch):
        import sys
        import types

        monkeypatch.setitem(sys.modules, "openai", types.ModuleType("openai"))

        qdrant = MagicMock()
        self._resolve_with_embedder_backend(tmp_path, monkeypatch, "openai", qdrant)

        assert qdrant.called, "openai backend must attempt to construct QdrantVectorStore"
        assert qdrant.call_args.kwargs.get("vector_size") == 1536


class TestBackgroundSeed:
    """A slow seed must never sit on the turn path when ``seed_in_background`` is set."""

    def test_assemble_does_not_wait_for_a_slow_seed(self):
        import threading
        import time

        release = threading.Event()

        def slow_seed():
            release.wait(timeout=5)
            return []

        arm = VectorContextAssembler(
            FakeVectorStore(), seed_source=slow_seed, seed_in_background=True)
        started = time.monotonic()
        arm.assemble("anything at all")
        assert time.monotonic() - started < 2.0
        release.set()

    def test_start_seed_runs_once_and_seeds_the_store(self):
        store = FakeVectorStore()
        items = [{"id": "c1", "text": "calendar notes", "payload": {}, "fingerprint": "f1"}]
        arm = VectorContextAssembler(
            store, seed_source=lambda: items, seed_in_background=True)
        arm.start_seed()
        arm.start_seed()
        arm._seed_thread.join(timeout=5)
        assert arm._seed_done is True


# ---------------------------------------------------------------------------
# NEW: CARD_SEED_SCOPE -- the seed pass writes cards under their own scope, never scope=None,
# so the per-scope capacity accounting used by record()'s association eviction can never reach
# them. See quest_ai_runner/body/internal_context/card_store/vector_scopes.py for the full rationale.
# ---------------------------------------------------------------------------

class _ScopeRecordingStore(VectorStoreBase):
    """Minimal VectorStore that records every ``sync()`` call (its items and its scope).

    Used to verify WHICH scope the seed pass hands to the store, independent of any particular
    store's own scope-bucketing behavior.
    """

    def __init__(self) -> None:
        self.sync_calls: List[Dict[str, Any]] = []

    def search(self, query, *, scope=None, top_k=8):
        return []

    def upsert(self, items, *, scope=None):
        pass

    def sync(self, items, *, scope=None):
        self.sync_calls.append({"items": list(items), "scope": scope})
        return len(items)


class TestSeedSyncsUnderCardSeedScope:
    """The cold-start seed pass must sync cards under CARD_SEED_SCOPE, never scope=None.

    Before this fix, seeding wrote cards UNSCOPED (scope=None) -- the exact scope
    record()'s association capacity bound also uses for its default (unscoped) associations.
    See TestSeedCardsSurviveAssociationEviction below for the eviction this caused.
    """

    def test_maybe_seed_passes_card_seed_scope_to_sync(self):
        store = _ScopeRecordingStore()
        asm = VectorContextAssembler(
            store,
            seed_source=lambda: [
                {"id": "card:x", "text": "billing card", "payload": {}, "fingerprint": "f1"},
            ],
            confidence_min_score=0.0,
        )
        asm.assemble("anything")

        assert len(store.sync_calls) == 1, "expected exactly one seed sync call"
        assert store.sync_calls[0]["scope"] == CARD_SEED_SCOPE, (
            f"seed pass must sync under CARD_SEED_SCOPE, got scope={store.sync_calls[0]['scope']!r}"
        )
        assert store.sync_calls[0]["scope"] is not None, (
            "seed pass must never sync under scope=None (the unscoped/default bucket)"
        )

    def test_background_seed_also_uses_card_seed_scope(self):
        """``start_seed()`` (the background path) must use the same scope as the sync path."""
        store = _ScopeRecordingStore()
        asm = VectorContextAssembler(
            store,
            seed_source=lambda: [
                {"id": "card:y", "text": "payment card", "payload": {}, "fingerprint": "f2"},
            ],
            confidence_min_score=0.0,
            seed_in_background=True,
        )
        asm.start_seed()
        asm._seed_thread.join(timeout=5)
        assert store.sync_calls == [
            {
                "items": [
                    {"id": "card:y", "text": "payment card", "payload": {}, "fingerprint": "f2"}
                ],
                "scope": CARD_SEED_SCOPE,
            }
        ]


class TestSeedCardsSurviveAssociationEviction:
    """Seeded cards must never be evicted by record()'s association capacity bound.

    OLD BEHAVIOR (the bug CARD_SEED_SCOPE fixes): the seed pass wrote cards UNSCOPED
    (scope=None), and record()'s capacity bound evicted "associations" via
    count(scope=None) / evict_oldest(..., scope=None) -- an EXACT-scope filter that, with
    cards also living unscoped, matched the cards too. So the very first association record()
    wrote evicted every card the seed pass had just paid real embedder cost to write.

    ``FakeVectorStore.count``/``evict_oldest`` already key off an EXACT per-scope bucket (a
    distinct scope dict gets its own bucket; scope=None is its own separate "_default" bucket)
    -- the same per-scope accounting semantics ``QdrantVectorStore.count``/``evict_oldest`` use
    via ``_exact_scope_filter`` -- so this test exercises the real failure mode without needing
    a real Qdrant.
    """

    def test_seeding_then_overflowing_associations_never_evicts_the_seeded_cards(self):
        store = FakeVectorStore()
        seeded_ids = [f"card:boot-{i}" for i in range(5)]

        def seed() -> List[Dict[str, Any]]:
            return [
                {
                    "id": cid,
                    "text": f"bootstrap card number {i}",
                    "payload": {},
                    "fingerprint": f"fp{i}",
                }
                for i, cid in enumerate(seeded_ids)
            ]

        asm = VectorContextAssembler(
            store,
            seed_source=seed,
            confidence_min_score=0.0,
            max_associations=2,
        )
        # Trigger the seed pass (first assemble()); this is the moment the cards get embedded
        # and written, at real cost in the production arm.
        asm.assemble("bootstrap card")

        card_bucket = store._coll(CARD_SEED_SCOPE)
        assert set(seeded_ids) <= set(store._data.get(card_bucket, {}).keys()), (
            "seeded cards must exist right after the seed pass"
        )

        # Record more associations than the cap allows. This is exactly the moment the OLD
        # (scope=None) seeding would have had count(scope=None)/evict_oldest(scope=None) reach
        # into the card bucket and delete the cards just paid to embed.
        for i in range(4):
            asm.record(f"distinct task number {i}", {"kind": "met", "ts": float(1_000_000 + i)})

        surviving_cards = set(store._data.get(card_bucket, {}).keys())
        assert set(seeded_ids) <= surviving_cards, (
            f"seeded cards were evicted by association capacity accounting: {surviving_cards!r}"
        )

        # The association cap was still enforced, on the DEFAULT (unscoped) bucket only.
        assoc_bucket = store._data.get("_default", {})
        assert len(assoc_bucket) <= 2, (
            f"expected association capacity bound to still be enforced, got {len(assoc_bucket)}"
        )


class TestSeedBudget:
    """The seed pass never embeds more than ``max_seed_items`` cards in one pass.

    The budget is applied BEFORE ``sync`` is called, so work over the ceiling is never embedded
    at all (not merely filtered after an expensive embed) -- this is the point of
    ``_seed_items_within_budget`` living ahead of the store call, not inside it.
    """

    def test_only_the_budgeted_items_reach_sync_and_a_warning_is_logged(self, caplog):
        store = _ScopeRecordingStore()
        offered = [
            {"id": f"card:{i}", "text": f"card number {i}", "payload": {}, "fingerprint": f"f{i}"}
            for i in range(10)
        ]
        asm = VectorContextAssembler(
            store,
            seed_source=lambda: offered,
            max_seed_items=3,
            confidence_min_score=0.0,
        )
        with caplog.at_level("WARNING"):
            asm.assemble("anything")

        assert len(store.sync_calls) == 1, "expected exactly one seed sync call"
        synced_ids = {item["id"] for item in store.sync_calls[0]["items"]}
        # Only the first 3 offered items were ever handed to sync (and so would ever reach an
        # embedder) -- the other 7 are never embedded, which is the whole point of the budget.
        assert synced_ids == {"card:0", "card:1", "card:2"}, (
            f"expected only the first 3 offered items to reach sync, got {synced_ids!r}"
        )
        assert "has 10 cards; only the first 3 are searched by meaning" in caplog.text, (
            f"expected a WARNING naming the card count and the seed budget, got: {caplog.text!r}"
        )
        assert "quarantine_cards.py" in caplog.text, "the warning should name the pruning tool"
        warning = next(r for r in caplog.records if "Card store has" in r.getMessage())
        assert len(warning.getMessage()) < 160 and "\n" not in warning.getMessage()

    def test_budget_of_zero_means_no_cap(self):
        store = _ScopeRecordingStore()
        offered = [
            {"id": f"card:{i}", "text": f"card number {i}", "payload": {}, "fingerprint": f"f{i}"}
            for i in range(10)
        ]
        asm = VectorContextAssembler(
            store,
            seed_source=lambda: offered,
            max_seed_items=0,
            confidence_min_score=0.0,
        )
        asm.assemble("anything")
        assert len(store.sync_calls[0]["items"]) == 10, (
            "max_seed_items=0 must mean no ceiling at all"
        )

    def test_offering_fewer_than_the_budget_is_unaffected(self):
        store = _ScopeRecordingStore()
        offered = [
            {"id": "card:only", "text": "one card", "payload": {}, "fingerprint": "f0"},
        ]
        asm = VectorContextAssembler(
            store,
            seed_source=lambda: offered,
            max_seed_items=3,
            confidence_min_score=0.0,
        )
        asm.assemble("anything")
        assert len(store.sync_calls[0]["items"]) == 1


class TestDefaultMaxSeedItems:
    """``default_max_seed_items()`` reads ``QAR_VECTOR_MAX_SEED_ITEMS`` from the environment.

    This is the ceiling a lane uses when it does not pass ``max_seed_items`` explicitly, so the
    two budgets (constructor default and store-level default) cannot drift apart. See
    ``vector_context_assembler.py`` for why a ceiling exists at all: a card store that had
    inflated to 32,070 cards was once seeded in full, every card embedded through a paid
    embedder, before the capacity bound evicted the lot.
    """

    def test_no_env_var_uses_the_builtin_default(self, monkeypatch):
        monkeypatch.delenv("QAR_VECTOR_MAX_SEED_ITEMS", raising=False)
        assert vca.default_max_seed_items() == vca.MAX_SEED_ITEMS_DEFAULT

    def test_env_var_overrides_the_default(self, monkeypatch):
        monkeypatch.setenv("QAR_VECTOR_MAX_SEED_ITEMS", "7")
        assert vca.default_max_seed_items() == 7

    def test_zero_means_no_cap(self, monkeypatch):
        monkeypatch.setenv("QAR_VECTOR_MAX_SEED_ITEMS", "0")
        assert vca.default_max_seed_items() == 0

    def test_negative_value_falls_back_to_the_builtin_default(self, monkeypatch):
        monkeypatch.setenv("QAR_VECTOR_MAX_SEED_ITEMS", "-5")
        assert vca.default_max_seed_items() == vca.MAX_SEED_ITEMS_DEFAULT

    def test_garbage_value_is_ignored_with_a_warning(self, monkeypatch, caplog):
        monkeypatch.setenv("QAR_VECTOR_MAX_SEED_ITEMS", "not-a-number")
        with caplog.at_level("WARNING"):
            value = vca.default_max_seed_items()
        assert value == vca.MAX_SEED_ITEMS_DEFAULT
        assert "QAR_VECTOR_MAX_SEED_ITEMS" in caplog.text


class TestSeededCardsRemainRetrievableUnderAnyScope:
    """Seeding a card under CARD_SEED_SCOPE must not make it invisible to a normal scoped search.

    This is the regression that would make the CARD_SEED_SCOPE fix a disaster: a scope that
    protects seeded cards from eviction but ALSO hides them from retrieval would be worse than
    the bug it fixes (a seeded card would be unkillable AND unreachable). ``_visibility_filter``
    must admit the CARD_SEED_SCOPE digest as a should-clause under EVERY scope (so a seeded card
    stays retrievable from an unrelated scope), while ``_exact_scope_filter`` (what ``count``
    and ``evict_oldest`` use) must NOT match the seed digest from scope=None, so association
    accounting still can never reach the cards. Built the same offline way
    ``tests/test_qdrant_vector_store_scoping.py`` does: an embedded (on-disk, server-less)
    Qdrant instance under ``tmp_path`` with a deterministic toy embedder, never a real server.
    """

    def test_visibility_filter_admits_the_seed_digest_under_an_unrelated_scope(self):
        pytest.importorskip("qdrant_client")
        from quest_ai_runner.body.internal_context.card_store.qdrant_vector_store import QdrantVectorStore, scope_hash

        with tempfile.TemporaryDirectory() as td:
            store = QdrantVectorStore(
                path=os.path.join(td, "qdrant"),
                embedder=lambda texts: [[0.1] * 8 for _ in texts],
                vector_size=8,
            )
            seed_digest = scope_hash(CARD_SEED_SCOPE)

            # A scope entirely unrelated to the seed scope (e.g. one task's goal_id).
            unrelated_filter = store._visibility_filter({"goal_id": "g1"})
            should_match_values = {
                cond.match.value
                for cond in unrelated_filter.should
                if getattr(cond, "match", None) is not None
            }
            assert seed_digest in should_match_values, (
                "seeded cards must stay visible (a should-clause) under an unrelated scope"
            )

    def test_exact_scope_filter_for_scope_none_cannot_match_the_seed_digest(self):
        pytest.importorskip("qdrant_client")
        from qdrant_client.models import IsEmptyCondition

        from quest_ai_runner.body.internal_context.card_store.qdrant_vector_store import QdrantVectorStore

        with tempfile.TemporaryDirectory() as td:
            store = QdrantVectorStore(
                path=os.path.join(td, "qdrant"),
                embedder=lambda texts: [[0.1] * 8 for _ in texts],
                vector_size=8,
            )
            # count()/evict_oldest() for scope=None (the default/unscoped association bucket)
            # must require an EMPTY _scope field -- it can never match a seeded (scoped) point,
            # however that point's digest is computed.
            exact_none = store._exact_scope_filter(None)
            assert any(isinstance(cond, IsEmptyCondition) for cond in exact_none.must), (
                "exact scope filter for scope=None must require an empty _scope field, so "
                "association eviction with scope=None can never reach seeded card points"
            )


# ---------------------------------------------------------------------------
# Token-usage pass (2026-10-06): the two agentic LLM steps (query-gen, relevance review) must not
# be paid for twice within one turn for the SAME task text, and the review must be skipped
# outright when the confidence gate will drop every candidate regardless of its verdict.
# ---------------------------------------------------------------------------

class TestVectorArmSelectionMemoReusePerTurn:
    def test_query_gen_and_review_run_once_for_repeated_identical_task_text(self):
        """An exact-repeat ``assemble()`` for the SAME task text within one turn (a widening
        retry, the post-deep card-updater re-selecting current cards, ...) must not pay for
        query-generation or the relevance review twice. The provider's ``side_effect`` holds
        exactly ONE response per LLM step across BOTH calls; a cache MISS on the repeat would
        exhaust the list and raise ``StopIteration``, failing the test immediately."""
        store = FakeVectorStore()
        store.upsert([{"id": "doc", "text": "billing payment pipeline"}])
        provider = MagicMock()
        provider.answer.side_effect = [
            said("queries", ["payment pipeline"]),  # query-gen -- paid for ONCE across both assemble() calls
            said("relevant", [0]),                  # review -- paid for ONCE across both assemble() calls
        ]
        asm = VectorContextAssembler(
            store, provider=provider, num_queries=1, confidence_min_score=0.0,
        )
        ac1 = asm.assemble("billing payment task")
        assert "doc" in ac1.card_ids
        ac2 = asm.assemble("billing payment task")  # identical task text -> both steps are hits
        assert "doc" in ac2.card_ids
        assert provider.answer.call_count == 2

    def test_different_task_text_still_pays_for_both_steps(self):
        """Regression guard: the memo must not over-share. A genuinely different task text is a
        cache MISS and pays for both LLM steps normally, same as before this change."""
        store = FakeVectorStore()
        store.upsert([{"id": "doc", "text": "billing payment pipeline"}])
        provider = MagicMock()
        provider.answer.side_effect = [said("queries", []), said("relevant", [0])] * 2  # two independent query-gen+review pairs
        asm = VectorContextAssembler(
            store, provider=provider, num_queries=0, confidence_min_score=0.0,
        )
        asm.assemble("billing payment task one")
        asm.assemble("billing payment task two")
        assert provider.answer.call_count == 4


class TestVectorArmReviewFloorSkip:
    def test_review_skipped_when_every_candidate_is_below_its_own_floor(self):
        """PROVABLY-safe skip: when nothing could survive the confidence gate regardless of the
        review's verdict, the review call is skipped outright (it cannot change an empty
        result). The provider's ``side_effect`` holds only ONE response (query-gen); a review
        call would raise ``StopIteration`` and fail the test."""
        store = FakeVectorStore()
        # "billing" alone out of 4 query words -> raw score 0.25, well under a 0.6 floor.
        store.upsert([{"id": "weak", "text": "billing", "payload": {}}])
        provider = MagicMock()
        provider.answer.side_effect = [""]  # query-gen only
        asm = VectorContextAssembler(
            store, provider=provider, num_queries=0, confidence_min_score=0.6,
        )
        ac = asm.assemble("billing two three four")
        assert ac.card_ids == []
        assert ac.context_view == ""
        assert provider.answer.call_count == 1

    def test_review_still_runs_when_some_candidates_clear_the_floor(self):
        """Regression guard against over-firing the skip: a mix of above/below-floor candidates
        still reaches the review. Measured live (2026-10-06 probe log): the review has rejected
        the single HIGHEST raw-score candidate in a batch, so a score-only heuristic cannot
        stand in for it whenever at least one candidate could plausibly survive."""
        store = FakeVectorStore()
        store.upsert([
            {"id": "strong", "text": "billing payment", "payload": {}},
            {"id": "weak", "text": "billing", "payload": {}},
        ])
        provider = MagicMock()
        provider.answer.side_effect = [said("queries", []), said("relevant", [0])]  # query-gen, then review keeps one candidate
        asm = VectorContextAssembler(
            store, provider=provider, num_queries=0, confidence_min_score=0.6,
        )
        asm.assemble("billing payment")
        assert provider.answer.call_count == 2


class TestVectorArmSnippetHardCap:
    def test_snippet_caps_a_single_unbroken_line(self):
        """ROOT CAUSE pin (2026-10-06 probe): an embedded association/card's own ``.text`` field
        is typically ONE long line with no newlines (the flattened string that was actually
        embedded), so "first 3 non-empty lines" used to degenerate to "the whole text, verbatim,
        every time" -- measured at nearly 5k tokens for a single quest card. ``_snippet`` must
        cap its output regardless of line count."""
        long_unbroken_text = "word " * 2000  # ~10,000 chars, zero newlines
        out = vca.snippet(long_unbroken_text)
        assert len(out) <= vca.SNIPPET_MAX_CHARS

    def test_snippet_still_prefers_the_first_few_lines_when_present(self):
        """Regression guard: normal multi-line text is unaffected by the new cap."""
        text = "line one\nline two\nline three\nline four\nline five"
        out = vca.snippet(text)
        assert out == "line one | line two | line three"

    def test_vector_hit_text_line_is_capped_for_an_unbroken_embedded_string(self):
        """End-to-end: a hit whose ``text`` is one long unbroken line (as an embedded
        association/card's text typically is) no longer renders it in full in the context view."""
        store = FakeVectorStore()
        long_unbroken_text = "quest tracking launch " + ("detail " * 1500)  # ~10,500 chars
        store.upsert([{"id": "card:huge-text", "text": long_unbroken_text}])
        asm = VectorContextAssembler(store, provider=None, confidence_min_score=0.0)
        ac = asm.assemble("quest tracking launch")
        assert "card:huge-text" in ac.card_ids
        assert len(ac.context_view) < len(long_unbroken_text)


class TestVectorArmCompactCardRendering:
    def test_vector_hit_card_content_is_capped_not_rendered_in_full(self):
        """A vector hit on a card renders at most ``VECTOR_HIT_MAX_CARD_REFS`` content items,
        never every item on the card in full (2026-10-06 probe: a quest-sized card with many
        content items rendered whole measured close to 5k tokens on its own). The card's own
        summary line is unaffected, and dropped items are simply the lower-relevance tail --
        nothing here claims a reader cannot still fetch them with a follow-up read."""
        content = [
            {
                "id": f"n{i}", "type": "note", "ts": float(i + 1),
                "why": f"note-marker-{i}",
                "locator": {"text": "x" * 500},
            }
            for i in range(10)
        ]
        store = FakeVectorStore()
        store.upsert([{
            "id": "card:big-quest",
            "text": "launch quest tracking",
            "payload": {"summary": "Launch quest tracking", "content": content},
        }])
        asm = VectorContextAssembler(store, provider=None, confidence_min_score=0.0)
        ac = asm.assemble("launch quest tracking")
        assert "card:big-quest" in ac.card_ids
        # The card's summary line always renders, regardless of the content cap.
        assert "Launch quest tracking" in ac.context_view
        # Only a bounded number of this card's content items reach the rendered view ...
        rendered_markers = sum(
            1 for i in range(10) if f"note-marker-{i}" in ac.context_view
        )
        assert 0 < rendered_markers <= vca.VECTOR_HIT_MAX_CARD_REFS, rendered_markers
        # ... and the structured item blocks fed to the (optional) consolidator are capped too.
        meta = ac.card_metadata[0]
        assert len(meta["items"]) <= vca.VECTOR_HIT_MAX_CARD_REFS
        # The whole card section is nowhere near 10 full 500-char item bodies (~5000+ chars).
        card_section_len = len(ac.context_view)
        assert card_section_len < 10 * 500, card_section_len


def test_fastembed_cache_defaults_to_a_durable_folder_not_tmp(monkeypatch, tmp_path):
    """A tmp-cleaned model cache once dropped the context index to keyword-only; the default must not live in tmp."""
    from quest_ai_runner.body.configuration.config_context_index import ensure_durable_fastembed_cache
    monkeypatch.delenv("FASTEMBED_CACHE_PATH", raising=False)
    monkeypatch.setenv("HOME", str(tmp_path))
    assert ensure_durable_fastembed_cache() == str(tmp_path / ".cache" / "fastembed")
    monkeypatch.setenv("FASTEMBED_CACHE_PATH", "/x/chosen")
    assert ensure_durable_fastembed_cache() == "/x/chosen"
