"""``esoi next`` as Quest decision requests: the Quest side of a loop whose generic part lives in the hub of hubs (``hubofhubs``, solution Carry an ask to a person and the answer back).

The hub holds everything generic: fetching the open acts of ``esoi next``, the pinned contract check, the neutral ask with id-only buttons, answering once from ESOI's own record under an
allowlist, the answers store and reply routing. This module keeps only what is Quest's own:

* ``queue_from_env`` reads the ``QAR_ESOI_*`` variables into the hub's ``EsoiQueue`` (QAR is the consumer that reads the environment; the hub never does).
* ``to_decision_request`` maps a neutral ask to the Quest decision-request payload (``create_decision`` keyword arguments plus ``buttons``).
* ``raise_decisions`` offers a person's asks through the hub and raises each as a Quest decision; the person key is the authenticated Quest user's, never request text.
* ``answer`` and ``route_reply`` call the hub's queue and nothing else.
"""
from __future__ import annotations

import os
import shlex
from typing import Any, Dict, List, Mapping, Optional

from hubofhubs.api import Classifier, EsoiQueue

DIFFERENT_TOPIC = "different-topic"


def queue_from_env(env: Optional[Mapping[str, str]] = None, classifier: Optional[Classifier] = None) -> EsoiQueue:
    """The hub's ESOI queue configured from ``QAR_ESOI_COMMAND``, ``QAR_ESOI_PYTHONPATH``, ``QAR_ESOI_CONFIG`` and ``QAR_ESOI_ANSWERS_PATH`` (default beside ``QAR_STATE_PATH``).
    ``classifier`` is the caller's fast-tier model call for free-text replies."""
    source = env if env is not None else os.environ
    state = source.get("QAR_STATE_PATH") or "qar_state.json"
    return EsoiQueue(command=tuple(shlex.split(source.get("QAR_ESOI_COMMAND") or "python3 -m esoi")), pythonpath=source.get("QAR_ESOI_PYTHONPATH") or "",
                     folder=source.get("QAR_ESOI_CONFIG") or "",
                     answers_path=source.get("QAR_ESOI_ANSWERS_PATH") or os.path.join(os.path.dirname(os.path.abspath(state)), "esoi_next_answers.json"), classifier=classifier)


def to_decision_request(ask: Mapping[str, Any]) -> Dict[str, Any]:
    """The Quest decision-request payload of a neutral ask. A button is ``{"label", "act_id", "choice_id"}`` (Quest's field name for the ask id); it carries no command."""
    buttons = [{"label": b["label"], "act_id": ask["id"], "choice_id": b["choice_id"]} for b in ask["buttons"]]
    return {"kind": "choose", "summary": ask["text"], "options": [b["label"] for b in buttons], "buttons": buttons,
            "dedupe_key": f"esoi-next:{ask['id']}", "act_id": ask["id"], "act_kind": ask["kind"]}


def raise_decisions(client: Any, person_key: str, assignee_user_id: str, queue: Optional[EsoiQueue] = None, focus: str = "", quest_id: Optional[str] = None) -> Dict[str, Any]:
    """Offer the person's open asks through the hub and raise each as a Quest decision (``client.create_decision``). ``{"ok", "raised": [ids], "error"}``; the hub's refusal text is passed on."""
    offered = (queue or queue_from_env()).offer(person_key, focus)
    if not offered["ok"]:
        return {"ok": False, "raised": [], "error": offered["error"]}
    raised: List[str] = []
    for ask in offered["asks"]:
        request = to_decision_request(ask)
        client.create_decision(request["summary"], kind=request["kind"], options=request["options"], dedupe_key=request["dedupe_key"], assignee_user_id=assignee_user_id, quest_id=quest_id)
        raised.append(ask["id"])
    return {"ok": True, "raised": raised, "error": ""}


def answer(person_key: str, act_id: str, choice_id: str, queue: Optional[EsoiQueue] = None) -> Dict[str, Any]:
    """What a Quest decision button does: the hub's answer, for the authenticated user's ``person_key``."""
    return dict((queue or queue_from_env()).answer(person_key, act_id, choice_id))


def route_reply(text: str = "", *, queue: Optional[EsoiQueue] = None, act_id: str = "", **more: Any) -> Dict[str, Any]:
    """What a reply is about, by the hub's routing (``more``: ``choice_id``, ``focus``, ``open_asks``, ``focus_candidates``)."""
    return dict((queue or queue_from_env()).route(text, ask_id=act_id, **more))
