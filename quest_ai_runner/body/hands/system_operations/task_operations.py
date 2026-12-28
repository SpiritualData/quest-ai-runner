"""What a queued task's request can do: Quest's operations for a chat, with the worker offered for any work and without what only a person's message has.

Role: it changes which operations are listed. Every call is carried out by the operations it wraps, so who may do what is decided where it always was."""
from __future__ import annotations

from dataclasses import replace
from typing import Any, Mapping, Sequence

from hubofhubs.api import Operation, Receipt, SystemOperating

WORKER = "hand_to_deep_worker"
#: Not offered to a queued task: its brief is not the person's own message, the task already is the AI agent's piece of work (a run nobody ordered starts no
#: further background work), and the worker is offered as itself rather than as a way through many records.
NOT_FOR_A_TASK = frozenset(("take_in_words", "hand_to_ai_agent", "work_through_records"))


class TaskOperations(SystemOperating):
    """A class because it holds the two it lists from: ``lean``, the chat's operations, and ``quest``, the ones they stand for."""

    def __init__(self, lean: Any, quest: Any, folder: str = ""):
        self.lean, self.quest, self.folder = lean, quest, folder

    def offered(self, request: str = "", person: str = "", subject: str = "") -> Sequence[Operation]:
        worker = self.quest.entries()[WORKER].operation
        if self.folder:      # without it a model names a folder of its own, and the worker is sent to the wrong place
            worker = replace(worker, does=f"{worker.does} It works in {self.folder}, where the task's files are.")
        return (worker, *(o for o in self.lean.offered(request, person, subject) if o.name not in NOT_FOR_A_TASK))

    def standards(self, name: str, inputs: Mapping[str, Any]) -> Sequence[Mapping[str, Any]]:
        return self.lean.standards(name, inputs)

    def carry_out(self, name: str, inputs: Mapping[str, Any], person: str = "", subject: str = "") -> Receipt:
        return self.lean.carry_out(name, inputs, person, subject)

    def hold(self, name: str, inputs: Mapping[str, Any], person: str = "", subject: str = "") -> Receipt:
        if name == WORKER:      # the work was asked for by the task itself; what the worker changes is held in its own process (``CHANGES_ASK``)
            return self.lean.carry_out(name, inputs, person, subject)
        return self.lean.hold(name, inputs, person, subject)
