"""A queued task on the hub's request flow, with what the executor was built from: its provider, models, operations, worker, verifier and asks.

Role: the host edge. It translates the executor's parts into what ``run_task`` takes and decides nothing about a request."""
from __future__ import annotations

import logging
import time
import uuid
from dataclasses import dataclass, field, replace
from typing import Any, Callable, Mapping, Optional, Sequence

from hubofhubs.api import FUTURE_CONTEXT_VIA_FIELD, DeepResult, Mode, ProgressEvent, run_goal_accepts, usage_limit

from quest_ai_runner.body.hands.system_operations.entries import Held
from quest_ai_runner.body.internal_context.quest.client.autopilot_ask_context import CHANGES_ASK
from quest_ai_runner.body.configuration.runtime_settings import core_settings
from quest_ai_runner.body.hands.system_operations.entries import Means
from quest_ai_runner.body.hands.system_operations.goal_worker import GoalWorker
from quest_ai_runner.body.internal_context.run_store.task_result import TaskResult
from quest_ai_runner.consciousness.judgment_calls import ask_lookups
from quest_ai_runner.consciousness.judgment_calls.blocked_ask import condensed, file_blocked_ask
from quest_ai_runner.consciousness.judgment_calls.finished_work_judgment import needs_person
from quest_ai_runner.consciousness.judgment_calls.run_asks import mark as run_asks_mark
from quest_ai_runner.consciousness.judgment_calls.worker_ask_adoption import adopt_worker_asks
from quest_ai_runner.consciousness.request_intake.chat_learning import learn_after
from quest_ai_runner.consciousness.request_intake.chat_turn import Models
from quest_ai_runner.consciousness.request_intake.host_means import TurnVendor, guide_of, optional
from quest_ai_runner.consciousness.request_intake.task_findings import put_up_change, put_up_findings
from quest_ai_runner.consciousness.request_intake.task_host import TaskHost
from quest_ai_runner.consciousness.request_intake.task_turn import QueuedTask, run_task
from quest_ai_runner.intelligence.critical_thinking.goal_completion.goal_verifier import Judge, Judged, check
from quest_ai_runner.intelligence.critical_thinking.goal_completion.result_form import fixed_form
from quest_ai_runner.body.configuration.services import Services
from quest_ai_runner.intelligence.critical_thinking.goal_completion.records_brief import records_brief
from quest_ai_runner.intelligence.critical_thinking.goal_completion.worked_goal import Asks, Measure, WorkPorts, WorkRules, work_until_met
from quest_ai_runner.intelligence.critical_thinking.metric_translation.goal_metrics import GoalMetrics, working_dir_of
from quest_ai_runner.intelligence.higher_mind.guidance.selection import guidance_block, selected_cards
from quest_ai_runner.intelligence.subconscious.context_retriever.card_update import CardUpdater
from quest_ai_runner.intelligence.subconscious.context_retriever.exploration_trail import record_run_trail, scope_keys, where_things_are
from quest_ai_runner.intelligence.subconscious.context_retriever.goal_context import GoalContext
from quest_ai_runner.self.integrity.prompts.auxiliary_prompts import DEEP_FUTURE_CONTEXT_FIELD_INSTRUCTION, DEEP_FUTURE_CONTEXT_INSTRUCTION
from quest_ai_runner.world.model_plumbing.model_tier_chooser.deep_model_selection import fallback_ladder
from quest_ai_runner.world.model_plumbing.model_tier_chooser.deep_models import DeepModels
from quest_ai_runner.world.model_plumbing.model_tier_chooser.work_model import rung_allowed
from quest_ai_runner.world.model_plumbing.vendor_model_caller.provider_call import provider_for_model
from quest_ai_runner.world.tools.worker_result import future_context_channel

log = logging.getLogger("quest-ai-runner.task_edge")

RECORDS_THROUGH_OPERATIONS = ("\n\nQuest records (quests, goals, tasks, asks, notes) are changed through the system's operations, not by you: do not write to "
                              "Quest with its API or client unless this brief gives you the command for it. Say in your report what should change.")


@dataclass(frozen=True)
class TaskRun:
    """What the executor knows about one task by the time it runs it."""
    brief: str
    client: Any
    sink: Any
    cancelled: Callable[[], bool]
    drain: Callable[[], Sequence[str]]
    about: str = ""
    quest_id: str = ""
    meta: Mapping[str, Any] = field(default_factory=dict)
    voice: str = ""
    model_hint: str = ""
    working_dir: str = ""
    control: Any = None
    resume_session_id: str = ""
    goal: str = ""                     # the done-standard the task already states
    attachments: Sequence[Mapping[str, Any]] = ()     # what came with the task, as chat hands a message's files over
    has_files: bool = False            # files are attached (read here or only by the worker): every change waits for the person's yes


