"""How long an assembly of context may take, and a count of the ones that did not finish in time.

Role: the budget comes from the settings; a deadline a little inside it lets an assembler hand back what it has."""
from __future__ import annotations

import threading
import time
from typing import Any, Dict, Optional

from quest_ai_runner.body.configuration.runtime_settings import core_settings


def context_assembly_timeout_seconds() -> float:
    """Wall-clock budget for the turn-start context-assembly background fetch (cards + recent +
    corpus consolidation, run concurrently with the instant ack). Env
    ``QAR_CONTEXT_ASSEMBLY_TIMEOUT_SECONDS`` (default 30.0, accepts a float); read fresh on every
    call so it can be tuned without a restart. A soft deadline slightly under this budget is
    threaded to the assembler via ``meta["assembly_deadline"]`` so a deadline-aware assembler
    (e.g. ``HybridContextAssembler``) returns whatever completed in time as a PARTIAL result
    (``AssembledContext.partial``) instead of blowing the whole budget. Only when not even a
    partial result lands in time does the collect below drop ALL fresh context for the turn --
    see the WARNING logged at the call site plus ``record_context_assembly_timeout`` for the
    counter this triggers.

    The default was raised from 5.0 to 15.0 (2026-09) after measuring real assembly latency on a
    live deployment: a warm assembler (card store + vector search + one downstream profile fetch)
    typically completes in well under 1s, but a recurring weekly burst of concurrent deep-run
    subprocess spawns (a reliability-probe batch, one worker started roughly every minute for
    several minutes) reliably pushed assembly past the old 5.0s budget -- hitting the soft
    deadline a dozen times across two such bursts, and at least once blowing the hard budget
    entirely (0 cards / 0 sources for that turn). 15.0 gives real headroom over that observed tail
    while staying tiny next to the overall per-turn answer budget (``QAR_ANSWER_TIMEOUT``, minutes)
    and the deep-run wall-clock timeout (``QAR_DEEP_TIMEOUT_SECONDS``, an hour); the common case is
    unaffected since it already returns in under a second.

    Raised again 15.0 -> 30.0 (2026-09-26, Joshua: "better for things to work than to not"). The
    budget is a safety net, sized for a slow day rather than a typical one: dropping a turn's
    context costs far more than waiting a few more seconds for it, and the instant ack already
    tells the user the turn has started. Typical assembly is well inside it (1-11s measured on a
    5,800-card store after the 2026-09-26 turn-start cost fixes); a timeout still warns loudly."""
    return core_settings().context_assembly_timeout_seconds


def with_assembly_deadline(meta: Optional[Dict[str, Any]]) -> Dict[str, Any]:
    """A COPY of ``meta`` carrying the soft ``assembly_deadline`` every bounded assembly passes.

    The deadline is a ``time.monotonic()`` timestamp slightly under ``context_assembly_timeout_seconds()``
    from now, so a deadline-aware assembler (e.g. ``HybridContextAssembler``) returns whatever its
    retrieval arms finished as a PARTIAL result before the caller's hard wait gives up on it.
    One definition for the turn-start prefetch and the deep run's per-goal assembly, so the two
    cannot drift apart. The caller's ``meta`` is never touched: a deadline left on a shared dict
    would bound every later unbounded read that reuses it."""
    hard_budget = context_assembly_timeout_seconds()
    soft_budget = max(hard_budget - 0.5, hard_budget * 0.5)
    return {**(meta or {}), "assembly_deadline": time.monotonic() + soft_budget}


context_assembly_timeout_lock = threading.Lock()


context_assembly_timeout_count = 0


def record_context_assembly_timeout() -> int:
    """Thread-safe increment of the process-wide context-assembly-timeout counter (module-level
    because assembly runs on a background executor thread per turn, and turns run concurrently).
    No metrics backend is wired in this repo, so this is the observable marker a consumer can
    poll/export; it is paired with a WARNING log at the call site, never silent. Returns the new
    total count."""
    global context_assembly_timeout_count
    with context_assembly_timeout_lock:
        context_assembly_timeout_count += 1
        return context_assembly_timeout_count
