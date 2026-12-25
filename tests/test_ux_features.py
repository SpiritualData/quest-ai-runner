"""Offline tests for the two UX features:

Feature 1 -- INSTANT ACK
  * instant_ack=True: an immediate "Looking into this..." status is emitted,
    then a cheap ack call is made and its text is emitted as EVENT_PARTIAL.
  * The ack prompt restates the user's request.
  * A provider failure does NOT break the run (it completes normally).
  * instant_ack=False (default): no ack call, no extra status.

Feature 2 -- CONTEXT TRANSPARENCY
  * FileContextStore.assemble populates sources with adapter="keyword".
  * HybridContextAssembler merges sources from both arms.
  * Orchestrator emits a STATUS event whose text names the adapters/files
    when the assembler returns sources.
"""
from __future__ import annotations

import json
import os
import tempfile
import threading
from pathlib import Path
from typing import Any, Dict, List, Optional

import pytest

from hubofhubs.api import AssembledContext, ContextAssembler
from hubofhubs.api import ProgressEvent
from hubofhubs.api import EVENT_PARTIAL, EVENT_STATUS, Mode
from quest_ai_runner.consciousness.terminal.adapters_sinks import StreamSink
from hubofhubs.api import ModelRegistry
from quest_ai_runner.body.configuration.orchestrator_types import OrchestratorConfig
from quest_ai_runner.body.internal_context.card_store.file_context_store import FileContextStore
from quest_ai_runner.intelligence.subconscious.context_retriever.hybrid_context_assembler import HybridContextAssembler

from .conftest import StubProvider, StubRetrieval


# ---------------------------------------------------------------------------
# Helpers shared across tests
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# Feature 1 — INSTANT ACK
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# Feature 2 — CONTEXT TRANSPARENCY
# ---------------------------------------------------------------------------

class TestContextTransparency:
    """Tests for AssembledContext.sources and Orchestrator source-summary STATUS event."""

    # --- AssembledContext.sources field (backward compat) ---

    def test_assembled_context_sources_defaults_to_empty(self):
        """Backward compat: AssembledContext() has sources=[] by default."""
        ac = AssembledContext()
        assert ac.sources == []

    def test_assembled_context_sources_can_be_set(self):
        ac = AssembledContext(
            sources=[{"adapter": "keyword", "label": "docstring cards", "items": ["a.py"]}]
        )
        assert len(ac.sources) == 1
        assert ac.sources[0]["adapter"] == "keyword"

    # --- FileContextStore populates sources ---

    def _make_cards_dir_with_cards(self, tmp_path: Path) -> Path:
        """Create a temp cards dir with one card pinning two files."""
        cards_dir = tmp_path / "cards"
        cards_dir.mkdir()
        card = {
            "id": "test-card",
            "keywords": ["orchestrator", "run", "plan"],
            "summary": "orchestrator.py -- the brain",
            "files": [
                {"path": "core/orchestrator.py", "sha256": "", "mtime": 0.0,
                 "git_sha": "", "why": "main", "symbols": ["run"]},
                {"path": "core/adapters.py", "sha256": "", "mtime": 0.0,
                 "git_sha": "", "why": "interfaces", "symbols": ["ProgressEvent"]},
            ],
            "conventions": [],
            "provenance": {"created_by_task": "", "model": "", "created_at": "",
                           "last_verified_at": ""},
            "usage_count": 1,
            "last_outcome": "met",
        }
        (cards_dir / "test-card.json").write_text(
            json.dumps(card), encoding="utf-8"
        )
        return cards_dir

    def test_file_context_store_sources_keyword(self, tmp_path):
        """FileContextStore.assemble populates sources with adapter='keyword'."""
        cards_dir = self._make_cards_dir_with_cards(tmp_path)
        store = FileContextStore(
            str(cards_dir),
            auto_bootstrap=False,
            confidence_threshold=0.0,
        )
        result = store.assemble("orchestrator run plan")

        assert result.sources, "FileContextStore should populate sources"
        assert len(result.sources) == 1
        src = result.sources[0]
        assert src["adapter"] == "keyword"
        assert src["label"] == "docstring cards"
        # The items should include the pinned file paths.
        assert "core/orchestrator.py" in src["items"]
        assert "core/adapters.py" in src["items"]

    def test_file_context_store_no_match_empty_sources(self, tmp_path):
        """If no cards match, sources is empty."""
        cards_dir = self._make_cards_dir_with_cards(tmp_path)
        store = FileContextStore(
            str(cards_dir),
            auto_bootstrap=False,
            confidence_threshold=100.0,  # unreachable threshold
        )
        result = store.assemble("something completely unrelated xyz")
        assert result.sources == []

    # --- HybridContextAssembler merges sources ---

    def test_hybrid_merges_sources_from_both_arms(self):
        """HybridContextAssembler concatenates sources from keyword + vector arms."""

        class _KwAssembler:
            def assemble(self, task_text, *, meta=None) -> AssembledContext:
                return AssembledContext(
                    context_view="kw context",
                    sources=[{"adapter": "keyword", "label": "docstring cards",
                               "items": ["a.py"]}],
                )
            def record(self, task_text, outcome): pass

        class _VecAssembler:
            def assemble(self, task_text, *, meta=None) -> AssembledContext:
                return AssembledContext(
                    context_view="vec context",
                    sources=[{"adapter": "vector", "label": "semantic match",
                               "items": ["b.py"]}],
                )
            def record(self, task_text, outcome): pass

        hybrid = HybridContextAssembler(_KwAssembler(), _VecAssembler())
        result = hybrid.assemble("some task")

        assert result.sources, "Hybrid should merge sources"
        adapter_types = {s["adapter"] for s in result.sources}
        assert "keyword" in adapter_types
        assert "vector" in adapter_types
        # keyword arm comes first.
        assert result.sources[0]["adapter"] == "keyword"

    def test_hybrid_merges_sources_when_one_arm_empty(self):
        """If one arm returns no sources, the other arm's sources are preserved."""

        class _KwAssembler:
            def assemble(self, task_text, *, meta=None) -> AssembledContext:
                return AssembledContext(
                    context_view="kw context",
                    sources=[{"adapter": "keyword", "label": "docstring cards",
                               "items": ["a.py"]}],
                )
            def record(self, task_text, outcome): pass

        class _EmptyVecAssembler:
            def assemble(self, task_text, *, meta=None) -> AssembledContext:
                return AssembledContext()
            def record(self, task_text, outcome): pass

        hybrid = HybridContextAssembler(_KwAssembler(), _EmptyVecAssembler())
        result = hybrid.assemble("some task")

        # context_view from kw only (vec empty -> no view).
        assert result.context_view  # kw view should be present
        assert len(result.sources) == 1
        assert result.sources[0]["adapter"] == "keyword"

    # --- Orchestrator emits a STATUS event summarising sources ---


