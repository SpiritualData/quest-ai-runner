"""A finished result whose work is done but whose FORM is not: one fast call rewrites the form and nothing else.

Role: it fixes a missing report block, a section's order or a draft's wording. It does no work, starts no run and raises no tier."""
from __future__ import annotations

import logging
from typing import Any, Callable, Optional

from hubofhubs.api import STEP_UNDERSTAND, answer_with_reasoning

from quest_ai_runner.intelligence.proactivity import autopilot_kpi_report as kpi

log = logging.getLogger("quest-ai-runner.result_form")

#: A rewrite shorter than this share of the original has dropped work and is not used.
MIN_KEEP = 0.6


def asked_of_form(original: str, gap: str, brief: str, wants_kpi: bool) -> str:
    kpi_spec = ""
    if wants_kpi and "## KPIs" in brief:
        kpi_spec = "\n\nTHE KPI SECTION OF THE BRIEF (what the block must hold):\n" + brief[brief.index("## KPIs"):][:3000]
    return (
        "Below is the finished output of a piece of work. The work itself is done and stands. The only thing missing is its FORM, named here:\n"
        f"{gap.strip()[:600]}\n\n"
        "Return the whole output again with only that form fixed. Keep every fact, number, file name and sentence of the work as it is; add, move or "
        "reword only what the named gap needs. Where a report block is missing, write it from what the output itself says, and put 0 with a blocker "
        "saying it was not reported for any value the output does not state. Do not add new work, claims or sources. Never use em dashes. "
        "Answer with the output text only." + kpi_spec + "\n\nOUTPUT:\n" + original)


def fixed_form(registry: Any, provider_for: Callable[[str], Any], output: str, *, gap: str, brief: str = "") -> Optional[str]:
    """The result with its form fixed, or None when the call failed or its answer cannot be trusted (empty, much shorter than the original, or
    still without the KPI block the brief asked for); the caller then treats the gap as real work."""
    original = str(output or "").strip()
    if not original or not str(gap or "").strip():
        return None
    wants_kpi = kpi.START in str(brief or "") and kpi.parse_report(original) is None
    try:
        model = registry.resolve_role("fix-result-form.rewrite")
        fixed = str(answer_with_reasoning(
            provider_for(model), [{"role": "user", "content": asked_of_form(original, gap, brief, wants_kpi)}], model=model, step=STEP_UNDERSTAND,
            system="You fix the form of a finished result and change nothing else. Never use em dashes.") or "").strip()
    except Exception as error:  # noqa: BLE001 -- the gap then goes the ordinary way
        log.warning("fixed_form: the fast-tier rewrite failed (%s: %s)", type(error).__name__, error)
        return None
    if not fixed or len(fixed) < MIN_KEEP * len(original) or (wants_kpi and kpi.parse_report(fixed) is None):
        log.info("fixed_form: the rewrite was not usable (%d chars from %d); treating the gap as work", len(fixed), len(original))
        return None
    return fixed
