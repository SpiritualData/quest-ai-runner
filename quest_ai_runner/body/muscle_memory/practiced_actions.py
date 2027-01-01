"""Muscle Memory, what a person does with a direct operation after it ran or while it waits: see it, run it with edited values, correct it, undo it, cancel it.

Role: QAR's side of the hub's ``operation_records`` (``hubofhubs.api``): it supplies what knows Quest, the names of quests and goals shown for their ids (``Names``), the
options of a quest or goal parameter (the quests and open goals the person has, at most 25), the record of a move's original day and time, and the counters and
unlearning a correction or an undo owes (``practiced_outcomes``, ``labeled_examples_store.remove_example``). The Quest backend calls these functions from the routes
that run, correct, undo and cancel a message's operation, handing in the same governed ``run_step`` the chat uses, as the chatting person. Every function works from the
JSON record the hub's ``operation_record`` made and never raises: a failure is ``{"ok": False, "why": <plain words>}`` and the record is unchanged.
"""
from __future__ import annotations

import logging
from typing import Any, Callable, Dict, List, Mapping, Optional, Sequence

from hubofhubs.api import correct_operation, practiced_view, run_proposed, undo_operation, cancel_record

from quest_ai_runner.body.muscle_memory import practiced_outcomes
from datetime import date

from quest_ai_runner.body.muscle_memory.operation_actions import defaults_for, original_of
from quest_ai_runner.body.muscle_memory.reply_presentation import INTERNAL_ID, Names, has_internal_id, named_kind, plain_text

log = logging.getLogger("quest_ai_runner.muscle_memory")
OPTIONS_LIMIT = 25
QUESTS_READ_FOR_GOALS = 5
RunStep = Callable[[str, Mapping[str, Any]], Mapping[str, Any]]


class Kit:
    """The names and options for one record's view, from what ``run_step`` reads (``find_quest``, ``list_quest_goals``): nothing is read unless the record has a quest or
    goal parameter, and nothing twice."""

    def __init__(self, run_step: RunStep, names: Optional[Names] = None, context: str = ""):
        self.names = names or Names(context)
        self.base = run_step
        self.read_quests = bool(self.names.quests)
        self.read_goals = bool(self.names.goals)
        self.asked: set = set()

    def run(self, call: str, arguments: Mapping[str, Any]) -> Mapping[str, Any]:
        result = self.base(call, arguments)
        self.names.note(call, (result or {}).get("data"), str((result or {}).get("text") or ""))
        return result

    def prime(self, record: Mapping[str, Any]) -> "Kit":
        return self.ensure({str(field.get("type")) for field in (record.get("declared") or {}).get("fields") or () if isinstance(field, Mapping)})

    def ensure(self, kinds: Any) -> "Kit":
        """Read the quests (and for goal parameters the open goals) once, when a parameter of these ``kinds`` needs them."""
        try:
            if ("quest" in kinds or "goal" in kinds) and not self.read_quests:
                self.read_quests = True
                self.run("find_quest", {})
            if "goal" in kinds and not self.read_goals:
                self.read_goals = True
                for quest_id in list(self.names.quests)[:QUESTS_READ_FOR_GOALS]:
                    self.run("list_quest_goals", {"quest_id": quest_id, "open_only": True})
        except Exception:  # noqa: BLE001 -- names and options are a convenience; the view stands without them
            log.debug("could not read names for a practiced view", exc_info=True)
        return self

    def show(self, name: str, value: Any) -> Optional[str]:
        """What a person reads for ``value``; a quest or goal this turn has not named yet is read, so a reply names it rather than showing its key."""
        name = name.split(PART, 1)[-1]
        shown = self.names.show(name, value)
        kind = named_kind(name)
        if shown is None and kind and isinstance(value, str) and value:
            self.ensure({kind})
            if self.names.show(name, value) is None:
                self.read_one(kind, value)
            shown = self.names.show(name, value)
        return shown

    def read_one(self, kind: str, key: str) -> None:
        """Read one quest or goal by its id: the lists above hold one page of quests and the open goals of a few of them, and a day goal is on no quest."""
        if (kind, key) in self.asked:
            return
        self.asked.add((kind, key))
        try:
            if kind == "quest":
                self.run("find_quest", {"quest_id": key})
            else:
                self.run("list_quest_goals", {"goal_id": key})
        except Exception:  # noqa: BLE001 -- the view then says the name could not be read
            log.debug("could not read the name of %s %s", kind, key, exc_info=True)

    def choices(self, name: str, field: Mapping[str, Any]) -> List[Dict[str, str]]:
        if field.get("choices") is not None:      # listed when the record was made
            return list(field["choices"])[:OPTIONS_LIMIT]
        self.ensure({str(field.get("type"))})
        rows = self.names.quests if field.get("type") == "quest" else self.names.goals
        return [{"value": key, "label": label} for key, label in list(rows.items())[:OPTIONS_LIMIT]]


