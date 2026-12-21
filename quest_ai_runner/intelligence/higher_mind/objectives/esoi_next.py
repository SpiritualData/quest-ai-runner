"""``esoi next`` as Quest decision requests: the Quest side of a loop whose generic part lives in the hub of hubs (``hubofhubs``, solution Carry an ask to a person and the answer back).

The hub holds everything generic: fetching the open acts of ``esoi next``, the pinned contract check, the neutral ask with id-only buttons, answering once from ESOI's own record under an
allowlist, the answers store and reply routing. This module keeps only what is Quest's own:

* ``queue_from_env`` reads the ``QAR_ESOI_*`` variables into the hub's ``EsoiQueue`` (QAR is the consumer that reads the environment; the hub never does).
* ``pending_of`` states each ask as a pending input (what is known of it) and ``choose_who_answers`` puts it through the hub's Choose who answers a pending input (``quest_ai_runner.run``),
  with the person's standing answers of the ask's quest scope (``consciousness.ask_declarations.declarations.py``). Only what a person alone holds is asked as an open question; an AI default is
  confirmed in one tap, or quietly by the person's AI representative when it is reversible, free and internal; what is known is answered by the representative and noted; alternatives
  become buttons. The hub failing or giving a shape nobody knows never blocks: the ask goes to the person as it did before.
* ``to_decision_request`` maps a neutral ask to the Quest decision-request payload (``create_decision`` keyword arguments plus ``buttons``), with the default and when it applies in the text.
* ``raise_decisions`` offers a person's asks through the hub, settles each by the above and raises what is left; the person key is the authenticated Quest user's, never request text.
* ``answer`` and ``route_reply`` call the hub's queue; ``decide-later`` is answered here (it leaves the ask open).
"""
from __future__ import annotations

import json
import os
import shlex
from datetime import datetime, timedelta, timezone
from typing import Any, Callable, Dict, List, Mapping, Optional, Sequence

from hubofhubs.api import Classifier, EsoiQueue

from quest_ai_runner.consciousness.ask_declarations.declarations import AnswersFromAskedActs, RoutesFromOpenAsks, note_scope, read_scopes, scopes_path_for
from quest_ai_runner.consciousness.ask_declarations.interface import AnswersDeclaring, RoutesDeclaring

DIFFERENT_TOPIC = "different-topic"
DECIDE_LATER = "decide-later"
SILENCE_DAYS = 3      # the three-day rule: an ask nobody answers in three days is decided by the person's AI representative with the stated default
KIND_OF_ACT = {"place-intent": "choice", "choose-intent": "choice", "owners-disagree": "policy", "waiting-for-person": "reflection", "recover": "choice"}      # from the act's own kind
KINDS = frozenset({"money", "credential", "verdict", "reflection", "policy", "choice", "approval", "fact", "setting"})
FACT_FLAGS = ("on_record", "derivable", "declared_default", "person_supplied", "reversible", "free", "internal")
WAYS = frozenset({"only-a-person", "confirm-default", "never-ask", "offer-buttons"})


def queue_from_env(env: Optional[Mapping[str, str]] = None, classifier: Optional[Classifier] = None) -> EsoiQueue:
    """The hub's ESOI queue configured from ``QAR_ESOI_COMMAND``, ``QAR_ESOI_PYTHONPATH``, ``QAR_ESOI_CONFIG`` and ``QAR_ESOI_ANSWERS_PATH`` (default beside ``QAR_STATE_PATH``).
    ``classifier`` is the caller's fast-tier model call for free-text replies."""
    source = env if env is not None else os.environ
    state = source.get("QAR_STATE_PATH") or "qar_state.json"
    return EsoiQueue(command=tuple(shlex.split(source.get("QAR_ESOI_COMMAND") or "python3 -m esoi")), pythonpath=source.get("QAR_ESOI_PYTHONPATH") or "",
                     folder=source.get("QAR_ESOI_CONFIG") or "",
                     answers_path=source.get("QAR_ESOI_ANSWERS_PATH") or os.path.join(os.path.dirname(os.path.abspath(state)), "esoi_next_answers.json"), classifier=classifier)


