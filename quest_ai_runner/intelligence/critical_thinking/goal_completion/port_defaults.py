"""What a port of ``worked_goal`` does when a host has nothing to give it.

Role: the inert choices: say nothing, never stop, add nothing, know no limit and keep a plain record of a tier raise."""
from __future__ import annotations

from typing import Any, Mapping, Optional, Sequence


def quiet(line: str) -> None:  # standards-waive: logic-in-its-layer defaults of this runner's goal ports
    """Say nothing."""


def never() -> bool:
    return False


def nothing_added() -> Sequence[str]:
    return ()


def no_limit(model: str) -> bool:
    return False


def no_other_model(models: Sequence[str]) -> Sequence[str]:
    return ()


def no_widening(query: str, attempt: int) -> str:
    return ""


def no_form_fix(output: str, gap: str, brief: str) -> str:
    return ""


def plain_raise(model: str, finding: str) -> Optional[Mapping[str, Any]]:
    return {"reason": finding}
