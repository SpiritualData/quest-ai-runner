"""A request's steps and end as the events a chat turn already streams, under the names and payloads the backend reads.

Role: the hub's ``Host`` for a chat. It only shows: what happened is read from the receipts, never from a model's words."""
from __future__ import annotations

import logging
from typing import Any, Callable, Dict, List, Mapping, Sequence, Tuple

from hubofhubs.api import (EVENT_DECISION, EVENT_DONE, EVENT_EXEC, EVENT_EXPLANATION, EVENT_READ, EVENT_RESULT, EVENT_STATUS, Host, ProgressEvent, Receipt, kept_line,
                           RequestRecord, Response, request_flow_OUT_OF_ROUNDS, request_flow_OUT_OF_TIME, request_flow_Step)

from quest_ai_runner.body.hands.quest_operations.tools_quest_words import WORDS_TOOL
from quest_ai_runner.body.hands.system_operations.cards import TOLD_SENTENCE
from quest_ai_runner.body.hands.system_operations.quest_operations import ANSWERS_ONLY, DOCS_ONLY
from quest_ai_runner.body.hands.system_operations.reads import SUBSCRIPTION
from quest_ai_runner.body.muscle_memory.practiced_actions import TOLD
from quest_ai_runner.consciousness.request_intake.chat_progress import DOING, SAID_STATES, Trace, busy_with, doing, kind_of, together

log = logging.getLogger("quest-ai-runner.chat")
Emit = Callable[[Dict[str, Any]], None]
#: A receipt's state as the status word of a tool call.
STATUS_OF_STATE = {"done": "applied", "already_so": "noop", "handed_on": "applied", "waiting": "held", "refused": "refused", "failed": "failed",
                   "unknown": "unknown"}
#: The states after which a change may have been made.
MAY_HAVE_WRITTEN = frozenset(("done", "handed_on", "unknown"))


class ChatHost(Host):
    """A chat on screen. ``cancelled`` says whether the person pressed stop, ``drain`` gives what they typed since it was last asked."""

    def __init__(self, emit: Emit, person: str, cancelled: Callable[[], bool], drain: Callable[[], Sequence[str]], trace_audience: str = "",
                 shared: bool = False, whole_life: bool = False):
        self.emit, self.person, self.cancelled, self.drain = emit, person, cancelled, drain
        self.round = 0
        self.shared, self.whole_life = shared, whole_life
        self.trace = Trace(emit, trace_audience) if trace_audience else None
        self.reads: List[Mapping[str, Any]] = []          # what each step read, for "How I got this"

    def send(self, type: str, **fields: Any) -> None:
        self.emit(ProgressEvent(type=type, **fields).to_dict())

    def stopped(self) -> bool:
        return self.cancelled()

    def said_since(self) -> Sequence[Mapping[str, Any]]:
        return [{"by": self.person, "text": text} for text in self.drain()]

    def busy(self, phase: str) -> None:
        """Said between the steps, so that nobody waits before words that stand still. It says what is being done and never how far it is."""
        said = busy_with(phase, self.whole_life)
        if said:
            self.told(said, "thinking_with_days" if phase == "thinking" and self.whole_life else phase)

    def told(self, said: str, kind: str) -> None:
        """One line for the person who waits, with the kind of step it is, by which a screen in another language says it in its own words."""
        self.send(EVENT_STATUS, text=said, step=self.round, data={DOING: kind})

    def tell(self, steps: Sequence[request_flow_Step], receipts: Sequence[Receipt]) -> None:
        if not receipts:
            self.round += 1
            self.told(together([doing(step.operation, step.inputs) for step in steps]), kind_of([step.operation for step in steps]))
            for step in steps:
                self.send(EVENT_EXEC, step=self.round, text=f"tool {step.operation}", data={"phase": "tool_call", "tool": step.operation})
            return
        for receipt in receipts:
            self.send(EVENT_EXEC, step=self.round, text=f"tool {receipt.operation}", data=outcome_of(receipt))
        said = " ".join(dict.fromkeys(r.said for r in receipts if r.effect != "reads" and r.state in SAID_STATES))
        if said:
            self.told(said, "working")
        if self.trace:      # receipts come back reads first, so each is matched to what its own step was given
            self.trace.note(receipts, [r.inputs for r in receipts])
        sources = [p.where for r in receipts if r.effect == "reads" for p in r.passages if p.where]
        reads = sum(r.effect == "reads" and r.state == "done" for r in receipts)
        if reads:
            self.reads.append({"reads": reads, "sources": list(dict.fromkeys(sources))})
            self.send(EVENT_READ, step=self.round, data=self.reads[-1])


def note_rewrites(record: RequestRecord) -> None:
    """Why a reply was written again, in the log: the kind of each fault, and the reply and its faults in full only where debugging is on, since they hold the person's words."""
    for number, version in enumerate(record.versions, 1):
        if version.findings:
            log.info("reply %d of %d had faults: %s", number, len(record.versions), ", ".join(fault_name(finding) for finding in version.findings))
            log.debug("reply %d was: %s | faults: %s", number, version.text, " | ".join(finding.why for finding in version.findings))


def fault_name(finding: Any) -> str:
    """The fault as the log names it. The first words of a fault of the reply as a whole are the hub's own and tell which one it was; any other fault may quote the person."""
    return f"{finding.about} ({finding.why[:31]})" if finding.about == "request" else finding.about


