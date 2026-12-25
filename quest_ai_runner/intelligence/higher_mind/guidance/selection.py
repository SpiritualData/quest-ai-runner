"""The guidance cards that apply to one request, selected within a time limit and rendered as the block a model reads.

Role: it asks the consumer's provider and renders what it gives. A provider that hangs or fails leaves no guidance, never a stopped run."""
from __future__ import annotations

import logging
from concurrent.futures import TimeoutError as FuturesTimeoutError
from typing import Any, List, Mapping, Optional, Sequence

from hubofhubs.api import ScopedThreadPoolExecutor

log = logging.getLogger("quest-ai-runner.guidance_selection")


def selected_cards(provider: Any, message: str, meta: Optional[Mapping[str, Any]], limit: int, timeout: float) -> List[Any]:  # standards-waive: logic-in-its-layer asks this runner's GuidanceProvider adapter
    """The cards the provider selects for ``message``, or none when there is no provider, it fails, or it takes longer than ``timeout`` seconds."""
    if provider is None:
        return []
    meta = meta or {}
    # No ``with`` block: leaving it would wait on the very call this bounds. A stuck select() is left running behind.
    pool = ScopedThreadPoolExecutor(max_workers=1)
    try:
        return pool.submit(provider.select, message, team_id=meta.get("team_id"), org_id=meta.get("org_id"), limit=limit).result(timeout=timeout) or []
    except FuturesTimeoutError:
        log.warning("Guidance selection timed out after %.1fs; this run proceeds without guidance "
                    "(QAR_GUIDANCE_SELECTION_TIMEOUT_SECONDS to adjust)", timeout)
    except Exception as error:  # noqa: BLE001 -- a provider must never break the run
        log.warning("Guidance selection failed: %s: %s", type(error).__name__, error, exc_info=True)
    finally:
        pool.shutdown(wait=False)
    return []


def guidance_block(cards: Sequence[Any]) -> str:
    """The "APPLICABLE GUIDANCE" block, "" without a card. It is also the quality bar a result is verified against."""
    if not cards:
        return ""
    return "\n\n".join(["--- APPLICABLE GUIDANCE ---"] + [f"[{c.id}] {c.title}\n(applies when: {c.relevance})\n{c.body}" for c in cards])
