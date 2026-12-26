"""The receipt of one tool call: the hub's state for the tool's typed outcome, a sentence for a change and passages for a read."""
from __future__ import annotations

from dataclasses import dataclass, replace
from typing import Any, Callable, Mapping, Optional, Sequence, Tuple

from hubofhubs.api import Passage, Receipt

from quest_ai_runner.body.hands.system_operations.sentences import ID_TOKEN, OWN_WORDS, plain, sentence, sentences_for, values_of
from quest_ai_runner.body.hands.system_operations.which_quest import ReachableQuest, name_of, states_of
from quest_ai_runner.consciousness.request_intake.local_time import person_day
from quest_ai_runner.world.tools.tools import ToolResult
from quest_ai_runner.world.tools.tools_status import ToolStatus, decision_id_of

#: Operations whose result is a record of one quest, so everybody in a chat on that quest may see it.
QUEST_RECORD_READS = frozenset(("list_quest_notes", "list_quest_goals", "list_quest_outcomes", "list_asks", "list_open_decisions_for_quest",
                                "list_quest_workflows", "find_quest_experiments", "find_earlier_quest_investigations", "read_spec_records"))
#: Words of an operation's name that say how it was read, which nobody needs to see.
READ_WORDS = frozenset(("list", "get", "read", "find", "search", "quest"))
PUBLIC_READS = frozenset(("search_scientific_literature",))
STATE_OF_STATUS = {ToolStatus.APPLIED: "done", ToolStatus.NOOP: "already_so", ToolStatus.HELD: "waiting",
                   ToolStatus.REFUSED: "refused", ToolStatus.FAILED: "failed", ToolStatus.UNKNOWN: "unknown"}


@dataclass(frozen=True)
class ReadFrom:
    """Where a read was made: the operation, the quest it read, the quest the chat is on and the quests that can be named."""
    operation: str
    quest_id: str = ""
    subject: str = ""
    quests: Optional[Sequence[ReachableQuest]] = None

    @property
    def open_to_all(self) -> bool:
        """True for a public source, and for a record of the quest the chat is on."""
        return self.operation in PUBLIC_READS or (self.operation in QUEST_RECORD_READS and bool(self.subject) and self.quest_id == self.subject)

    @property
    def place(self) -> str:
        label = f"the {' '.join(word for word in self.operation.split('_') if word not in READ_WORDS) or 'details'}"
        return f"{label} of {name_of(self.quest_id, self.quests)}" if self.quest_id else label

    def readable(self, text: str) -> str:
        """``text`` with every quest's id replaced by its name."""
        for quest in self.quests or ():
            text = text.replace(quest.quest_id, name_of(quest.quest_id, self.quests))
        return text


def note_passage(row: Mapping[str, Any], source: ReadFrom) -> Passage:
    return Passage(str(row.get("text") or ""), where=source.place, written_by=str(row.get("author_label") or row.get("author_kind") or ""),
                   written_on=person_day(row.get("created_at")), open_to_all=source.open_to_all)


def goal_passage(row: Mapping[str, Any], source: ReadFrom) -> Passage:
    """A goal, with its id in the text so that a later call can name it. Its due day is the day it is about."""
    state = "done" if row.get("completed") else "abandoned" if row.get("abandoned") else "open"
    owner = row.get("assignee_name") or "nobody named"
    text = f"{row.get('title')} [{state}, for {owner}] (goal_id {row.get('id')})" + (f": {row['text']}" if row.get("text") else "")
    return Passage(text, where=source.place, about=str(row.get("due") or ""), written_on=str(row.get("added_on") or ""),
                   reference=str(row.get("id") or ""), open_to_all=source.open_to_all)


#: The most text of a specification one read gives. What is over it is counted as not read, and one record can be read whole by its id.
SPEC_CHARS = 12000


def spec_passages(records: Mapping[str, Mapping[str, Mapping[str, Any]]], source: ReadFrom, whole: Sequence[str] = ()) -> Tuple[Tuple[Passage, ...], int]:
    """The records of a specification, one passage each, and how many there are. Named records come with every column, else each with what it is."""
    found, used = [], 0
    rows = [(table, record_id, row) for table, rows in records.items() for record_id, row in rows.items() if not whole or record_id in whole]
    for table, record_id, row in rows:
        shown = row if whole else {key: row[key] for key in ("name", "description", "purpose") if row.get(key)}
        text = f"{table} {record_id}: " + "; ".join(f"{key}: {value}" for key, value in shown.items())
        used += len(text)
        if used > SPEC_CHARS and found:
            break
        found.append(Passage(source.readable(text), where=f"the specification of {name_of(source.quest_id, source.quests)}", reference=str(record_id), open_to_all=source.open_to_all))
    return tuple(found), len(rows)


