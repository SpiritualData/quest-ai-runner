"""What the conversation is in the middle of, and the operations that change it: brainstorming, and a change waiting on a card.

Role: both are state the flow reads, each with operations beside Quest's own, judged like any other change. The judge of whether the person asked sees the
operation's sentence, which states the waiting change, so a plain yes is a yes to that one change. Removals and whatever reaches other people never wait on a
card (they are asks, approved by their button only), so these operations cannot run them."""
from __future__ import annotations

import json
import re
from typing import Any, Callable, Dict, FrozenSet, List, Mapping, Optional, Sequence, Set

from hubofhubs.api import Operation, Receipt, SystemOperating

from quest_ai_runner.body.hands.system_operations.cards import PART, run_step_of
from quest_ai_runner.body.muscle_memory.practiced_actions import cancel_item, run_waiting, view_of

BRAINSTORMING = "set_brainstorming"
RUN_WAITING, EDIT_WAITING, CANCEL_WAITING = "carry_out_waiting_change", "edit_waiting_change", "cancel_waiting_change"
BRAINSTORM, NORMAL = "brainstorm", "normal"
#: In a card's record: the reply that was the newest when a turn corrected it, so the next turn knows that the reply since was about this card.
CORRECTED_AFTER = "corrected_after"
#: What their words say about a card, given with a call to make it. A bare yes belongs to what was last spoken of, and code holds a call to that.
SAID_OF_CARD = "said_of_card"
NAMED, LAST_SPOKEN_OF, ONLY_THE_CHANGE = "they say which card to make, or to make them all", "a yes or go ahead that names no card", "a yes to changing the card"


HOLDS_ONLY = "the card holds nothing of that name, so call this again with the names it has: {names}"


def named(record: Mapping[str, Any]) -> str:
    """What the person calls a card: the name of what it would make or change."""
    given = [str(value or "") for step in record.get("proposed_steps") or () for key, value in (step.get("arguments") or {}).items() if key.split(PART)[-1] in ("title", "name")]
    return " and ".join(name for name in given if name) or str(record.get("title") or "the card")


def waiting_cards(conversation: Sequence[Mapping[str, Any]]) -> Dict[str, Mapping[str, Any]]:
    """The replies whose card still waits, the newest first, by the name of the card. Earlier ones count: a remark in between doesn't drop a card, and a second one beside it would make the
    change twice."""
    found: Dict[str, Mapping[str, Any]] = {}
    for entry in reversed(conversation):
        if isinstance(entry.get("record"), Mapping) and entry["record"].get("state") == "awaiting_approval":
            name = named(entry["record"])
            found[name if name not in found else f"{name} ({len(found) + 1})"] = entry
    return found


def last_spoken_of(conversation: Sequence[Mapping[str, Any]], cards: Mapping[str, Mapping[str, Any]]) -> FrozenSet[str]:
    """The cards the newest reply was about: the one under it, and those it corrected."""
    replies = [entry for entry in reversed(conversation) if entry.get("by") == "assistant"][:2]
    before = str(replies[1].get("id") or "") if len(replies) > 1 else ""
    return frozenset(name for name, entry in cards.items() if entry is replies[0] or (before and entry["record"].get(CORRECTED_AFTER) == before))


def stated(record: Mapping[str, Any]) -> str:
    """The waiting change, with every value it would run with."""
    return "; ".join(f"{step.get('call', '').replace('_', ' ')} {json.dumps(step.get('arguments') or {}, default=str)}" for step in record.get("proposed_steps") or ())


def without(record: Mapping[str, Any], names: Set[str]) -> Dict[str, Any]:
    """``record`` with ``names`` neither among its values nor among what it asks for."""
    def left(steps: Any) -> List[Dict[str, Any]]:
        return [{**step, "arguments": {key: value for key, value in (step.get("arguments") or {}).items() if key not in names}} for step in steps or ()]
    declared = dict(record.get("declared") or {})
    if declared.get("fields"):
        declared["fields"] = [field for field in declared["fields"] if field.get("name") not in names]
    return {**record, "declared": {**declared, "steps": left(declared.get("steps"))}, "proposed_steps": left(record.get("proposed_steps"))}


