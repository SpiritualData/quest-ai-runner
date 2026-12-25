"""Core loop: plan -> read -> re-plan -> answer, plus deep / confirm / cap fallback."""
from typing import Any, Dict, List

from hubofhubs.api import ModelRegistry
from quest_ai_runner.body.configuration.orchestrator_types import OrchestratorConfig

from quest_ai_runner.world.model_plumbing.model_tier_chooser.call_roles import tier_for_call
from .conftest import StubDeepRunner, StubEscalation, StubProvider, StubRetrieval


class PerGoalDeepRunner:
    """A deep runner that returns a DIFFERENT, pre-scripted ``DeepResult`` per goal name, and
    records every goal it was actually invoked for -- used to prove a sibling subtask was (or
    was not) run at all once another subtask of the same fan-out parked on a human decision."""

    def __init__(self, results: Dict[str, Any]):
        self.results = results
        self.calls: List[str] = []

    def run_goal(self, *, goal, brief, model=None, max_turns=None):
        self.calls.append(goal)
        return self.results[goal]


class IsSubgoalCapturingDeepRunner:
    """A deep runner whose ``run_goal`` accepts ``is_subgoal`` and records it per call -- used to
    prove a consumer (e.g. quest-backend's QuestCommandRunner) can tell a fan-out subtask apart
    from a single-goal run without reading any model-generated text (hard rule #3)."""

    def __init__(self):
        self.calls: List[Dict[str, Any]] = []

    def run_goal(self, *, goal, brief, model=None, max_turns=None, is_subgoal=None):
        from hubofhubs.api import DeepResult
        self.calls.append({"goal": goal, "is_subgoal": is_subgoal})
        return DeepResult(met=True, output=f"did {goal}")


class _EmptyRetrieval:
    """A retrieval adapter whose reads/greps yield NOTHING (no observation at all), so a
    capped loop with no usable gather escalates to a deep run."""
    def read_section(self, *a, **k):
        return None
    def grep(self, *a, **k):
        return None
    def query(self, spec):
        return None


class _GCard:
    def __init__(self, id, title, relevance, body):
        self.id, self.title, self.relevance, self.body = id, title, relevance, body


class _StubGuidance:
    """Minimal GuidanceProvider: select() returns fixed quality-standard cards."""
    def __init__(self, cards):
        self._cards = cards

    def select(self, message, *, team_id=None, org_id=None, limit=3):
        return self._cards


def test_verify_goal_prompt_rejects_future_intent():
    # The VERIFY_GOAL_PROMPT must explicitly instruct the verifier that future-intent language
    # ("Let me check", "I'm pulling up", etc.) is met=false.
    from quest_ai_runner.self.integrity.prompts.auxiliary_prompts import VERIFY_GOAL_PROMPT
    assert "Let me check" in VERIFY_GOAL_PROMPT
    assert "pulling" in VERIFY_GOAL_PROMPT  # "I'm pulling up" may wrap
    assert "Future intent is NOT a result" in VERIFY_GOAL_PROMPT
    assert "met=false" in VERIFY_GOAL_PROMPT


class _TokenDeepRunner:
    """A deep runner that records the model used per call and reports a fixed token count, so the
    model-ladder escalation and the token budget can be asserted."""
    def __init__(self, tokens=1000):
        self.calls = []
        self._tokens = tokens

    def run_goal(self, *, goal, brief, model=None, max_turns=None):
        from hubofhubs.api import DeepResult
        self.calls.append({"goal": goal, "brief": brief, "model": model})
        return DeepResult(met=True, output="attempted", tokens=self._tokens)


class _RunIdCapturingDeepRunner:
    """A deep runner whose ``run_goal`` accepts ``run_id`` and records it per call, so a test can
    assert the orchestrator passes the SAME id across retries of one subgoal."""
    def __init__(self, met: bool = True, output: str = "attempted"):
        self._met = met
        self._output = output
        self.calls: List[Dict[str, Any]] = []

    def run_goal(self, *, goal, brief, model=None, max_turns=None, run_id=None):
        from hubofhubs.api import DeepResult
        self.calls.append({"goal": goal, "brief": brief, "model": model, "run_id": run_id})
        return DeepResult(met=self._met, output=self._output)


# --- per-step planner-view leaning (compress older gathered) --------------------------------

def _read_obs(path: str, body: str) -> dict:
    return {"kind": "read", "rel_path": path, "locator": "head", "text": body}


# --- cross-step repeat-context leaning (abbreviate unchanged transcript + context_view) ----------

_TRANSCRIPT = "USER: earlier thing\nASSISTANT: earlier reply\nUSER: TRANSCRIPT-TAIL-MARKER"
# A sentinel, not prose: the planner prompt's own static note now talks about the latest
# message taking priority, so a natural-language marker here would match that too.
_CONTEXT = "CONTEXT-MARKER: a long static context block that locates lots of content"


def _read_then_answer_provider():
    return StubProvider(decisions=[
        {"action": "read", "reads": [{"rel_path": "f.md"}], "rationale": "read"},
        {"action": "answer", "rationale": "answer"},
    ])


# --- direct follow-up: answer from the transcript instead of re-searching ------------------------


# ---------------------------------------------------------------------------
# Per-run model hint (model_hint= kwarg on run / run_stream).
# ---------------------------------------------------------------------------

