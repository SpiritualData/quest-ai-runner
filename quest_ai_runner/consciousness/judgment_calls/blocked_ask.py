"""A block only a person can lift, filed as ONE deduplicated decision-request and shown as an ask.

Role: it turns a verdict or a judgment that says a person is needed into the ask: who it goes to, what was already done, and the question. It files
through ``ask_policy.file_ask`` and reads no text for meaning."""
from __future__ import annotations

from typing import Any, Callable, Iterable, List, Mapping, Optional, Sequence

from hubofhubs.api import EVENT_DECISION, STEP_SUMMARIZE, ProgressEvent, answer_with_reasoning, render_coverage_line

from quest_ai_runner.consciousness.judgment_calls.ask_policy import (
    Assignee, ask_event_data, ask_text, block_type_of, blocked_goal_of, blocks_on_person, file_ask, rep_id_of, resolve_assignee, run_for_of,
    why_only_you_of)
from quest_ai_runner.self.integrity.prompts.prompt_specs import render_prompt

#: A summary longer than this is condensed before it becomes a goal condition.
CONCISE_LIMIT = 600


def done_text(*, receipts: Iterable[str], coverage: Any) -> str:
    """What was done, for the reader: the runner's own receipts (counts and titles from tool results), then the declared coverage line.

    The worker's own prose is NEVER part of it (Joshua's rule, after a real turn repeated per-frequency figures the worker had derived
    from a table it could not verify): a claim or number reaches the reader only through a receipt the run holds. A worker that
    reports no receipts and no coverage gives an empty ``done``, and ``decide`` then sends nothing (the Trail still shows the work).
    """
    # A bare count of tool calls tells the reader nothing that was done: it was posted into a team chat above a question (2026-12-29).
    parts: List[str] = [f"- {str(r).strip()}" for r in receipts if str(r or "").strip() and "other tool call" not in str(r)]
    line = render_coverage_line(coverage)
    if line:
        parts.append(line)
    return "\n".join(parts)


def condensed(registry: Any, provider: Any, tier: str, text: str) -> str:
    """A summary safe to store as a Quest goal CONDITION (a short done-standard): a short one unchanged, a long one condensed by one cheap call,
    cut short if that call fails. Never raises."""
    s = (text or "").strip()
    if len(s) <= CONCISE_LIMIT:
        return s
    try:
        model = registry.resolve_role("ground-in-intent.condense-decision", tier)
        out = answer_with_reasoning(provider, [{"role": "user", "content": render_prompt("ground-in-intent.condense-decision", text=s[:6000])}],
                                    model=model, step=STEP_SUMMARIZE)
        if isinstance(out, str) and out.strip():
            return out.strip()[:CONCISE_LIMIT]
    except Exception:  # noqa: BLE001 -- condensing must never break an escalation
        pass
    return s[:CONCISE_LIMIT].rstrip() + " [...]"


def asked_here(res: Any, question: str) -> None:
    """The person is in the conversation: the question is asked in the reply, where replying answers it."""
    existing = str(getattr(res, "output", "") or "")
    if question.casefold() not in existing.casefold():
        res.output = ((existing + "\n\n") if existing.strip() else "") + question


def teammate_name(assignee: Assignee, participants: Sequence[Any]) -> str:
    if assignee.asked_of != "member":
        return ""
    return next((str(p.get("name") or "").strip() for p in participants
                 if isinstance(p, dict) and str(p.get("user_id") or "") == assignee.user_id), "")


def file_blocked_ask(sink: Any, summarize: Callable[[str], str], emit: Any, ctx_meta: Optional[Mapping[str, Any]], res: Any,
                     verdict: Mapping[str, Any], *, question: str, failures: Sequence[Any] = ()) -> bool:
    """True when the ask was filed (``res.decision_id`` is set, ``res.output`` is the plain ask text, an ``EVENT_DECISION`` went out). False when the
    verdict is not a block, there is no sink, or filing failed: the caller then ends as a final, and ``res.output`` says the question could not be
    filed, never that an ask exists. ``summarize`` shortens the question for the request's own summary."""
    blocker = str(verdict.get("blocker") or "")
    if not blocks_on_person(blocker, question, failures):
        return False
    meta = ctx_meta or {}
    if meta.get("milestone_step_recorded"):
        return False       # the person's steps are in the milestone's goal, assigned to its owner: the reply states them and asks the chat user nothing
    # Where this turn found the person's records conflict with the request, that fact opens the question, shown and filed alike.
    head = str(meta.get("found_constraint_head") or "").strip()
    if head and head not in question:
        question = head + " " + question
    asker = str(meta.get("asker_user_id") or meta.get("requester_user_id") or meta.get("user_id") or "")
    participants = meta.get("participants") or []
    assignee = resolve_assignee(str(verdict.get("asked_of") or ""), str(verdict.get("member_ref") or ""), participants, asker)
    # A decision-request is for someone who is NOT here; filing one for the asker makes a chat question a task they must find elsewhere.
    if assignee.asked_of == "asker" and meta.get("live_user_turn"):
        asked_here(res, question)
        return False
    receipts = list(getattr(res, "observations", None) or []) if getattr(res, "observations_reported", False) else []
    done = done_text(receipts=receipts, coverage=getattr(res, "coverage", None))
    why_only_you = why_only_you_of(blocker, assignee, participants)
    outcome = file_ask(
        sink, question=question, why_only_you=why_only_you, done=done, options=None,
        quest_id=meta.get("quest_id"), conv_id=str(meta.get("conv_id") or ""), turn_id=str(meta.get("turn_id") or meta.get("task_id") or ""),
        asker_user_id=asker, assignee=assignee, summary=summarize(question),
        blocked_goal_id=blocked_goal_of(meta), block_type=block_type_of(blocker),
        run_for_user_ids=run_for_of(meta), rep_id=rep_id_of(meta))
    if not outcome.filed:
        if question not in (res.output or ""):      # the goal loop may have said it already
            res.output = ((done + "\n\n") if done else "") + ("I need one thing from you to finish this, but I could not file the question for you: " + question)
        return False
    res.decision_id = outcome.decision_id
    res.output = ask_text(done, question, teammate_name(assignee, participants))
    if emit is not None:
        data = ask_event_data(question=question, why_only_you=why_only_you, done=done, options=None, outcome=outcome, asker_user_id=asker)
        emit.emit(ProgressEvent(type=EVENT_DECISION, text=res.output, decision_id=outcome.decision_id, result_kind="ask", data=data))
    return True
