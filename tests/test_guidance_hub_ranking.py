"""The guidance provider ranks its cards with the finder the hub adopts for ESOI's Find an applicable solution, and fails visibly without it.

Offline and unmocked: the hub's finder runs for real (lexical alone when no embedding model is on the machine)."""
import sys

import pytest

from quest_ai_runner.intelligence.higher_mind.guidance.guidance_provider import UniversalGuidanceProvider
from quest_ai_runner.intelligence.higher_mind.guidance.interface import GuidanceCard

CARDS = [
    GuidanceCard(id="quest_creation", title="Creating a quest", relevance="the user wants to start a new quest or goal", body="x", tags=[]),
    GuidanceCard(id="daily_reflection", title="Daily reflection", relevance="a person reflects on their day and what they learned", body="x", tags=[]),
    GuidanceCard(id="email_rules", title="Email rules", relevance="writing or sending an email message to someone", body="x", tags=[]),
]


class Manager:
    def __init__(self, cards_dir=None):
        pass


def provider():
    found = UniversalGuidanceProvider(manager_factory=Manager)
    found._cards_cache, found._dynamic_cache, found._cache_valid = list(CARDS), [], True
    found._reload_if_needed = lambda: None
    return found


def test_the_hub_ranking_orders_the_cards_for_a_message():
    got = provider().select("please send an email to my coach", limit=3)
    assert got[0].id == "email_rules"
    got = provider().select("I want to start a new goal for my business", limit=3)
    assert got[0].id == "quest_creation"


def test_a_missing_hub_fails_visibly_and_nothing_falls_back_to_words(monkeypatch):
    monkeypatch.setitem(sys.modules, "hubofhubs", None)   # an import of the hub now raises ImportError
    with pytest.raises(ImportError):
        provider().select("send an email", limit=3)


def test_a_hook_with_no_ranking_fails_visibly(monkeypatch):
    from esoi.understanding.find_applicable_solution import find_applicable
    monkeypatch.setitem(find_applicable.adopted_by_call, "finder", None)
    monkeypatch.delenv(find_applicable.FINDER_ENV, raising=False)
    import hubofhubs  # noqa: F401  already imported: adoption happened once, so the hook is empty only because this test released it
    with pytest.raises(find_applicable.FinderNotAdopted):
        provider().select("send an email", limit=3)