class _ModelCapturingProvider(StubProvider):
    """StubProvider that records the exact model id passed to plan() and answer()."""
    def __init__(self, decisions):
        super().__init__(decisions)
        self.answer_models: list = []
        self.plan_models: list = []

    def plan(self, prompt, *, model, tool_schema):
        self.plan_models.append(model)
        return super().plan(prompt, model=model, tool_schema=tool_schema)

    def answer(self, messages, *, model, system=None):
        if not any("WHAT THE REQUEST ASKS FOR" in str(m.get("content", "")) for m in messages):      # the critical data check's own judgement is not one of the turn's answers
            self.answer_models.append(model)
        return super().answer(messages, model=model, system=system)


# --- attachments threading (multimodal) -------------------------------------

class _AttachmentCapturingProvider(StubProvider):
    """Captures the planner prompts and the final answer message content (incl. list/native
    blocks). Its answer() handles BOTH a string content and a content-block LIST."""

    def __init__(self, decisions, models=None):
        super().__init__(decisions, models=models)
        self.answer_contents = []

    def answer(self, messages, *, model, system=None):
        if any("WHAT THE REQUEST ASKS FOR" in str(m.get("content", "")) for m in messages):      # the critical data check's own judgement is not the turn's answer
            return '{"answers_request": true, "missing": ""}'
        self.answer_calls += 1
        self.last_answer_messages = messages
        self.answer_contents = [m.get("content") for m in messages]
        return "ANSWER"


def _png_attachment():
    return {"filename": "chart.png", "mime_type": "image/png",
            "data": b"\x89PNG\r\n\x1a\n fake", "kind": "image"}


# --- narration / instant-ack beat contract --------------------------------------------------

class _CapturingSink:
    """A minimal ProgressSink that records every event the orchestrator emits."""

    def __init__(self):
        self.events = []

    def update(self, event, mode):
        self.events.append(event)


# ---------------------------------------------------------------------------
# Cooperative mid-run cancellation (``cancel_check``).
# ---------------------------------------------------------------------------


# --- WS1 reliability floor: loud, configurable timeouts -----------------------------------

class _SlowRetrieval:
    """A RetrievalAdapter where reading ``slow.md`` blocks past the configured per-op timeout;
    every other path (grep/query, other paths) resolves immediately."""

    def __init__(self, delay: float, files: Dict[str, str]):
        import time as _t
        self._time = _t
        self.delay = delay
        self.files = files

    def read_section(self, rel_path, *, start_line=None, end_line=None, heading=None, max_bytes=None):
        from quest_ai_runner.body.internal_context.adapters_values import Observation
        if rel_path == "slow.md":
            self._time.sleep(self.delay)
        if rel_path not in self.files:
            return Observation(kind="error", rel_path=rel_path, error="not found")
        return Observation(kind="read", rel_path=rel_path, locator="head", text=self.files[rel_path])

    def grep(self, pattern, *, scope=None, max_hits=None):
        from quest_ai_runner.body.internal_context.adapters_values import Observation
        return Observation(kind="grep", pattern=pattern, hits=[])

    def query(self, spec):
        from quest_ai_runner.body.internal_context.adapters_values import Observation
        return Observation(kind="error", error="query unsupported in stub")


class _FlakyOnceRetrieval:
    """Slow on the FIRST call to ``flaky.md`` (past the per-op timeout), fast on every call after
    -- the 2026-09-14 incident's actual shape: a transient stall (an index rebuild racing the turn
    for disk/CPU), not a permanently broken read."""

    def __init__(self, delay: float, files: Dict[str, str]):
        import time as _t
        self._time = _t
        self.delay = delay
        self.files = files
        self.calls: Dict[str, int] = {}

    def read_section(self, rel_path, *, start_line=None, end_line=None, heading=None, max_bytes=None):
        from quest_ai_runner.body.internal_context.adapters_values import Observation
        n = self.calls[rel_path] = self.calls.get(rel_path, 0) + 1
        if rel_path == "flaky.md" and n == 1:
            self._time.sleep(self.delay)
        if rel_path not in self.files:
            return Observation(kind="error", rel_path=rel_path, error="not found")
        return Observation(kind="read", rel_path=rel_path, locator="head", text=self.files[rel_path])

    def grep(self, pattern, *, scope=None, max_hits=None):
        from quest_ai_runner.body.internal_context.adapters_values import Observation
        return Observation(kind="grep", pattern=pattern, hits=[])

    def query(self, spec):
        from quest_ai_runner.body.internal_context.adapters_values import Observation
        return Observation(kind="error", error="query unsupported in stub")


# ---------------------------------------------------------------------------
# deferred_deep wording: the words must match the configured mechanism (inline vs queued).
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# Deferred hand-off (queued deployments): the dormant DeepResult.deferred contract, active.
# ---------------------------------------------------------------------------


class FixedResultDeepRunner:
    """A deep runner that returns one pre-built ``DeepResult`` (any fields) for every goal."""

    def __init__(self, result):
        self.result = result
        self.calls: List[str] = []

    def run_goal(self, *, goal, brief, model=None, max_turns=None):
        self.calls.append(goal)
        return self.result


# ---------------------------------------------------------------------------
# Deferred hand-off: the honesty edges. A queued deployment may be MISCONFIGURED (no runner under
# the reserved key, a runner that lies about its enqueue, a classifier reaching for the reserved
# key) and the reply must still describe what really happened this turn.
# ---------------------------------------------------------------------------

def _all_answer_prompts(provider) -> str:
    """Every answer() prompt the provider saw this run, joined (not just the last one)."""
    return "\n".join(
        (m["content"] if isinstance(m["content"], str) else str(m["content"]))
        for msgs in provider.all_answer_messages for m in msgs)


# ---------------------------------------------------------------------------
# Cross-turn narration memory (``prior_narration`` / ``OrchestratorResult.narration_said``).
# ---------------------------------------------------------------------------
