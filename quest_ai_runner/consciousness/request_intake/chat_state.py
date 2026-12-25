"""What the conversation is in the middle of, and the operations that change it: brainstorming, and a change waiting on a card.

Role: both are state the flow reads, each with operations beside Quest's own, judged like any other change. The judge of whether the person asked sees the
operation's sentence, which states the waiting change, so a plain yes is a yes to that one change. Removals and whatever reaches other people never wait on a
card (they are asks, approved by their button only), so these operations cannot run them."""
from __future__ import annotations

import json
from typing import Any, Callable, Dict, Mapping, Optional, Sequence

from hubofhubs.api import Operation, Receipt, SystemOperating

from quest_ai_runner.body.hands.system_operations.cards import run_step_of
from quest_ai_runner.body.muscle_memory.practiced_actions import cancel_item, run_waiting, view_of

BRAINSTORMING = "set_brainstorming"
RUN_WAITING, EDIT_WAITING, CANCEL_WAITING = "carry_out_waiting_change", "edit_waiting_change", "cancel_waiting_change"
BRAINSTORM, NORMAL = "brainstorm", "normal"


def waiting_record(conversation: Sequence[Mapping[str, Any]]) -> Optional[Mapping[str, Any]]:
    """The record of the card that waits under the newest reply, if one does. An older card is left to its own buttons."""
    newest = next((entry for entry in reversed(conversation) if entry.get("by") == "assistant"), None)
    record = (newest or {}).get("record")
    return record if isinstance(record, Mapping) and record.get("state") == "awaiting_approval" else None


def stated(record: Mapping[str, Any]) -> str:
    """The waiting change, with every value it would run with."""
    return "; ".join(f"{step.get('call', '').replace('_', ' ')} {json.dumps(step.get('arguments') or {}, default=str)}" for step in record.get("proposed_steps") or ())


def edited(record: Mapping[str, Any], changes: Mapping[str, Any]) -> Optional[Dict[str, Any]]:
    """``record`` with the values of ``changes``; None when one names nothing on the card."""
    arguments = {name: dict(value) for name, value in (record.get("arguments") or {}).items()}
    if not changes or not set(changes) <= set(arguments):
        return None
    for name, value in changes.items():
        arguments[name] = {"value": value, "source": "stated"}
    steps = [{**step, "arguments": {**step["arguments"], **{k: v for k, v in changes.items() if k in step["arguments"]}}} for step in record["proposed_steps"]]
    return {**record, "arguments": arguments, "proposed_steps": steps}


class ConversationOperations(SystemOperating):
    """A system's operations and those on the conversation's own state. A class because it keeps what the turn did to that state."""

    def __init__(self, system: SystemOperating, chat: Any, means: Any, emit: Callable[[Dict[str, Any]], None]):
        self.system, self.chat, self.means, self.emit = system, chat, means, emit
        self.waiting = waiting_record(chat.conversation)
        self.target: Optional[Dict[str, Any]] = None      # what became of the earlier card

    def own(self) -> Mapping[str, Operation]:
        found = []
        if self.chat.mode == BRAINSTORM:
            found.append(Operation(BRAINSTORMING, "Brainstorming ends: changes can be made again.", serves="They ask to stop only talking it through and start doing.",
                                   not_for="More ideas, questions or opinions while they keep thinking it through.", effect="changes", ends_only_talk=True))
        elif self.chat.mode == NORMAL:
            found.append(Operation(BRAINSTORMING, "Brainstorming starts: nothing is changed until they say to.",
                                   serves="They ask to brainstorm or talk it through without anything being done.", not_for="A question, or an idea to save.",
                                   effect="changes"))
        if self.waiting:
            names = ", ".join(self.waiting.get("arguments") or {})
            what = stated(self.waiting)
            changes = {"type": "object", "properties": {"changes": {"type": "object", "description": f"Values to change, by name, among: {names}."}}}
            found += [
                Operation(RUN_WAITING, f"The change waiting on the card is made: {what}.", serves="A yes or go ahead to it, with or without a changed detail.",
                          not_for="A change that is not the one on the card.", inputs=changes, effect="changes"),
                Operation(EDIT_WAITING, f"The change waiting on the card gets the values they give, and still waits: {what}.",
                          serves="A changed detail of it with no yes.", not_for="A yes to it: " + RUN_WAITING + ".",
                          inputs={**changes, "required": ["changes"]}, effect="changes"),
                Operation(CANCEL_WAITING, f"The change waiting on the card is dropped: {what}.", serves="A no to it.", not_for="A changed detail of it.",
                          effect="changes")]
        return {operation.name: operation for operation in found}

    def standards(self, name: str, inputs: Mapping[str, Any]) -> Sequence[Mapping[str, Any]]:
        say = getattr(self.system, "standards", None)
        return say(name, inputs) if say else ()

    def offered(self, request: str = "", person: str = "", subject: str = "") -> Sequence[Operation]:
        return (*self.own().values(), *self.system.offered(request, person, subject))

    def hold(self, name: str, inputs: Mapping[str, Any], person: str = "", subject: str = "") -> Receipt:
        if name in self.own():      # their words are the yes, and a mode is no record of theirs
            return self.carry_out(name, inputs, person, subject)
        return self.system.hold(name, inputs, person, subject)

    def carry_out(self, name: str, inputs: Mapping[str, Any], person: str = "", subject: str = "") -> Receipt:
        if name not in self.own():
            return self.system.carry_out(name, inputs, person, subject)
        if name == BRAINSTORMING:
            return self.switch()
        changes = inputs.get("changes") if isinstance(inputs.get("changes"), Mapping) else {}
        if name == EDIT_WAITING:
            return self.edit(changes)
        record = edited(self.waiting, changes) if changes and name == RUN_WAITING else self.waiting
        if record is None:      # checked before the card is taken, so it can still be approved
            return Receipt(name, "refused", "changes", why="the card holds nothing of that name")
        if not self.chat.claim_waiting():
            return Receipt(name, "already_so", "changes", said="That card was already run or cancelled.")
        if name == CANCEL_WAITING:
            out = cancel_item(self.waiting)
        else:
            out = run_waiting(record, {}, run_step_of(self.means, person, str(record.get("request") or "")))
        if not out.get("ok"):
            if not out.get("unfinished"):      # nothing was changed: it still waits. After a partial change it stays taken, so nothing runs twice
                self.chat.release_waiting()
                self.target = {"record": dict(self.waiting), "view": view_of(self.waiting)}
            return Receipt(name, "failed", "changes", why=str(out.get("why") or "it did not run"))
        self.target = {"record": out["record"], "view": out["view"], "content": out["reply"]}
        return Receipt(name, "done", "changes", said=out["reply"])

    def edit(self, changes: Mapping[str, Any]) -> Receipt:
        record = edited(self.waiting, changes)
        if record is None:
            return Receipt(EDIT_WAITING, "refused", "changes", why="the card holds nothing of that name")
        said = "The card now has " + ", ".join(f"{name}: {value}" for name, value in changes.items()) + ". Nothing changes until it is run."
        self.waiting = record
        self.target = {"record": record, "view": view_of(record), "content": said}
        return Receipt(EDIT_WAITING, "done", "changes", said=said)

    def switch(self) -> Receipt:
        on = self.chat.mode == NORMAL
        self.emit({"type": "mode_signal", "data": {"signal": "enter_brainstorm" if on else "exit_brainstorm"}})
        said = "Brainstorming is on: nothing is changed until you say to." if on else "Brainstorming is off: changes can be made again."
        return Receipt(BRAINSTORMING, "done", "changes", said=said)