#: The key under which a change's own result says what it now holds and where ({"id", "name", "question", "value", "quest", "quest_id"}), so the screen can show the value and open it.
#: ``said`` beside it is the sentence of the change: a reply that is only that sentence is not shown twice.
KEPT = "kept"
#: The key under which a reply's record holds the record of what was changed at once, beside the change that waits on its card.
ALSO = "also"
#: The key under which a record holds what the person set on its card themselves, each as "Start time: 7:00 PM", so the chat takes it as their newest word.
EDITED = "edited"
#: Whether the reply says more than the change on its card does.
TOLD = "told"
#: On a view: the change was only put up for the person's approval, nothing exists yet.
ASKED_APPROVAL = "askedApproval"
#: The key under which a record holds what each input it changes held before, by input name, so a saved card still says it.
WAS = "was"
#: Between the number of a change and the name of its input, on a card that holds several changes.
PART = "."


def view_of(record: Mapping[str, Any], run_step: Optional[RunStep] = None, names: Optional[Names] = None, context: str = "") -> Dict[str, Any]:
    """The ``practiced`` object (the contract of the screen) for a record; with ``run_step`` the quest and goal names and options are read first."""
    kit = Kit(run_step, names, context) if run_step is not None else Kit(lambda call, arguments: {}, names, context)
    if run_step is not None:
        kit.prime(record)
    kept = [step["data"][KEPT] for step in record.get("steps") or () if isinstance((step.get("data") or {}).get(KEPT), Mapping)] if record.get("state") in ("done", "undone") else []
    said = str(((record.get("declared") or {}).get("undo") or {}).get("template") or "Undone.") if record.get("state") == "undone" else " ".join(str(step.get("said") or "") for step in record.get("steps") or ()).strip()
    also = {ALSO: view_of(record[ALSO], run_step, kit.names)} if isinstance(record.get(ALSO), Mapping) else {}
    view = practiced_view(record, kit.show, kit.choices)
    if record.get(TOLD) and not view["parameters"] and record.get("arguments"):      # several changes made at once: the plan that was answered stays readable, though none of it is edited here
        view["parameters"] = practiced_view({**record, "state": "awaiting_approval"}, kit.show, kit.choices)["parameters"]
    for parameter in view["parameters"]:
        number, several, _ = parameter["name"].partition(PART)
        if several:      # the screen sets the values of each change apart
            parameter["group"] = number
    told_before(record, view["parameters"], kit)
    without_ids(view["parameters"])
    second = same_day({p["name"]: (p["type"], p["value"]) for p in view["parameters"]})
    view["parameters"] = [p for p in view["parameters"] if p["name"] not in second]      # one day held under two names is shown once, as the day
    # Carried out as far as an ask for the person's approval: the screen must not call that done.
    asked = record.get("state") == "done" and any((step.get("data") or {}).get("decision_id") and not (step.get("data") or {}).get("created") for step in record.get("steps") or ())
    return {**view, **({KEPT: kept, "said": said} if kept else {}), **({TOLD: True} if record.get(TOLD) else {}), **({ASKED_APPROVAL: True} if asked else {}), **also}


#: What a value reads as when what it points at cannot be read: a person is never shown an id.
UNREAD = {"quest": "A quest whose name could not be read", "goal": "A goal whose name could not be read", "": "An item whose name could not be read"}


