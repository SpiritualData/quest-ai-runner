"""Checks ``cases.json`` for the practiced-quest-operations metric: about 340 labelled Quest requests as people word them, written by a fast model that was
told only what each entry is for (never its examples or any arm), then read by a person; at least three for every entry the direct path may carry out and two
for every other entry, and at least forty unsupported requests (general questions, chat, things Quest does not do), whose expected entry is the empty string.
The expected entry was set from what the request asks, never from what an arm returned. No case may be an example (compared the way the hub's
``matching_report`` compares them, through ``copies_of``, and without punctuation): a copy proves nothing about fresh wordings. A miss is reported as a miss;
no declaration or prompt is changed to pass one case. A case may name ``also``, entries that serve the same request too, and must then give its ``reason`` (two entries that read the same thing for a request that names neither's own input). ``cases.json`` is data kept in this folder; this module is its checker, run by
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
    for case in cases:
        also = case.get("also") or []
        found += [f"{case['id']} accepts {name!r}, which is no entry" for name in also if name not in names]
        found += [f"{case['id']} accepts another entry and gives no reason" for _ in [0] if also and not str(case.get("reason") or "").strip()]
        found += [f"{case['id']} accepts the entry it expects" for _ in [0] if case["expect"] in also]
    counts = Counter(str(case["expect"]) for case in cases)
    for name, op in names.items():
        need = MIN_PER_DIRECT_ENTRY if is_direct(op) else MIN_PER_OTHER_ENTRY
        if counts[name] < need:
            found.append(f"{name} has {counts[name]} cases, fewer than {need}")
    if counts[""] < MIN_UNSUPPORTED:
        found.append(f"only {counts['']} unsupported cases, fewer than {MIN_UNSUPPORTED}")
    return found


def load_heldout() -> List[Dict[str, Any]]:
    return json.loads((HERE / "heldout_cases.json").read_text())


def heldout_problems(heldout: Sequence[Mapping[str, Any]], cases: Sequence[Mapping[str, Any]], operations: Sequence[Mapping[str, Any]]) -> List[str]:
    """What is wrong with the held-out set (``heldout_cases.json``, made by ``build_heldout.py`` and never shown to the example-growing loop): a request equal to
    an example (declared, extra, learned-from-a-real-ask or GROWN: ``standard_operations`` holds them all), to a public case or to another held-out request, or an
    entry that is none. Empty when it is sound."""
    from hubofhubs.api import examples_of
    found: List[str] = []
    names = {str(op["name"]) for op in operations}
    known = {plain(row["example"]) for row in examples_of(operations)}
    public = {plain(case["request"]) for case in cases}
    seen = Counter(plain(case["request"]) for case in heldout)
    for case in heldout:
        text = plain(case["request"])
        if case["expect"] not in names:
            found.append(f"{case['id']} expects {case['expect']!r}, which is no entry")
        if text in known:
            found.append(f"{case['id']} is an example")
        if text in public:
            found.append(f"{case['id']} is a public case")
        if seen[text] > 1:
            found.append(f"{case['id']} repeats")
    return found
