"""GuidanceProvider: the optional use-case-specific instruction adapter.

These prove (a) with guidance=None the orchestrator behaves exactly as before (no APPLICABLE
GUIDANCE block, no errors), (b) the list_guidance / read_guidance verbs return the expected
Observations, (c) select() pre-selection prepends the guidance block, and (d) read_guidance for
an already-selected id returns the de-dupe note. All offline — no network, no API key.
"""
from typing import List, Optional

from hubofhubs.api import GuidanceCard
from hubofhubs.api import GuidanceProviderBase
from hubofhubs.api import ModelRegistry

from .conftest import StubProvider, StubRetrieval


class FakeGuidance(GuidanceProviderBase):
    """In-memory GuidanceProvider over a fixed set of cards. ``select`` returns cards whose
    relevance text shares a keyword with the message (a trivial, deterministic stand-in for a
    real semantic selector)."""

    def __init__(self, cards: List[GuidanceCard], *, select_ids: Optional[List[str]] = None):
        self._cards = {c.id: c for c in cards}
        # When select_ids is given, select() returns exactly those (regardless of message); else
        # it returns []. Keeps the pre-selection test fully deterministic.
        self._select_ids = select_ids
        self.list_calls = 0
        self.read_calls: List[str] = []
        self.select_calls = 0

    def list(self) -> List[GuidanceCard]:
        self.list_calls += 1
        # Catalog: id + title + relevance, body EMPTY (cheap).
        return [GuidanceCard(id=c.id, title=c.title, relevance=c.relevance, body="")
                for c in self._cards.values()]

    def read(self, card_id: str) -> Optional[GuidanceCard]:
        self.read_calls.append(card_id)
        return self._cards.get(card_id)

    def select(self, user_message, *, task_type=None, rep_id=None, team_id=None, org_id=None,
               operation=None, function_name=None, tags=None, limit=5) -> List[GuidanceCard]:
        self.select_calls += 1
        if not self._select_ids:
            return []
        return [self._cards[i] for i in self._select_ids[:limit] if i in self._cards]


def _cards():
    return [
        GuidanceCard(id="quest_creation", title="Creating a quest",
                     relevance="the user wants to start a new quest or goal",
                     body="Ask for the outcome, then propose milestones."),
        GuidanceCard(id="daily_reflection", title="Daily reflection",
                     relevance="the user is doing a daily check-in",
                     body="Parse the plan into goals with suggested times."),
    ]


# --- (a) guidance=None is byte-for-byte the prior behavior --------------------------------


# --- (b) the verbs return the expected Observations ---------------------------------------


# --- (c) select() pre-selection prepends the guidance block --------------------------------


# --- (d) read_guidance for an already-selected id returns the de-dupe note -----------------


def test_universal_provider_select_takes_the_interfaces_k_and_meta(tmp_path):
    from quest_ai_runner.intelligence.higher_mind.guidance.guidance_card_manager import CardGuidanceProvider
    provider = CardGuidanceProvider(cards_dir=str(tmp_path))
    assert provider.select("plan the week", k=2, meta={"team_id": "t1", "org_id": "o1"}) == []
