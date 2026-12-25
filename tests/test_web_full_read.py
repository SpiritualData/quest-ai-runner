"""Whole-document web reads: ``full`` / ``part`` paging, the larger focused budget, cache sharing,
the planner/verifier views of a page read, and the read dispatch. Offline: a fake page fetcher."""
from types import SimpleNamespace
from typing import Any, Dict, Optional

from hubofhubs.api import WebCache
from hubofhubs.api import paginate_text
from quest_ai_runner.world.tools.web_search.web_research import WebResearchAdapter, build_web_research_from_env
from hubofhubs.api import SearchResponse
from quest_ai_runner.intelligence.critical_thinking.goal_completion.verify_view import VERIFY_WEB_EVIDENCE_MAX_CHARS

from .conftest import StubProvider
from .test_web_reads import FakeWeb


class FakeBackend:
    name = "fake"

    def search(self, query, *, max_results=5):
        return SearchResponse(hits=[], answer="")


def numbered_paragraphs(count: int) -> str:
    return "\n\n".join(
        f"Paragraph number {i:04d} says something distinct about topic {i:04d} and its details."
        for i in range(count))


def adapter_for(text: str, calls: Optional[Dict[str, int]] = None, **kwargs) -> WebResearchAdapter:
    def fetcher(url):
        if calls is not None:
            calls["n"] = calls.get("n", 0) + 1
        return SimpleNamespace(html=text, content_type="text/plain", status_code=200)

    return WebResearchAdapter(FakeBackend(), cache=WebCache(), page_fetcher=fetcher, **kwargs)


URL = "https://example.com/long"


def test_defaults_are_the_larger_budgets(monkeypatch):
    monkeypatch.setenv("QAR_WEB_SEARCH_BACKEND", "searxng")
    monkeypatch.setenv("SEARXNG_URL", "https://searx.example")
    adapter = build_web_research_from_env({"QAR_WEB_SEARCH_BACKEND": "searxng",
                                           "SEARXNG_URL": "https://searx.example"})
    assert adapter._page_token_budget == 3000
    assert adapter._full_page_token_budget == 12000
    tuned = build_web_research_from_env({"QAR_WEB_SEARCH_BACKEND": "searxng",
                                         "SEARXNG_URL": "https://searx.example",
                                         "QAR_WEB_PAGE_TOKEN_BUDGET": "500",
                                         "QAR_WEB_PAGE_FULL_TOKEN_BUDGET": "2000"})
    assert (tuned._page_token_budget, tuned._full_page_token_budget) == (500, 2000)


def test_focused_read_is_larger_and_says_the_document_is_longer():
    text = numbered_paragraphs(2000)
    obs = adapter_for(text).fetch(URL, focus="topic 1500")
    assert "topic 1500" in obs.text
    assert len(obs.text) > 800 * 4  # more than the old 800 token budget could hold
    assert '"full": true' in obs.text


def test_short_document_focused_read_has_no_full_hint():
    obs = adapter_for(numbered_paragraphs(5)).fetch(URL, focus="topic 3")
    assert '"full": true' not in obs.text


def test_full_read_is_in_order_from_the_start_and_names_the_next_part():
    text = numbered_paragraphs(2000)
    adapter = adapter_for(text, full_page_token_budget=3000)
    obs = adapter.fetch(URL, full=True)
    assert obs.locator.startswith("web extract: ")
    assert "part 1 of" in obs.text
    assert '"part": 2' in obs.text
    body = obs.text.split("\n\n", 1)[1]
    assert body.startswith("Paragraph number 0000")
    assert len(body) <= 3000 * 4 + 50


def test_paging_reaches_the_end_and_covers_every_paragraph_once():
    text = numbered_paragraphs(1200)
    adapter = adapter_for(text, full_page_token_budget=2000)
    seen = []
    part = 1
    while True:
        obs = adapter.fetch(URL, part=part)  # part alone implies full
        seen.append(obs.text)
        if "(end of the document)" in obs.text:
            break
        assert f'"part": {part + 1}' in obs.text
        part += 1
        assert part < 100
    joined = "\n\n".join(t.split("\n\n", 1)[1] for t in seen)
    for i in (0, 599, 1199):
        assert f"Paragraph number {i:04d}" in joined
    assert joined.count("Paragraph number 0700") == 1
    assert len(seen) > 1


def test_part_out_of_range_is_named_not_an_error():
    adapter = adapter_for(numbered_paragraphs(5))
    obs = adapter.fetch(URL, part=9)
    assert obs.kind == "read"
    assert "does not exist" in obs.text
    assert "1 part" in obs.text


def test_short_document_full_read_is_one_part_with_end_marker():
    obs = adapter_for(numbered_paragraphs(5)).fetch(URL, full=True)
    assert "part 1 of 1" in obs.text
    assert "(end of the document)" in obs.text


def test_modes_and_parts_share_one_fetch_but_have_distinct_locators():
    calls: Dict[str, int] = {}
    adapter = adapter_for(numbered_paragraphs(1500), calls, full_page_token_budget=2000)
    focused = adapter.fetch(URL, focus="topic 0100")
    first = adapter.fetch(URL, full=True)
    second = adapter.fetch(URL, part=2)
    assert calls["n"] == 1
    assert len({focused.locator, first.locator, second.locator}) == 3


def test_paginate_text_cuts_at_paragraph_breaks_and_keeps_all_text():
    text = numbered_paragraphs(300)
    parts = paginate_text(text, 2000)
    assert len(parts) > 3
    assert all(len(p) <= 2000 for p in parts)
    assert all(p.startswith("Paragraph number") for p in parts)
    assert "".join(p.replace("\n", "").replace(" ", "") for p in parts) == text.replace(
        "\n", "").replace(" ", "")


def test_paginate_text_without_breaks_still_splits():
    parts = paginate_text("x" * 5000, 2000)
    assert [len(p) for p in parts] == [2000, 2000, 1000]


def long_page_obs(chars: int, tail: str = "TAIL_FACT_999") -> Dict[str, Any]:
    return {"kind": "read", "rel_path": URL, "locator": f"web extract: {URL} (full, part 1 of 2)",
            "text": "A" * chars + tail}
