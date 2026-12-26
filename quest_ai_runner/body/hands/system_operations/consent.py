"""What waits for the person's yes before it happens, and what the chat does not do at all.

Role: a change that can't be taken back, reaches other people, spends or opens access ends in ``waiting`` on Quest's own approval path, or on the host's where it
keeps calls for a yes (``Means.hold``). Where there is neither, the operation is closed or the call refused, with the reason, so the reply says where the person can
do it themselves. The rules go by what an
operation does and by what a call was given, never by the words of a message."""
from __future__ import annotations

from dataclasses import replace
from typing import Any, Callable, Dict, List, Mapping, Optional, Sequence

from hubofhubs.api import Receipt

from quest_ai_runner.body.hands.quest_operations.tools_quest_ops import resolve_member
from quest_ai_runner.body.hands.system_operations.entries import Call, Entry, Means
from quest_ai_runner.body.hands.system_operations.held import held_for_yes

#: Effects that can't be taken back once they happen. An operation with one is carried out only where the system itself holds it for a yes.
FINAL_EFFECTS = frozenset(("removes", "sends", "spends"))
#: Operations that only file something on the person's approval queue.
HELD_BY_THE_SYSTEM = frozenset(("file_email_draft", "draft_email_for_approval", "propose_calendar_block"))
#: Operations whose result others can use to reach the person.
OPENING_ACCESS = frozenset(("create_scheduling_link",))
#: Inputs that name who something is for. Naming somebody else puts it in front of them at once.
PEOPLE_INPUTS = ("assignee", "assignee_user_id", "assigned_to_user_id", "assigned_to_user_ids", "owner_user_ids")

CANNOT_HOLD = "it can't be taken back and Quest can't hold it for your yes yet, so you do it yourself in the app"
OPENS_ACCESS = "it lets other people book time with you and Quest can't hold it for your yes yet, so you do it yourself in the app"
REACHES_OTHERS = ("it would put this in front of somebody else and Quest can't hold it for your yes yet. Leave the name out to keep it as your own, "
                  "or do it in the app")
NAME_THEM = "a message to the quest's whole recipient list can't be held for your yes yet. Name each address, or send it from the app"
DRAFTS_INSTEAD = ("An email is drafted for each named address and put in the person's approval queue. Nothing is sent until they approve it there.")


def closed(entry: Entry, why: str) -> Entry:
    return replace(entry, operation=replace(entry.operation, open=False, closed_because=why))


def given_in(inputs: Mapping[str, Any]) -> List[Mapping[str, Any]]:
    """The call's inputs and every record nested in them: a step of a workflow, a new goal inside a task."""
    found = [inputs]
    for value in inputs.values():
        for part in value if isinstance(value, (list, tuple)) else [value]:
            if isinstance(part, Mapping):
                found += given_in(part)
    return found


def others_named(inputs: Mapping[str, Any], person: str) -> bool:
    """Whether a call names anybody but the person, anywhere in what it was given."""
    named: List[Any] = []
    for given in given_in(inputs):
        for key in PEOPLE_INPUTS:
            value = given.get(key)
            named += value if isinstance(value, (list, tuple)) else [value]
    if str(inputs.get("active") or "") == "on":       # a booking link that is turned on again
        return True
    return any(value and str(value) != person for value in named)


def own_name_settled(inputs: Mapping[str, Any], person: str, members: Callable[[], Sequence[Mapping[str, Any]]]) -> Dict[str, Any]:
    """The call with the person's own name or address given as their id, wherever it names people, so that a thing they keep for themselves does not count as put in front of
    somebody else. ``members`` lists who is on the quest and is read only when a call names somebody. A name that two people share stays as it was given, and so waits for a yes."""
    if not person or not others_named(inputs, person):
        return dict(inputs)
    on_quest = members()

    def settled(value: Any) -> Any:
        if isinstance(value, (list, tuple)):
            return [settled(one) for one in value]
        return person if value and resolve_member(value, on_quest)[0] == person else value

    def within(given: Mapping[str, Any]) -> Dict[str, Any]:
        return {key: settled(value) if key in PEOPLE_INPUTS else within(value) if isinstance(value, Mapping)
                else [within(part) if isinstance(part, Mapping) else part for part in value] if isinstance(value, (list, tuple)) else value
                for key, value in given.items()}
    return within(inputs) if on_quest else dict(inputs)


