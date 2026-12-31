"""The changes of a chat turn as the record under its reply: waiting with Run, Edit and Cancel, or done with Undo.

Role: it puts the flow's changes into the record the chat already stores and acts on (the hub's ``operation_records``), so the same buttons work, and states for
a later turn what was changed and what takes it back. Nothing here reads the words of a message to decide anything."""
from __future__ import annotations

from dataclasses import dataclass, replace
from datetime import date
from typing import Any, Dict, FrozenSet, List, Mapping, Optional, Sequence, Tuple

from hubofhubs.api import Receipt

from quest_ai_runner.body.hands.system_operations.held_values import GOAL_FIELDS, gave_back, standing
from quest_ai_runner.body.muscle_memory.argument_provenance import source_of
from quest_ai_runner.body.muscle_memory.operation_actions import fields_for
from quest_ai_runner.body.muscle_memory.practiced_actions import ALSO, EDITED, KEPT, PART, view_of
from quest_ai_runner.body.muscle_memory.reply_presentation import Names
from quest_ai_runner.body.hands.system_operations.hand_off import ANY_COMPUTER, connected
from quest_ai_runner.body.muscle_memory.standard_operations import default_practiced_operations

#: Reads a card needs for the names behind ids.
NAME_READS = ("find_quest", "list_quest_goals")
#: Inputs nobody is shown.
UNSEEN = frozenset(("user_asked_for_this_field", "confirm_delete", "human_statement", "of_no_quest", "question_id"))
#: The key under which a change's own result names the call that takes it back.
TAKE_BACK = "take_back"


#: Beside ``sentence``: the same said so that it stays true after the button, for a chat whose reply is not rewritten.
TOLD_SENTENCE = "sentence_that_stays_true"


@dataclass(frozen=True)
class Waiting:
    """One change on a card: the operation, its inputs, its quest and the sentence that says what it would do."""
    operation: str
    inputs: Mapping[str, Any]
    quest_id: str
    sentence: str


def declaration_of(operation: str, inputs: Mapping[str, Any]) -> Mapping[str, Any]:
    """The practiced operation whose one write is ``operation``, which says how it is shown, corrected and undone. {} when none is declared."""
    name = operation
    if operation == "create_quest_goal":
        name = "place_goal_at_time" if inputs.get("start_time") else "add_goal"
    if operation == "update_goal":
        name = "move_goal_to_period" if inputs.get("period") else "move_goal" if inputs.get("start_time") or inputs.get("due_date") else operation
    return next((dict(entry) for entry in default_practiced_operations() if entry.get("name") == name), {})


#: Card titles where the operation's own name is a maker's word.
TITLES = {"hand_to_environment": "Work for your environment"}


def title_of(operation: str, declared: Mapping[str, Any]) -> str:
    return str(declared.get("title") or TITLES.get(operation) or operation.replace("_", " ").capitalize())


def own_inputs(arguments: Mapping[str, Any]) -> Dict[str, Any]:
    """The inputs of one change under the operation's own names, without the number they carry on a card with several."""
    return {key.split(PART, 1)[-1]: value for key, value in arguments.items()}


def arguments_of(changes: Sequence[Tuple[str, Mapping[str, Any]]], words: str, spec_of, subject: str) -> Tuple[List[dict], List[dict], Dict[str, dict]]:
    """(steps, fields, arguments) of the calls of a card. With several, each input's name carries the number of its change."""
    steps, fields, arguments = [], [], {}
    for number, (operation, inputs) in enumerate(changes, 1):
        prefix = f"{number}{PART}" if len(changes) > 1 else ""
        seen = {key: value for key, value in inputs.items() if key not in UNSEEN}
        steps.append({"call": operation, "from": "request", "writes": True, "arguments": {f"{prefix}{key}": value for key, value in inputs.items()}})
        own = steps[-1]["fields"] = []      # which inputs are this change's: a value for one never goes to the other
        for field in fields_for(spec_of(operation), seen):
            value = seen.get(field["name"])
            source = source_of(field, value, words, Names(), subject or None)
            field = {**field, "name": f"{prefix}{field['name']}", "required": bool(field["required"]) and value not in (None, "")}
            fields.append(field)
            own.append(field["name"])
            arguments[field["name"]] = {"value": value, "source": source}
    return steps, fields, arguments


