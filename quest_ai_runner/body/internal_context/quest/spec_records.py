"""Quest as the records location of ESOI Application: the specification of a quest, read and edited through the spec endpoints of Quest.

Role: QAR's arm of the hub's ``RecordsSource`` port (``read(subject)``, ``apply(edit)``), so the hub's edit logic works on a quest's own
problems, ideals, solutions, implementations, metrics and milestones with no copy of them on disk. Every call goes through the Quest client
(or an object with the same three methods: ``get_spec``, ``create_spec_record``, ``edit_spec_record``), so Quest's own rules hold unchanged: the
caller's access, the quest's autopilot switch, a field a person edited being theirs (FIELD_LOCKED), a revision that moved (REVISION_CONFLICT),
and an edit of a row derived from the quest's own fields becoming an ask for the owner (HTTP 202). The three ways a write can end are
reported as the port's three statuses: ``applied``, ``proposed`` (held until a person says yes, never reported as done) and ``refused``
(the reason in plain words).

An addition is ensure-one: a record of the same table whose key column (the name, or the problem's description) matches, ignoring case and spacing,
and which sits under the same solution for an implementation, is the record, so a repeat creates nothing.

The person's own words: an edit's ``words`` go to Quest as its ``human_statement``, so a change the person asked for is theirs (a field they wrote may change, and the words
are kept in the record's history). Without them the write is the AI's. A record is taken out of use by archiving it (Quest keeps it), and an undo puts back what Quest's
history says the record's latest change replaced.
"""
from __future__ import annotations

import hashlib
import re
from typing import Any, Dict, List, Mapping, Optional

from quest_ai_runner.body.internal_context.quest import spec_shape

TABLES = {"problem": "problems", "ideal": "ideals", "solution": "solutions", "implementation": "implementations", "metric": "metrics"}
RECORD_TYPES = {table: record_type for record_type, table in TABLES.items()}
KEY_COLUMN = {"problems": "description", "ideals": "name", "solutions": "name", "implementations": "name", "metrics": "name"}
COLUMNS = {
    "problems": ("name", "description", "who_has_it", "significance", "context", "impediment", "constraints", "workarounds", "ideal_ids"),
    "ideals": ("name", "principle", "state_description", "hints_of_measurement", "problem_ids"),
    "solutions": ("name", "description", "purpose", "approach", "out_of_scope", "milestones", "knowledge", "measures_of_success", "parameters", "inputs",
                  "outputs", "effects", "usage_notes", "problem_ids", "ideal_ids", "interface_name", "selected", "authoritative_metric_id", "owner_user_ids", "source", "measured_through"),
    "implementations": ("solution_id", "filepath", "name", "description", "advantages", "disadvantages", "uses_solution_ids", "ideal_ids"),
    # A metric's blind spot is ``limitations`` on a newer server and ``disadvantages`` on an older one: ``read`` gives it under ``limitations`` (see METRIC_COLUMN_ALIASES).
    "metrics": ("name", "purpose", "record", "limitations", "cascading_conditionals", "solution_ids", "command", "source", "measured_through"),
}
METRIC_COLUMN_ALIASES = {"limitations": ("limitations", "disadvantages")}     # the column a reader asks for, then the older name an older server stores it under
LIST_COLUMNS = {"ideal_ids", "problem_ids", "solution_ids", "uses_solution_ids", "owner_user_ids"}


def same(a: Any, b: Any) -> bool:
    """Two keys name the same record when they match ignoring case and spacing."""
    return re.sub(r"\s+", " ", str(a or "")).strip().casefold() == re.sub(r"\s+", " ", str(b or "")).strip().casefold()


def as_value(column: str, value: Any) -> Any:
    """A link column is a list on the wire; a value given as ids joined by ``;`` or ``,`` becomes that list."""
    if column in LIST_COLUMNS and not isinstance(value, (list, tuple)):
        return [part.strip() for part in re.split(r"[;,]", str(value)) if part.strip()]
    return value


