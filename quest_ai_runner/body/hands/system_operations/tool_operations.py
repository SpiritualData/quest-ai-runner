"""The runner's tools as the operations Quest declares: what each does, what it serves, what it changes, and how a call of one is carried out."""
from __future__ import annotations

import logging
from dataclasses import replace
from functools import partial
from typing import Mapping, Sequence

from esoi import implementation
from hubofhubs.api import Operation, Receipt, ScopedThreadPoolExecutor

from quest_ai_runner.body.hands.system_operations.cards import before_of, goal_row
from quest_ai_runner.body.hands.system_operations.held_values import goal_values
from quest_ai_runner.body.hands.system_operations.entries import READ_CHARS, Call, Entry, Means, Turn, with_quest_input
from quest_ai_runner.body.hands.system_operations.goal_facts import GOAL_OPERATIONS, goal_sentence
from quest_ai_runner.body.hands.system_operations.receipts import QUEST_RECORD_READS, ReadFrom, change_receipt, note_passage, read_receipt
from quest_ai_runner.body.hands.system_operations.which_quest import ReachableQuest, name_of, some_of
from quest_ai_runner.intelligence.critical_thinking.esoi_application.status_snapshot import PORTFOLIO_NOTES, PORTFOLIO_QUESTS
from quest_ai_runner.world.tools.tools import ToolContext, ToolSpec

log = logging.getLogger("quest-ai-runner.operations")

#: What a tool that writes does, by the first word of its name. A writing tool that fits none changes something.
EFFECT_OF_VERB = {"add": "adds", "create": "adds", "record": "adds", "remember": "adds", "propose": "adds", "delete": "removes",
                  "remove": "removes", "send": "sends"}
#: The tools the verb alone would get wrong: work given to another worker, a draft that goes outside once approved, and an entry taken out of a log, which its undo puts back whole.
EFFECT_OF_TOOL = {"create_task": "hands_on", "file_email_draft": "sends", "remove_collection_entry": "changes"}
#: Writes that go ahead with no quest.
QUEST_OPTIONAL = frozenset(("create_decision", "remember_preference", "create_task"))

#: Reads of one quest's records that are made in each of their quests when none is open or named.
READ_ACROSS = QUEST_RECORD_READS - {"list_asks", "read_spec_records"}

NEWEST_NOTES = 3
#: What a newest note is to the read it comes with.
OVER_THE_STATE, BESIDE_GOALS = "which holds where the current state says otherwise", "where days and limits are kept that no goal has"


def effect_of(spec: ToolSpec) -> str:
    if not spec.mutates:
        return "reads"
    return EFFECT_OF_TOOL.get(spec.name) or EFFECT_OF_VERB.get(spec.name.split("_", 1)[0], "changes")


#: A tool that only puts a card before the person, who confirms, edits or cancels it there.
ONLY_SHOWN = frozenset(("propose_quest_improvement",))


def operation_of(spec: ToolSpec) -> Operation:
    schema = spec.public_parameters()
    filled = set(spec.defaults)
    schema["required"] = [name for name in schema.get("required") or () if name not in filled]
    if "quest_id" in (schema.get("properties") or {}):
        schema = with_quest_input(schema)
    return Operation(name=spec.name, does=spec.full_description(), serves=spec.when_to_use or spec.description,
                     not_for=spec.when_not_to_use or "What another operation names as its own purpose.", inputs=schema, effect=effect_of(spec), only_shows=spec.name in ONLY_SHOWN)


def run_tool(means: Means, turn: Turn, spec: ToolSpec, call: Call) -> Receipt:
    """Call the tool through the registry, which keeps its guards, and state what came of it."""
    if spec.name in READ_ACROSS and not call.quest_id and not turn.shared:
        return run_across(means, turn, spec, call)
    if spec.name == "read_spec_records" and not call.quest_id:
        named = "" if turn.shared or not call.quests() else f": {some_of(call.quests())}"
        return Receipt(spec.name, "refused", missing=("quest",), why=f"no quest is open, and a specification is read for one quest at a time. Name the quest it is about{named}")
    given = {key: value for key, value in call.inputs.items() if key != "quest"}
    if "quest_id" in spec.properties() and call.quest_id:
        given["quest_id"] = call.quest_id
    if "quest_logs" in given:
        given["quest_logs"] = call.quest_id
    context = ToolContext(user_id=call.person or None, quest_id=call.quest_id or None, task_id=turn.meta.get("task_id"),
                          meta={**turn.meta, "read_chars": READ_CHARS})
    earlier = goal_row(means.client_factory, given, call.quest_id) if spec.name in GOAL_OPERATIONS else None
    if spec.name == "update_goal" and given.get("start_time") and not (given.get("due_date") or given.get("target_date")):      # a time needs its day
        day = (earlier or {}).get("scheduled_date")
        given.update({"due_date": str(day)[:10]} if day else {})
    before = before_of(spec.name, given, earlier)
    if spec.name == "update_goal" and earlier:      # for the card: each value that was there, where the undo above needs all of them
        turn.stood[str(given.get("goal_id"))] = goal_values(given, earlier)
    result = means.registry.invoke(spec.name, given, context)
    of_quests = isinstance(result.data, Mapping) and result.data.get("quest_ids")      # a log says which quests it belongs to
    quests = call.quests() if call.quest_id or of_quests else None
    if not spec.mutates:
        receipt = read_receipt(result, ReadFrom(spec.name, call.quest_id, call.subject, quests), int(given.get("limit") or 15), given.get("whole_record_ids") or ())
        if of_quests and receipt.passages:      # the written current state is told beside a log, and a note since may have overtaken it
            return with_newest_notes(receipt, means, [q for q in quests or () if q.quest_id in of_quests and q.stands], call, NEWEST_NOTES, OVER_THE_STATE)
        if spec.name == "list_quest_goals" and call.quest_id not in ("", *turn.noted) and receipt.state == "done":      # once a turn for each quest
            turn.noted.add(call.quest_id)
            return with_newest_notes(receipt, means, [q for q in quests or () if q.quest_id == call.quest_id], call, PORTFOLIO_NOTES, BESIDE_GOALS)
        return receipt
    quest = "your own days" if given.get("of_no_quest") else name_of(call.quest_id, quests)
    receipt = change_receipt(spec.name, effect_of(spec), means.registry.effective_args(spec, given, context), result, quest, quests, turn.shared)
    if spec.name in GOAL_OPERATIONS and receipt.state == "done" and not turn.shared:      # others read it: an earlier value is not told
        row = result.data if isinstance(result.data, Mapping) else {}
        row = row.get("goal") if isinstance(row.get("goal"), Mapping) else row
        facts = goal_sentence(spec.name, given, row, earlier, quest)
        receipt = replace(receipt, said=facts) if facts else receipt
    if result.status.value == "applied":
        turn.made.append((spec.name, dict(given), result.data, call.quest_id, before, receipt.said))
    return receipt


