"""QAR's data for the hub's store fence (``hubofhubs.api.StoreFencedVectorStore``).

The fence is the hub's: it makes the vector arm see exactly the stores a reader may see. What stays with QAR is what the points already stored
were written under (the seeded-card scope, the ``qar_ctx`` collection prefix), the remedy its command line offers for an embedded location, and the
``QAR_VECTOR_UNATTRIBUTED`` opt-in, read here and handed over as an argument.
"""
from __future__ import annotations

import os
from typing import Any, Optional

from hubofhubs.api import StoreFencedVectorStore as HubStoreFencedVectorStore

from quest_ai_runner.body.internal_context.card_store.card_store_vectors import DEFAULT_PREFIX, ReaderFactory
from quest_ai_runner.body.internal_context.card_store.vector_scopes import CARD_SEED_SCOPE

PUBLISH_HINT = "publish them on a server (`context store-info --vector-location URL`)"


def unattributed_from_env() -> bool:
    """``QAR_VECTOR_UNATTRIBUTED``: a single-tenant vector store whose task associations predate the fence are all this reader's own."""
    return (os.getenv("QAR_VECTOR_UNATTRIBUTED") or "").strip().lower() in ("1", "true", "yes")


def StoreFencedVectorStore(inner: Any, store: Any, vector_space: str = "", include_unattributed: Optional[bool] = None,  # noqa: N802
                           reader_factory: Optional[ReaderFactory] = None) -> HubStoreFencedVectorStore:
    """The hub's fence with QAR's seed scope, collection prefix, remedy wording and unattributed opt-in as data."""
    return HubStoreFencedVectorStore(
        inner, store, vector_space, unattributed_from_env() if include_unattributed is None else include_unattributed, reader_factory,
        seed_scope=CARD_SEED_SCOPE, default_prefix=DEFAULT_PREFIX, publish_hint=PUBLISH_HINT)