def outcome_of(receipt: Receipt) -> Dict[str, Any]:
    """What became of one call. ``writes`` and ``parked`` are what the backend reads to know that the turn changed, or is about to change, something."""
    phase = "held" if receipt.state == "waiting" else "done" if receipt.state in ("done", "already_so", "handed_on") else "failed"
    if phase == "failed":
        log.info("%s: %s, because %s%s", receipt.operation, receipt.state, receipt.why[:200], f" (missing: {', '.join(receipt.missing)})" if receipt.missing else "")
    data = {"phase": phase, "tool": receipt.operation, "status": STATUS_OF_STATE[receipt.state]}
    if phase == "failed" and receipt.effect == "reads":
        data["why"] = receipt.why[:300]      # what a read that found nothing said is part of what the reply rests on
    if receipt.effect != "reads":
        data["writes"] = [receipt.operation] if receipt.state in MAY_HAVE_WRITTEN else []
        data["parked"] = receipt.state == "waiting"
    return data


def changes_of(receipts: Sequence[Receipt]) -> List[Dict[str, Any]]:
    """The record of what was changed or tried, with what opens each changed record, for showing and undoing."""
    return [{"operation": r.operation, "state": r.state, "effect": r.effect, "said": r.said, "why": r.why, "reference": r.reference,
             "inputs": dict(r.inputs), "asked_with": r.words} for r in receipts if r.effect != "reads"]


#: On an ask that came with other changes, so that a surface keeps the reply too.
BESIDE = "beside"


def asks_of(changes: Sequence[Receipt]) -> List[Receipt]:
    """The raised asks among what a turn changed: work that waits for an answer before it goes on, and their words taken in with a check for them to look at."""
    return [r for r in changes if r.reference and (is_waiting_work(r) or is_their_words(r))]


#: Why the request flow stopped, as the facts the app words it from: its own time limit is said as time, and running out of rounds as how far one reply goes.
STOPPED_AS: Mapping[str, Mapping[str, str]] = {request_flow_OUT_OF_TIME: {"stop_reason": "budget", "end_reason": "stopped_at_hard_limit:time"}, request_flow_OUT_OF_ROUNDS: {"stop_reason": "attempt_cap"}}


def stands_beside(event: Mapping[str, Any]) -> bool:
    """Whether an ask came with other changes: it is a message of its own and the reply, which tells the rest, is kept too. Otherwise the ask is the reply."""
    return event.get("type") == EVENT_DECISION and bool((event.get("data") or {}).get(BESIDE))


def is_waiting_work(receipt: Receipt) -> bool:
    return receipt.state == "waiting" and receipt.effect == "hands_on"


def is_their_words(receipt: Receipt) -> bool:
    """Their own words, saved, whose ``reference`` is the ask that shows what was understood."""
    return receipt.state == "done" and receipt.operation == WORDS_TOOL


def how_it_was_got(reads: Sequence[Mapping[str, Any]], changes: Sequence[Mapping[str, Any]]) -> Optional[Mapping[str, Any]]:
    """"How I got this" from the record alone, with no model call: how much was read, what was changed and whether the web was used."""
    count = sum(int(data.get("reads") or 0) for data in reads)
    done = [change for change in changes if change.get("state") == "done"]
    web = any("the web" in (data.get("sources") or ()) for data in reads)
    return {"used": {"sources": [{"item_count": count}], "actions": done, "web": web}} if count or done else None


def close(response: Response, host: ChatHost, plan_feature: str = "", records: Mapping[str, Any] = {}, put_up: Sequence[Tuple[str, str]] = ()) -> None:
    """The end of a turn: the plan notice, the ask, the reply with its record of changes, and done. ``put_up``: the asks that were raised beside the reply, by their id and words. A turn the person stopped only ends."""
    receipts = response.record.receipts
    if any(r.operation == SUBSCRIPTION or r.state == "refused" and r.why in (ANSWERS_ONLY, DOCS_ONLY) for r in receipts):
        host.send("subscription_required", data={"feature": plan_feature} if plan_feature else {})
    if response.text:
        changed = [r for r in receipts if r.effect != "reads" and r.operation]
        asks = asks_of(changed)
        beside = len(asks) < len(changed)
        for ask in asks:
            host.send(EVENT_DECISION, text=ask.why or ask.said, decision_id=ask.reference, **({"data": {BESIDE: True}} if beside else {}))
        for reference, words in put_up:
            host.send(EVENT_DECISION, text=words, decision_id=reference, data={BESIDE: True})
        outcome = {"outcome": "asked"} if asks and not beside else {"outcome": "stopped", **STOPPED_AS.get(response.stopped, {"stop_reason": "attempt_cap"})} if response.stopped else {"outcome": "met"}
        only_the_card = response.text.strip() == " ".join(r.said or r.why for r in changed).strip()      # nothing was written beside it: the card's sentence says it without the button
        card_says = (getattr(host, "shared", False) and records.get(TOLD_SENTENCE)) or records.get("sentence")
        text = card_says if only_the_card and all(r.state == "waiting" and r.effect != "reads" for r in receipts) else ""
        told = records.get(TOLD_SENTENCE) if getattr(host, "shared", False) and only_the_card else ""
        if told:      # the receipts' own words for what waits name what is on the card
            text = " ".join([*(r.said or r.why for r in changed if r.state != "waiting"), told])
        kept = {key: value for key, value in records.items() if key not in ("sentence", TOLD_SENTENCE)}      # the card, its record and what became of an earlier one
        if not only_the_card:      # the words stay, whatever becomes of the change
            kept.update({key: {**kept[key], TOLD: True} for key in ("practiced", "practiced_record") if kept.get(key)})
        changes = changes_of(receipts)
        host.send(EVENT_RESULT, text="\n\n".join(part for part in (text or response.text, kept_line(getattr(response, "kept", ()))) if part), result_kind="answer", data={**outcome, **kept, "changes": changes})
        got = how_it_was_got(host.reads, changes)
        if got and not host.shared:
            host.send(EVENT_EXPLANATION, data=got)
    host.send(EVENT_DONE, result_kind="answer")
