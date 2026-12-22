"""The names QAR knows about itself, and the names a request holds that nothing has placed yet.

QAR's own glossary (``glossary.csv`` beside this module) adds to the hub's (AHOHS, ESOI). ``ground`` places every name a request holds from the glossaries, then
from the files around the folders this deployment works in (the hub's bounded search), and says which names nothing placed. A search that found nothing is
remembered for a few minutes so a turn does not pay for the same search again. The hub does the placing; this module only supplies QAR's names and folders."""
from __future__ import annotations

import csv
import os
import re
import time
from pathlib import Path
from typing import Any, Dict, List, Mapping, Sequence, Tuple

from hubofhubs.api import ground_terms, term_lines, ungrounded

GLOSSARY = Path(__file__).resolve().parent / "glossary.csv"
REMEMBER_SECONDS = 600.0
remembered: Dict[Tuple[str, str], Tuple[float, List[Dict[str, Any]]]] = {}


def glossary() -> List[Dict[str, str]]:
    try:
        with open(GLOSSARY, encoding="utf-8", newline="") as handle:
            return [dict(row) for row in csv.DictReader(handle)]
    except OSError:
        return []


_LATEST_MARKERS = (
    re.compile(r"Latest message to you(?: from [^\n]*)?:\n"),
)


def person_words(message: str) -> str:
    """The words the person actually wrote this turn, with any caller-wrapped instructions removed.

    A team-chat or community-chat caller wraps the thread and its lane instructions (STAY IN YOUR LANE, ONLY, do NOT ...)
    around the person's message and marks where the message starts ("Latest message to you:"). Capitalised words in those
    instructions are not names the person used, so the text after the LAST marker is the only text names are looked for in.
    A message with no marker is returned unchanged (it is already the person's own words)."""
    text = message or ""
    cut = -1
    end = 0
    for pattern in _LATEST_MARKERS:
        for match in pattern.finditer(text):
            if match.start() >= cut:
                cut, end = match.start(), match.end()
    return text[end:].strip() if cut >= 0 else text


def default_roots() -> List[str]:
    """Where a name is searched for when the caller names no folder: the process's own working folder."""
    return [os.getcwd()]


def persons_words(request: str) -> str:
    """The request without the system's own headings (``--- NEW MESSAGES FROM THE USER SINCE YOU STARTED ---`` and the like, which the executor puts around a
    message it folds in): capital words of a heading are not names a person used, so they are never searched for."""
    return "\n".join(line for line in str(request or "").splitlines() if not (line.startswith("--- ") and line.rstrip().endswith(" ---")))


def ground(request: str, folders: Sequence[str] = ()) -> List[Dict[str, Any]]:
    """One record per name in the request (the hub's ``ground_terms`` shape). The first folder whose files place a name wins; a name no folder placed stays ungrounded."""
    roots = [f for f in folders if f and Path(f).is_dir()] or default_roots()
    request = persons_words(request)
    key = (request, "|".join(roots))
    now = time.monotonic()
    hit = remembered.get(key)
    if hit is not None and now - hit[0] < REMEMBER_SECONDS:
        return [dict(t) for t in hit[1]]
    merged: Dict[str, Dict[str, Any]] = {}
    for index, root in enumerate(roots[:3]):
        for term in ground_terms(request, root, glossary(), search=True):
            if term["term"] not in merged or (term["grounded"] and not merged[term["term"]]["grounded"]):
                merged[term["term"]] = term
    found = list(merged.values())
    remembered[key] = (now, [dict(t) for t in found])
    return found


def view_block(terms: Sequence[Mapping[str, Any]]) -> str:
    """The lines the planner and the answer read first: what each name stands for and where that is written, and the names nothing placed."""
    lines = term_lines(terms)
    return ("NAMES IN THIS REQUEST (read before anything else; use these meanings, never another):\n" + "\n".join(lines)) if lines else ""


def open_names(terms: Sequence[Mapping[str, Any]]) -> List[str]:
    return ungrounded(terms)


def open_names_unless_documented(terms: Sequence[Mapping[str, Any]], context_view: Any, chosen_path: Any = "") -> List[str]:
    """``open_names``, except for a question about the product answered from its documentation: a name the glossary and the files did not place there is a word of the
    person's own (an everyday acronym such as SMS), not one of QAR's, and the documentation either describes it or the reply says it does not. Asking the person what it
    stands for is not an answer to a product question (measured 2026-12-15: "Can Quest text me my habit reminders by SMS?" ended with "What does SMS stand for here?")."""
    from quest_ai_runner.intelligence.mind.context_intake.orchestrator_events import holds_documentation
    if chosen_path == "product_docs" or holds_documentation(context_view if isinstance(context_view, str) else None):
        return []
    return ungrounded(terms)
