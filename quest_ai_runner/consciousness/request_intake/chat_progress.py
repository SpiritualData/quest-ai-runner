"""What a person sees while a request runs: one line for what is being done, one for what came of it, and the work trace.

Role: every word comes from the step's own name and inputs or from a receipt, with no model call, so nothing is claimed before a receipt says it."""
from __future__ import annotations

import uuid
from typing import Any, Callable, Dict, List, Mapping, Sequence

from hubofhubs.api import Passage, Receipt, WorkTrace, domain_of

#: First words of operations that only read, and what the person sees for them.
READING = {"list": "Looking up", "find": "Looking for", "read": "Reading", "search": "Searching", "get": "Reading"}
#: First words of operations that change something. Said as being prepared, which is so whether it is done at once or waits for the person's yes: a receipt says what came of it.
CHANGING = {**dict.fromkeys(("add", "create", "send", "propose"), "Preparing"), **dict.fromkeys(("change", "update", "set", "move", "mark"), "Preparing a change to"),
            "remove": "Preparing to remove", "delete": "Preparing to remove", "log": "Preparing", "record": "Preparing", "track": "Preparing"}
#: Operations whose own names are not words a person would use for them.
WORDED = {"web_search": "Searching the web for", "offer_subscription": "Checking what your plan includes for", "quest_guide": "Reading Quest's guide on", "quest_status": "Checking how the quest is going", "recommend_next": "Working out what comes next",
          "hand_to_ai_agent": "Handing to an AI agent:", "work_through_records": "Working through your records:", "hand_to_deep_worker": "Starting an AI agent on", "take_in_words": "Taking in what you said", "read_web_page": "Reading a web page", "list_quest_goals": "Looking at your goals", "list_quest_notes": "Reading your notes", "get_days": "Looking at your days", "remember_preference": "Keeping what you prefer:", "hand_over_goal": "Handing over the goal"}
#: The quick writes of a quest's own texts are named this way, then the field.
QUICK_WRITE = "quick_write_"
#: Reads of the public web, whose trace names the sites opened rather than records.
WEB_READS = ("web_search", "read_web_page")
#: Characters of an input shown in a progress line.
SHOWN = 80
#: What a request is busy with between its steps, for the person who waits.
BUSY = {"thinking": "Thinking it through", "answering": "Writing the reply", "checking": "Reading the reply over before you see it"}
WITH_THEIR_DAYS = "Thinking it through with your quests and days in view"
SAID_STATES = ("done", "already_so", "handed_on")


def busy_with(phase: str, whole_life: bool = False) -> str:
    """The line for a phase of the request flow, empty for one that has none. ``whole_life``: the person's days were read for this turn."""
    return WITH_THEIR_DAYS if phase == "thinking" and whole_life else BUSY.get(phase, "")


#: In the data of a progress line: what kind of step it is.
DOING = "doing"


def kind_of(operations: Sequence[str]) -> str:
    """The kind of step these operations are together: ``changing`` where one of them changes something, then ``web``, then ``reading``; ``working`` for anything else."""
    first = {operation.partition("_")[0] for operation in operations}
    return ("changing" if first & set(CHANGING) or any(o.startswith(QUICK_WRITE) for o in operations) else "web" if set(operations) & set(WEB_READS) else
            "reading" if first & set(READING) or set(operations) & {"quest_guide", "quest_status", "recommend_next"} else "working")


def doing(operation: str, inputs: Mapping[str, Any]) -> str:  # standards-waive: logic-in-its-layer words the names Quest gives its operations
    """One step in plain words: what is being done, never that it is done."""
    first, _, rest = operation.partition("_")
    named = next((str(inputs[key]) for key in ("title", "name", "question", "query", "text", "goal") if inputs.get(key)), "")
    if len(named) > SHOWN:
        named = named[:SHOWN].rsplit(" ", 1)[0].rstrip(" ,.;:") + "\u2026"
    named = f" \u201c{named}\u201d" if named else ""
    if operation in WORDED:
        return f"{WORDED[operation]}{named}"
    if operation.startswith(QUICK_WRITE):
        return f"{CHANGING['update']} {operation.removeprefix(QUICK_WRITE).replace('_', ' ')}{named}"
    verb = READING.get(first) or CHANGING.get(first)
    if verb and rest:
        return f"{verb} {rest.removeprefix('quest_').replace('_', ' ')}{named}"
    return f"Working on it{named}"      # an operation nobody has worded: its own name is never shown


def together(lines: Sequence[str]) -> str:
    """Several steps under way as one line, each said once."""
    first, *rest = dict.fromkeys(lines)
    return ", ".join((first, *(line[:1].lower() + line[1:] for line in rest)))


class Trace:
    """The records and web pages the request's reads gave, as the two steps of the chat's work trace."""

    def __init__(self, emit: Callable[[Dict[str, Any]], None], audience: str):
        self.trace = WorkTrace(lambda event: emit(event.to_dict()), trace_id=uuid.uuid4().hex, viewer_may_see_titles=audience == "owner")
        self.records: Dict[str, str] = {}
        self.sites: Dict[str, str] = {}

    def note(self, receipts: Sequence[Receipt], inputs: Sequence[Mapping[str, Any]]) -> None:
        records, sites = len(self.records), len(self.sites)
        for receipt, given in zip(receipts, inputs):
            if receipt.effect != "reads" or receipt.state != "done":
                continue
            if receipt.operation == "read_web_page" and receipt.passages:
                domain = domain_of(str(given.get("url") or ""))
                if domain:
                    self.sites[domain] = domain
            elif receipt.operation not in WEB_READS:
                for passage in receipt.passages:
                    self.record(passage)
        if len(self.records) > records:
            self.update("records", "retrieve-context-within-a-token-budget", "records", "workTrace.records.looking", self.records)
        if len(self.sites) > sites:
            self.update("web", "search-the-web", "sources", "workTrace.web.reading", self.sites)

    def record(self, passage: Passage) -> None:
        if passage.where:
            self.records[passage.reference or passage.where] = passage.where

    def update(self, step: str, solution: str, kind: str, label: str, found: Mapping[str, str]) -> None:
        named = {name: ref for ref, name in found.items()}      # several records read from one place are one line, counted each
        items: List[Dict[str, str]] = [{"ref": ref, "label": name} for name, ref in named.items()]
        self.trace.update(step, solution_id=solution, kind=kind, label_key=label, state="done", counts={"found": len(found), "read": len(found)}, items=items)
