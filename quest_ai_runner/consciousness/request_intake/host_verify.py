"""The verdict on a worker's run at a terminal or channel: one judged call against the done-standard.

Role: it shows a fast enough model the goal, the brief, what the run reported and what the runner's own record says it did, and hands the structured verdict to
``worked_goal``, which decides what happens next. A verdict that cannot be had is raised, so the goal counts as not done."""
from __future__ import annotations

import json
from typing import Any, Callable, Dict, Mapping

from hubofhubs.api import STEP_VERIFY, plan_with_step, render_coverage_line

from quest_ai_runner.self.integrity.prompts.auxiliary_prompts import VERIFY_DONE_EVIDENCE_NOTE, VERIFY_GOAL_TOOL, VERIFY_RUN_OBSERVATIONS_NOTE
from quest_ai_runner.self.integrity.prompts.prompt_specs import render_prompt

#: Characters of a worker's output the judge is shown: its start and its end.
OUTPUT_VIEW = 8000
BLOCKERS = ("more_work", "evidence_only", "format_only", "needs_person", "tool_failure")


def viewed(output: str) -> str:
    if len(output) <= OUTPUT_VIEW:
        return output
    head = int(OUTPUT_VIEW * 0.6)
    return (f"{output[:head]}\n\n[... {len(output) - OUTPUT_VIEW} characters omitted from THIS VIEW ONLY; the worker's output is complete ...]\n\n"
            f"{output[head - OUTPUT_VIEW:]}")


def evidence_of(result: Any) -> str:
    """What the runner itself recorded: the writes and reads it confirmed, and how much of a set was covered."""
    blocks = []
    if getattr(result, "observations_reported", False):
        lines = "\n".join(f"- {line}" for line in result.observations or () if str(line).strip())
        record = lines or "(none recorded: this run's own log shows no confirmed write or read)"
        blocks.append(f"--- THIS RUN'S OWN RECORD (the system's log, not the worker's claim) ---\n{record}\n\n{VERIFY_RUN_OBSERVATIONS_NOTE}\n")
    covered = render_coverage_line(getattr(result, "coverage", None))
    if covered:
        blocks.append(f"--- DONE EVIDENCE ---\n{covered} (declared by the run's own records)\n{VERIFY_DONE_EVIDENCE_NOTE}\n")
    return "".join(blocks)


def verdict_in(raw: Any) -> Mapping[str, Any]:
    """The judge's answer as the mapping ``worked_goal`` reads; raised when it holds no verdict."""
    if isinstance(raw, str):
        raw = json.loads(raw[raw.index("{"):raw.rindex("}") + 1])
    if not isinstance(raw, Mapping) or "met" not in raw:
        raise ValueError("the verifier gave no verdict")
    blocker = str(raw.get("blocker") or "").strip().lower()
    return {**raw, "met": bool(raw["met"]), "blocker": blocker if blocker in BLOCKERS else "more_work"}


def verifier(vendor: Any, model: Callable[[], str], persona: str = "") -> Callable[[str, str, Any], Mapping[str, Any]]:
    """``verify(goal, brief, result)``. ``vendor`` is the turn's ``TurnVendor``, so the call is counted with the turn's tokens."""
    def verify(goal: str, brief: str, result: Any) -> Mapping[str, Any]:
        output = str(result.output or "")
        if not output.strip():
            raise ValueError("the worker produced no output to verify")
        voice = f"--- ACT AS THIS PERSONA WHEN JUDGING ---\n{persona.strip()[:1500]}\n\n" if persona.strip() else ""
        prompt = render_prompt("verify-goal.verdict", persona=voice, standards="", claims_rules="", context="", evidence=evidence_of(result),
                               goal=goal[:1000], brief=brief[:2000], transcript="(no prior turns)", output=viewed(output))
        chosen: Dict[str, Any] = {"model": model(), "tool_schema": VERIFY_GOAL_TOOL}
        return verdict_in(vendor.counted(lambda: plan_with_step(vendor.provider, prompt, step=STEP_VERIFY, **chosen)))
    return verify