def edited(record: Mapping[str, Any], changes: Mapping[str, Any]) -> Optional[Dict[str, Any]]:
    """``record`` with the values of ``changes``; None when one names nothing on the card. An empty value takes that detail off the card ("right after dinner" instead of 18:00):
    kept as an empty one, it would be asked for, though nobody wants it. One the change can't do without stays, and is asked for."""
    arguments = {name: dict(value) for name, value in (record.get("arguments") or {}).items()}
    if not changes or not set(changes) <= set(arguments):
        return None
    dropped = {name for name, value in changes.items() if value is None or (isinstance(value, str) and not value.strip()) or value == []}
    dropped -= {field.get("name") for field in (record.get("declared") or {}).get("fields") or () if field.get("required")}
    if dropped and set(arguments) - dropped:
        record, arguments = without(record, dropped), {name: value for name, value in arguments.items() if name not in dropped}
        changes = {name: value for name, value in changes.items() if name not in dropped}
    for name, value in changes.items():
        arguments[name] = {"value": value, "source": "stated"}
    steps = [{**step, "arguments": {**step["arguments"], **{k: v for k, v in changes.items() if k in step["arguments"]}}} for step in record["proposed_steps"]]
    return {**record, "arguments": arguments, "proposed_steps": steps}


def read_as(view: Mapping[str, Any], names: Mapping[str, Any]) -> Sequence[str]:
    """The changed values as the card shows them, by their labels; keys and ids are no words for a person, so what has no shown form is left out."""
    fields = {field.get("name"): field for field in view.get("parameters") or ()}
    shown = {str(fields[name].get("display") or value): fields[name].get("label") or name for name, value in names.items() if name in fields and not name.endswith("_id")}      # one date held under two names is read once
    return [f"{label}: {value}" for value, label in shown.items() if value]


