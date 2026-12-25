"""What a person sees while a request runs: one line for what is being done, one for what came of it, and the work trace.

Role: every word comes from the step's own name and inputs or from a receipt, with no model call, so nothing is claimed before a receipt says it."""
from __future__ import annotations

import uuid
from typing import Any, Callable, Dict, List, Mapping, Sequence

from hubofhubs.api import Passage, Receipt, WorkTrace, domain_of

#: First words of operations that only read, and what the person sees for them.
READING = {"list": "Looking up", "find": "Looking for", "read": "Reading", "search": "Searching", "get": "Reading"}
#: Reads of the public web, whose trace names the sites opened rather than records.
WEB_READS = ("web_search", "read_web_page")
#: Characters of an input shown in a progress line.
SHOWN = 80
SAID_STATES = ("done", "already_so", "handed_on")


def doing(operation: str, inputs: Mapping[str, Any]) -> str:  # standards-waive: logic-in-its-layer words the names Quest gives its operations
    """One step in plain words: what is being done, never that it is done."""
    first, _, rest = operation.partition("_")
    named = next((str(inputs[key]) for key in ("title", "name", "question", "query", "text", "goal") if inputs.get(key)), "")
    named = f" \u201c{named[:SHOWN]}\u201d" if named else ""
    if first in READING and rest:
        return f"{READING[first]} {rest.replace('_', ' ')}{named}"
    return f"{operation.replace('_', ' ').capitalize()}{named}"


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
