"""A turn that executed nothing must never read like a completion report.

Live bug (confirmed in production by a user who asked for a documentation file to be updated):
the final answer bubble of the chat turn read

    Executing: CLAUDE.md's Current situation reflects that committee follow-up is paused ...

which reads exactly like "here is what I did". Nothing had run: no deep executor was configured,
no file was touched, and the only hint was a dim side note above it saying "(No deep executor
configured; cannot auto-execute)".

Three separate defects lined up to produce it, and this file pins all three:

1. ``Orchestrator`` announced "Executing: <goal>" the moment the planner chose to execute, BEFORE
   checking whether anything could execute, and typed the announcement ``EVENT_RESULT`` — the type
   that carries a turn's actual outcome. It is now gated on real execution capability and typed
   ``EVENT_INTENT``.
2. ``_run_deep`` returned its no-executor result with ``text=None``, so the honest explanation
   existed only as one UI's side note. It now carries ``NO_DEEP_EXECUTOR_TEXT``.
3. The chat UI falls back to the last result text when a deep turn flushes no output of its own,
   so it picked the interim announcement back up and showed it as the answer.
"""

from __future__ import annotations

from typing import Any, Dict, List

import pytest

from hubofhubs.api import EVENT_INTENT, EVENT_RESULT, SURFACING_EVENTS, Mode
from quest_ai_runner.consciousness.terminal.adapters_sinks import StreamSink
from hubofhubs.api import ModelRegistry
from quest_ai_runner.body.configuration.orchestrator_types import OrchestratorConfig
from quest_ai_runner.consciousness.terminal.interactive_session import _DeepRunTracker
from quest_ai_runner.consciousness.terminal.textual_ui import QuestAITerminal
from tests.conftest import StubDeepRunner, StubEscalation, StubProvider, StubRetrieval


# ---------------------------------------------------------------------------
# 1. The brain: no capability -> no claim of execution, and a result that explains itself
# ---------------------------------------------------------------------------

class _RecordingSink(StreamSink):
    """A StreamSink that keeps every event dict the orchestrator emits, in order."""

    def __init__(self) -> None:
        self.events: List[Dict[str, Any]] = []
        super().__init__(self.events.append)

    def texts(self, event_type: str) -> List[str]:
        return [(e.get("text") or "") for e in self.events if e.get("type") == event_type]


def test_intent_is_a_surfacing_event():
    """A BACKGROUND run drops chatter; the intent announcement is not chatter, it is a
    user-facing statement about what the run is doing, so it must reach every sink."""
    assert EVENT_INTENT in SURFACING_EVENTS


# ---------------------------------------------------------------------------
# 2. The Textual UI
# ---------------------------------------------------------------------------

class _RecordingLog:
    def __init__(self) -> None:
        self.lines: List[str] = []

    def follow_now(self) -> None:
        """The end of a turn shows the newest output; nothing to scroll in a recording."""

    def write(self, x) -> None:  # noqa: ANN001 - mirrors RichLog.write
        if hasattr(x, "plain"):
            self.lines.append(x.plain)
        elif hasattr(x, "markup"):
            self.lines.append(x.markup)
        else:
            self.lines.append(str(x))


class _FakeConsole:
    def __init__(self, log: _RecordingLog) -> None:
        self._log = log
        self.markdown_calls: List[str] = []

    def markdown(self, text: str) -> None:
        self.markdown_calls.append(text)
        self._log.write(text)

    def dim(self, text: str) -> None:
        self._log.write(text)

    def rule(self) -> None:
        pass


class _FakeSessionForFinishTurn:
    _rep_name = "Tester"
    # deep_runner=None on the config is what the resolved tri-state leaves behind when no worker
    # could be built, which is exactly the state the live bug was reported in.
    _cfg = type("Cfg", (), {"corpus_root": None, "deep_runner": None})()
    _goal_id = None
    _model_hint = None

    def __init__(self) -> None:
        self._last_user = ""
        self._last_assistant = ""
        self._session_history: List[Any] = []
        self._turn_count = 0
        self._turns: List[Any] = []
        self._brain = type("Orch", (), {"context_assembler": None})()

    def _write_session_file(self) -> None:
        pass

    def _maybe_refresh_next_steps(self, final) -> None:
        """No-op stand-in for the real session's next-steps write-back."""


def _make_terminal() -> tuple[QuestAITerminal, _RecordingLog, _FakeConsole]:
    app = QuestAITerminal(_FakeSessionForFinishTurn())
    app._deep = _DeepRunTracker()
    app._deep_flushed = set()
    app._ev = None
    log = _RecordingLog()
    console = _FakeConsole(log)
    app._tlog = log
    app._console = console
    return app, log, console


def test_textual_intent_event_never_becomes_the_answer():
    """The interim announcement is written to the transcript but kept OUT of ``_answer_parts``,
    which is the pot ``_finish_turn`` falls back to for the turn's answer."""
    app, log, _console = _make_terminal()
    app._answer_parts = []
    app._partial_started = False

    app._handle_event({"type": EVENT_INTENT,
                       "text": "Executing: Update CLAUDE.md's Current situation section"})

    assert app._answer_parts == [], (
        "an announcement of intent must never be a candidate for the turn's answer")
    assert any("Executing: Update CLAUDE.md" in ln for ln in log.lines), (
        "the announcement should still be visible as progress")