def without_ids(parameters: List[Dict[str, Any]]) -> None:
    """Put words where a display (or its earlier value) is still a bare id."""
    for parameter in parameters:
        kind = named_kind(parameter["name"].split(PART, 1)[-1])
        for key in ("display", WAS):
            shown = str(parameter.get(key) or "")
            if shown and (INTERNAL_ID.fullmatch(shown) or (kind and key == "display" and shown == str(parameter.get("value")))):
                parameter[key] = UNREAD[kind]
        for option in parameter.get("options") or ():
            if INTERNAL_ID.fullmatch(str(option.get("label") or "")) or (kind and option.get("label") == option.get("value")):
                option["label"] = UNREAD[kind]


def told_before(record: Mapping[str, Any], parameters: List[Dict[str, Any]], kit: "Kit") -> None:
    """Give each parameter that changed something its earlier value, read the way its new one is (``was``)."""
    was = record.get(WAS) or {}
    if not was:
        return
    then = {**record, "state": "awaiting_approval", "arguments": {name: {"value": value} for name, value in was.items()}}
    shown = {p["name"]: p["display"] for p in practiced_view(then, kit.show)["parameters"]}
    for parameter in parameters:
        if shown.get(parameter["name"]):
            parameter[WAS] = shown[parameter["name"]]


def same_day(held: Mapping[str, Any]) -> Dict[str, str]:
    """Of ``held`` (each input's name to its type and value): the text inputs that hold the same day as a date input of the same change, each with the name of that date input."""
    group = lambda name: name.partition(PART)[0] if PART in name else ""      # noqa: E731
    days = {(group(name), str(value)): name for name, (kind, value) in held.items() if kind == "date" and value}
    return {name: days[(group(name), value)] for name, (kind, value) in held.items() if kind == "text" and isinstance(value, str) and value and (group(name), value) in days}


def with_same_day(record: Mapping[str, Any], parameters: Mapping[str, Any]) -> Dict[str, Any]:
    """``parameters`` as the person set them, and the day they changed also under the second name the card does not show: what is saved holds one day, not two."""
    arguments, given = record.get("arguments") or {}, dict(parameters or {})
    held = {str(f.get("name")): (str(f.get("type")), (arguments.get(str(f.get("name"))) or {}).get("value")) for f in (record.get("declared") or {}).get("fields") or () if isinstance(f, Mapping)}
    for name, shown in same_day(held).items():
        if given.get(shown):
            given[name] = given[shown]
    return given


def with_also(record: Mapping[str, Any], became: Mapping[str, Any]) -> Dict[str, Any]:
    """``became`` still holding what the same reply had changed at once, and that it told more than its card: running or dropping the card changes nothing about either. What stood before stays too: it is what the person saw and said yes to."""
    return {**became, **{key: record[key] for key in (ALSO, TOLD, WAS) if record.get(key)}}


def with_edits(record: Mapping[str, Any], became: Mapping[str, Any], parameters: Mapping[str, Any], show: Callable[[str, Any], Optional[str]]) -> Dict[str, Any]:
    """``became`` with what the person set on the card that ``record`` did not say."""
    held = record.get("arguments") or {}
    labels = {str(field.get("name")): str(field.get("label") or field.get("name")) for field in (record.get("declared") or {}).get("fields") or ()}
    edits = [f"{labels[name]}: {show(name, value) or value}" for name, value in (parameters or {}).items()
             if name in labels and value not in (None, "") and str(value) != str((held.get(name) or {}).get("value") or "")]
    return {**became, **({EDITED: edits} if edits else {})}


def finished(operation: str, kind: str) -> None:
    try:
        practiced_outcomes.record(kind, operation)
    except Exception:  # noqa: BLE001
        log.debug("could not count a practiced outcome", exc_info=True)


