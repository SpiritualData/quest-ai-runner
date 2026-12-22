"""VectorContextAssembler: QAR's binding of the hub's vector context assembler (``hubofhubs.recall.vector_assembler``).

The assembler is the hub's: parallel multi-query semantic search over a ``VectorStore``, the optional LLM query generation
and hit review, the confidence gate on raw similarity, the specificity-then-recency ranking, the stable render order, the
card-reference resolution, the cross-scope fence, the cold-start seed and the association capacity bound. It reads no
environment and holds no prompt of its own. What stays with QAR:

* the seeded-card scope ``CARD_SEED_SCOPE`` (its digest is part of every stored point, so the key QAR wrote under is kept);
* the seed ceiling, read from ``QAR_VECTOR_MAX_SEED_ITEMS`` (``default_max_seed_items``);
* the prompt budget that trims a long brief to the gist query generation needs (the prompts of its model steps are formed by the hub from
  the records of their prompt solutions, so QAR holds no wording of them);
* the seed thread's name, and the declaration that this class is the ``vector`` implementation of ``select-context``.
"""
from __future__ import annotations

import logging
import os
from typing import Any, Optional

from esoi import implementation
from hubofhubs.api import vector_assembler as hub
from hubofhubs.api import (
    MAX_SEED_ITEMS_DEFAULT, SNIPPET_MAX_CHARS, VECTOR_HIT_MAX_CARD_REF_CHARS, VECTOR_HIT_MAX_CARD_REFS, seed_source_takes_limit, snippet,
    task_slug)

from hubofhubs.api import prompt_budget
from quest_ai_runner.body.internal_context.card_store.vector_scopes import CARD_SEED_SCOPE

logger = logging.getLogger(__name__)


def default_max_seed_items() -> int:
    """The seed ceiling from the environment, else the hub's default. Never raises."""
    raw = os.getenv("QAR_VECTOR_MAX_SEED_ITEMS", "").strip()
    if not raw:
        return MAX_SEED_ITEMS_DEFAULT
    try:
        value = int(raw)
    except ValueError:
        logger.warning("vector seed: QAR_VECTOR_MAX_SEED_ITEMS=%r is not an integer — using %d",
                       raw, MAX_SEED_ITEMS_DEFAULT)
        return MAX_SEED_ITEMS_DEFAULT
    return value if value >= 0 else MAX_SEED_ITEMS_DEFAULT


@implementation("retrieve-context-within-a-token-budget", "vector")
class VectorContextAssembler(hub.VectorContextAssembler):
    """The hub's vector assembler under QAR's seed scope, seed ceiling, brief excerpt and seed thread name.

    Takes the hub's constructor arguments (``vector_store`` first, then ``provider``, ``query_model``, ``llm_review``,
    ``num_queries``, ``top_k``, ``confidence_min_score``, ``max_in_view``, ``half_life_days``, ``max_associations``,
    ``max_seed_items``, ``seed_source``, ``seed_in_background``, ``reference_resolvers``, ``max_card_refs``,
    ``max_card_ref_chars``, ``clock``); ``max_seed_items=None`` takes ``default_max_seed_items()``.
    """

    def __init__(self, vector_store: Any, *, max_seed_items: Optional[int] = None, **settings: Any) -> None:
        # Quest affinity weights: inert (1.0) unless QAR_QUEST_SCOPE_MODE=affinity, where the quest tags rank instead of fence.
        from quest_ai_runner.intelligence.higher_mind.objectives.scope_tags import AFFINITY_AWAY_FACTOR, AFFINITY_HOME_BOOST, affinity_mode
        if affinity_mode():
            settings.setdefault("affinity_home_boost", AFFINITY_HOME_BOOST)
            settings.setdefault("affinity_away_factor", AFFINITY_AWAY_FACTOR)
        super().__init__(
            vector_store,
            max_seed_items=default_max_seed_items() if max_seed_items is None else max_seed_items,
            seed_scope=CARD_SEED_SCOPE, excerpt=prompt_budget.decision_excerpt, seed_thread_name="qar-vector-seed", **settings)

    def assemble(self, task_text: str, *, meta: Optional[dict] = None) -> Any:
        from quest_ai_runner.intelligence.higher_mind.objectives.scope_tags import affinity_meta
        return super().assemble(task_text, meta=affinity_meta(meta) if meta else meta)