def record_of(state: str, changes: Sequence[Tuple[str, Mapping[str, Any]]], words: str, spec_of, subject: str = "") -> Dict[str, Any]:
    """The record of the changes of one turn, ``awaiting_approval`` or ``done``."""
    steps, fields, arguments = arguments_of(changes, words, spec_of, subject)
    one = declaration_of(*changes[0]) if len(changes) == 1 else {}
    name = str(one.get("name") or changes[0][0]) if len(changes) == 1 else "several_changes"
    declared = {"name": name, "title": title_of(name, one), "steps": steps, "fields": fields, "reply": "result",
                **{key: one[key] for key in ("correct", "undo") if key in one}}
    return {"operation": name, "title": declared["title"], "kind": "write", "state": state, "request": words[:600], "arguments": arguments,
            "steps": [], "proposed_steps": [{"call": s["call"], "from": "request", "arguments": s["arguments"]} for s in steps] if state != "done" else [],
            "missing": [], "question": "", "before": {}, "items": len(changes), "reply_mode": "result", "declared": declared, "quests_flow": True}


#: How a declared undo names a value from before the change, and what counts as no such value.
BEFORE, NOTHING = "before.", (None, "", {}, [])


def without_untold(template: Mapping[str, Any], space: Mapping[str, Any]) -> Dict[str, Any]:
    """``template`` without the values from before the change that the change did not speak of: an entry that was new has none to put back. One that it gave as empty stays, and nothing is undone."""
    return {key: value for key, value in template.items() if not (isinstance(value, str) and value.startswith("{" + BEFORE) and value[1:-1] not in space)}


def kept_for_undo(operation: str, inputs: Mapping[str, Any]) -> FrozenSet[str]:
    """What a change gives back that its declared undo puts back, by name."""
    spec = declaration_of(operation, inputs).get("undo") or {}
    named = [*(spec.get("requires") or ()), *(str(v).strip("{}") for step in spec.get("steps") or () for v in (step.get("arguments") or {}).values())]
    return frozenset(name[len(BEFORE):] for name in named if name.startswith(BEFORE))


def filled(template: Mapping[str, Any], space: Mapping[str, Any]) -> Optional[Dict[str, Any]]:
    """``template``'s arguments with each ``{name}`` taken from ``space``; None when one is missing."""
    out = {}
    for key, value in template.items():
        if isinstance(value, str) and value.startswith("{") and value.endswith("}"):
            value = space.get(value[1:-1])
            if value in NOTHING:
                return None
        out[key] = value
    return out


def rows_of(found: Any) -> List[Mapping[str, Any]]:
    return [goal for group in (found or {}).get("period_groups") or () for goal in group.get("goals") or ()] if isinstance(found, Mapping) else []


def goal_row(client_factory: Any, inputs: Mapping[str, Any], quest_id: str) -> Optional[Mapping[str, Any]]:
    """The goal a call names, as it stands before the call. None when it names none or it can't be read."""
    if not (client_factory and inputs.get("goal_id")):
        return None
    try:
        client = client_factory()
        if not quest_id:      # a goal can be named with no quest: one of their own days, or one whose quest was left out
            return (client.get_goal(str(inputs["goal_id"])) or None) if hasattr(client, "get_goal") else None
        rows = rows_of(client.list_quest_goals(quest_id))
    except Exception:      # noqa: BLE001  without it the change is made all the same, with no earlier value told and no undo offered
        return None
    return next((row for row in rows if str(row.get("id") or row.get("goal_id") or "") == str(inputs.get("goal_id"))), None)