def to_decision_request(ask: Mapping[str, Any], chosen: Optional[Mapping[str, Any]] = None, default_choice: str = "", due: str = "") -> Dict[str, Any]:
    """The Quest decision-request payload of a neutral ask. A button is ``{"label", "act_id", "choice_id"}`` (Quest's field name for the ask id); it carries no command.
    ``chosen`` is the hub's answer from Choose who answers a pending input: its way shapes the buttons. ``default_choice`` (one of the ask's choice ids) is stated in the text with
    ``due``, the date the three-day rule lets the person's AI representative apply it; a decide-later button and a different-topic button come last."""
    way = str((chosen or {}).get("way") or "")
    base = [b for b in ask["buttons"] if b["choice_id"] != DIFFERENT_TOPIC]
    labels = {b["choice_id"]: b["label"] for b in base}
    default_label = labels.get(default_choice, "")
    buttons: List[Dict[str, Any]] = []
    for b in base:
        label = b["label"]
        if default_label and b["choice_id"] == default_choice:
            label = ("Yes, " + label) if way == "confirm-default" else (label + " (default)")
        buttons.append({"label": label, "act_id": ask["id"], "choice_id": b["choice_id"]})
    if default_label and way == "offer-buttons":
        buttons.append({"label": "Pass, let " + default_label + " stand", "act_id": ask["id"], "choice_id": default_choice})
    if not any(b.get("later") for b in base):
        buttons.append({"label": "Decide later", "act_id": ask["id"], "choice_id": DECIDE_LATER})
    buttons.append({"label": "Something else, a different topic", "act_id": ask["id"], "choice_id": DIFFERENT_TOPIC})
    summary = ask["text"]
    if default_label:
        summary += f" Default: {default_label}." + (f" If nobody answers by {due}, your AI representative applies it (the three-day rule)." if due else "")
    return {"kind": "choose", "summary": summary, "options": [b["label"] for b in buttons], "buttons": buttons,
            "dedupe_key": f"esoi-next:{ask['id']}", "act_id": ask["id"], "act_kind": ask["kind"], "way": way}


def pending_of(ask: Mapping[str, Any], stated: Optional[Mapping[str, Any]] = None, can_answer: bool = True) -> Dict[str, Any]:
    """What is known of an ask as a pending input, for the hub: its ``name`` (the ask id, so an answered ask is a standing answer), a ``kind`` from the act's own kind, the number of
    ``candidates`` (its real choices), ``can_answer`` (from who it is assigned to), and the facts the caller stated (only the keys the hub reads; a ``default_choice`` that is not
    one of the choices is dropped, and so is the default)."""
    real = [b["choice_id"] for b in ask["buttons"] if b["choice_id"] != DIFFERENT_TOPIC and not b.get("later")]
    pending: Dict[str, Any] = {"name": ask["id"], "kind": KIND_OF_ACT.get(ask["kind"], "choice"), "candidates": len(real), "can_answer": bool(can_answer)}
    given = dict(stated or {})
    if given.get("kind") in KINDS:
        pending["kind"] = given["kind"]
    for key in FACT_FLAGS:
        if key in given:
            pending[key] = bool(given[key])
    default = str(given.get("default_choice") or "")
    pending["default"] = default in real
    if pending["default"]:
        pending["default_choice"] = default
    return pending


def choose_who_answers(person_key: str, pending: Mapping[str, Any], standing: Sequence[str] = (), chooser: Optional[Callable[..., Any]] = None) -> Dict[str, Any]:
    """The hub's Choose who answers a pending input, through ``quest_ai_runner.run``. Never raises and never blocks: when the hub fails or answers in a shape nobody knows,
    the person is asked an open question, as before."""
    try:
        if chooser is None:
            from quest_ai_runner import run as chooser
        sent = {k: v for k, v in pending.items() if k != "default_choice"}
        got = chooser("choose-who-answers-a-pending-input", {"pending": sent, "person": person_key, "context": {"standing": list(standing)}})
        if isinstance(got, Mapping) and got.get("way") in WAYS and got.get("answerer") in ("human", "ai-representative"):
            return dict(got)
    except Exception:      # a hub that cannot decide must never stop an ask reaching the person
        pass
    return {"way": "only-a-person", "answerer": "human", "ask": True, "mode": "open-question", "buttons": 0, "reason": "the hub could not decide, so the person is asked", "default": False}


def facts_from_model(ask_model: Callable[[str], str]) -> Callable[[Mapping[str, Any]], Dict[str, Any]]:
    """A facts stater for ``raise_decisions`` from a model call (``prompt -> text``, the caller's fast tier): it states, as JSON, what is true of the ask. A failure or a reply that is not
    JSON states nothing, which the hub reads as no default and no known answer."""
    def state(ask: Mapping[str, Any]) -> Dict[str, Any]:
        choices = "; ".join(f"{b['choice_id']} = {b['label']}" for b in ask["buttons"] if b["choice_id"] != DIFFERENT_TOPIC)
        prompt = ("State what is true of this pending question as one JSON object with only these keys: kind (money, credential, verdict, reflection, policy, choice, approval, fact or setting; "
                  "money, credential, verdict, reflection and policy are what only the person holds), default_choice (the id of the choice the record or the AI's own reading gives, else empty), "
                  "on_record (answer already on record), derivable (the AI can read it itself), declared_default, person_supplied (false when nobody asks an end user), "
                  "reversible, free, internal (touches nothing the person owns or sees).\n"
                  f"Question: {ask['text']}\nChoices: {choices}")
        try:
            text = str(ask_model(prompt) or "")
            start, end = text.find("{"), text.rfind("}")
            data = json.loads(text[start:end + 1]) if 0 <= start < end else {}
            return data if isinstance(data, dict) else {}
        except Exception:
            return {}
    return state


