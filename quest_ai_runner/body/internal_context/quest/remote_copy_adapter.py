"""The Quest adapter for ``esoi remote``: keep one intent's ESOI specification files in step, both ways, with the same specification in Quest.

The esoi library has a generic ``esoi remote status|pull|push|sync`` that merges a repository's records field by field with a copy held by another
system, through an adapter the repository names in ``esoi.toml``. This module is that adapter for Quest (it lives here, never in the library). It
speaks only to a ``QuestClient`` and works against an older Quest server (a quest's specification holds three pretend rows, a metric's blind spot
is ``disadvantages``, no ``subject`` block, no field catalog) and a newer one (a quest has its own intent, ``subject`` block, ``repoId``, catalog,
``limitations``, field standards).

Configure it in ``esoi.toml`` (how-to: ``docs/how-to/sync-a-repository-with-quest.md``)::

    [remote]
    adapter = "quest_ai_runner.body.internal_context.quest.remote_copy_adapter:make_adapter"
    [remote.options]
    quest_id = "<a quest id>"        # or intent_id = "<an intent id>": exactly one
    config_file = "~/lane/qar.toml"  # optional: the lane config that holds the Quest credentials (else QAR_CONFIG_FILE, else QUEST_BASE_URL and QUEST_API_KEY)

Mapping decisions (the column lists are computed, see ``columns``):

* Quest ``opportunity`` is the library's ``opportunities``; a metric's ``limitations`` (older server: ``disadvantages``) is exposed under both names and
  only the one the repository's file has is used; ``uses_solution_ids`` is the library's own column; an edge field (a solution's ``metric_limitations``)
  is the library's ``metric_ids_limitations``, a dict from linked id to text.
* ``milestones``: Quest holds structured entries (sentence, strategy, target, direction, final, optional, met). The library cell is the numbered text
  ``1. <sentence> [met: DATE] 2. ...``. A read renders the entries as that text; a push turns the text back into entries, keeping every entry whose
  sentence is unchanged with all its Quest-only attributes, and giving a new sentence default attributes (no target, not final). A met marker typed in
  the repository is applied only if Quest lets this caller mark the milestone met; otherwise the record is skipped with a note.
* Structured ``milestones`` (the library's keyed list, ESOI 0.17: a list of ``{key, metrics, met, target, archived}`` in priority order, the owner's words in the
  ``milestones_sentence`` edge column) are held as Quest entries whose ``id`` is the key, the sentence the sentence and ``met`` the met date. Quest has no
  field for a target date, an archived date or a metric tier, so those stay in the repository and are neither sent nor read back. A ladder whose entry ids
  are not all keys (one written as prose, or by an older server) is read as the numbered text above, so prose still round-trips.
* ``cascading_conditionals`` is text in both places. A list of text stages is joined ``" > "``; a structured list this reader does not know is left
  out of that read, so it is never overwritten with a guess.
* Left local (never read or written): the library's ``implementations``, ``selected``, ``sub_intent`` and ``implements`` (they name keys, not ids a
  map can translate), a solution's ``tags`` (risk ids sit inside a JSON text), the stage columns of ``cascading_conditionals`` (``..._instruction`` and
  the like), the library's ``reviewed_by``, Quest-only columns, a sub-intent's implementation fields, and a quest's
  own context (purpose, acceptance criteria, current state, preferences), which are quest fields and never specifications.

Authorship. The library gives an adapter no author for a push, so every write here is the AI's: no ``humanStatement`` is ever sent (a person's words are
never made up). Quest then refuses a field a person edited in Quest (FIELD_LOCKED) and a text that breaks a field standard (FIELD_STANDARDS); both
skip that record with a plain note and change nothing else, and the next run tries again. A held write (a rename, a new vision statement) is an ask for
the owner. Nothing is archived: ``remove`` is refused by Quest for an AI caller.

Offline use: tests give the adapter a fake client with the same methods. Nothing here reads or stores a key.
"""
from __future__ import annotations

import hashlib
import os
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Mapping, Optional, Tuple

from quest_ai_runner.body.internal_context.quest import spec_shape

