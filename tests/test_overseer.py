"""Minimal-intervention OVERSEER: digest builder, the five signals, and the wiring in run().

Offline, no network. Follows tests/test_orchestrator.py's StubProvider/StubRetrieval pattern; the
stub subclasses that split planner vs overseer calls are defined LOCALLY here (conftest.py is not
touched). The overseer resolves its own model and (via a single-provider ModelRegistry) shares the
provider with the planner, so a local StubProvider subclass routes plan() calls to a separate
overseer queue by detecting the overseer prompt.

Many tests below pass ``overseer_gate_spend_fraction=0.0`` to make hook A's Fix-12 cheap pre-filter
gate PERMISSIVE (it always says "worth a look" once ANY time has elapsed, which is always true by
the time hook A's submit site runs), so tests about redirect/answer_now/escalate mechanics are not
entangled with the gate's own behavior. The gate itself is tested separately, with DEFAULT settings,
further down.
"""
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from typing import Any, Dict, List, Optional

from hubofhubs.api import ProgressEvent
from hubofhubs.api import EVENT_OVERSEER, EVENT_PLAN, Mode
from quest_ai_runner.consciousness.terminal.adapters_sinks import MilestoneSink
from hubofhubs.api import ModelRegistry
from quest_ai_runner.body.configuration.orchestrator_types import OrchestratorConfig

from .conftest import StubDeepRunner, StubEscalation, StubProvider, StubRetrieval


# The marker that identifies an overseer plan() call (the prompt is the OVERSEER_PROMPT).
_OVERSEER_MARK = "OVERSEER"

# A permissive gate config: always lets hook A submit (see module docstring).
_PERMISSIVE_GATE = dict(overseer_gate_spend_fraction=0.0)


class OverseerStubProvider(StubProvider):
    """StubProvider that routes plan() calls: overseer prompts draw from ``overseer_signals``,
    everything else from the normal ``decisions`` queue. Tracks how many overseer calls happened."""

    def __init__(self, decisions: List[Dict[str, Any]], *,
                 overseer_signals: Optional[List[Dict[str, Any]]] = None,
                 answer_text: str = "STUB ANSWER"):
        super().__init__(decisions, answer_text=answer_text)
        self._overseer_signals = list(overseer_signals or [])
        self.overseer_calls = 0

    def plan(self, prompt: str, *, model: str, tool_schema: Dict[str, Any]) -> Dict[str, Any]:
        if _OVERSEER_MARK in prompt and "minimal-intervention" in prompt.lower():
            self.overseer_calls += 1
            if self._overseer_signals:
                return self._overseer_signals.pop(0)
            return {"signal": "proceed"}
        return super().plan(prompt, model=model, tool_schema=tool_schema)


class RaisingOverseerProvider(StubProvider):
    """Like OverseerStubProvider but the overseer plan() call RAISES, to prove it degrades to
    proceed and the run still completes."""

    def __init__(self, decisions: List[Dict[str, Any]], answer_text: str = "STUB ANSWER"):
        super().__init__(decisions, answer_text=answer_text)
        self.overseer_calls = 0

    def plan(self, prompt: str, *, model: str, tool_schema: Dict[str, Any]) -> Dict[str, Any]:
        if _OVERSEER_MARK in prompt and "minimal-intervention" in prompt.lower():
            self.overseer_calls += 1
            raise RuntimeError("overseer provider blew up")
        return super().plan(prompt, model=model, tool_schema=tool_schema)


def _events(sink_events: List[ProgressEvent]) -> List[str]:
    return [e.type for e in sink_events]


class _CaptureSink:
    def __init__(self):
        self.events: List[ProgressEvent] = []

    def update(self, event: ProgressEvent, mode: Mode) -> None:
        self.events.append(event)


# ---------------------------------------------------------------------------
# (a) overseer=False -> zero overseer calls and identical event stream to baseline.
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# (b) proceed is a no-op but still emits EVENT_OVERSEER with signal proceed.
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# (c) redirect injects "COURSE CORRECTION: <hint>" into the NEXT planner prompt.
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# (d) answer_now short-circuits a read-looping planner -> exit_reason overseer_answer_now.
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# (e) escalate_deep forces deep with a stub deep runner -> exit_reason overseer_escalated_deep.
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# (e2) Fix 2: escalate_human routes through confirm/decision-request, NOT deep execution.
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# (f) an overseer call that raises degrades to proceed and the run completes.
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# (g) overseer_max_signals=1 -> exactly one overseer call across a multi-step run.
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# (h) build_digest respects the char budget, includes pass + token counts, excludes full bodies.
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# Fix 1 (item 1): the em-dash INSTRUCTION was removed from OVERSEER_PROMPT; the AUTHORED prompt
# text itself must still never contain a literal em dash (repo-wide copy convention).
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# (i) EVENT_OVERSEER passes through a MilestoneSink (BACKGROUND); EVENT_PLAN does not.
# ---------------------------------------------------------------------------

