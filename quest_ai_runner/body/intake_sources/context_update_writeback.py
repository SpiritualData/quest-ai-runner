"""Write-back: what a run said it did with each item it was shown, recorded where that item lives in Quest.

THE GAP THIS CLOSES. A run already ends with one receipt line per offered ref, opening with a disposition from a fixed list
(``context_update_receipts.usage_receipt_gate``). That account reached the runner's own feedback ledger, a JSON file beside its
state, and nowhere else. So a run could write ``[U3] done: added the goal`` about an insight and the insight stayed unticked in
Quest: the person's period review kept suggesting it, and every other autopilot on the quest was handed it again. Answered
asks offered in an autopilot brief were never marked acted on at all (only a task that built its own bundle settled them), which
is why an approval answered on 17 Nov was still "waiting for you to act" in every brief a week later.

THE RULE. Seen is per reader (the watermarks); applied is per item, and it is recorded on the item itself, in Quest, where the
person and every other autopilot read it. Each source that has a place in Quest for "this was applied" registers one writer
here; a source without one (a habit log, a reflection, a changed file) needs none, because being seen is all that happens to it.

WHICH DISPOSITIONS WRITE. Only the ones that mean nothing more is owed by the AI:

* insights: ``done`` alone ticks ``acted_on`` with the run's words as the Action Taken. ``partial``, ``standing``, ``blocked``,
  ``declined``, ``noted`` and ``asked`` leave it unticked, because an unticked insight is what the period review uses to suggest
  it to the person, and that suggestion is still needed.
* decisions (an answered ask waiting for the AI): ``done``, ``noted`` and ``declined`` mark it acted on, and only when Quest
  still lists it as waiting for the AI. A question the AI asked that nobody answered yet is never touched.
* quest notes: the run's claim goes onto the note's ask in Quest's asks ledger (``done`` lands as awaiting acceptance there, a
  person's own state wins, ``standing`` sorts the ask as a standing rule). Only the line's first disposition is written: Quest
  tracks one ask per note, and the runner's own ledger keeps any split.

Best-effort and idempotent: a write that fails is logged and the item stays as it was, so the next run is offered it again.
Nothing here raises into the run that finished.
"""
from __future__ import annotations

import base64
import logging
from dataclasses import dataclass
from typing import Any, Callable, Dict, Iterable, List, Optional, Sequence, Tuple

log = logging.getLogger("quest-ai-runner")

#: The source name Quest's asks ledger files a person's quest note under (``asks_ledger.observe_ask``).
QUEST_NOTE_ASK_SOURCE = "quest_note"

INSIGHT_APPLIED = frozenset({"done"})
DECISION_APPLIED = frozenset({"done", "noted", "declined"})

# receipt disposition -> (state, kind) for a quest note's ask. ``asked`` is absent: a question to the person goes through
# update_ask awaiting_answer with the question itself, which only the run can word. ``not used`` changes nothing.
_NOTE_CLAIMS: Dict[str, Tuple[str, str]] = {
    "done": ("done", ""),
    "partial": ("in progress", ""),
    "blocked": ("blocked", ""),
    "declined": ("declined", ""),
    "noted": ("noted", "context"),
    "standing": ("", "standing"),
    "standing-partial": ("in progress", "standing"),
}

MAX_ACTION_CHARS = 300


@dataclass
class WrittenBack:
    """One item whose applied state this run recorded in Quest."""
    ref: str
    source: str
    item_id: str
    what: str


def quest_note_ask_key(quest_id: str, note_id: str) -> str:
    """The ``item_key`` Quest's asks API takes for the ask filed from one quest note (base64url of ``quest|quest_note|note``)."""
    raw = f"{quest_id}|{QUEST_NOTE_ASK_SOURCE}|{note_id}"
    return base64.urlsafe_b64encode(raw.encode("utf-8")).decode("ascii").rstrip("=")


def _words(note: str, disposition: str) -> str:
    text = " ".join(str(note or "").split()).strip(" .-")
    return (text or disposition)[:MAX_ACTION_CHARS]


def _ok(result: Any) -> bool:
    """A client write answered without refusing (``WriteResult`` is truthy on success; a dict/list body counts)."""
    return result is None or isinstance(result, (dict, list)) or bool(result)


def _insight_collections(client: Any, quest_id: str, cache: Dict[str, Any]) -> Tuple[Dict[str, str], str]:
    """``({entry_id: its collection id}, the caller's own collection id)`` for this quest's unacted insights.

    The quest route returns insights from EVERY person's Insights collection that are assigned to the quest (a teammate's
    capture on a shared quest), so an entry is ticked in the collection the route names for it; only an entry the route
    no longer lists falls back to the caller's own collection id."""
    if "insights" in cache:
        return cache["insights"]
    by_entry: Dict[str, str] = {}
    own = ""
    lister = getattr(client, "list_quest_insights", None)
    if callable(lister) and quest_id:
        try:
            payload = lister(quest_id, limit=100, include_acted=False) or {}
        except Exception as e:  # noqa: BLE001
            log.info("write-back: could not read the quest's insights (%s)", e)
            payload = {}
        if isinstance(payload, dict):
            own = str(payload.get("collection_id") or payload.get("collectionId") or "")
            for entry in payload.get("items") or []:
                if isinstance(entry, dict):
                    eid = str(entry.get("id") or entry.get("_id") or "")
                    cid = str(entry.get("collectionId") or entry.get("collection_id") or "")
                    if eid and cid:
                        by_entry[eid] = cid
    cache["insights"] = (by_entry, own)
    return by_entry, own


