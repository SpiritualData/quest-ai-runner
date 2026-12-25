"""A drafted deliverable held to the facts it was written from, before it is kept anywhere (``grounded_text``)."""
from __future__ import annotations

import logging
from typing import Any, Callable

from hubofhubs.api import AgreementCheck
from hubofhubs.api import UNCONFIRMED_REPLY as UNCONFIRMED_DRAFT_TEXT

log = logging.getLogger("quest-ai-runner.draft-claims")

DONE_CLAIMS_VIEW = ("A statement in this drafted text that some work was done, something happened or a result came out (a run, a test, a launch, a figure reached) must be "
                    "supported by the evidence. What the text asks its reader to do, a question, a next step or a plan is not this task.")
PRODUCT_CLAIMS_VIEW = ("A statement in this drafted text about what a product, service, person or organisation is, does, has, offers or helps with (a feature, a benefit, "
                       "how it works, who it is for, what it replaces) must be supported by the evidence. What the text asks its reader to do, a question, and its form and tone "
                       "are not this task.")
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


def clip(text: Any, limit: int) -> str:  # standards-waive: logic-in-its-layer a helper of this check only
    raw = str(text or "").strip()
    return raw if len(raw) <= limit else raw[:limit - 1].rstrip() + "…"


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
