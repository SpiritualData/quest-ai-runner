"""``esoi next`` as Quest decision requests: the adapter that carries an ESOI act to a person and the answer back.

ESOI (the specification library) returns what a person should decide next as data: an *act* with an id, a kind and choices. This module
is the Quest side of that loop and nothing more; it has no model call and no knowledge of any one organization.

* ``fetch_acts`` runs ``esoi next --json --person KEY`` and returns the open acts, after checking the pinned contract.
* ``to_decision_request`` maps an act to the Quest decision-request payload, one button per ESOI choice. A button carries only the act id
  and the choice id (plus the words shown on it), never a command.
* ``answer`` is what a button does. The person key is supplied by the caller from the authenticated Quest user, never from request text.
  The open act is looked up again with ``esoi pending --json``, the choice is found by id, and the command is rebuilt from that record, so
  nothing a message or a button says is ever run. Only ``esoi`` and an allowlisted subcommand run, with ``--apply`` once, and an act
  answers once: a second call for the same act id returns the first result and runs nothing.
* ``route_reply`` decides what a reply is about: an explicit button first, then an explicit focus, then a classification of free text
  (ESOI reads no free text). ``classify_free_text`` takes the classifier as a parameter; every route offers "different topic".

The command and folder of ESOI come from the environment (``QAR_ESOI_COMMAND``, ``QAR_ESOI_PYTHONPATH``, ``QAR_ESOI_CONFIG``) so a
deployment points the adapter at its own ESOI project; answered act ids are kept in ``QAR_ESOI_ANSWERS_PATH``.
"""
from __future__ import annotations

import json
import os
import re
import shlex
import subprocess
import tempfile
import threading
from dataclasses import dataclass
from typing import Any, Callable, Dict, List, Mapping, Optional, Sequence

CONTRACT_VERSION = 1
"""The pinned shape of ESOI's JSON, checked by ``check_next`` and ``check_pending``. Version 1 is ESOI 0.18 (working copy, 2026-12-20):

* ``esoi next --json --person KEY`` is an object. With an act open it holds ``act``: an object with ``kind`` (text), ``act_id`` (text) and
  ``choice_ids`` (a list of text); ``act.choices`` is a list of objects with ``id`` and optionally ``label``, ``name``, ``command``,
  ``owner_only``; ``act.later`` is an object with ``id`` and ``label``. With no act open it has no ``act`` and still has ``kind``.
* ``esoi pending --json --person KEY`` is a list of objects with ``id``, ``status`` and ``act`` (the same act).
A change to any of this raises ``CONTRACT_VERSION`` here and in the tests, never a silent guess."""

ALLOWED_COMMANDS = ("place", "specs", "intent", "reply", "defer", "accept", "override", "run-flow", "retire", "away")
NO_APPLY_COMMANDS = ("defer",)     # these write when run and have no --apply flag
SUPPORTED_KINDS = ("place-intent", "choose-intent", "owners-disagree", "waiting-for-person", "recover")
DIFFERENT_TOPIC = "different-topic"
ANSWER_OPEN_QUESTION = "answer-open-question"
PERSON_KEY = re.compile(r"^[A-Za-z0-9_.@:-]{1,128}$")
PLACEHOLDER = re.compile(r"(^|=)[A-Z][A-Z_0-9 ]{2,}$")
SEPARATORS = ("&&", "||", ";", "|", ">", ">>", "<", "&")
EM_DASH = re.compile(r"\s*[—–]\s*")
CODE_SPAN = re.compile(r"\s*\(?`[^`]*`\)?")
LOCK = threading.Lock()


@dataclass(frozen=True)
class EsoiConfig:
    """How to reach ESOI and where the adapter keeps its answered act ids."""
    command: Sequence[str] = ("python3", "-m", "esoi")
    pythonpath: str = ""
    folder: str = ""
    timeout: int = 60
    answers_path: str = ""

    @classmethod
    def from_env(cls, env: Optional[Mapping[str, str]] = None) -> "EsoiConfig":
        source = env if env is not None else os.environ
        state = source.get("QAR_STATE_PATH") or "qar_state.json"
        return cls(command=tuple(shlex.split(source.get("QAR_ESOI_COMMAND") or "python3 -m esoi")),
                   pythonpath=source.get("QAR_ESOI_PYTHONPATH") or "", folder=source.get("QAR_ESOI_CONFIG") or "",
                   answers_path=source.get("QAR_ESOI_ANSWERS_PATH") or os.path.join(os.path.dirname(os.path.abspath(state)), "esoi_next_answers.json"))


