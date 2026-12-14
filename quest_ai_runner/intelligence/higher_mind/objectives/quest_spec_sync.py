"""quest_spec_sync: write a quest's ESOI specification into its mapped folder as ``ESOI_SPEC.md``.

The pull in :mod:`quest_folder_sync` calls :func:`pull_spec_to_folder` after it refreshes the sync
file. The file holds one managed block (``QAR:MANAGED:spec``): first the subject's own fields (the quest's own intent: vision statement, opportunities, owner,
background, solution coherence and diagram, where it arises from), then the quest's context values (purpose, acceptance criteria, current state,
preferences: quest fields, said to be that and never listed as specifications), then a section per record, grouped by
type, each headed by a stable anchor ``### <T>: <name> (<recordId>)`` (``P`` problem, ``I`` ideal,
``S`` solution, ``IM`` implementation, ``M`` metric), so a persona prompt can say "ESOI_SPEC.md,
section <recordId>". Text a person adds outside the block is kept, through the same managed-block
helpers ``QUEST_SYNC.md`` uses.

Reading the spec is one GET and sends nothing. The server's ``digest`` is the hash of the inputs the
last REFRESH saw, so a person's edit to a record does not move it; it is therefore recorded in the
block header for a reader, while the decision not to write is made on the rendered content: a spec
that renders byte-identical leaves the file untouched (no mtime churn).
"""
from __future__ import annotations

import logging
import re
from pathlib import Path
from typing import Any, Dict, List, Optional

from quest_ai_runner.body.intake_sources._managed_sections import replace_between
from quest_ai_runner.body.internal_context.quest import spec_shape

log = logging.getLogger("quest-ai-runner.quest_spec_sync")

SPEC_START = "<!-- QAR:MANAGED:spec START -->"
SPEC_END = "<!-- QAR:MANAGED:spec END -->"

#: type -> (section heading, short anchor letter), in the order the file lists them.
TYPE_ORDER = (
    ("problem", "Problems", "P"),
    ("ideal", "Ideals", "I"),
    ("solution", "Solutions", "S"),
    ("implementation", "Implementations", "IM"),
    ("metric", "Metrics", "M"),
)

NAME_KEYS = ("name", "title")


def text_of(value: Any) -> str:
    """A field value as readable markdown text; empty when it holds nothing."""
    if value is None:
        return ""
    if isinstance(value, str):
        return value.strip()
    if isinstance(value, bool):
        return "yes" if value else "no"
    if isinstance(value, (int, float)):
        return str(value)
    if isinstance(value, (list, tuple)):
        parts = [text_of(v) for v in value]
        parts = [p for p in parts if p]
        if all("\n" not in p for p in parts):
            return "\n".join(f"- {p}" for p in parts)
        return "\n".join(f"- {p.replace(chr(10), chr(10) + '  ')}" for p in parts)
    if isinstance(value, dict):
        parts = [f"{k}: {text_of(v)}" for k, v in value.items() if text_of(v)]
        return "\n".join(f"- {p}" for p in parts)
    return str(value).strip()


#: Solution columns shown first, in this order: the strategy statement is ``name`` + ``approach`` (``purpose`` when there is no approach yet),
#: ``description`` (the unique value proposition) is secondary. A record stored before 2026-10-26 may still carry ``scoped_purpose``.
SOLUTION_FIRST = ("approach", "purpose", "description", "out_of_scope")
METRIC_FIRST = ("purpose", "record", "limitations", "disadvantages")     # an older server stores a metric's blind spot as disadvantages


def tags_text(value: Any) -> str:
    """A solution's ``tags`` (``[{"tag": ..., "risk_ids": [...]}]``) as one line each: the label and the risks it mitigates."""
    lines = []
    for item in value if isinstance(value, (list, tuple)) else []:
        if isinstance(item, dict) and str(item.get("tag") or "").strip():
            risks = ", ".join(str(r) for r in item.get("risk_ids") or [])
            lines.append(f"- {str(item['tag']).strip()}" + (f" (risk: {risks})" if risks else ""))
        elif isinstance(item, str) and item.strip():
            lines.append(f"- {item.strip()}")
    return "\n".join(lines)


def ordered_fields(record: Dict[str, Any]) -> List[tuple]:
    """The record's fields, a solution's or metric's primary text first, the rest in stored order."""
    fields = record.get("fields") or {}
    first = SOLUTION_FIRST if record.get("type") == "solution" else METRIC_FIRST if record.get("type") == "metric" else ()
    head = [(k, fields[k]) for k in first if k in fields]
    return head + [(k, v) for k, v in fields.items() if k not in first]


def record_name(record: Dict[str, Any]) -> str:
    fields = record.get("fields") or {}
    for key in NAME_KEYS:
        found = text_of(fields.get(key))
        if found:
            return " ".join(found.split())
    return str(record.get("recordId") or "(unnamed)")