try:        # the library's own exception; a library without the remote sync has no use for this adapter, so only the import is tolerated
    from esoi.understanding.remote_copy_sync.remote_adapter import RevisionChanged
except ImportError:     # pragma: no cover - a library older than the remote sync
    class RevisionChanged(Exception):     # type: ignore[no-redef]
        """The remote record changed since it was read; the update was not made."""

RECORD_TYPES = ("problem", "ideal", "solution", "implementation", "metric")
INTENT_COLUMNS = ("name", "vision_statement", "opportunities", "solution_coherence", "solution_diagram")
NEWER_INTENT_COLUMNS = ("owner", "background")
#: Library columns this adapter never holds (see the module docstring).
LOCAL_ONLY = frozenset({"implementations", "selected", "sub_intent", "implements", "tags", "reviewed_by"})
#: Quest edge column -> the library column that holds it (``<link column>_<field>``).
EDGE_COLUMNS = {"solution": {"ideal_limitations": "ideal_ids_limitations", "metric_limitations": "metric_ids_limitations"}}
EDGE_OF_LIBRARY = {library: quest for per_type in EDGE_COLUMNS.values() for quest, library in per_type.items()}
FALLBACK_COLUMNS = {
    "problem": ("name", "description", "who_has_it", "significance", "context", "impediment", "constraints", "workarounds", "ideal_ids", "solution_ids"),
    "ideal": ("name", "principle", "state_description", "hints_of_measurement", "problem_ids", "solution_ids"),
    "solution": ("name", "description", "purpose", "approach", "out_of_scope", "measures_of_success", "milestones", "knowledge", "parameters", "inputs",
                 "outputs", "effects", "usage_notes", "problem_ids", "ideal_ids", "metric_ids", "interface_name", "authoritative_metric_id", "governs_metric_ids"),
    "implementation": ("solution_id", "filepath", "name", "description", "advantages", "disadvantages", "uses_solution_ids", "ideal_ids"),
    "metric": ("name", "purpose", "record", "limitations", "disadvantages", "cascading_conditionals", "expiration", "solution_ids", "command"),
}
FALLBACK_DERIVED = {"problem": ("solution_ids", "ideal_ids"), "ideal": ("solution_ids",), "solution": ("metric_ids",)}
STAGE_COLUMN = re.compile(r"^cascading_conditionals_[a-z]+$")


class RemoteRefused(RuntimeError):
    """Quest did not take a change and the run cannot go on safely (a create it refused, or a write sent and never answered)."""


def say(line: str) -> None:
    sys.stderr.write(f"quest remote: {line}\n")


def same_text(a: str, b: str) -> bool:
    return re.sub(r"\s+", " ", a or "").strip().casefold() == re.sub(r"\s+", " ", b or "").strip().casefold()


def milestone_cell(record: Mapping[str, Any]) -> str:
    """The library's numbered ``milestones`` text for a record: from its structured entries, else the plain text Quest still holds."""
    from esoi.structure.intent_registry.fields import format_milestones
    entries = record.get("milestoneEntries") or []
    if not entries:
        return str((record.get("fields") or {}).get("milestones") or "")
    return format_milestones([{"text": e.get("sentence", ""), "met": bool(e.get("metAt")), "met_on": str(e.get("metAt") or "")[:10]} for e in entries])


#: What Quest generates for an entry converted from prose (``m1``, ``m2``) or that this adapter hashed from a sentence (``m`` and ten hex digits).
GENERATED_ENTRY_ID = re.compile(r"^m(\d+|[0-9a-f]{10})$")
MILESTONE_SENTENCES = "milestones_sentence"


class StructuredCell(tuple):
    """The library's structured ``milestones`` value and the owner's words (key to text) that go with it."""
    def __new__(cls, items: List[Any], sentences: Dict[str, Any]):
        return super().__new__(cls, (items, sentences))


def entries_for(cell: Any, existing: List[Mapping[str, Any]]) -> Tuple[List[Dict[str, Any]], List[str]]:
    """Quest entries for either form of the library's ``milestones`` value: the structured list or the numbered text."""
    if isinstance(cell, StructuredCell):
        return entries_from_structured(cell[0], cell[1], existing)
    return entries_from_cell(cell, existing)


