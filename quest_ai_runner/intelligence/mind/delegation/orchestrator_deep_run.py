"""Running a deep goal: attempts, continuation, verification and result.

A mixin of ``Orchestrator`` (see ``orchestrator.py``): methods only, state lives on the instance.
"""
from __future__ import annotations

import threading
from typing import Any, Callable, Dict, List, Optional, Tuple

from quest_ai_runner.self.integrity.prompts.auxiliary_prompts import (
    DEEP_ASK_OWNERSHIP_NOTE, DEEP_FUTURE_CONTEXT_FIELD_INSTRUCTION, DEEP_FUTURE_CONTEXT_INSTRUCTION, SELF_INITIATED_READ_ONLY_INSTRUCTION,
    STANDING_ASK_NOTE)
from hubofhubs.api import ScopedThreadPoolExecutor as ThreadPoolExecutor
from hubofhubs.api import DeepResult, FUTURE_CONTEXT_VIA_FIELD, ProgressEvent, runner_starts_background_work, runner_uses_deep_model
from hubofhubs.api import (
    CONTINUE, continue_decision, coverage_gap, coverage_progress, interim_data, parse_coverage, render_continue_plan, render_coverage_line)
from hubofhubs.api import EVENT_EXEC, EVENT_INTERIM, EVENT_MILESTONE, EVENT_STATUS
from quest_ai_runner.body.internal_context.adapters_values import PlanDecision
from quest_ai_runner.world.model_plumbing.model_tier_chooser.deep_model_selection import fallback_ladder, pure_tier, start_status_text
from quest_ai_runner.intelligence.mind.delegation.work_model import rung_allowed
from quest_ai_runner.intelligence.critical_thinking.esoi_application import solution_consideration
from quest_ai_runner.intelligence.critical_thinking.metric_translation.goal_metrics import GoalMetrics, run_hint, working_dir_of
from quest_ai_runner.intelligence.mind.delegation import launch_failure
from quest_ai_runner.intelligence.mind.delegation.run_facts import RunFacts
from quest_ai_runner.intelligence.mind.delegation.exploration_trail import record_run_trail, scope_keys, where_things_are
from quest_ai_runner.world.model_plumbing.model_tier_chooser import usage_limit
from quest_ai_runner.intelligence.mind.delegation.goal_runner import cli_safe_model
from hubofhubs.api import ExecutionFact, ExecutionRecord, classify_exec_phase
from quest_ai_runner.intelligence.mind.context_intake.planner_context import _is_discovery_obs, _render_gathered
from quest_ai_runner.intelligence.mind.planner.orchestrator_decisions import _truncate_goal, apply_quest_data_ladder_guard
from quest_ai_runner.intelligence.mind.planner.orchestrator_decide_tool import DEFERRED_RUNNER_KEY
from quest_ai_runner.consciousness.judgment_calls.interface import StagedPlanRunner
from hubofhubs.api import count_tasks, is_staged, split_plan, step_allows, tasks_flat, tasks_in
from quest_ai_runner.intelligence.mind.orchestrator_constants import (
    CONTINUE_AFTER_DECISION_NOTE, DEEP_ATTEMPT_BACKSTOP, DEEP_CONTINUATION_TURN_MULTIPLIER_CAP, NOT_STARTED_AFTER_DECISION_NOTE, NO_DEEP_EXECUTOR_TEXT, log,
    result_reports_something)
from quest_ai_runner.intelligence.mind.delegation.orchestrator_capabilities import (
    _run_goal_accepts_context_preamble, _run_goal_accepts_emit, _run_goal_accepts_resume_session_id, _run_goal_accepts_run_id,
    _run_goal_accepts_working_dir, run_goal_accepts_cancel_check, run_goal_accepts_control, run_goal_accepts_gathered_observations,
    run_goal_accepts_is_subgoal, run_goal_accepts_quest_id, run_goal_accepts_requested_model, run_goal_accepts_requester_user_id)
from quest_ai_runner.intelligence.mind.response_writer.orchestrator_text import (
    future_context_channel, mark_ceiling_stop, normalize_future_context, _strip_future_context, ellipsize, sentence)
from quest_ai_runner.intelligence.mind.response_writer.orchestrator_turn import TurnCardCache, _Emitter
from quest_ai_runner.intelligence.mind.delegation.requester import requester_from_meta
from hubofhubs.api import (
    STUCK_OUTPUT_ALIKE, STUCK_REASON_ALIKE, ToolOutcome, alike, changed_something, describe_failure, repeated_failure, unrecovered_failures)
from quest_ai_runner.intelligence.mind.orchestrator_types import OrchestratorResult
from quest_ai_runner.consciousness.judgment_calls.ask_policy import blocks_on_person, stop_reason_of
from quest_ai_runner.intelligence.mind.delegation.worker_ask_adoption import adopt_worker_asks
from quest_ai_runner.consciousness.judgment_calls.run_asks import mark as run_asks_mark
from types import SimpleNamespace

from quest_ai_runner.intelligence.mind.response_writer.orchestrator_turn_messages import adopt_turn_ask, file_blocked_ask, maybe_send_interim


def interim_text(output: str, coverage: Any, next_step: str) -> str:
    """The text of an interim event: the partial output, the coverage line, and a code-written "still working" line."""
    parts = [_strip_future_context(output).strip(), render_coverage_line(coverage)]
    step = (next_step or "").strip().rstrip(".")
    parts.append("This is a partial result and the goal is not met yet. Still working"
                 + (f": {step}." if step else "."))
    return "\n\n".join(p for p in parts if p)


def ask_ownership_note(ctx_meta: Optional[Dict[str, Any]]) -> str:
    """The closing note of a deep brief on who raises the ask when only a person can unblock the work. Standing work (a run the
    autopilot composed, ``standing_work`` in the meta, set by the executor from the task's kind) raises its own ask and keeps working;
    a thread turn with a person waiting leaves the one ask to the runner (judgment_calls/ask_policy.py); a run for nobody gets no note."""
    meta = ctx_meta or {}
    if meta.get("standing_work"):
        return STANDING_ASK_NOTE
    if meta.get("asker_user_id") or meta.get("requester_user_id"):
        return DEEP_ASK_OWNERSHIP_NOTE
    return ""


