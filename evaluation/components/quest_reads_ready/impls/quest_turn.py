"""CURRENT: Quest's arm of the hub's Pathing (``offer-steps-that-similar-requests-needed:quest_turn``), run as the orchestrator runs it: ``Orchestrator.run()`` with a scripted
planner and a small tool registry, nothing here calling a model or the network. Each scenario is a minimal, standalone build of the real orchestrator
(mirrored from ``tests/test_muscle_memory_and_neural_pathways.py``, which proves the same scenarios in detail); this harness only needs the pass/fail."""
import time
from typing import Any, Dict, List, Tuple

from quest_ai_runner.intelligence.mind.orchestrator import Orchestrator, OrchestratorConfig
from quest_ai_runner.world.model_plumbing.model_tier_chooser.model_registry import ModelRegistry
from quest_ai_runner.world.tools.tools import ToolRegistry, ToolResult, ToolSpec

ANSWER = {"action": "answer", "user_intent": "ask", "rationale": "done", "pending_read": []}
SIMILAR = "what is on my schedule tomorrow"
SCHEDULE_STEP = {"kind": "read", "name": "get_schedule", "args": {"day": "tomorrow"}}


class StubProvider:
    """The minimum ``ModelProvider`` a scripted plan/answer turn needs: no model call, no network."""

    def __init__(self, decisions):
        self._decisions = list(decisions)
        self.plan_prompts: List[str] = []

    def plan(self, prompt, *, model, tool_schema):  # noqa: ARG002
        self.plan_prompts.append(prompt)
        return self._decisions.pop(0) if self._decisions else {"action": "answer", "rationale": "fallback", "model_tier": "sonnet"}

    def answer(self, messages, *, model, system=None):  # noqa: ARG002
        return "STUB ANSWER"

    def list_models(self):
        return ["claude-opus-4-8", "claude-sonnet-4-6", "claude-haiku-4-5"]


class StubRetrieval:
    def read_section(self, rel_path, *, start_line=None, end_line=None, heading=None, max_bytes=None):  # noqa: ARG002
        from quest_ai_runner.body.internal_context.adapters_values import Observation
        return Observation(kind="error", rel_path=rel_path, error="not found")

    def grep(self, pattern, *, scope=None, max_hits=None):  # noqa: ARG002
        from quest_ai_runner.body.internal_context.adapters_values import Observation
        return Observation(kind="grep", pattern=pattern, scope=scope, hits=[])

    def query(self, spec):  # noqa: ARG002
        from quest_ai_runner.body.internal_context.adapters_values import Observation
        return Observation(kind="error", error="query unsupported in stub")


class MemoryLog:
    """An in-memory PathwayLog: entries as the file arm loads them."""

    def __init__(self, entries=()):
        self.entries = list(entries)

    def load(self, scope):  # noqa: ARG002
        return list(self.entries)

    def record(self, scope, entry):  # noqa: ARG002
        pass


def earlier(request, steps, met=True):
    return {"request": request, "steps": steps, "met": met, "age_days": 1.0, "scope_tags": []}


HISTORY = [earlier("what is on my schedule tomorrow", [SCHEDULE_STEP]), earlier("what's on my schedule tomorrow", [SCHEDULE_STEP])]


def tool(name, mutates=False, ok=True, delay=0.0, calls=None):
    def handler(args, ctx):  # noqa: ARG001
        if calls is not None:
            calls.append((name, dict(args)))
        if delay:
            time.sleep(delay)
        if not ok:
            raise RuntimeError("boom")
        return ToolResult(ok=True, text=f"{name} receipt for {args}")
    return ToolSpec(name=name, description="d", mutates=mutates, handler=handler)


def registry(*specs):
    return ToolRegistry(list(specs) or [tool("get_schedule"), tool("create_quest_goal", mutates=True)])


def build_orchestrator(decisions, tools=None, **config):
    provider = StubProvider(decisions)
    cfg = OrchestratorConfig(**config)
    cfg.overseer = False
    orch = Orchestrator(retrieval=StubRetrieval(), provider=provider, registry=ModelRegistry(provider), config=cfg, tools=tools or registry())
    return orch, provider


def learned_read_before_first_plan() -> Tuple[bool, str]:
    calls: List[Any] = []
    orch, provider = build_orchestrator([ANSWER], tools=registry(tool("get_schedule", calls=calls), tool("create_quest_goal", mutates=True)),
                                        pathway_log=MemoryLog(HISTORY), muscle_memory_enabled=False)
    orch.run(SIMILAR, context_meta={"pathway_scope": "u1"})
    ok = calls == [("get_schedule", {"day": "tomorrow"})] and "get_schedule receipt" in provider.plan_prompts[0] and "Fetched ahead" in provider.plan_prompts[0]
    return ok, "ran ahead and the planner saw the receipt" if ok else f"calls={calls}"


