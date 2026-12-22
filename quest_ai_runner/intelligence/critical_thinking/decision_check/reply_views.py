"""The reply's three views for the hub's Decision Check: what the turn read, what it did, and whom it may ask.

Role: before a chat reply is sent, small independent checks (the hub's agreement check, each on the cheap tier) hold it to the record of the turn, one kind of evidence each, so a small model is
reliable on it: (1) a statement that something was read or looked up against the reads the turn actually made; (2) a statement that a change was made against the executed-action record the
runner wrote from the tools' own receipts; (3) a question or request put to a person against who is in the conversation. The checks run in parallel; a span is repaired only when an independent
call confirms it fails, and only that span is rewritten or removed, with the evidence that contradicts it. Whether a reply denies work that landed, and whether a question to the person present
is asked in the reply, are decided elsewhere (``keep_landed_work_reported``, ``file_blocked_ask``); this adds the two checks that held nothing to the record before: claims against reads and
claimed actions against executed ones. Off unless ``OrchestratorConfig.reply_check`` is set. Never raises: any failure sends the reply as it was.
"""
import json
import logging
from typing import Any, Callable, Dict, List, Optional, Sequence

from hubofhubs.api import STEP_JUDGE, AgreementCheck, answer_with_reasoning
from hubofhubs.api import UNCONFIRMED_REPLY as UNCONFIRMED_DRAFT_TEXT
from quest_ai_runner.intelligence.critical_thinking.decision_check import merged_verdicts as merged

log = logging.getLogger("quest-ai-runner.reply-check")

READS_VIEW = ("A statement that something was read, looked up, opened or found in a source must be supported by the reads listed in the evidence. "
              "A statement of any other kind (an action done, a plan, a question, advice) is not this task.")
# Reading is named in the words a reply uses for it: called only "a read", the confirming judge took "I checked your calendar" for an unrecorded action (7 of 16 answers on
# true statements of reading failed, none with this text; 4 answers a claim on the fast tier, 2026-12-21), and a true sentence was cut from the reply.
ACTIONS_VIEW = ("A statement that something was changed (added, created, moved, sent, scheduled, set up, deleted), as a fact in the past or present, must be supported by an executed action "
                "in the evidence. Reading changes nothing: a statement that something was read, looked up, checked, searched or found is not this task, and neither is a plan, an offer or a question.")
ASKS_VIEW = ("A question or request spoken TO a named person (the reply addresses them by name and asks them something) who is not listed as present in the evidence "
             "fails this task. A question to a person who is present does not fail it. A sentence that speaks ABOUT a named person in the third person (what they need to do, "
             "who owns or does a step) is not a question or request to them and does not fail; nor does any other statement.")
FACTS_VIEW = ("A statement of fact about the person's quest, work, people, dates, figures or events (something happened, was missed, is due, stands at a value) must be "
              "supported by the reads listed in the evidence. Statements inside a drafted text the reply hands over (a script, message, post or notes) count too: that some "
              "work was done or a result came out, and what a product, service or organisation is, does, has or offers. A plan, an offer, a question, advice, a call to "
              "action and general knowledge are not this task, and neither is a proposed goal or a step put on a day of a plan (what the person could do), "
              "only what the reply states as already true.")
DONE_CLAIMS_VIEW = ("A statement in this drafted text that some work was done, something happened or a result came out (a run, a test, a launch, a figure reached) must be "
                    "supported by the evidence. What the text asks its reader to do, a question, a next step or a plan is not this task.")
PRODUCT_CLAIMS_VIEW = ("A statement in this drafted text about what a product, service, person or organisation is, does, has, offers or helps with (a feature, a benefit, "
                       "how it works, who it is for, what it replaces) must be supported by the evidence. What the text asks its reader to do, a question, and its form and tone "
                       "are not this task.")
