"""Find the intent specifications a new use case or input concerns, from an ESOI specification index.

The generic stages (field-weighted lexical narrowing, optional vector widening, reciprocal rank fusion, the confidence gate,
batched judging, links) are the ESOI library's ``esoi.spec_search``; the index is its ``esoi.spec_index``. This module is what
is QAR's own: the index loader, the judge prompt and the model call, and the gate thresholds tuned for QAR's records. QAR applies ESOI's
specification search (``@esoi/spec-search``) with those, in ``select_specs``.

With no provider the fused candidates are the answer (graceful: never worse than lexical).
"""
from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Sequence, Union

from esoi import spec_search as search_lib

from hubofhubs.api import prompt_budget
from quest_ai_runner.self.integrity.prompts.prompt_specs import declare, render_prompt
from hubofhubs.api import STEP_SELECT, answer_with_reasoning

log = logging.getLogger("quest-ai-runner.spec-selection")

SUPPORTED_INDEX_VERSION = 1
VectorSearch = search_lib.VectorSearch
SpecSelection = search_lib.Selection   # ids, candidates, linked, calls, failed_batches, sources, route
# Records that state intent are candidates; implementations are reached through their solution's links (there are several per
# solution and they would crowd the candidates).
CANDIDATE_KINDS = search_lib.RECORD_CANDIDATE_KINDS
# The gate (documented in docs/explanation/spec-selection.md): the vector thresholds were tuned on the dev split of the evaluation cases only.
# The lexical thresholds are OFF, on purpose. The first search is the hub's finder of applicable solutions (ESOI 0.17), whose score is a likelihood
# relative to its best candidate, so the top score is exactly 1.0 in every one of the 76 labelled cases and no threshold separates a clear request from
# an empty one (knowledge k-spec-selection-1; the rule that fixed Relevant Solutions' threshold, threshold_from_cases, returns its lowest cut). Off means
# a lexical threshold outside 0 to 1: sure needs a score above any likelihood and nothing needs one below any, so only the vector search answers without
# the judge and every other request costs the one judging call (68% of the 76 cases). Turn it on only with a score that varies across requests.
LEXICAL_SURE_OFF, LEXICAL_NOTHING_OFF = 2.0, 0.0
GATE = search_lib.Gate(sure_vector=0.72, sure_lexical=LEXICAL_SURE_OFF, nothing_vector=0.52, nothing_lexical=LEXICAL_NOTHING_OFF, agree_rank=3, pool=20)

SELECT_PROMPT = """You choose which project specifications a new request concerns.

REQUEST: {task}

CANDIDATES (kind id: title. summary):
{block}

Return the candidates that the request concerns: a problem it exhibits, an ideal that decides what "better" means for it, \
a solution or metric it should use. Prefer the most specific records and at most four. Return an empty list only when the \
request is about something none of the candidates describe (a similar word is not enough). Use only the ids shown. Respond \
with ONLY valid JSON (no markdown): {{"ids": ["<id>", ...]}}"""


def load_spec_index(source: Union[str, Path, Dict[str, Any]]) -> Dict[str, Any]:
    """The index from a file path or an already parsed dict; refuses a version this module does not understand."""
    index = source if isinstance(source, dict) else json.loads(Path(source).read_text(encoding="utf-8"))
    if index.get("version") != SUPPORTED_INDEX_VERSION or "entries" not in index:
        raise ValueError(f"not a version {SUPPORTED_INDEX_VERSION} specification index (esoi spec index writes one)")
    return index


def model_judge(provider: Any, model: Optional[str]) -> Callable[[str, List[str], int], str]:
    """The library's ``judge``: renders the QAR prompt over the candidate lines, calls the model, returns its reply text. A
    failing call raises and the library keeps the candidates."""
    def judge(task: str, lines: List[str], limit: int) -> str:  # noqa: ARG001  the prompt does not name a limit
        return answer_with_reasoning(provider, [{"role": "user", "content": render_prompt("spec-selection.batch-judge", task=task, block="\n".join(lines))}],
                                     model=model, reasoning="minimal", step=STEP_SELECT)
    return judge


def card_line(entry: Dict[str, Any]) -> str:
    return f"{entry['kind']} {entry['id']}: {entry['title']}" + (f". {entry['summary']}" if entry.get("summary") and entry["summary"] != entry["title"] else "")


def select_specs(task: str, index: Dict[str, Any], *, provider: Any = None, model: Optional[str] = None,
                 vector_search: Optional[VectorSearch] = None, k_lexical: int = 15, k_vector: int = 15,
                 batch_size: int = 10, max_workers: int = 4, expand: int = 1,
                 kinds: Optional[Sequence[str]] = CANDIDATE_KINDS) -> SpecSelection:
    """The records of ``index`` that the request ``task`` concerns, as a ``SpecSelection`` (ids best first, linked ids after). Lexical narrowing and an
    optional vector search propose candidates; the confidence gate (``GATE``) answers the clear cases and the empty ones itself, and every other request
    costs one cheap model call that judges the best candidates together. With no provider the best fused candidates are the answer."""
    return search_lib.search(prompt_budget.decision_excerpt(task), search_lib.views_from_index(index),
                            judge=model_judge(provider, model) if provider is not None else None, vector_search=vector_search,
                            strategy="gated", k_lexical=k_lexical, k_vector=k_vector, batch_size=batch_size, max_workers=max_workers,
                            expand=expand, ranked_kinds=kinds, gate=GATE, line_text=None)


SELECT_SPEC = declare(
    "spec-selection.batch-judge", solution="choose-the-context", metric="metric-spec-selection",
    tier="caller", cache_layer="none", template=SELECT_PROMPT)
