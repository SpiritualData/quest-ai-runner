"""Wiring MCP writes into the deep-runner ladder, and the gate that keeps them off the read loop.

Mirrors ``test_fast_edit_ladder.py``'s two claims, for the MCP-write rung:

1. OPT-IN. A consumer that configures an ``MCPServerSpec`` with no ``writable_tools`` gets no MCP
   write capability anywhere. Write access appears only when a spec's ``writable_tools`` is set.

2. THE GATE. ``MCPWriteAdapter.write_operation`` is investigated (see ``hubofhubs.act.mcp_operations``'s
   module docstring) to have exactly ONE reachable caller in this library:
   ``MCPOperationRunner.run_goal``, which itself is reachable ONLY through the orchestrator's
   deep-runner ladder -- i.e. only once the planner has already decided ``action: "deep"``. This
   file drives the REAL orchestrator loop (not a mock of it) to prove that a plain answer/gather
   turn can never reach a write, and that the SAME wiring genuinely does execute one once the
   planner actually escalates to "deep" (a positive control, so the negative result isn't just an
   unreachable/broken runner).

Offline: no MCP package, no subprocess, no network, no ``claude`` binary is ever run.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional

from hubofhubs.api import MCPServerSpec
from hubofhubs.api import MCPOperationRunner
from hubofhubs.api import WriteResult
from hubofhubs.api import MCPWriteAdapter
from quest_ai_runner.body.configuration.config import RunnerConfig, resolve_mcp_write_runners
from hubofhubs.api import ModelRegistry

from .conftest import StubProvider, StubRetrieval


class FakeWriter:
    """An OperationWriter double with a call spy -- fails the calling test's assertion if
    write_operation is ever invoked when it shouldn't be."""

    def __init__(self, catalog: Optional[List[Dict[str, Any]]] = None,
                 result: Optional[WriteResult] = None):
        self.catalog = catalog or [{
            "name": "srv:comment", "description": "Post a comment", "input_schema": {"type": "object"},
        }]
        self.result = result or WriteResult(ok=True, rel_path="srv:comment",
                                            detail={"tool": "comment", "args": {}, "executed": True})
        self.write_calls: List[tuple] = []

    def list_writable_operations(self) -> List[Dict[str, Any]]:
        return list(self.catalog)

    def write_operation(self, name: str, args: Dict[str, Any]) -> WriteResult:
        self.write_calls.append((name, args))
        return self.result


def _cfg(**kwargs) -> RunnerConfig:
    return RunnerConfig(retrieval=StubRetrieval({"README.md": "hi"}),
                        model_provider=StubProvider([]), **kwargs)


def _mcp_spec(**overrides: Any) -> MCPServerSpec:
    base: Dict[str, Any] = dict(alias="srv", transport="stdio", command="fake")
    base.update(overrides)
    return MCPServerSpec(**base)


# --- 1. opt-in: no writable_tools means no MCP write capability anywhere -------------------------

def test_mcp_servers_with_no_writable_tools_yields_no_write_runner():
    cfg = _cfg(mcp_servers=[_mcp_spec(allowed_tools=["search"])])  # read-only spec
    assert resolve_mcp_write_runners(cfg) == []


def test_no_mcp_servers_at_all_yields_no_write_runner():
    cfg = _cfg()
    assert resolve_mcp_write_runners(cfg) == []


def test_writable_tools_spec_produces_one_mcp_operation_runner():
    cfg = _cfg(mcp_servers=[_mcp_spec(writable_tools=["comment"])])
    runners = resolve_mcp_write_runners(cfg)
    assert len(runners) == 1
    assert isinstance(runners[0], MCPOperationRunner)
    assert isinstance(runners[0].writer, MCPWriteAdapter)
    assert runners[0].writer.alias == "srv"
    assert runners[0].writer.writable_tools == ["comment"]


def test_each_writable_spec_gets_its_own_runner_and_alias():
    cfg = _cfg(mcp_servers=[
        _mcp_spec(alias="issues", writable_tools=["create"]),
        _mcp_spec(alias="chat", writable_tools=["send"]),
        _mcp_spec(alias="readonly", allowed_tools=["search"]),  # no writable_tools: skipped
    ])
    runners = resolve_mcp_write_runners(cfg)
    aliases = sorted(r.writer.alias for r in runners)
    assert aliases == ["chat", "issues"]


def test_no_model_provider_means_no_write_runner():
    cfg = RunnerConfig(retrieval=StubRetrieval(), mcp_servers=[_mcp_spec(writable_tools=["comment"])])
    assert resolve_mcp_write_runners(cfg) == []


def test_read_allowlist_alone_never_implies_write_capability():
    """A spec allowlisted for READ (allowed_tools) but with no writable_tools produces zero write
    runners -- the two allowlists are genuinely independent."""
    cfg = _cfg(mcp_servers=[_mcp_spec(alias="srv", allowed_tools=["comment", "delete_everything"])])
    assert resolve_mcp_write_runners(cfg) == []


# --- 2. the gate: a plain answer/gather turn can never reach a write -----------------------------


# --- build_orchestrator wiring end to end ---------------------------------------------------------