@dataclass(frozen=True)
class RunResult:
    returncode: int
    stdout: str = ""
    stderr: str = ""


Runner = Callable[[Sequence[str], Mapping[str, str], int], RunResult]
Classifier = Callable[[str, Sequence[Mapping[str, str]]], Optional[str]]


def subprocess_runner(argv: Sequence[str], env: Mapping[str, str], timeout: int) -> RunResult:
    """Run one argument list, no shell, with a time limit; a timeout or a missing program is a result, not a traceback."""
    try:
        done = subprocess.run(list(argv), capture_output=True, text=True, timeout=timeout, env=dict(env), check=False, shell=False)
    except subprocess.TimeoutExpired:
        return RunResult(124, "", f"esoi did not answer within {timeout} seconds")
    except OSError as exc:
        return RunResult(127, "", f"esoi could not be started: {exc}")
    return RunResult(done.returncode, done.stdout or "", done.stderr or "")


def plain(text: str) -> str:
    """Words a person reads: no em or en dash, no code span."""
    return EM_DASH.sub(", ", CODE_SPAN.sub("", str(text or ""))).strip()


class Esoi:
    """One way to call ESOI: the configured command, folder and path, through an injectable runner."""

    def __init__(self, config: Optional[EsoiConfig] = None, runner: Optional[Runner] = None) -> None:
        self.config, self.runner = config or EsoiConfig.from_env(), runner or subprocess_runner

    def run(self, args: Sequence[str]) -> RunResult:
        cfg = self.config
        argv = list(cfg.command) + (["--config", cfg.folder] if cfg.folder else []) + list(args)
        env = dict(os.environ)
        if cfg.pythonpath:
            env["PYTHONPATH"] = cfg.pythonpath + (os.pathsep + env["PYTHONPATH"] if env.get("PYTHONPATH") else "")
        return self.runner(argv, env, cfg.timeout)

    def json(self, args: Sequence[str]) -> Any:
        """Parsed JSON of a call, or an ``{"error": text}`` object."""
        done = self.run(args)
        if done.returncode != 0:
            return {"error": plain(done.stderr or done.stdout) or f"esoi stopped with status {done.returncode}"}
        try:
            return json.loads(done.stdout)
        except ValueError:
            return {"error": "esoi did not return JSON"}


def valid_person(person_key: Any) -> bool:
    return isinstance(person_key, str) and bool(PERSON_KEY.match(person_key))


def act_shape_ok(act: Any) -> bool:
    return (isinstance(act, dict) and isinstance(act.get("kind"), str) and isinstance(act.get("act_id"), str)
            and isinstance(act.get("choice_ids"), list))


def check_next(payload: Any) -> Optional[str]:
    """None when ``payload`` has the pinned shape of ``esoi next --json``, else a plain reason."""
    if isinstance(payload, dict) and payload.get("error"):
        return str(payload["error"])
    if not isinstance(payload, dict) or not isinstance(payload.get("kind"), str):
        return f"ESOI answered in a shape this adapter does not know (contract {CONTRACT_VERSION}); nothing was offered"
    if "act" in payload and not act_shape_ok(payload["act"]):
        return f"ESOI returned an act without an id and choices (contract {CONTRACT_VERSION}); nothing was offered"
    return None


def check_pending(payload: Any) -> Optional[str]:
    if isinstance(payload, dict) and payload.get("error"):
        return str(payload["error"])
    if not isinstance(payload, list) or not all(isinstance(r, dict) and isinstance(r.get("id"), str) and isinstance(r.get("act"), dict) for r in payload):
        return f"ESOI listed its open acts in a shape this adapter does not know (contract {CONTRACT_VERSION})"
    return None