ROW_PASSAGES: Mapping[str, Callable[[Mapping[str, Any], ReadFrom], Passage]] = {"list_quest_notes": note_passage, "list_quest_goals": goal_passage}


def passages_of(result: ToolResult, source: ReadFrom, limit: int = 0) -> Tuple[Passage, ...]:
    """One passage for each row where the rows say who and when, else the whole text as one."""
    as_row = ROW_PASSAGES.get(source.operation)
    if as_row is not None and isinstance(result.data, list):
        rows = result.data[-limit:] if limit and source.operation == "list_quest_notes" else result.data
        return tuple(as_row(row, source) for row in rows)
    text = source.readable((result.text or "").strip())
    return (Passage(text, where=source.place, open_to_all=source.open_to_all),) if text else ()


def read_receipt(result: ToolResult, source: ReadFrom, limit: int = 0, whole: Sequence[str] = ()) -> Receipt:
    """What a read gave. A read that did not run is failed or refused with why, never an empty success."""
    state = STATE_OF_STATUS[result.status]
    if state not in ("done", "already_so"):
        why = plain(source.readable(result.text)) or "the read gave no answer"
        return Receipt(source.operation, "refused" if state == "refused" else "failed", why=why)
    if source.operation == "read_spec_records" and isinstance(result.data, Mapping):
        passages, count = spec_passages(result.data.get("records") or {}, source, whole)
        return Receipt(source.operation, "done", said="" if passages else "Nothing is written in that specification yet." if not whole else "No record there has that id.",
                       passages=passages, total=count if count > len(passages) else None, open_to_all=source.open_to_all)
    if isinstance(result.data, Mapping) and result.data.get("open_to_all") is True:      # the read itself kept only what every participant may see
        passages = tuple(replace(passage, open_to_all=True) for passage in passages_of(result, source, limit))
    else:
        passages = passages_of(result, source, limit)
    said = "" if passages else plain(source.readable(result.text)) or f"Nothing was found in {source.place}."
    total = result.total if result.total is not None and result.total >= len(passages) else None
    newest = source.operation == "list_quest_notes" and limit and len(passages) >= limit
    why = f"only the newest {len(passages)} notes were read, and there may be older ones" if newest else ""
    logged_on = result.data.get("quest_ids") or () if isinstance(result.data, Mapping) else ()
    states = states_of(logged_on, source.quests, source.subject) if passages else ()
    return Receipt(source.operation, "done", said=said, why=why, passages=passages + states, total=total + len(states) if total is not None else None, open_to_all=source.open_to_all)


def change_receipt(name: str, effect: str, inputs: Mapping[str, Any], result: ToolResult, quest: str,
                   quests: Optional[Sequence[ReachableQuest]] = None, shared: bool = False) -> Receipt:
    """What a change left so, in a sentence, or why it did not happen. Where others read (``shared``), a tool's own words and what its result holds are
    left out, since they may quote what a record held before."""
    state = STATE_OF_STATUS[result.status]
    data = result.data if isinstance(result.data, Mapping) else {}
    now, aim = sentences_for(name, values_of(inputs, {} if shared else data, quest))
    said_by_tool = "" if shared else plain(ReadFrom(name, quests=quests).readable(result.text))
    if name in OWN_WORDS and said_by_tool:
        now = sentence(said_by_tool)
    if data.get("state") == "left_alone":      # a goal of the same title that a person keeps: nothing was written
        state = "refused"
        said_by_tool = "a goal with that title is kept by a person, so it was left as it is"
    reference = decision_id_of(data) or decision_id_of(data.get("ask"))
    if state in ("done", "already_so"):
        if state == "done" and effect == "hands_on":
            state = "handed_on"
        said = f"It was already so: {now[0].lower() + now[1:]}" if state == "already_so" and name not in OWN_WORDS else now
        return Receipt(name, state, effect, said=said, reference=reference)
    if state == "waiting":
        return Receipt(name, state, effect, why=sentence(f"Waiting for a yes before this happens: {aim}"), reference=reference)
    if state == "unknown":
        return Receipt(name, state, effect, why=sentence(f"It was sent and not answered, so it may or may not have happened: {aim}. Check before trying again"))
    reason = ID_TOKEN.sub("(one of them)", said_by_tool) or "no reason was given"
    return Receipt(name, state, effect, why=f"{sentence(f'Not done: could not {aim}')} {sentence(reason)}")
