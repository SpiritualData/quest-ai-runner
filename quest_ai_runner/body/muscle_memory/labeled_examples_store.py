"""Muscle Memory, QAR's labeled-examples arm: Quest's declared operations recalled by the nearest labeled example in meaning, searched in the vector store
Quest hosts.

Role: the hub's ``LabeledExamples`` ranks a consumer's declared operations by the nearest labeled example (``hubofhubs.api.examples_of`` names them, one per
``when`` and per ``examples`` entry); this arm supplies the ``search`` the hub asks for, backed by QAR's existing Qdrant connection and embedder factory
(``qdrant_card_repository``'s client connect, ``qdrant_embedders``' Voyage/OpenAI/fastembed callables), the same ones the card store's vector arm uses, with
one dedicated collection (``QAR_LABELED_EXAMPLES_COLLECTION``, default ``practiced_operation_examples``). Env: ``QAR_QDRANT_URL`` / ``QAR_QDRANT_API_KEY``
(falling back to ``QAR_VECTOR_QDRANT_URL`` / ``QAR_VECTOR_QDRANT_API_KEY``, the card store's own names) and ``QAR_EMBEDDER_BACKEND`` select the connection and
the embedder; an embedded local Qdrant under ``<cards_dir>/labeled-examples-qdrant`` is used when no url is set. ``QAR_MUSCLE_MEMORY=0`` turns Muscle Memory
off; which arm offers operations in a turn is the config field ``practiced_operations_recall`` (``wording``, the default, or ``labeled_examples``).

Nearness alone cannot tell a supported request from an unsupported one (with Quest's real embedder an unrelated request scores about as close as a loose
paraphrase), so this arm accepts an optional ``confirm`` (the hub's ``confirm_by_model``, or any ``confirm(request, candidates) -> name``), passed straight
through to the hub's ``LabeledExamples``: with it, ``recall`` returns only the one candidate the confirmation names, or nothing. ``standard_operations.py``
is what decides when this arm is consulted at all, and never offers its nearness-only ranking unconfirmed.

The store is unreachable, or empty, as often as it is reachable: a construction or search failure recalls nothing and the planner plans as before, never an
error. The declaration is synced into the collection idempotently (a point id derived from the operation and its example text), only when the declaration's
own set of examples has changed since this process last synced it, and a point whose example is no longer declared is removed.
"""
from __future__ import annotations

import hashlib
import logging
import os
import threading
from typing import Any, Callable, Dict, Iterable, List, Mapping, Optional, Sequence, Tuple

from esoi import implementation
from hubofhubs.api import LabeledExamples, available_operations, examples_of

log = logging.getLogger("quest_ai_runner.muscle_memory")

#: The collection Quest's labeled examples live in, unless ``QAR_LABELED_EXAMPLES_COLLECTION`` names another.
DEFAULT_COLLECTION = "practiced_operation_examples"
#: How many hits ``search`` asks the store for per request, before the hub's arm narrows to its limit.
SEARCH_K = 20

_sync_lock = threading.Lock()
_synced_digest: Dict[str, str] = {}     # collection -> the digest of the example set last synced into it


def collection_name() -> str:
    return (os.getenv("QAR_LABELED_EXAMPLES_COLLECTION") or "").strip() or DEFAULT_COLLECTION


def point_id_for(operation: str, example: str) -> int:
    """A deterministic unsigned-int point id from ``(operation, example)``, so re-syncing the same example overwrites its own point (idempotent upsert)."""
    digest = hashlib.sha256(f"{operation}\x00{example}".encode("utf-8", errors="replace")).hexdigest()
    return int(digest[:15], 16)   # 60 hex chars would overflow; the leading 15 matches QAR's own card-store scheme


def client_from_env(cards_dir: Optional[str] = None) -> Optional[Any]:
    """QAR's existing Qdrant connection: a remote server (``QAR_QDRANT_URL`` / ``QAR_QDRANT_API_KEY``, falling back to the card store's own
    ``QAR_VECTOR_QDRANT_URL`` / ``QAR_VECTOR_QDRANT_API_KEY``) or an embedded local Qdrant when no url is set. Reuses the card store's own connect helper
    (no second client). None on any failure (``qdrant-client`` not installed, a bad url)."""
    try:
        from quest_ai_runner.body.internal_context.card_store.qdrant_card_repository import _connect
        url = (os.getenv("QAR_QDRANT_URL") or os.getenv("QAR_VECTOR_QDRANT_URL") or "").strip() or None
        api_key = (os.getenv("QAR_QDRANT_API_KEY") or os.getenv("QAR_VECTOR_QDRANT_API_KEY") or "").strip() or None
        path = None if url else os.path.join(cards_dir or ".quest-context", "labeled-examples-qdrant")
        return _connect(url=url, api_key=api_key, path=path)
    except Exception:  # noqa: BLE001 -- the store is a supporting step, never an error the caller must handle
        log.debug("labeled examples: no qdrant client available", exc_info=True)
        return None


def embedders_from_env() -> Tuple[Optional[Callable[[List[str]], List[List[float]]]], Optional[Callable[[List[str]], List[List[float]]]], int]:
    """``(doc_embedder, query_embedder, vector_size)`` for ``QAR_EMBEDDER_BACKEND``, reusing QAR's own embedder factory (the same one the card store's
    vector arm resolves from the same env). ``(None, None, 0)`` on any failure so the caller degrades to recalling nothing."""
    try:
        from quest_ai_runner.body.configuration.config_context_index import _qar_embedders
        backend = (os.getenv("QAR_EMBEDDER_BACKEND") or "").strip().lower()
        return _qar_embedders(backend)
    except Exception:  # noqa: BLE001
        log.debug("labeled examples: no embedder available", exc_info=True)
        return None, None, 0


