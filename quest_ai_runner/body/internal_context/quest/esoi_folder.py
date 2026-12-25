"""A quest's ESOI folder for one turn: written into a temporary folder, read back as the files that changed, and always deleted.

Role: the files only. Quest owns the specifications and hands the folder out (``client.get_esoi_folder``); the hub reads it; what changed goes back through
``client.apply_esoi_folder``. Nothing here keeps a copy."""
from __future__ import annotations

import csv
import io
import json
import re
import tempfile
from contextlib import contextmanager
from pathlib import Path, PurePosixPath
from typing import Dict, Iterator, Mapping, Optional

NOT_KEPT_PARTS = (".esoi_cache", "__pycache__")      # caches the programs make
NOT_KEPT_NAMES = (".gitignore",)
ANSWERS_FILE = "hub_answers.json"                    # the hub's answers store, at the top of the folder
INTENTS_FILE = "esoi/intent.csv"
#: Where ESOI keeps what an intent's options are chosen from. It holds reply words and who chose, so it is never a file of the saved folder: between turns it
#: travels in the answers store of the person whose turn it was, which goes to nobody else.
CHOOSING_FILE = "esoi/interactions/anonymous.json"
CHOOSING_KEY = "esoi-choosing-record"
#: The pages ESOI writes for a reader from the specifications: never part of a quest's folder, which keeps the specifications themselves.
SCAFFOLD_NAMES = ("README.md", "COMPONENTS.md", "SPECS.md", "diagram.md")


@contextmanager
def temporary_folder(files: Optional[Mapping[str, str]] = None) -> Iterator[Path]:  # standards-waive: logic-in-its-layer holds the folder Quest hands out for one turn
    """A temporary folder holding ``files`` (relative path -> text), deleted on the way out, also after an error."""
    with tempfile.TemporaryDirectory(prefix="quest_esoi_") as made:
        root = Path(made).resolve()
        write_files(root, files or {})
        yield root


def write_files(root: Path, files: Mapping[str, str]) -> None:
    for name, text in files.items():
        relative = PurePosixPath(str(name))
        if relative.is_absolute() or ".." in relative.parts or not relative.parts:
            raise ValueError(f"the folder names a file outside itself: {name!r}")
        path = root.joinpath(*relative.parts)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(str(text), encoding="utf-8", newline="")


def answers_of(root: Path) -> dict:
    path = root / ANSWERS_FILE
    return json.loads(path.read_text(encoding="utf-8") or "{}") if path.is_file() else {}


def restore_choosing(root: Path) -> None:
    """This person's choosing record, put where ESOI reads it for one turn."""
    kept = answers_of(root).get(CHOOSING_KEY)
    if kept:
        write_files(root, {CHOOSING_FILE: kept})


def keep_choosing(root: Path) -> None:
    """Move what ESOI wrote to its shared record into this person's answers store, and remove the record."""
    record = root / CHOOSING_FILE
    if record.is_file():
        write_files(root, {ANSWERS_FILE: json.dumps({**answers_of(root), CHOOSING_KEY: record.read_text(encoding="utf-8")}, indent=1, sort_keys=True)})
        record.unlink()


def read_files(root: Path) -> Dict[str, str]:
    """Every kept file of the folder, relative path -> text. The pages ESOI writes from the specifications are left out, so they are never saved, changed or deleted here."""
    found: Dict[str, str] = {}
    for path in sorted(root.rglob("*")):
        relative = path.relative_to(root)
        if path.is_file() and not set(relative.parts) & set(NOT_KEPT_PARTS) and relative.name not in (*NOT_KEPT_NAMES, *SCAFFOLD_NAMES) and relative.suffix != ".lock":
            found[relative.as_posix()] = path.read_bytes().decode("utf-8")
    return found


def changed(before: Mapping[str, str], after: Mapping[str, str]) -> Dict[str, Optional[str]]:
    """Only what differs; None for a file that was deleted."""
    out: Dict[str, Optional[str]] = {name: text for name, text in after.items() if before.get(name) != text}
    out.update({name: None for name in before if name not in after})
    return out


def rows_of(text: str) -> list:
    return list(csv.DictReader(io.StringIO(text or "")))


def merged_csv(theirs: str, ours: str) -> str:
    """Their rows, with what ours states for the same id, and our new rows after them. The first column is the id."""
    first, second = csv.DictReader(io.StringIO(theirs)), csv.DictReader(io.StringIO(ours))
    columns = list(first.fieldnames or [])
    columns += [c for c in (second.fieldnames or []) if c not in columns]
    if not columns:
        return ours or theirs
    rows = {row[columns[0]]: dict(row) for row in first}
    for row in second:
        rows.setdefault(row[columns[0]], {}).update({k: v for k, v in row.items() if v})
    out = io.StringIO()
    writer = csv.DictWriter(out, fieldnames=columns, restval="", lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows.values())
    return out.getvalue()


def moved_into(made: Mapping[str, str], quest_folder: Mapping[str, str]) -> Dict[str, str]:
    """A folder ``made`` from a person's first words, laid into the folder of the quest just created for them: the intent takes the quest's id, their rows are
    kept and ours are added. A file the quest's folder has and ours has not stays as it is."""
    ours = {name: text for name, text in made.items() if name != "esoi.toml"}
    old = next((r.get("intent_id") for r in rows_of(ours.get(INTENTS_FILE, ""))), "")
    new = next((r.get("intent_id") for r in rows_of(quest_folder.get(INTENTS_FILE, ""))), "")
    if old and new and old != new:
        ours = {name: re.sub(rf"(?<![\w-]){re.escape(old)}(?![\w-])", new, text) for name, text in ours.items()}
    out = dict(quest_folder)
    for name, text in ours.items():
        out[name] = merged_csv(out[name], text) if name in out and name.endswith(".csv") else text
    return out
