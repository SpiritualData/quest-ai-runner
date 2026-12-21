"""The interface of RepSelecting: Protocols declared with ``@solution``. Importing this module runs nothing."""
from __future__ import annotations

import typing
from typing import Any, Mapping, Optional, Tuple
from esoi import solution


@solution("quest-representatives", kind="event", entry="resolve", example={"assignee_rep_id": "rep-1"})
@typing.runtime_checkable
class RepSelecting(typing.Protocol):
    """Chooses the one AI representative a task is for: the persona id and its skill folder, or nothing when the task names none."""

    def resolve(self, task: Mapping[str, Any]) -> Optional[Tuple[str, str]]: ...


@solution("declare-where-requests-and-decisions-go", kind="event", entry="routes", example={"person": "p1", "surfaces": ["chat"], "asks": []})
@typing.runtime_checkable
class RoutesDeclaring(typing.Protocol):
    """Declares, for one person, where their requests arrive (``surfaces``), which representative answers on each, and the decisions waiting with whose each is.
    Returns ``source_names``, ``representative_for`` (surface to representative), ``decisions_waiting`` (each with its ``assignee``, ``quest_id`` and ``can_answer``,
    false when the assignee is an account nobody answers for) and ``declarations``, the representative declarations the hub's Representing solution takes (the person's
    ``preferences.standing_answers`` among them). Reads nothing and calls no model."""

    def routes(self, person: str, surfaces: typing.Sequence[str] = (), representatives: Optional[Mapping[str, str]] = None, asks: typing.Sequence[Mapping[str, Any]] = (),
               system_accounts: typing.Sequence[str] = (), standing: typing.Sequence[str] = ()) -> Mapping[str, Any]: ...


@solution("declare-what-people-answer-and-correct", kind="event", entry="corrections", example={"person": "p1", "answered": {}})
@typing.runtime_checkable
class AnswersDeclaring(typing.Protocol):
    """Declares what one person has answered, each with its ``quest_scope``, the work it answers and when, and the names of the answers that stand for a given quest
    scope (the person's own, with no scope, and the quest's). Returns ``corrections`` and ``standing``. Reads nothing and calls no model."""

    def corrections(self, person: str, answered: Optional[Mapping[str, Any]] = None, scopes: Optional[Mapping[str, Any]] = None, quest_scope: str = "") -> Mapping[str, Any]: ...