def findings_text(record: Dict[str, Any]) -> str:
    """The record's findings (where it does not follow the field standards), one line each; empty on a server that computes none."""
    return "\n".join(f"- {line}" for line in spec_shape.findings_lines(record.get("findings")))


def render_record(record: Dict[str, Any], letter: str) -> str:
    fields = record.get("fields") or {}
    record_id = str(record.get("recordId") or "")
    lines = [f"### {letter}: {record_name(record)} ({record_id})"]
    for key, value in ordered_fields(record):
        if key in NAME_KEYS:
            continue
        body = tags_text(value) if key == "tags" else text_of(value)
        if not body:
            continue
        if "\n" in body:
            lines += ["", f"**{key}:**", body]
        else:
            lines += ["", f"**{key}:** {body}"]
    found = findings_text(record)
    if found:
        lines += ["", "**findings:**", found]
    return "\n".join(lines)


def subject_section(spec: Dict[str, Any]) -> List[str]:
    """The subject's own fields and a quest's context values, as two short sections (nothing for an older server, which has no subject block)."""
    block = spec_shape.subject_of(spec)
    if not block:
        return []
    lines = ["", "## The intent itself", ""]
    for key, label in spec_shape.SUBJECT_FIELDS:
        body = text_of(block.get(key))
        if body:
            lines += [f"**{label}:** {body}" if "\n" not in body else f"**{label}:**\n{body}", ""]
    arises = spec_shape.arises_label(block.get("arisesFrom"))
    if arises:
        lines += [f"**Arises from:** {arises}", ""]
    values = block.get("questValues") or {}
    shown = [(label, text_of(values.get(key))) for key, label in spec_shape.QUEST_VALUE_FIELDS if text_of(values.get(key))]
    if shown:
        lines += ["## The quest's own context", "",
                  "These are the quest's own fields, edited as quest fields. They are context for the specification, never records of it.", ""]
        for label, body in shown:
            lines += [f"**{label}:** {body}" if "\n" not in body else f"**{label}:**\n{body}", ""]
    while lines and lines[-1] == "":
        lines.pop()
    return lines


def render_spec_block(spec: Dict[str, Any]) -> str:
    """The managed block body for one ``get_spec`` answer."""
    records = [r for r in (spec.get("records") or []) if isinstance(r, dict) and not r.get("derived")]     # a computed row is no specification record
    lines = ["# Specification (ESOI)", "",
             f"<!-- spec-digest: {spec.get('digest') or ''} -->",
             "Problems, ideals, solutions, implementations and metrics of this quest. Cite a record "
             "as `ESOI_SPEC.md, section <recordId>`."]
    lines += subject_section(spec)
    known = {row[0] for row in TYPE_ORDER}
    for rtype, heading, letter in TYPE_ORDER:
        group = [r for r in records if r.get("type") == rtype]
        if not group:
            continue
        lines += ["", f"## {heading}"]
        for record in group:
            lines += ["", render_record(record, letter)]
    other = [r for r in records if r.get("type") not in known]
    if other:
        lines += ["", "## Other records"]
        for record in other:
            lines += ["", render_record(record, str(record.get("type") or "?")[:2].upper())]
    if not records:
        lines += ["", "_(no specification records yet)_"]
    return "\n".join(lines)


def render_spec_file(existing: str, quest_id: str, spec: Dict[str, Any]) -> str:
    out = existing or ""
    if not re.match(r"^---\n.*?\n---\n?", out, re.DOTALL):
        out = f"---\nquest_id: {quest_id}\n---\n\n{out}"
    return replace_between(out, SPEC_START, SPEC_END, render_spec_block(spec))


def pull_spec_to_folder(client: Any, quest_id: str, folder: str, *,
                        filename: str = "ESOI_SPEC.md") -> Optional[int]:
    """Write the quest's spec into ``folder``/``filename`` when its content changed.

    Returns the number of records the file now holds, or None when the spec could not be read (the
    file is then left exactly as it was). Never raises: a spec problem must not stop a pull. A quest
    with no records and no existing file gets no file.
    """
    try:
        spec = client.get_spec("quest", quest_id)
    except Exception as e:  # noqa: BLE001 -- best-effort by contract
        log.info("spec read for quest %s failed (%s); %s left as it was", quest_id, e, filename)
        return None
    if not isinstance(spec, dict):
        return None
    records: List[Any] = [r for r in spec.get("records") or [] if not (isinstance(r, dict) and r.get("derived"))]
    path = Path(folder) / filename
    try:
        existing = path.read_text(encoding="utf-8") if path.exists() else ""
        if not records and not existing:
            return 0
        rendered = render_spec_file(existing, quest_id, spec)
        if rendered != existing:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(rendered, encoding="utf-8")
    except OSError as e:  # pragma: no cover - filesystem edge
        log.warning("could not write %s for quest %s: %s", filename, quest_id, e)
        return None
    return len(records)
