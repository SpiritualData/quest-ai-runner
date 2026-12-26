"""The interface of DecisionJudging: Protocols declared with ``@solution``. Importing this module runs nothing."""
from __future__ import annotations

import typing
from typing import Any, Callable, List, Optional, Sequence
from esoi import solution


@solution("check-goal-completion", kind="event", entry="unfetched", example=[])
@typing.runtime_checkable
class DecisionJudging(typing.Protocol):
    """Settles a narrow question from a model's raw answer: the quests an item belongs to, the cards still abridged."""

    def rank(self, items: Sequence[Any], quests: Sequence[Any], call: Callable[[str, Any], str], home_quest_id: Optional[str] = None,
             fallback_order: Optional[Sequence[str]] = None) -> Any: ...
    def unfetched(self, cards: Sequence[Any], executed: Sequence[Any] = ()) -> List[str]: ...