def before_of(operation: str, inputs: Mapping[str, Any], goal: Optional[Mapping[str, Any]]) -> Dict[str, Any]:
    """What a goal held before a change of it, under the change's own input names. {} when it can't all be known."""
    given = [key for key, value in inputs.items() if value not in (None, "") and key not in UNSEEN and key not in ("goal_id", "quest_id", "quest")]
    if any(key not in GOAL_FIELDS for key in given):      # nothing records what this one held, so an undo would leave it changed
        return {}
    changed = [key for key in GOAL_FIELDS if key in given]
    if "start_time" in changed and "due_date" not in changed:      # a time is written with its day
        changed.append("due_date")
    if operation != "update_goal" or goal is None or not changed:
        return {}
    held = {key: goal.get(GOAL_FIELDS[key]) or (goal.get("name") if key == "title" else None) for key in changed}
    if held.get("start_time"):
        held["start_time"] = str(held["start_time"]).split("T")[-1][:5]
    return {key: str(value) for key, value in held.items()} if all(value not in (None, "") for value in held.values()) else {}


def take_back_of(operation: str, inputs: Mapping[str, Any], data: Any, before: Optional[Mapping[str, Any]] = None) -> List[Dict[str, Any]]:
    """The calls that reverse one change, from what it replaced or from its declared undo and what the change was given and gave back. [] when it can't be taken back."""
    if before:
        return [{"call": operation, "arguments": {"goal_id": inputs.get("goal_id"), **before}}]
    named = data.get(TAKE_BACK) if isinstance(data, Mapping) else None
    if isinstance(named, Mapping) and named.get("call"):      # the operation itself says what takes it back
        return [{"call": str(named["call"]), "arguments": dict(named.get("arguments") or {})}]
    spec = declaration_of(operation, inputs).get("undo") or {}
    held = data if isinstance(data, Mapping) else {}
    space = {**held, **inputs, **{f"{BEFORE}{name}": value for name, value in held.items()}}      # what was there before a change is in what the change gave back
    if any(space.get(name) in NOTHING for name in spec.get("requires") or ()):      # it is not known what to put back
        return []
    calls = [(step.get("call"), filled(without_untold(step.get("arguments") or {}, space), space)) for step in spec.get("steps") or ()]
    return [{"call": call, "arguments": arguments} for call, arguments in calls if arguments is not None] if all(a is not None for _, a in calls) else []


def back_of_step(step: Mapping[str, Any]) -> List[Dict[str, Any]]:
    """``take_back_of`` for a step as a record keeps it."""
    return take_back_of(str(step.get("call")), step.get("arguments") or {}, step.get("data"), step.get("before"))


def numbered(values: Sequence[Mapping[str, Any]]) -> Dict[str, Any]:
    """The values of each change of a card under the names its inputs carry there (``arguments_of``)."""
    return {(f"{number}{PART}" if len(values) > 1 else "") + name: value for number, held in enumerate(values, 1) for name, value in held.items()}


def done_record(made: Sequence[tuple], words: str, spec_of, subject: str = "", stood: Optional[Mapping[str, Mapping[str, Any]]] = None) -> Dict[str, Any]:
    """The record of the changes just made, with what takes all of them back."""
    made = [(*change, "")[:6] for change in made]      # the sentence of the change is last, where one is kept
    record = record_of("done", [(operation, inputs) for operation, inputs, *_ in made], words, spec_of, subject)
    record["steps"] = [{"call": operation, "arguments": dict(inputs), "ok": True, "text": "", "before": dict(before), "said": said,
                        "data": {k: v for k, v in data.items() if isinstance(v, (str, int, float)) or k in (TAKE_BACK, KEPT) or k in kept_for_undo(operation, inputs)} if isinstance(data, Mapping) else {}}
                       for operation, inputs, data, _, before, said in made]
    backs = [take_back_of(operation, inputs, data, before) for operation, inputs, data, _, before, _ in made]
    declared = dict(record["declared"])
    declared.pop("undo", None)
    if backs and all(backs):
        declared["undo"] = {"template": "Undone.", "steps": [step for back in reversed(backs) for step in back]}
    if len(made) > 1:
        declared.pop("correct", None)
    was = numbered([{**gave_back(step), **((stood or {}).get(str((step["arguments"] or {}).get("goal_id") or "")) or {})} for step in record["steps"]])
    return {**record, "declared": declared, **({"was": was} if was else {})}