@dataclass(frozen=True)
class Told:
    """Who said what, as the write-back reads it."""
    words: str
    person: str
    subject: str
    meta: Mapping[str, Any]
    shared: bool = False                 # a task's run is read by nobody else in a conversation
    docs_only: bool = False


class TaskAsks(Asks):
    """The asks of one task's run: a worker's own ask adopted, else one found in the run's record, else one filed for what a verdict or the judgment
    says needs a person. A class because it remembers where the attempt started."""

    def __init__(self, sink: Any, registry: Any, provider_for: Callable[[str], Any], planner_tier: str, run: TaskRun, host: TaskHost):
        self.sink, self.registry, self.provider_for, self.planner_tier = sink, registry, provider_for, planner_tier
        self.run, self.host = run, host
        self.key = str(run.meta.get("task_id") or "")
        self.before: frozenset = frozenset()
        self.marked = 0

    def mark(self) -> None:
        self.before = ask_lookups.open_ids_for_quest(self.sink, self.run.quest_id)
        self.marked = run_asks_mark(self.key)

    def filed(self, result: DeepResult) -> str:
        if result.deferred:
            return str(result.decision_id or "")
        if self.sink is not None:
            adopted = adopt_worker_asks(self.sink, quest_id=self.run.quest_id, before=self.before, meta=dict(self.run.meta))
            if adopted:
                return str(adopted[-1]["decision_id"])
        return str(ask_lookups.existing_id(self.sink, result.decision_id) or ask_lookups.run_filed_id(self.sink, self.key, self.marked) or "")

    def needed(self, output: str, brief: str) -> str:
        if self.sink is None:
            return ""
        meta = self.run.meta
        judged = needs_person(self.registry, self.provider_for, lambda quest: ask_lookups.standing_context(self.sink, quest), output, brief,
                              self.run.quest_id, str(meta.get("asker_user_id") or meta.get("requester_user_id") or ""))
        ask = judged.get("person_needed") and judged.get("decision") == "ask"
        return str(judged.get("question") or "").strip() if ask else ""

    def file(self, question: str, result: DeepResult, blocker: str) -> str:
        primary = self.provider_for("")
        file_blocked_ask(self.sink, lambda text: condensed(self.registry, primary, self.planner_tier, text), Emitting(self.host),
                         dict(self.run.meta), result, {"blocker": blocker}, question=question)
        return str(result.decision_id or "")


class Emitting:
    """What an ask's filing emits its events through."""

    def __init__(self, host: TaskHost):
        self.host = host

    def emit(self, event: ProgressEvent) -> None:
        self.host.sink.update(event, Mode.BACKGROUND)


class KeptMetrics(Measure):
    """The metric record of one goal, kept by ``GoalMetrics`` from the runner's own record of its tool calls."""

    def __init__(self, metrics: GoalMetrics, ledger: Any, key: str, trail: Callable[[DeepResult], Any] = lambda result: None,
                 offer: Callable[[], str] = str):
        self.metrics, self.ledger, self.key, self.trail, self.offer = metrics, ledger, key, trail, offer
        self.start = 0

    def begin(self) -> str:
        head = str(self.metrics.begin() or "").strip()
        # Only a run with a metric is offered the tool that records a result, and only such a run is asked for one.
        self.metrics.gate_applies = bool(self.metrics.gate_applies and self.metrics.has_metric())
        if self.metrics.gate_applies:
            head = "\n\n".join(part for part in (head, self.offer()) if part)
        self.start = self.ledger.mark(self.key) if self.ledger is not None else 0
        return head

    def after(self, result: DeepResult) -> DeepResult:
        self.trail(result)      # what this attempt read and changed is where the next run starts
        result = self.metrics.merge(result)
        self.metrics.note_attempt(result, self.ledger.since(self.key, self.start) if self.ledger is not None else [])
        self.start = self.ledger.mark(self.key) if self.ledger is not None else 0
        return result

    def nudge(self, result: DeepResult, attempt: int, most: int, resumable: bool) -> str:
        return str(self.metrics.nudge(result) if self.metrics.wants_nudge(attempt, most, resumable) else "")

    def finish(self, result: DeepResult) -> None:
        self.metrics.finish(result)


def notes_asked(updater: CardUpdater, runner: Any) -> str:
    """The instruction to leave notes for later runs, for the channel the runner declares; "" where no store keeps context cards."""
    if not updater.active():
        return ""
    by_field = future_context_channel(runner) == FUTURE_CONTEXT_VIA_FIELD
    return DEEP_FUTURE_CONTEXT_FIELD_INSTRUCTION if by_field else DEEP_FUTURE_CONTEXT_INSTRUCTION


