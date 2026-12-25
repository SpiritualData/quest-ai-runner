"""Part of a set is not the set: what a result that covered only some of it means for the next attempt.

Role: it reads the runner's own coverage count and the verdict, and says what verdict the work carries on with. It calls no model."""
from __future__ import annotations

from typing import Any, Mapping, Optional, Tuple

from hubofhubs.api import CONTINUE, DeepResult, continue_decision, coverage_gap, coverage_progress, render_continue_plan, render_coverage_line


def partly_covered(result: DeepResult, verdict: Mapping[str, Any], prior: Optional[Mapping[str, Any]], attempts_left: int,  # standards-waive: logic-in-its-layer moved out of the goal loop unchanged; goes to the hub with it
                   budget_left: Optional[int]) -> Tuple[Optional[Mapping[str, Any]], str]:
    """``(verdict to carry on with, "")`` while another attempt is worth making, else ``(None, why)`` with the partial outcome put on the result."""
    progressed = coverage_progress(prior, result.coverage)
    choice, why = continue_decision(coverage_gap(result.coverage), attempts_left=attempts_left, budget_left=budget_left, progressed=progressed)
    plan = render_continue_plan(result.coverage)
    if choice != CONTINUE:
        result.met = False
        result.verdict_reason, result.verdict_next_action = "only part of the set was covered: " + why, plan
        result.error = result.error or ("Partial: " + render_coverage_line(result.coverage))
        return None, why
    line = "only part of the set is covered so far: " + render_coverage_line(result.coverage)
    return dict(verdict, met=False, blocker="more_work", need_more_context=False,
                reason=(not verdict.get("met") and verdict.get("reason")) or line,
                next_action=" ".join(t for t in (not verdict.get("met") and verdict.get("next_action"), plan) if t)), ""
