"""Private real requests tagged with the path that serves them, as a conditional case source of the route-a-request metric.

A reader tagged real chat requests with the path that fully serves each (``expected_path``, one of the nine paths), the other paths that also serve it (``also_needs``) and a second reader's
adjudicated acceptable paths. The text and tags stay in the private dataset, OUTSIDE this repository, found through ``QAR_PRIVATE_PATH_TAGS_DATASET`` (the dataset folder, or its ``tagging`` folder). With
it absent the source contributes no case and nothing fails. Nothing from the data is copied here: the digest of the cases is the sha256 of every present file, written into the untracked
``datasets/case_sources.local.json`` (``private_routes.publish_digest`` joins the two sources) before the case files are hashed, so a row recorded with the set and a row recorded without it never compare.
Request text is never written to a result or a log: a row carries the case id, the paths and the fold only.

A case is right when the path an arm chooses is its expected path, one of its also-needed paths or an adjudicated acceptable path. Arms that learn from labelled requests are
cross-validated: every case has a fold (a fixed hash of its id, five folds) and an arm may use as examples only the cases of the other folds, so a case is never an example for itself or for its own fold.
A team-chat message that names no one the assistant and that production left unanswered is stopped by the chat's own gate before any arm runs; the scorer takes it as ``no_action`` for every arm alike.
"""
import hashlib
import json
import os
import re
from pathlib import Path

ENV = "QAR_PRIVATE_PATH_TAGS_DATASET"
SOURCE = "path_tags"
ABSENT = "private:absent"
FOLDS = 5
MIN_SURE = 0.75
HANDLE = re.compile(r"@[^@\n]{1,60}\(AI\)", re.IGNORECASE)      # how a team chat message names the assistant
TAGS = "chat_sample_tags.jsonl"
ADJUDICATED = "agreement/adjudicated.jsonl"
CHUNKS = "chunks"


def folder(environ=None):
    """The ``tagging`` folder of the private dataset named by the environment, or None."""
    environ = os.environ if environ is None else environ
    raw = (environ.get(ENV) or "").strip()
    if not raw:
        return None
    path = Path(raw).expanduser()
    for candidate in (path, path / "tagging"):
        if (candidate / TAGS).is_file() and (candidate / CHUNKS).is_dir():
            return candidate
    return None


def files(where):
    return [where / TAGS, where / ADJUDICATED, *sorted((where / CHUNKS).glob("chunk_*.jsonl"))]


def digest_part(environ=None):
    """``private:absent`` or ``path_tags:<sha256 over the tag, adjudication and request files present>``."""
    where = folder(environ)
    if where is None:
        return ABSENT
    sha = hashlib.sha256()
    for path in files(where):
        if path.is_file():
            sha.update(hashlib.sha256(path.read_bytes()).digest())
    return f"{SOURCE}:{sha.hexdigest()}"


def rows_of(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()] if path.is_file() else []


def fold_of(sample_id):
    """The fold (0 to 4) of a case: a fixed hash of its id, so a re-run, a larger run and another machine draw the same folds."""
    return int(hashlib.sha1(("cv5:" + str(sample_id)).encode()).hexdigest(), 16) % FOLDS


def facts_of(row):
    """Where the message came from, as the one-call arm is told it."""
    place = {"quest_ai_chat": "a one-to-one chat with the assistant", "legacy_ai_chat": "a one-to-one chat with the assistant", "team_chat": "a shared team chat"}.get(row["store"], row["store"])
    if row["store"] == "team_chat":
        place += ", the message names the AI with its handle" if HANDLE.search(row["input"]) else ", the message does not name the AI with its handle"
    return place + (", a quest is open" if row["on_quest"] else ", no quest is open")


def gate_of(row):
    """``silent`` for a team chat message that names no assistant and that production left unanswered (the chat's gate stops it before any arm), else ``open``."""
    if row["store"] != "team_chat":
        return "open"
    return "open" if HANDLE.search(row["input"]) or row["replied"] else "silent"


def eligible(environ=None):
    """The tagged real requests with their text, once per request: ``{"id", "tag", "input", "before", "on_quest", "store", "replied"}`` (the dataset's own rule for a usable tag)."""
    where = folder(environ)
    if where is None:
        return []
    chunks = {}
    for path in sorted((where / CHUNKS).glob("chunk_*.jsonl")):
        for row in rows_of(path):
            chunks[row["sample_id"]] = row
    seen, out = set(), []
    for tag in rows_of(where / TAGS):
        if tag.get("input_class") != "real_request" or float(tag.get("sure") or 0) < MIN_SURE or tag.get("verdict") == "cannot_tell" or tag.get("input_key") in seen:
            continue
        seen.add(tag.get("input_key"))
        chunk = chunks.get(tag["sample_id"])
        if chunk and str(chunk.get("input") or "").strip():
            out.append({"id": tag["sample_id"], "tag": tag, "input": str(chunk["input"]), "before": str(chunk.get("before") or ""), "on_quest": bool(chunk.get("on_quest")),
                        "store": str(chunk.get("store") or ""), "replied": bool(chunk.get("ai_reply"))})
    return out


def accepted(where, rows):
    """``{sample_id: acceptable paths}``: the tag's own also-needed paths and the adjudicated ones."""
    adjudicated = {row["sample_id"]: list(row.get("acceptable_paths") or []) for row in rows_of(where / ADJUDICATED)}
    return {row["id"]: sorted(set(row["tag"].get("also_needs") or []) | set(adjudicated.get(row["id"], []))) for row in rows}


def examples_for(fold, environ=None):
    """The labelled requests an arm may learn from for a case of ``fold``: every eligible case of the OTHER folds, as ``{"label", "example", "context"}`` (the shape the hub's ``LabelledPaths`` takes)."""
    from hubofhubs.api import path_card
    return [{"label": row["tag"]["expected_path"], "example": row["input"][:1000],
             "context": path_card(row["input"], {"facts": facts_of(row), "before": row["before"]})} for row in eligible(environ) if fold_of(row["id"]) != fold]


def load_cases(environ=None):
    """One case per tagged request when the dataset is present; none otherwise. ``kind`` is ``path`` (an arm must not read it), the stratum is the expected path."""
    where = folder(environ)
    if where is None:
        return []
    rows = eligible(environ)
    accept = accepted(where, rows)
    cases = []
    for row in rows:
        cases.append({"id": f"private-path-{row['id']}", "kind": "path", "source": SOURCE, "private": True, "stratum": f"path:{row['tag']['expected_path']}",
                      "args": {"request": row["input"][:1000], "context": {"facts": facts_of(row), "before": row["before"], "fold": fold_of(row["id"]), "gate": gate_of(row)}},
                      "expect": row["tag"]["expected_path"], "accept": accept[row["id"]]})
    return cases