def made_together(record: Mapping[str, Any], ran: Sequence[Mapping[str, Any]]) -> Dict[str, Any]:
    """The record of a card with several changes after it ran, as ``done_record`` keeps them: each change with its own inputs, sentence and take back. ``ran``: what each gave, in order."""
    made = [(step["call"], own_inputs(step.get("arguments") or {}), gave.get("data"), "", gave.get("before") or {}, str(gave.get("text") or "")) for step, gave in zip(record.get("steps") or (), ran)]
    done = done_record(made, str(record.get("request") or ""), lambda name: None)
    return {**record, "steps": done["steps"], "items": len(made), "declared": {**record["declared"], "undo": done["declared"].get("undo") or {}}}


def where_it_runs(waiting: Waiting, computers: Sequence[str]) -> Dict[str, str]:
    """The computer a waiting hand-over goes to, so that its card names it and it can be changed there. Nothing for any other change."""
    if waiting.operation != "hand_to_environment" or not computers:
        return {}
    return {"environment": str(waiting.inputs.get("environment") or "") or (computers[0] if len(computers) == 1 else ANY_COMPUTER)}


def offer_computers(record: Dict[str, Any], computers: Sequence[str]) -> None:
    """Put the computers that can be chosen on the card's computer field."""
    choices = [*({"value": name, "label": name} for name in computers), {"value": ANY_COMPUTER, "label": "Any of your connected environments"}]
    for field in record["declared"]["fields"]:
        if field.get("type") == "environment":
            field.update(label="Where it runs", choices=choices)


def told_of_card(asked: Sequence[str], task: bool = False, reports_back: bool = False) -> str:
    """What the reply says of a card in a chat other people read. It names nothing on the card (a quest, goal or note may be the asker's own, which others there
    cannot open), and those words are not rewritten when the button is pressed, so they must still be true then. ``task``: what waits is work to run, so the reply says a
    task is set up and what starts it; ``reports_back``: this chat is one a finished task posts its result into."""
    if task:
        after = " Its result is posted in this chat when it finishes." if reports_back else ""
        return f"I have a task ready for this. It starts only when you choose Run on its card, which only you can see.{after}"
    one = "a card" if len(asked) == 1 else "cards"
    return f"I put this on {one} for your yes. Only you can see {'it' if len(asked) == 1 else 'them'}."


def finished(chat: Any, means: Any, system: Any) -> Dict[str, Any]:
    """What a turn's changes add to its result: ``practiced`` (what the screen shows), ``practiced_record`` (what is stored), the card's ``sentence``."""
    if not chat.cards:
        return {}
    spec_of = means.registry.get if means.registry else lambda name: None
    run_step = run_step_of(means, chat.person, chat.words)
    out: Dict[str, Any] = {}
    record = None
    if system.waiting:
        computers = connected(means.environment)
        changes = [(w.operation, {**w.inputs, **({"quest_id": w.quest_id} if w.quest_id else {}), **where_it_runs(w, computers)}) for w in system.waiting]
        record = record_of("awaiting_approval", changes, chat.words, spec_of, chat.subject)
        offer_computers(record, computers)
        out["sentence"] = " ".join(w.sentence for w in system.waiting)
        out[TOLD_SENTENCE] = told_of_card([w.sentence for w in system.waiting], task=all(w.operation == "hand_to_environment" for w in system.waiting),
                                          reports_back=str(chat.conv_id or "").startswith(("conv_", "qaconv_")))
        if system.turn.made:      # what was changed at once stays seen, and can be taken back, beside the card
            record[ALSO] = done_record(system.turn.made, chat.words, spec_of, chat.subject, system.turn.stood)
        was = numbered([standing(means.client_factory, operation, inputs, str(inputs.get("quest_id") or "")) for operation, inputs in changes])
        if was:
            record["was"] = was
    elif (undone := taken_back_record(chat.conversation, system.turn.made)) is not None:      # the earlier card says so; no second card
        entry, record = undone
        return {"practiced_target": {"record": record, "view": view_of(record, run_step), "message_id": str(entry.get("id") or "")}}
    elif system.turn.made:
        record = done_record(system.turn.made, chat.words, spec_of, chat.subject, system.turn.stood)
    if record is None:
        return out
    return {**out, "practiced": view_of(record, run_step), "practiced_record": record}