class ConversationOperations(SystemOperating):
    """A system's operations and those on the conversation's own state. A class because it keeps what the turn did to that state."""

    def __init__(self, system: SystemOperating, chat: Any, means: Any, emit: Callable[[Dict[str, Any]], None]):
        self.system, self.chat, self.means, self.emit = system, chat, means, emit
        self.cards = waiting_cards(chat.conversation)
        self.records: Dict[str, Mapping[str, Any]] = {name: entry["record"] for name, entry in self.cards.items()}      # as this turn leaves them
        self.newest_reply = next((str(entry.get("id") or "") for entry in reversed(chat.conversation) if entry.get("by") == "assistant"), "")
        self.current = last_spoken_of(chat.conversation, self.cards) if self.cards else frozenset()
        self.targets: Dict[str, Dict[str, Any]] = {}      # what became of each card, by its name

    def own(self) -> Mapping[str, Operation]:
        found = []
        if self.chat.mode == BRAINSTORM:
            found.append(Operation(BRAINSTORMING, "Brainstorming ends: changes can be made again.", serves="They ask to stop only talking it through and start doing.",
                                   not_for="More ideas, questions or opinions while they keep thinking it through.", effect="changes", ends_only_talk=True))
        elif self.chat.mode == NORMAL and not self.chat.docs_only:      # a plan that opens only the documentation has nothing to talk through
            found.append(Operation(BRAINSTORMING, "Brainstorming starts: nothing is changed until they say to.",
                                   serves="They ask to brainstorm or talk it through without anything being done.", not_for="A question, or an idea to save.",
                                   effect="changes"))
        if self.cards:
            many = len(self.cards) > 1
            names = tuple(dict.fromkeys(key for record in self.records.values() for key in record.get("arguments") or {}))
            what = "; ".join(f"\u201c{name}\u201d: {stated(record)}" for name, record in self.records.items()) if many else stated(next(iter(self.records.values())))
            one = "The waiting change that `card` names" if many else "The change waiting on the card"
            ends = f". Each card takes its own call, and this one says nothing about the others: a yes to both or all is a call for each. The cards: {what}." if many else f": {what}."
            last = " and ".join(f"\u201c{name}\u201d" for name in self.current)
            other = f" Another card than the one last spoken of, on a yes that names none. Last spoken of: {last or 'none of them'}." if len(self.current) < len(self.cards) else ""
            which = {"card": {"type": "string", "enum": list(self.cards), "description": "The card they mean, by its name. Values for one card never go onto another."}} if many else {}
            needed = ["card"] if many else []
            says = {SAID_OF_CARD: {"type": "string", "enum": [NAMED, LAST_SPOKEN_OF, ONLY_THE_CHANGE], "description": f"What their words say about this card. A yes that names no card is about the one last spoken of: {last or 'none of them, so ask which they mean'}."}}
            changes = {"type": "object", "required": needed, "properties": {**which, "changes": {"type": "object", "properties": {name: {} for name in names}, "additionalProperties": False, "description": f"Every value that has to change, by name, among: {', '.join(names)}. A name or a text that mentions the changed detail is one of them."}}}
            found += [
                Operation(RUN_WAITING, f"{one} is made{ends}", serves="They say to make it: a yes to the question whether to make it, or a go ahead, with or without a changed detail.",
                          not_for="A change that is not the one on the card. A yes to correcting the card, which only changes what it says: " + EDIT_WAITING + "." + other,
                          inputs={**changes, "required": [*needed, SAID_OF_CARD], "properties": {**changes["properties"], **says}}, effect="changes"),
                Operation(EDIT_WAITING, f"{one} gets the values they give, and still waits{ends}",
                          serves="A changed detail of it with no word to make it, a yes to correcting it, or something they changed since that it no longer fits.", not_for="A yes to making it: " + RUN_WAITING + ".",
                          inputs={**changes, "required": [*needed, "changes"]}, effect="changes"),
                Operation(CANCEL_WAITING, f"{one} is dropped{ends}", serves="A no to it, or they say to drop or forget it.", not_for="A changed detail of it.",
                          inputs={"type": "object", "required": needed, "properties": which}, effect="changes")]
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

    def unshown(self, receipts: Sequence[Receipt]) -> Sequence[Receipt]:
        say = getattr(self.system, "unshown", None)
        return say(receipts) if say else ()

    def set_aside(self, receipts: Sequence[Receipt]) -> Callable[[], None]:
        return self.system.set_aside(receipts)

    def carry_out(self, name: str, inputs: Mapping[str, Any], person: str = "", subject: str = "") -> Receipt:
        if name not in self.own():
            return self.system.carry_out(name, inputs, person, subject)
        if name == BRAINSTORMING:
            return self.switch()
        card = self.meant(inputs)
        if card is None:
            return Receipt(name, "refused", "changes", why="more than one card waits, so say which with `card`: " + "; ".join(self.cards))
        held = self.records[card].get("arguments") or {}
        given = inputs.get("changes") if isinstance(inputs.get("changes"), Mapping) else {}
        changes = {key: value for key, value in given.items() if key not in held or str(held[key].get("value") or "") != str(value or "")}      # what the card says already is no change
        only_change = name == EDIT_WAITING or inputs.get(SAID_OF_CARD) == ONLY_THE_CHANGE
        if only_change and not changes and (given or name == RUN_WAITING):
            return Receipt(name, "already_so", "changes", said="The card says so already. Nothing happens until you say yes.")
        if name == RUN_WAITING and inputs.get(SAID_OF_CARD) == LAST_SPOKEN_OF and card not in self.current:
            last = " and ".join(f"\u201c{one}\u201d" for one in self.current)
            return Receipt(name, "refused", "changes", why=f"a yes that names no card is about {last}, not this one, so call this again with that card" if last else "a yes that names no card is about none of the cards that wait; ask which they mean")
        if only_change or (changes and name == RUN_WAITING and card not in self.current):      # under an earlier reply, "yes, change that too" answers what was said since: it corrects the card, and making it takes its own yes
            return self.edit(card, changes, name)
        return self.settle(card, changes, name, person)

    def meant(self, inputs: Mapping[str, Any]) -> Optional[str]:
        """The card a call is about; None when several wait and it doesn't say."""
        if len(self.cards) == 1:
            return next(iter(self.cards))
        plain = lambda name: " ".join(re.findall(r"\w+", name.casefold()))      # noqa: E731  a screen writes it with a capital or in quotes
        said = plain(str(inputs.get("card") or ""))
        exact = [name for name in self.cards if plain(name) == said]
        near = exact or [name for name in self.cards if said and (said in plain(name) or plain(name) in said)]
        return near[0] if len(near) == 1 else None

    def settle(self, card: str, changes: Mapping[str, Any], name: str, person: str) -> Receipt:
        waiting, message_id = self.records[card], str(self.cards[card].get("id") or "")
        record = edited(waiting, changes) if changes and name == RUN_WAITING else waiting
        if record is None:      # checked before the card is taken, so it can still be approved
            return Receipt(name, "refused", "changes", why=HOLDS_ONLY.format(names=", ".join(self.records[card].get("arguments") or {})))
        if not self.chat.claim_waiting(message_id):
            return Receipt(name, "already_so", "changes", said="That card was already run or cancelled.")
        if name == CANCEL_WAITING:
            out = cancel_item(waiting, self.run_step_for(record, person))
        else:
            out = run_waiting(record, {}, self.run_step_for(record, person))
        if not out.get("ok"):
            if not out.get("unfinished"):      # nothing was changed: it still waits. After a partial change it stays taken, so nothing runs twice
                self.chat.release_waiting(message_id)
                self.became(card, dict(waiting), view_of(waiting, self.run_step_for(record, person)))
            return Receipt(name, "failed", "changes", why=str(out.get("why") or "it did not run"))
        self.became(card, out["record"], out["view"], out["reply"])
        return Receipt(name, "done", "changes", said=out["reply"])

    def run_step_for(self, record: Mapping[str, Any], person: str) -> Any:
        """What runs a card's calls: as the one the card is for where the host says how, else as ``person``."""
        if self.chat.card_run_step:
            return self.chat.card_run_step(record)
        return run_step_of(self.means, person, str(record.get("request") or ""), shared=self.chat.shared)

    def edit(self, card: str, changes: Mapping[str, Any], name: str = EDIT_WAITING) -> Receipt:
        record = edited(self.records[card], changes)
        if record is None:
            return Receipt(name, "refused", "changes", why=HOLDS_ONLY.format(names=", ".join(self.records[card].get("arguments") or {})))
        view = view_of(record, self.run_step_for(record, self.chat.person))
        now = "; ".join(read_as(view, changes))
        which = f" \u201c{card}\u201d" if len(self.cards) > 1 else ""
        said = f"The card{which} is changed{': ' + now if now else ''}. Nothing happens until you say yes."
        record = {**record, CORRECTED_AFTER: self.newest_reply}
        self.records[card] = record
        self.became(card, record, view, said)
        return Receipt(name, "done", "changes", said=said)

    def became(self, card: str, record: Mapping[str, Any], view: Mapping[str, Any], content: Optional[str] = None) -> None:
        """What a card is now, for the host to store on the reply it stands under."""
        self.targets[card] = {"record": record, "view": view, "message_id": str(self.cards[card].get("id") or ""), **({"content": content} if content is not None else {})}

    @property
    def target(self) -> Optional[Dict[str, Any]]:
        """What this turn did to earlier cards, the last one first and the ``others`` with it."""
        last, *others = [*reversed(self.targets.values())] or [None]
        return {**last, "others": others} if others else last

    def switch(self) -> Receipt:
        on = self.chat.mode == NORMAL
        self.emit({"type": "mode_signal", "data": {"signal": "enter_brainstorm" if on else "exit_brainstorm"}})
        said = "Brainstorming is on: nothing is changed until you say to." if on else "Brainstorming is off: changes can be made again."
        return Receipt(BRAINSTORMING, "done", "changes", said=said)