def ensure_collection(client: Any, collection: str, vector_size: int) -> bool:
    try:
        from qdrant_client.models import Distance, VectorParams
        if not client.collection_exists(collection_name=collection):
            client.create_collection(collection_name=collection, vectors_config=VectorParams(size=vector_size, distance=Distance.COSINE))
        return True
    except Exception:  # noqa: BLE001
        log.debug("labeled examples: collection setup failed", exc_info=True)
        return False


def examples_digest(operations: Sequence[Mapping[str, Any]]) -> str:
    items = sorted((item["operation"], item["example"]) for item in examples_of(operations))
    return hashlib.sha256(repr(items).encode("utf-8")).hexdigest()


def sync_examples(client: Any, collection: str, operations: Sequence[Mapping[str, Any]], embed: Callable[[List[str]], List[List[float]]],
                   vector_size: int) -> None:
    """Upserts one point per declared example, idempotently (unchanged examples keep their point, nothing is re-embedded for them), and removes a point
    whose example is no longer declared. Never raises."""
    try:
        from qdrant_client.models import PointStruct
        if not ensure_collection(client, collection, vector_size):
            return
        wanted = {point_id_for(item["operation"], item["example"]): item for item in examples_of(operations)}
        existing_ids: set = set()
        offset = None
        while True:
            points, offset = client.scroll(collection_name=collection, limit=256, offset=offset, with_payload=False, with_vectors=False)
            existing_ids.update(point.id for point in points)
            if offset is None:
                break
        stale = existing_ids - set(wanted)
        if stale:
            client.delete(collection_name=collection, points_selector=list(stale))
        missing = [pid for pid in wanted if pid not in existing_ids]
        if missing:
            texts = [wanted[pid]["example"] for pid in missing]
            vectors = embed(texts)
            if vectors and len(vectors) == len(missing):
                written = [PointStruct(id=pid, vector=vector, payload={"operation": wanted[pid]["operation"], "example": wanted[pid]["example"]})
                           for pid, vector in zip(missing, vectors)]
                client.upsert(collection_name=collection, points=written)
    except Exception:  # noqa: BLE001 -- a sync failure leaves search over whatever was already indexed, never an error
        log.debug("labeled examples: sync failed", exc_info=True)


def sync_once(client: Any, collection: str, operations: Sequence[Mapping[str, Any]], embed: Callable[[List[str]], List[List[float]]], vector_size: int) -> None:
    """Syncs ``operations`` into ``collection`` only when the declaration's own set of examples has changed since this process last synced it there."""
    digest = examples_digest(operations)
    with _sync_lock:
        if _synced_digest.get(collection) == digest:
            return
        sync_examples(client, collection, operations, embed, vector_size)
        _synced_digest[collection] = digest


def search_store(client: Any, collection: str, query_embed: Callable[[List[str]], List[List[float]]], request: str, k: int) -> List[Dict[str, Any]]:
    """Nearest labeled examples for ``request``, each ``{"operation", "example", "score"}`` (``score`` 0..1, higher is closer). ``[]`` on any failure."""
    try:
        vectors = query_embed([request])
        if not vectors:
            return []
        response = client.query_points(collection_name=collection, query=vectors[0], limit=max(k, 0), with_payload=True)
        hits: List[Dict[str, Any]] = []
        for point in response.points:
            payload = point.payload or {}
            cosine = float(point.score)
            hits.append({"operation": str(payload.get("operation") or ""), "example": str(payload.get("example") or ""),
                         "score": max(0.0, min(1.0, (cosine + 1.0) / 2.0))})
        return hits
    except Exception:  # noqa: BLE001 -- a supporting step: the planner plans as before when the store cannot be searched
        log.debug("labeled examples: search failed", exc_info=True)
        return []


def build_search(collection: Optional[str] = None, cards_dir: Optional[str] = None) -> Callable[[str, int], Sequence[Mapping[str, Any]]]:
    """The ``search(request, k)`` the hub's ``LabeledExamples`` calls: connects once (``client_from_env``, ``embedders_from_env``), syncs the live
    declaration in on first use and whenever it changes, then searches. Returns ``[]`` for every call when the store or the embedder is not available,
    so the hub's arm recalls nothing and the turn is unaffected."""
    name = collection or collection_name()

    def search(request: str, k: int) -> Sequence[Mapping[str, Any]]:
        client = client_from_env(cards_dir)
        doc_embed, query_embed, vector_size = embedders_from_env()
        if client is None or doc_embed is None or query_embed is None:
            return []
        from quest_ai_runner.body.muscle_memory.standard_operations import STANDARD_OPERATIONS
        sync_once(client, name, STANDARD_OPERATIONS, doc_embed, vector_size)
        return search_store(client, name, query_embed, request, k)

    return search


@implementation("muscle-memory", "quest_labeled_examples")
class QuestLabeledExamples(LabeledExamples):
    """The hub's labeled-examples arm over Quest's declared operations, with the examples kept and searched in the vector store Quest hosts."""
    REQUIRES = ()

    def __init__(self, operations: Optional[Sequence[Mapping[str, Any]]] = None, tool_names: Optional[Iterable[str]] = None,
                 collection: Optional[str] = None, search: Optional[Callable[[str, int], Sequence[Mapping[str, Any]]]] = None,
                 confirm: Optional[Callable[[str, Sequence[Mapping[str, Any]]], str]] = None):
        from quest_ai_runner.body.muscle_memory.standard_operations import STANDARD_OPERATIONS
        declared = STANDARD_OPERATIONS if operations is None else operations
        super().__init__(available_operations(declared, tool_names), search=search if search is not None else build_search(collection), confirm=confirm)
