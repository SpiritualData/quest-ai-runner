"""What a lane, a terminal or a script needs to handle a request or a task, wired from its ``RunnerConfig``.

Role: the one place a config becomes live parts. It builds the model provider with its tiers, record search, card context, tools, the workers and the stores, and
decides nothing about a request."""
from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import Any, Callable, Optional, Tuple

from quest_ai_runner.body.configuration.config_assembler import resolve_context_assembler
from quest_ai_runner.body.configuration.config_core_settings import install_for_config
from quest_ai_runner.body.configuration.config_orchestrator import default_guidance, wire_mcp_and_channels, wire_providers, wire_web_research
from quest_ai_runner.body.configuration.config_resolvers import (
    resolve_deep_runner, resolve_deep_runner_ladder, resolve_pathway_log, resolve_recent_context_store, resolve_tool_registry)
from quest_ai_runner.body.configuration.config_retrieval import build_registry, get_retrieval_adapter
from quest_ai_runner.body.configuration.config_support import check_for_brain, hide_own_folders
from quest_ai_runner.self.assembler.resolve import resolve

log = logging.getLogger("quest-ai-runner.services")


@dataclass
class Services:
    """The wired parts. ``config`` is the config's ``orchestrator`` settings. A part that could not be built is None and the lane goes on without it."""
    config: Any
    provider: Any
    registry: Any
    retrieval: Any = None
    context_assembler: Any = None
    tools: Any = None
    web: Any = None
    guidance: Any = None
    deep_runner: Any = None                       # the worker; None when this lane runs none
    deep_runner_ladder: Tuple[Any, ...] = ()      # the workers one goal may be tried with, cheapest first
    escalation: Any = None
    goal_iteration: Any = None                    # what keeps a goal's metric record
    recent_context: Any = None
    conversation_store: Any = None
    input_inbox: Any = None


def optional(what: str, build: Callable[[], Any]) -> Any:
    """``build()``, or None when it cannot be built: the flow then says that operation is not connected, and the lane goes on."""
    try:
        return build()
    except Exception as error:      # noqa: BLE001
        log.warning("%s is not connected: %s: %s", what, type(error).__name__, error)
        return None


def wire_services(cfg: Any, *, notify: Optional[Callable[[str], None]] = None) -> Services:
    """Wire ``Services`` from ``cfg``. Quest credentials and a corpus are not required: what needs them is left out without them.

    Writes what it resolved back onto ``cfg``: ``model_provider`` becomes the router that sends each tier's model to its own vendor, and ``deep_runner``
    a real runner or None, which the screens read. ``notify`` is told what the first indexing does."""
    from quest_ai_runner.consciousness.request_intake.inbox import InMemoryInbox
    from quest_ai_runner.world.tools import dry_run_writes

    dry_run_writes.install()   # QAR_DRY_RUN_WRITES=1 closes the process to writes; unset, this does nothing
    install_for_config(cfg.core_settings)
    check_for_brain(cfg)
    wire_providers(cfg)
    wire_web_research(cfg)
    wire_mcp_and_channels(cfg)
    hide_own_folders(cfg)
    assembler = resolve_context_assembler(cfg, notify=notify)
    cfg.deep_runner = dry_run_writes.wrap_deep(resolve_deep_runner(cfg))
    cfg.deep_runners = dry_run_writes.wrap_deep(cfg.deep_runners)
    ladder = tuple(dry_run_writes.wrap_deep(resolve_deep_runner_ladder(cfg, warn=False)))
    cfg.orchestrator.pathway_log = resolve_pathway_log(cfg)   # a consumer's own log stays; the terminal and lanes get the file arm beside the card store
    return Services(
        config=cfg.orchestrator, provider=cfg.model_provider, registry=build_registry(cfg),
        retrieval=optional("record search", lambda: get_retrieval_adapter(cfg)), context_assembler=assembler,
        tools=optional("the tools", lambda: resolve_tool_registry(cfg)), web=cfg.web_research,
        guidance=optional("the guidance cards", lambda: default_guidance(cfg)), deep_runner=cfg.deep_runner, deep_runner_ladder=ladder,
        escalation=cfg.escalation, goal_iteration=optional("the metric record", lambda: resolve("run-applies-esoi", overrides=cfg.selections)()),
        recent_context=resolve_recent_context_store(cfg), conversation_store=cfg.conversation_store,
        input_inbox=getattr(cfg, "input_inbox", None) or InMemoryInbox())
