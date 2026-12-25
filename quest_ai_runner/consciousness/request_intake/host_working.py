"""How a terminal's or a channel's turn works one goal: the config's workers, verified and gone on with until met or a rule says stop.

Role: the host edge of ``worked_goal``. It gives it the lane's runners, verifier, model ladder and limits, the person's stop and added words, and files a question
only a person can answer. A chat turn's time limit is no part of it: a long run ends when its own rules or the person end it."""
from __future__ import annotations

import logging
import threading
from dataclasses import dataclass
from typing import Any, Callable, Dict, List, Mapping, Optional, Sequence, Tuple

from hubofhubs.api import DeepResult, usage_limit

from quest_ai_runner.consciousness.request_intake.host_means import UNKNOWN_PERSON, Wired, optional
from quest_ai_runner.consciousness.request_intake.task_edge import KeptMetrics, notes_asked
from quest_ai_runner.intelligence.critical_thinking.goal_completion.goal_verifier import Judge, Judged, check
from quest_ai_runner.intelligence.critical_thinking.goal_completion.records_brief import records_brief
from quest_ai_runner.intelligence.critical_thinking.goal_completion.worked_goal import Asks, Measure, WorkPorts, WorkRules, work_until_met
from quest_ai_runner.intelligence.critical_thinking.metric_translation.goal_metrics import GoalMetrics, working_dir_of
from quest_ai_runner.intelligence.higher_mind.long_term_memory.recent_context import quest_scope_key
from quest_ai_runner.intelligence.subconscious.context_retriever.card_update import CardUpdater
from quest_ai_runner.world.model_plumbing.model_tier_chooser.deep_model_selection import fallback_ladder, plan_start, pure_tier
from quest_ai_runner.world.model_plumbing.vendor_model_caller.provider_call import provider_for_model

log = logging.getLogger("quest-ai-runner.host_working")


class Heard:
    """What the person typed while the turn runs, read from the screen once and given to the flow and to the worker. A class because each reads from where it
    last was."""

    def __init__(self, drain: Optional[Callable[[], Sequence[str]]]):
        self.drain, self.words, self.given, self.lock = drain, [], {}, threading.Lock()

    def read(self, reader: str) -> List[str]:
        with self.lock:
            self.words.extend(str(text).strip() for text in (self.drain() if self.drain else ()) or () if str(text).strip())
            new, self.given[reader] = self.words[self.given.get(reader, 0):], len(self.words)
            return new


class HeldAsks(Asks):
    """A question only a person can answer is filed in their Quest asks, where there is a quest to file it on. A class because it is the port's shape."""

    def __init__(self, client_factory: Optional[Callable[[], Any]], quest_id: str):
        self.client_factory, self.quest_id = client_factory, quest_id

    def file(self, question: str, result: DeepResult, blocker: str) -> str:
        if not (self.client_factory and self.quest_id):
            return ""      # the report then says the question could not be filed, and states it
        filed = optional("their asks", lambda: self.client_factory().create_decision(question, quest_id=self.quest_id, default_on_silence="hold"))
        return str(getattr(filed, "id", "") or "")


@dataclass(frozen=True)
class Work:
    """What one turn gives the worker."""
    wired: Wired
    vendor: Any                                  # the turn's TurnVendor
    cancelled: Callable[[], bool]
    heard: Heard
    say: Callable[[str], None]
    voice: str = ""
    model: str = ""                              # the tier or model the person picked
    control: Any = None
    session: str = ""                            # a stored worker session the first piece goes on in


def models_for(work: Work) -> Tuple[str, ...]:
    """The deep worker's ladder: the person's own model alone, else the tiers from the one they picked or the hub's default start."""
    tier = pure_tier(work.model)
    if work.model and not tier:
        return (work.model,)
    config, registry = work.wired.services.config, work.wired.services.registry
    configured = list(getattr(config, "deep_model_ladder", None) or [])
    operator = (getattr(config, "deep_difficulty_models", None) or {}).get("normal")
    plan = optional("the deep model ladder", lambda: plan_start(registry, configured_ladder=configured, operator_model=operator,
                                                                operator_var="QAR_DEEP_MODEL_NORMAL", requested_tier=tier or None))
    return tuple(plan.ladder if plan else configured or fallback_ladder(registry, []) or ("",))