def with_newest_notes(receipt: Receipt, means: Means, quests: Sequence[ReachableQuest], call: Call, count: int, why: str) -> Receipt:
    """A read with the newest notes of its quest, since what somebody said of a day, a plan or a limit is often written only there."""
    found = []
    for quest in quests:
        try:
            notes = means.client_factory().list_quest_notes(quest.quest_id, limit=count)
        except Exception as error:      # noqa: BLE001  the read itself was made, and that is what was asked
            log.warning("newest notes not read: %s: %s", type(error).__name__, error)
            continue
        source = ReadFrom("list_quest_notes", quest.quest_id, call.subject, call.quests())
        found += [replace(passage, where=f"{passage.where}, {why}") for passage in (note_passage(note, source) for note in notes[-count:]) if passage.text]
    return replace(receipt, passages=receipt.passages + tuple(found), total=receipt.total + len(found) if receipt.total is not None else None) if found else receipt


def run_across(means: Means, turn: Turn, spec: ToolSpec, call: Call) -> Receipt:
    """A read of one quest's records, called while no quest is open and none is named: made in each of their quests, and each passage says which it is from. A question often names no quest,
    and the records are what tells which one it is about."""
    quests = call.quests()
    if not quests:
        return Receipt(spec.name, "failed", why="their quests could not be listed") if quests is None else Receipt(spec.name, "done", said="They have no quest yet.", open_to_all=True)
    near = list(quests)[:PORTFOLIO_QUESTS]
    with ScopedThreadPoolExecutor(max_workers=len(near)) as pool:
        found = list(pool.map(lambda quest: run_tool(means, turn, spec, replace(call, quest_id=quest.quest_id)), near))
    unread = [name_of(quest.quest_id, quests) for quest, receipt in zip(near, found) if receipt.state != "done"]
    if len(unread) == len(near):
        return found[0]
    left = [f"not read: {', '.join(unread)}"] * bool(unread) + [f"only {len(near)} of their {len(quests)} quests were read; name one of the others to read it"] * (len(quests) > len(near))
    passages = tuple(passage for receipt in found for passage in receipt.passages)
    return Receipt(spec.name, "done", said="" if passages else "Nothing was found in any of these quests.", why="; ".join(left), passages=passages)


def tool_entry(means: Means, turn: Turn, spec: ToolSpec) -> Entry:
    """One tool as an operation."""
    takes = "quest_id" in spec.properties() or "quest_logs" in spec.properties()
    needs = bool(spec.mutates) and "quest_id" in (spec.context_args or {}) and spec.name not in QUEST_OPTIONAL
    return Entry(operation_of(spec), partial(run_tool, means, turn, spec), takes_quest=takes, needs_quest=needs, keywords=tuple(spec.keywords))


@implementation("declare-what-quest-can-do", "operations_over_tools")
def tool_entries(means: Means, turn: Turn) -> Sequence[Entry]:
    """Every tool of the runner a model may call, and each one this deployment lacks, closed with what the registry says of it."""
    if means.registry is None:
        return ()
    listed = [tool_entry(means, turn, spec) for spec in means.registry.all() if not spec.flow_owned]
    for missing in means.registry.unavailable.values():
        closed = Operation(missing.name, missing.name.replace("_", " ").capitalize() + ".", serves=missing.note, not_for="Anything else.",
                           open=False, closed_because=missing.note)
        listed.append(Entry(closed, lambda call: Receipt(closed.name, "refused", why=closed.closed_because)))
    return listed