def said_plainly(answer: Mapping[str, Any]) -> str:
    """Why Quest did not make a write, in words that never read as success."""
    if answer.get("outcomeUnknown"):
        return "Quest did not answer, so the change may or may not have been made; read the specification again before trying again"
    code = str(answer.get("code") or "")
    if code == "FIELD_LOCKED":
        return "a person edited " + (", ".join(answer.get("lockedFields") or []) or "that field") + ", so it is theirs and is not changed"
    if code == "FIELD_STANDARDS":
        return "refused: the text breaks a field standard; rewrite " + "; ".join(spec_shape.findings_lines(answer.get("findings"), limit=4) or ["the field"]) + " and send it once more"
    if code == "REVISION_CONFLICT":
        return "the record changed since it was read; read it again and decide whether the edit still applies"
    if answer.get("status") == 403 or code == "FORBIDDEN":
        return "not permitted: " + str(answer.get("message") or "you may not change this specification")
    return str(answer.get("message") or "Quest refused the change") + (" (" + code + ")" if code else "")


def as_said(edit: Mapping[str, Any]) -> Dict[str, str]:
    """The person's own words asking for this change, as Quest's ``human_statement``; {} when the edit carries none."""
    words = str(edit.get("words") or "").strip()
    return {"human_statement": words} if words else {}


def outcome(answer: Mapping[str, Any]) -> Optional[Dict[str, Any]]:
    """The port's answer for a write that did not simply land, or None when it landed."""
    if answer.get("pending"):
        return {"status": "proposed", "decision": answer.get("decisionId"), "reason": "it is now an ask for the owner, who has to approve it"}
    if answer.get("refused"):
        return {"status": "refused", "reason": said_plainly(answer)}
    return None


