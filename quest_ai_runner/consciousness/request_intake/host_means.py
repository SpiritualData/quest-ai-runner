"""What a terminal or channel gives the hub's request flow, built from a ``RunnerConfig``: Quest's operations and the models of the tiers.

Role: the host edge of a lane on the person's own machine. It wires what the config names and decides nothing about a request; ``answer_chat`` is the flow's one
entry, the same one the app's chat uses."""
from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import Any, Callable, Optional, Tuple

from quest_ai_runner.body.configuration.config_assembler import resolve_context_assembler
from quest_ai_runner.body.configuration.config_core_settings import install_for_config
from quest_ai_runner.body.configuration.config_orchestrator import default_guidance, wire_mcp_and_channels, wire_providers, wire_web_research
from quest_ai_runner.body.configuration.config_resolvers import (
    resolve_deep_runner, resolve_deep_runner_ladder, resolve_pathway_log, resolve_tool_registry)
from quest_ai_runner.body.configuration.config_retrieval import build_registry, get_retrieval_adapter
from quest_ai_runner.body.configuration.config_support import check_for_brain, hide_own_folders
from quest_ai_runner.body.hands.quest_operations.tools_quest_collections import quest_log_entries
from quest_ai_runner.body.hands.system_operations.entries import Means
from quest_ai_runner.consciousness.request_intake.chat_turn import Models
from quest_ai_runner.self.assembler.resolve import resolve

log = logging.getLogger("quest-ai-runner.host_means")
#: The person's id where Quest cannot say who the account is. Not empty, so that their earlier words still count as theirs.
UNKNOWN_PERSON = "person"


@dataclass(frozen=True)
class Wired:
    """Everything built once from the config and used by every turn of a lane. ``config`` is the config's ``orchestrator`` settings, which the screens read."""
    provider: Any
    registry: Any
    means: Means
    config: Any = None
    context_assembler: Any = None
    pathways: Any = None
    person: str = UNKNOWN_PERSON
    private_roots: Tuple[str, ...] = ()
    runners: Tuple[Any, ...] = ()            # the workers one goal may be tried with, cheapest first
    goal_iteration: Any = None               # what keeps a goal's metric record
    folder: str = ""                         # the folder the worker runs in


class TurnVendor:
    """A config's model provider as the flow's model caller, counting the tokens of the calls made through this one, which is one turn's.

    A class because it holds that count. A routed provider has no ``tool_turn`` of its own, so the call goes through its routing to the provider of the model."""

    def __init__(self, provider: Any):
        self.provider = provider
        self.tokens_in = self.tokens_out = 0

    def counted(self, call: Callable[[], Any]) -> Any:
        before = [int(getattr(self.provider, name, 0) or 0) for name in ("tokens_in", "tokens_out")]
        reply = call()
        self.tokens_in += int(getattr(self.provider, "tokens_in", 0) or 0) - before[0]
        self.tokens_out += int(getattr(self.provider, "tokens_out", 0) or 0) - before[1]
        return reply

    def tool_turn(self, transcript: Any, *, model: str, system: str = "", tools: Any = None) -> Any:
        routed = getattr(self.provider, "routed", None)
        if routed is None:
            return self.counted(lambda: self.provider.tool_turn(transcript, model=model, system=system, tools=tools))
        if self.provider.over_limit():
            raise RuntimeError(self.provider.limit_message())
        self.provider.call_count += 1
        return self.counted(lambda: routed(model, lambda vendor, chosen: vendor.tool_turn(transcript, model=chosen, system=system, tools=tools)))

    def answer(self, messages: Any, *, model: str, system: Optional[str] = None) -> str:
        return self.counted(lambda: self.provider.answer(messages, model=model, system=system))


def quest_client_factory(cfg: Any) -> Optional[Callable[[], Any]]:
    if not (cfg.quest_base_url and cfg.quest_api_key):
        return None
    from quest_ai_runner.body.internal_context.quest.client.quest_client import QuestClient
    return lambda: QuestClient(base_url=cfg.quest_base_url, api_key=cfg.quest_api_key, team_id=cfg.team_id)


def person_of(factory: Optional[Callable[[], Any]]) -> str:
    """The id of the person the Quest account is."""
    found = factory().whoami() if factory else {}
    return str(found.get("user_id") or found.get("id") or "") or UNKNOWN_PERSON


def logs_reader(factory: Optional[Callable[[], Any]]) -> Optional[Callable[[str], Optional[str]]]:
    """``Means.record_reader``: the newest entries of a quest's logs, None when they could not be read."""
    if factory is None:
        return None
    return lambda quest_id: optional("the quest's logs", lambda: quest_log_entries(factory(), quest_id).text)


def optional(what: str, build: Callable[[], Any]) -> Any:
    """``build()``, or None when it cannot be built: the flow then says that operation is not connected, and the lane goes on."""
    try:
        return build()
    except Exception as error:      # noqa: BLE001
        log.warning("%s is not connected: %s: %s", what, type(error).__name__, error)
        return None


def wire_turns(cfg: Any, notify: Optional[Callable[[str], None]] = None) -> Wired:
    """What a lane's turns use, wired from ``cfg`` in the order the orchestrator's builder wires it. Writes the resolved provider and worker back onto ``cfg``."""
    from quest_ai_runner.world.tools import dry_run_writes
    dry_run_writes.install()
    install_for_config(cfg.core_settings)
    check_for_brain(cfg)
    wire_providers(cfg)
    wire_web_research(cfg)
    wire_mcp_and_channels(cfg)
    hide_own_folders(cfg)
    assembler = resolve_context_assembler(cfg, notify=notify)
    cfg.deep_runner = dry_run_writes.wrap_deep(resolve_deep_runner(cfg))
    runners = tuple(dry_run_writes.wrap_deep(resolve_deep_runner_ladder(cfg, warn=False)))
    cfg.orchestrator.pathway_log = resolve_pathway_log(cfg)
    registry = build_registry(cfg)
    factory = quest_client_factory(cfg)
    provider = cfg.model_provider

    def ask(prompt: str) -> str:
        return provider.answer([{"role": "user", "content": prompt}], model=registry.resolve_tier("fast"))

    means = Means(registry=optional("the tools", lambda: resolve_tool_registry(cfg)), client_factory=factory,
                  retrieval=optional("record search", lambda: get_retrieval_adapter(cfg)), assembler=assembler, web=cfg.web_research, record_reader=logs_reader(factory),
                  guidance=optional("the guidance cards", lambda: default_guidance(cfg)), deep_worker=cfg.deep_runner, ask_model=ask)
    person = optional("who the account is", lambda: person_of(factory)) or UNKNOWN_PERSON
    return Wired(provider, registry, means, cfg.orchestrator, assembler, cfg.orchestrator.pathway_log, person, tuple(cfg.orchestrator.private_path_roots),
                 runners, optional("the metric record", lambda: resolve("run-applies-esoi")()),
                 str(getattr(getattr(cfg.deep_runner, "cfg", None), "working_dir", "") or cfg.corpus_root or "") if cfg.deep_runner else "")


def means_and_models(wired: Wired, model: str = "") -> Tuple[Means, Models]:
    """``Means`` and ``Models`` for one turn. ``model`` is the tier or model the person picked."""
    tiers = ("fast", "balanced", "quality", "best")

    def resolve_tier(tier: str) -> str:
        return tier if model and tier == model and model not in tiers else wired.registry.resolve_tier(tier)

    return wired.means, Models(TurnVendor(wired.provider), resolve_tier, worker=model or "fast", sees_pictures=True)