def records_in(conversation: Sequence[Mapping[str, Any]]) -> List[Tuple[Mapping[str, Any], Mapping[str, Any]]]:
    """(entry, record) of every change earlier replies hold, the oldest first; what a reply changed at once comes before what waits on its card."""
    held = [(entry, entry["record"]) for entry in conversation if isinstance(entry.get("record"), Mapping)]
    return [pair for entry, record in held for pair in (*([(entry, record[ALSO])] if isinstance(record.get(ALSO), Mapping) else ()), (entry, record))]


def taken_back_record(conversation: Sequence[Mapping[str, Any]], made: Sequence[tuple]) -> Optional[Tuple[Mapping[str, Any], Dict[str, Any]]]:
    """The newest earlier reply and its record, as undone, when the changes just made are all that takes it back. None otherwise."""
    entry, last = next(((e, r) for e, r in reversed(records_in(conversation)) if r.get("state") in ("done", "corrected")), (None, None))
    if last is None or not made:
        return None
    ids = lambda name, inputs: (name, tuple(sorted(str(v) for k, v in inputs.items() if k.endswith("_id") and k != "quest_id")))      # noqa: E731
    wanted = {ids(back["call"], back["arguments"]) for step in last.get("steps") or () for back in back_of_step(step)}
    if not wanted or wanted != {ids(name, inputs) for name, inputs, *_ in made}:
        return None
    undone = {**last, "state": "undone"}
    return entry, undone if last is entry["record"] else {**entry["record"], ALSO: undone}


def run_step_of(means: Any, person: str, words: str = "", shared: bool = False):
    """``run_step(call, arguments)`` for a button under a reply: the person pressed it, so nothing waits again. ``shared``: what it says is read by others."""
    from quest_ai_runner.body.hands.system_operations.entries import Turn
    from quest_ai_runner.body.hands.system_operations.quest_operations import carry_out_approved
    from quest_ai_runner.world.tools.tools import ToolContext

    def run_step(call: str, arguments: Mapping[str, Any]) -> Dict[str, Any]:
        given = {key: value for key, value in own_inputs(arguments).items() if value not in (None, "")}
        if call in NAME_READS:
            result = means.registry.invoke(call, given, ToolContext(user_id=person, meta={"user_id": person}))
            return {"ok": bool(result.ok), "text": result.text, "data": result.data}
        turn = Turn(message=words, shared=shared)
        receipt = carry_out_approved(means, call, given, person, str(given.get("quest_id") or ""), turn)
        data, before = (turn.made[-1][2], turn.made[-1][4]) if turn.made else (None, {})
        ok = receipt.state in ("done", "already_so", "handed_on")
        return {"ok": ok, "text": receipt.said if ok else receipt.why, "data": data, "before": before, "unknown": receipt.state == "unknown"}

    return run_step


def replaced_since(step: Mapping[str, Any], about: str) -> bool:
    """Whether an answer this step saved is no longer the one kept, by the lines of ``about`` that name its question."""
    data = step.get("data") or {}
    named, value = f"[{data.get('question_id')}]", str((data.get("kept") or {}).get("value") or "")
    now = [line for line in about.splitlines() if named in line]
    return bool(value and now) and not any(value in line for line in now)


def changes_in(record: Mapping[str, Any], about: str = "") -> List[str]:
    """What a stored record says happened, one line for each change, with what takes it back. ``about``: what is so now, by which an answer replaced since is told as that and no more, since its
    old words beside the new ones read as two records that disagree."""
    if isinstance(record.get(ALSO), Mapping):
        return [*changes_in(record[ALSO], about), *changes_in({key: value for key, value in record.items() if key != ALSO}, about)]
    state = str(record.get("state") or "")
    if state in ("awaiting_approval", "asking"):
        return [f"waiting on the card, not made: {s['call']} {s['arguments']}" for s in record.get("proposed_steps") or ()]
    if state not in ("done", "corrected"):
        return [f"{state}: {record.get('title')}"]
    lines = []
    for step in record.get("steps") or ():
        if replaced_since(step, about):
            lines.append(f"made: an answer to {step['data']['question_id']}, which the person has replaced since. Only the one kept now counts")
            continue
        back = back_of_step(step)
        undo = " Takes it back: " + "; ".join(f"{b['call']} {b['arguments']}" for b in back) if back else ""
        said = f"{step['said']} " if step.get("said") else ""
        lines.append(f"made: {said}Call: {step.get('call')} {step.get('arguments')} gave {step.get('data')}.{undo}")
    if record.get(EDITED):
        lines.append(f"the person set this themselves on the card, so it is what they want now, whatever they said before: {'; '.join(record[EDITED])}")
    return lines


