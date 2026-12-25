"""One chat turn answered through the hub's request flow, from what the host has for it to the events it streams.

Role: the host edge. It builds what the flow is asked, Quest's operations for the turn and the models of the tiers the deployment gives, and shows the steps
and the reply as chat events. The flow itself is the hub's ``respond_to_request``. It is chosen instead of the orchestrator by one setting, off by default."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Callable, Mapping, Optional, Sequence, Tuple

from hubofhubs.api import (EVENT_DONE, EVENT_RESULT, Asked, Limits, Reader, Response, RequestRecord, ack_event, parts_for_tiers,
                           respond_to_request)

from quest_ai_runner.body.configuration.runtime_settings import process_environment
from quest_ai_runner.body.hands.system_operations.cards import finished, take_backs_of, with_its_changes
from quest_ai_runner.body.hands.system_operations.quest_operations import DOCS_ONLY, Means, QuestOperations, Turn
from quest_ai_runner.consciousness.request_intake.chat_attachments import WithAttachments, looking_with, name_of_item, reading_first
from quest_ai_runner.consciousness.request_intake.chat_events import ChatHost, Emit, close

#: The one setting that chooses this flow for chat turns. Off unless it is "1".
SETTING = "QAR_ONE_REQUEST_FLOW"
DID_NOT_CATCH = "I didn't catch that. Could you say it again?"


def one_request_flow_selected(environ: Optional[Mapping[str, str]] = None) -> bool:
    """Whether this deployment answers chat turns through the hub's request flow."""
    return str((process_environment() if environ is None else environ).get(SETTING) or "").strip() == "1"


@dataclass(frozen=True)
class Chat:
    """What the host has for one turn. ``person`` is the signed-in person's id and ``conversation`` the earlier turns, oldest first, each with ``by`` and
    ``text``. ``attachments`` are what was sent with this message, each with ``filename``, ``mime_type``, ``data``, ``text`` and ``open_to_all``. ``now`` is
    the moment in the person's time zone."""
    person: str
    words: str
    now: datetime
    conv_id: str = ""
    conversation: Tuple[Mapping[str, Any], ...] = ()
    quest_ids: Tuple[str, ...] = ()
    attachments: Tuple[Mapping[str, Any], ...] = ()
    shared: bool = False
    only_talk: bool = False
    voice: str = ""                                              # the representative's instructions
    preferences: Tuple[str, ...] = ()
    answers_only: bool = False
    docs_only: bool = False
    plan_feature: str = ""                                       # the host's id of the feature a refused plan lacks
    open_ask: Optional[Mapping[str, Any]] = None
    meta: Mapping[str, Any] = field(default_factory=dict)
    changes_wait: bool = False                                   # "Allow all" is off: a change waits for their yes
    cards: bool = False                                          # the surface shows a waiting change on a card with Run, Edit and Cancel
    work_trace: str = ""                                         # "owner" or "shared": who sees the work trace; empty sends none

    @property
    def subject(self) -> str:
        """The quest the chat is on. With several attached, none is guessed."""
        return self.quest_ids[0] if len(self.quest_ids) == 1 else ""


@dataclass(frozen=True)
class Models:
    """The deployment's model caller (with ``tool_turn`` and ``answer``), the model of each tier, and whether it takes pictures."""
    vendor: Any
    resolve_tier: Callable[[str], str]
    worker: str = "fast"
    checker: str = "fast"
    sees_pictures: bool = False


def asked_of(chat: Chat) -> Asked:
    return Asked(chat.words, person=chat.person, subject=chat.subject, conversation=tuple(map(with_its_changes, chat.conversation)),
                 attachments=tuple({"name": name_of_item(item)} for item in chat.attachments),
                 now=f"{chat.now.isoformat(timespec='minutes')} ({chat.now:%A})", shared=chat.shared, only_talk=chat.only_talk,
                 changes_wait=chat.changes_wait)


def tokens_of(vendor: Any) -> Mapping[str, int]:
    """The tokens a model caller has counted so far; its own count, so every call through it is in it."""
    return {name: int(getattr(vendor, name, 0) or 0) for name in ("tokens_in", "tokens_out")}


def turn_of(chat: Chat) -> Turn:
    return Turn(message=chat.words, conv_id=chat.conv_id, open_ask=chat.open_ask, meta=chat.meta, answers_only=chat.answers_only,
                docs_only=chat.docs_only, shared=chat.shared, persona=chat.voice, cards=chat.cards, take_backs=take_backs_of(chat.conversation))


def answer_chat(chat: Chat, means: Means, models: Models, emit: Emit, *, cancelled: Callable[[], bool] = lambda: False,
                drain: Callable[[], Sequence[str]] = lambda: (), limits: Limits = Limits()) -> Response:
    """Answer one chat turn, emitting its events as they happen. A model call that fails is reported as a failed turn and raised, never saved as a reply."""
    host = ChatHost(emit, chat.person, cancelled, drain, chat.work_trace)
    if not chat.words.strip() and not chat.attachments:
        host.send(EVENT_RESULT, text=DID_NOT_CATCH, result_kind="answer")
        host.send(EVENT_DONE, result_kind="answer")
        return Response(DID_NOT_CATCH, RequestRecord(asked_of(chat)))
    emit(ack_event().to_dict())
    system = QuestOperations(means, turn_of(chat))
    parts = parts_for_tiers(models.vendor, models.resolve_tier, Reader(voice=chat.voice, preferences=chat.preferences), models.worker, models.checker)
    if chat.attachments:
        look = looking_with(models.vendor, models.resolve_tier(models.worker)) if models.sees_pictures else None
        system = WithAttachments(system, chat.attachments, look, DOCS_ONLY if chat.docs_only else "")
        parts = reading_first(parts, len(chat.attachments), limits.steps_at_once)
    used = tokens_of(models.vendor)
    try:
        response = respond_to_request(asked_of(chat), system, parts, limits, host)
    except Exception as error:
        host.send("turn_health", data={"failed": True, "failures": {"request": type(error).__name__}})
        raise
    finally:
        spent = {name: after - used[name] for name, after in tokens_of(models.vendor).items()}
        if any(spent.values()):
            host.send("tokens", data={**spent, "total": spent["tokens_in"] + spent["tokens_out"], "final": True})
    close(response, host, chat.plan_feature, finished(chat, means, getattr(system, "system", system)))
    return response
