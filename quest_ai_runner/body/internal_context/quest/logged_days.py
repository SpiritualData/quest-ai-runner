"""Which entries of a Quest habit or log count as done. The days are counted by the hub (``logged_days_line``)."""
from __future__ import annotations

from typing import Any, Mapping

from hubofhubs.api import logged_days_line

__all__ = ["counts_as_done", "logged_days_line"]
NOT_DONE = frozenset({"no", "skipped", "missed"})


def counts_as_done(values: Mapping[str, Any]) -> bool:      # standards-waive: logic-in-its-layer completionType is a field only Quest stores
    """Whether a Quest collection entry says it was done: a habit's entry can say that day was skipped."""
    return str(values.get("completionType") or values.get("status") or "yes").strip().lower() not in NOT_DONE
