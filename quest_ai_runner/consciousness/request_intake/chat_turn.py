"""One chat turn answered through the hub's request flow, from what the host has for it to the events it streams.

Role: the host edge. It builds what the flow is asked, Quest's operations for the turn and the models of the tiers the deployment gives, and shows the steps
and the reply as chat events. The flow itself is the hub's ``respond_to_request``."""
from __future__ import annotations

import logging
from dataclasses import dataclass, field, replace
from datetime import datetime
from functools import partial
from typing import Any, Callable, Dict, Mapping, Optional, Sequence, Tuple

from hubofhubs.api import (EVENT_DONE, EVENT_RESULT, Asked, Decision, FoundBeside, Limits, Operation, Parts, Reader, Response, RequestRecord, ack_event, kept_line, parts_for_tiers,
                           request_flow_Step, request_flow_STOPPED_BY_PERSON, respond_to_request)

from quest_ai_runner.body.hands.system_operations.cards import finished, last_change_of, take_backs_of, waits_in, with_its_changes
from quest_ai_runner.body.hands.system_operations.local_operations import LocalOperations
from quest_ai_runner.body.hands.system_operations.task_operations import WORKER
from quest_ai_runner.body.hands.system_operations.lean import LeanOperations
from quest_ai_runner.body.hands.system_operations.quest_operations import DOCS_ONLY, Means, QuestOperations, Turn
from quest_ai_runner.consciousness.request_intake.chat_attachments import WithAttachments, looking_with, name_of_item, reading_first
from quest_ai_runner.consciousness.request_intake.chat_events import ChatHost, Emit, close, note_rewrites
from quest_ai_runner.consciousness.request_intake.chat_learning import learn_after
from quest_ai_runner.consciousness.request_intake.chat_specifications import specified_for
from quest_ai_runner.consciousness.request_intake.chat_state import ConversationOperations
from quest_ai_runner.consciousness.request_intake.local_time import person_clock
from quest_ai_runner.intelligence.subconscious.told_before import told_before

#: Somebody looks at the chat until the reply is there: after this many seconds a reply that was written again goes out without another reading.
CHAT_LIMITS = Limits(reads_over_for=20.0, betters_for=10.0)
DID_NOT_CATCH = "I didn't catch that. Could you say it again?"

log = logging.getLogger("quest-ai-runner.chat")


@dataclass(frozen=True)
class Chat:
    """What the host has for one turn. ``person`` is the signed-in person's id and ``conversation`` the earlier turns, oldest first, each with ``by`` and
    ``text``. ``attachments`` are what was sent with this message, each with ``filename``, ``mime_type``, ``data``, ``text`` and ``open_to_all``, and
    ``earlier`` for a file kept from before. ``now`` is
    the moment in the person's time zone, ``place`` where their device says they are (it stays out where others read the reply)."""
    person: str
    words: str
    now: datetime
    conv_id: str = ""
    conversation: Tuple[Mapping[str, Any], ...] = ()
    quest_ids: Tuple[str, ...] = ()
    attachments: Tuple[Mapping[str, Any], ...] = ()
    shared: bool = False
    agreed: str = ""                                             # what the team whose chat this is has written down for everyone in it
    only_talk: bool = False
    voice: str = ""                                              # the representative's instructions
    preferences: Tuple[str, ...] = ()
    liked: str = ""                                              # how they said they want to be answered, checked before each reply goes out
    answers_only: bool = False
    docs_only: bool = False
    plan_feature: str = ""                                       # the host's id of the feature a refused plan lacks
    open_ask: Optional[Mapping[str, Any]] = None
    meta: Mapping[str, Any] = field(default_factory=dict)
    changes_wait: bool = False                                   # "Allow all" is off: a change waits for their yes
    cards: bool = False                                          # the surface shows a waiting change on a card with Run, Edit and Cancel
    work_trace: str = ""                                         # "owner" or "shared": who sees the work trace; empty sends none
    mode: str = ""                                               # "brainstorm" or "normal" where this conversation can switch; empty where it can't
    claim_waiting: Callable[[str], bool] = lambda message_id: True             # takes the card that waits under this message so its change runs once; False when it was taken already
    release_waiting: Callable[[str], None] = lambda message_id: None           # gives the card back when its change did not run
    #: ``run_step`` for a card's record as the person the card is for, set where that is not who the turn runs as (somebody else's AI answers them): a yes in
    #: words, Edit and the names on a card then run as them, never as the turn's own account.
    card_run_step: Optional[Callable[[Mapping[str, Any]], Any]] = None
    private_roots: Tuple[str, ...] = ()                          # folders of the machine a reply never shows
    hand_first: str = ""                                         # a goal that goes to a worker before anything is decided (the terminal's resume)
    local_worker: bool = False                                   # the worker runs on their own computer, so it is offered for any work, files included
    place: str = ""
    folder: str = ""                                             # the folder on their computer that worker runs in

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
    teller: str = "balanced"      # tells which kind of message somebody sent, on what was said alone
    second: str = ""      # reads a reply that weighs their life over once, for what would help them more; the worker's own model when none is named
    sees_pictures: bool = False

    def reading_tiers(self) -> Dict[str, str]:
        """The models that see to what a chat settles: the checking one tells whether there is anything, and the middle one writes it."""
        return {"fast": self.resolve_tier(self.checker), "balanced": self.resolve_tier("balanced")}

