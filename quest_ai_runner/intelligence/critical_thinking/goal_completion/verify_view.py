"""What the done-check is shown of long texts: the context cut at its tail, a worker's output cut in the middle.

Role: it shapes strings within fixed caps and says what it left out. It calls no model."""
from __future__ import annotations

from typing import Optional

from quest_ai_runner.body.configuration.runtime_settings import core_settings

# A worker's output is shown whole up to this; past it the view keeps head and tail and says the gap belongs to the view only.
VERIFY_OUTPUT_MAX_CHARS = 40000
# Cap on the live web reads, and on the run's own record, shown in the uncached tail of every verify call.
VERIFY_WEB_EVIDENCE_MAX_CHARS = 8000


def verify_context_max_chars() -> int:
    """Cap on the context layer handed to the done-check (env ``QAR_VERIFY_CONTEXT_MAX_CHARS``, default 24000, read on
    every call). The check is handed the same block the judged call saw; this is a safety valve. Non-positive: no cap."""
    return core_settings().verify_context_max_chars


def truncate_verify_context(text: str, max_chars: Optional[int] = None) -> str:
    """Cap a context block, dropping only its TAIL, so what is returned stays a byte-prefix of the whole (the cache
    layering depends on that). A note says how much was cut, so the judge knows its view was partial."""
    if not text:
        return ""
    cap = verify_context_max_chars() if max_chars is None else max_chars
    if cap <= 0 or len(text) <= cap:
        return text
    dropped = len(text) - cap
    head = text[:cap].rstrip()
    return (head + f"\n\n[... context truncated for verification: {dropped} more "
            "characters omitted, earliest content kept ...]")


def verify_output_view(output: Optional[str], max_chars: int = VERIFY_OUTPUT_MAX_CHARS) -> str:
    text = output or ""
    if len(text) <= max_chars:
        return text
    head = int(max_chars * 0.6)
    tail = max_chars - head
    dropped = len(text) - head - tail
    return (text[:head]
            + f"\n\n[... {dropped} characters omitted from THIS VIEW ONLY, to keep the judging "
              "prompt small. The worker's real output is complete and continuous here; the gap "
              "is NOT a cut-off, truncation or missing content, so never judge the output "
              "incomplete because of it ...]\n\n"
            + text[-tail:])