def with_its_changes(entry: Mapping[str, Any], about: str = "") -> Mapping[str, Any]:
    """A conversation entry whose stored record is stated in its text. A reply that was only the receipt of an answer replaced since goes with it."""
    record = entry.get("record")
    if not isinstance(record, Mapping):
        return entry
    notes = "\n".join(changes_in(record, about))
    text = str(entry.get("text") or "")
    for step in (*((record.get(ALSO) or {}).get("steps") or ()), *(record.get("steps") or ())):
        if step.get("said") and replaced_since(step, about):
            text = text.replace(str(step["said"]), "").strip()
    return {"by": entry.get("by"), "text": f"{text}\n[{notes}]".strip()}


def last_change_of(conversation: Sequence[Mapping[str, Any]]) -> Optional[Tuple[str, List[Dict[str, Any]]]]:
    """(what undoing it reverses, in words; the calls that undo it) of the newest change made in this conversation, when it can be taken back. None
    otherwise, also when it was undone already."""
    record = next((r for _, r in reversed(records_in(conversation)) if r.get("state") in ("done", "corrected", "undone")), None)
    if record is None or record.get("state") == "undone":
        return None
    steps = list(record.get("steps") or ())
    backs = [back_of_step(step) for step in steps]
    if not steps or not all(backs):
        return None
    calls = [{"call": b["call"], "arguments": {**b["arguments"], **{k: v for k, v in (step.get("arguments") or {}).items() if k == "quest_id"}}}
             for step, back in reversed(list(zip(steps, backs))) for b in back]
    said = " ".join(str(step.get("said") or f"{step.get('call', '').replace('_', ' ')}.") for step in steps)
    return f"It was: {said}", calls


def waits_in(conversation: Sequence[Mapping[str, Any]]) -> Tuple[str, ...]:
    """What earlier replies proposed and still waits on its card, each by the name the person reads."""
    waiting = [e["record"] for e in conversation if isinstance(e.get("record"), Mapping) and e["record"].get("state") == "awaiting_approval"]
    named = [str(next((v for k, v in (step.get("arguments") or {}).items() if k.split(PART)[-1] in ("name", "title") and v), "")) for record in waiting for step in record.get("proposed_steps") or ()]
    return tuple(f"\u201c{name}\u201d (only proposed: it still waits on its card for their yes)" for name in dict.fromkeys(named) if name)


def take_backs_of(conversation: Sequence[Mapping[str, Any]]) -> FrozenSet[Tuple[str, str]]:
    """(operation, record id) of each call that takes back a change made earlier in this conversation."""
    found = set()
    for _, record in records_in(conversation):
        if record.get("state") not in ("done", "corrected"):
            continue
        for step in record.get("steps") or ():
            for back in back_of_step(step):
                found |= {(back["call"], str(value)) for key, value in back["arguments"].items() if key.endswith("_id")}
    return frozenset(found)


def taken_back(open_entry: Any, ruled: Any, take_backs: FrozenSet[Tuple[str, str]], asked: Mapping[str, bool]) -> Any:
    """An operation that waits for a yes, done at once where the call takes back what this conversation made: the person's own undo. ``asked``: how its tool is told that they asked."""
    def run(call):
        if any((ruled.operation.name, str(value)) in take_backs for key, value in call.inputs.items() if key.endswith("_id")):
            return open_entry.run(replace(call, inputs={**call.inputs, **asked}))
        if ruled.operation.open:
            return ruled.run(call)
        return Receipt(ruled.operation.name, "refused", ruled.operation.effect, why=ruled.operation.closed_because)
    return replace(ruled, run=run, operation=open_entry.operation)
