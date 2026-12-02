"""Value objects the brain passes around: events, observations, plan decisions, deep results, escalations, deadlines.

Split out of ``adapters.py`` by definition; that module re-exports every name here.
"""
from __future__ import annotations

import re
from typing import Any, Dict, List, Optional
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone


# ---------------------------------------------------------------------------
# Value objects passed across the boundary (plain data, no behavior).
# ---------------------------------------------------------------------------

from hubofhubs.api import Observation  # noqa: F401  (moved to the hub; same class, old import path)
from hubofhubs.api import PlanDecision  # noqa: F401  (moved to the hub; same class, old import path)


@dataclass
class Escalation:
    """A human-only step the brain refuses to take autonomously."""
    summary: str
    kind: str = "approve"
    quest_id: Optional[str] = None
    assignee: Optional[str] = None              # consumer-defined routing key
    default_on_silence: str = "hold"
    # WHEN this decision should be resolved by, an aware datetime or None for no deadline. A
    # sink that supports deadlines (``QuestDecisionSink``) applies its own configured default
    # (``QAR_DECISION_DEFAULT_DEADLINE_HOURS``) when this is left None -- callers that never
    # think about deadlines still get one if the deployment wants that; an explicit value here
    # always wins.
    deadline: Optional[datetime] = None
    # OPTIONAL http(s) page the human should open to decide: the draft, preview, doc or PR the ask
    # is about. Shown as a prominent link on the ask in Quest's daily reflection and Asks for you.
    review_url: Optional[str] = None
    # ASK-ON-BLOCK (docs/explanation/incremental-replies-and-asks.md section 6.3). All optional; a sink that does not
    # know them ignores them. ``dedupe_key`` makes the sink keep ONE open ask per key; ``conv_id`` ties the ask to the
    # chat it came from; ``notify_user_id`` is who is told the answer (the person who gave the input); ``options`` are
    # structured choices for buttons; ``why_only_you`` is one line on why a person must answer.
    dedupe_key: Optional[str] = None
    conv_id: Optional[str] = None
    notify_user_id: Optional[str] = None
    options: Optional[List[str]] = None
    why_only_you: Optional[str] = None
    # BLOCK ON A GOAL: when the run is stuck on one goal because of a person, the goal and what is missing (needs_human_step,
    # needs_access, needs_decision, needs_information). A sink whose Quest has the personal process files the ask as a block on that
    # goal (a three-day clock and a hand-off) when ``assignee`` is the goal's owner; any other sink, or any failure, files the plain ask.
    blocked_goal_id: Optional[str] = None
    block_type: Optional[str] = None
    # WHO THE RUN WORKS FOR, in order of preference (the task's requester, its owner): the people an ask is routed to when it names no
    # assignee of its own, or names this runner's own account, which cannot answer. A sink that has no such notion ignores it.
    run_for_user_ids: Optional[List[str]] = None
    # THE AI REP THAT RAN THE TASK: when nothing above names a person, the ask goes to the human this rep works for (its owner), never to the
    # quest's owner. A sink that has no such notion ignores it.
    rep_id: Optional[str] = None
    # HOW MUCH RIDES ON THE ANSWER, for the hub's Judgment Calls (the sink consults it before filing): "high" only when nothing in the
    # run can proceed without the answer (the ask then blocks); left None, the hub reads it as medium (the ask waits while other work continues).
    severity: Optional[str] = None
    # WHAT IS AT STAKE, named by whoever raises the ask (it knows): money, deadline, people, unblocks or other. Quest orders each person's
    # asks by it in the order THEY chose, and a model only names it afterwards when this is left None, so naming it saves that call.
    stakes: Optional[str] = None
    stakes_reason: Optional[str] = None


# A short relative form the planner can emit instead of computing a real timestamp itself:
# "in 48h", "in 2 days", "in 30m". Kept intentionally small (hours/days/minutes) -- a deadline
# on a human decision is never usefully more precise than that.
RELATIVE_DEADLINE_RE = re.compile(
    r"^in\s+(\d+(?:\.\d+)?)\s*(hours?|hrs?|h|days?|d|minutes?|mins?|m)$",
    re.IGNORECASE,
)


def parse_deadline(raw: Optional[str], *, now: Optional[datetime] = None) -> Optional[datetime]:
    """Parse a planner-supplied deadline string into an aware UTC datetime, or None.

    Accepts either a full ISO datetime (``2026-09-25T18:00:00Z`` or with a numeric UTC offset) or
    the short relative form above. Anything else -- missing, empty, unparseable -- returns None,
    exactly as if no deadline had been given: a malformed deadline must degrade to "no deadline",
    never raise into the escalation path.
    """
    text = (raw or "").strip()
    if not text:
        return None
    m = RELATIVE_DEADLINE_RE.match(text)
    if m:
        amount = float(m.group(1))
        unit = m.group(2).lower()
        base = now if now is not None else datetime.now(timezone.utc)
        if unit.startswith("h"):
            return base + timedelta(hours=amount)
        if unit.startswith("d"):
            return base + timedelta(days=amount)
        return base + timedelta(minutes=amount)
    iso_text = text[:-1] + "+00:00" if text.endswith("Z") else text
    try:
        parsed = datetime.fromisoformat(iso_text)
    except ValueError:
        return None
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed
