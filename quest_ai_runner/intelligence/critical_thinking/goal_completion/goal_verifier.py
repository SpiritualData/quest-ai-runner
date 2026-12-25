"""The done-check on a worker's run or an answer: did it meet the done-standard at the quality bar.

Role: one judged call, shown the goal, the brief, the output, the same context the judged call saw, and the system's own record of what happened. It returns the
structured verdict or why there is none. A verdict that cannot be had is never read as met. It decides nothing about what happens next."""
from __future__ import annotations

import json
import logging
from dataclasses import dataclass
from typing import Any, Callable, Dict, List, Optional, Tuple

from hubofhubs.api import STEP_VERIFY, ExecutionRecord, plan_with_step, render_coverage_line, render_requirements

from quest_ai_runner.intelligence.critical_thinking.goal_completion.verdict import verdict_of
from quest_ai_runner.intelligence.critical_thinking.goal_completion.verify_view import (
    VERIFY_WEB_EVIDENCE_MAX_CHARS, truncate_verify_context, verify_output_view)
from quest_ai_runner.intelligence.subconscious.context_retriever.card_filter import _extract_json
from quest_ai_runner.self.integrity.prompts.auxiliary_prompts import (
    VERIFY_CLAIMS_RULES, VERIFY_DONE_EVIDENCE_NOTE, VERIFY_GOAL_TOOL, VERIFY_RUN_OBSERVATIONS_NOTE, VERIFY_SUPPORT_RULES)
from quest_ai_runner.self.integrity.prompts.prompt_layers import compose_layers
from quest_ai_runner.self.integrity.prompts.prompt_specs import render_prompt
from quest_ai_runner.world.model_plumbing.vendor_model_caller.provider_call import provider_call_accepts_layers

log = logging.getLogger("quest-ai-runner.goal_verifier")


@dataclass(frozen=True)
class Judge:
    """What the check is run with."""
    registry: Any
    provider_for: Callable[[str], Any]
    verify_tier: str
    planner_tier: str


@dataclass(frozen=True)
class Judged:
    """What is judged, and what the judge may see of it. ``persona`` is the voice it judges as, ``standards`` the quality bar (guidance cards),
    ``context`` the block the judged call itself saw, ``read_evidence`` an already rendered block of what was read this turn. ``observations`` are the
    runner's own receipts, shown only when ``observations_reported``. ``exec_record`` adds the honesty of completion claims to the same verdict."""
    goal: str
    brief: str
    output: str
    persona: str = ""
    standards: str = ""
    transcript: str = ""
    context: str = ""
    read_evidence: str = ""
    exec_record: Optional[ExecutionRecord] = None
    check_support: bool = False
    observations: Optional[List[str]] = None
    observations_reported: bool = False
    done_evidence: Optional[List[str]] = None
    coverage: Optional[Dict[str, Any]] = None
    participants: Optional[List[Dict[str, Any]]] = None
    task: str = ""          # the request in its own words, where ``goal`` is a model's reading of it


def task_block(work: Judged) -> str:
    """The goal a worker was given is written by a model and can drift from the request, so the request's own words are shown beside it and decide."""
    if not work.task.strip():
        return ""
    return ("--- THE TASK AS IT WAS ASKED, IN ITS OWN WORDS (this decides) ---\n" + work.task.strip()[:4000] + "\n\n"
            "The GOAL is one reading of this task. Met means what the task asks is done. Where the goal asks for less, more or something else than "
            "the task, judge by the task: a result that satisfies the goal and not the task is not met.\n\n")


def run_record(work: Judged) -> str:
    """The run's own receipts, from its runner's bookkeeping, never from the wording of its output. An empty list on a write goal is proof of no write."""
    if not work.observations_reported:
        return ""
    lines = [str(o).strip() for o in (work.observations or []) if str(o or "").strip()]
    shown = (truncate_verify_context("\n".join(f"- {line}" for line in lines), VERIFY_WEB_EVIDENCE_MAX_CHARS) if lines
             else "(none recorded: this run's own log shows no confirmed write or read)")
    return ("--- THIS RUN'S OWN RECORD (INTERNAL: the system's log of what the run actually "
            "did, built from its runner's own receipts, not the worker's claim in the output "
            "below) ---\n" + shown + "\n\n" + VERIFY_RUN_OBSERVATIONS_NOTE + "\n")


def done_block(work: Judged) -> str:
    """The requirements to judge and the runner's own count of how much of a set was processed."""
    requirements = render_requirements(work.done_evidence or [])
    coverage = render_coverage_line(work.coverage)
    if not (requirements or coverage):
        return ""
    lines = ["--- DONE EVIDENCE (INTERNAL: what shows this work done) ---"]
    if requirements:
        lines.append(requirements)
    if coverage:
        lines.append(coverage + " (declared by the run's own records)")
    return "\n".join(lines) + "\n" + VERIFY_DONE_EVIDENCE_NOTE + "\n"