def card_updater(services: Services) -> CardUpdater:
    return CardUpdater(services.config, services.provider, services.registry, services.context_assembler)


def raising(models: DeepModels, selection: Optional[Mapping[str, Any]]) -> Callable[[str, str], Optional[Mapping[str, Any]]]:
    """One rung up for this task only, through the hub's escalation rule: it needs a specific finding and records why."""
    chosen = [selection]

    def raise_tier(model: str, finding: str) -> Optional[Mapping[str, Any]]:
        moved = models.escalate_deep_choice(chosen[0], model, "stop_decision", finding)
        if moved:
            chosen[0] = {**(chosen[0] or {}), **moved}
        return moved
    return raise_tier


def working_of(services: Services, run: TaskRun, host: TaskHost) -> Callable[[str, str, str, str, str], DeepResult]:
    """How one goal of this task is worked: the config's worker ladder, verifier, model ladder and limits."""
    session = [run.resume_session_id] if run.resume_session_id else []      # a stored session is gone on with once, by the first piece
    def provider_for(model: str) -> Any:
        return provider_for_model(services.registry, services.provider, model)

    judge = Judge(services.registry, provider_for, services.config.verify_tier, services.config.planner_tier)
    context = GoalContext(services.config, services.context_assembler, services.recent_context, services.conversation_store, services.retrieval)
    standards = guidance_block(selected_cards(services.guidance, run.brief, run.meta, services.config.guidance_topk,
                                              core_settings().guidance_selection_timeout_seconds))

    def work(goal: str, brief: str, preamble: str, requester: str, quest_id: str) -> DeepResult:
        run_id = uuid.uuid4().hex
        meta = dict(run.meta)
        own = optional("the goal's context", lambda: context.assemble_for_goal(goal, ctx_meta=meta)) or ""
        allowed = meta.get("deep_allowed_models")
        chooser = DeepModels(services.registry, services.config)
        models, selection = chooser.deep_model_plan(run.model_hint or None, standards, None, standing_model=meta.get("deep_standing_model"),
                                                    allowed_models=allowed)

        def verify(wanted: str, task_brief: str, result: DeepResult) -> Optional[Mapping[str, Any]]:
            verdict, why = check(judge, Judged(wanted or "", task_brief or "", result.output or "", persona=run.voice or "", standards=standards, context=own, task=run.brief,
                                               observations=result.observations, observations_reported=bool(result.observations_reported),
                                               coverage=result.coverage))
            if verdict is None:
                raise RuntimeError(why or "verification did not run")
            return verdict

        def relay(event: Any) -> None:
            host.sink.update(event, Mode.BACKGROUND)

        runners = services.deep_runner_ladder or (services.deep_runner,)
        folder = working_dir_of(runners[-1], run.working_dir or None)
        keys = scope_keys(meta)
        where = where_things_are(folder, keys)      # in the preamble, or in the brief of a runner that takes none
        takes_preamble = run_goal_accepts(runners[0], "context_preamble")
        notes = "" if run.has_files else notes_asked(card_updater(services), runners[-1])      # nothing a file says is kept for later runs
        brief = "\n\n".join(part for part in (brief, "" if takes_preamble else where) if part) + notes + RECORDS_THROUGH_OPERATIONS

        pins = meta.get("tool_pins") or ()
        ids = "".join(f"\nThis run's {name} is {value}: add --{name} {value} to a call that takes it." for name, value in
                      (("quest", quest_id or run.quest_id), ("task", meta.get("task_id"))) if value)
        def tools_block() -> str:
            block = services.tools.render_deep_block(f"{run.brief}\n{goal}", k=0, pins=pins)
            return f"{block}{ids}" if block else ""

        if pins and services.tools is not None:
            brief += f"\n\n{tools_block()}"
        own_request = str(meta.get("task_request") or "") or run.brief
        records, specs = records_brief(own_request, goal, folder, services, status=host.say, path=f"task:{meta.get('task_id')}" if meta.get("task_id") else "")
        brief += records
        options = {"context_preamble": "\n\n".join(part for part in (preamble or run.voice, own, where) if part), "requester_user_id": requester,
                   "quest_id": quest_id or run.quest_id, "working_dir": run.working_dir, "run_id": run_id, "control": run.control,
                   "emit": relay, "cancel_check": host.stopped}
        ledger = getattr(services.tools, "ledger", None) if services.tools is not None else None
        key = str(meta.get("task_id") or run_id)
        metrics = GoalMetrics.for_goal(services.tools, services.goal_iteration, run_id, task_id=meta.get("task_id"), request=f"{run.brief}\n{goal}",
                                       working_dir=folder, status=host.say, quest_id=run.quest_id or None)
        allows = None if allowed is None else (lambda model: rung_allowed(model, allowed))
        ports = WorkPorts(
            runners=runners, verify=verify, say=host.say, asks=TaskAsks(services.escalation, services.registry, provider_for, services.config.planner_tier, run, host),
            measure=KeptMetrics(metrics, ledger, key, lambda result: record_run_trail(folder, keys, result.session_id),
                                offer=str if pins else tools_block),
            raise_tier=raising(chooser, selection),
            options={name: value for name, value in options.items() if value}, cancelled=host.stopped, added=lambda: host.added("worker"),
            limited=lambda model: usage_limit.model_limit(model) is not None,
            fallback=lambda current: tuple(m for m in (fallback_ladder(services.registry, list(current), allows) or fallback_ladder(services.registry, [], allows))
                                           if usage_limit.model_limit(m) is None),
            widen=lambda query, attempt: context.widen_for_goal(goal, query, attempt, ctx_meta=meta),
            fix_form=lambda output, gap, task_brief: fixed_form(services.registry, provider_for, output, gap=gap, brief=task_brief) or "")
        cfg = services.config
        rules = WorkRules(models=tuple(str(m or "") for m in models), max_turns=cfg.deep_max_turns, max_iterations=cfg.deep_goal_max_iterations,
                          token_budget=cfg.deep_goal_token_budget or 0, tool_failure_attempts=cfg.deep_tool_failure_attempts)
        result = work_until_met(goal, brief, ports, rules, session.pop() if session else "")
        result.model_written = not getattr(runners[-1], "uses_deep_model", True)
        result.spec_refs = specs
        return result
    return work


