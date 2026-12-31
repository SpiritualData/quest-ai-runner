"""What a request can do where the worker runs on the person's own computer, as at a terminal or a channel: the worker is offered as itself.

Role: it changes which operations are listed. Every call is carried out by the operations it wraps, so who may do what is decided where it always was."""
from __future__ import annotations

from dataclasses import replace
from typing import Any, Callable, Mapping, Sequence

from hubofhubs.api import Operation, Receipt, SystemOperating

from quest_ai_runner.body.hands.system_operations.task_operations import WORKER

#: The chat's way through many records, which says it keeps no file. Here the worker itself does that and more.
MANY_RECORDS, LATER = "work_through_records", "hand_to_ai_agent"
NOW = ("A worker on this computer does a piece of work now and reports what it did: it reads, edits and makes files here, runs commands and code, and "
       "researches in depth.")


class LocalOperations(SystemOperating):
    """A class because it holds the operations it lists from."""

    def __init__(self, lean: Any, folder: str = ""):
        self.lean, self.folder = lean, folder

    def offered(self, request: str = "", person: str = "", subject: str = "") -> Sequence[Operation]:
        worker = replace(self.lean.quest.entries()[WORKER].operation, does=NOW + self.where(), serves="Anything to be done on their files or computer while they wait.")
        kept = [replace(o, does="A task queued for an AI agent to do later, or for a teammate's AI. It has not run when this is done.",
                        serves="Work they want at a later time, or done by somebody else's AI.", not_for="Work to be done now: " + WORKER + ".")
                if o.name == LATER else o for o in self.lean.offered(request, person, subject) if o.name != MANY_RECORDS]
        return (worker, *kept)

    def where(self) -> str:
        """Without the folder, a model names one of its own and the worker is sent to the wrong place."""
        return f" It works in {self.folder}, where the files they name are." if self.folder else ""

    def standards(self, name: str, inputs: Mapping[str, Any]) -> Sequence[Mapping[str, Any]]:
        return self.lean.standards(name, inputs)

    def carry_out(self, name: str, inputs: Mapping[str, Any], person: str = "", subject: str = "") -> Receipt:
        return self.lean.carry_out(name, inputs, person, subject)

    def hold(self, name: str, inputs: Mapping[str, Any], person: str = "", subject: str = "") -> Receipt:
        return self.lean.hold(name, inputs, person, subject)

    def unshown(self, receipts: Sequence[Receipt]) -> Sequence[Receipt]:
        return self.lean.unshown(receipts)

    def set_aside(self, receipts: Sequence[Receipt]) -> Callable[[], None]:
        return self.lean.set_aside(receipts)