def run_waiting(record: Mapping[str, Any], parameters: Mapping[str, Any], run_step: RunStep, ask: Optional[Callable[[str], str]] = None, context: str = "") -> Dict[str, Any]:
    """Run an operation that waited (``awaiting_approval``, or ``asking`` with the values now given) with the person's possibly edited ``parameters``."""
    if record.get("state") not in ("awaiting_approval", "asking"):
        return {"ok": False, "why": "nothing is waiting to run"}
    ran: List[Mapping[str, Any]] = []

    def noted(call: str, arguments: Mapping[str, Any]) -> Mapping[str, Any]:
        ran.append(kit.run(call, arguments))
        return ran[-1]

    kit = Kit(run_step, context=context).prime(record)
    out = run_proposed(record, with_same_day(record, parameters), noted, ask, kit.show, plain_text, has_internal_id, approve="never", capture=original_of, defaults=defaults_for(date.today()))
    if not out.get("direct"):
        return {"ok": False, "why": str(out.get("why") or "it could not run"), "missing": out.get("missing") or [], "done": out.get("done") or []}
    if out.get("state") == "unfinished":       # something was changed, or nobody knows whether it was: what the person reads says which, and the button is not a way to do it twice
        return {"ok": False, "why": out["reply"], "missing": [], "done": out.get("steps") or [], "unfinished": True}
    finished(str(out.get("operation", "")), "direct")
    became, reply = with_edits(record, with_also(record, out["record"]), parameters, kit.show), out["reply"]
    from quest_ai_runner.body.hands.system_operations.cards import gave_back, made_together, numbered, own_inputs      # it builds on this module
    said = [gave_back({**step, "arguments": own_inputs(step.get("arguments") or {}), "data": gave.get("data"), "before": gave.get("before")})
            for step, gave in zip(record.get("proposed_steps") or (), ran)]
    was = {**numbered(said), **(record.get(WAS) or {})}
    if int(record.get("items") or 1) > 1:
        became, reply = made_together(became, ran), " ".join(str(one.get("text") or "") for one in ran).strip()
    became = {**became, **({WAS: was} if was else {})}
    return {"ok": True, "reply": reply, "record": became, "view": view_of(became, run_step, kit.names), "model_calls": out.get("model_calls", 0)}


def correct_item(record: Mapping[str, Any], parameters: Mapping[str, Any], run_step: RunStep, ask: Optional[Callable[[str], str]] = None, context: str = "") -> Dict[str, Any]:
    """Apply changed parameters to the same item (never a second one)."""
    kit = Kit(run_step, context=context).prime(record)
    out = correct_operation(record, with_same_day(record, parameters), kit.run, ask, kit.show, plain_text, has_internal_id)
    if not out.get("ok"):
        return {"ok": False, "why": str(out.get("why") or "it could not be corrected")}
    if not out.get("unchanged"):
        finished(str(record.get("operation", "")), "corrected")
    became = with_edits(record, with_also(record, out["record"]), parameters, kit.show)
    return {"ok": True, "reply": out["reply"], "record": became, "view": view_of(became, run_step, kit.names), "unchanged": bool(out.get("unchanged"))}


def undo_item(record: Mapping[str, Any], run_step: RunStep, context: str = "") -> Dict[str, Any]:
    """Reverse the operation; unlearns the wording that made it."""
    kit = Kit(run_step, context=context).prime(record)
    out = undo_operation(record, kit.run, kit.show)
    if not out.get("ok"):
        return {"ok": False, "why": str(out.get("why") or "it could not be undone")}
    if not out.get("unchanged"):
        finished(str(record.get("operation", "")), "undone")
        unlearn(record)
    became = with_also(record, out["record"])
    return {"ok": True, "reply": out["reply"], "record": became, "view": view_of(became, run_step, kit.names), "unchanged": bool(out.get("unchanged"))}


def cancel_item(record: Mapping[str, Any], run_step: Optional[RunStep] = None) -> Dict[str, Any]:
    """Cancel an operation that waited: nothing ran."""
    if record.get("state") not in ("awaiting_approval", "asking"):
        return {"ok": False, "why": "only an operation that is waiting can be cancelled"}
    cancelled = with_also(record, cancel_record(record))
    return {"ok": True, "reply": "Cancelled. Nothing was changed.", "record": cancelled, "view": view_of(cancelled, run_step)}


def unlearn(record: Mapping[str, Any]) -> None:
    """An undo says the wording it was carried out for was not a request for that operation: the learned example of that request is removed (off the reply path)."""
    from quest_ai_runner.body.muscle_memory.standard_operations import unlearn_from_direct_turn
    unlearn_from_direct_turn(str(record.get("request", "")), {"direct": True, "operation": record.get("operation"), "steps": [dict(s, ok=True) for s in record.get("steps") or ()]})
