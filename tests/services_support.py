"""The services a task executor or poller is given, built from a test's fakes."""
from __future__ import annotations

from types import SimpleNamespace

from hubofhubs.api import ModelRegistry

from quest_ai_runner.body.configuration.orchestrator_types import OrchestratorConfig
from quest_ai_runner.body.configuration.services import Services
from quest_ai_runner.self.assembler.resolve import resolve


class WorkerOnly:
    """A provider for a task that goes straight to the worker: the flow's one reply call says the work is done, and the goal check passes unless a test sets ``verdict``.
    Everything else is the wrapped provider's."""

    def __init__(self, inner):
        self.given = []
        self.inner, self.verdict = inner, {"met": True, "reason": "the run says so"}

    def __getattr__(self, name):
        return getattr(self.inner, name)

    def tool_turn(self, transcript, *, model, system="", tools=None):
        from tests.test_chat_turn import says
        self.given.append(str(transcript))
        return says("The work is done.")

    def plan(self, prompt, *, model, tool_schema, **kwargs):
        return dict(self.verdict)

    def answer(self, messages, *, model, system=None, **kwargs):
        return '{"verdicts": [], "failing": [], "judged": 40}'

    def list_models(self):
        return ["claude-sonnet-4-6", "claude-haiku-4-5"]


def services_for(provider=None, registry=None, retrieval=None, config=None, deep_runner=None, deep_runner_ladder=None, escalation=None,
                 context_assembler=None, tools=None, web=None, guidance=None, goal_iteration=None, recent_context=None, conversation_store=None,
                 input_inbox=None, runner_config=None, **_unused) -> Services:
    settings = config or OrchestratorConfig()
    if provider is not None and not hasattr(provider, "tool_turn"):
        provider, settings.task_direct_deep, registry = WorkerOnly(provider), True, registry if registry and config else None
    return Services(config=settings, provider=provider, registry=registry or (ModelRegistry(provider) if provider else SimpleNamespace()),
                    retrieval=retrieval, context_assembler=context_assembler, tools=tools, web=web, guidance=guidance, deep_runner=deep_runner,
                    deep_runner_ladder=list(deep_runner_ladder or ()), escalation=escalation,
                    goal_iteration=goal_iteration or resolve("run-applies-esoi")(), recent_context=recent_context,
                    conversation_store=conversation_store, input_inbox=input_inbox)


def raising(error, records=None) -> Services:
    """Services whose first model call fails with ``error``, after noting ``records`` as a provider outage."""
    from hubofhubs.api import outage

    class Fails(WorkerOnly):
        def tool_turn(self, transcript, *, model, system="", tools=None):
            if records is not None:
                outage.note(records)
            raise error

    return services_for(Fails(None), config=OrchestratorConfig(task_direct_deep=True))