def rules_for(work: Work) -> WorkRules:
    config, models = work.wired.services.config, models_for(work)
    if config is None:
        return WorkRules(models)
    return WorkRules(models, max_turns=config.deep_max_turns, max_iterations=config.deep_goal_max_iterations,
                     token_budget=config.deep_goal_token_budget or 0, tool_failure_attempts=config.deep_tool_failure_attempts)


def runners_of(wired: Wired) -> Tuple[Any, ...]:
    """The workers one goal may be tried with, cheapest first."""
    return tuple(wired.services.deep_runner_ladder) or (wired.means.deep_worker,)


def measure_for(work: Work, goal: str, run_id: str, quest_id: str) -> Measure:
    """The goal's metric record, kept where the lane can make one."""
    services = work.wired.services
    if services.goal_iteration is None:
        return Measure()
    tools = services.tools
    ledger = getattr(tools, "ledger", None)
    metrics = GoalMetrics.for_goal(tools, services.goal_iteration, run_id, task_id=None, request=goal,
                                   working_dir=working_dir_of(runners_of(work.wired)[-1], None), status=work.say, quest_id=quest_id or None)
    # A worker started here is not given record_metric_result, so it is never resumed to ask for a row it cannot write.
    metrics.gate_applies = False
    return KeptMetrics(metrics, ledger, run_id)


def verifier(work: Work, context: str) -> Callable[[str, str, DeepResult], Mapping[str, Any]]:
    """``verify(goal, brief, result)`` by goal completion's done-check, the one queued tasks use, counted with the turn's tokens."""
    services = work.wired.services
    judge = Judge(services.registry, lambda model: provider_for_model(services.registry, work.vendor.provider, model),
                  getattr(services.config, "verify_tier", "") or "balanced", getattr(services.config, "planner_tier", "") or "fast")

    def verify(goal: str, brief: str, result: DeepResult) -> Mapping[str, Any]:
        judged = Judged(goal, brief, result.output or "", persona=work.voice or "", context=context, observations=result.observations,
                        observations_reported=bool(result.observations_reported), coverage=result.coverage)
        verdict, why = work.vendor.counted(lambda: check(judge, judged))
        if verdict is None:
            raise RuntimeError(why or "verification did not run")
        return verdict
    return verify


def learned_meta(requester: str, quest_id: str) -> Dict[str, Any]:
    """Whose cards a run's notes are written to, as the turn's reads scope them."""
    meta: Dict[str, Any] = {"user_id": requester} if requester and requester != UNKNOWN_PERSON else {}
    return {**meta, "scope_tags": [quest_scope_key(quest_id)]} if quest_id else meta


def working(work: Work) -> Callable[..., DeepResult]:
    """``one(goal, brief, preamble, requester, quest_id, run_id, emit)`` works one goal to its end. A stored session is gone on with once."""
    session = [work.session] if work.session else []
    wired, services = work.wired, work.wired.services

    def one(goal: str, brief: str, preamble: str, requester: str, quest_id: str, run_id: str, emit: Callable[[Any], None]) -> DeepResult:
        options: Dict[str, Any] = {"context_preamble": preamble or work.voice, "requester_user_id": requester, "quest_id": quest_id, "run_id": run_id,
                                   "control": work.control, "emit": emit, "cancel_check": work.cancelled}
        ladder = runners_of(wired)
        ports = WorkPorts(
            runners=ladder, verify=verifier(work, preamble), say=work.say, asks=HeldAsks(wired.means.client_factory, quest_id),
            measure=measure_for(work, goal, run_id, quest_id), options={name: value for name, value in options.items() if value},
            cancelled=work.cancelled, added=lambda: work.heard.read("worker"), limited=lambda model: usage_limit.model_limit(model) is not None,
            fallback=lambda current: tuple(fallback_ladder(services.registry, list(current)) or fallback_ladder(services.registry, [])))
        updater = CardUpdater(services.config, work.vendor.provider, services.registry, services.context_assembler)
        records, specs = records_brief(goal, goal, working_dir_of(ladder[-1], None), services, status=work.say)
        result = work_until_met(goal, brief + records + notes_asked(updater, ladder[-1]), ports, rules_for(work), session.pop() if session else "")
        result.spec_refs = specs
        result.model_written = not getattr(ladder[-1], "uses_deep_model", True)
        updater.after_runs([result], goal, ctx_meta=learned_meta(requester, quest_id),
                           written=lambda count: log.info("Updated %d context card(s) for next time.", count))
        return result
    return one
