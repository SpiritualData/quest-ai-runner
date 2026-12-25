"""``OrchestratorConfig.planner_model``: the routing decision's own model.

Pinned here:

  * unset, the decide call resolves ``planner_tier`` exactly as before;
  * set, the decide call is sent that model id verbatim, and nothing else changes: the reach judge
    keeps its own tier, and a sibling call that shares ``planner_tier`` (request understanding,
    summaries) still resolves the tier;
  * ``QAR_PLANNER_MODEL`` reaches the config through the CLI's env loader.

Fully offline: the provider is a fake that records calls and returns scripted values.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional

from hubofhubs.api import ModelRegistry
from quest_ai_runner.body.configuration.orchestrator_types import OrchestratorConfig

from .conftest import StubRetrieval


class RecordingProvider:
    def __init__(self):
        self.calls: List[Dict[str, Any]] = []

    def plan(self, prompt: str, *, model: str, tool_schema: Dict[str, Any],
             tier: Optional[str] = None) -> Any:
        self.calls.append({"model": model, "tool": tool_schema.get("name"), "tier": tier})
        if tool_schema.get("name") == "reach":
            return {"reach": "inside"}
        return {"action": "answer", "rationale": "ok"}

    def answer(self, messages, *, model, system=None) -> str:
        return "ANSWER"

    def list_models(self) -> List[str]:
        return ["claude-opus-4-8", "claude-sonnet-4-6", "claude-haiku-4-5"]


def decide_calls(provider: RecordingProvider) -> List[Dict[str, Any]]:
    return [c for c in provider.calls if c["tool"] == "decide"]


def test_env_reaches_the_config(monkeypatch):
    from quest_ai_runner.consciousness.terminal import cli
    monkeypatch.setenv("QAR_PLANNER_MODEL", "some-cheap-model-1")
    monkeypatch.setenv("QUEST_API_KEY", "test-key")
    monkeypatch.setenv("QUEST_TEAM_ID", "team-test")
    cfg = cli._config_from_env()
    assert cfg.orchestrator.planner_model == "some-cheap-model-1"


def test_reach_summary_from_env_or_file(monkeypatch, tmp_path):
    from quest_ai_runner.consciousness.terminal import cli
    monkeypatch.setenv("QUEST_API_KEY", "test-key")
    monkeypatch.setenv("QUEST_TEAM_ID", "team-test")
    monkeypatch.setenv("QAR_READ_REACH_SUMMARY", "Reads reach the notes folder.")
    assert cli._config_from_env().orchestrator.read_reach_summary == "Reads reach the notes folder."
    f = tmp_path / "reach.md"
    f.write_text("Reads reach the corpus and the task list.\n")
    monkeypatch.setenv("QAR_READ_REACH_SUMMARY_FILE", str(f))
    assert (cli._config_from_env().orchestrator.read_reach_summary
            == "Reads reach the corpus and the task list.")
    monkeypatch.setenv("QAR_READ_REACH_SUMMARY_FILE", str(tmp_path / "missing.md"))
    # an unreadable file keeps the inline summary rather than silently disabling the judge
    assert cli._config_from_env().orchestrator.read_reach_summary == "Reads reach the notes folder."
    monkeypatch.delenv("QAR_READ_REACH_SUMMARY")
    assert cli._config_from_env().orchestrator.read_reach_summary == ""


class EmptyThenDecides(RecordingProvider):
    """A pinned model that answers nothing; the tier answers."""

    def plan(self, prompt, *, model, tool_schema, tier=None):
        if tool_schema.get("name") == "decide" and model == "some-broken-model":
            self.calls.append({"model": model, "tool": "decide", "tier": tier})
            return {}
        return super().plan(prompt, model=model, tool_schema=tool_schema, tier=tier)