class DeepRunMixin:
    """Running a deep goal: attempts, continuation, verification and result."""

    def _staged_hand_off_runner(self, flat: List[Dict[str, Any]], plans: List[Any], plan: PlanDecision,
                                user_message: str, runner_override: Optional[Any]) -> Optional[Any]:
        """The runner a staged plan is offered to: the one a SINGLE task of it would run on.

        A pinned ``runner_override`` is the caller's own choice. Otherwise the runner is resolved the
        way ``run_one`` resolves it: the consumer's classifier (when wired) names a runner from the
        message, the goal and the brief, else the default ladder's last rung. The reserved queue key
        is never classifier-selectable, so it is not chosen here either. Only a runner satisfying the
        ``StagedPlanRunner`` port counts; any other (an inline runner that edits quest data in
        process, say) leaves the plan to the ordinary in-process run, which honours ``run_when``.
        """
        if runner_override is not None:
            return runner_override if isinstance(runner_override, StagedPlanRunner) else None
        first = (flat or [t for p in plans for stage in p for t in stage])[:1]
        goal = ((first[0].get("goal") if first else None) or plan.goal or user_message or "").strip()
        brief = ((first[0].get("brief") if first else None) or goal).strip()
        chosen: Optional[Any] = None
        if self.deep_runners and self.deep_runner_classifier is not None:
            try:
                key = self.deep_runner_classifier(user_message, goal, brief)
            except Exception as e:  # noqa: BLE001 -- the classifier failing must never block a run
                log.warning(f"deep_runner_classifier failed ({e}); the staged plan runs in process")
                return None
            if key == DEFERRED_RUNNER_KEY or key not in self.deep_runners:
                return None
            chosen = self.deep_runners[key]
        elif self.deep_runner_ladder:
            chosen = self.deep_runner_ladder[-1]
        return chosen if isinstance(chosen, StagedPlanRunner) else None

    def _hand_off_staged_plan(self, subtasks: List[Any], plan: PlanDecision, user_message: str,
                              runner_override: Optional[Any], self_initiated: bool,
                              user_ordered: bool) -> Optional[OrchestratorResult]:
        """Offer a staged plan (hubofhubs.orchestrate.staged_plan) to a runner that can realise it as real stages.

        One plan per top-level SEQUENCE (independent sequences never share a stage), each offered as
        ``run_staged_plan(goal=, stages=)``; the top-level tasks that stand alone go to the same runner
        as ordinary goals. The runner is the one a single task would run on (``_staged_hand_off_runner``)
        and must satisfy ``StagedPlanRunner``; the quest-data brief guard is applied to every task as it
        is for a single deliberate-choice task. None means "run it in process as usual": no such runner,
        a self-initiated escalation the user did not order, or the runner handed the FIRST plan back
        before anything was started. A runner that raises, or hands back a later plan, yields a failed
        result for it rather than running a half-made plan twice.
        """
        flat, plans = split_plan(subtasks)
        runner = self._staged_hand_off_runner(flat, plans, plan, user_message, runner_override)
        if runner is None or not plans:
            return None
        if self_initiated and not user_ordered and runner_starts_background_work(runner):
            return None
        quest_data = getattr(plan, "deep_target", None) == "quest_data"

        def guarded(brief: Optional[str], goal: str) -> str:
            text = (brief or "").strip() or goal
            if quest_data:
                _ladder, text = apply_quest_data_ladder_guard([runner], text, deliberate_choice=True)
            return text

        goal_of = lambda t: (t.get("goal") or "").strip() or user_message  # noqa: E731
        overall = (plan.goal or "").strip() or user_message
        results: List[DeepResult] = []
        goals: List[str] = []
        for number, stages in enumerate(plans):
            offered = [[{"goal": goal_of(t), "brief": guarded(t.get("brief"), goal_of(t)),
                         "run_when": t.get("run_when") or "always"} for t in stage] for stage in stages]
            try:
                res = runner.run_staged_plan(goal=overall, stages=offered)
            except Exception as e:  # noqa: BLE001 -- surfaced as a failed hand-off, never re-run in process
                log.error(f"staged plan hand-off failed: {e}")
                res = DeepResult(met=False, error=f"{type(e).__name__}: {e}")
            if res is None:
                if number == 0:
                    return None  # nothing was started: the in-process run takes the whole plan
                res = DeepResult(met=False, error="the runner did not take this part of the plan")
            results.append(res)
            goals.extend(goal_of(t) for stage in stages for t in stage)
        run_goal = getattr(runner, "run_goal", None)
        for task in flat:
            goal = goal_of(task)
            goals.append(goal)
            if not callable(run_goal):
                results.append(DeepResult(met=False, error="the runner cannot run a single goal"))
                continue
            try:
                results.append(run_goal(goal=goal, brief=guarded(task.get("brief"), goal)))
            except Exception as e:  # noqa: BLE001
                log.error(f"hand-off of a standalone task of a staged plan failed: {e}")
                results.append(DeepResult(met=False, error=f"{type(e).__name__}: {e}"))
        return OrchestratorResult(kind="deep", deep_results=results, goals=goals, rationale=plan.rationale)

    def _run_deep(self, plan: PlanDecision, user_message: str, model: str,
                  emit: Optional[_Emitter] = None,
                  rep_preamble: Optional[str] = None,
                  exec_record: Optional[ExecutionRecord] = None,
                  gathered: Optional[List[Dict[str, Any]]] = None,
                  quality_standards: Optional[str] = None,
                  pending_inputs: Optional[Callable[[], List[str]]] = None,
                  model_hint: Optional[str] = None,
                  ctx_meta: Optional[Dict[str, Any]] = None,
                  cancel_check: Optional[Callable[[], bool]] = None,
                  runner_override: Optional[Any] = None,
                  working_dir_override: Optional[str] = None,
                  resume_session_id: Optional[str] = None,
                  self_initiated: bool = False,
                  user_ordered: bool = False,
                  run_control: Optional[Any] = None,
                  card_context: Optional[TurnCardCache] = None) -> OrchestratorResult:
        # ``card_context``: this turn's ``TurnCardCache``. A deep run with exactly ONE goal serves
        # the same request the turn-start assembly already did, so that goal REUSES it (a finished
        # one is handed over, a still-running or timed-out one is waited for within the assembly
        # budget) instead of running a second full assembly on the same store. A fan-out's subgoals
        # each have their own focus and assemble for themselves. None = every goal assembles for
        # itself, as before. Either way the assembly is bounded (``bounded_goal_assembly``).
        # ``run_control``: the ``RunControl`` of THIS run (steer, stop, pause; see
        # ``hubofhubs.ports.control``). It is handed to a worker that declares a ``control`` keyword, and
        # only on a single-goal run: the subgoals of a fan-out run concurrently, and one control
        # handed to several workers could deliver one message to the wrong one. None = today's
        # behaviour, byte-for-byte.
        # ``self_initiated``: this deep run is the orchestrator's OWN escalation (the answer
        # verifier asked for more context, or the last-resort run before giving up), not work the
        # user or the planner asked for. A goal that resolves to a runner whose work outlives the
        # turn (``starts_background_work``, e.g. a consumer's task-queue runner) is then NOT
        # started: its DeepResult comes back ``declined_background`` and the escalation site keeps
        # the answer it has. Found 2026-10-07 in Quest's chat: "Mia loves the yellow paint, I'm
        # buying it tomorrow" got a background task queued to "purchase the paint".
        # ``user_ordered``: the planner's structured verdict said the user's message ordered work
        # (``user_ordered_work(turn_user_intent)``), so a self-initiated run may still start
        # background work. A missing verdict is False here: the conservative side is not starting
        # background work the user did not clearly ask for.
        # ``resume_session_id``: a session left behind by an EARLIER RUN of this thread (see
        # ``Orchestrator.run``). The first attempt of a SINGLE-goal deep run picks it up through
        # the same ``resume_session`` variable the within-run turn-budget continuation uses, so
        # there is exactly one resume path. It is deliberately NOT applied to a fanned-out
        # multi-subgoal run: those subgoals run concurrently, and pointing several workers at one
        # session would interleave them in a single transcript. None = a cold start, as before.
        # ``runner_override``: PIN a specific runner for every goal of this call, bypassing the
        # named-runner classifier. Used by the deferred_deep hand-off in a queued deployment
        # (OrchestratorConfig.deferred_deep_queued) so deferred work always reaches the consumer's
        # queue runner (registry key DEFERRED_RUNNER_KEY) and is never re-routed to an inline
        # runner by the classifier. None = today's resolution, byte-for-byte.
        # Cooperative mid-run cancellation (see ``Orchestrator.run``'s ``cancel_check`` docstring):
        # bail out before spawning any subtask work at all when the caller already reports the run
        # was cancelled. ``goals`` mirrors the "no deep-runner configured" early return above so a
        # caller inspecting a cancelled result still sees which goal(s) were requested.
        #
        # The caller's check is wrapped so a worker that reports ``DeepResult.cancelled`` (it was
        # stopped on request, mid-process) counts as cancelled at once for every check below. The
        # caller's own check is throttled, so it may still read False for a while after the stop.
        user_cancel_check = cancel_check
        stopped_on_request = threading.Event()

        def cancel_check() -> bool:  # noqa: F811 -- deliberately wraps the caller's parameter
            if stopped_on_request.is_set():
                return True
            return bool(user_cancel_check()) if user_cancel_check is not None else False

        if cancel_check():
            _cancelled_goals = [
                (st.get("goal") or "").strip() or user_message
                for st in tasks_flat(plan.deep_subtasks or [{"goal": plan.goal}])
            ]
            return OrchestratorResult(kind="cancelled", goals=_cancelled_goals,
                                      rationale=plan.rationale, exit_reason="cancelled")
        # The single quest this run is about, if any -- used below only for the orphan-decision
        # recovery probe (see ``quest_open_decision_ids``). A multi-quest
        # conversation's ``quest_ids`` is not consulted here: the probe is a best-effort narrowing
        # to ONE quest's decisions, and guessing among several would be worse than skipping it.
        if ctx_meta is not None:
            # Turn-level record that a deep run was attempted (see ``deep_before_giving_up``).
            ctx_meta["deep_attempted"] = True
            # DOCS-FALLBACK GATING (see ``gate_docs_fallback``): by the time a deep run starts,
            # the planner has already BLOCKED on this same turn's reach verdict to build its own
            # prompt, so a non-blocking peek here is free. Every per-goal/widening context
            # assembly for the rest of THIS deep run reads ``ctx_meta``, so stamping it once here
            # covers all of them.
            self.gate_docs_fallback(ctx_meta, user_message)
        quest_id = (ctx_meta or {}).get("quest_id")
        requester_user_id = requester_from_meta(ctx_meta)
        subtasks = (plan.deep_subtasks or [])[: self.cfg.max_deep_subtasks]
        if not subtasks:
            subtasks = [{"goal": _truncate_goal(plan.goal or f"Fully address the request: {user_message}"),
                         "brief": plan.deep_brief or user_message}]
        if runner_override is None and not self._has_deep_execution_capability():
            # No runner configured at all (neither a default runner nor the named registry):
            # surface the goal(s) without executing (caller may spawn). An explicit
            # ``runner_override`` IS the capability (the caller pinned a real runner, e.g. the
            # queued deferred hand-off pinning DEFERRED_RUNNER_KEY), so it bypasses this gate:
            # otherwise a consumer that wires ONLY the queue runner would find the deferred path
            # unreachable and the work would silently never be handed off.
            goals = [(st.get("goal") or "").strip() or user_message for st in tasks_flat(subtasks)]
            # Record each goal as REQUESTED-but-not-executed (neither success nor failure) so the
            # guard knows a re-run is the SAFE remediation here (nothing actually mutated).
            if exec_record is not None:
                for g in goals:
                    exec_record.facts.append(ExecutionFact(goal=g))
            # CARRY THE EXPLANATION ON THE RESULT ITSELF. This used to return with ``text=None``,
            # which left every caller to invent its own account of what happened — and both chat
            # UIs, having nothing to show, fell back to the interim "Executing: <goal>" line and
            # presented it as the answer. The result now states plainly that nothing ran and what
            # to do about it, so the honest wording travels with the result to every consumer
            # (chat UIs, the poll lane's task report, a backend relaying it) instead of being
            # re-derived, or lost, at each one.
            return OrchestratorResult(kind="deep", goals=goals, rationale=plan.rationale,
                                      deep_results=[], text=NO_DEEP_EXECUTOR_TEXT)

        # A STAGED PLAN (hubofhubs.orchestrate.staged_plan) goes to a runner that can realise it as real stages (a
        # consumer's queue runner, say) when one offers ``run_staged_plan``; that runner may hand it
        # back (None) when it cannot take it, and it then runs in process, step by step, below.
        if getattr(self.cfg, "staged_plans", False) and is_staged(subtasks):
            handed = self._hand_off_staged_plan(subtasks, plan, user_message, runner_override,
                                                self_initiated, user_ordered)
            if handed is not None:
                return handed

        # HIERARCHICAL GOAL: the overall user-level goal this turn pursues. When the work fans out
        # into parallel subgoals, each subgoal process must be told the HIGHER goal it serves, so it
        # stays aligned with the whole instead of optimizing its piece in isolation.
        overall_goal = (plan.goal or "").strip() or user_message
        multi = count_tasks(subtasks) > 1
        # An interface that only pushes to the inbox has no control channel of its own: one is built from its pending-input callable, so a note typed during an attempt reaches
        # the live worker, and one the worker took without confirming goes to the next attempt (a fan-out takes notes between attempts only, as before).
        notes = None
        if pending_inputs is not None and run_control is None and not multi:
            from quest_ai_runner.intelligence.mind.delegation.inbox_control import PendingNotes
            notes = PendingNotes(pending_inputs, cancel_check)
            run_control, pending_inputs = notes.run_control(), notes.between_attempts
        # How many goals this call runs in all (a sequential group counts each of its tasks): the
        # turn-start assembly can stand in for a goal only when there is exactly one.
        goal_count = count_tasks(subtasks)
        turn_context = card_context if goal_count == 1 else None
        # Whether the async post-deep card updater is active (toggle on + provider + card-update
        # store). Computed once: it gates appending the FUTURE-CONTEXT instruction to each deep brief.
        card_update_active = self._card_updater_active()

        # The model ladder for THIS deep run, resolved ONCE (every subgoal of a fan-out shares it):
        # an explicit per-task / guidance model pins it (no escalation); otherwise the planner's
        # difficulty rating picks the starting rung and the goal loop escalates from there. The
        # automatic choice is announced once as a status event carrying a structured
        # ``deep_model_selection`` payload, which the task lane records on the task's progress feed.
        # The person's own request in THIS message outranks the standing default (the pinned work
        # model of the conversation or task): it is the newer, more specific ask.
        # The environment's allowed models and default work model ride the run's context meta (the task lane sets them from the
        # environment's work-model configuration): the allowed list limits what the message may ask for as well as every rung, and the default is
        # standing guidance below the person's own choices.
        allowed_models = (ctx_meta or {}).get("deep_allowed_models")
        standing_model = (ctx_meta or {}).get("deep_standing_model")
        typed_request = self.typed_model_request(getattr(plan, "deep_model_request", None))
        if typed_request and allowed_models is not None and not pure_tier(typed_request) and not rung_allowed(typed_request, allowed_models):
            log.info("Deep-worker model requested in the message (%r) is not allowed on this environment; the run keeps its own choice", typed_request)
            typed_request = None
        if typed_request:
            # A model named in the message is a pin; a tier word named there is the person's start tier (an escalation may still move it).
            log.info("Deep-worker model requested in the message: %r (outranks the standing choice %r)",
                     typed_request, model_hint)
            model_hint = typed_request
            model = self.registry.resolve_tier(typed_request)
        planned_deep_models, deep_selection = self.deep_model_plan(
            model_hint, quality_standards, model,
            difficulty=getattr(plan, "deep_difficulty", None),
            difficulty_reason=getattr(plan, "deep_difficulty_reason", None),
            standing_model=standing_model, allowed_models=allowed_models)
        # ANNOUNCED ONLY FOR A RUNNER THAT RUNS THE MODEL, and so only once a goal's runner is
        # resolved (inside ``run_one`` below). A consumer's named runner may answer in-process with
        # its own fixed model, or queue the work for another lane that picks its own; announcing
        # "Starting on sonnet, with a stronger model ready" for those told a person a deep run was
        # starting when none was. Once per deep run, whichever subgoal reaches it first.
        selection_announced = threading.Event()
        # What this run says about itself while it works (helpers, structure, spend, the hub's own stop decision) and when it ends: see ``run_facts``.
        run_facts = RunFacts(emit.emit, goal=user_message) if emit is not None else None
        selection_lock = threading.Lock()
        # SIBLINGS DO NOT PILE UP MORE ASKS, AND THE WINNER IS BY ORDER, NOT BY TIMING: when a subgoal
        # parks on a human decision (``DeepResult.decision_id``) it records its ORDER KEY here (the
        # lowest parked key wins). Every subgoal LATER in order stops before starting a new attempt,
        # so it never produces a second, competing ask. A subgoal EARLIER in order is NOT stopped: it
        # is allowed to finish and park, because the aggregation step keeps the first parked result
        # by order, so which ask reaches the reply must not depend on which subtask parked first.
        # Scoped to a single ``_run_deep`` call; a single-goal turn never sets or checks it
        # (``multi`` guards both).
        parked_lock = threading.Lock()
        parked_order: List[Tuple[int, ...]] = []  # at most one entry: the lowest parked order key

        def order_key(task_index: Any) -> Tuple[int, ...]:
            # task_index is an int (flat fan-out) or "group.step.n" (staged); compare numerically.
            try:
                return tuple(int(p) for p in str(task_index).split("."))
            except ValueError:
                return (0,)

        def stopped_by_earlier_park(task_index: Any) -> bool:
            with parked_lock:
                return bool(parked_order) and order_key(task_index) > parked_order[0]

        def note_parked(task_index: Any) -> None:
            key = order_key(task_index)
            with parked_lock:
                if not parked_order or key < parked_order[0]:
                    parked_order[:] = [key]
        # Which subgoal each result came from (keyed by the result object's id), so a sibling the
        # aggregation step cannot report on (it stopped before it ever ran) is still NAMED in the
        # reply as not done yet instead of vanishing.
        result_goals: Dict[int, str] = {}

        def announce_model_selection(runner: Any) -> None:
            if emit is None or not runner_uses_deep_model(runner):
                return
            with selection_lock:
                if selection_announced.is_set():
                    return
                selection_announced.set()
            if deep_selection is None:
                # Pinned, or never rated: nothing was chosen automatically, but the last thing
                # said before a worker spawns must still say it is starting. The model is named
                # only when the worker can really be given it (``cli_safe_model``): a ladder
                # rung it would replace with its own default must not be claimed.
                first_rung = planned_deep_models[0] if planned_deep_models else None
                emit.status(f"Starting the work on {first_rung}."
                            if first_rung and cli_safe_model(first_rung)
                            else "Starting the work.")
                return
            emit.emit(ProgressEvent(type=EVENT_STATUS, text=start_status_text(deep_selection),
                                    data={"deep_model_selection": dict(deep_selection)}))

        def run_one(task: Dict[str, Any], task_index: int = 0) -> DeepResult:
            goal = (task.get("goal") or "").strip() or f"Fully address: {user_message}"
            brief = (task.get("brief") or goal).strip()
            # EVERY deep process is told BOTH the top input-level goal (the user's actual request)
            # and, when it is a subgoal of a larger fan-out, the overall goal it serves — so it never
            # loses sight of what the user wants while pursuing its specific piece. (Its OWN process
            # goal/done-standard is added separately by compose_goal_prompt.) This header is baked
            # into the base brief, so every retry keeps it alongside the prior output + feedback.
            # The request is shown ONCE. When no plan wrote a separate brief, the brief IS the
            # request (a queued task's whole text), and repeating it under TASK sent the same
            # 110K-character brief twice in one prompt (2026-10-06).
            if brief == (user_message or "").strip():
                brief = "Work the request above, in full: it is this task's whole brief."
            _hdr = [f"USER'S REQUEST (the top-level goal):\n{user_message}"]
            if multi and overall_goal and overall_goal != goal:
                _hdr.append(f"OVERALL GOAL (this process is ONE subgoal serving it, stay aligned):\n"
                            f"{overall_goal}")
                _hdr.append("FOCUS: concentrate on THIS subgoal using the context selected for it "
                            "below. Search for more only if you genuinely need it.")
            # Generate task UUID for matching with JSONL session file
            import uuid
            task_uuid = str(uuid.uuid4())[:8]
            # Show task identifier in brief so user sees which task is running
            task_label = f"TASK {task_index}" if multi else "TASK"
            brief = "\n\n".join(_hdr) + f"\n\n{task_label} [{task_uuid}]: {goal}\n\n" + brief
            # DIRECT TOOLS for the deep worker: the tools relevant to this goal, each with the
            # exact shell command that calls it, so a run that needs (say) to send the quest's
            # mail calls the tool instead of rediscovering how. Absent when no tools are wired.
            if self.tools is not None:
                deep_tools_block = self.tools.render_deep_block(
                    f"{user_message}\n{goal}", pins=(ctx_meta or {}).get("tool_pins") or ())
                if deep_tools_block:
                    if quest_id:
                        deep_tools_block += (f"\nThis run's quest is {quest_id}: add "
                                         f"--quest {quest_id} to a call so tools that take the "
                                         f"quest from context get it.")
                    brief_task_id = (ctx_meta or {}).get("task_id")
                    if brief_task_id:
                        deep_tools_block += (f"\nThis run's task is {brief_task_id}: add "
                                             f"--task {brief_task_id} to a call so tools that "
                                             f"need the task (who asked, what they replied) get it.")
                    deep_tools_block += run_hint(self.tools, task_uuid)
                    brief = brief + "\n\n" + deep_tools_block
            # NOTE: the FUTURE-CONTEXT instruction is appended further down, once the runner that will
            # handle THIS goal is resolved: which of the two instructions applies depends on that
            # runner's ``future_context_channel``. Both are appended only when the updater is active,
            # so a non-updating deployment's deep brief is byte-for-byte unchanged.
            # Per-subtask execution fact — populated from EVENT_EXEC phase ticks (live) and finalized
            # from the DeepResult.met below. Recording per-subtask keeps facts correct even when
            # multiple subtasks run concurrently (each closure owns its own ``fact``).
            fact = ExecutionFact(goal=goal) if exec_record is not None else None

            # PER-GOAL CONTEXT (assembled below, once the goal's runner is known and it is certain
            # the run will start): each deep goal selects its OWN context (its own assembler read +
            # conversation slice for THIS goal), distinct from the shared run-level context_view.
            # ``extra_context`` accumulates additional context pulled on retries that report they
            # did not have enough (the "look at more if it did not learn enough" widening
            # principle). The closure mutates ``extra_context`` across iterations.
            extra_context: List[str] = []
            # The runner picks the run_id (from its session file); we learn it from the first exec
            # event and reuse it to label the completion milestone, so the consumer can attach this
            # task's final output to the same run it streamed.
            captured_run_id: Dict[str, Optional[str]] = {"id": None}

            # Resolve which runner(s) handle THIS goal ONCE per task (not per retry — the
            # classifier's inputs (user_message/goal/brief) don't change across retries of the
            # same task). The result is the LADDER for this goal, cheapest rung first, indexed by
            # attempt in the loop below.
            #
            # Only the DEFAULT path can be multi-rung. A pinned ``runner_override`` and a
            # classifier-selected named runner are both deliberate routing decisions about where
            # this goal belongs, so each collapses to a one-rung ladder: silently prepending a
            # cheaper rung would override a choice the caller/consumer already made.
            runner_ladder: List[Any] = ([runner_override] if runner_override is not None
                                        else list(self.deep_runner_ladder))
            # True once the ladder has been narrowed to ONE rung by a DELIBERATE routing choice
            # (a pinned ``runner_override``, or the classifier matching a named runner) rather
            # than the default multi-rung ladder. The quest-data guard below must not re-route
            # either of those -- they are the caller's/consumer's own choice of where this goal
            # belongs -- but it still appends its brief instruction to them when needed.
            ladder_is_deliberate_choice = runner_override is not None
            if (runner_override is None and self.deep_runners
                    and self.deep_runner_classifier is not None):
                try:
                    # A consumer's classifier is typically a model call, so say so before it runs.
                    if emit is not None:
                        emit.status("Deciding how to run this work.")
                    key = self.deep_runner_classifier(user_message, goal, brief)
                    if key == DEFERRED_RUNNER_KEY:
                        # RESERVED KEY, never classifier-selectable. The queue runner returns a
                        # hand-off receipt, not finished work; routing an ordinary deep turn to it
                        # would give the goal loop a receipt to verify and let the caller report a
                        # queue acknowledgement as completed work. It is reachable ONLY through the
                        # deferred hand-off's explicit runner_override (handled above).
                        log.warning(
                            f"deep_runner_classifier returned the reserved key "
                            f"{DEFERRED_RUNNER_KEY!r}; it is not selectable for ordinary deep work, "
                            f"using default runner"
                        )
                    elif key in self.deep_runners:
                        runner_ladder = [self.deep_runners[key]]
                        ladder_is_deliberate_choice = True
                        log.debug(f"deep_runner_classifier selected runner {key!r}")
                    else:
                        log.warning(
                            f"deep_runner_classifier returned unknown key {key!r}; "
                            f"using default runner"
                        )
                except Exception as e:  # noqa: BLE001 — classifier failure must never block a run
                    log.warning(f"deep_runner_classifier failed ({e}); using default runner")

            if not runner_ladder:
                runner_ladder = [None]  # nothing wired: _do_run reports that honestly, as before

            # QUEST-DATA LADDER GUARD (Joshua, 2026-10-01): a quest-data change must never land on
            # a rung that can only edit files, and must prefer a governed-operations rung over the
            # full agent when one is available. Reached only when the planner judged this goal's
            # target is the person's own Quest data; byte-identical otherwise.
            if getattr(plan, "deep_target", None) == "quest_data":
                runner_ladder, brief = apply_quest_data_ladder_guard(
                    runner_ladder, brief, deliberate_choice=ladder_is_deliberate_choice
                )

            # The TERMINAL rung — the runner that has the last word on this goal, and the one whose
            # channel the brief's FUTURE-CONTEXT ask is written for. With the default one-rung
            # ladder this IS the resolved runner, so nothing changes for any existing consumer. On
            # a multi-rung ladder it is the right choice of the two: the cheap first rung fills
            # ``future_context`` from what it knows structurally (see FastEditRunner) rather than
            # from an instruction in its brief, while the terminal rung is a prose worker that does
            # need to be asked.
            terminal_runner = runner_ladder[-1]
            # Decline BEFORE anything is announced, so no status line promises a run that never
            # starts. Only when the user's own words did not ask for work: a request the planner
            # merely answered ("research venues for me") may still go to the queue this way.
            if (self_initiated and not user_ordered
                    and any(runner_starts_background_work(r) for r in runner_ladder)):
                log.info("Self-initiated escalation resolved to a background-work runner the "
                         "user did not ask for; not starting it (the current answer stands)")
                return DeepResult(met=False, output="", declined_background=True,
                                  error="escalation not started: the runner it resolved to "
                                        "starts background work the user did not ask for")
            if self_initiated and not user_ordered:
                brief = brief + SELF_INITIATED_READ_ONLY_INSTRUCTION
            # The goal's own context, now that its runner is resolved and the run will start (a
            # declined escalation above never pays for an assembly). Bounded by the same budget as
            # the turn-start one, so a slow store costs a stated wait, never a silent one; the
            # status names no model, so it is true of every runner; built once, as ``per_goal_context``
            # rides every attempt's preamble.
            per_goal_context, per_goal_cards = self._assemble_for_goal_with_cards(
                goal, ctx_meta=ctx_meta, turn_context=turn_context,
                status=emit.status if emit is not None else None,
                gathering_text=(sentence(f"Gathering what I need for: {ellipsize(goal, 60)}") if multi
                                else "Gathering what I need to start."))
            if per_goal_context and emit is not None:
                # Progress the person can read, not internal state. "Selected context for goal: ..."
                # named an orchestrator step and read as leaked machinery in the live status pill.
                emit.status(sentence(f"Working on: {ellipsize(goal, 60)}"))
            # THE METRIC RECORD OF THIS GOAL (core/goal_metrics.py): what the relevant metric was before
            # and after the change is kept by code, from here to the result. This is its start, still
            # inside the preparation announced above: the selected iterate-by-spec arm may add the
            # slice of the specification this goal serves (the next milestone and its metric) to the
            # brief, and read the metric now (bounded, and announced when the reading takes time, so
            # the worker is never held back silently); an arm that does neither adds nothing, and the
            # record still holds what the worker records. No model call. It comes BEFORE the "Starting"
            # line below, because the last thing said before a worker spawns says that it is starting.
            metrics = GoalMetrics.for_goal(
                self.tools, self.goal_iteration, task_uuid, task_id=(ctx_meta or {}).get("task_id"),
                request=f"{user_message}\n{goal}", working_dir=working_dir_of(terminal_runner, working_dir_override),
                status=emit.status if emit is not None else None, quest_id=quest_id)
            brief = brief + metrics.begin()
            # EACH ESOI SOLUTION THIS GOAL TOUCHES gets its own consideration through the hub (relevant solutions, then one cheap pass
            # per solution on the prompt its own records form, then the scopes above and the dependents): the worker's brief carries each
            # touched solution's generated prompt and what its pass found. A folder with no ESOI records, no provider or a slow pass adds
            # nothing (bounded, never raises).
            brief = brief + solution_consideration.brief_block(
                f"{user_message}\n{goal}", working_dir_of(terminal_runner, working_dir_override), getattr(self, "provider", None),
                status=emit.status if emit is not None else None)
            # WHERE THINGS ARE: the files earlier runs on this goal used and a map of the working folder, so the worker opens them
            # instead of searching (no model call; "" without a working folder). It rides in the context preamble, where the prompt
            # budget cuts it before the request, and in the brief for a runner that takes no preamble.
            run_working_dir = working_dir_of(terminal_runner, working_dir_override)
            # Kept and read by SOLUTION first (the scope of focused progress): the solution a milestone work record names, and the folder's recorded
            # solutions the goal concerns; then the quest, for work that names none.
            from quest_ai_runner.intelligence.critical_thinking.esoi_application.milestone_completion import work_record_of
            work_record = work_record_of(brief) or {}
            run_goal_key = scope_keys(ctx_meta, [work_record.get("solution_id") or "", work_record.get("milestone_id") or ""]
                                      + solution_consideration.touched_ids(f"{user_message}\n{goal}", run_working_dir))
            where_block = where_things_are(run_working_dir, run_goal_key)
            announce_model_selection(terminal_runner)

            # FUTURE-CONTEXT ask, routed by the RESOLVED runner's channel. When the async card updater
            # is active, EVERY runner is asked for future context (a code generator knows the most
            # reusable facts of all: the entities, ids, and schema it touched), but a strict-format
            # runner is asked for it OUT OF BAND so its payload stays a valid payload. This is the ask
            # side; ``normalize_future_context`` below is the guarantee side.
            if card_update_active:
                brief = brief + (
                    DEEP_FUTURE_CONTEXT_FIELD_INSTRUCTION
                    if future_context_channel(terminal_runner) == FUTURE_CONTEXT_VIA_FIELD
                    else DEEP_FUTURE_CONTEXT_INSTRUCTION
                )

            # WHICH OPTIONAL KWARGS a rung accepts. Every one of these is passed to a runner ONLY
            # if its ``run_goal`` accepts it (directly or via **kwargs), so older signatures keep
            # working. Decided by signature inspection — never by a try/except TypeError, which
            # could re-invoke a runner that already ran a side effect (e.g. a data mutation).
            #
            # Computed PER RUNNER (cached by identity), because the ladder's rungs are different
            # objects with different signatures: a probe of one rung says nothing about another.
            # It must also never be computed against ``self.deep_runner``, which is None when the
            # named-runner registry is the wiring style (that once silently dropped exec streaming
            # for every named-registry consumer).
            #   emit        — the live EXECUTION-lifecycle stream. We TEE it so EVENT_EXEC phase
            #                 ticks are recorded into ``exec_record`` (per-subtask) for the
            #                 broken-promise guard, while still streaming to the live sink.
            #   run_id      — the stable id for this subgoal's whole retry sequence.
            #   preamble    — a per-task ``rep_preamble`` (e.g. an AI rep's pulled persona) plus the
            #                 brain's own ``gathered`` reads, combined. Probed regardless of whether
            #                 either is set: either alone is enough to build a useful preamble.
            #   working_dir — a per-task working-directory override (e.g. a quest's synced folder).
            #                 See quest_autopilot_design.md's execution-environment section: "one
            #                 quest, one folder, one env" -- the worker starts where that quest's
            #                 real work lives.
            #   gathered    — the SAME brain content as ``preamble``, as structured dicts instead of
            #                 flattened text (see ``run_goal_accepts_gathered_observations``).
            runner_caps: Dict[int, Dict[str, bool]] = {}

            def caps_for(runner: Any) -> Dict[str, bool]:
                if runner is None:
                    return {"emit": False, "run_id": False, "preamble": False, "gathered": False,
                            "working_dir": False, "resume": False, "is_subgoal": False,
                            "requester": False, "cancel": False, "control": False, "requested_model": False, "quest_id": False}
                cached = runner_caps.get(id(runner))
                if cached is None:
                    cached = {
                        "emit": emit is not None and _run_goal_accepts_emit(runner),
                        "run_id": _run_goal_accepts_run_id(runner),
                        "preamble": _run_goal_accepts_context_preamble(runner),
                        "gathered": run_goal_accepts_gathered_observations(runner),
                        "working_dir": _run_goal_accepts_working_dir(runner),
                        "resume": _run_goal_accepts_resume_session_id(runner),
                        "is_subgoal": run_goal_accepts_is_subgoal(runner),
                        "requester": run_goal_accepts_requester_user_id(runner),
                        "quest_id": run_goal_accepts_quest_id(runner),
                        "requested_model": run_goal_accepts_requested_model(runner),
                        "cancel": run_goal_accepts_cancel_check(runner),
                        "control": run_goal_accepts_control(runner),
                    }
                    runner_caps[id(runner)] = cached
                return cached

            def _emit_one(ev: ProgressEvent) -> None:
                # TEE: classify any EVENT_EXEC phase into the fact, then forward to the live sink.
                try:
                    if getattr(ev, "type", None) == EVENT_EXEC and isinstance(ev.data, dict):
                        # The runner-level exec event knows its run_id but not WHICH subgoal it
                        # serves (the brain owns that). Stamp this subgoal's text onto the event so
                        # the consumer can show "what this deep task was assigned to do", and capture
                        # the run_id so the completion milestone below can be tied back to this run.
                        if not ev.data.get("goal"):
                            ev.data["goal"] = goal
                        rid = ev.data.get("run_id")
                        if rid:
                            captured_run_id["id"] = rid
                    if fact is not None and getattr(ev, "type", None) == EVENT_EXEC:
                        phase = (ev.data or {}).get("phase") if isinstance(ev.data, dict) else None
                        cls = classify_exec_phase(phase)
                        if phase:
                            fact.phases.append(str(phase))
                        if cls == "success":
                            fact.succeeded = True
                        elif cls == "failure":
                            fact.failed = True
                except Exception:  # noqa: BLE001 — recording must never break the run
                    pass
                if run_facts is not None:
                    run_facts.take(ev)
                # No ``wants_emit`` guard needed here: this callback is handed to a runner ONLY
                # when that rung's caps say it accepts ``emit``, which already requires a sink.
                if emit is not None:
                    log.debug(f"emitting exec event: {getattr(ev, 'type', '?')}: "
                             f"{(getattr(ev, 'text', '') or '')[:80]}")
                    emit.emit(ev)

            def _do_run(current_brief: str, run_model: Optional[str],
                        active_runner: Any, *,
                        resume_session_id: Optional[str] = None,
                        max_turns: Optional[int] = None) -> DeepResult:
                caps = caps_for(active_runner)
                try:
                    if active_runner is None:
                        return DeepResult(met=False, error="no deep runner configured")
                    kwargs = dict(goal=goal, brief=current_brief, model=run_model,
                                  max_turns=max_turns or self.cfg.deep_max_turns)
                    # CONTINUATION of an attempt that ran out of turns: same session, so the worker
                    # resumes with everything it already read and decided. Only for a runner that
                    # accepts it; everyone else re-runs from scratch exactly as before.
                    if resume_session_id and caps["resume"]:
                        kwargs["resume_session_id"] = resume_session_id
                    if caps["emit"]:
                        kwargs["emit"] = _emit_one
                    if caps["run_id"]:
                        # task_uuid is generated ONCE per subgoal (before the retry loop below), so
                        # every attempt -- even one that spawns a brand-new subprocess/session --
                        # reports under the same id. Without this, a consumer's dashboard would show
                        # each retry as a new, duplicate deep-run entry for one ongoing subgoal.
                        kwargs["run_id"] = task_uuid
                    if caps["preamble"] or caps["gathered"]:
                        # MAIN-FLOW ACCUMULATION vs SUBGOAL FOCUS. A single main-flow deep run
                        # ACCUMULATES: it carries the brain's gathered content forward. A fanned-out
                        # subgoal (multi) does NOT inherit that whole pile -- it is handed ONLY its
                        # own focused context so it concentrates on its piece (it can still search for
                        # more if it falls short, via the widening below).
                        # Exclude discovery/capability listings (the operations/sources MENU): they
                        # are planner-only routing aids, not content the worker should ground on (the
                        # worker has its own tools). Pass forward only the real content the brain read.
                        _brain_content = [o for o in (gathered or []) if not _is_discovery_obs(o)]
                        # Same list, as structured dicts (see ``run_goal_accepts_gathered_observations``)
                        # for a runner that wants to filter it itself instead of re-parsing text.
                        if caps["gathered"] and _brain_content and not multi:
                            kwargs["gathered_observations"] = _brain_content
                    if caps["preamble"]:
                        preamble_parts = []
                        if rep_preamble:
                            preamble_parts.append(rep_preamble)
                        if _brain_content and not multi:
                            preamble_parts.append(
                                "--- RELEVANT CONTENT FOUND BY THE BRAIN ---\n"
                                + _render_gathered(_brain_content)
                            )
                        # This goal's OWN selected context, plus anything pulled by widening on a
                        # prior retry that reported it lacked context. Each goal therefore runs with
                        # context targeted at IT, not just the shared run-level view.
                        if per_goal_context:
                            preamble_parts.append(per_goal_context)
                        if where_block:
                            preamble_parts.append(where_block)
                        if extra_context:
                            preamble_parts.extend(extra_context)
                        if preamble_parts:
                            kwargs["context_preamble"] = "\n\n".join(preamble_parts)
                    if where_block and not caps["preamble"]:
                        kwargs["brief"] = current_brief + "\n\n" + where_block
                    if caps["working_dir"] and working_dir_override:
                        kwargs["working_dir"] = working_dir_override
                    # Tell an opted-in runner this is ONE of several concurrent subgoals of the
                    # same turn (see ``run_goal_accepts_is_subgoal`` above), so it can scope
                    # itself to just this subgoal rather than re-deriving a sibling's work from
                    # the fuller USER'S REQUEST header this call's brief also carries.
                    if caps["is_subgoal"] and multi:
                        kwargs["is_subgoal"] = True
                    # WHO the work is for, so the spawned worker's environment carries it
                    # (``QAR_REQUESTER_USER_ID``, see ``core/requester.py``).
                    if caps["requester"] and requester_user_id:
                        kwargs["requester_user_id"] = requester_user_id
                    # THE RUN'S QUEST as data, for a runner that names ``quest_id`` (it scopes what it offers to the quest's own records).
                    if caps["quest_id"] and quest_id:
                        kwargs["quest_id"] = quest_id
                    # A model the person NAMED in this message, for a runner that queues the work for
                    # another lane: the queued task is pinned to it (never to the automatic start).
                    if caps["requested_model"] and typed_request:
                        kwargs["requested_model"] = typed_request
                    # THE CANCEL SIGNAL, so a cancel stops the running worker process itself (an
                    # interrupt, then a terminate after a grace period) instead of being read only
                    # once the attempt has finished. Only for a runner that accepts it.
                    if caps["cancel"] and cancel_check is not None:
                        kwargs["cancel_check"] = cancel_check
                    # THE CONTROL CHANNEL (steer, stop, pause), for a worker that declares it and a
                    # single-goal run only (see ``run_control`` above).
                    if caps["control"] and run_control is not None and not multi:
                        kwargs["control"] = run_control
                    # The runner LADDER was resolved once per task, above (not re-resolved per
                    # retry — the classifier's inputs don't change across retries of the same
                    # task); which rung of it runs THIS attempt is decided by the loop below and
                    # passed in.
                    # THE SEAM: every DeepResult, from every runner, is normalized here — the
                    # FUTURE-CONTEXT bullets are moved out of ``output`` into ``future_context``, so
                    # the payload handed to the goal verifier, the emit paths, and the consumer can
                    # never carry the section, and the card updater has exactly one place to read.
                    done = mark_ceiling_stop(active_runner.run_goal(**kwargs))   # a run a ceiling shaped is unfinished, and is not a person's stop
                    # What this run read and changed is kept for the next run on this goal (never fails the run).
                    record_run_trail(run_working_dir, run_goal_key, getattr(done, "session_id", None))
                    if getattr(done, "cancelled", False):
                        # The worker was stopped on request. Remember it here, because the caller's
                        # own cancel_check is throttled and may not read True yet: the loop below
                        # must stop at once (no verifier call, no retry), never run on a stale False.
                        stopped_on_request.set()
                    return normalize_future_context(done)
                except Exception as e:  # noqa: BLE001
                    log.error(f"Deep runner failed: {type(e).__name__}: {e}", exc_info=True)
                    return DeepResult(met=False, error=type(e).__name__)

            # OUR OWN GOAL LOOP (replaces Claude Code's /goal): run the worker, then VERIFY the
            # done-standard at the quality bar with ONE small ``verify_tier`` LLM call (judged
            # through the rep persona and the applicable guidance cards). If not met, feed back what fell short + what to do
            # next AND ESCALATE to a stronger model, then re-run — WHILE under the overall token
            # budget (bounded by a hard attempt cap). More token-efficient than /goal (no per-turn
            # self-check inside the worker), the brain steers each retry, and the model auto-escalates.
            # PRE-FLIGHT PLAN CHECK (core/orchestrator_preflight.py): for an ANALYSIS only, the brief is final and no
            # attempt has been spent. One balanced-tier call compares the approach with the done evidence and the
            # consumer's stated limits; the brief is improved, the person is asked, or the scope is stated.
            # Every other kind of turn skips this block entirely: no call, no prompt text.
            if self.preflight_applies(plan):
                if emit is not None:
                    emit.status("Checking the plan against what the answer needs.")
                checked = self._preflight_plan(plan, goal, brief)
                if checked.question:
                    return DeepResult(met=False, output=checked.question, needs_person=checked.question,
                                      verdict_reason="; ".join(checked.gaps))
                brief = checked.brief
            done_requirements = list(getattr(plan, "done_evidence", None) or [])
            brief = brief + ask_ownership_note(ctx_meta)
            base_brief = brief
            current_brief = brief
            # At least one attempt PER RUNG, so a ladder can always reach its terminal runner even
            # if a consumer configured a very small iteration cap. With the default one-rung ladder
            # this is exactly ``max(1, deep_goal_max_iterations)``, unchanged.
            configured_iters = max(max(1, self.cfg.deep_goal_max_iterations), len(runner_ladder))
            budget = self.cfg.deep_goal_token_budget
            # A goal that is not met goes on until it is met, the token budget is used, or a justified blocker stops it (a person's ask, a failing tool, two
            # attempts that changed nothing): the attempt count is not a reason to stop while a budget is measuring the spend. The count stays the bound
            # only where nothing measures it (no budget set, or a runner that reports no tokens), and ``DEEP_ATTEMPT_BACKSTOP`` bounds a runaway.
            max_iters = max(configured_iters, DEEP_ATTEMPT_BACKSTOP) if budget is not None else configured_iters
            # The model ladder for THIS turn: an explicit per-task / guidance model pins it (no
            # escalation); otherwise fast -> strong, starting at the fast tier by default.
            deep_models = list(planned_deep_models)   # a copy for this task
            tier_idx = 0
            task_selection = dict(deep_selection) if deep_selection else None   # this task's tier record; an escalation changes only this copy
            tokens_used = 0
            res = DeepResult(met=False)
            # TURN-BUDGET CONTINUATION state. ``resume_session`` is set when the previous attempt
            # ran out of turns and its worker session can be picked up again; ``attempt_turns`` is
            # the budget for the next attempt, grown once per continuation so a task that simply
            # needed more room gets it instead of hitting the same wall every attempt.
            # ...and it is ALSO where an ACROSS-RUN resume enters: a session a previous run of this
            # thread left behind (``resume_session_id``) is simply the value this starts at, so the
            # first attempt continues it exactly as a continuation attempt would. Single-goal runs
            # only: see the note on the parameter for why a fan-out never resumes.
            resume_session: Optional[str] = None if multi else (resume_session_id or None)
            attempt_turns = self.cfg.deep_max_turns
            continued = 0

            def can_continue(prev: DeepResult, runner: Any) -> bool:
                """Whether ``prev`` is a run that can be PICKED UP rather than redone.

                Three things have to hold: the worker itself said it ran out of turns
                (``limit_hit``, never our inference, see ``SubprocessGoalRunner``), it left a
                session id to resume, and this runner can actually resume one.
                """
                return bool(getattr(prev, "limit_hit", False)
                            and getattr(prev, "session_id", None)
                            and caps_for(runner)["resume"])

            def begin_continuation(prev: DeepResult,
                                   verdict: Optional[Dict[str, Any]]) -> bool:
                """Set the next attempt up to CONTINUE ``prev``'s session. False = cannot.

                Grows the turn budget once per continuation (capped), points the next attempt at
                the session to resume, and swaps in the short continuation brief. The only reason
                it refuses is the deep token budget: a continuation is a cheaper way to finish, it
                is never a way around the budget.
                """
                nonlocal continued, resume_session, attempt_turns, current_brief
                if budget is not None and tokens_used >= budget:
                    if emit is not None:
                        emit.status(f"The budget for this work is used up ({tokens_used}/{budget} tokens); "
                                    "stopping without continuing it.")
                    return False
                continued += 1
                resume_session = prev.session_id
                attempt_turns = self.cfg.deep_max_turns * min(
                    continued + 1, DEEP_CONTINUATION_TURN_MULTIPLIER_CAP)
                current_brief = self._continuation_brief(base_brief, verdict)
                if emit is not None:
                    emit.status("That run used all its turns before finishing; continuing the "
                                f"same session with a larger budget ({attempt_turns} turns)…")
                return True

            # True only right after the VERIFIER judged a completed attempt not met. The "Goal not
            # met yet, retrying" line is said for that case alone: a launch failure, an empty run
            # falling through to the next rung, or a continuation each announce themselves, and
            # none of them is a goal that was checked and fell short.
            verified_not_met = False
            budget_spent = False
            # Verdicts so far that named a tool failure no retry can fix (``tool_failure`` blocker).
            tool_failure_verdicts = 0
            # The runner's own record of what each tool call answered (``hubofhubs.act.tool_ledger``),
            # read per attempt so a tool that keeps failing is recognised without the verifier's
            # label: ``prior_failures`` are the previous attempt's unrecovered failures, ``prior_gap``
            # its (verdict reason, output) when it fell short.
            # Keyed by the task id, else by this run's id: a run with no task still has a record of its calls (the worker's
            # shell passes the run id with every call, ``QAR_TOOL_RUN_ID``).
            ledger = getattr(self.tools, "ledger", None) if self.tools is not None else None
            ledger_task = (ctx_meta or {}).get("task_id") or task_uuid
            prior_failures: Dict[str, ToolOutcome] = {}
            prior_gap: Optional[Tuple[str, str]] = None
            prior_coverage: Optional[Dict[str, Any]] = None
            for attempt in range(1, max_iters + 1):
                # Cooperative cancellation, checked before starting each new attempt (a retry can be
                # a full agentic subprocess run, so this is the natural point to stop rather than
                # mid-subprocess). ``res`` keeps whatever the prior attempt produced.
                if cancel_check is not None and cancel_check():
                    break
                if attempt > configured_iters and tokens_used <= 0:
                    break      # nothing measures this run's spend, so the configured attempt count is its budget
                # A SIBLING subgoal of this same fan-out already parked on a human decision: stop
                # before starting another attempt rather than piling a second ask onto the same
                # turn (see ``parked_order`` above). Single-goal runs never set this (``multi``).
                if multi and stopped_by_earlier_park(task_index):
                    break
                run_model = deep_models[min(tier_idx, len(deep_models) - 1)]
                # THE MODEL IS AT ITS OWN USAGE LIMIT (``usage_limit.record_model``): not a lane outage, so the run continues on the next available
                # model in the same tier order instead of waiting for the reset. Only when no model is available does the lane-wide pause apply.
                if run_model and usage_limit.model_limit(run_model) is not None:
                    switched = fallback_ladder(self.registry, deep_models,
                                               None if allowed_models is None else (lambda rung: rung_allowed(rung, allowed_models)))
                    if not switched:
                        switched = fallback_ladder(self.registry, [])
                    if switched:
                        if emit is not None:
                            emit.status(f"{run_model} is at its usage limit, so the work continues on {switched[0]}.")
                        deep_models, tier_idx, run_model = switched, 0, switched[0]
                # WHICH RUNNER runs this attempt: the ladder indexed by attempt, cheapest rung
                # first, with the terminal rung repeating for every further attempt — the same
                # ``min(idx, len - 1)`` shape the model ladder uses one line above. With the
                # default one-rung ladder this is the single resolved runner on every attempt.
                rung_idx = min(attempt - 1, len(runner_ladder) - 1)
                active_runner = runner_ladder[rung_idx]
                has_more_rungs = rung_idx < len(runner_ladder) - 1
                # Whether THIS rung runs the ladder's model at all. Every model claim below (which
                # model a retry uses, "Deep run used X", a tier switch) is made only when it does.
                model_applies = runner_uses_deep_model(active_runner)
                if emit is not None and attempt > 1 and verified_not_met:
                    emit.status("Goal not met yet, retrying"
                                + (f" with {run_model}" if run_model and model_applies else "")
                                + "…")
                verified_not_met = False
                # Fold in any NEW user messages that arrived since the run started, so this process
                # (the first attempt or a retry) acts on the latest input, not a stale request.
                _new = self._drain_pending(pending_inputs)
                run_brief = current_brief if not _new else (current_brief + "\n\n" + _new)
                # Snapshot BEFORE the run: a row the worker files directly against the consumer's API (out of band from this sink) is re-filed
                # through the runner's own ask path below, and the run's own record of the asks its tool filed starts here (consciousness/judgment_calls/run_asks.py).
                before_decision_ids = self.quest_open_decision_ids(quest_id)
                asks_mark = run_asks_mark(ledger_task)
                ledger_mark = ledger.mark(ledger_task) if ledger is not None else 0
                res = _do_run(run_brief, run_model, active_runner,
                              resume_session_id=resume_session, max_turns=attempt_turns)
                # An attempt made only to record the metric result is joined to the work it follows; and
                # whether THIS attempt changed something is read from the runner's own records.
                res = metrics.merge(res)
                metrics.note_attempt(res, ledger.since(ledger_task, ledger_mark) if ledger is not None else [])
                if model_applies:
                    res.model = res.model or run_model
                # A runner that does not run the deep-model ladder answers in-process with a model of
                # its own, so its words are model-written (the link guard's provenance rule needs to
                # know; a real Claude Code worker's output keeps its exemption).
                res.model_written = not model_applies
                if emit is not None and res.model and not res.launch_failed:
                    # WHICH model this attempt ran on: the tier it was asked for and the full id the
                    # CLI resolved it to, as structured data the task feed can show per attempt. The
                    # words say the short name only (the full id is in the data and the log).
                    emit.emit(ProgressEvent(
                        type=EVENT_STATUS, text=f"The work ran on {res.model}.",
                        data={"deep_run_model": {"attempt": attempt, "tier": res.model,
                                                 "model": res.resolved_model or res.model,
                                                 "run_id": captured_run_id["id"]}}))
                resume_session = None   # consumed: a continuation is offered per attempt, not sticky
                # A row the worker filed itself (out of process, its own credentials) is re-filed through the runner's ask path
                # (core/worker_ask_adoption.py): turn dedupe key, validated assignee, asker told, the worker's row withdrawn.
                if (getattr(self, "escalation", None) is not None and not getattr(res, "deferred", False) and ctx_meta is not None
                        and adopt_worker_asks(self.escalation, quest_id=quest_id, before=before_decision_ids, meta=ctx_meta)):
                    adopt_turn_ask(self, emit, ctx_meta, res, ctx_meta.get("turn_asks") or [])
                    res.met = False
                if res.decision_id:
                    res.decision_id = self.real_decision_id(res.decision_id)      # "none" or an ask Quest does not have is no stop on a person
                if res.decision_id is None and not getattr(res, "deferred", False):
                    # THE ASK THIS RUN FILED, by the run's own record (its create_decision call recorded it against the task or run), verified to exist.
                    # No output text is read and no new ask on the quest is guessed to be this run's.
                    filed_here = self.run_filed_ask_id(ledger_task, asks_mark, captured_run_id["id"] or "")
                    if filed_here:
                        log.info("deep run for quest %s filed ask %s through its own tool; the task needs a person", quest_id, filed_here)
                        res.decision_id = filed_here
                        res.met = False
                judge_ready = (res.decision_id is None and not getattr(res, "deferred", False) and not getattr(res, "launch_failed", False)
                               and not getattr(res, "usage_limited", False) and not getattr(res, "ceiling_stop", "") and (res.output or "").strip()
                               and getattr(self, "escalation", None) is not None and ctx_meta is not None)
                if judge_ready:
                    # NO ASK WAS FILED: the hub's Judgment Calls reads the finished output (the brief, the person's standing answers, the asks already made) and says
                    # whether a person is needed and which question. The runner only files what it says, through the one ask path (ask_policy.file_ask).
                    judged = self.judge_needs_person(res.output or "", base_brief, quest_id, str(ctx_meta.get("asker_user_id") or ctx_meta.get("requester_user_id") or ""))
                    judged_question = str(judged.get("question") or "").strip()
                    if judged.get("person_needed") and judged.get("decision") == "ask" and judged_question:
                        asked = SimpleNamespace(output=res.output or "", decision_id=None, observations=[], observations_reported=False, coverage=None)
                        if file_blocked_ask(self, emit, ctx_meta, asked, {"blocker": "needs_person"}, question=judged_question):
                            res.decision_id = asked.decision_id
                            res.needs_person = judged_question
                            res.met = False
                tokens_used += max(0, getattr(res, "tokens", 0) or 0)
                # A task cancelled while this attempt ran stops now: no verifier call, no next attempt.
                if cancel_check is not None and cancel_check():
                    break
                # ASYNC HAND-OFF: the runner queued the real run to finish out-of-band (its
                # ``output`` is a "task #N launched"-style sentinel, not work product). Re-verifying
                # that sentinel against the goal would ALWAYS fail and relaunch a fresh task every
                # iteration (a runaway loop). Trust the hand-off's own ``met`` and stop; the real
                # outcome is verified when it reflects back.
                if getattr(res, "deferred", False):
                    break
                # A SPEND OR TIME CEILING SHAPED THE RUN (``mark_ceiling_stop``): the session wrapped up or was stopped at its limit, so it is not done and
                # not verified as done, and another attempt would only spend past the ceiling. It is reported as incomplete, with what was done and
                # the session to continue.
                if getattr(res, "ceiling_stop", ""):
                    if emit is not None:
                        emit.status("The run reached its spend or time limit; stopping here with what is done so far.")
                    break
                # CLAUDE CODE IS AT ITS USAGE LIMIT (``DeepResult.usage_limited``): terminal for this
                # turn, whatever rungs remain, since every rung is a Claude model and would be
                # refused the same way. Nothing to verify; the task executor puts the work back in
                # the queue until the limit resets (``core.usage_limit``).
                if getattr(res, "usage_limited", False):
                    # A limit on this one model only: the next attempt starts at the top of the loop, which switches to an available model.
                    if (run_model and usage_limit.model_limit(run_model) is not None
                            and fallback_ladder(self.registry, [m for m in deep_models if m != run_model])):
                        verified_not_met = False
                        continue
                    if emit is not None:
                        # The reset time the runner recorded when it hit the limit, never a guess.
                        emit.status(usage_limit.pause_status(usage_limit.active_limit()))
                    break
                # THE WORKER NEVER STARTED (``DeepResult.launch_failed``): nothing ran, so there is
                # nothing to verify, and a stronger model was never the problem. Verifying the CLI's
                # error text produced "Goal not met" and a retry on the next model within seconds,
                # which read as a deep run that ran and fell short. Say what happened instead, and
                # stop. A further RUNG is a different runner, so it still gets its turn.
                if getattr(res, "launch_failed", False):
                    if emit is not None:
                        emit.status(launch_failure.status_text(res))
                    if has_more_rungs:
                        continue
                    break
                # TURN-BUDGET CONTINUATION, decided BEFORE the terminal guard below, because a
                # worker stopped by ``--max-turns`` produces EXACTLY the shape that guard calls a
                # hard failure, and it is not one.
                #
                # Claude Code's ``error_max_turns`` envelope carries no result text: the run is cut
                # off before the worker ever writes its final message, so an out-of-turns result is
                # (error set, output EMPTY) by construction, every time. Deciding continuation
                # after the guard therefore meant the continuation never ran for the one case it
                # was written for. It reported the work as a failure instead, twice on a real lane
                # (2026-09-09, and again 2026-09-21 with the email already sent and the goal note
                # already posted), and the continuation brief had never once been sent to a worker.
                #
                # There is nothing to verify here (no output means no claim to check), so this
                # goes STRAIGHT back into the same worker session rather than spending a verifier
                # call on an empty string and then feeding that verdict's "it did nothing" reason
                # to a worker that had in fact done nearly everything.
                if (not res.decision_id and not (res.output or "").strip()
                        and can_continue(res, active_runner)):
                    if begin_continuation(res, None):
                        continue
                    break
                # A human-decision escalation, or a hard failure with NO output (binary missing,
                # timeout, silent no-op), is terminal: do not verify or iterate. A run that merely
                # ran out of turns is none of those and was handled just above.
                #
                # …unless there is a further RUNG to fall through to. That rule was written when a
                # goal only ever had one runner, so "this runner produced nothing" and "nothing
                # more can be tried" were the same statement. On a ladder they are not: a cheap
                # first rung that declines the goal or fails outright is precisely the case the
                # next rung exists for, and stopping here would strand the work. There is nothing
                # to verify (no output), so we go straight to the next attempt, which the indexing
                # above hands to the next runner.
                if res.decision_id or (res.error and not (res.output or "").strip()):
                    if res.decision_id or not has_more_rungs:
                        break
                    if emit is not None:
                        emit.status("That did not produce anything; trying another way…")
                    continue
                # THE RUNNER IS OUT OF MOVES (``DeepResult.exhausted``): it already spent its own
                # attempt budget this turn, or its retry reproduced a result it had returned before.
                # Re-launching it with an augmented brief is exactly the endless "correcting its
                # code" loop a user watched: same runner, same data, same result. A not-met
                # exhausted run is terminal (its output already says what it tried); a further
                # rung, when there is one, still gets its turn.
                if getattr(res, "exhausted", False) and not res.met:
                    if has_more_rungs:
                        continue
                    if emit is not None:
                        emit.status("Nothing new left to try on this; stopping instead of "
                                    "repeating the same attempt.")
                    break
                # THE METRIC GATE (core/goal_metrics.py). A run that changed something, by the runner's
                # own records, and holds no metric row at all (measured, recorded or declared not
                # applicable) is asked ONCE, in its own session, to record it. That request is an
                # attempt of this goal's budget and the goal is not verified until the worker has
                # answered it. Judged on the ledger and the records, never on anyone's wording; a runner
                # that cannot resume a session is not asked (a re-run would repeat the work), and after
                # the one request the flow accepts what there is and marks ``metric_missing``.
                if metrics.wants_nudge(attempt, max_iters,
                                       bool(res.session_id) and caps_for(active_runner)["resume"]):
                    current_brief = metrics.nudge(res)
                    resume_session = res.session_id
                    continue
                # Verify the done-standard ourselves, applying the quality standards (guidance) and
                # the rep persona. verdict is None => verification could not run (LLM outage, no
                # verify tier, parse failure) => this run is UNVERIFIED, and must NEVER be reported
                # as done just because the worker's own exit code said success (that was the exact
                # "verifier outage silently re-opens 'said Completed but did nothing'" bug — see
                # HANDS_FREE_QUEST_AI_DESIGN.md section 2). The real reason travels with the result.
                # ``context_layer=per_goal_context``: this goal's OWN assembled context (built once
                # above, unchanged across attempts) -- the SAME block this goal's worker actually
                # received in its ``context_preamble`` (see ``_do_run`` above). The turn-level
                # plan/answer context is not in scope in this per-goal closure and would not describe
                # what THIS worker saw anyway; per_goal_context is the truer "what the worker saw"
                # for a deep goal, and staying stable across attempts keeps this call's L2 cached
                # across retries of the same goal too.
                #
                # ``observations``/``observations_reported`` from THIS attempt's own ``res``: the
                # runner's own write receipts and read confirmations, the structured evidence the
                # verifier used to never see (it judged ``res.output`` and the brief alone). See
                # ``_verify_goal``'s docstring for the live finding this closes.
                verdict, verify_error = self._verify_goal(goal, base_brief, res.output or "",
                                            rep_preamble=rep_preamble,
                                            quality_standards=quality_standards,
                                            context_layer=per_goal_context,
                                            observations=getattr(res, "observations", None),
                                            observations_reported=bool(
                                                getattr(res, "observations_reported", False)),
                                            done_evidence=done_requirements,
                                            coverage=getattr(res, "coverage", None),
                                            participants=(ctx_meta or {}).get("participants"))
                # THE STRUCTURAL COVERAGE GATE. A run that declared it covered only part of a set is not met,
                # whatever the verifier or its own words say, while the budget allows another attempt and the last
                # one advanced; when it does not, the run stops honestly with the gap and how to continue it.
                # Decided on the declared numbers only (``DeepResult.coverage``), never on any text. Inert for a
                # runner that declares nothing.
                coverage_advancing = False
                gap = coverage_gap(getattr(res, "coverage", None)) if verdict is not None else None
                if gap is not None:
                    progressed = coverage_progress(prior_coverage, res.coverage)
                    prior_coverage = res.coverage
                    left = None if budget is None else budget - tokens_used
                    choice, why = continue_decision(gap, attempts_left=max_iters - attempt,
                                                    budget_left=left, progressed=progressed)
                    plan_text = render_continue_plan(res.coverage)
                    if choice == CONTINUE:
                        coverage_advancing = True
                        verdict = dict(
                            verdict, met=False, blocker="more_work", need_more_context=False,
                            reason=(verdict.get("reason") if not verdict.get("met") and verdict.get("reason")
                                    else "only part of the set is covered so far: "
                                    + render_coverage_line(res.coverage)),
                            next_action=((verdict.get("next_action") + " ") if not verdict.get("met")
                                         and verdict.get("next_action") else "") + plan_text)
                    else:
                        res.met = False
                        res.verdict_reason = "only part of the set was covered: " + why
                        res.verdict_next_action = plan_text
                        res.error = res.error or ("Partial: " + render_coverage_line(res.coverage))
                        if emit is not None:
                            emit.status("Stopping with partial coverage (" + why + ").")
                        break
                if verdict is None:
                    reason = verify_error or "verification did not run for an unknown reason"
                    res.met = False
                    res.error = ("Unverified: goal verification did not run (" + reason
                                 + "). Not confirmed complete.")
                    if emit is not None:
                        emit.status("Could not verify the result (" + reason
                                    + "); marking unverified.")
                    break
                # THE VERIFIER'S asks_person ON THE DEEP PATH: a worker final that ends by asking the person for something only they can
                # give files the ask (same structured flag and the same filing as the chat path), met or not. A met final stays met with
                # its text as written; an unmet one stops, since another attempt cannot answer the question.
                asked_q = str(verdict.get("question") or "").strip()
                if (verdict.get("asks_person") and asked_q and getattr(self, "escalation", None) is not None and not res.decision_id):
                    asked = SimpleNamespace(output="", decision_id=None, observations=[], observations_reported=False, coverage=None)
                    if file_blocked_ask(self, emit, ctx_meta, asked, dict(verdict, blocker="needs_person"), question=asked_q):
                        res.decision_id = asked.decision_id
                        res.needs_person = asked_q
                        if not verdict.get("met"):
                            res.met = False
                            res.verdict_reason = verdict.get("reason") or "the done-standard was not satisfied"
                            if emit is not None:
                                emit.status("Stopping here: this needs a person. " + asked_q)
                            break
                if verdict.get("met"):
                    res.met = True
                    if emit is not None:
                        emit.status("Goal verified met.")
                    break
                # Not met: record why; escalate the model; stop if the token budget is spent.
                res.met = False
                reason = verdict.get("reason") or "the done-standard was not satisfied"
                res.verdict_reason = reason
                res.verdict_next_action = (verdict.get("next_action") or "").strip()
                # The verifier's own account of WHY another attempt would or would not help. A gap
                # that is only proof beyond the ask is not re-run (re-running the worker to re-prove
                # finished work is pure cost); a gap only a person can close is not re-run either,
                # because the next attempt would hit the same wall. Neither claims a claimed change
                # the execution record contradicts, which is a different flag.
                _blocker = verdict.get("blocker") or "more_work"
                _q = (verdict.get("question") or "").strip()
                # DETERMINISTIC TOOL-FAILURE CHECK, whatever the verifier called this gap: the same
                # tool failing the same way, unrecovered, in two attempts in a row is a broken tool
                # (the verifier labelling it ``more_work`` sent a task through eight attempts, a
                # stronger model each time, against a tool that could not answer).
                window = ledger.since(ledger_task, ledger_mark) if ledger is not None else []
                failing_now = unrecovered_failures(window)
                repeated = repeated_failure(prior_failures, failing_now)
                prior_failures = failing_now
                tool_broken = repeated is not None and _blocker in ("more_work", "tool_failure")
                if tool_broken:
                    log.info("goal loop: the call ledger shows %s failing the same way in two "
                             "attempts in a row (verifier called it %r); stopping", repeated.tool,
                             verdict.get("blocker") or "more_work")
                    _blocker = "tool_failure"
                    _q = _q or describe_failure(repeated)
                if _blocker == "evidence_only" and _q and not verdict.get("claims_unexecuted"):
                    res.met = True
                    res.error = None
                    res.unconfirmed_note = _q
                    if emit is not None:
                        emit.status("Goal accepted; one thing was not independently confirmed: "
                                    + _q)
                    break
                # ONLY THE FORM IS MISSING (a report block, a section to move or reword, the wording of a draft): the work is done, so ONE
                # fast-tier call fixes it over the existing result. No deep follow-up, no tier escalation, no new session. A rewrite that
                # cannot be trusted leaves the gap to the ordinary path below.
                if _blocker == "format_only" and not verdict.get("claims_unexecuted") and not failing_now:
                    fixed = self.fix_result_form(res.output or "", gap=_q or res.verdict_next_action or reason, brief=base_brief)
                    if fixed:
                        res.output, res.met, res.error = fixed, True, None
                        if emit is not None:
                            emit.status("Fixed the form of the result with one quick edit; no further run was needed.")
                        break
                    _blocker = "more_work"
                if blocks_on_person(_blocker, _q, list(failing_now.values())):
                    # A block only a person can lift: ONE deduplicated ask is filed and shown (ask_policy). A tool
                    # failure counts only when the ledger shows an access refusal a person can fix.
                    res.needs_person = _q
                    file_blocked_ask(self, emit, ctx_meta, res, dict(verdict, blocker=_blocker), question=_q,
                                     failures=list(failing_now.values()))
                    if emit is not None:
                        emit.status("Stopping here: this needs a person. " + _q)
                    break
                # A tool or service the work needs is failing in a way running the worker again
                # cannot change (2026-10-16: a goals read answering 500 sent a task through five
                # fresh sessions, each judged "not met", each on a stronger model). One retry
                # covers a transient blip; the next verdict of the same kind ends the loop with the
                # failure named, so a person is told instead of the account being billed.
                if _blocker == "tool_failure":
                    tool_failure_verdicts += 1
                    res.tool_failure = _q or reason
                    if tool_broken or tool_failure_verdicts >= max(1, self.cfg.deep_tool_failure_attempts):
                        if emit is not None:
                            emit.status("Stopping here: " + res.tool_failure)
                        break
                # NO PROGRESS: this attempt fell short for the same reason as the last one, said
                # the same thing, and changed nothing the runner can see (no write receipt, no
                # successful tool that acts). Another attempt, on a stronger model or not, would
                # repeat it: stop and say so instead of escalating.
                stuck = (prior_gap is not None and _blocker == "more_work" and not coverage_advancing
                         and alike(reason, prior_gap[0], STUCK_REASON_ALIKE)
                         and alike(res.output or "", prior_gap[1], STUCK_OUTPUT_ALIKE)
                         and not changed_something(window)
                         and not getattr(res, "has_write_receipt", False))
                prior_gap = (reason, res.output or "")
                if stuck:
                    res.stalled = reason
                    if emit is not None:
                        emit.status("Stopping here: two attempts in a row ended at the same point "
                                    "with nothing new done. " + reason)
                    break
                # Reads as a sentence, because a person reads it: this lands in the activity feed
                # and can reach a human. A lowercase "goal not yet met:" followed by a verifier's
                # raw clause looked like debug output leaking into a report.
                res.error = res.error or ("Goal not yet met: " + reason[:1].upper() + reason[1:])
                # A runner that reported it is out of moves gets no retry even when its own ``met``
                # was optimistic: the verifier said no, and the runner said another run would only
                # repeat this one.
                stop_after_this = bool(getattr(res, "exhausted", False)) and not has_more_rungs
                if emit is not None:
                    # Always show what was attempted (the output) first
                    output_text = _strip_future_context(res.output).strip()
                    if output_text:
                        emit.emit(ProgressEvent(type=EVENT_MILESTONE,
                                               text=f"Worker output:\n{output_text}",
                                               data={"attempt": attempt}))
                    else:
                        emit.emit(ProgressEvent(type=EVENT_MILESTONE,
                                               text="Worker returned no output.",
                                               data={"attempt": attempt}))
                    # Show the specific reason why the goal wasn't met
                    if verdict and verdict.get("reason"):
                        emit.status("Goal not met: " + verdict.get("reason"))
                    else:
                        emit.status("Goal not met: " + reason)
                if stop_after_this:
                    break
                # TURN-BUDGET CONTINUATION: the worker did not fail here, it ran out of room. Its
                # session still holds everything it read and changed, so continuing THAT session
                # with a bigger budget is both cheaper and far likelier to finish than re-running
                # the goal cold, which pays for the same discovery again and tends to stop in the
                # same place. (Without this, a long task burned attempt after attempt on the same
                # wall and then reported a bare failure, with its real work left uncommitted.)
                # …and the same continuation for a run that DID produce output and was then cut
                # off: it reached the verifier, so the continuation brief can carry the verifier's
                # specific next action instead of only "you were cut off".
                if can_continue(res, active_runner):
                    if begin_continuation(res, verdict):
                        continue
                    break

                # WIDEN: if the verifier says the worker lacked context, pull MORE for the next
                # attempt (a fresh assembler read for the named missing context, wider conversation
                # retrieval, and a targeted retrieval grep). The widening grows with each round so a
                # retry always sees more than the last, never the same context again. Added to
                # ``extra_context`` so it rides the next ``_do_run`` preamble for THIS goal.
                if verdict.get("need_more_context") and _blocker != "tool_failure":
                    widened = self._widen_for_goal(
                        goal, verdict.get("context_query") or reason, attempt,
                        ctx_meta=ctx_meta)
                    if widened:
                        extra_context.append(widened)
                        if emit is not None:
                            emit.status("Fetching more context for the next attempt…")
                # TIER: a not-met goal moves THIS task one rung up the ladder, through the hub's escalation
                # rule: it needs a specific reason, taken from the verifier's own finding (what was missing),
                # and it is recorded with the run (tier, tier_source, tier_reason, tier_from). The verifier's
                # ``next_tier`` is a suggestion and no longer jumps rungs. Nothing is stored for later tasks.
                # A rung that does not run the ladder's model has no tier to switch: the next
                # attempt is the same runner with the verifier's feedback, and is described as such.
                # A tool failure is not a capability gap: the retry keeps the same model.
                # ...and neither is a tool the runner's ledger shows failing in this attempt, whatever
                # the verifier called the gap: the same model retries once, and a repeat stops above.
                keep_model = _blocker == "tool_failure" or bool(failing_now)
                if model_applies and tier_idx < len(deep_models) - 1 and not keep_model:
                    _finding = verdict.get("next_action") or verdict.get("reason")
                    _moved = self.escalate_deep_choice(task_selection, run_model, "stop_decision", _finding)
                    if _moved is not None:
                        tier_idx += 1
                        task_selection = {**(task_selection or {}), **_moved}
                        if emit is not None:
                            emit.emit(ProgressEvent(type=EVENT_STATUS, text="Moving up one model tier for the next attempt...",
                                                    data={"deep_tier_escalation": {**_moved, "attempt": attempt}}))
                if budget is not None and tokens_used >= budget:
                    budget_spent = True
                    if emit is not None:
                        emit.status(f"The budget for this work is used up ({tokens_used}/{budget} tokens); stopping.")
                    break
                # INTERIM OUTPUT, two paths. (1) incremental replies (cfg.interim_replies): the structural policy in
                # core/interim_policy.py decides from the verdict enum, whether the loop really runs again (an attempt
                # is left and nothing above stopped it), receipts, coverage and a clock; the message says what exists,
                # why more is coming and what is next. (2) the older done-evidence interim, unchanged.
                if emit is not None and getattr(self.cfg, "interim_replies", False):
                    maybe_send_interim(self, emit, ctx_meta, res, verdict, blocker=_blocker, reason=reason, attempt=attempt,
                                       loop_runs_again=attempt < max_iters, goal=goal)
                elif (emit is not None and getattr(self.cfg, "done_evidence_enabled", False)
                        and _blocker == "more_work" and (res.output or "").strip()
                        and (getattr(plan, "work_shape", None) == "analysis"
                             or parse_coverage(getattr(res, "coverage", None)) is not None)):
                    emit.emit(ProgressEvent(
                        type=EVENT_INTERIM,
                        text=interim_text(res.output, getattr(res, "coverage", None),
                                          verdict.get("next_action") or reason),
                        data=interim_data(getattr(res, "coverage", None), attempt=attempt)))
                current_brief = self._augment_brief(base_brief, res.output or "", verdict)
                verified_not_met = True

            # The metric record closes: the arm reads the metric again, the ledger's rows are reconciled and
            # ride on the result (``DeepResult.metric_results``), with one plain line in its text.
            if not res.met and not res.decision_id:
                # A turn that ends unmet without an ask is a final with a reason, never an ask (platform fault,
                # spent budget, stalled, attempts used up).
                res.stop_reason = stop_reason_of(
                    exhausted_budget=budget_spent, stalled=bool(getattr(res, "stalled", "")),
                    tool_failure=bool(getattr(res, "tool_failure", "")), attempts_spent=True)
            metrics.finish(res)
            # THE FINAL ANSWER STATES ITS COVERAGE: one code-written line from the run's declared numbers (and how to
            # pick the rest up when part of the set is missing), so the statement never rests on a model's wording.
            if getattr(res, "coverage", None) and not res.decision_id:
                tail = "\n\n".join(t for t in (render_coverage_line(res.coverage),
                                               render_continue_plan(res.coverage)) if t)
                if tail:
                    res.output = ((res.output or "").rstrip() + "\n\n" + tail).lstrip()
            # This subgoal parked on a human decision: tell siblings so none of them starts a new
            # attempt after this (see ``parked_order`` above; checked at the aggregation step too,
            # which is what actually keeps a second ask out of the reply regardless of timing).
            if multi and res.decision_id:
                note_parked(task_index)
            # res.met is now the brain-verified outcome (not just the worker's exit code). The fact
            # records it for the broken-promise guard; a verified-not-met run is a confirmed failure.
            if fact is not None:
                if res.met:
                    fact.succeeded = True
                else:
                    fact.failed = True
                    fact.error = fact.error or res.error
                exec_record.facts.append(fact)
            if emit is not None and res.met:
                # A completed subtask is a real milestone — surfaces even in BACKGROUND. Carry the
                # FULL task output so consumers can show exactly what THIS deep task produced (not
                # just a "Completed" line); the terminal renders it in full under the goal header.
                emit.emit(ProgressEvent(type=EVENT_MILESTONE, text=f"Completed: {goal}",
                                        data={"goal": goal,
                                              "run_id": captured_run_id["id"],
                                              "deep_output": _strip_future_context(res.output).strip() or None,
                                              "model": res.model,
                                              "resolved_model": res.resolved_model,
                                              **metrics.event_data(res)}))
            # WARM recent-context write-back (see core/recent_context.py): record the cards+items
            # THIS goal's context actually included, under every applicable scope key, so a task
            # follow-up (another deep goal on the same quest/conversation, or the next chat turn)
            # warm-starts on what this run already found -- the completeness half of the fallback:
            # a background/deep run benefits from warm memory the same way an interactive turn
            # does. Keyed by the GOAL text (what the context was selected FOR). Best-effort, never
            # raises, and runs regardless of whether the goal was ultimately verified met (the
            # context was genuinely used either way).
            if (self.recent_context is not None and self.cfg.recent_context_enabled
                    and per_goal_cards):
                try:
                    goal_scope_keys = self._recent_scope_keys(ctx_meta)
                    if goal_scope_keys:
                        self.recent_context.record(goal_scope_keys, per_goal_cards, goal)
                except Exception:  # noqa: BLE001
                    log.debug("per-goal recent-context record failed", exc_info=True)
            result_goals[id(res)] = goal
            return res

        # Handle nested task groups for sequential dependencies:
        # - flat task dict = run in parallel with others
        # - [task, task, ...] = run sequentially within group, in parallel with other groups
        def is_sequential_group(item):
            return isinstance(item, list)

        # Separate sequential groups from flat tasks
        flat_tasks = []
        seq_groups = []
        for item in subtasks:
            if is_sequential_group(item):
                seq_groups.append([t for t in item if isinstance(t, (dict, list))])
            elif isinstance(item, dict):
                flat_tasks.append(item)

        # Execute: run all groups & flat tasks in parallel, but within each group tasks run sequentially
        all_results: List[Optional[DeepResult]] = []
        all_goals: List[str] = []

        def run_sequential_group(group: List[Any], group_index: int = 0) -> List[Optional[DeepResult]]:
            """Run the steps of a group one after another, returning results in order.

            A step is a task or a list of tasks run together. A task whose ``run_when`` is not met by
            the step before it (the last step that ran something) is not run, so the two branches of
            a condition never both run; a skipped task is told to the person, not silently dropped.
            """
            results: List[Optional[DeepResult]] = []
            previous: Optional[List[Optional[DeepResult]]] = None
            for task_num, step in enumerate(group, 1):
                if previous is not None and cancel_check():
                    break
                tasks = tasks_in(step) if isinstance(step, list) else [step]
                to_run = []
                for t in tasks:
                    if step_allows(t.get("run_when"), previous):
                        to_run.append(t)
                    else:
                        skipped = (t.get("goal") or "").strip() or user_message
                        log.info(f"staged plan: not running {skipped!r}: its run_when {t.get('run_when')!r} "
                                 "is not met by the step before it")
                        if emit is not None:
                            emit.status(sentence(f"Skipping a step whose condition was not met: {ellipsize(skipped, 60)}"))
                if not to_run:
                    continue
                if len(to_run) == 1:
                    step_results = [run_one(to_run[0], task_index=f"{group_index}.{task_num}")]
                else:
                    with ThreadPoolExecutor(max_workers=min(self.cfg.max_parallel, len(to_run))) as step_pool:
                        futs = [step_pool.submit(run_one, t, f"{group_index}.{task_num}.{n}")
                                for n, t in enumerate(to_run, 1)]
                        step_results = [f.result() for f in futs]
                results.extend(step_results)
                previous = step_results
                all_goals.extend((t.get("goal") or "").strip() or user_message for t in to_run)
            return results

        # If only flat tasks (no groups), run all in parallel
        if not seq_groups and flat_tasks:
            if len(flat_tasks) == 1:
                res = run_one(flat_tasks[0], task_index=1)
                all_results.append(res)
                all_goals.append((flat_tasks[0].get("goal") or "").strip() or user_message)
            else:
                workers = min(self.cfg.max_parallel, len(flat_tasks))
                results: List[Optional[DeepResult]] = [None] * len(flat_tasks)
                with ThreadPoolExecutor(max_workers=workers) as pool:
                    futs = {pool.submit(run_one, st, i+1): i for i, st in enumerate(flat_tasks)}
                    for f in futs:
                        results[futs[f]] = f.result()
                all_results.extend([r for r in results if r is not None])
                for st in flat_tasks:
                    all_goals.append((st.get("goal") or "").strip() or user_message)

        # If there are sequential groups, run them with flat tasks in parallel
        # Each group's tasks run sequentially, but groups run parallel with each other
        elif seq_groups or flat_tasks:
            # Combine: each group + each flat task becomes a unit in the thread pool
            all_units = seq_groups + [[t] for t in flat_tasks]  # Wrap flat tasks in lists
            workers = min(self.cfg.max_parallel, len(all_units))

            with ThreadPoolExecutor(max_workers=workers) as pool:
                futs = {pool.submit(run_sequential_group, unit, i+1): i for i, unit in enumerate(all_units)}
                for f in futs:
                    group_results = f.result()
                    all_results.extend([r for r in group_results if r is not None])

        # Aggregate cancellation check: the subtasks above may have stopped early (each attempt
        # loop breaks cooperatively), so re-check once more here before reporting the outcome as a
        # normal "deep" result. This is the point that decides whether the CALLER (Orchestrator.run)
        # sees this as a genuine (possibly partial) deep outcome or a cancelled one.
        if cancel_check is not None and cancel_check():
            if run_facts is not None:
                run_facts.finish([r for r in all_results if r is not None])
            # The workers' results ride along (a stopped or paused worker names the session a
            # later resume continues, and may hand back messages it never confirmed); a caller
            # that only checks ``kind`` is unaffected.
            return OrchestratorResult(kind="cancelled", goals=all_goals, rationale=plan.rationale,
                                      deep_results=[r for r in all_results if r is not None],
                                      exit_reason="cancelled")

        deep_results = [r for r in all_results if r is not None]
        if run_facts is not None:
            run_facts.finish(deep_results)
        # ONE ASK, BUT NEVER AT THE COST OF WHAT ALREADY HAPPENED (structural, on ``decision_id``,
        # never on any result's own text -- hard rule #3).
        #
        # Once ANY subgoal of this fan-out parked on a human decision, exactly ONE ask reaches the
        # reply: the FIRST parked result by subtask order. Every FURTHER parked result is dropped,
        # which is the bug this guards (two independently-reviewed subtasks parked on the same
        # conflict, so the reply carried the conflict question twice plus an extra, unrequested
        # goal proposal).
        #
        # What is NOT dropped is a sibling that already DID its work. The first version of this
        # filter kept the parked result alone, so in a live run where all three requested goals
        # had actually landed the reply was a bare "please approve these changes to proceed": the
        # landed subgoals' own receipts and text never reached the reader, and the ask was the
        # only thing left to read. The order is therefore what happened, then the one ask, then
        # one short code-written continuation sentence. ``parked_order`` above still stops a
        # sibling that had not yet started its next attempt; this step guarantees the shape
        # regardless of how the concurrent runs happened to race.
        #
        # A single-goal turn (``multi`` False) and a fan-out where nothing parked are unaffected.
        if multi:
            parked = next((r for r in deep_results if getattr(r, "decision_id", None)), None)
            if parked is not None:
                # A sibling with nothing of its own to report (it was stopped before it ever ran,
                # because this ask came first) is NAMED as not done yet, never silently dropped:
                # otherwise the turn reads as though that part were handled (review, 2026-10-07).
                not_started = [result_goals.get(id(r)) for r in deep_results
                               if r is not parked and not getattr(r, "decision_id", None)
                               and not result_reports_something(r)]
                not_started = [g.strip().rstrip(".") for g in not_started if g and g.strip()]
                tail = CONTINUE_AFTER_DECISION_NOTE
                if not_started:
                    tail = (NOT_STARTED_AFTER_DECISION_NOTE.format(goals="; ".join(not_started))
                            + "\n\n" + CONTINUE_AFTER_DECISION_NOTE)
                if (parked.output or "").strip():
                    if CONTINUE_AFTER_DECISION_NOTE not in parked.output:
                        parked.output = f"{parked.output}\n\n{tail}"
                else:
                    parked.output = tail
                deep_results = [r for r in deep_results
                                if r is parked
                                or (not getattr(r, "decision_id", None)
                                    and result_reports_something(r))]
                deep_results.sort(key=lambda r: 1 if r is parked else 0)

        return OrchestratorResult(
            kind="deep",
            deep_results=deep_results,
            goals=all_goals,
            rationale=plan.rationale,
        )
