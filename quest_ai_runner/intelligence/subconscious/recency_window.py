"""``prepare-information-for-the-mind``: what a request recalls is the cards that match its words, read through the hub's Internal Context."""
from __future__ import annotations

from typing import Any, Dict, Mapping, Optional, Sequence

from esoi import implementation
from hubofhubs.api import AssembledContext, Card, InternalContexting


@implementation("prepare-information-for-the-mind", "subconscious")
class RecencyWindow:
    """What a request recalls: the cards that match its words, read only through the hub's Internal Context (``give-the-ai-a-systems-internal-context``, taken as
    the hub's ``InternalContexting`` seat, since ``core`` imports no area), which keeps them in QAR's card store, shown as a
    context view. ``recall`` answers a query with the matching cards; ``prepare`` is what the Mind is handed for a request: the same cards,
    with a step for each part this arm does not run (Intuition has no arm yet, and choosing among files and cards is
    ``choose-the-context``); ``assemble`` renders the cards as the context a turn starts from; ``record`` has nothing to write back
    because the cards live in the store."""

    def __init__(self, internal: InternalContexting) -> None:
        self.internal = internal

    def recall(self, query: str, limit: int = 5) -> Sequence[Card]:
        return list(self.internal.read(query, limit))

    def prepare(self, request: str, files: Optional[Mapping[str, str]] = None, budget_tokens: int = 4000) -> Mapping[str, Any]:
        return {"cards": list(self.recall(request)), "offered": [], "pieces": [],
                "steps": [{"solution": "surface-useful-information-unasked", "status": "pending", "reason": "no arm yet"},
                          {"solution": "retrieve-context-within-a-token-budget", "status": "skipped",
                           "reason": "this arm recalls kept cards; the files and cards a turn reads are chosen by choose-the-context"}]}

    def assemble(self, task_text: str, *, meta: Optional[Dict[str, Any]] = None, on_event: Optional[Any] = None) -> AssembledContext:
        try:
            found = self.recall(task_text)
        except Exception:   # an assembler never raises: a store that fails answers with no context
            return AssembledContext()
        view = "\n".join(f"- {card.id}: {card.text}" for card in found)
        return AssembledContext(context_view=view, card_ids=[card.id for card in found])

    def record(self, task_text: str, outcome: Dict[str, Any]) -> None:
        return None
