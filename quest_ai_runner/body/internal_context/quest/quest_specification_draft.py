"""What a chat settled, worked out without writing it: put up for the person's yes, and carried out once they gave it.

Role: where a person's changes wait for their yes, what they settle waits like every other change. ``QuestSpecificationDraft`` is ``QuestSpecifications`` over a copy in memory, so Quest's shapes and the rules
of ``QuestSpecifications`` hold while it is worked out; what it would write is kept in order. ``offer`` hands that to the host as one call to keep (``entries.Held``), and ``keep_after_yes`` writes it."""
from __future__ import annotations

import json
import re
from typing import Any, Callable, Dict, List, Mapping, Sequence

from hubofhubs.api import Receipt

from quest_ai_runner.body.hands.system_operations.entries import Held
from quest_ai_runner.body.internal_context.quest.quest_specifications import QuestSpecifications

KEEP_OPERATION = "keep_what_was_settled"      # the call as the host keeps it; no planner is offered it
FINDINGS_KIND = "explicit:findings"           # the kind of an ask that holds what work found out: it waits for their yes, and no work waits for it
DRAFTED = "drafted-"                          # an id that stands for a specification that is not there yet
MOST_FINDINGS, MOST_WORDS = 20, 3500          # what one ask can hold and still be read
DRAFTED_ID = re.compile(rf"{DRAFTED}\d+")


class CopyOfQuest:
    """The specification calls of a Quest client, over a copy of what the quest holds now. Nothing leaves it."""

    def __init__(self, client: Any):
        self.client = client
        self.records: List[Dict[str, Any]] = []
        self.read_once = False

    def get_spec(self, subject_type: str, subject_id: str) -> Any:
        if not self.read_once:
            found = self.client.get_spec(subject_type, subject_id)
            if found is None:
                return None
            self.records, self.read_once = json.loads(json.dumps(list(found.get("records") or ()), default=str)), True
        return {"records": json.loads(json.dumps(self.records))}

    def create_spec_record(self, subject_type: str, subject_id: str, record_type: str, fields: Mapping[str, Any], **more: Any) -> Dict[str, Any]:
        record = {"recordId": f"{DRAFTED}{len(self.records) + 1}", "type": record_type, "revision": 1, "fields": dict(fields)}
        self.records.append(record)
        return dict(record)

    def edit_spec_record(self, record_id: str, fields: Mapping[str, Any], expected_revision: int, **more: Any) -> Dict[str, Any]:
        record = self.of(record_id)
        if more.get("status") == "archived":
            self.records.remove(record)
        record["fields"] = {**(record.get("fields") or {}), **(fields or {})}
        if more.get("milestone_entries") is not None:
            record["milestoneEntries"] = list(more["milestone_entries"])
        return dict(record)

    def set_milestone_met(self, record_id: str, milestone_id: str, met: bool, **more: Any) -> Dict[str, Any]:
        record = self.of(record_id)
        next(entry for entry in record["milestoneEntries"] if entry.get("id") == milestone_id)["metAt"] = "once approved" if met else None
        return dict(record)

    def of(self, record_id: str) -> Dict[str, Any]:
        return next(record for record in self.records if record["recordId"] == record_id)


class QuestSpecificationDraft(QuestSpecifications):
    """``hold`` files one call for the person's yes and gives its id, empty when it could not (``entries.Means.hold``); ``told`` is given that id and the words shown.
    ``found``: what is put up was found by work done for them, not said by them."""

    def __init__(self, client: Any, quest_id: str, name: str, vision: str, hold: Callable[[Held], str], told: Callable[[str, str], None] = lambda reference, words: None, found: bool = False):
        super().__init__(CopyOfQuest(client), quest_id, name, vision)
        self.hold, self.told, self.found, self.edits = hold, told, found, []

    def apply(self, edit: Mapping[str, Any]) -> Mapping[str, Any]:
        answer = super().apply(edit)
        if answer.get("status") == "applied":
            self.edits.append({"edit": dict(edit), "made": str(answer.get("target") or "")})
        return answer

    def offer(self, lines: Sequence[str]) -> bool:
        words = words_to_keep(self.name or self.vision, lines, self.found)      # a quest without a name is called by its outcome
        reference = str(self.hold(Held(KEEP_OPERATION, {"edits": self.edits, "lines": list(lines)}, self.quest_id, words)) or "")
        if reference:
            self.told(reference, words)
        return bool(reference)


