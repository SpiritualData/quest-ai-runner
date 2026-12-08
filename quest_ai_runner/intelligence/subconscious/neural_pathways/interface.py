"""The interface of PathwayLog: a Protocol declared with ``@solution``. Importing this module runs nothing."""
from __future__ import annotations

from typing import Any, List, Mapping, Protocol, runtime_checkable
from esoi import solution


@solution("neural-pathways", kind="event", entry="load", example="user-id")
@runtime_checkable
class PathwayLog(Protocol):
    """Where the turns a consumer's person has had are kept, for the hub's neural pathways to learn the usual steps from. ``scope`` names whose log it is (a
    consumer passes its own user id), so one person's turns never reach another's. ``load`` returns the entries, newest last, each as ``request``, ``steps``
    (``{kind, name, args}``), ``met``, ``age_days`` and ``scope_tags``; ``record`` keeps one entry (``request``, ``steps``, ``met``, ``scope_tags``; the log stamps
    the time). Both are best-effort and never raise: a failing store loads nothing and records nothing."""

    def load(self, scope: str) -> List[Mapping[str, Any]]: ...

    def record(self, scope: str, entry: Mapping[str, Any]) -> None: ...