def fetch_acts(person_key: str, focus: Optional[str] = None, config: Optional[EsoiConfig] = None, runner: Optional[Runner] = None) -> Dict[str, Any]:
    """The open acts of one person: ``{"ok": True, "acts": [...]}`` or ``{"ok": False, "error": plain text, "acts": []}``. Never raises."""
    if not valid_person(person_key):
        return {"ok": False, "error": "No person key was supplied, so nothing was asked of ESOI.", "acts": []}
    args = ["next", "--json", "--person", person_key] + (["--focus", focus] if focus else [])
    payload = Esoi(config, runner).json(args)
    problem = check_next(payload)
    if problem:
        return {"ok": False, "error": plain(problem), "acts": []}
    act = payload.get("act")
    return {"ok": True, "acts": [act] if act else [], "contract": CONTRACT_VERSION}


def choices_of(act: Mapping[str, Any]) -> List[Dict[str, Any]]:
    """Every answer the act accepts, as ``{"id", "label", "command", "owner_only"}``: its choices, then ``later``, then any id ESOI lists that carries no record."""
    found: List[Dict[str, Any]] = []
    for item in act.get("choices") or []:
        if isinstance(item, dict) and (item.get("solution_id") or item.get("id")):
            ident = str(item.get("solution_id") or item.get("id"))
            label = item.get("name") or item.get("label") or ident
            found.append({"id": ident, "label": plain(label), "command": item.get("command") if isinstance(item.get("command"), str) else "",
                           "owner_only": bool(item.get("owner_only"))})
    later = act.get("later")
    if isinstance(later, dict) and later.get("id") and not any(c["id"] == later["id"] for c in found):
        found.append({"id": str(later["id"]), "label": plain(later.get("label") or later["id"]), "command": "", "owner_only": False})
    if act.get("kind") == "choose-intent":
        for item in act.get("candidates") or []:
            if isinstance(item, dict) and item.get("id") and not any(c["id"] == str(item["id"]) for c in found):
                found.append({"id": str(item["id"]), "label": plain(item.get("name") or item["id"]), "command": "", "owner_only": False})
    for ident in act.get("choice_ids") or []:
        if str(ident) not in {c["id"] for c in found} and act.get("kind") != "choose-intent":
            found.append({"id": str(ident), "label": plain(str(ident).replace("-", " ")), "command": "", "owner_only": False})
    return found


def to_decision_request(act: Mapping[str, Any]) -> Optional[Dict[str, Any]]:
    """The Quest decision-request payload of an act (``create_decision`` keyword arguments plus ``buttons``), or None for a kind this adapter does not carry.

    One button per ESOI choice and always one "different topic". A button is ``{"label", "act_id", "choice_id"}``: the label is only what the person
    reads; ``answer`` finds the choice by those two ids and rebuilds the command from ESOI's own record."""
    if not act_shape_ok(act) or act.get("kind") not in SUPPORTED_KINDS:
        return None
    act_id = str(act["act_id"])
    buttons = [{"label": c["label"][:120], "act_id": act_id, "choice_id": c["id"]} for c in choices_of(act)]
    buttons.append({"label": "Something else, a different topic", "act_id": act_id, "choice_id": DIFFERENT_TOPIC})
    question = plain(act.get("question") or str(act.get("text") or "").split("\n")[0])[:700] or "ESOI needs a decision from you."
    return {"kind": "choose", "summary": question, "options": [b["label"] for b in buttons], "buttons": buttons,
            "dedupe_key": f"esoi-next:{act_id}", "act_id": act_id, "act_kind": act["kind"]}


def read_answers(path: str) -> Dict[str, Any]:
    try:
        with open(path, encoding="utf-8") as handle:
            data = json.load(handle)
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def write_answers(path: str, data: Mapping[str, Any]) -> None:
    folder = os.path.dirname(os.path.abspath(path))
    os.makedirs(folder, exist_ok=True)
    handle, temporary = tempfile.mkstemp(dir=folder, prefix=".esoi_next_", suffix=".json")
    with os.fdopen(handle, "w", encoding="utf-8") as out:
        json.dump(data, out, indent=1, sort_keys=True)
    os.replace(temporary, path)


