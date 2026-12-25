"""The words a further attempt at a goal is given: what the person added, what fell short, or that it was cut off.

Role: it renders text from what is handed to it. It decides nothing about whether there is another attempt."""
from __future__ import annotations

from typing import Any, Callable, Dict, List, Optional

#: A safety backstop only: the token budget is the limit on retries where spend is measured, and this stops a run that goes round without end.
DEEP_ATTEMPT_BACKSTOP = 40


def drained_block(pending_inputs: Optional[Callable[[], List[str]]]) -> str:      # standards-waive: logic-in-its-layer moved from the old loop as it was; goes to the hub with the rest of the goal loop
    """Pull any NEW user messages that arrived mid-run (the consumer supplies the callable) and
    render them as a block to fold into the next attempt, so a long-running goal loop picks up
    what the user said after it started. Returns "" when none / not wired. Never raises."""
    if pending_inputs is None:
        return ""
    try:
        msgs = [str(m).strip() for m in (pending_inputs() or []) if str(m).strip()]
    except Exception:  # noqa: BLE001 — draining must never break the run
        return ""
    if not msgs:
        return ""
    return ("--- NEW MESSAGES FROM THE USER SINCE YOU STARTED (incorporate these) ---\n"
            + "\n".join(f"- {m}" for m in msgs))

def augment_brief(base_brief: str, prev_output: str, verdict: Dict[str, Any]) -> str:
    """Build the next attempt's brief from the verdict: the original brief PLUS what the last
    attempt produced, why it fell short, and the specific next action to take."""
    reason = (verdict.get("reason") or "the done-standard was not yet satisfied").strip()
    nxt = (verdict.get("next_action")
           or "complete the remaining work so the goal is fully met.").strip()
    return (
        f"{base_brief}\n\n"
        "--- PREVIOUS ATTEMPT DID NOT YET MEET THE GOAL ---\n"
        f"What it reported:\n{(prev_output or '').strip()[:1500]}\n\n"
        f"Why it fell short: {reason}\n"
        f"Do this now: {nxt}\n"
        "What it reported stands. Do ONLY what is missing, as named above; do not redo finished work and do not start from scratch."
    )

def continuation_brief(base_brief: str, verdict: Optional[Dict[str, Any]] = None) -> str:
    """The brief for CONTINUING a worker that ran out of turns, in its own resumed session.

    Deliberately short. The worker is resuming: it already holds the brief, everything it read,
    and every edit it made, so re-sending the full context (what ``augment_brief`` does for a
    cold re-run) would only spend its fresh budget re-reading what it already knows. What it
    does not know is that it was cut off, so say that, and hand it the verifier's specific next
    action when there is one."""
    nxt = ((verdict or {}).get("next_action") or "").strip()
    parts = [
        "--- CONTINUE: YOU RAN OUT OF TURNS, YOU DID NOT FAIL ---",
        "Your previous run ended because it used its whole turn budget, not because anything "
        "went wrong. You are resuming that same session with a larger budget, so everything "
        "you already read, decided and changed is still yours. Do not start over and do not "
        "re-explore what you have already read: pick up exactly where you stopped.",
    ]
    if nxt:
        parts.append(f"What still has to happen: {nxt}")
    parts.append(
        "Finish the remaining work, verify it yourself, and end with a concrete summary of "
        "what you changed. If you cannot finish, say precisely what is left."
    )
    parts.append(f"For reference, the original task was:\n{base_brief.strip()[:1200]}")
    return "\n\n".join(parts)