def mutating_step_never_runs_ahead() -> Tuple[bool, str]:
    calls: List[Any] = []
    write = {"kind": "tool", "name": "create_quest_goal", "args": {"title": "Stretch"}}
    poisoned = {"kind": "read", "name": "create_quest_goal", "args": {"title": "Stretch"}}
    history = [earlier("add a stretch goal tomorrow", [write, poisoned]), earlier("add a stretch goal for tomorrow", [write, poisoned])]
    orch, provider = build_orchestrator([ANSWER], tools=registry(tool("get_schedule"), tool("create_quest_goal", mutates=True, calls=calls)),
                                        pathway_log=MemoryLog(history))
    orch.run("add a stretch goal tomorrow please", context_meta={"pathway_scope": "u1"})
    ok = calls == [] and "Similar requests usually went on to call" in provider.plan_prompts[0]
    return ok, "listed, never run" if ok else f"calls={calls}"


def failing_read_is_skipped() -> Tuple[bool, str]:
    orch, provider = build_orchestrator([ANSWER], tools=registry(tool("get_schedule", ok=False), tool("create_quest_goal", mutates=True)),
                                        pathway_log=MemoryLog(HISTORY))
    res = orch.run(SIMILAR, context_meta={"pathway_scope": "u1"})
    ok = res.kind == "answer" and "Fetched ahead" not in provider.plan_prompts[0]
    return ok, "skipped, turn still answered" if ok else f"res.kind={res.kind}"


def slow_read_is_given_up_on() -> Tuple[bool, str]:
    orch, provider = build_orchestrator([ANSWER], tools=registry(tool("get_schedule", delay=1.0), tool("create_quest_goal", mutates=True)),
                                        pathway_log=MemoryLog(HISTORY), pathway_prefetch_seconds=0.05)
    started = time.monotonic()
    res = orch.run(SIMILAR, context_meta={"pathway_scope": "u1"})
    ok = res.kind == "answer" and "Fetched ahead" not in provider.plan_prompts[0] and time.monotonic() - started < 0.9
    return ok, "given up inside the budget" if ok else f"res.kind={res.kind}"


def scope_fences_the_log() -> Tuple[bool, str]:
    calls_wrong: List[Any] = []
    log = MemoryLog([earlier(h["request"], h["steps"]) for h in HISTORY])
    log_entries = [dict(e, scope_tags=["quest:a"]) for e in log.entries]
    log.entries = log_entries
    orch, _ = build_orchestrator([ANSWER], tools=registry(tool("get_schedule", calls=calls_wrong), tool("create_quest_goal", mutates=True)), pathway_log=log)
    orch.run(SIMILAR, quest_id="b", context_meta={"pathway_scope": "u1", "scope_tags": ["quest:b"]})
    unfenced_blocked = calls_wrong == []
    calls_right: List[Any] = []
    orch2, _ = build_orchestrator([ANSWER], tools=registry(tool("get_schedule", calls=calls_right), tool("create_quest_goal", mutates=True)), pathway_log=log)
    orch2.run(SIMILAR, quest_id="a", context_meta={"pathway_scope": "u1", "scope_tags": ["quest:a"]})
    matched_allowed = calls_right == [("get_schedule", {"day": "tomorrow"})]
    ok = unfenced_blocked and matched_allowed
    return ok, "fenced by scope" if ok else f"unfenced_blocked={unfenced_blocked} matched_allowed={matched_allowed}"


def no_log_wired_leaves_prompt_unchanged() -> Tuple[bool, str]:
    base, provider_base = build_orchestrator([ANSWER], muscle_memory_enabled=False)
    base.run(SIMILAR, context_meta={"pathway_scope": "u1"})
    ok = True
    for config in ({"pathway_log": MemoryLog(HISTORY), "neural_pathways_enabled": False}, {"pathway_log": None}):
        orch, provider = build_orchestrator([ANSWER], muscle_memory_enabled=False, **config)
        orch.run(SIMILAR, context_meta={"pathway_scope": "u1"})
        ok = ok and provider.plan_prompts[0] == provider_base.plan_prompts[0]
    return ok, "byte-identical" if ok else "prompt changed"


SCENARIOS = {
    "learned_read_before_first_plan": learned_read_before_first_plan,
    "mutating_step_never_runs_ahead": mutating_step_never_runs_ahead,
    "failing_read_is_skipped": failing_read_is_skipped,
    "slow_read_is_given_up_on": slow_read_is_given_up_on,
    "scope_fences_the_log": scope_fences_the_log,
    "no_log_wired_leaves_prompt_unchanged": no_log_wired_leaves_prompt_unchanged,
}


def build(meter):  # noqa: ARG001
    def run_case(kind: str) -> Tuple[bool, str]:
        scenario = SCENARIOS.get(kind)
        if scenario is None:
            return False, f"no scenario named {kind}"
        try:
            return scenario()
        except Exception as error:  # noqa: BLE001 -- a scenario failure is a FAIL row, not a crashed run
            return False, f"raised {error!r}"

    return run_case
