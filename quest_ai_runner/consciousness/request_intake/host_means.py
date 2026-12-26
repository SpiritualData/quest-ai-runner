"""What a terminal or channel gives the hub's request flow, built from a ``RunnerConfig``: Quest's operations and the models of the tiers.

Role: the host edge of a lane on the person's own machine. It wires what the config names and decides nothing about a request; ``answer_chat`` is the flow's one
entry, the same one the app's chat uses."""
from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import Any, Callable, Optional, Tuple

from hubofhubs.api import Observation

from quest_ai_runner.body.configuration.services import Services, optional, wire_services
from quest_ai_runner.body.hands.quest_operations.tools_quest_collections import quest_log_entries
from quest_ai_runner.body.hands.system_operations.entries import Means
from quest_ai_runner.body.internal_context.quest.client.quest_client_support import QuestApiError
from quest_ai_runner.consciousness.request_intake.chat_turn import Models

log = logging.getLogger("quest-ai-runner.host_means")
#: The person's id where Quest cannot say who the account is. Not empty, so that their earlier words still count as theirs.
UNKNOWN_PERSON = "person"


@dataclass(frozen=True)
class Wired:
    """Everything built once from the config and used by every turn of a lane: the lane's services and what only a turn needs."""
    services: Services
    means: Means
    person: str = UNKNOWN_PERSON
    private_roots: Tuple[str, ...] = ()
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


def guide_of(factory: Optional[Callable[[], Any]]) -> Optional[Callable[[str], Any]]:
    """``Means.guide``: Quest's documentation for a question, read through the account's client, or None without one that can."""
    if factory is None or not callable(getattr(factory(), "documentation", None)):
        return None

    def read(question: str) -> Observation:
        try:
            sections = factory().documentation(question)
        except QuestApiError as error:
            log.warning("Quest's documentation could not be read: %s", error)
            return Observation(kind="error", error="Quest's documentation could not be read just now")
        return Observation(kind="query", text="\n\n".join(f"{section.get('locator', '')}\n{section.get('text', '')}".strip() for section in sections))
    return read


def wire_turns(cfg: Any, notify: Optional[Callable[[str], None]] = None) -> Wired:
    """What a lane's turns use, wired from ``cfg``."""
    services = wire_services(cfg, notify=notify)
    factory = quest_client_factory(cfg)

    def ask(prompt: str) -> str:
        return services.provider.answer([{"role": "user", "content": prompt}], model=services.registry.resolve_tier("fast"))

    means = Means(registry=services.tools, client_factory=factory, retrieval=services.retrieval, assembler=services.context_assembler, web=services.web,
                  record_reader=logs_reader(factory), guidance=services.guidance, guide=guide_of(factory), deep_worker=services.deep_runner, ask_model=ask)
    person = optional("who the account is", lambda: person_of(factory)) or UNKNOWN_PERSON
    worker_folder = getattr(getattr(services.deep_runner, "cfg", None), "working_dir", "") or cfg.corpus_root or ""
    return Wired(services, means, person, tuple(cfg.orchestrator.private_path_roots), str(worker_folder) if services.deep_runner else "")


def means_and_models(wired: Wired, model: str = "") -> Tuple[Means, Models]:
    """``Means`` and ``Models`` for one turn. ``model`` is the tier or model the person picked."""
    tiers = ("fast", "balanced", "quality", "best")

    def resolve_tier(tier: str) -> str:
        return tier if model and tier == model and model not in tiers else wired.services.registry.resolve_tier(tier)

    return wired.means, Models(TurnVendor(wired.services.provider), resolve_tier, worker=model or "fast", sees_pictures=True)