def people_block(work: Judged) -> str:
    """Lets a needs_person verdict name a teammate. Code resolves the id against the same list, so a wrong pick cannot misroute an ask."""
    people = [p for p in (work.participants or []) if isinstance(p, dict) and p.get("user_id")]
    if len(people) <= 1:
        return ""
    return ("--- PEOPLE IN THIS CONVERSATION (INTERNAL) ---\n"
            + "\n".join(f"- {p.get('name') or p['user_id']} (id {p['user_id']})" for p in people)
            + "\nIf blocker is needs_person, set asked_of=member and member_ref to the id of the person "
              "only they can answer; otherwise asked_of=asker.\n")


def parts_of(work: Judged) -> Tuple[Dict[str, str], Dict[str, str]]:
    """The head of the judging prompt (persona, standards, context block) and the slots of this piece of work."""
    persona = f"--- ACT AS THIS PERSONA WHEN JUDGING ---\n{work.persona.strip()[:1500]}\n\n" if work.persona.strip() else ""
    standards = (f"--- QUALITY STANDARDS (the bar the result must meet) ---\n{work.standards.strip()[:3000]}\n\n"
                 if work.standards.strip() else "")
    claims = ""
    if work.exec_record is not None:
        claims = VERIFY_CLAIMS_RULES.format(record=work.exec_record.summary()[:2000]) + (VERIFY_SUPPORT_RULES if work.check_support else "")
    context = truncate_verify_context(work.context) if work.context.strip() else ""
    context_block = ("--- CONTEXT AVAILABLE TO THE WORKER (INTERNAL: the same assembled context/cards the "
                     "worker had access to when producing this output; use it to judge whether the output "
                     "is actually grounded and complete) ---\n" + context + "\n\n") if context else ""
    slots = {"claims_rules": claims, "evidence": task_block(work) + work.read_evidence + run_record(work) + done_block(work) + people_block(work),
             "goal": work.goal[:1000], "brief": work.brief[:2000], "transcript": work.transcript.strip()[:2000] or "(no prior turns)",
             "output": verify_output_view(work.output)}
    return {"persona": persona, "standards": standards, "context": context_block}, slots


def models_of(judge: Judge) -> List[str]:
    """The judge's tier first, then the planner's, so a deployment whose best tier cannot be served keeps the check it had."""
    models: List[str] = []
    for call, tier in (("verify-goal.verdict", judge.verify_tier), ("route-a-message.planner", judge.planner_tier)):
        try:
            resolved = judge.registry.resolve_role(call, tier)
        except Exception:  # noqa: BLE001 -- an unresolvable tier just drops out of the ladder
            continue
        if resolved and resolved not in models:
            models.append(resolved)
    return models


def asked(judge: Judge, model: str, work: Judged) -> Any:
    """One judging call. The cache-layered blocks carry the same content as the flat prompt (persona and standards in the head, the context byte-identical to
    the judged call's). A provider that cannot force a tool returns text, read for its JSON object."""
    provider = judge.provider_for(model)
    head, slots = parts_of(work)
    kwargs: Dict[str, Any] = {"model": model, "tool_schema": VERIFY_GOAL_TOOL}
    if provider_call_accepts_layers(provider.plan):
        tail = render_prompt("verify-goal.verdict", persona="", standards="", context="", **slots)
        context = truncate_verify_context(work.context) if work.context.strip() else ""
        kwargs["layers"] = compose_layers(persona=work.persona, standards=work.standards, context=context, tail=tail).blocks()
    raw = plan_with_step(provider, render_prompt("verify-goal.verdict", **head, **slots), step=STEP_VERIFY, **kwargs)
    return json.loads(_extract_json(raw) or "{}") if isinstance(raw, str) else raw


def check(judge: Judge, work: Judged) -> Tuple[Optional[Dict[str, Any]], Optional[str]]:
    """``(verdict, None)``, or ``(None, why)`` when the check could not run; the caller treats that as unverified. Never raises."""
    if not (work.output or "").strip():
        return None, "the worker produced no output to verify"
    models = models_of(judge)
    if not models:
        return None, "no verify tier resolved to a usable model"
    last_error = "verifier returned no usable verdict"
    for model in models:
        try:
            raw = asked(judge, model, work)
            if isinstance(raw, dict) and "met" in raw:
                return verdict_of(raw, work.check_support), None
            last_error = f"verifier response missing 'met' (model={model})"
        except Exception as e:  # noqa: BLE001 -- verification must never break the run
            last_error = f"{type(e).__name__}: {e}"
            log.warning("Goal verification call failed (model=%s): %s", model, last_error, exc_info=True)
    return None, last_error
