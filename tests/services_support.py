"""The services a task executor or poller is given, built from a test's fakes."""
from __future__ import annotations

from types import SimpleNamespace

from hubofhubs.api import ModelRegistry

from quest_ai_runner.body.configuration.orchestrator_types import OrchestratorConfig
from quest_ai_runner.body.configuration.services import Services
from quest_ai_runner.self.assembler.resolve import resolve


def services_for(provider=None, registry=None, retrieval=None, config=None, deep_runner=None, deep_runner_ladder=None, escalation=None,
                 context_assembler=None, tools=None, web=None, guidance=None, goal_iteration=None, recent_context=None, conversation_store=None,
                 input_inbox=None, runner_config=None, **_unused) -> Services:
    settings = config or OrchestratorConfig()
    return Services(config=settings, provider=provider, registry=registry or (ModelRegistry(provider) if provider else SimpleNamespace()),
                    retrieval=retrieval, context_assembler=context_assembler, tools=tools, web=web, guidance=guidance, deep_runner=deep_runner,
                    deep_runner_ladder=list(deep_runner_ladder or ()), escalation=escalation,
                    goal_iteration=goal_iteration or resolve("run-applies-esoi")(), recent_context=recent_context,
                    conversation_store=conversation_store, input_inbox=input_inbox)