def refuse(message: str, **more: Any) -> Dict[str, Any]:
    return {"ok": False, "status": "refused", "message": plain(message), **more}


def rebuild(command: str, person_key: str) -> Dict[str, Any]:
    """The argument list (after ``esoi``) of a command text from ESOI's record, or ``{"error": reason}``. Only ``esoi`` and an allowlisted subcommand pass; a
    placeholder ESOI left for a person to fill, a second command or anything that is not one plain command is refused; ``--person`` and ``--by`` are the
    caller's person key; ``--apply`` appears once."""
    try:
        tokens = shlex.split(command)
    except ValueError:
        return {"error": "that command could not be read as one command"}
    if not tokens or tokens[0] != "esoi":
        return {"error": "only esoi commands are run here"}
    if len(tokens) < 2 or tokens[1] not in ALLOWED_COMMANDS:
        return {"error": f"the esoi subcommand {tokens[1] if len(tokens) > 1 else ''!r} is not one this adapter runs"}
    if any(t in SEPARATORS or t.startswith("(") or "$(" in t or "`" in t for t in tokens):
        return {"error": "that command is more than one plain esoi command"}
    if any(PLACEHOLDER.search(t) for t in tokens[2:]):
        return {"error": "that choice needs words from a person, which a button does not carry"}
    args: List[str] = []
    skip = False
    for index, token in enumerate(tokens[1:], start=1):
        if skip:
            skip = False
        elif token == "--apply":
            continue
        elif token in ("--person", "--by"):
            skip = True
        elif token.startswith(("--person=", "--by=")):
            continue
        else:
            args.append(token)
    sub = args[0]
    if sub in ("reply", "defer") or any(t == "--person" or t.startswith("--person=") for t in tokens[1:]):
        args += ["--person", person_key]
    if any(t == "--by" or t.startswith("--by=") for t in tokens[1:]):
        args += ["--by", person_key]
    if sub not in NO_APPLY_COMMANDS:
        args.append("--apply")
    return {"args": args}


def answer(person_key: str, act_id: str, choice_id: str, config: Optional[EsoiConfig] = None, runner: Optional[Runner] = None) -> Dict[str, Any]:
    """What a button does. ``person_key`` is the authenticated Quest user's key supplied by the Quest layer; it is never read from the act or from request text.

    Looks the act up in ``esoi pending``, finds the choice by id, rebuilds its command from that record and runs it with ``--apply`` once. A second call for the same act
    id returns the first result and runs nothing. Returns ``{"ok", "status", "message", ...}``; never raises."""
    config = config or EsoiConfig.from_env()
    if not valid_person(person_key):
        return refuse("No person key was supplied, so nothing was applied.")
    if choice_id == DIFFERENT_TOPIC:
        return {"ok": True, "status": DIFFERENT_TOPIC, "message": "Understood, that is a different topic. Nothing was changed."}
    if not isinstance(act_id, str) or not act_id or not isinstance(choice_id, str) or not choice_id:
        return refuse("An act id and a choice id are both needed.")
    with LOCK:
        done = read_answers(config.answers_path).get(act_id)
        if isinstance(done, dict):
            if done.get("status") == "running":
                return refuse("That answer is already being applied.", act_id=act_id)
            return {**done, "repeat": True}
        esoi = Esoi(config, runner)
        listed = esoi.json(["pending", "--json", "--person", person_key])
        problem = check_pending(listed)
        if problem:
            return refuse(problem, act_id=act_id)
        entry = next((r for r in listed if r["id"] == act_id and r.get("status") in ("open", "deferred")), None)
        if entry is None:
            return refuse("That question is no longer open, so the answer was not applied. Ask again to see what is open now.", act_id=act_id)
        act = entry["act"]
        picked = next((c for c in choices_of(act) if c["id"] == choice_id), None)
        if picked is None:
            return refuse("That is not one of the choices of this question.", act_id=act_id)
        if act.get("kind") == "choose-intent":
            return {"ok": True, "status": "focus", "focus": choice_id, "act_id": act_id, "message": "Focus chosen. Ask for the next question with this focus."}
        owners = [str(o) for o in act.get("owners") or []]
        if picked["owner_only"] and person_key not in owners:
            return refuse("That choice is the owner's to make" + (f": {', '.join(owners)}." if owners else "."), act_id=act_id)
        plan = ["reply", "--person", person_key, "--act", act_id, "--choice", choice_id, "--apply"]
        close = None
        if picked["command"] and act.get("kind") != "place-intent":
            built = rebuild(picked["command"], person_key)
            if built.get("error"):
                return refuse(built["error"], act_id=act_id)
            plan, close = built["args"], ["reply", "--person", person_key, "--act", act_id, "--choice", choice_id, "--apply"]
        book = read_answers(config.answers_path)
        book[act_id] = {"status": "running", "person": person_key}
        write_answers(config.answers_path, book)
        ran = esoi.run(plan)
        closed = esoi.run(close) if close and ran.returncode == 0 else None
        book = read_answers(config.answers_path)
        if ran.returncode != 0:
            book.pop(act_id, None)
            write_answers(config.answers_path, book)
            return refuse(ran.stderr or ran.stdout or "ESOI did not apply that answer.", act_id=act_id)
        result = {"ok": True, "status": "applied", "act_id": act_id, "choice_id": choice_id, "person": person_key,
                  "message": plain(ran.stdout) or "Applied.", "closed": None if closed is None else closed.returncode == 0}
        book[act_id] = result
        write_answers(config.answers_path, book)
        return result