def holding(client: Any, meta: Mapping[str, Any], person: str) -> Callable[[Held], str]:
    """``Means.hold`` of a task with attached files: each change becomes an ask of the person, which Quest carries out once they say yes."""
    def hold(held: Held) -> str:
        return put_up_change(client, held, person, str(meta.get("task_id") or ""))
    return hold


def run_queued_task(services: Services, run: TaskRun) -> TaskResult:
    """Run one task through the request flow and have the finished record written back."""
    meta = dict(run.meta)
    person = str(meta.get("requester_user_id") or meta.get("task_owner_user_id") or "")
    host = TaskHost(run.sink, person, run.cancelled, run.drain)
    worker = GoalWorker(working_of(services, run, host), run.brief, run.goal, able=services.deep_runner is not None)
    host.paused = lambda: bool(worker.results and worker.results[-1].paused)
    client = run.client
    provider = services.provider

    def ask(prompt: str) -> str:
        return provider.answer([{"role": "user", "content": prompt}], model=services.registry.resolve_tier("fast"))

    assembler = services.context_assembler
    means = Means(registry=services.tools, client_factory=lambda: client, retrieval=services.retrieval, assembler=assembler, web=services.web,
                  guidance=services.guidance, guide=guide_of(lambda: client), ask_model=ask)
    if run.has_files:
        means = replace(means, hold=holding(client, meta, person), held_where="in your asks")
    models = Models(TurnVendor(provider), services.registry.resolve_tier, sees_pictures=bool(run.attachments))
    hand_first = run.goal or (f"Go on with this task: {' '.join(run.brief.split())}" if run.resume_session_id else "")
    task = QueuedTask(run.brief, person=person, quest_id=run.quest_id, about=run.about, now=time.strftime("%Y-%m-%dT%H:%M%z (%A)"), voice=run.voice,
                      meta=meta, hand_first=hand_first, private_roots=tuple(getattr(services.config, "private_path_roots", ()) or ()),
                      folder=working_dir_of(services.deep_runner, run.working_dir or None) or "", attachments=tuple(run.attachments),
                      changes_wait=run.has_files)
    asking = CHANGES_ASK.set(run.has_files)      # the worker's process and what it starts are told too
    try:
        result = run_task(task, means, models, host, worker)
    finally:
        CHANGES_ASK.reset(asking)
    if worker.refused_login is not None:
        raise worker.refused_login      # the executor holds the task until someone signs in again
    if not run.has_files:
        learn(assembler, services.config.pathway_log, task, result)
    put_up_findings(client, models, run.quest_id, str(meta.get("task_request") or "") or run.brief, meta, result)
    if not run.has_files:
        card_updater(services).after_runs(result.deep_results, task.brief, ctx_meta=meta,
                                      written=lambda count: log.info("Updated %d context card(s) for next time.", count))
    return result


def learn(assembler: Any, pathways: Any, task: QueuedTask, result: TaskResult) -> None:
    """Every run writes back: what it drew on and what it said, on a thread of its own."""
    if result.record is None:
        return
    learn_after(Told(task.brief, task.person, task.quest_id, task.meta or {}), result.record, result.text, assembler, pathways)
