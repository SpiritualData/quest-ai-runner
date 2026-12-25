"""Does a finished piece of work need a person: Quest Decision Requests calls the hub's Judgment Calls and adds only Quest's own rules.

The hub (``hubofhubs`` Judgment Calls, a finished piece of work) decides with small cross-checked structured calls whether the output needs a person and which
question; it knows nothing of Quest. Here Quest adds what is its own: where the person's standing answers and the asks already made are read from (the sink,
``standing_context_for_quest``), and what is done with the answer (the runner files it through ``ask_policy.file_ask``). The model call is the lane's fast tier,
named by the role ``judge-needs-person.view``, never a model name. Structure only in this module: no word of the output is searched.
"""
from __future__ import annotations

import logging
from typing import Any, Callable, Dict, Optional, Tuple

from hubofhubs.api import STEP_UNDERSTAND, answer_with_reasoning

log = logging.getLogger("quest-ai-runner.finished_work_judgment")

NO_PERSON: Dict[str, Any] = {"person_needed": False, "question": "", "decision": "proceed"}


def judge_finished_output(ask: Callable[[str], str], output: str, brief: str, standing: str = "", asks: str = "", person: str = "") -> Dict[str, Any]:
    """The hub's decision on one finished output (``person_needed``, ``question``, ``decision``), or no person needed when it cannot run. Never raises."""
    if not (output or "").strip():
        return dict(NO_PERSON)
    try:
        from hubofhubs.api import SeverityPolicy
        return dict(SeverityPolicy().decide({"finished": {"output": output, "brief": brief}}, person, {"ask": ask, "standing": standing, "asks": asks}))
    except Exception:  # noqa: BLE001 -- a judgment that cannot run asks nobody
        return dict(NO_PERSON)


def needs_person(registry: Any, provider_for: Callable[[str], Any], standing_for: Callable[[Optional[str]], Tuple[str, str]],
                 output: str, brief: str, quest_id: Optional[str], person: str = "") -> Dict[str, Any]:
    """Does this finished output need a person, and which question: the judgment above, run on the lane's model for that role with what
    ``standing_for`` reads of the person's standing answers and earlier asks. No person needed when the call cannot run."""
    if not (output or "").strip():
        return dict(NO_PERSON)
    try:
        model = registry.resolve_role("judge-needs-person.view")
        provider = provider_for(model)

        def ask(prompt: str) -> str:
            return str(answer_with_reasoning(provider, [{"role": "user", "content": prompt}], model=model, step=STEP_UNDERSTAND,
                                             system="Answer only with the JSON asked for. Never use em dashes.") or "")
        standing, asks = standing_for(quest_id)
        return judge_finished_output(ask, output, brief, standing, asks, person)
    except Exception as error:  # noqa: BLE001 -- a judgment that cannot run asks nobody
        log.warning("needs_person: could not judge (%s: %s); no ask is filed", type(error).__name__, error)
        return dict(NO_PERSON)
