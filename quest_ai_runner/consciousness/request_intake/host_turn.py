"""A terminal's or a channel's turn on the hub's request flow: what the screen hands over, the events it draws and how the turn ended.

Role: the host edge. ``FlowBrain`` stands where the orchestrator stood for a lane: it runs ``answer_chat``, the same entry the app's chat uses, on a thread of
its own and yields its events as they happen, then one ``TurnEnd``. What is asked, decided, done and said is the flow's."""
from __future__ import annotations

import contextvars
import queue
import threading
import time
from dataclasses import dataclass, field, replace
from datetime import datetime
from typing import Any, Callable, Dict, Iterator, List, Mapping, Optional, Sequence, Tuple

from hubofhubs.api import EVENT_DECISION, EVENT_EXEC, EVENT_EXPLANATION, EVENT_INTENT, EVENT_READ, EVENT_RESULT, EVENT_STATUS, Limits

from quest_ai_runner.body.configuration.runtime_settings import core_settings
from quest_ai_runner.consciousness.request_intake import kept_run
from quest_ai_runner.consciousness.request_intake.chat_events import stands_beside
from quest_ai_runner.consciousness.request_intake.chat_state import BRAINSTORM, NORMAL
from quest_ai_runner.consciousness.request_intake.chat_turn import CHAT_LIMITS, Chat, answer_chat
from quest_ai_runner.consciousness.request_intake.host_asks import ASKED_HERE, PendingAsks, run_approved
from quest_ai_runner.consciousness.request_intake.host_means import Wired, means_and_models, wire_turns
from quest_ai_runner.consciousness.request_intake.host_worker import WatchedWorker
from quest_ai_runner.consciousness.request_intake.host_working import Heard, Work, working
from quest_ai_runner.consciousness.request_intake.inbox import InMemoryInbox
from quest_ai_runner.consciousness.request_intake.resume_request import is_resume_request
from quest_ai_runner.intelligence.higher_mind.objectives.quest_judge import judge_quest_for_turn

#: Exchanges of the conversation a turn is given.
RECENT_EXCHANGES = 6
#: A turn whose worker may run long is not held to a chat turn's seconds: its worker ends by its own rules, and the person can stop it at any time.
WORK_LIMITS = Limits(seconds=6 * 3600.0)
#: Seconds a screen waits for a stopped turn to end.
CLOSE_WAIT_SECONDS = 60.0


@dataclass(frozen=True)
class HostTurn:
    """What a screen or channel has for one turn. ``quest_ids`` are the quests the person chose, never a guessed one; ``meta`` is what grounds card search."""
    words: str
    conv_id: str = ""
    conversation: Tuple[Mapping[str, Any], ...] = ()
    quest_ids: Tuple[str, ...] = ()
    voice: str = ""
    meta: Mapping[str, Any] = field(default_factory=dict)
    attachments: Tuple[Mapping[str, Any], ...] = ()
    model: str = ""                                       # the tier or model the person picked
    drain: Optional[Callable[[], Sequence[str]]] = None   # what they typed since it was last asked
    cancelled: Callable[[], bool] = lambda: False
    run_control: Any = None                               # the screen's channel to a live worker
    resume_session_id: str = ""
    deep_goal: str = ""                                   # go straight to a worker's run of this goal
    sender: str = ""                                      # who wrote it, where a conversation has more than one


@dataclass(frozen=True)
class TurnEnd:
    """How a turn ended. ``kind`` is ``answer``, ``deep`` (a worker ran) or ``cancelled``; ``text`` is a reply written and checked from the record, so a
    screen shows it also after a worker's run. ``record`` is what is kept under the reply (its changes); ``earlier_record`` what became of an earlier one."""
    kind: str = "answer"
    text: str = ""
    goals: Tuple[str, ...] = ()
    deep_results: Tuple[Any, ...] = ()
    decision_id: str = ""
    question: str = ""
    tokens_in: int = 0
    tokens_out: int = 0
    model: str = ""
    record: Optional[Mapping[str, Any]] = None
    earlier_record: Optional[Mapping[str, Any]] = None
    written_reply: bool = True
    explanation: Optional[Mapping[str, Any]] = None      # "How I got this", where the deployment asks for it


def is_turn_end(item: Any) -> bool:
    """Whether an item of a turn's stream is its end and not one of its events (events are mappings or have a ``type``)."""
    return not isinstance(item, Mapping) and not hasattr(item, "type")


def conversation_of(history: Sequence[Tuple[str, str]], records: Mapping[int, Tuple[str, Mapping[str, Any]]], person: str) -> Tuple[Mapping[str, Any], ...]:
    """The newest exchanges as the flow takes them. A record goes with the reply of the turn it was made in (``records``: turn number to message and record)."""
    talk: List[Mapping[str, Any]] = []
    for number in range(max(len(history) - RECENT_EXCHANGES, 0), len(history)):
        asked, replied = history[number]
        kept = records.get(number)
        under = {"record": kept[1]} if kept and kept[0] == asked else {}
        talk += [{"by": person, "text": asked}, {"by": "assistant", "text": replied, **under}]
    return tuple(talk)