#: Characters of a message the documentation is searched for before anything is decided.
GUIDE_WORDS = 400


def asked_of(chat: Chat, about: str = "") -> Asked:
    about = "\n\n".join(part for part in (chat.agreed, about) if part)
    return Asked(chat.words, person=chat.person, subject=chat.subject, about=about, conversation=tuple(with_its_changes(entry, about) for entry in chat.conversation),
                 attachments=tuple({"name": name_of_item(item)} for item in chat.attachments if not item.get("earlier")),
                 now=moment_of(chat), shared=chat.shared, only_talk=chat.only_talk,
                 changes_wait=chat.changes_wait, already_done=done_before_stopping(chat.conversation))


def moment_of(chat: Chat) -> str:
    """When it is for the person, and where they are when that is known and only they read the reply."""
    where = f", near {chat.place}" if chat.place and not chat.shared else ""
    return f"{chat.now.isoformat(timespec='minutes')} ({chat.now:%A}){where}"


def handing_first(parts: Parts, goal: str, words: str, operation: str) -> Parts:
    """``parts`` whose first decision hands ``goal`` to a worker, with no model call, as the person's own command asks."""
    left = [goal]

    def decide(record: Any, operations: Sequence[Operation]) -> Decision:
        if not left:
            return parts.decide(record, operations)
        return Decision((request_flow_Step(operation, {"goal": left.pop()}, words),))

    return replace(parts, decide=decide)


#: What a plan that opens only the documentation gives, and how a reply that rests on it is written: nobody asked for the page, only for what it says about their question.
FROM_THE_GUIDE = ("Their plan gives them one thing in this chat: answers about how Quest works and what it can do for them, from its documentation. Anything else they ask for (writing, planning, "
                  "advice or facts that are not about Quest, work on something of theirs) a subscription opens: call offer_subscription, say so kindly in one sentence, and don't do any of it, not even as a "
                  "start. When they ask whether Quest can help with something, say what in Quest does. Short: the answer in the first sentence, then only what they need to act on it, about 90 words in all, or at most five short steps where they ask how something is done. "
                  "Link the page of the documentation it rests on, and leave out what they did not ask about. Write in the language of their message, whatever language the documentation is in.")


def guide_first(parts: Parts, chat: Chat) -> Parts:
    """``parts`` whose first decision reads the documentation for the person's words, with no model call, where it is the only thing their plan opens: it saves them the wait
    for a model to say so. What they said before is searched with it, since a short message often goes on from there; their new words come first, being what the progress
    line shows. The worker may still ask the guide in words of its own."""
    earlier = next((str(entry.get("text") or "") for entry in reversed(chat.conversation) if entry.get("by") not in ("assistant", "ai")), "")
    left = [" ".join(part for part in (chat.words[:GUIDE_WORDS], earlier[-GUIDE_WORDS:]) if part.strip())]

    def decide(record: Any, operations: Sequence[Operation]) -> Decision:
        if not left or not any(operation.name == "quest_guide" and operation.open for operation in operations):
            return parts.decide(record, operations)
        return Decision((request_flow_Step("quest_guide", {"question": left.pop()}),))

    return replace(parts, decide=decide)


def tokens_of(vendor: Any) -> Mapping[str, int]:
    """The tokens a model caller has counted so far; its own count, so every call through it is in it."""
    return {name: int(getattr(vendor, name, 0) or 0) for name in ("tokens_in", "tokens_out")}


def done_before_stopping(conversation: Sequence[Mapping[str, Any]]) -> Tuple[Tuple[str, Mapping[str, Any]], ...]:
    """The changes the newest reply's request had made when it stopped before it was finished: going on with it does not make them again."""
    newest = next((entry for entry in reversed(conversation) if entry.get("by") == "assistant"), None)
    record = (newest or {}).get("record")
    if not (isinstance(record, Mapping) and record.get("unfinished")):
        return ()
    return tuple((str(step.get("call")), dict(step.get("arguments") or {})) for step in record.get("steps") or ())


def turn_of(chat: Chat) -> Turn:
    return Turn(message=chat.words, conv_id=chat.conv_id, open_ask=chat.open_ask, meta=chat.meta, answers_only=chat.answers_only,
                docs_only=chat.docs_only, shared=chat.shared, persona=chat.voice, cards=chat.cards, take_backs=frozenset() if chat.card_run_step else take_backs_of(chat.conversation), waits=waits_in(chat.conversation))


def specified_of(chat: Chat, means: Means, models: Models, quest: Any, told: Callable[[str, str], None]) -> Any:
    """What is specified for the quest this chat is on, None where others read along or the plan opens no records."""
    if not chat.subject or chat.shared or chat.docs_only or means.client_factory is None:
        return None
    here = next((known for known in quest.quests() or () if known.quest_id == chat.subject), None)
    return specified_for(chat.subject, means.client_factory(), models.vendor, models.reading_tiers(), getattr(here, "name", ""), getattr(here, "outcome", ""), reads_only=chat.answers_only,
                         hold=means.hold, told=told)