def words_to_keep(called: str, lines: Sequence[str], found: bool = False) -> str:
    """What the person reads before they say yes."""
    place = f"“{called}”" if called else "this quest"
    asked = f"An AI found this out while working on {place}. Keep it for next time?" if found else f"Keep this for next time with {place}?"
    return "\n".join([asked, *(f"- {line}" for line in lines)])


def findings_to_keep(name: str, inputs: Mapping[str, Any]) -> Dict[str, Any]:
    """The inputs of ``KEEP_OPERATION`` as a program outside Quest may put them up for somebody else's yes, or a ``ValueError`` that says why not. Only what was found out may come that way, never a
    change of what stands there, and each finding has to be in the words the person reads, so that their yes covers all that is written."""
    lines = [" ".join(str(line).split()) for line in inputs.get("lines") or () if str(line).strip()]
    edits = [one for one in inputs.get("edits") or () if isinstance(one, Mapping)]
    if name != KEEP_OPERATION or not lines or not edits or len(edits) > MOST_FINDINGS or len("".join(lines)) > MOST_WORDS:
        raise ValueError(f"only {KEEP_OPERATION} may be put up, with its lines and up to {MOST_FINDINGS} findings")
    for one in edits:
        edit = one.get("edit")
        fields = edit.get("fields") if isinstance(edit, Mapping) else None
        if not isinstance(fields, Mapping) or edit.get("op") != "add" or edit.get("table") != "knowledge":
            raise ValueError("only what was found out may be put up, as knowledge that is added")
        claim = " ".join(str(fields.get("claim") or "").split())
        if not claim or not any(line.startswith(claim) for line in lines):
            raise ValueError(f"the person would not read this before saying yes: {claim[:120]!r}")
        if fields.get("replaces") and claim in lines:
            raise ValueError(f"the person would not read what this takes the place of: {claim[:120]!r}")
    return {"edits": [{"edit": dict(one["edit"]), "made": str(one.get("made") or "")} for one in edits], "lines": lines}


def keep_after_yes(client: Any, quest_id: str, inputs: Mapping[str, Any]) -> Receipt:
    """Write what was put up, on the quest as it is now. What was already there stays as it is; what no longer fits is said."""
    source, stands_for, missed, lost, written = QuestSpecifications(client, quest_id, approved=True), {}, [], [], 0
    for one in inputs.get("edits") or ():
        text = DRAFTED_ID.sub(lambda found: stands_for.get(found.group(), found.group()), json.dumps(one["edit"]))
        edit = json.loads(text)
        answer = source.apply(edit) if DRAFTED not in text else {"status": "refused", "reason": "what it belongs to could not be written"}
        if answer.get("status") in ("applied", "unchanged"):
            written += 1
            made = str(one.get("made") or "")
            if made.startswith(DRAFTED) and "#" not in made and answer.get("target"):
                stands_for[made] = str(answer["target"])
        else:
            missed.append(str(answer.get("reason") or "it could not be written"))
            lost.append(called(edit))
    kept = [str(line) for line in inputs.get("lines") or () if not any(name and name in str(line) for name in lost)]
    lines = "; ".join(kept)
    if not written:
        return Receipt(KEEP_OPERATION, "failed", "adds", why=f"nothing could be kept: {'; '.join(dict.fromkeys(missed)) or 'there was nothing to write'}")
    return Receipt(KEEP_OPERATION, "done", "adds", said=f"Kept for next time: {lines}" + (f" This could not be kept: {'; '.join(filter(None, lost)) or 'a part of it'} ({'; '.join(dict.fromkeys(missed))})." if missed else ""))


def called(edit: Mapping[str, Any]) -> str:
    """What an edit is called in the lines the person said yes to."""
    fields = edit.get("fields") or {}
    return " ".join(str(fields.get("claim") or fields.get("name") or edit.get("key") or edit.get("value") or "").split())
