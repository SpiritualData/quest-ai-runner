"""What QAR declares to the hub about asks: where decisions go and what a person already answered. Two Quest-own solutions, one arm each, no model call.

* ``declare-where-requests-and-decisions-go``: the decisions waiting with whose each is, the representative for each surface, and the representative declaration the hub's
  Representing solution takes (``declarations``: one entry whose ``preferences.standing_answers`` lists the inputs the person settled).
* ``declare-what-people-answer-and-correct``: the answers a person gave (the hub's answers store, ``{ask id: {status, person, choice_id}}``) with the quest scope each was given in
  (kept here, beside that store) and the names of the answers that stand for one quest scope: the person's own (no scope) and that quest's.

The hub reads the standing names as ``context["standing"]`` of Choose who answers a pending input; it has no input for a scope, so the scope is applied here, before the hub is asked.
The scope book is one small JSON file beside the hub's answers store. Standard library plus ``esoi``."""
from __future__ import annotations

import json
import os
import tempfile
from typing import Any, Dict, List, Mapping, Optional, Sequence

from esoi import implementation

SCOPES_FILE = "esoi_next_scopes.json"


def scopes_path_for(answers_path: Optional[str]) -> str:
    """The scope book that sits beside an answers store, or an empty string when the store is not a file."""
    return os.path.join(os.path.dirname(os.path.abspath(answers_path)), SCOPES_FILE) if answers_path else ""


def read_scopes(path: str) -> Dict[str, Any]:
    """``{ask id: {"quest_scope", "when"}}``; a missing or unreadable file is an empty book."""
    try:
        with open(path, encoding="utf-8") as handle:
            data = json.load(handle)
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def note_scope(path: str, ask_id: str, quest_scope: str, when: str, on_silence: Optional[Mapping[str, Any]] = None) -> None:
    """Remember the quest an ask was raised under; the first note of an ask stands. ``on_silence`` (``choice_id``, ``label``, ``due``, ``decision_id``) is the default the
    person's representative applies when nobody answers by ``due``: only a default that is reversible, free and internal is ever noted."""
    if not path or not ask_id:
        return
    book = read_scopes(path)
    if ask_id in book:
        return
    book[ask_id] = {"quest_scope": quest_scope or "", "when": when}
    if on_silence:
        book[ask_id]["on_silence"] = dict(on_silence)
    write_scopes(path, book)


def close_silence(path: str, ask_id: str, state: str) -> None:
    """Mark the default of an ask as applied (a timestamp) or no longer needed (``answered``), so a later run applies nothing twice."""
    book = read_scopes(path)
    wait = (book.get(ask_id) or {}).get("on_silence")
    if isinstance(wait, dict) and not wait.get("closed"):
        wait["closed"] = state
        write_scopes(path, book)


def write_scopes(path: str, book: Mapping[str, Any]) -> None:
    folder = os.path.dirname(os.path.abspath(path))
    os.makedirs(folder, exist_ok=True)
    handle, temporary = tempfile.mkstemp(dir=folder, prefix=".scopes_", suffix=".json")
    with os.fdopen(handle, "w", encoding="utf-8") as out:
        json.dump(book, out, indent=1, sort_keys=True)
    os.replace(temporary, path)


@implementation("declare-what-people-answer-and-correct", "from_answered_asks")
class AnswersFromAskedActs:
    """Each applied answer of the person in the hub's answers store, with the scope and time of the book; the standing names of a quest scope are the answers given with no scope or in that scope."""
    REQUIRES = ()     # the answers and the book are arguments

    def corrections(self, person: str, answered: Optional[Mapping[str, Any]] = None, scopes: Optional[Mapping[str, Any]] = None, quest_scope: str = "") -> Mapping[str, Any]:
        found: List[Dict[str, Any]] = []
        for ask_id, row in sorted((answered or {}).items()):
            if not isinstance(row, Mapping) or row.get("status") != "applied" or row.get("person") != person:
                continue
            noted = (scopes or {}).get(ask_id) or {}
            found.append({"person": person, "quest_scope": str(noted.get("quest_scope") or ""), "work": str(ask_id), "name": str(ask_id),
                          "choice_id": str(row.get("choice_id") or ""), "when": str(noted.get("when") or "")})
        standing = [c["name"] for c in found if c["quest_scope"] in ("", quest_scope)]
        return {"corrections": found, "standing": standing}


@implementation("declare-where-requests-and-decisions-go", "from_open_asks")
class RoutesFromOpenAsks:
    """The waiting decisions as given, each marked answerable unless its assignee is an account nobody answers for (or it has none); the surfaces and their representatives as given."""
    REQUIRES = ()     # everything is an argument

    def routes(self, person: str, surfaces: Sequence[str] = (), representatives: Optional[Mapping[str, str]] = None, asks: Sequence[Mapping[str, Any]] = (),
               system_accounts: Sequence[str] = (), standing: Sequence[str] = ()) -> Mapping[str, Any]:
        silent = {str(a) for a in system_accounts}
        waiting = []
        for ask in asks:
            owner = str(ask.get("assignee") or "")
            waiting.append({"id": str(ask.get("id") or ""), "assignee": owner, "quest_id": str(ask.get("quest_id") or ""), "can_answer": bool(owner) and owner not in silent})
        reps = {str(s): str((representatives or {}).get(s) or person) for s in surfaces}
        return {"source_names": [str(s) for s in surfaces], "representative_for": reps, "decisions_waiting": waiting,
                "declarations": {person: {"person": person, "preferences": {"standing_answers": [str(n) for n in standing]}}}}