def drawn(chat: Chat, means: Means, quest: QuestOperations) -> Dict[str, Any]:
    """What this turn's changes add to its result. A card that can't be drawn never costs the person their reply; only where a change waits on that card does the failure stand,
    since the reply would point to a card that is not there."""
    try:
        return dict(finished(chat, means, quest))
    except Exception:      # noqa: BLE001  the changes are made, and the reply says them
        if quest.waiting:
            raise
        log.exception("the card of what was changed could not be drawn")
        return {}


def answer_chat(chat: Chat, means: Means, models: Models, emit: Emit, *, cancelled: Callable[[], bool] = lambda: False,
                drain: Callable[[], Sequence[str]] = lambda: (), limits: Limits = CHAT_LIMITS, pathways: Any = None) -> Response:
    """Answer one chat turn, emitting its events as they happen. A model call that fails is reported as a failed turn and raised, never saved as a reply."""
    whole_life = not (chat.shared or chat.docs_only)
    host = ChatHost(emit, chat.person, cancelled, drain, chat.work_trace, chat.shared, whole_life)
    if not chat.words.strip() and not chat.attachments:
        host.send(EVENT_RESULT, text=DID_NOT_CATCH, result_kind="answer")
        host.send(EVENT_DONE, result_kind="answer")
        return Response(DID_NOT_CATCH, RequestRecord(asked_of(chat)))
    emit(ack_event().to_dict())
    quest = LeanOperations(QuestOperations(means, replace(turn_of(chat), cancelled=cancelled)), done_before_stopping(chat.conversation), last_change_of(chat.conversation))
    system = state = ConversationOperations(LocalOperations(quest, chat.folder) if chat.local_worker else quest, chat, means, emit)
    parts = parts_for_tiers(models.vendor, models.resolve_tier, Reader(voice=chat.voice, preferences=(*chat.preferences, *([FROM_THE_GUIDE] if chat.docs_only else [])), liked=chat.liked, private_roots=chat.private_roots, whole_life=whole_life, waits=limits.reads_over_for != float("inf")), models.worker, models.checker, models.teller, models.second)
    if chat.docs_only and chat.words.strip():
        parts = guide_first(parts, chat)
    if chat.attachments:
        look = looking_with(models.vendor, models.resolve_tier(models.worker)) if models.sees_pictures else None
        system = WithAttachments(system, chat.attachments, look, DOCS_ONLY if chat.docs_only else "")
        parts = reading_first(parts, chat.attachments, limits.steps_at_once)
    if chat.hand_first:
        parts = handing_first(parts, chat.hand_first, chat.words, WORKER if chat.local_worker else "work_through_records")
    used = tokens_of(models.vendor)
    try:
        with person_clock(chat.now):
            parts.expects(asked_of(chat))      # what hangs on their words alone begins while their days are read
            wrote = FoundBeside(partial(quest.written_before, partial(told_before, chat.words, provider=models.vendor, model=models.resolve_tier(models.checker))))
            around = quest.about(chat.subject, chat.person)
            asked, put_up = asked_of(chat, "\n\n".join(part for part in (around, wrote()) if part)), []      # a few records are there at once; many are read while the work goes on
            response = respond_to_request(asked, system, parts, limits, host, specified_of(chat, means, models, quest, lambda reference, words: put_up.append((reference, words))), wrote)
    except Exception as error:
        host.send("turn_health", data={"failed": True, "failures": {"request": type(error).__name__}})
        raise
    finally:
        spent = {name: after - used[name] for name, after in tokens_of(models.vendor).items()}
        if any(spent.values()):
            host.send("tokens", data={**spent, "total": spent["tokens_in"] + spent["tokens_out"], "final": True})
    note_rewrites(response.record)
    with person_clock(chat.now):      # its days are named as they are for the person
        records = drawn(chat, means, quest)
    if quest.worked_on:      # what the conversation is about now: the quest worked on last comes first
        records["quest_ids"] = list(dict.fromkeys(reversed(quest.worked_on)))
    if state.target:
        records["practiced_target"] = state.target
    if response.stopped and records.get("practiced_record"):      # kept with the reply, so going on with it starts from what was done
        records["practiced_record"] = {**records["practiced_record"], "unfinished": chat.words}
    if response.stopped == request_flow_STOPPED_BY_PERSON:
        done = " ".join(r.said for r in response.record.receipts if r.effect != "reads" and r.said)
        if done:      # a stopped turn that changed something says so and keeps the record of it; one that changed nothing only ends
            response = replace(response, text=f"Stopped. {done}")
    close(response, host, chat.plan_feature, records, tuple(put_up) if response.offered else ())
    if response.kept and response.text:      # the reply as they read it, for whoever keeps or shows it from here
        response = replace(response, text=f"{response.text}\n\n{kept_line(response.kept)}")
    learn_after(chat, response.record, response.text, means.assembler, pathways)
    return response
