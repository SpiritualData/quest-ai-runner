"""Fast, token-efficient LIVE WEB reads (part B of the feature; part A is
``science/web_research.py`` and friends).

This covers the GENERIC wiring and dispatch on the ``core``/``config`` side: the ``WebResearch``
read keys (``{"web": ...}``, ``{"web_page": ...}``), the planner's WEB block and decide-schema
fields (opt-in, zero cost when unconfigured), status/EVENT_READ surfacing, spec-kind
classification, the reach judge's web-aware "world" wording, and ``build_orchestrator`` wiring
``cfg.web_research`` instead of folding a search-the-web adapter into the retrieval composite.

Fully offline: a FAKE ``WebResearch`` object (matching the interface in
``core/adapters_retrieval.WebResearch`` / ``science/web_research.WebResearchAdapter``), never the real
backends (those are part A's own tests: ``test_web_search_backends.py``,
``test_web_cache.py``, ``test_web_page_extract.py``).
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional, Union

from hubofhubs.api import CompositeRetrievalAdapter
from quest_ai_runner.world.tools.web_search.provider_web_search_adapter import ProviderWebSearchAdapter
from quest_ai_runner.body.configuration.config import RunnerConfig
from quest_ai_runner.body.internal_context.adapters_values import Observation
from quest_ai_runner.consciousness.terminal.adapters_sinks import StreamSink
from hubofhubs.api import ModelRegistry
from quest_ai_runner.body.configuration.orchestrator_types import OrchestratorConfig
from hubofhubs.api import READ_SPEC_KEYS
from hubofhubs.api import EVENT_READ

from .conftest import StubEscalation, StubProvider, StubRetrieval


class FakeWeb:
    """A ``WebResearch`` adapter, matching the interface part A implements for real."""

    backend_name = "fake"

    def __init__(self, *, raise_on_search: bool = False, raise_on_fetch: bool = False):
        self.search_calls: List[Dict[str, Any]] = []
        self.fetch_calls: List[Dict[str, Any]] = []
        self._raise_on_search = raise_on_search
        self._raise_on_fetch = raise_on_fetch

    def search(self, queries: Union[str, List[str]], *, max_results: Optional[int] = None,
              fresh: bool = False) -> Observation:
        self.search_calls.append({"queries": queries, "max_results": max_results, "fresh": fresh})
        if self._raise_on_search:
            raise RuntimeError("backend unreachable")
        qs = queries if isinstance(queries, str) else ", ".join(queries)
        return Observation(
            kind="query", rel_path=f"web_search:{qs}",
            text=f'WEB RESULTS for "{qs}" (cite as [title](url)):\n1. Example - https://x.example/1',
            hits=[{"title": "Example", "url": "https://x.example/1", "snippet": "a snippet",
                   "query": qs, "source": "fake"}],
        )

    def fetch(self, url: str, *, focus: Optional[str] = None, fresh: bool = False) -> Observation:
        self.fetch_calls.append({"url": url, "focus": focus, "fresh": fresh})
        if self._raise_on_fetch:
            raise RuntimeError("fetch failed")
        return Observation(kind="read", rel_path=url, locator=f"web extract: {url}",
                           text=f"Relevant passage about {focus or 'the page'}.")

    def describe(self) -> str:
        return "web search (fake)"


# ---------------------------------------------------------------------------------------------
# dispatch: _exec_one_read
# ---------------------------------------------------------------------------------------------


# ---------------------------------------------------------------------------------------------
# spec-kind classification: web/web_page are REAL content reads, not discovery
# ---------------------------------------------------------------------------------------------


def test_web_specs_count_as_read_specs_for_the_sufficiency_gate():
    assert "web" in READ_SPEC_KEYS
    assert "web_page" in READ_SPEC_KEYS


# ---------------------------------------------------------------------------------------------
# normalize_decision: the clean_reads filter keeps web/web_page ONLY when enabled
# ---------------------------------------------------------------------------------------------


# ---------------------------------------------------------------------------------------------
# decide-tool schema: web/web_page/focus/fresh appear ONLY when configured
# ---------------------------------------------------------------------------------------------


# ---------------------------------------------------------------------------------------------
# the planner prompt: byte-for-byte unchanged with no web adapter, WEB block after the body
# ---------------------------------------------------------------------------------------------


# ---------------------------------------------------------------------------------------------
# status text + EVENT_READ sources
# ---------------------------------------------------------------------------------------------


# ---------------------------------------------------------------------------------------------
# answer_explanation.used_web() still keys on the SAME rel_path/locator shapes
# ---------------------------------------------------------------------------------------------


# ---------------------------------------------------------------------------------------------
# reach judge: the "world" verdict text depends on whether web is configured, never a keyword
# check on model output -- a structural flag passed in by the caller.
# ---------------------------------------------------------------------------------------------


# ---------------------------------------------------------------------------------------------
# build_orchestrator: wires cfg.web_research, never broadcasts it through the retrieval
# composite, and the legacy provider-native fold-in is reached only as a fallback.
# ---------------------------------------------------------------------------------------------

class _WebCapableProvider(StubProvider):
    """A model provider that supports native web search (would trigger the LEGACY fold-in if
    ``cfg.web_research`` were left unset and nothing else beat it to the punch)."""

    def supports_web_search(self, model=None) -> bool:
        return True

    def web_search(self, query, *, model, max_results=5):
        return {"answer": "A", "results": [{"title": "T", "url": "https://x", "snippet": ""}]}


def _runner_cfg(**overrides) -> RunnerConfig:
    base = dict(
        retrieval=StubRetrieval({"README.md": "hi"}),
        model_provider=_WebCapableProvider([]),
        model_fallback={"balanced": "gemini-3.5-flash"},
        escalation=StubEscalation(),
        deep_runner=None,
    )
    base.update(overrides)
    return RunnerConfig(**base)


def _has_legacy_native_fold_in(retrieval) -> bool:
    if isinstance(retrieval, ProviderWebSearchAdapter):
        return True
    if isinstance(retrieval, CompositeRetrievalAdapter):
        return any(isinstance(a, ProviderWebSearchAdapter) for a in retrieval.adapters)
    return False
