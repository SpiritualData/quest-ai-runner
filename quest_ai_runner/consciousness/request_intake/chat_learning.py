"""What is learned from a turn once its reply is out: the cards it drew on and the steps that requests like it need.

Role: it hands the finished record to the learning the chat already had (the context assembler's write-back and the pathway log), on a thread of its own, so the
reply never waits and a failure never reaches it. It decides nothing about what is learned."""
from __future__ import annotations

import logging
import threading
from typing import Any, Mapping, Optional

from hubofhubs.api import RequestRecord

log = logging.getLogger("quest_ai_runner.request_intake")
DONE_STATES = ("done", "already_so", "handed_on")


def steps_of(record: RequestRecord) -> list:  # standards-waive: logic-in-its-layer shapes a step as Quest keeps its pathway log
    """The calls that worked, as the pathway log keeps a step."""
    return [{"kind": "read" if r.effect == "reads" else "tool", "name": r.operation, "args": dict(r.inputs)}
            for r in record.receipts if r.state in DONE_STATES and r.operation]


def learn(chat: Any, record: RequestRecord, reply: str, assembler: Any, pathways: Any) -> None:
    steps = steps_of(record)
    try:
        if assembler is not None:
            assembler.record(chat.words, {"kind": "answer", "response": reply, "steps": len(steps), "files": [], "user_id": chat.person,
                                          "quest_id": chat.subject or None, **dict(chat.meta)})
    except Exception:      # noqa: BLE001  learning never breaks a turn
        log.warning("the turn was not learned by the cards", exc_info=True)
    try:
        if pathways is not None and steps:
            from hubofhubs.api import entry_for
            pathways.record(chat.person, entry_for(chat.words, steps, True, []))
    except Exception:      # noqa: BLE001
        log.warning("the turn's steps were not recorded", exc_info=True)


def learn_after(chat: Any, record: RequestRecord, reply: str, assembler: Any, pathways: Any) -> Optional[threading.Thread]:
    """Start the learning behind the reply. A chat others read is not learned from, and neither is a turn with nothing to learn with."""
    if chat.shared or chat.docs_only or (assembler is None and pathways is None):
        return None
    thread = threading.Thread(target=learn, args=(chat, record, reply, assembler, pathways), name="learn-from-turn")
    thread.start()
    return thread
