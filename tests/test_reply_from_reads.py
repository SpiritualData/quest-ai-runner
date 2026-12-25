"""A turn whose caller read for it and gave the reply's rules is written in one call, with no planner."""
import threading
from types import SimpleNamespace

import pytest

from hubofhubs.api import Mode, ModelRegistry
from quest_ai_runner.intelligence.mind.context_intake import orchestrator_run_begin as run_begin
from quest_ai_runner.body.configuration.orchestrator_types import OrchestratorResult
from quest_ai_runner.intelligence.mind.orchestrator import Orchestrator


class NoRetrieval:
    pass


class Provider:
    def list_models(self):
        return []

    def __init__(self):
        self.systems = []

    def plan(self, *a, **kw):
        raise AssertionError("no planner call on a turn written from its reads")

    def answer(self, messages, model=None, system=None, **kw):
        self.systems.append(system)
        self.last = messages[-1]["content"]
        return "A quest is one goal."


def test_the_reply_is_one_call_under_the_callers_rules():
    provider = Provider()
    result = Orchestrator(retrieval=NoRetrieval(), provider=provider, registry=ModelRegistry(provider)).run(
        "What is a quest?", mode=Mode.LIVE, transcript="user: hi", context_meta={"reply_rules": "RULES", "pre_reads": [{"locator": "core.md", "text": "A quest is a goal you hold."}]})
    assert result.kind == "answer" and result.text == "A quest is one goal." and result.exit_reason == "from_reads"
    assert provider.systems == ["RULES"] and "A quest is a goal you hold." in provider.last and provider.last.endswith("What is a quest?")


@pytest.mark.parametrize("carried_out", [False, True])
def test_the_reply_is_written_beside_the_operations_confirm_and_held_until_it_answers(monkeypatch, carried_out):
    written = threading.Event()

    class Writer(Provider):
        def answer(self, *args, **kwargs):
            written.set()
            return super().answer(*args, **kwargs)

    def confirm(self, message, **kwargs):
        assert written.wait(5), "the writing call did not start beside the confirm"
        done = OrchestratorResult(kind="answer", text="Turned off.", exit_reason="practiced_operation") if carried_out else None
        return done, {"candidate": None}

    monkeypatch.setattr(run_begin, "practiced_candidates", lambda *args, **kwargs: [{"operation": "change_setting"}])
    monkeypatch.setattr(Orchestrator, "_practiced_operation_fast_path", confirm)
    provider = Writer()
    orchestrator = Orchestrator(retrieval=NoRetrieval(), provider=provider, registry=ModelRegistry(provider))
    orchestrator.tools = SimpleNamespace(offered=lambda: [], get=lambda name: None, names=lambda: [])
    result = orchestrator.run("Turn the email off", mode=Mode.LIVE, context_meta={"reply_rules": "RULES", "pre_reads": [{"text": "Settings have a switch."}]})
    assert (result.text, result.exit_reason) == (("Turned off.", "practiced_operation") if carried_out else ("A quest is one goal.", "from_reads"))
    assert provider.systems == ["RULES"]      # written once either way; the held text is dropped when the operation was carried out