def shown(event: Mapping[str, Any]) -> Iterator[Mapping[str, Any]]:
    """One of the flow's events as the screens draw it. A step's line is kept in the transcript, and a change that waits is said there. The flow's own tool
    calls are not a job: the status lines already say them, and only a worker's run is shown as one."""
    kind, data = event.get("type"), event.get("data") or {}
    if kind == EVENT_EXEC and "run_id" not in data:
        return
    if kind == EVENT_RESULT:
        for change in data.get("changes") or ():
            if change.get("state") == "waiting":
                yield {"type": EVENT_INTENT, "text": f"Waiting for your yes: {change.get('why') or change.get('said')}"}
    yield event
    if kind == EVENT_STATUS and event.get("step") and event.get("text"):
        yield {"type": EVENT_INTENT, "text": event["text"]}


def end_of(events: Sequence[Mapping[str, Any]], stopped: bool, worker: Optional[WatchedWorker], model: str, explain: bool = False) -> TurnEnd:
    """The end of a turn, told from what was streamed and what the worker reported."""
    last = {event.get("type"): event for event in events}
    result, ask, tokens = last.get(EVENT_RESULT) or {}, last.get(EVENT_DECISION) or {}, (last.get("tokens") or {}).get("data") or {}
    data = result.get("data") or {}
    runs = tuple(worker.results) if worker else ()
    earlier = data.get("practiced_target") or {}
    return TurnEnd(kind="cancelled" if stopped else "deep" if runs else "answer", text=str(result.get("text") or ""),
                   goals=tuple(worker.goals) if worker else (), deep_results=runs, decision_id=str(ask.get("decision_id") or ""),
                   question=str(ask.get("text") or ""), tokens_in=int(tokens.get("tokens_in") or 0), tokens_out=int(tokens.get("tokens_out") or 0),
                   model=model, record=data.get("practiced_record"), earlier_record=earlier.get("record"),
                   explanation=(last.get(EVENT_EXPLANATION) or {}).get("data") if explain else None)