def standing_names(person_key: str, quest_id: Optional[str], queue: Any, declaring: Optional[AnswersDeclaring] = None) -> List[str]:
    """The inputs the person already settled that stand in this quest scope (declare-what-people-answer-and-correct)."""
    store = getattr(queue, "answers", None)
    path = scopes_path_for(getattr(store, "path", ""))
    book = read_scopes(path) if path else {}
    held = (declaring or AnswersFromAskedActs()).corrections(person_key, store.read() if store is not None else {}, book, quest_id or "")
    return list(held["standing"])


def raise_decisions(client: Any, person_key: str, assignee_user_id: str, queue: Optional[EsoiQueue] = None, focus: str = "", quest_id: Optional[str] = None, *,
                    facts: Optional[Callable[[Mapping[str, Any]], Mapping[str, Any]]] = None, system_accounts: Sequence[str] = (), standing: Sequence[str] = (),
                    chooser: Optional[Callable[..., Any]] = None, now: Optional[datetime] = None, routing: Optional[RoutesDeclaring] = None) -> Dict[str, Any]:
    """Offer the person's open asks through the hub, decide for each who answers it (the hub's Choose who answers a pending input) and raise what a person has to answer as a Quest
    decision (``client.create_decision``). ``{"ok", "raised": [ids], "settled": [{id, choice_id, by, reason}], "ways": {id: way}, "error"}``; the hub's refusal text is passed on.
    ``facts`` states what is true of an ask (see ``facts_from_model``); ``system_accounts`` are assignees nobody answers for; ``standing`` adds names the representative holds.
    An ask the representative could settle but has no choice to apply (or whose application failed) is raised to the person, never dropped."""
    queue = queue or queue_from_env()
    offered = queue.offer(person_key, focus)
    if not offered["ok"]:
        return {"ok": False, "raised": [], "settled": [], "ways": {}, "error": offered["error"]}
    moment = now or datetime.now(timezone.utc)
    due = (moment + timedelta(days=SILENCE_DAYS)).date().isoformat()
    held = list(dict.fromkeys(list(standing) + standing_names(person_key, quest_id, queue)))
    where = (routing or RoutesFromOpenAsks()).routes(person_key, ["decisions"], None, [{"id": a["id"], "assignee": assignee_user_id, "quest_id": quest_id or ""} for a in offered["asks"]], system_accounts, held)
    answerable = {d["id"]: d["can_answer"] for d in where["decisions_waiting"]}
    path = scopes_path_for(getattr(getattr(queue, "answers", None), "path", ""))
    raised: List[str] = []
    settled: List[Dict[str, Any]] = []
    ways: Dict[str, str] = {}
    for ask in offered["asks"]:
        try:
            stated = facts(ask) if facts else {}
        except Exception:
            stated = {}
        pending = pending_of(ask, stated, answerable.get(ask["id"], True))
        chosen = choose_who_answers(person_key, pending, held, chooser)
        ways[ask["id"]] = chosen["way"]
        default_choice = str(pending.get("default_choice") or "")
        if chosen["answerer"] == "ai-representative" and default_choice:
            applied = queue.answer(person_key, ask["id"], default_choice)
            if applied.get("ok"):
                settled.append({"id": ask["id"], "choice_id": default_choice, "by": "ai-representative", "reason": chosen["reason"]})
                continue
        shown = default_choice if chosen["way"] in ("confirm-default", "offer-buttons") or chosen["answerer"] == "ai-representative" else ""
        request = to_decision_request(ask, chosen, shown, due if shown else "")
        extra = {"deadline": moment + timedelta(days=SILENCE_DAYS)} if shown else {}
        client.create_decision(request["summary"], kind=request["kind"], options=request["options"], dedupe_key=request["dedupe_key"], assignee_user_id=assignee_user_id, quest_id=quest_id, **extra)
        note_scope(path, ask["id"], quest_id or "", moment.isoformat())
        raised.append(ask["id"])
    return {"ok": True, "raised": raised, "settled": settled, "ways": ways, "error": ""}


def answer(person_key: str, act_id: str, choice_id: str, queue: Optional[EsoiQueue] = None) -> Dict[str, Any]:
    """What a Quest decision button does: the hub's answer, for the authenticated user's ``person_key``. Decide later leaves the ask open (the three-day rule decides if nobody does)."""
    if choice_id == DECIDE_LATER:
        return {"ok": True, "status": "later", "ask_id": act_id, "message": "Understood, this stays open. Nothing was changed."}
    return dict((queue or queue_from_env()).answer(person_key, act_id, choice_id))


def route_reply(text: str = "", *, queue: Optional[EsoiQueue] = None, act_id: str = "", **more: Any) -> Dict[str, Any]:
    """What a reply is about, by the hub's routing (``more``: ``choice_id``, ``focus``, ``open_asks``, ``focus_candidates``)."""
    return dict((queue or queue_from_env()).route(text, ask_id=act_id, **more))