def is_structured_ladder(entries: List[Mapping[str, Any]]) -> bool:
    """Whether every entry of a ladder is held under a milestone key (so it reads back as the library's structured list)."""
    from esoi.structure.intent_registry.milestones import KEY
    ids = [str(e.get("id") or "") for e in entries]
    return bool(ids) and len(set(ids)) == len(ids) and all(KEY.match(i) and not GENERATED_ENTRY_ID.match(i) for i in ids)


def structured_from_entries(entries: List[Mapping[str, Any]]) -> Tuple[List[Dict[str, Any]], Dict[str, str]]:
    """The library's structured list for a ladder held under keys, and the sentence of each key."""
    items = [{"key": str(e["id"]), "metrics": [], "met": str(e.get("metAt") or "")[:10], "target": "", "archived": ""} for e in entries]
    return items, {str(e["id"]): str(e.get("sentence") or "") for e in entries}


def entries_from_structured(items: List[Mapping[str, Any]], sentences: Mapping[str, Any], existing: List[Mapping[str, Any]]) -> Tuple[List[Dict[str, Any]], List[str]]:
    """Quest entries for the library's structured list (id = key, in the list's order) and the ids of those the list marks met that Quest does not hold as met.

    An entry already held under the key keeps every Quest-only attribute; a key with no words of its own keeps the sentence Quest holds, else stands for itself."""
    held = {str(e.get("id")): dict(e) for e in existing}
    out: List[Dict[str, Any]] = []
    to_mark: List[str] = []
    for item in items:
        key = str(item.get("key") or "")
        entry = held.get(key) or {"id": key, "sentence": key, "strategy": "", "metricId": None, "direction": "up", "final": False, "optional": False}
        words = str(sentences.get(key) or "").strip()
        if words:
            entry["sentence"] = words
        if item.get("met") and not entry.get("metAt"):
            to_mark.append(key)
        out.append(entry)
    return out, to_mark


def entries_from_cell(cell: str, existing: List[Mapping[str, Any]]) -> Tuple[List[Dict[str, Any]], List[str]]:
    """The structured entries a ``milestones`` cell stands for, and the ids of those the cell marks met that Quest does not hold as met.

    An existing entry with the same sentence is kept whole (strategy, target, direction, final, optional, when met); a sentence it has no entry for gets
    default attributes. The order is the cell's."""
    from esoi.structure.intent_registry.fields import parse_milestones
    pool = [dict(e) for e in existing]
    out: List[Dict[str, Any]] = []
    to_mark: List[str] = []
    for item in parse_milestones(cell, in_order=True):
        text = str(item["text"])
        found = next((e for e in pool if same_text(str(e.get("sentence") or ""), text)), None)
        if found is not None:
            pool.remove(found)
            entry = found
        else:
            entry = {"id": "m" + hashlib.sha1(text.encode("utf-8")).hexdigest()[:10], "sentence": text, "strategy": "", "metricId": None,
                     "direction": "up", "final": False, "optional": False}
        if item.get("met") and not entry.get("metAt"):
            to_mark.append(str(entry["id"]))
        out.append(entry)
    return out, to_mark


