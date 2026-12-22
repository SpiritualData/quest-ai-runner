"""QAR's Qdrant store: the hub's ``QdrantVectorStore`` (the ``index-by-meaning`` arm) with QAR's settings handed over as data.

The store is the hub's. What QAR states, once at construction, is ``vector_store_settings()``: the collection prefix ``qar_ctx`` and the embedded store's
default folder (what the points already stored were written under), the seeded-card scope ``CARD_SEED_SCOPE`` (its digest is part of every stored
point), and the embed batch size and length cap read from ``QAR_EMBED_BATCH`` and ``QAR_EMBED_MAX_CHARS``. The class is kept because
``quest_ai_runner.api.QdrantVectorStore`` is what the host constructs: leaving the settings out there would write new points under another prefix.

Install the optional extra to use it: ``pip install 'quest-ai-runner[qdrant]'`` (``qdrant-client`` and ``fastembed``). The embedder factories and ids live in
``body.configuration.embedder_settings`` and are re-exported here.
"""
from __future__ import annotations

from typing import Any

from esoi import implementation
from hubofhubs.api import QdrantVectorStore as HubQdrantVectorStore
from hubofhubs.api import SCOPE_KEY, STORE_KEY, VectorStoreSettings, point_id, scope_hash  # noqa: F401  (re-exported)

from quest_ai_runner.body.configuration.embedder_settings import (  # noqa: F401  (re-exported)
    EMBED_BATCH_DEFAULT, FASTEMBED_EMBEDDER_ID, embed_batch_size, embed_max_chars, embedder_id_from_env, make_openai_embedder,
    make_voyage_embedder, openai_embedder_id, voyage_embedder_id)
from quest_ai_runner.body.internal_context.card_store.vector_scopes import CARD_SEED_SCOPE, DEFAULT_PREFIX

COLLECTION_PREFIX = DEFAULT_PREFIX
DEFAULT_STORE_PATH = ".quest-context/qdrant"


def vector_store_settings() -> VectorStoreSettings:
    """QAR's settings for the vector store, read now (the environment-backed batch size and length cap are fixed when a store is built)."""
    return VectorStoreSettings(collection_prefix=COLLECTION_PREFIX, default_path=DEFAULT_STORE_PATH, seed_scope=CARD_SEED_SCOPE,
                               embed_batch_size=embed_batch_size(), embed_max_chars=embed_max_chars())


@implementation("index-by-meaning", "qdrant")
class QdrantVectorStore(HubQdrantVectorStore):
    """The hub's Qdrant store built with QAR's settings (an argument still beats them)."""

    def __init__(self, **options: Any) -> None:
        options.setdefault("settings", vector_store_settings())
        try:
            super().__init__(**options)
        except ImportError as exc:
            raise ImportError(str(exc).replace("hubofhubs[qdrant]", "quest-ai-runner[qdrant]")) from exc
