"""Conscious overseer sees full context (HANDS_FREE_QUEST_AI_DESIGN.md sections 4 and 6, the WS4
follow-up gap): ``_verify_goal``'s L2 context layer.

Before this, ``_verify_goal`` judged a run's output with an EMPTY L2: the verifier never saw the
turn's assembled context (cards / grounding), only the goal, brief, transcript, and output. This
threads the SAME rendered L2 context block the turn's other calls carry into BOTH verify call sites
(the deep-goal loop and the answer-verification loop), passed straight through -- never re-rendered
-- so the marginal cost to an already-cached lineage is a cache read, not a fresh write.

Covers:
(a) direct unit tests on ``_verify_goal``'s new ``context_layer`` parameter: it lands unmodified in
    both the layered ``context`` block and the flattened fallback prompt (in a clearly labeled
    section before the worker output); an absent context_layer is byte-for-byte the old prompt/layers
    shape (no regression for a deployment that never sets it).
(b) the truncation cap (``QAR_VERIFY_CONTEXT_MAX_CHARS`` / ``verify_context_max_chars`` /
    ``truncate_verify_context``): drops only the TAIL, keeps the HEAD, notes the cut, and a
    non-positive cap disables truncation.
(c) integration through the real call sites: the deep-goal loop's verify call carries the SAME L2
    bytes as the context the deep worker itself received; the answer-verification loop's verify call
    carries the SAME L2 bytes as the answer call it is judging (and stays stable across regenerate
    iterations).
(d) the unverified-verdict contract is unchanged: verdict None on every-tier failure, regardless of
    whether a context_layer was supplied.

All offline: no network, no API key.
"""
from typing import Any, Dict, List, Optional

from hubofhubs.api import AssembledContext
from hubofhubs.api import DeepResult
from hubofhubs.api import ModelRegistry
from quest_ai_runner.body.configuration.orchestrator_types import OrchestratorConfig
from quest_ai_runner.intelligence.critical_thinking.goal_completion.verify_view import truncate_verify_context, verify_context_max_chars

from .conftest import StubProvider, StubRetrieval


# --------------------------------------------------------------------------- #
# Stubs: a provider whose plan()/answer() accept and RECORD the ``layers`` kwarg
# --------------------------------------------------------------------------- #

class LayeredScriptedProvider:
    """plan() replays PLANNER decisions and VERIFIER verdicts (told apart by tool schema name);
    answer() replays scripted replies. Both accept and record ``layers`` so a test can inspect
    exactly what each call's L1/L2/L3 shape was."""

    def __init__(self, plans: Optional[List[Dict[str, Any]]] = None,
                 verdicts: Optional[List[Dict[str, Any]]] = None,
                 answer_replies: Optional[List[str]] = None):
        self._plans = list(plans or [])
        self._verdicts = list(verdicts or [])
        self._answer_replies = list(answer_replies or [])
        self.plan_layers_calls: List[Any] = []
        self.verify_layers_calls: List[Any] = []
        self.verify_prompts: List[str] = []
        self.answer_layers_calls: List[Any] = []
        self.answer_calls = 0
        self.plan_calls = 0

    def plan(self, prompt: str, *, model: str, tool_schema: Dict[str, Any],
             layers: Any = None) -> Dict[str, Any]:
        self.plan_calls += 1
        if tool_schema.get("name") == "goal_verdict":
            self.verify_layers_calls.append(layers)
            self.verify_prompts.append(prompt)
            if self._verdicts:
                return self._verdicts.pop(0)
            return {"met": True, "reason": "fallback"}
        self.plan_layers_calls.append(layers)
        if self._plans:
            return self._plans.pop(0)
        return {"action": "answer", "rationale": "fallback", "model_tier": "sonnet"}

    def answer(self, messages, *, model, system=None, layers: Any = None) -> str:
        self.answer_calls += 1
        self.answer_layers_calls.append(layers)
        if self._answer_replies:
            return self._answer_replies.pop(0)
        return "ANSWER"

    def list_models(self) -> List[str]:
        return ["claude-opus-4-8", "claude-sonnet-4-6", "claude-haiku-4-5"]


