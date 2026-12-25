"""A person's short message that asks to go on with what stopped, and what the continued session is told.

Role: only the person's own message is read here, never anything a model wrote. A consumer whose screens say it differently adds its sentences. Standard library."""
from __future__ import annotations

import re
from typing import Any, Iterable


RESUME_REQUESTS = ("continue", "resume", "please continue", "continue please", "please resume", "keep going", "go on",
                   "please continue from where you stopped", "continue from where you stopped", "resume from where you stopped")
MAX_RESUME_WORDS = 8


def is_resume_request(text: Any, extra: Iterable[str] = ()) -> bool:  # standards-waive: logic-in-its-layer the words of Quest Resume button
    """True when the whole message is one of the short sentences that ask to continue what stopped."""
    words = re.sub(r"[^\w\s']", " ", str(text or "").casefold()).split()
    if not words or len(words) > MAX_RESUME_WORDS:
        return False
    line = " ".join(words)
    return line in RESUME_REQUESTS or line in {" ".join(re.sub(r"[^\w\s']", " ", str(e).casefold()).split()) for e in extra}


def resume_note(left: str = "", end_reason: str = "") -> str:
    """What the continued session is told: the person asked it to go on, so it finishes what was left and does not redo what is done."""
    parts = ["RESUME (asked by the person): continue this same session from where it stopped. The work already done stands; do not redo it."]
    if end_reason:
        parts.append(f"It stopped because: {end_reason.replace('_', ' ').replace(':', ', ')}.")
    if left:
        parts.append(f"What was left: {left}")
    return " ".join(parts)