def _write_insights(client: Any, quest_id: str, items: List[Tuple[str, str, List[Tuple[str, str]]]],
                    task_id: str, cache: Dict[str, Any]) -> List[WrittenBack]:
    mark = getattr(client, "mark_insight_acted_on", None)
    if not callable(mark):
        return []
    out: List[WrittenBack] = []
    for ref, item_id, pairs in items:
        done = [(d, n) for d, n in pairs if d in INSIGHT_APPLIED]
        if not done:
            continue
        by_entry, own = _insight_collections(client, quest_id, cache)
        collection_id = by_entry.get(item_id) or own
        if not collection_id:
            log.warning("write-back: insight %s not marked acted on: its collection is unknown", item_id)
            continue
        what = _words(done[0][1], "done")
        try:
            if _ok(mark(item_id, collection_id, what)):
                out.append(WrittenBack(ref, "insights", item_id, f"insight marked acted on: {what}"))
        except Exception as e:  # noqa: BLE001 -- offered again next run
            log.warning("write-back: could not mark insight %s acted on (%s)", item_id, e)
    return out


def _write_decisions(client: Any, quest_id: str, items: List[Tuple[str, str, List[Tuple[str, str]]]],
                     task_id: str, cache: Dict[str, Any]) -> List[WrittenBack]:
    mark = getattr(client, "mark_decisions_acted", None)
    if not callable(mark):
        return []
    wanted = [(ref, item_id, pairs) for ref, item_id, pairs in items if any(d in DECISION_APPLIED for d, _ in pairs)]
    if not wanted:
        return []
    from quest_ai_runner.body.intake_sources import ask_settling
    try:
        pending = ask_settling.pending_ids(client, quest_id)
    except Exception as e:  # noqa: BLE001
        log.info("write-back: could not read the asks waiting for the AI (%s)", e)
        return []
    chosen = [(ref, item_id, pairs) for ref, item_id, pairs in wanted if item_id in pending]
    if not chosen:
        return []
    ids = [item_id for _, item_id, _ in chosen]
    try:
        res = mark(ids, task_id or None)
    except Exception as e:  # noqa: BLE001
        log.warning("write-back: could not mark %d answered ask(s) acted on (%s)", len(ids), e)
        return []
    if ask_settling.mark_failed(res):
        log.warning("write-back: Quest refused marking %d answered ask(s) acted on", len(ids))
        return []
    data = getattr(res, "data", None)
    skipped = {str(s.get("decision_id")) for s in ((data or {}).get("skipped") or []) if isinstance(s, dict)} \
        if isinstance(data, dict) else set()
    return [WrittenBack(ref, "decisions", item_id, "answered ask marked acted on")
            for ref, item_id, _ in chosen if item_id not in skipped]


def _write_quest_notes(client: Any, quest_id: str, items: List[Tuple[str, str, List[Tuple[str, str]]]],
                       task_id: str, cache: Dict[str, Any]) -> List[WrittenBack]:
    update = getattr(client, "update_ask", None)
    if not callable(update):
        return []
    out: List[WrittenBack] = []
    for ref, item_id, pairs in items:
        if not pairs or "#" in item_id:
            continue
        disposition, note = pairs[0]
        claim = _NOTE_CLAIMS.get(disposition)
        if claim is None:
            continue
        state, kind = claim
        what = _words(note, disposition)
        try:
            res = update(quest_note_ask_key(quest_id, item_id), state or None, note=what, kind=kind or None)
        except Exception as e:  # noqa: BLE001 -- a note with no ask (an older note, a 404) simply stays
            log.info("write-back: no ask updated for note %s (%s)", item_id, e)
            continue
        if _ok(res):
            out.append(WrittenBack(ref, "quest_notes", item_id, f"note's ask recorded as {state or kind}: {what}"))
    return out


Writer = Callable[[Any, str, List[Tuple[str, str, List[Tuple[str, str]]]], str, Dict[str, str]], List[WrittenBack]]

#: source name -> how a run's account of one of its items is recorded in Quest. A new source with a place in Quest for
#: "applied" adds its writer here; every consumer of the receipt then records it without further wiring.
WRITERS: Dict[str, Writer] = {
    "insights": _write_insights,
    "decisions": _write_decisions,
    "quest_notes": _write_quest_notes,
}


def write_back(client: Any, card_id: str, offered: Iterable[Tuple[str, str, str]],
               dispositions: Dict[str, Sequence[Tuple[str, str]]], *, task_id: str = "",
               skip_sources: Sequence[str] = ()) -> List[WrittenBack]:
    """Record in Quest what one finished run applied, from its receipt. Returns what was written; never raises.

    ``offered`` is ``[(ref, source, item_id), ...]`` as the run was shown them, ``dispositions`` is ``parse_dispositions`` of its
    output. A ref with no recognised disposition writes nothing. ``skip_sources`` names sources the caller settles another way.
    Call only after the run finished ``done``: a failed run applied nothing.
    """
    if client is None or not card_id:
        return []
    grouped: Dict[str, List[Tuple[str, str, List[Tuple[str, str]]]]] = {}
    for ref, source, item_id in offered or []:
        pairs = [(str(d), str(n or "")) for d, n in (dispositions.get(ref) or [])]
        if not item_id or not pairs or source in skip_sources or source not in WRITERS:
            continue
        grouped.setdefault(source, []).append((ref, str(item_id), pairs))
    written: List[WrittenBack] = []
    cache: Dict[str, Any] = {}
    for source, items in grouped.items():
        try:
            written.extend(WRITERS[source](client, card_id, items, task_id, cache))
        except Exception:  # noqa: BLE001 -- bookkeeping never costs a finished run its result
            log.warning("write-back: source %s could not be recorded", source, exc_info=True)
    if written:
        log.info("write-back: %d item(s) recorded in Quest (%s)", len(written),
                 ", ".join(f"{w.source}:{w.item_id}" for w in written[:6]))
    return written
