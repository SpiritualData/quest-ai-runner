"""The interface of QuestNext: a Protocol declared with ``@solution``. Importing this module runs nothing."""
from __future__ import annotations

import typing
from typing import Any, Callable, Mapping, Sequence
from esoi import solution


@solution("know-what-is-next-on-quests", kind="event", entry="next",
          example={"holdings": {"now": "2026-01-05T09:00:00+00:00", "quests": [{"quest_id": "quest-id", "name": "Know the birds of my valley", "solutions": [
              {"record_id": "rec", "name": "Learn songs", "application_question": "Which ten first?"}]}]}})
@typing.runtime_checkable
class QuestNext(typing.Protocol):
    """What a person should turn to next on their quests, as one application of a solution. The host hands over what Quest holds (``holdings``, read from its database and unjudged; the shape is in
    ``quest_situation.py``); each quest's open steps and their order are ESOI's, whether one is worth interrupting for and which quest's step comes first are the hub's, and nothing is decided here."""

    def next(self, holdings: Mapping[str, Any], history: Mapping[str, Any] = {}, invited: bool = False) -> Mapping[str, Any]:
        """No model is called. ``holdings["first"]`` is the quest the last ``recommend`` named, whose steps are weighed first. ``priority`` (what everything is ordered for, or None), ``applications`` (every one, in order), ``next`` (the one that asks for attention now, or None), ``why``, ``quiet`` and ``next_at``."""
        ...

    def learned(self, history: Mapping[str, Any], application_id: str, waiting: str, outcome: str, now: str) -> Mapping[str, Any]:
        """The person's history with one more outcome (shown, answered or skipped) of an application, for the host to keep."""
        ...

    def first_steps(self, holdings: Mapping[str, Any], applications: Sequence[Mapping[str, Any]]) -> Sequence[Mapping[str, str]]:
        """Each quest's first open step (``quest_id``, ``quest_name``, ``text``) of the applications ``next`` listed, in the person's order of quests."""
        ...

    def recommend(self, steps: Sequence[Mapping[str, str]], ask: Callable[[str], str]) -> Mapping[str, str]:
        """``{"first", "why"}``: the quest whose first step comes first, compared with model calls (slow: call it off the request path); empty when there is nothing to compare."""
        ...