def held_or(entry: Entry, means: Optional[Means], why: str) -> Entry:
    """``entry`` filing each call for a yes where the host keeps calls, else closed with ``why``."""
    if means is None or means.hold is None:
        return closed(entry, why)
    where = means.held_where.replace("your", "their")
    does = f"{entry.operation.does} Nothing happens until they say yes {where}."
    return replace(entry, run=lambda call: held_for_yes(entry, means, call, PEOPLE_INPUTS), operation=replace(entry.operation, does=does))


def only_for_the_person(entry: Entry, means: Optional[Means]) -> Entry:
    """``entry`` where a call that names somebody else is filed for a yes, or refused where the host keeps none."""
    def run(call: Call) -> Receipt:
        if not others_named(call.inputs, call.person):
            return entry.run(call)
        if means is None or means.hold is None:
            return Receipt(entry.operation.name, "refused", entry.operation.effect, why=REACHES_OTHERS)
        return held_for_yes(entry, means, call, PEOPLE_INPUTS)
    return replace(entry, run=run)


def as_drafts(email: Entry, draft: Entry) -> Entry:
    """Sending an email, carried out as one draft for each address on the approval queue."""
    def run(call: Call) -> Receipt:
        addresses = [str(address).strip() for address in call.inputs.get("to") or () if str(address).strip()]
        if not addresses or not all("@" in address[1:] for address in addresses):
            return Receipt(email.operation.name, "refused", "sends", why=NAME_THEM)
        text = {key: call.inputs[key] for key in ("subject", "body", "cc") if call.inputs.get(key)}
        return one_receipt(email.operation.name, {address: draft.run(replace(call, inputs={**text, "to": address})) for address in addresses})
    return replace(email, run=run, operation=replace(email.operation, does=DRAFTS_INSTEAD))


def one_receipt(name: str, drafts: Mapping[str, Receipt]) -> Receipt:
    """What became of several drafts: waiting when each is on the queue, else the one that went worst, saying which did not get there."""
    missed: Dict[str, Receipt] = {address: receipt for address, receipt in drafts.items() if receipt.state != "waiting"}
    if not missed:
        first = next(iter(drafts.values()))
        return Receipt(name, "waiting", "sends", why=f"Drafted to {', '.join(drafts)} and waiting for your approval. Nothing was sent.",
                       reference=first.reference)
    state = "unknown" if any(r.state == "unknown" for r in missed.values()) else next(iter(missed.values())).state
    held = [address for address in drafts if address not in missed]
    drafted = f" Drafted and waiting for your approval: {', '.join(held)}." if held else ""
    why = " ".join(f"{address}: {receipt.why or receipt.said}" for address, receipt in missed.items())
    return Receipt(name, state if state in ("refused", "failed", "unknown") else "unknown", "sends", why=why + drafted)


def with_consent(entries: Mapping[str, Entry], means: Optional[Means] = None) -> Mapping[str, Entry]:
    """Every operation under the rules above. One that is closed already stays as it is."""
    draft = entries.get("file_email_draft")

    def ruled(name: str, entry: Entry) -> Entry:
        if not entry.operation.open:
            return entry
        if name == "send_quest_email" and draft is not None and draft.operation.open:
            return as_drafts(entry, draft)
        if entry.operation.effect in FINAL_EFFECTS and name not in HELD_BY_THE_SYSTEM:
            return held_or(entry, means, CANNOT_HOLD)
        return held_or(entry, means, OPENS_ACCESS) if name in OPENING_ACCESS else only_for_the_person(entry, means)

    return {name: ruled(name, entry) for name, entry in entries.items()}