class QuestSpecRecords:
    """The records of one quest (``subject_type`` ``quest``) or intent, kept where Quest keeps them. ``read`` returns ``{table: {record id:
    {column: value}}}``; ``apply`` carries out one normalized edit of the hub's ``RecordFieldEdit``."""

    def __init__(self, client: Any, subject_type: str = "quest"):
        self.client = client
        self.subject_type = subject_type
        self.seen: Dict[str, Mapping[str, Any]] = {}
        self.spec: Mapping[str, Any] = {}

    def written_column(self, record: Mapping[str, Any], field: str) -> str:
        """The column to write for ``field`` on this stored record: a metric's ``limitations`` goes under the name the record already uses."""
        if field in METRIC_COLUMN_ALIASES["limitations"] and record.get("type") == "metric":
            return spec_shape.metric_limitations_key(self.spec, record.get("fields") or {})
        return field

    def read(self, subject: str) -> Mapping[str, Mapping[str, Mapping[str, Any]]]:
        spec = self.client.get_spec(self.subject_type, subject)
        if spec is None:
            raise RuntimeError("the specification could not be read just now (" + str(getattr(self.client, "last_error", "") or "no answer") + "); it is not known to be empty")
        tables: Dict[str, Dict[str, Dict[str, Any]]] = {}
        self.seen = {}
        self.spec = spec
        for record in spec.get("records") or []:
            table = TABLES.get(str(record.get("type")))
            if table is None or record.get("derived"):      # a computed row (an older server's pretend rows, a placed quest) is no record to read or edit
                continue
            fields = record.get("fields") or {}
            row = {column: fields.get(column, "") for column in COLUMNS[table]}
            if table == "metrics":
                row["limitations"] = spec_shape.metric_limitations(fields)
            tables.setdefault(table, {})[str(record["recordId"])] = row
            self.seen[str(record["recordId"])] = record
        return tables

    def apply(self, edit: Mapping[str, Any]) -> Mapping[str, Any]:
        subject = str(edit.get("subject") or "")
        tables = self.read(subject)     # fresh: the revision an edit is made on is the one just read
        said = as_said(edit)
        if edit["op"] == "add":
            return self.add(subject, tables, str(edit["table"]), str(edit["key"]), dict(edit["fields"]), said)
        if edit["op"] == "milestone":
            return self.milestone(str(edit["target"]), str(edit["key"]), dict(edit["fields"]), said)
        if edit["op"] == "retire":
            held = self.seen[str(edit["target"])]
            answer = self.client.edit_spec_record(str(edit["target"]), {}, int(held.get("revision") or 1), status="archived", **said)
            return outcome(answer) or {"status": "applied"}
        if edit["op"] == "undo":
            return self.undo(str(edit["target"]), said)
        if edit["op"] != "set":
            return {"status": "refused", "reason": "Quest does not keep this kind of change (" + str(edit["op"]) + ")"}
        record = self.seen[str(edit["target"])]
        field = str(edit["field"])
        before = (record.get("fields") or {}).get(field, "")
        answer = self.client.edit_spec_record(str(edit["target"]), {self.written_column(record, field): as_value(field, edit["value"])}, int(record.get("revision") or 1), **said)
        return outcome(answer) or {"status": "applied", "before": before}

    def undo(self, target: str, said: Mapping[str, str]) -> Mapping[str, Any]:
        """Put back what the record's latest change replaced, from the history Quest keeps. Structured milestones are not put back here: their history holds the text only, and
        writing that text would drop the times they were met."""
        record = self.seen[target]
        fields = record.get("fields") or {}
        last = next((entry for entry in reversed(record.get("history") or []) if entry.get("changes")), None)
        if last is None:
            return {"status": "refused", "reason": "Quest keeps no earlier text of this record, so there is nothing to put back"}
        if (last.get("metadata") or {}).get("undo_of"):
            return {"status": "refused", "reason": "the latest change of this record was itself an undo; say which text it should have"}
        if "milestones" in last["changes"]:
            return {"status": "refused", "reason": "its latest change was to its milestones, which are put back one by one on the specification page"}
        before = {name: ([] if name in LIST_COLUMNS and not value else value) for name, value in last["changes"].items()}
        now = "; ".join(str(fields.get(name, "")) for name in before)
        answer = self.client.edit_spec_record(target, before, int(record.get("revision") or 1), **said)
        return outcome(answer) or {"status": "applied", "field": ", ".join(before), "before": now, "after": "; ".join(str(value) for value in before.values())}

    def add(self, subject: str, tables: Mapping[str, Mapping[str, Mapping[str, Any]]], table: str, key: str, fields: Dict[str, Any],
            said: Mapping[str, str] = {}) -> Mapping[str, Any]:
        column = KEY_COLUMN[table]
        for record_id, row in tables.get(table, {}).items():
            if same(row.get(column), key) and (table != "implementations" or not fields.get("solution_id") or row.get("solution_id") == fields["solution_id"]):
                return {"status": "unchanged", "target": record_id}
        before = str(fields.pop("before", "") or "").strip() if table == "solutions" else ""     # the solution it comes before, by record id: not a column
        written = {(spec_shape.metric_limitations_key(self.spec) if table == "metrics" and name in METRIC_COLUMN_ALIASES["limitations"] else name): as_value(name, value)
                   for name, value in fields.items()}
        written.setdefault(column, key)
        answer = (self.client.create_spec_record(self.subject_type, subject, RECORD_TYPES[table], written, before=before, **said) if before
                  else self.client.create_spec_record(self.subject_type, subject, RECORD_TYPES[table], written, **said))
        return outcome(answer) or {"status": "applied", "target": answer.get("recordId") or key}

    def milestone(self, target: str, sentence: str, fields: Dict[str, Any], said: Mapping[str, str] = {}) -> Mapping[str, Any]:
        """One more milestone on a solution's ladder, once: the whole structured list goes back with the new entry last, so the entries and the
        times they were met are kept as Quest has them."""
        record = self.seen[target]
        entries: List[Dict[str, Any]] = [dict(entry) for entry in record.get("milestoneEntries") or []]
        if any(same(entry.get("sentence"), sentence) for entry in entries):
            return {"status": "unchanged"}
        entries.append({"id": "m" + hashlib.sha1(sentence.encode("utf-8")).hexdigest()[:10], "sentence": sentence, "strategy": str(fields.get("strategy") or ""),
                        "metricId": fields.get("metric") or None, "direction": "up", "final": False, "optional": False})
        answer = self.client.edit_spec_record(target, {}, int(record.get("revision") or 1), milestone_entries=entries, **said)
        return outcome(answer) or {"status": "applied", "before": ""}
