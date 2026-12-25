"""One ranking over context cards and ESOI records: QAR's application of ESOI's specification search (``@esoi/spec-search``) to both.

The ESOI library's ``esoi.spec_search`` ranks cards and records in one list (views over cards and over the specification index, one lexical
search, an optional vector search, one fusion, the confidence gate, at most one model call, links, "no solution yet"). This module is QAR's part
only: the judge prompt and model call, the gate thresholds and the ranked and linked kinds. It answers the read-only tool
``search_cards_and_specs``; a run's own context is assembled by its context assembler and ``find_specs``. No stage is tuned for the mixed
list: the gate thresholds are ``spec_selection``'s, tuned on records alone.
"""
from __future__ import annotations

from typing import Any, Callable, List, Optional, Sequence

from esoi import spec_search as search_lib

from hubofhubs.api import prompt_budget
from quest_ai_runner.self.integrity.prompts.prompt_specs import declare, render_prompt
from quest_ai_runner.intelligence.critical_thinking.esoi_application.spec_selection import GATE, VectorSearch
from hubofhubs.api import STEP_SELECT, answer_with_reasoning

CARD_SOURCE = "cards"
CARD_KEY_PREFIX = "card:"   # a card view's key
RANKED_KINDS = ("card", "solution", "problem")
LINKED_KINDS = ("ideal", "metric", "intent", "implementation")   # also the order a ranked record brings them in

SELECT_PROMPT = """You choose what a run needs in view for a request: context cards (notes, files, conversations a project \
keeps) and the project's specification records (a problem it exhibits, a solution it should use).

REQUEST: {task}

CANDIDATES (kind key: title. text):
{block}

Return the candidates the request concerns, most useful first, at most {limit}. Return an empty list only when the request is \
about something none of the candidates describe (a similar word is not enough). Use only the keys shown. Respond with ONLY \
valid JSON (no markdown): {{"ids": ["<key>", ...]}}"""


def model_judge(provider: Any, model: Optional[str]) -> Callable[[str, List[str], int], str]:
    """The library's ``judge`` for the mixed list: the QAR prompt over the candidate lines, one model call, the reply text."""
    def judge(task: str, lines: List[str], limit: int) -> str:
        prompt = render_prompt("search-cards-and-specs.pool-judge", task=task, limit=limit, block="\n".join(lines))
        return answer_with_reasoning(provider, [{"role": "user", "content": prompt}], model=model, reasoning="minimal", step=STEP_SELECT)
    return judge


def search_cards_and_specs(task: str, views: Sequence[search_lib.View], *, provider: Any = None, model: Optional[str] = None,
                           vector_search: Optional[VectorSearch] = None, k_lexical: int = 15, k_vector: int = 15,
                           max_ranked: int = 5, expand: int = 3, ranked_kinds: Sequence[str] = RANKED_KINDS,
                           tags: Optional[Sequence[str]] = None, tag_table: Optional[search_lib.TagTable] = None,
                           tag_mode: str = "boost") -> search_lib.Selection:
    """The cards and records ``task`` concerns, in one ranked list labelled by kind (the library's gated ``esoi.spec_search.search``): cards,
    solutions and problems are ranked together and ideals, metrics, intents and implementations are reached through links, with
    ``no_solution_yet`` set when the top record is a problem or intent no solution serves. ``max_ranked`` is the one item budget across sources.
    ``tags`` (off by default) boosts the views that carry any of them, or with ``tag_mode="filter"`` keeps only those."""
    return search_lib.search(prompt_budget.decision_excerpt(task), views,
                             judge=model_judge(provider, model) if provider is not None else None, vector_search=vector_search,
                             strategy="gated", k_lexical=k_lexical, k_vector=k_vector, max_ranked=max_ranked, expand=expand,
                             ranked_kinds=ranked_kinds, link_kinds=LINKED_KINDS, tags=tags, tag_table=tag_table,
                             tag_mode=tag_mode, gate=GATE, line_text=None)


SELECT_SPEC = declare(
    "search-cards-and-specs.pool-judge", solution="choose-the-context",
    metric="metric-search-cards-and-specs", tier="caller", cache_layer="none",
    template=SELECT_PROMPT)