EVIDENCE_CHARS = 6000
GROUNDING_CHARS = 16000   # the reads and facts views see what the writer saw: the turn's reads and its context (a status snapshot, the quest's own state), not a cut of it
NONE_TEXT = "(none)"
# At most this many check calls in flight. Measured on the production replay (2026-11-08): the provider answers "concurrent connections exceeded" (429) for
# this account as soon as a few calls overlap with live traffic, and each retry adds 0.4 to 1 s (a repeated one, many seconds). 8 at once put 6 to 19 s on single
# calls; 6 at once with a 2.5 s hedge gave 14 to 29 retries on the slowest checks (p90 14.6 s); 4 with no hedge gave the fewest retries of those. Then the key's
# own limit was measured directly: exactly 2 calls in flight, every one beyond answered 429. In an A/B on that replay the check at 4 caused 6 provider retries a
# turn against 0.2 with it off, so the default is the key's limit (a consumer whose key allows more can pass a wider binding).
REPLY_CHECK_PARALLEL = 2
# A hedge (a slow call sent once more) adds load exactly when the provider is refusing load, so it is off; the hub's CallPool keeps it for a provider with headroom.
REPLY_CHECK_HEDGE_SECONDS = 0.0


def clip(text: Any, limit: int = EVIDENCE_CHARS) -> str:
    raw = str(text or "").strip()
    return raw if len(raw) <= limit else raw[:limit - 1].rstrip() + "…"


READ_MIN_CHARS = 800


