"""The arm of What is next on quests: Quest's records go in as a situation, and the hub's Understand next focus answers."""
from __future__ import annotations

from typing import Any, Callable, Mapping, Optional

from esoi import Lazy, implementation
from hubofhubs.api import FocusJudging

from quest_ai_runner.intelligence.higher_mind.objectives.next_on_quests import quest_situation as quest


@implementation("know-what-is-next-on-quests", "quest-records-to-the-hub")
class QuestRecordsToTheHub:
    """States Quest's holdings as ESOI's situation, asks the hub, and says its answer as applications of solutions on quests."""

    def __init__(self, focus: Lazy[FocusJudging]) -> None:
        self.focus = focus

    def next(self, holdings: Mapping[str, Any], history: Mapping[str, Any] = {}, invited: bool = False, ask: Optional[Callable[[str], str]] = None) -> Mapping[str, Any]:
        got = self.focus.focus(quest.situation_of(holdings), quest.history_of(history or {}), str(holdings.get("now") or ""), invited, ask)
        chosen = got["candidate"]
        return {"priority": quest.priority_of(got["found"], holdings), "applications": [quest.application_of(c, holdings) for c in got["found"].candidates],
                "next": quest.application_of(chosen, holdings) if chosen else None, "choice": quest.choice_of(holdings), "why": list(got["why"]), "quiet": got["quiet"], "next_at": got["next_at"]}

    def learned(self, history: Mapping[str, Any], application_id: str, waiting: str, outcome: str, now: str) -> Mapping[str, Any]:
        return self.focus.learned(history, application_id, waiting, outcome, now)
