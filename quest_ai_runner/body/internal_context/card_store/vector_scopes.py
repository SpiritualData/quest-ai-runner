"""QAR's name for the seeded-card partition of its vector store.

The partition and the seed list type are the hub's (``hubofhubs.recall.vector_scopes``: why seeded cards get a scope of their
own, and how the store treats it). What stays here is the persisted key: a scope's digest is part of every stored point and of
its point id, so the key QAR's existing points were written under (``qar_point_class``) must not change, and QAR hands this
dict to the hub's store and assembler as their ``seed_scope``.
"""
from typing import Any, Dict

from typing import Optional

from hubofhubs.api import SeedItems
from hubofhubs.api import card_vectors as hub_vectors
from hubofhubs.api import Compatibility, ReaderFactory, compatibility  # noqa: F401  (the hub's, for callers that reach them here)

__all__ = ["CARD_SEED_SCOPE", "DEFAULT_PREFIX", "SeedItems", "read_only_reader", "default_reader_factory", "remote_mount_readers",
           "Compatibility", "ReaderFactory", "compatibility"]

DEFAULT_PREFIX = "qar_ctx"   # the collection prefix the points already stored were written under


CARD_SEED_SCOPE: Dict[str, Any] = {"qar_point_class": "card_seed"}


def read_only_reader(client: Any, collection_prefix: str = DEFAULT_PREFIX) -> Any:
    """The hub's read-only reader of another Qdrant backend's points, under QAR's collection prefix and seed scope."""
    return hub_vectors.ReadOnlyVectorReader(client, collection_prefix=collection_prefix or DEFAULT_PREFIX, seed_scope=CARD_SEED_SCOPE)


def default_reader_factory(location: str, collection_prefix: str) -> Optional[Any]:
    """A read-only reader for a server URL (constructing a client does not connect)."""
    return hub_vectors.default_reader_factory(location, collection_prefix, CARD_SEED_SCOPE)


def remote_mount_readers(factory: Optional[ReaderFactory] = None) -> Any:
    """The hub's cache of one reader per (location, prefix), with QAR's seed scope."""
    return hub_vectors.RemoteMountReaders(factory, seed_scope=CARD_SEED_SCOPE)