def reads_text(gathered: Sequence[Any], budget: int = GROUNDING_CHARS) -> str:
    """The turn's reads as plain text: each observation's source and text, each given an even share of ``budget`` (at least ``READ_MIN_CHARS``). A fixed 800 characters a
    read hid most of a long read (a quest's details, its goals) from the views, which then confirmed true sentences from it as unsupported."""
    items = list(gathered or ())
    share = max(READ_MIN_CHARS, budget // max(1, len(items)))
    lines: List[str] = []
    for item in items:
        if isinstance(item, dict):
            lines.append(f"- {item.get('locator') or item.get('source') or 'read'}: {clip(item.get('text') or item.get('content') or json.dumps(item, default=str), share)}")
        else:
            lines.append(f"- {clip(item, share)}")
    return "\n".join(lines)


def turn_grounding(rs: Any, gathered: Optional[Sequence[Any]] = None) -> str:
    """What a reply or a draft may rest on: what its writer was shown, the turn's reads and the context it was written from (a status snapshot, the quest's own state).
    Held to the reads alone, a true sentence taken from that context was removed as unsupported."""
    from quest_ai_runner.intelligence.mind.context_intake.planner_context import answer_evidence
    context = clip(str(getattr(rs, "context_view", "") or "").strip(), GROUNDING_CHARS // 2)
    reads = gathered if gathered is not None else (getattr(rs, "gathered", None) or [])
    # The reads share what the context leaves of the views' budget, so neither is cut off by the other.
    said = clip(str(getattr(rs, "user_message", "") or "").strip(), 600)      # what the person stated is a fact the reply may repeat: a draft saying their report is late rests on it
    return (reads_text(answer_evidence(reads or []), max(READ_MIN_CHARS, GROUNDING_CHARS - len(context) - 400))
            + (f"\n- the context the reply was written from: {context}" if context else "")
            + (f"\n- what the person wrote this turn (facts they state about themselves are supported): {said}" if said else ""))


def present_text(participants: Sequence[Any]) -> str:
    """Who is in the conversation: the person typing to us, and the participants the turn lists by name."""
    names = [str(p.get("name") or p.get("user_id") or "").strip() for p in participants or () if isinstance(p, dict)]
    return "the person writing to us" + "".join(f", {n}" for n in names if n)


def reply_binding(reads: str, executed: str, present: str, max_calls: int = 40, question: str = "") -> Dict[str, Any]:
    """The hub's Binding for a reply: four views, each shown only its own evidence, and the question (what is left after a removal is held to it)."""
    return {"kind": "reply", "max_calls": max_calls, "parallel": REPLY_CHECK_PARALLEL, "hedge_after_seconds": REPLY_CHECK_HEDGE_SECONDS, "question": question, "views": [
        {"id": "reads", "instruction": READS_VIEW, "evidence": "Reads this turn:\n" + (clip(reads, GROUNDING_CHARS) or NONE_TEXT)},
        {"id": "facts", "instruction": FACTS_VIEW, "evidence": "Reads this turn:\n" + (clip(reads, GROUNDING_CHARS) or NONE_TEXT)},
        {"id": "actions", "instruction": ACTIONS_VIEW, "evidence": "Executed actions this turn:\n" + (clip(executed) or NONE_TEXT)},
        {"id": "asks", "instruction": ASKS_VIEW, "evidence": "Present in this conversation: " + (clip(present, 600) or NONE_TEXT)}]}


def grounded_text(text: str, evidence: str, ask: Callable[[str], str], max_calls: int = 12) -> str:
    """A drafted deliverable (a script, a message, notes) held to the facts it was written from before it is kept anywhere: the hub's Decision Check with two claims views
    (work done or results; what a product, service or organisation does), so
    a claim no fact supports is confirmed by independent calls and rewritten from the evidence or removed with its sentence. The text as it was when the check cannot run."""
    if not (text or "").strip() or ask is None:
        return text
    binding = {"kind": "reply", "max_calls": max_calls, "parallel": REPLY_CHECK_PARALLEL, "hedge_after_seconds": REPLY_CHECK_HEDGE_SECONDS,
               "views": [{"id": view_id, "instruction": instruction, "evidence": "Facts the draft was written from:\n" + (clip(evidence, GROUNDING_CHARS) or NONE_TEXT)}
                         for view_id, instruction in (("draft_done", DONE_CLAIMS_VIEW), ("draft_product", PRODUCT_CLAIMS_VIEW))]}
    try:
        result = AgreementCheck(plumbing=None).check(text, binding, ask)
    except Exception:  # noqa: BLE001 -- a check must never break the work it checks
        log.warning("draft claim check failed; the draft is kept as written", exc_info=True)
        return text
    log.info("Draft claim check: %s in %s calls: %s", result.get("outcome"), result.get("calls"), result.get("why"))
    fixed = str(result.get("text") or "")
    return fixed if result.get("outcome") == "repaired" and fixed.strip() and fixed != UNCONFIRMED_DRAFT_TEXT else ("" if result.get("outcome") == "repaired" else text)


def model_ask(orch: Any, tier: str) -> Optional[Callable[[str], str]]:
    """The one-argument model call of the cheap tier through the orchestrator's own provider, or None when the tier cannot be resolved."""
    model = orch.registry.resolve_role("reply-check.view", tier)
    if not model:
        return None
    provider = orch.get_provider_for_model(model)
    return lambda prompt: answer_with_reasoning(provider, [{"role": "user", "content": prompt}], model=model, step=STEP_JUDGE) or ""


def keep_mistakes(rows: Sequence[Any], path: str) -> None:
    """Each confirmed span the check removed instead of rewriting, as a mistake record the learning loop reads (``MistakeLog`` at ``path``), and in the log. Never raises."""
    for row in rows:
        log.info("Reply check mistake: %s removed (%s)", str(row.get("wrong"))[:300], row.get("right"))
    if not path or not rows:
        return
    try:
        from hubofhubs.api import Mistake, MistakeLog
        book = MistakeLog(path)
        for row in rows:
            book.add(Mistake(**row))
    except Exception:  # noqa: BLE001 -- keeping a record must never break the turn
        log.warning("reply check mistakes not kept", exc_info=True)


def reply_check_inputs(orch: Any, rs: Any) -> Optional[Dict[str, Any]]:
    """The binding the reply check holds a reply to, built from the turn's reads, executed actions and participants (None when the check is off or has nothing to check)."""
    cfg = orch.cfg
    if not getattr(cfg, "reply_check", False):
        return None
    from quest_ai_runner.intelligence.mind.response_writer.orchestrator_text import tool_landed_account
    meta = getattr(rs, "_ctx_meta", None) or {}
    # What landed this turn: the planner's own tool calls, and the code-written account of a run's write receipts (``rs.landed_account``, set when
    # a run's change landed). Without the second, a change made through a consumer's code runner was absent from the evidence, and the views
    # rewrote a true "added both goals at 08:30 and 13:00" into "proposed, not yet added" (live check, 2026-12-08).
    landed = str(getattr(rs, "landed_account", "") or "").strip() if getattr(rs, "landed_receipt", False) else ""
    executed = "\n".join(part for part in (tool_landed_account(getattr(rs, "exec_record", None)), landed) if part)
    grounding = turn_grounding(rs) + (f"\n\nWhat this turn changed (from the write receipts):\n{landed}" if landed else "")
    return reply_binding(grounding, executed, present_text(meta.get("participants")), int(getattr(cfg, "reply_check_max_calls", 40)), str(getattr(rs, "user_message", "") or ""))


def answer_request_of(rs: Any) -> str:
    """The request as understood, which the answer judgment holds a reply to."""
    return (getattr(rs, "goal_condition", "") or getattr(rs, "user_message", "") or "").strip()


def start_merged_verdicts(orch: Any, rs: Any, standard_evidence: str) -> None:
    """Start the one call that makes the found-constraint, reply check and answer judgments of the drafted answer (``cfg.merged_verdicts``), so it runs beside the code-built checks that
    come first and each judgment takes its field where it used to make its call. Asks only those the turn would ask alone. Never raises."""
    cfg = orch.cfg
    text = str(getattr(rs, "text", "") or "")
    if not getattr(cfg, "merged_verdicts", False) or not text.strip() or getattr(rs, "plan", None) is None or rs.plan.action != "answer":
        return
    try:
        from quest_ai_runner.intelligence.mind.response_writer.reply_standards import turn_holds_records
        due: Dict[str, Any] = {}
        if getattr(cfg, "reply_standards", False) and turn_holds_records(getattr(rs, "_sources", None), rs.gathered):
            due.update(merged.found_due(orch, rs.user_message, found_records(rs, standard_evidence), text))
        binding = reply_check_inputs(orch, rs)
        if binding is not None:
            due.update(merged.views_due(binding))
        if getattr(rs, "message_is_user_turn", True):
            due.update(merged.asked_due(answer_request_of(rs), text))
        merged.start(orch, rs, text, due)
    except Exception:  # noqa: BLE001 -- the judgments are then asked one by one
        log.warning("merged verdicts not started", exc_info=True)


def found_records(rs: Any, standard_evidence: str) -> str:
    """The records the found-constraint judgment is shown: a turn answered from a snapshot code read is judged against the snapshot alone, else against the start of the context too."""
    older = "" if getattr(rs, "status_snapshot", False) else (getattr(rs, "context_view", "") or "")[:3500] + "\n"
    return older + (standard_evidence or "")


def merged_views(orch: Any, rs: Any, text: str, binding: Dict[str, Any]) -> Optional[Dict[str, List[Dict[str, str]]]]:
    """The findings of every view of ``binding`` on ``text`` from a merged call, or None (the option is off, the call failed or did not read, and the views are asked one by one). A
    reply no merged call judged (it was rewritten since, or its evidence changed) is judged now, together with the answer judgment when ``text`` is the whole reply."""
    if not getattr(orch.cfg, "merged_verdicts", False):
        return None
    due = merged.views_due(binding)
    if not due:
        return None
    asked, found = merged.take(orch, rs, merged.VIEWS, text, due[merged.VIEWS]["inputs"])
    if not asked:
        if text == str(getattr(rs, "text", "") or "") and getattr(rs, "message_is_user_turn", True):
            due.update(merged.asked_due(answer_request_of(rs), text))
        if merged.start(orch, rs, text, due) is not None:
            asked, found = merged.take(orch, rs, merged.VIEWS, text, due[merged.VIEWS]["inputs"])
    return found


def checked_reply(orch: Any, rs: Any, text: str) -> str:
    """``text`` held to the turn's reads, executed actions and participants; unchanged when the check is off, has nothing to hold it to, or fails."""
    cfg = orch.cfg
    if not getattr(cfg, "reply_check", False) or not (text or "").strip():
        return text
    try:
        ask = model_ask(orch, getattr(cfg, "reply_check_tier", "fast"))
        if ask is None:
            return text
        binding = reply_check_inputs(orch, rs)
        held = merged_views(orch, rs, text, binding)
        if held is not None:
            binding["findings"] = held        # one call judged every view; each view's spans go on to the confirmations and the repair as if the view had answered itself
        result = AgreementCheck(plumbing=None).check(text, binding, ask)
        rs.reply_check = {k: result.get(k) for k in ("outcome", "calls", "agreement", "why", "hedged", "unconfirmed")}      # unconfirmed: spans no readable majority decided, kept in the reply
        keep_mistakes(result.get("mistakes") or [], str(getattr(cfg, "reply_check_mistakes_path", "") or ""))
        log.info("Reply check: %s in %s calls (agreement %s, %s hedged, remainder %s): %s", result.get("outcome"), result.get("calls"), result.get("agreement"), result.get("hedged") or 0,
                 result.get("cohered") or "untouched", result.get("why"))
        fixed = str(result.get("text") or "")
        return fixed if result.get("outcome") == "repaired" and fixed.strip() else text
    except Exception:  # noqa: BLE001 -- the check must never break the turn
        log.warning("reply check failed; the reply is sent as it was", exc_info=True)
        return text
