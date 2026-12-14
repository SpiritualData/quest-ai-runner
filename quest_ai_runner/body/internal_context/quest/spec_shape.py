"""The shape of a Quest specification answer, read the same from an older Quest server and from a newer one.

A newer Quest server answers a quest's specification as the specification of the quest's own intent: ``subjectType`` is ``intent``, a
``subject`` block carries the subject's own fields (name, vision statement, opportunity, owner, background, solution coherence and diagram,
``arisesFrom``, ``questValues``), every record carries ``findings`` and ``repoId``, and a metric's blind-spot column is ``limitations``. An older
server has no ``subject`` block, answers ``subjectType`` ``quest`` with three pretend rows (``derived``), and calls the column ``disadvantages``.

Everything here is a pure read of one answer: no call is made, nothing is guessed that the answer does not say, and a key that is missing reads as
empty. Callers that must work against both servers go through these helpers instead of testing the shape themselves.
"""
from __future__ import annotations

from typing import Any, Dict, List, Mapping, Optional, Sequence

#: The intent fields of a ``subject`` block, in the order the template lists them (an intent's own fields), with the label a reader sees.
SUBJECT_FIELDS = (("name", "Name"), ("visionStatement", "Vision statement"), ("opportunity", "Opportunities"), ("owner", "Owner"),
                  ("background", "Background"), ("solutionCoherence", "Solution coherence"), ("solutionDiagram", "Solution diagram"))
#: The quest's own context values: never specifications, shown as the quest's context.
QUEST_VALUE_FIELDS = (("purpose", "Purpose"), ("acceptanceCriteria", "Acceptance criteria"), ("currentState", "Current state"),
                      ("preferencesText", "Preferences"))
OLD_METRIC_COLUMN = "disadvantages"
NEW_METRIC_COLUMN = "limitations"


def subject_of(spec: Optional[Mapping[str, Any]]) -> Dict[str, Any]:
    """The ``subject`` block of a specification answer, or ``{}`` for an older server (which has none)."""
    block = (spec or {}).get("subject")
    return dict(block) if isinstance(block, Mapping) else {}


def is_new_shape(spec: Optional[Mapping[str, Any]]) -> bool:
    """Whether the answer came from a server that gives every quest its own intent (it carries the ``subject`` block)."""
    return bool(subject_of(spec))


def metric_limitations(fields: Mapping[str, Any]) -> str:
    """What a metric cannot see, read from ``limitations`` (newer server) and else ``disadvantages`` (older server)."""
    for key in (NEW_METRIC_COLUMN, OLD_METRIC_COLUMN):
        found = str((fields or {}).get(key) or "").strip()
        if found:
            return found
    return ""


def metric_limitations_key(spec: Optional[Mapping[str, Any]], fields: Optional[Mapping[str, Any]] = None) -> str:
    """The column a write of a metric's blind spot must use: the one the stored record already uses, else the one the server's shape implies."""
    if fields:
        if NEW_METRIC_COLUMN in fields:
            return NEW_METRIC_COLUMN
        if OLD_METRIC_COLUMN in fields:
            return OLD_METRIC_COLUMN
    return NEW_METRIC_COLUMN if is_new_shape(spec) else OLD_METRIC_COLUMN


def conditionals_text(value: Any) -> Optional[str]:
    """A metric's cascading conditionals as text: the text itself, or a list of text stages joined ``" > "`` (the form ``esoi`` reads). A list of
    anything else (a structured form this reader does not know) is ``None``: the caller leaves the field alone rather than inventing a rendering."""
    if value is None:
        return ""
    if isinstance(value, str):
        return value.strip()
    if isinstance(value, (list, tuple)):
        if all(isinstance(item, str) for item in value):
            return " > ".join(item.strip() for item in value if item.strip())
        return None
    return None


def arises_label(arises: Optional[Mapping[str, Any]], names: Optional[Mapping[str, str]] = None) -> str:
    """Where a sub-intent or a quest's intent arises from, as words. Reads the overview's ``{intentId, recordId}`` and the subject block's
    ``{subjectType, subjectId, name, recordId, solutionId}``; ``names`` maps an intent id to its name when the answer carries none."""
    if not arises:
        return ""
    parent_id = str(arises.get("subjectId") or arises.get("intentId") or arises.get("questId") or "")
    name = str(arises.get("name") or (names or {}).get(parent_id) or parent_id).strip()
    record = str(arises.get("recordId") or "")
    solution = str(arises.get("solutionId") or "")
    where = f"implementation {record}" if record else "its parent"
    if solution:
        where += f" of solution {solution}"
    return f"{where} in {name}" if name else where


def findings_lines(findings: Any, *, limit: int = 8) -> List[str]:
    """One plain line per finding (``severity rule field: message``), at most ``limit``, errors first."""
    rows = [f for f in (findings or []) if isinstance(f, Mapping)]
    rows.sort(key=lambda f: {"error": 0, "incomplete": 1}.get(str(f.get("severity")), 2))
    out = []
    for f in rows[:limit]:
        field = f" {f['field']}" if f.get("field") else ""
        out.append(f"{f.get('severity') or 'advisory'} {f.get('rule') or ''}{field}: {str(f.get('message') or '').strip()}".replace("  ", " "))
    if len(rows) > limit:
        out.append(f"... and {len(rows) - limit} more")
    return out


def catalog_fields(catalog: Optional[Mapping[str, Any]], record_type: str) -> List[Dict[str, Any]]:
    """The field catalog's entries for one record type (``fields`` of ``types[<type>]``), in the server's order; ``[]`` for an older server."""
    types = (catalog or {}).get("types") or {}
    entry = types.get(record_type) or {}
    return [dict(f) for f in entry.get("fields") or [] if isinstance(f, Mapping)]


def catalog_type(catalog: Optional[Mapping[str, Any]], record_type: str) -> Dict[str, Any]:
    """The catalog's whole entry for a record type (``columns``, ``libraryColumns``, ``derived``, ``retired``, ``listColumns``, ...), or ``{}``."""
    entry = ((catalog or {}).get("types") or {}).get(record_type)
    return dict(entry) if isinstance(entry, Mapping) else {}


def writable_names(catalog: Optional[Mapping[str, Any]], record_type: str, fallback: Sequence[str]) -> List[str]:
    """The columns a record of this type may be written with: the catalog's, less the read-only (derived or retired) ones; ``fallback`` without one."""
    entry = catalog_type(catalog, record_type)
    if not entry.get("columns"):
        return list(fallback)
    blocked = set(entry.get("derived") or []) | set(entry.get("retired") or [])
    return [c for c in entry["columns"] if c not in blocked]


def field_line(field: Mapping[str, Any]) -> str:
    """One catalog field as a prompt line: ``key (label): prompt``, marked required or one-liner."""
    marks = (" [required]" if field.get("required") else "") + (" [one line]" if field.get("oneLiner") else "")
    prompt = str(field.get("prompt") or "").strip()
    return f"{field.get('key')}{marks}" + (f": {prompt}" if prompt else "")
