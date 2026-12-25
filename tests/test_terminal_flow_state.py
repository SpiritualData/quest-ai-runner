"""A terminal conversation on the hub's request flow, saved and taken up again: its change records and whether it is only being talked through."""
from unittest.mock import MagicMock

import pytest

from quest_ai_runner.body.configuration.config import RunnerConfig
from quest_ai_runner.consciousness.request_intake import host_turn
from quest_ai_runner.consciousness.terminal.interactive_session import InteractiveSession
from quest_ai_runner.intelligence.higher_mind.long_term_memory.chat_conversations import list_conversations
from tests.flow_host_support import brain_with, says

RECORD = {"state": "done", "title": "Add note"}


@pytest.fixture
def sessions(monkeypatch, tmp_path):
    """Builds sessions on a scripted flow brain whose conversations are kept in a temporary folder."""
    monkeypatch.setenv("QAR_ONE_REQUEST_FLOW", "1")
    monkeypatch.setenv("QAR_CHAT_HISTORY_DIR", str(tmp_path / "conversations"))

    def build(resume=None):
        brain, _, _ = brain_with(says("Hello."))
        brain.cfg, brain.registry = RunnerConfig().orchestrator, MagicMock()      # the session builds its model menu from the registry
        monkeypatch.setattr(host_turn.FlowBrain, "from_config", classmethod(lambda cls, *args, **kwargs: brain))
        session = InteractiveSession(RunnerConfig(corpus_root=str(tmp_path)), persona="p", rep_specified=True, persona_specified=True, resume=resume)
        session._sessions_dir = tmp_path / "saved"
        return session

    return build


def keep(session):
    session._session_history.append(("note it", "Noted."))
    session._records_by_turn[0] = ("note it", RECORD)
    session._orch.brainstorming.add(session._conv_id)


def test_a_resumed_conversation_keeps_its_records_and_its_brainstorming(sessions, tmp_path):
    first = sessions()
    keep(first)
    first._write_session_file()
    saved = list_conversations(tmp_path / "conversations")[0]
    again = sessions(resume=saved)
    assert again._records_by_turn == {0: ("note it", RECORD)} and again._conv_id in again._orch.brainstorming


def test_a_loaded_session_keeps_its_records_and_its_brainstorming(sessions):
    first = sessions()
    keep(first)
    first._cmd_save("work")
    other = sessions()
    other._records_by_turn[3] = ("old", RECORD)
    other._cmd_load("work")
    assert other._records_by_turn == {0: ("note it", RECORD)} and other._conv_id in other._orch.brainstorming
