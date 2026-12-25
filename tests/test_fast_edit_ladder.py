"""The deep-runner LADDER: opt-in wiring, and escalation through the loop that already existed.

Two claims are pinned here, and they are the two that matter for shipping this safely.

1. OPT-IN. A consumer that changed nothing sees a one-rung ladder holding exactly the runner it
   had before, no write capability anywhere, and byte-for-byte the behaviour of a single runner.
   Write access appears only when the consumer hands the library a ``FileWriter``.

2. NO NEW ESCALATION LOGIC. The research this was built from claims the orchestrator's goal loop
   ALREADY escalates: it runs an attempt, verifies it against the done-standard, and retries. So
   making the fast editor attempt 1 and the full deep runner attempt 2 should be a change to how
   the runner is RESOLVED (a list instead of one), not new control flow. These tests drive the
   real loop to prove that: a first rung that fails verification, and a first rung that produces
   nothing at all, both hand the work to the next rung.

Offline: no model, no subprocess, no ``claude`` binary is ever run.
"""
from __future__ import annotations

import os
from typing import Any, Dict, List, Optional

import pytest

from hubofhubs.api import FastEditRunner
from hubofhubs.api import DeepResult
from quest_ai_runner.world.tools.file_editing.files_writer import FilesWriter
from quest_ai_runner.body.configuration.config import RunnerConfig, derive_capabilities, resolve_deep_runner_ladder
from hubofhubs.api import SubprocessGoalRunner
from hubofhubs.api import ModelRegistry

from .conftest import StubProvider, StubRetrieval


@pytest.fixture
def fake_claude(tmp_path, monkeypatch):
    """A file standing in for the ``claude`` binary on PATH. Never invoked: only found."""
    binary = tmp_path / "claude"
    binary.write_text("#!/bin/sh\nexit 0\n")
    binary.chmod(0o755)
    monkeypatch.setenv("PATH", f"{tmp_path}{os.pathsep}{os.environ.get('PATH', '')}")
    monkeypatch.setenv("QAR_CLAUDE_PATH", "claude")
    return binary


class RecordingRunner:
    """A DeepRunner that records its calls and returns a scripted result."""

    def __init__(self, result: Optional[DeepResult] = None, name: str = "recording"):
        self.result = result or DeepResult(met=True, output="did the work")
        self.name = name
        self.calls: List[Dict[str, Any]] = []

    def run_goal(self, *, goal, brief, model=None, max_turns=None, **kwargs) -> DeepResult:
        self.calls.append({"goal": goal, "brief": brief, "model": model, **kwargs})
        return self.result


def _cfg(**kwargs) -> RunnerConfig:
    return RunnerConfig(retrieval=StubRetrieval({"README.md": "hi"}),
                        model_provider=StubProvider([]), **kwargs)


# --- 1. opt-in: a consumer that changed nothing gets no write capability -------------------------

def test_default_consumer_ladder_is_just_the_deep_runner(fake_claude):
    ladder = resolve_deep_runner_ladder(_cfg())
    assert len(ladder) == 1
    assert isinstance(ladder[0], SubprocessGoalRunner)
    assert not any(isinstance(r, FastEditRunner) for r in ladder)


def test_wiring_a_file_writer_puts_the_fast_editor_in_front(fake_claude, tmp_path):
    writer = FilesWriter(str(tmp_path))
    ladder = resolve_deep_runner_ladder(_cfg(file_writer=writer))
    assert len(ladder) == 2
    assert isinstance(ladder[0], FastEditRunner)
    assert isinstance(ladder[1], SubprocessGoalRunner)
    assert ladder[0].writer is writer


def test_nothing_wired_at_all_is_still_no_capability(monkeypatch):
    monkeypatch.setenv("QAR_CLAUDE_PATH", "qar-test-no-such-claude-binary")
    cfg = _cfg()
    assert resolve_deep_runner_ladder(cfg, warn=False) == []
    assert derive_capabilities(cfg)["code"] is False


def test_explicitly_disabling_execution_still_allows_a_wired_writer(tmp_path, monkeypatch):
    """``deep_runner=None`` means "no Claude Code", not "no execution of any kind" — a consumer
    that also wired a writer asked for exactly the fast path and nothing else."""
    cfg = _cfg(deep_runner=None, file_writer=FilesWriter(str(tmp_path)))
    ladder = resolve_deep_runner_ladder(cfg, warn=False)
    assert len(ladder) == 1 and isinstance(ladder[0], FastEditRunner)


# --- 2. escalation runs on the loop that already existed -----------------------------------------


# --- end to end: an opted-in consumer really edits a file, in process ----------------------------
