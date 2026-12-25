"""Offline tests: first-person words copied from a record, a general question answered from the question alone with no context assembled,
unrelated figures, the re-plan cap, the process cache of assemblies and the rep profile read in parallel with the assembly."""
import time
from typing import Any, Dict, List, Optional

from hubofhubs.api import AssembledContext, Mode

from .conftest import StubProvider, StubRetrieval
from .explanation_support import RecordingSink
from quest_ai_runner.body.internal_context.adapters_values import PlanDecision
from quest_ai_runner.body.configuration.orchestrator_types import OrchestratorConfig
from quest_ai_runner.intelligence.subconscious.context_retriever.cached_context_assembler import CachedContextAssembler
from quest_ai_runner.intelligence.subconscious.context_retriever.rep_context_assembler import RepContextAssembler
from hubofhubs.api import ModelRegistry

NOTE = "Two email campaigns are ready and awaiting my preview before they go out."


class GeneralProvider(StubProvider):
    def __init__(self):
        super().__init__(decisions=[{"action": "read", "reads": [{"rel_path": "n.md"}], "rationale": "must not run"}])
        self.writer_prompts: List[str] = []
        self.planner_calls = 0

    def plan(self, prompt, *, model, tool_schema):
        self.planner_calls += 1
        return super().plan(prompt, model=model, tool_schema=tool_schema)

    def answer(self, messages, *, model=None, system=None):
        text = "\n".join(str(m.get("content")) for m in messages) + (system or "")
        if "request analyser" in text:
            return 'What a quest is.\n{"needs_records": false}'
        self.writer_prompts.append(text)
        return "A quest is a goal you pursue with milestones."


class CountingAssembler:
    def __init__(self):
        self.calls = 0

    def assemble(self, task_text, *, meta=None):
        self.calls += 1
        return AssembledContext(context_view="GOALS: you have two overdue goals")


def test_the_process_cache_serves_an_identical_request_and_forgets_on_a_record():
    clock = [0.0]
    inner = CountingAssembler()
    cached = CachedContextAssembler(inner, ttl=60, clock=lambda: clock[0])
    meta = {"scope_tags": ["q1"], "assembly_deadline": 1.0}
    cached.assemble("same question", meta=meta)
    cached.assemble("same question", meta={"scope_tags": ["q1"], "assembly_deadline": 99.0})
    assert inner.calls == 1                                          # the deadline is not part of the key
    cached.assemble("same question", meta={"scope_tags": ["q2"]})
    assert inner.calls == 2                                          # another scope is another request
    clock[0] = 61.0
    cached.assemble("same question", meta=meta)
    assert inner.calls == 3                                          # past the window
    inner.record = lambda *a, **k: None
    cached.record("same question", {})
    cached.assemble("same question", meta=meta)
    assert inner.calls == 4                                          # a record clears the memory


def test_the_rep_profile_is_read_while_the_inner_assembler_works():
    class Slow:
        def assemble(self, text, *, meta=None):
            time.sleep(0.3)
            return AssembledContext(context_view="inner")

    class Client:
        def get_ai_profile(self, user_id, team_id=""):
            time.sleep(0.3)
            return {"context_prefs": {}}

    rep = RepContextAssembler(Slow(), client=Client())
    rep._rep_block = lambda stashed=None: (time.sleep(0.3) or "REP")
    started = time.monotonic()
    out = rep.assemble("q")
    assert time.monotonic() - started < 0.55 and "REP" in out.context_view and "inner" in out.context_view


class AskingProvider(GeneralProvider):
    def answer(self, messages, *, model=None, system=None):
        text = "\n".join(str(m.get("content")) for m in messages) + (system or "")
        if "request analyser" in text:
            return 'Tell the count.\n{"information_only": true}'
        return "Four."


class FullOnlyAssembler(CountingAssembler):
    def assemble(self, task_text, *, meta=None):
        from hubofhubs.api import retrieve_only
        self.calls += 1
        self.cheap = getattr(self, "cheap", 0) + (1 if retrieve_only(meta) else 0)
        return AssembledContext(context_view="GOALS: four", card_metadata=[{"relevance_score": 0.9}])


class LiveFactProvider(GeneralProvider):
    def answer(self, messages, *, model=None, system=None):
        text = "\n".join(str(m.get("content")) for m in messages) + (system or "")
        if "request analyser" in text:
            return 'The current price.\n{"needs_records": false, "needs_live_facts": true}'
        return super().answer(messages, model=model, system=system)