class FlowBrain:
    """A lane's way to answer, on the hub's request flow. A class because it lives as long as the lane: what was wired, its inbox and which conversations are
    only being talked through. Its ``registry``, ``context_assembler``, ``input_inbox``, ``provider`` and ``cfg`` are what the screens read of a brain."""

    def __init__(self, wired: Wired):
        self.wired = wired
        services = wired.services
        self.registry, self.context_assembler, self.provider, self.cfg = services.registry, services.context_assembler, services.provider, services.config
        self.person = wired.person
        self.input_inbox = InMemoryInbox()
        self.brainstorming: set = set()
        self.asks = PendingAsks()
        self.stopped: Dict[Tuple[str, str], Tuple[str, str]] = {}      # a worker's unfinished goal and its session, by conversation and sender
        self.chains: Dict[str, Tuple[str, str]] = {}      # by a run's session: the session and words its chain is kept under in Quest

    @classmethod
    def from_config(cls, cfg: Any, notify: Optional[Callable[[str], None]] = None) -> FlowBrain:
        return cls(wire_turns(cfg, notify))

    def judge_quest_for_turn(self, user_message: str, previous_message: str, quests: List[Dict[str, str]], home_quest_id: Optional[str] = None) -> Optional[str]:
        """Which of the listed quests a message is about, for a screen that must pick one, or None."""
        return judge_quest_for_turn(self.registry, self.provider, getattr(self.cfg, "intent_judge_tier", "") or "fast", user_message, previous_message,
                                    quests, home_quest_id, timeout=core_settings().quest_judge_timeout_seconds)

    def chat_of(self, turn: HostTurn) -> Chat:
        talking = turn.conv_id in self.brainstorming
        return Chat(person=self.person, words=turn.words, now=datetime.now().astimezone(), conv_id=turn.conv_id, conversation=turn.conversation,
                    quest_ids=turn.quest_ids, attachments=turn.attachments, voice=turn.voice, meta={**turn.meta, "conv_id": turn.conv_id},
                    cards=True, work_trace="owner" if turn.meta.get("work_trace") else "", mode=BRAINSTORM if talking else NORMAL,
                    only_talk=talking, hand_first=turn.deep_goal, local_worker=True, folder=self.wired.folder, private_roots=self.wired.private_roots)

    def stream(self, turn: HostTurn) -> Iterator[Any]:
        """The events of one turn as they happen, then its ``TurnEnd``. A failed model call is raised, and no end is given. Closing it stops the turn."""
        key = (turn.conv_id, turn.sender)
        answer_given, held = self.asks.take(key, turn.words)
        if answer_given is not None:
            yield from self.answered(answer_given, held, turn)
            return
        new: List[Any] = []
        if key in self.stopped and not turn.deep_goal and is_resume_request(turn.words):      # their "continue" goes on in the stored session
            goal, session = self.stopped[key]
            turn = replace(turn, deep_goal=goal, resume_session_id=session)
        events: queue.Queue = queue.Queue()
        closed, finished = threading.Event(), object()
        means, models = means_and_models(self.wired, model=turn.model)
        means = replace(means, hold=self.asks.holder(new), held_where=ASKED_HERE)
        failed: List[BaseException] = []
        stops: List[bool] = []
        heard = Heard(turn.drain)
        worker: Optional[WatchedWorker] = None

        def cancelled() -> bool:
            return closed.is_set() or turn.cancelled() or bool(worker and worker.paused)

        if means.deep_worker is not None:
            work = Work(self.wired, models.vendor, cancelled, heard, lambda line: events.put({"type": EVENT_STATUS, "text": line}), turn.voice, turn.model,
                        turn.run_control, turn.resume_session_id)
            worker = WatchedWorker(working(work), events.put)
            means = replace(means, deep_worker=worker)

        def answer() -> None:
            try:
                response = answer_chat(self.chat_of(turn), means, models, events.put, cancelled=cancelled, drain=lambda: heard.read("flow"),
                                       limits=WORK_LIMITS if worker else CHAT_LIMITS, pathways=self.wired.services.config.pathway_log)
                stops.append(response.stopped and cancelled())
            except BaseException as error:      # noqa: BLE001  raised again on the screen's side
                failed.append(error)
            finally:
                events.put(finished)

        thread = threading.Thread(target=contextvars.copy_context().run, args=(answer,), name="qar-request", daemon=True)
        thread.start()
        started = time.time()
        seen: List[Mapping[str, Any]] = []
        try:
            while (event := events.get()) is not finished:
                if stands_beside(event):      # a lane has one reply, and it names the ask
                    continue
                if new and event.get("type") == EVENT_RESULT:      # what they are asked is shown in code's words, under the reply
                    event = {**event, "text": self.asks.keep(key, new, str(event.get("text") or ""))}
                seen.append(event)
                self.follow_mode(turn.conv_id, event)
                yield from shown(event)
            if failed:
                raise failed[0]
            model = models.resolve_tier(models.worker)
            yield end_of(seen, any(stops), worker, model, bool(getattr(self.cfg, "explain_answer", False)))
        finally:
            if thread.is_alive():
                closed.set()
                thread.join(CLOSE_WAIT_SECONDS)
            self.keep_unfinished(key, worker)
            self.keep_in_quest(turn, worker, started)

    def keep_in_quest(self, turn: HostTurn, worker: Optional[WatchedWorker], started: float) -> None:
        """A long run is kept in Quest when its turn ends or is stopped, one task for a run and every "continue" of it."""
        if not (worker and worker.results) or not getattr(self.cfg, "keep_long_runs", True):
            return
        newest = str(worker.results[-1].session_id or "")
        session, words = self.chains.get(turn.resume_session_id) or (turn.resume_session_id or newest, turn.words)
        record = kept_run.record_of(words, worker.results, session, self.wired.folder, started, time.time())
        if newest:
            self.chains[newest] = (session, words)
        kept_run.keep(self.wired.means.client_factory, record)

    def keep_unfinished(self, key: Tuple[str, str], worker: Optional[WatchedWorker]) -> None:
        """What "continue" goes on with: the newest run that ended short of its goal and left a session."""
        if not (worker and worker.results):
            return
        newest = worker.results[-1]
        if not newest.met and newest.session_id:
            self.stopped[key] = (worker.goals[-1], newest.session_id)
        else:
            self.stopped.pop(key, None)

    def kept(self, conv_id: str) -> Dict[str, Any]:
        """What a saved conversation keeps of this lane: whether it is only being talked through, and what "continue" would go on with."""
        return {"brainstorming": conv_id in self.brainstorming, "stopped": list(self.stopped.get((conv_id, ""), ()))}

    def restore(self, conv_id: str, kept: Mapping[str, Any]) -> None:
        (self.brainstorming.add if kept.get("brainstorming") else self.brainstorming.discard)(conv_id)
        stopped = kept.get("stopped") or ()
        if len(stopped) == 2:
            self.stopped[(conv_id, "")] = (str(stopped[0]), str(stopped[1]))
        else:
            self.stopped.pop((conv_id, ""), None)

    def answered(self, yes: bool, held: List[Any], turn: HostTurn) -> Iterator[Any]:
        """Their yes or no to what waited: the calls shown to them run once, or are dropped. No model is asked."""
        said = run_approved(self.wired.means, held, self.person, turn.words) if yes else "Left as it was."
        result = {"type": EVENT_RESULT, "text": said, "result_kind": "answer", "data": {"outcome": "met", "changes": []}}
        yield result
        yield {"type": "done", "result_kind": "answer"}
        yield end_of([result], False, None, "")

    def follow_mode(self, conv_id: str, event: Mapping[str, Any]) -> None:
        """Keep whether this conversation is only being talked through, as the flow says it changed."""
        if event.get("type") != "mode_signal":
            return
        entering = (event.get("data") or {}).get("signal") == "enter_brainstorm"
        (self.brainstorming.add if entering else self.brainstorming.discard)(conv_id)

    def finish_learning(self) -> None:
        """Wait for what is learned after a reply."""
        for thread in threading.enumerate():
            if thread.name == "learn-from-turn":
                thread.join(CLOSE_WAIT_SECONDS)
