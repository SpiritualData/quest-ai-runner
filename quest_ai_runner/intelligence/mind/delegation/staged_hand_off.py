"""Handing a staged plan to a runner that can realise it as real stages.

Role: a plan made of ordered stages (``hubofhubs`` staged plan: tasks that run in sequence, some only when an earlier one failed or succeeded) is offered
whole to the runner a single task of it would run on, when that runner can run stages itself (the ``StagedPlanRunner`` port); otherwise the deep run
carries the plan out in process. A mixin of ``Orchestrator`` (see ``orchestrator.py``): methods only, state lives on the instance; ``DeepRunMixin._run_deep``
calls ``_hand_off_staged_plan`` before it runs any task itself.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional

from hubofhubs.api import DeepResult, runner_starts_background_work, split_plan
from quest_ai_runner.body.internal_context.adapters_values import PlanDecision
from quest_ai_runner.consciousness.judgment_calls.interface import StagedPlanRunner
from quest_ai_runner.body.configuration.orchestrator_constants import log
from quest_ai_runner.body.configuration.orchestrator_types import OrchestratorResult
from quest_ai_runner.intelligence.mind.planner.orchestrator_decide_tool import DEFERRED_RUNNER_KEY
from quest_ai_runner.intelligence.mind.planner.orchestrator_decisions import apply_quest_data_ladder_guard


class StagedHandOffMixin:
    """Offering a staged plan to a runner that can run its stages."""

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
