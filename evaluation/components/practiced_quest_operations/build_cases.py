"""Checks ``cases.json`` for the practiced-quest-operations metric: about 340 labelled Quest requests as people word them, written by a fast model that was
told only what each entry is for (never its examples or any arm), then read by a person; at least three for every entry the direct path may carry out and two
for every other entry, and at least forty unsupported requests (general questions, chat, things Quest does not do), whose expected entry is the empty string.
The expected entry was set from what the request asks, never from what an arm returned. No case may be an example (compared the way the hub's
``matching_report`` compares them, through ``copies_of``, and without punctuation): a copy proves nothing about fresh wordings. A miss is reported as a miss;
no declaration or prompt is changed to pass one case. ``cases.json`` is data kept in this folder; this module is its checker, run by
``tests/test_practiced_operation_cases.py``. The real asks people made are never here: their private labelled file is run by a private script."""
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List, Mapping, Sequence

HERE = Path(__file__).resolve().parent
MIN_PER_DIRECT_ENTRY, MIN_PER_OTHER_ENTRY, MIN_UNSUPPORTED = 3, 2, 40


def load_cases() -> List[Dict[str, Any]]:
    return json.loads((HERE / "cases.json").read_text())


def plain(text: str) -> str:
    return re.sub(r"[^a-z0-9 ]", "", re.sub(r"\s+", " ", str(text).lower())).strip()


def problems(cases: Sequence[Mapping[str, Any]], operations: Sequence[Mapping[str, Any]]) -> List[str]:
    """What is wrong with the cases against the declaration; empty when they are sound."""
    from hubofhubs.api import copies_of, examples_of
    from quest_ai_runner.body.muscle_memory.tool_entries import is_direct
    found: List[str] = []
    names = {str(op["name"]): op for op in operations}
    ids = Counter(str(case.get("id")) for case in cases)
    found += [f"id {ident} repeats" for ident, n in ids.items() if n > 1]
    found += [f"{case['id']} expects {case['expect']!r}, which is no entry" for case in cases if case["expect"] and case["expect"] not in names]
    examples = [{"example": row["example"]} for row in examples_of(operations)]
    found += [f"{case['id']} is a copy of an example" for case in copies_of(cases, examples)]
    known = {plain(row["example"]) for row in examples}
    found += [f"{case['id']} is an example without its punctuation" for case in cases if plain(case["request"]) in known]
    counts = Counter(str(case["expect"]) for case in cases)
    for name, op in names.items():
        need = MIN_PER_DIRECT_ENTRY if is_direct(op) else MIN_PER_OTHER_ENTRY
        if counts[name] < need:
            found.append(f"{name} has {counts[name]} cases, fewer than {need}")
    if counts[""] < MIN_UNSUPPORTED:
        found.append(f"only {counts['']} unsupported cases, fewer than {MIN_UNSUPPORTED}")
    return found