class QuestRemoteAdapter:
    """The remote side of one intent (or one quest's own intent) in Quest, through ``client``. Options: ``quest_id`` or ``intent_id`` (one of them),
    ``owner_type`` and ``owner_id`` (to read an older server's intent overview)."""

    def __init__(self, client: Any, *, quest_id: str = "", intent_id: str = "", owner_type: str = "user", owner_id: Optional[str] = None):
        if bool(quest_id) == bool(intent_id):
            raise ValueError("name exactly one of quest_id and intent_id")
        self.client = client
        self.subject_type, self.subject_id = ("quest", quest_id) if quest_id else ("intent", intent_id)
        self.owner_type, self.owner_id = owner_type, owner_id
        self.spec: Dict[str, Any] = {}
        self.records: Dict[str, Dict[str, Any]] = {}      # remote id -> the record as last read or written
        self.catalog: Optional[Mapping[str, Any]] = None
        self.catalog_read = False
        self.loaded = False
        self.known: set = set()
        self.pending_metric_edges: Dict[str, Dict[str, str]] = {}      # solution remote id -> {metric local id: text} waiting for the metric to exist
        self.notes: List[str] = []

    # ---- reading ----------------------------------------------------------------------------------------------------------------
    def note(self, line: str) -> None:
        self.notes.append(line)
        say(line)

    def load(self, force: bool = False) -> None:
        """Read the specification (once per run unless ``force``); an unreadable answer is an error, never an empty specification."""
        if self.loaded and not force:
            return
        spec = self.client.get_spec(self.subject_type, self.subject_id)
        if spec is None:
            raise RemoteRefused("the specification could not be read just now (" + str(getattr(self.client, "last_error", "") or "no answer") + "); nothing was changed")
        self.spec = spec
        self.records = {str(r["recordId"]): r for r in spec.get("records") or [] if isinstance(r, dict) and r.get("recordId") and not r.get("derived")}
        self.known = set(self.records)
        self.loaded = True

    def catalog_of(self) -> Optional[Mapping[str, Any]]:
        if not self.catalog_read:
            reader = getattr(self.client, "get_spec_columns", None)
            self.catalog = (reader() if callable(reader) else None) or None
            self.catalog_read = True
        return self.catalog

    def intent_columns(self) -> List[str]:
        self.load()
        if spec_shape.is_new_shape(self.spec):
            return list(INTENT_COLUMNS + NEWER_INTENT_COLUMNS)
        return list(INTENT_COLUMNS) if self.subject_type == "intent" else []        # an older server has no fields of a quest's own intent

    def columns(self, record_type: str) -> List[str]:
        if record_type == "intent":
            return self.intent_columns()
        entry = spec_shape.catalog_type(self.catalog_of(), record_type)
        library = list(entry.get("libraryColumns") or FALLBACK_COLUMNS.get(record_type, ()))
        retired = set(entry.get("retired") or [])
        held = [c for c in library if c not in LOCAL_ONLY and c not in retired and not STAGE_COLUMN.match(c)]
        if record_type == "metric":
            for name in ("limitations", "disadvantages"):
                if name not in held:
                    held.append(name)
        if record_type in EDGE_COLUMNS and (entry.get("edgeColumns") or not entry):
            held += [library_name for quest_name, library_name in EDGE_COLUMNS[record_type].items() if not entry or quest_name in (entry.get("edgeColumns") or [])]
        if record_type == "solution" and "milestones" in held and MILESTONE_SENTENCES not in held:
            held.append(MILESTONE_SENTENCES)
        return held

    def derived_columns(self, record_type: str) -> List[str]:
        if record_type == "intent":
            return []
        entry = spec_shape.catalog_type(self.catalog_of(), record_type)
        return [c for c in (entry.get("derived") or FALLBACK_DERIVED.get(record_type, ())) if c not in LOCAL_ONLY]

    def intent_fields(self) -> Dict[str, Any]:
        block = spec_shape.subject_of(self.spec)
        if block:
            out = {"name": block.get("name"), "vision_statement": block.get("visionStatement"), "opportunities": block.get("opportunity"),
                   "solution_coherence": block.get("solutionCoherence"), "solution_diagram": block.get("solutionDiagram"),
                   "owner": block.get("owner"), "background": block.get("background")}
        elif self.subject_type == "intent":
            overview = self.client.list_intents(owner_type=self.owner_type, owner_id=self.owner_id) or {}
            row = next((i for i in overview.get("intents") or [] if str(i.get("intentId")) == self.subject_id), {})
            out = {"name": row.get("name"), "vision_statement": row.get("visionStatement"), "opportunities": row.get("opportunity"),
                   "solution_coherence": row.get("solutionCoherence"), "solution_diagram": row.get("solutionDiagram")}
        else:
            out = {}
        return {k: str(v) for k, v in out.items() if v is not None}

    def wire_fields(self, record: Mapping[str, Any]) -> Dict[str, Any]:
        """A record's fields as the library's columns: renamed, edge fields as ``<link>_<field>`` dicts, milestones as the numbered text."""
        fields = dict(record.get("fields") or {})
        rtype = str(record.get("type"))
        out: Dict[str, Any] = {k: v for k, v in fields.items() if k not in LOCAL_ONLY}
        if rtype == "metric":
            blind = spec_shape.metric_limitations(fields)
            out["limitations"] = out["disadvantages"] = blind
            stages = spec_shape.conditionals_text(fields.get("cascading_conditionals"))
            if stages is None:
                out.pop("cascading_conditionals", None)         # a form this reader does not know: not read, so never overwritten
            else:
                out["cascading_conditionals"] = stages
        for quest_name, library_name in EDGE_COLUMNS.get(rtype, {}).items():
            out.pop(quest_name, None)
            value = fields.get(quest_name)
            if isinstance(value, Mapping) and value:
                out[library_name] = {str(k): str(v) for k, v in value.items() if str(v).strip()}
        if rtype == "solution":
            ladder = record.get("milestoneEntries") or []
            if is_structured_ladder(ladder):
                out["milestones"], out[MILESTONE_SENTENCES] = structured_from_entries(ladder)
            else:
                out["milestones"] = milestone_cell(record)
        return out

    def read(self) -> Dict[str, Any]:
        self.load(force=True)
        records = []
        for rid, record in self.records.items():
            rtype = str(record.get("type"))
            if rtype not in RECORD_TYPES:
                continue
            row = {"remote_id": rid, "type": rtype, "fields": self.wire_fields(record), "revision": str(record.get("revision") or "")}
            if record.get("repoId"):
                row["local_id"] = str(record["repoId"])
            if record.get("author"):
                row["author"] = "a person" if record["author"] == "user" else "Quest AI"
            records.append(row)
        return {"intent": self.intent_fields(), "records": records}

    # ---- writing ----------------------------------------------------------------------------------------------------------------
    def quest_fields(self, record_type: str, fields: Mapping[str, Any], stored: Optional[Mapping[str, Any]] = None) -> Tuple[Dict[str, Any], Optional[str]]:
        """Quest's columns for the library's changed fields, and the milestones cell when it is among them (it travels as entries, not a field)."""
        out: Dict[str, Any] = {}
        cell: Optional[Any] = None
        for column, value in fields.items():
            if column == MILESTONE_SENTENCES and record_type == "solution":
                continue                                    # the owner's words travel with the list, never as a Quest field
            if column == "milestones" and record_type == "solution":
                cell = StructuredCell(list(value), dict(fields.get(MILESTONE_SENTENCES) or {})) if isinstance(value, (list, tuple)) else str(value or "")
            elif record_type == "metric" and column in ("limitations", "disadvantages"):
                out[spec_shape.metric_limitations_key(self.spec, stored)] = value
            elif column in EDGE_OF_LIBRARY and record_type in EDGE_COLUMNS:
                out[EDGE_OF_LIBRARY[column]] = dict(value or {})
            elif column in LOCAL_ONLY or STAGE_COLUMN.match(column):
                continue
            else:
                out[column] = value
        return out, cell

    def unresolved_edges(self, fields: Mapping[str, Any]) -> Dict[str, Dict[str, str]]:
        """Edge texts whose key is not a record Quest holds (yet), by quest column."""
        return {name: {k: v for k, v in value.items() if k not in self.known} for name, value in fields.items()
                if name in EDGE_OF_LIBRARY.values() and isinstance(value, Mapping) and any(k not in self.known for k in value)}

    def refused(self, answer: Any, what: str, *, create: bool = False) -> RevisionChanged:
        """Turn a refusal into a plain note and the library's skip (``RevisionChanged``: nothing remembered, the next run tries again); a create, which
        cannot be skipped, or a write that may have landed, stops the run with ``RemoteRefused``."""
        data = getattr(answer, "data", answer) or {}
        code = str(data.get("code") or "")
        if data.get("outcomeUnknown"):
            raise RemoteRefused(f"{what}: Quest did not answer, so the change may or may not have been made; run status before trying again")
        if code == "FIELD_STANDARDS":
            lines = spec_shape.findings_lines(data.get("findings"))
            reason = "the text breaks a field standard (the record was not changed); rewrite it in the repository to follow the standard:\n    " + "\n    ".join(lines)
        elif code == "FIELD_LOCKED":
            reason = "a person edited " + (", ".join(data.get("lockedFields") or []) or "a field") + " in Quest, so it is theirs and this AI write was refused; pull to take their text"
        elif code == "REVISION_CONFLICT":
            reason = "the record changed in Quest while this ran"
        elif code == "REPO_ID_TAKEN":
            reason = "another record already has this repository id in Quest"
        else:
            reason = str(data.get("message") or "Quest refused the change") + (f" ({code})" if code else "")
        if create:
            raise RemoteRefused(f"{what} was not created: {reason}")
        self.note(f"{what} was not changed: {reason}")
        return RevisionChanged(what)

    def stored_revision(self, remote_id: str, revision: Optional[str]) -> Tuple[int, Mapping[str, Any]]:
        record = self.records.get(remote_id)
        if record is None or revision is None:
            self.load(force=True)
            record = self.records.get(remote_id)
        if record is None:
            raise RemoteRefused(f"record {remote_id} is no longer in Quest")
        return int(record.get("revision") or 1), record

    def create(self, record_type: str, fields: Dict[str, Any], local_id: str) -> str:
        self.load()
        deferred = self.unresolved_edges(self.quest_fields(record_type, fields)[0]) if record_type == "solution" else {}
        written, cell = self.quest_fields(record_type, fields)
        for name in deferred:
            written[name] = {k: v for k, v in written[name].items() if k in self.known}
            if not written[name]:
                written.pop(name)
        entries = entries_for(cell, [])[0] if cell else None
        answer = self.client.create_spec_record(self.subject_type, self.subject_id, record_type, written, repo_id=local_id or None, milestone_entries=entries)
        data = getattr(answer, "data", answer) or {}
        if not answer or data.get("pending"):
            if data.get("pending"):
                raise RemoteRefused(f"{record_type} {local_id} was held as an ask for the owner; decide it in Quest, then run again")
            raise self.refused(answer, f"{record_type} {local_id}", create=True)
        remote_id = str(data.get("recordId") or getattr(answer, "id", "") or "")
        if not remote_id:
            raise RemoteRefused(f"{record_type} {local_id}: Quest did not say the id of the record it made")
        self.known.add(remote_id)
        self.records[remote_id] = {"recordId": remote_id, "type": record_type, "fields": written, "revision": int(data.get("revision") or 1),
                                   "milestoneEntries": entries or [], **({"repoId": local_id} if local_id else {})}
        if deferred:
            self.pending_metric_edges[remote_id] = deferred.get("metric_limitations", {})
            if deferred.get("ideal_limitations"):
                self.note(f"solution {local_id}: limitations on ideals that are not in Quest yet were not sent; run again after the ideals exist")
        if record_type == "metric":
            self.finish_metric_edges(remote_id, local_id, written.get("solution_ids") or fields.get("solution_ids") or [])
        return remote_id

    def finish_metric_edges(self, metric_id: str, metric_local_id: str, solution_ids: Any) -> None:
        """A solution's limitations on a link to this metric could not be sent when the solution was made (the metric did not exist): send them now."""
        for sid in solution_ids if isinstance(solution_ids, (list, tuple)) else [solution_ids]:
            waiting = self.pending_metric_edges.get(str(sid)) or {}
            text = waiting.pop(metric_local_id, None)
            if not text:
                continue
            _, record = self.stored_revision(str(sid), None)
            edge = dict((record.get("fields") or {}).get("metric_limitations") or {})
            edge[metric_id] = text
            answer = self.client.edit_spec_record(str(sid), {"metric_limitations": edge}, int(record.get("revision") or 1))
            if not answer:
                self.note(f"the limitation text between solution {sid} and metric {metric_local_id} was not saved: {str(getattr(answer, 'detail', '') or 'refused')}")
            self.load(force=True)

    def update(self, remote_id: str, changed_fields: Dict[str, Any], revision: Optional[str]) -> None:
        self.load()
        number, record = self.stored_revision(remote_id, revision)
        if revision is not None and str(record.get("revision")) != str(revision):
            raise RevisionChanged(remote_id)
        rtype = str(record.get("type"))
        written, cell = self.quest_fields(rtype, changed_fields, record.get("fields"))
        what = f"{rtype} {remote_id}"
        held_ladder = record.get("milestoneEntries") or []
        if cell is None and rtype == "solution" and MILESTONE_SENTENCES in changed_fields and is_structured_ladder(held_ladder):
            cell = StructuredCell(structured_from_entries(held_ladder)[0], dict(changed_fields[MILESTONE_SENTENCES] or {}))     # only the words changed
        if self.unresolved_edges(written):
            self.note(f"{what} was not changed: a limitation text names a record Quest does not hold yet; run again once it exists")
            raise RevisionChanged(remote_id)
        entries: Optional[List[Dict[str, Any]]] = None
        if cell is not None:
            entries, to_mark = entries_for(cell, record.get("milestoneEntries") or [])
            held_ids = {str(e.get("id")) for e in record.get("milestoneEntries") or []}
            for entry_id in [m for m in to_mark if m in held_ids]:
                marked = self.client.set_milestone_met(remote_id, entry_id, True)
                if not marked:
                    raise self.refused(marked, what + " (milestone met marker)")
        answer = self.client.edit_spec_record(remote_id, written, number, milestone_entries=entries)
        if not answer:
            raise self.refused(answer, what)
        data = getattr(answer, "data", answer) or {}
        record["revision"] = int(data.get("revision") or number + 1)
        if entries is not None:
            for entry_id in [m for m in to_mark if m not in held_ids]:
                marked = self.client.set_milestone_met(remote_id, entry_id, True)
                if not marked:
                    raise self.refused(marked, what + " (a new milestone's met marker)")
            record["milestoneEntries"] = entries

    def remove(self, remote_id: str) -> None:
        answer = self.client.archive_spec_record(remote_id)
        if not answer:
            raise RemoteRefused(f"record {remote_id} was not archived: Quest refuses an AI archive without a person's words; archive it in Quest")

    def update_intent(self, changed_fields: Dict[str, Any]) -> None:
        self.load(force=True)
        block = spec_shape.subject_of(self.spec)
        values = {("opportunity" if k == "opportunities" else k): v for k, v in changed_fields.items()}
        if block:
            answer = self.client.update_spec_subject(self.subject_type, self.subject_id, int(block.get("revision") or 1), **values)
        elif self.subject_type == "intent":
            answer = self.client.update_intent(self.subject_id, int(self.revision_from_overview()), **{k: v for k, v in values.items() if k in
                                               ("name", "vision_statement", "opportunity", "solution_coherence", "solution_diagram")})
        else:
            raise RemoteRefused("an older Quest server has no route for the fields of a quest's own intent")
        data = getattr(answer, "data", answer) or {}
        if data.get("pending"):
            self.note(f"the change to the intent ({', '.join(sorted(changed_fields))}) is held as an ask for the owner (decision {data.get('decisionId')}); it applies when they approve")
            return
        if not answer:
            exc = self.refused(answer, "the intent")
            raise RemoteRefused(str(exc))

    def revision_from_overview(self) -> int:
        overview = self.client.list_intents(owner_type=self.owner_type, owner_id=self.owner_id) or {}
        row = next((i for i in overview.get("intents") or [] if str(i.get("intentId")) == self.subject_id), {})
        return int(row.get("revision") or 1)


def make_adapter(options: Dict[str, Any], root: Path) -> QuestRemoteAdapter:
    """The factory named in ``esoi.toml``: ``factory(options, root)``. Options: ``quest_id`` or ``intent_id``, ``config_file`` (a lane config path; else
    ``QAR_CONFIG_FILE``; else the environment), ``owner_type``, ``owner_id``. No key is read from the repository: the client gets it from the lane config."""
    from quest_ai_runner import load_client
    path = str(options.get("config_file") or os.environ.get("QAR_CONFIG_FILE") or "")
    path = str(Path(path).expanduser()) if path else ""
    client = load_client(path or None)
    return QuestRemoteAdapter(client, quest_id=str(options.get("quest_id") or ""), intent_id=str(options.get("intent_id") or ""),
                              owner_type=str(options.get("owner_type") or "user"), owner_id=options.get("owner_id") or None)
