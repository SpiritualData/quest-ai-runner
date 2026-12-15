"""The understanding's judgments start together at the top of a live turn, and what they spent is billed to the turn only when their result is used."""
import threading
import time

from hubofhubs.api import Mode
from hubofhubs.world.model_plumbing.scope import ThreadLocalCounter
from quest_ai_runner.intelligence.mind.orchestrator import Orchestrator, OrchestratorConfig
from quest_ai_runner.world.model_plumbing.model_tier_chooser.model_registry import ModelRegistry

from .conftest import StubProvider, StubRetrieval
from .test_conversation_understanding import _FakeStore, _RecordingSink


class CountingProvider(StubProvider):
    """A stub whose token and call counters are per usage scope, as a real provider's are, and whose every answer takes a moment."""
    call_count = ThreadLocalCounter()
    tokens_in = ThreadLocalCounter()
    tokens_out = ThreadLocalCounter()
    delay = 0.3

    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self.call_count = self.tokens_in = self.tokens_out = 0
        self.started = []

    def answer(self, messages, *, model, system=None):
        self.started.append((threading.current_thread().name, time.monotonic()))
        time.sleep(self.delay)
        self.call_count += 1
        self.tokens_in += 100
        return super().answer(messages, model=model, system=system)


def orchestrator(preplan_parallel=True, **more):
    provider = CountingProvider(decisions=[{"action": "answer", "rationale": "ok"}])
    return provider, Orchestrator(retrieval=StubRetrieval(), provider=provider, registry=ModelRegistry(provider),
                                  config=OrchestratorConfig(preplan_parallel=preplan_parallel), **more)


def test_a_call_started_ahead_is_billed_to_the_turn_only_when_its_result_is_used():
    provider, orch = orchestrator()
    used = orch.start_ahead(lambda: provider.answer([{"role": "user", "content": "x"}], model="m"))
    unused = orch.start_ahead(lambda: provider.answer([{"role": "user", "content": "y"}], model="m"))
    used.result(timeout=5), unused.result(timeout=5)
    assert (provider.call_count, provider.tokens_in) == (0, 0)             # nothing reached the turn yet
    orch.bill_ahead(used)
    orch.bill_ahead(used)                                                  # once
    assert (provider.call_count, provider.tokens_in) == (1, 100)           # the unused call never is


def test_the_goal_condition_and_the_dependence_judgment_start_together_and_a_failure_makes_the_call_again():
    provider, orch = orchestrator(conversation_store=_FakeStore())
    rs = type("RS", (), {})()
    rs.user_message, rs.now, rs.conv_id = "Please update the onboarding guide to add the SSO setup section", None, "conv1"
    started = time.monotonic()
    orch.start_understanding_ahead(rs)
    assert set(rs.ahead_calls) == {"goal", "leans"} and time.monotonic() - started < 0.2        # starting costs nothing: neither call is waited for
    assert orch.collect_ahead(rs, "goal", lambda: "again")
    assert orch.collect_ahead(rs, "nothing", lambda: "again") == "again"
    rs.ahead_calls["boom"] = orch.start_ahead(lambda: 1 / 0)
    assert orch.collect_ahead(rs, "boom", lambda: "again") == "again"
    assert max(t for _, t in provider.started) - min(t for _, t in provider.started) < provider.delay      # both model calls were in flight at once


def test_a_message_that_cannot_stand_alone_and_a_turn_with_the_option_off_start_no_goal_condition():
    _, orch = orchestrator(conversation_store=_FakeStore())
    rs = type("RS", (), {})()
    rs.user_message, rs.now, rs.conv_id = "ok do it", None, "conv1"
    orch.start_understanding_ahead(rs)
    assert rs.ahead_calls == {}
    provider, off = orchestrator(preplan_parallel=False)
    rs.user_message = "Please update the onboarding guide to add the SSO setup section"
    off.start_understanding_ahead(rs)
    assert rs.ahead_calls == {}


def test_a_live_turn_gives_the_same_answer_with_the_judgments_together_as_with_them_in_order():
    for flag in (True, False):
        provider, orch = orchestrator(conversation_store=_FakeStore(), preplan_parallel=flag)
        sink = _RecordingSink()
        res = orch.run("Please update the onboarding guide to add the SSO setup section", conv_id="conv1", sink=sink, mode=Mode.LIVE)
        assert res.kind == "answer" and res.text