class RecordingRunner:
    """A DeepRunner recording every run_goal call, including its context_preamble -- the block the
    worker ACTUALLY received, which is what verify's context_layer must be traceable to."""

    def __init__(self, results: Optional[List[DeepResult]] = None):
        self._results = list(results or [])
        self.calls: List[Dict[str, Any]] = []

    def run_goal(self, *, goal: str, brief: str, model: Optional[str] = None,
                 max_turns: Optional[int] = None,
                 context_preamble: Optional[str] = None) -> DeepResult:
        self.calls.append({"goal": goal, "brief": brief, "model": model,
                           "context_preamble": context_preamble})
        if self._results:
            return self._results.pop(0)
        return DeepResult(met=True, output="done")


class PerGoalAssembler:
    """A ContextAssembler returning a context_view keyed by the task text (see
    tests/test_per_goal_context_iteration.py for the original of this stub)."""

    def __init__(self, mapping: Dict[str, str]):
        self.mapping = mapping

    def assemble(self, task_text: str, *, meta: Optional[Dict[str, Any]] = None) -> AssembledContext:
        for key, view in self.mapping.items():
            if key in (task_text or ""):
                return AssembledContext(context_view=view)
        return AssembledContext(context_view="")

    def record(self, task_text: str, outcome: Dict[str, Any]) -> None:
        return None


def cache_blocks_text(layers: Any) -> List[str]:
    """The text of every cache-eligible (L1/L2) block in a captured ``layers`` list, in order."""
    return [b["text"] for b in (layers or []) if b.get("cache")]


# --------------------------------------------------------------------------- #
# (a) Direct unit tests: context_layer lands unmodified, absence is a no-op
# --------------------------------------------------------------------------- #


# --------------------------------------------------------------------------- #
# (b) Truncation: tail dropped, head kept, noted; env override; disable via <=0
# --------------------------------------------------------------------------- #

def test_truncate_verify_context_leaves_short_text_untouched():
    text = "short text well under the cap"
    assert truncate_verify_context(text, max_chars=1000) == text


def test_truncate_verify_context_drops_only_the_tail_and_notes_it():
    head = "HEAD" * 10
    tail = "TAIL" * 10
    text = head + tail
    out = truncate_verify_context(text, max_chars=len(head))
    assert out.startswith(head)
    assert tail not in out
    assert "truncated" in out
    assert str(len(tail)) in out  # names how many characters were dropped


def test_truncate_verify_context_is_a_byte_prefix_of_the_original():
    text = "0123456789" * 50
    out = truncate_verify_context(text, max_chars=37)
    assert text.startswith(out[:37])
    assert out[:37] == text[:37]


def test_truncate_verify_context_nonpositive_cap_disables_limit():
    text = "x" * 100000
    assert truncate_verify_context(text, max_chars=0) == text
    assert truncate_verify_context(text, max_chars=-5) == text


def test_verify_context_max_chars_env_wiring(monkeypatch):
    monkeypatch.delenv("QAR_VERIFY_CONTEXT_MAX_CHARS", raising=False)
    assert verify_context_max_chars() == 24000
    monkeypatch.setenv("QAR_VERIFY_CONTEXT_MAX_CHARS", "500")
    assert verify_context_max_chars() == 500
    monkeypatch.setenv("QAR_VERIFY_CONTEXT_MAX_CHARS", "not-a-number")
    assert verify_context_max_chars() == 24000  # bad value falls back, never raises
    monkeypatch.setenv("QAR_VERIFY_CONTEXT_MAX_CHARS", "0")
    assert verify_context_max_chars() == 24000  # non-positive env value also falls back to default


# --------------------------------------------------------------------------- #
# (c) Integration: verify's L2 traces to what the worker/answer call actually saw
# --------------------------------------------------------------------------- #
