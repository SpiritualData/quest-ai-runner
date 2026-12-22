"""Quest's interface of Learn from feedback: the items that still owe somebody something and the standing instructions, which its members read at the
start of a request. Declaring the Protocol here makes a parameter typed with it a need of that solution rather than an option. The ledger that keeps
the items is the hub's; Quest names it as its own arm (``learn-from-feedback:ledger``, the one its records select) so that the selection applies.
Importing this module runs nothing."""
from __future__ import annotations

from typing import Protocol, runtime_checkable

from esoi import implementation, solution
from hubofhubs.api import FeedbackKeeping as LedgerReading, FeedbackLedger


@solution("learn-from-feedback", kind="event", entry="open_items", example="quest-id")
@runtime_checkable
class FeedbackKeeping(LedgerReading, Protocol):
    """What a person asked for and what became of it: the open items on a card and the standing instructions."""


@implementation("learn-from-feedback", "ledger")
class QuestLedger(FeedbackLedger):
    """The hub's file-backed feedback ledger, unchanged."""
    REQUIRES = ()      # a small file beside the lane's state; in memory without a path
