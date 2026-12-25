"""With ``QAR_ONE_REQUEST_FLOW`` unset, no terminal session and no channel runner builds a ``FlowBrain``: the request loop answers as before."""
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

from quest_ai_runner.body.configuration import config
from quest_ai_runner.body.configuration.config import RunnerConfig
from quest_ai_runner.consciousness.request_intake import host_turn
from quest_ai_runner.consciousness.request_intake.channel_runner import ChannelRunner
from quest_ai_runner.consciousness.terminal.interactive_session import InteractiveSession
from tests.test_channel_runner import FakeTransport


@pytest.fixture
def loop_only(monkeypatch, tmp_path):
    """The request loop is a stand-in, and building the flow's brain fails the test."""
    monkeypatch.delenv("QAR_ONE_REQUEST_FLOW", raising=False)
    monkeypatch.setenv("QAR_CHAT_HISTORY_DIR", str(tmp_path))
    brain = SimpleNamespace(cfg=SimpleNamespace(instant_ack=False), registry=MagicMock())
    monkeypatch.setattr(config, "build_orchestrator", lambda cfg, **kwargs: brain)

    def refuse(cls, *args, **kwargs):
        raise AssertionError("the flow's brain was built with the setting off")

    monkeypatch.setattr(host_turn.FlowBrain, "from_config", classmethod(refuse))
    return brain


def test_a_terminal_session_is_built_on_the_request_loop(loop_only, tmp_path):
    session = InteractiveSession(RunnerConfig(corpus_root=str(tmp_path)), persona="p", rep_specified=True, persona_specified=True)
    assert session._orch is loop_only


def test_a_channel_runner_is_built_on_the_request_loop(loop_only, tmp_path):
    runner = ChannelRunner(RunnerConfig(channel_allowed_senders=["alice"]), transport=FakeTransport(), state_path=str(tmp_path / "state.json"))
    assert runner._orch() is loop_only