def classify_free_text(text: str, candidates: Sequence[Mapping[str, str]], classifier: Optional[Classifier] = None) -> Optional[str]:
    """The id of the one candidate (``{"id", "label"}``) the text is about, or None. ``classifier`` is the caller's fast-tier model call (``text, candidates -> id``);
    with none, or an answer that is not a candidate id, the result is None, never a guess."""
    if not classifier or not str(text or "").strip() or not candidates:
        return None
    try:
        picked = classifier(text, candidates)
    except Exception:  # noqa: BLE001 -- an unusable classifier means unsure
        return None
    return picked if picked in {str(c.get("id")) for c in candidates} else None


def route_reply(text: str = "", *, choice_id: str = "", act_id: str = "", focus: str = "", open_acts: Sequence[Mapping[str, Any]] = (),
                focus_candidates: Sequence[Mapping[str, str]] = (), classifier: Optional[Classifier] = None) -> Dict[str, Any]:
    """What a reply is about, in order: an explicit button (``act_id`` and ``choice_id``), an explicit ``focus``, a classification of the free text among the
    open acts' choices and the focus candidates, else one question with two buttons. ``different_topic`` is in every result."""
    other = {"label": "Something else, a different topic", "act_id": act_id, "choice_id": DIFFERENT_TOPIC}
    if choice_id:
        return {"route": "button", "act_id": act_id, "choice_id": choice_id, "different_topic": other}
    if focus:
        return {"route": "focus", "focus": focus, "different_topic": other}
    candidates: List[Dict[str, str]] = []
    for act in open_acts:
        for c in choices_of(act):
            candidates.append({"id": f"{act.get('act_id')}:{c['id']}", "label": c["label"], "kind": "choice"})
    for item in focus_candidates:
        candidates.append({"id": f"focus:{item.get('id')}", "label": str(item.get("name") or item.get("id")), "kind": "focus"})
    picked = classify_free_text(text, candidates, classifier)
    if picked and picked.startswith("focus:"):
        return {"route": "classified-focus", "focus": picked[6:], "different_topic": other}
    if picked:
        picked_act, _, picked_choice = picked.partition(":")
        return {"route": "classified-choice", "act_id": picked_act, "choice_id": picked_choice, "different_topic": other}
    first = open_acts[0] if open_acts else {}
    return {"route": "ask", "question": "Is this an answer to the open question, or something else?",
            "buttons": [{"label": "Answer the open question", "act_id": str(first.get("act_id") or act_id), "choice_id": ANSWER_OPEN_QUESTION}, other],
            "different_topic": other}