def test_overseer_event_surfaces_in_milestone_sink_but_plan_does_not():
    seen_overseer: List[ProgressEvent] = []
    sink = MilestoneSink(on_overseer=lambda e: seen_overseer.append(e))
    # EVENT_PLAN is chatter — dropped by a MilestoneSink.
    sink.update(ProgressEvent(type=EVENT_PLAN, action="read", step=1), Mode.BACKGROUND)
    assert seen_overseer == []
    # EVENT_OVERSEER always surfaces — forwarded to on_overseer.
    sink.update(ProgressEvent(type=EVENT_OVERSEER, step=1,
                              data={"signal": "redirect", "hint": "h"}), Mode.BACKGROUND)
    assert len(seen_overseer) == 1
    assert seen_overseer[0].data.get("signal") == "redirect"


# ---------------------------------------------------------------------------
# (j) Fix 2 (relabel) + Fix 3->QUALITY BAR: the read-budget line is unambiguous, and the QUALITY
#     BAR line appears only when quality_standards is provided.
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# Fix 4 (corrected): CURRENT USER REQUEST always shows the RAW user_message verbatim; RESOLVED AS
# is an ADDITIONAL line only when goal_condition differs, never a silent replacement.
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# Fix 5a: RECENT CONVERSATION section + the dedup-against-current-request helper.
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# Fix 7: PRIOR ESCALATIONS THIS CONVERSATION section + its formatting helper.
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# Fix 5b: OPERATIONS THIS TURN — numbered, kind-tagged, reflects the TRUE total.
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# Fix 8: truncation order — PASS/CURRENT PLAN/RATIONALE/SPEND/TIME/AGENT'S READ BUDGET always
# survive even when the sheddable "history" sections (RECENT CONVERSATION, OPERATIONS THIS TURN)
# are huge and the overall char_budget is tight.
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# Fix 1: the overseer consult is NON-BLOCKING. Submitting returns immediately even while the
# provider call is still running, and a late-resolving signal is applied on a later poll.
# ---------------------------------------------------------------------------

class _BlockingOverseerProvider(StubProvider):
    """Overseer plan() blocks on ``release`` so a test can prove the SUBMIT caller returns before
    the provider call completes, and that a later poll picks the signal up once it resolves."""

    def __init__(self, signal: str = "answer_now", reason: str = "resolved after blocking"):
        super().__init__(decisions=[])
        self.release = threading.Event()
        self.started = threading.Event()
        self.finished = threading.Event()
        self._signal = signal
        self._reason = reason

    def plan(self, prompt: str, *, model: str, tool_schema: Dict[str, Any]) -> Dict[str, Any]:
        if _OVERSEER_MARK in prompt and "minimal-intervention" in prompt.lower():
            self.started.set()
            self.release.wait(timeout=5)
            self.finished.set()
            return {"signal": self._signal, "reason": self._reason}
        return super().plan(prompt, model=model, tool_schema=tool_schema)


# ---------------------------------------------------------------------------
# Hook B waits a SMALL BOUNDED amount and no more. Fix 11 made it fully non-blocking, which removed
# its authority (no provider call resolves in 0.0s, so the draft always won the race). It now waits
# ``overseer_answer_checkpoint_timeout_seconds``: long enough for a quick judge to correct the same
# answer it is judging, short enough that a slow one still ships the draft and finishes in the
# background (raising a real decision-request via the escalation sink for a late escalate_human).
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# Fix 12: cheap, non-LLM pre-filter gate for hook A.
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# Degraded-consult fallback: a failed/unusable consult at the overseer tier retries ONCE at the
# planner tier inside the same background worker, so a deployment whose overseer tier resolves to
# an unservable model does not end up with a permanently silent overseer that looks healthy.
# ---------------------------------------------------------------------------

class TierRoutedOverseerProvider(StubProvider):
    """Overseer plan() calls RAISE at ``fail_model`` and return ``fallback_raw`` at any other
    model; records the model of every overseer consult in order."""

    def __init__(self, fail_model: str, fallback_raw: Dict[str, Any]):
        super().__init__(decisions=[])
        self.fail_model = fail_model
        self.fallback_raw = fallback_raw
        self.overseer_models: List[str] = []

    def plan(self, prompt: str, *, model: str, tool_schema: Dict[str, Any]) -> Dict[str, Any]:
        if _OVERSEER_MARK in prompt and "minimal-intervention" in prompt.lower():
            self.overseer_models.append(model)
            if model == self.fail_model:
                raise RuntimeError(f"cannot serve {model}")
            return dict(self.fallback_raw)
        return super().plan(prompt, model=model, tool_schema=tool_schema)