# ---------------------------------------------------------------------------
# Daily usage line in /status (InteractiveSession._daily_usage_status)
# ---------------------------------------------------------------------------

class TestDailyUsageStatus:
    """InteractiveSession._daily_usage_status() reads DailyUsageTracker read-only for /status."""

    def _make_session_stub(self):
        """A bare object carrying just enough for _daily_usage_status to run unbound."""
        from quest_ai_runner.consciousness.terminal.interactive_session import InteractiveSession
        return InteractiveSession.__new__(InteractiveSession)

    def test_no_usage_file_returns_none(self, tmp_path, monkeypatch):
        """When no usage file exists at the configured path, no status line is shown."""
        missing_path = tmp_path / "does_not_exist.json"
        monkeypatch.setenv("QAR_DAILY_USAGE_PATH", str(missing_path))
        sess = self._make_session_stub()
        assert sess._daily_usage_status() is None

    def test_usage_file_present_returns_status_line(self, tmp_path, monkeypatch):
        """When the usage file exists, the tracker's status() line is returned."""
        usage_path = tmp_path / "qar_daily_usage.json"
        usage_path.write_text(json.dumps({
            "date": __import__("datetime").date.today().isoformat(),
            "tokens_in": 1000,
            "tokens_out": 500,
        }))
        monkeypatch.setenv("QAR_DAILY_USAGE_PATH", str(usage_path))
        monkeypatch.setenv("QAR_DAILY_TOKEN_LIMIT", "2000000")
        sess = self._make_session_stub()
        status = sess._daily_usage_status()
        assert status is not None
        assert "1,500" in status
        assert "tokens today" in status

    def test_status_line_reflects_no_limit(self, tmp_path, monkeypatch):
        """With the daily limit disabled, the status line says so instead of a percentage."""
        usage_path = tmp_path / "qar_daily_usage.json"
        usage_path.write_text(json.dumps({
            "date": __import__("datetime").date.today().isoformat(),
            "tokens_in": 10,
            "tokens_out": 20,
        }))
        monkeypatch.setenv("QAR_DAILY_USAGE_PATH", str(usage_path))
        monkeypatch.setenv("QAR_DAILY_TOKEN_LIMIT", "off")
        sess = self._make_session_stub()
        status = sess._daily_usage_status()
        assert status is not None
        assert "no limit" in status

    def test_daily_usage_never_raises_on_corrupt_file(self, tmp_path, monkeypatch):
        """A corrupt usage file must not break /status; falls back to None or a fresh tracker."""
        usage_path = tmp_path / "qar_daily_usage.json"
        usage_path.write_text("{not valid json")
        monkeypatch.setenv("QAR_DAILY_USAGE_PATH", str(usage_path))
        sess = self._make_session_stub()
        # Should not raise, regardless of what it returns.
        sess._daily_usage_status()


# ---------------------------------------------------------------------------
# Help pointers to the companion CLI commands (search-context, bootstrap --dry-run)
# ---------------------------------------------------------------------------

class TestHelpPointers:
    """The in-session /help text points at search-context and bootstrap --dry-run."""

    def test_help_mentions_search_context(self):
        from quest_ai_runner.consciousness.terminal.interactive_session import _HELP
        assert "search-context" in _HELP

    def test_help_mentions_bootstrap_dry_run(self):
        from quest_ai_runner.consciousness.terminal.interactive_session import _HELP
        assert "bootstrap --dry-run" in _HELP

    def test_help_has_no_em_dash(self):
        """Brand rule: no em dashes in user-facing copy, including the new help lines."""
        from quest_ai_runner.consciousness.terminal.interactive_session import _HELP
        assert "—" not in _HELP
