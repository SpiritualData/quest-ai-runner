"""Muscle Memory, QAR's labeled-examples arm: Quest's declared operations recalled by the nearest labeled example in meaning, searched in the vector store
Quest hosts.

Role: the hub's ``LabeledExamples`` ranks a consumer's declared operations by the nearest labeled example (``hubofhubs.api.examples_of`` names them, one per
``when`` and per ``examples`` entry); this arm supplies the ``search`` the hub asks for, backed by QAR's existing Qdrant connection and embedder factory
(``qdrant_card_repository``'s client connect, ``qdrant_embedders``' Voyage/OpenAI/fastembed callables), the same ones the card store's vector arm uses, with
one dedicated collection (``QAR_LABELED_EXAMPLES_COLLECTION``, default ``practiced_operation_examples``). Env: ``QAR_QDRANT_URL`` / ``QAR_QDRANT_API_KEY``
(falling back to ``QAR_VECTOR_QDRANT_URL`` / ``QAR_VECTOR_QDRANT_API_KEY``, the card store's own names, then to the host's plain ``QDRANT_URL`` /
``QDRANT_API_KEY``) and ``QAR_EMBEDDER_BACKEND`` select the connection and the embedder; an embedded local Qdrant under
``<cards_dir>/labeled-examples-qdrant`` is used when no url is set.

A request and a labeled example are the same kind of text (both are what a person types), so both are embedded the same way, with the embedder's query
role: an embedder that has separate document and query roles (Voyage) separates supported from unsupported requests worse when the examples are embedded
as documents (measured on Quest's cases, 2026-12-14). Each embedder gets its own collection (the collection name carries the embedder and its size), so a
change of embedder never mixes vectors of two kinds. The connection and the embedder are built once per process. ``QAR_MUSCLE_MEMORY=0`` turns Muscle Memory
off; which arm offers operations in a turn is the config field ``practiced_operations_recall`` (``wording``, the default, or ``labeled_examples``).

Nearness alone cannot tell a supported request from an unsupported one (with Quest's real embedder an unrelated request scores about as close as a loose
paraphrase), so this arm accepts an optional ``confirm`` (the hub's ``confirm_by_model``, or any ``confirm(request, candidates) -> name``), passed straight
through to the hub's ``LabeledExamples``: with it, ``recall`` returns only the one candidate the confirmation names, or nothing. ``standard_operations.py``
is what decides when this arm is consulted at all, and never offers its nearness-only ranking unconfirmed.

A construction or search failure recalls nothing and the planner plans as before, never an error; it is logged once as a warning and
``store_state()`` reports it, so a deployment that believes it searches by meaning and does not can be seen. The declaration is synced into the collection idempotently (a point id derived from the operation and its example text), only when the declaration's
own set of examples has changed since this process last synced it, and a point whose example is no longer declared is removed.
"""
from __future__ import annotations

import hashlib
import logging
import os
import threading
from typing import Any, Callable, Dict, Iterable, List, Mapping, Optional, Sequence, Tuple

from esoi import implementation
from hubofhubs.api import LabeledExamples, NearestExample, available_operations, examples_of

log = logging.getLogger("quest_ai_runner.muscle_memory")

#: The collection Quest's labeled examples live in, unless ``QAR_LABELED_EXAMPLES_COLLECTION`` names another. The embedder's id and size are appended.
DEFAULT_COLLECTION = "practiced_operation_examples"
#: How many hits ``search`` asks the store for per request, before the hub's arm narrows to its limit.
SEARCH_K = 20
#: A point's ``source``: declared by the product (kept in step with the declaration), learned from use (kept until removed on purpose), or private to one
#: deployment (kept in step with that deployment's own record by ``sync_private_examples``, never with the declaration).
DECLARED, LEARNED, PRIVATE = "declared", "use", "private"

state_lock = threading.Lock()
synced_digest: Dict[str, str] = {}      # collection -> the digest of the example set last synced into it
connections: Dict[str, Any] = {}        # url or path -> the client built for it, once per process
embedders: Dict[str, Tuple[Any, int, str]] = {}   # backend -> (embed, vector_size, embedder id), once per process
state: Dict[str, Any] = {"searched": 0, "answered": 0, "problem": ""}


def store_state() -> Dict[str, Any]:
    """What this process has seen of the store: searches made, searches the store answered, and the last problem (``""`` when none). A check reads it to
    prove that requests are matched by meaning in a deployment, since every failure here is otherwise silent by design."""
    with state_lock:
        return dict(state)


def problem(text: str) -> None:
    """Records a store problem and logs it as a warning the first time it is seen."""
    with state_lock:
        first = state["problem"] != text
        state["problem"] = text
    if first:
        log.warning("labeled examples are not searched by meaning: %s", text)


def collection_name() -> str:
    return (os.getenv("QAR_LABELED_EXAMPLES_COLLECTION") or "").strip() or DEFAULT_COLLECTION


def collection_for(base: str, embedder_id: str, vector_size: int) -> str:
    """The collection one embedder's vectors live in: ``base`` with the embedder and its size, so two embedders never share a collection."""
    slug = "".join(ch if ch.isalnum() else "_" for ch in embedder_id.lower()).strip("_")
    return f"{base}_{slug}_{vector_size}" if slug else f"{base}_{vector_size}"


def point_id_for(operation: str, example: str) -> int:
    """A deterministic unsigned-int point id from ``(operation, example)``, so re-syncing the same example overwrites its own point (idempotent upsert)."""
    digest = hashlib.sha256(f"{operation}\x00{example}".encode("utf-8", errors="replace")).hexdigest()
    return int(digest[:15], 16)   # 60 hex chars would overflow; the leading 15 matches QAR's own store-and-find-cards scheme


def client_from_env(cards_dir: Optional[str] = None) -> Optional[Any]:
    """QAR's existing Qdrant connection, built once per process: a remote server (``QAR_QDRANT_URL`` / ``QAR_QDRANT_API_KEY``, falling back to the card
    store's own ``QAR_VECTOR_QDRANT_URL`` / ``QAR_VECTOR_QDRANT_API_KEY``, then to the host's ``QDRANT_URL`` / ``QDRANT_API_KEY``) or an embedded local
    Qdrant when no url is set. Reuses the card store's own connect helper. None on any failure (``qdrant-client`` not installed, a bad url)."""
    url = (os.getenv("QAR_QDRANT_URL") or os.getenv("QAR_VECTOR_QDRANT_URL") or os.getenv("QDRANT_URL") or "").strip() or None
    api_key = (os.getenv("QAR_QDRANT_API_KEY") or os.getenv("QAR_VECTOR_QDRANT_API_KEY") or os.getenv("QDRANT_API_KEY") or "").strip() or None
    path = None if url else os.path.join(cards_dir or ".quest-context", "labeled-examples-qdrant")
    key = url or path or ""
    with state_lock:
        if key in connections:
            return connections[key]
    try:
        from quest_ai_runner.body.internal_context.card_store.qdrant_card_repository import _connect
        client = _connect(url=url, api_key=api_key, path=path)
    except Exception as exc:  # noqa: BLE001 -- the store is a supporting step, never an error the caller must handle
        problem(f"no vector store connection ({type(exc).__name__})")
        return None
    with state_lock:
        return connections.setdefault(key, client)


#: The most texts one embedding request carries: the services refuse a request of a thousand or more, and a declaration with grown examples has thousands.
EMBED_BATCH = 128


#: Examples embedded and written per request when syncing a store.
WRITE_BATCH = 128


def in_batches(embed: Callable[[List[str]], List[List[float]]]) -> Callable[[List[str]], List[List[float]]]:
    """``embed`` called at most ``EMBED_BATCH`` texts at a time, the vectors joined in order (a sync of the whole declaration is one call of thousands of texts)."""
    def batched(texts: List[str]) -> List[List[float]]:
        texts = list(texts)
        if len(texts) <= EMBED_BATCH:
            return embed(texts)
        out: List[List[float]] = []
        for start in range(0, len(texts), EMBED_BATCH):
            out.extend(embed(texts[start:start + EMBED_BATCH]))
        return out
    return batched


def embedder_from_env() -> Tuple[Optional[Callable[[List[str]], List[List[float]]]], int, str]:
    """``(embed, vector_size, embedder id)`` for ``QAR_EMBEDDER_BACKEND``, built once per process from QAR's own embedder factory (the one the card
    store's vector arm resolves from the same env). One callable embeds both the labeled examples and the request: the embedder's query role, since both
    are a person's request. ``(None, 0, "")`` on any failure so the caller recalls nothing."""
    backend = (os.getenv("QAR_EMBEDDER_BACKEND") or "").strip().lower()
    with state_lock:
        if backend in embedders:
            return embedders[backend]
    try:
        from quest_ai_runner.body.configuration.config_context_index import _qar_embedders
        from quest_ai_runner.body.internal_context.card_store.qdrant_embedders import embedder_id_from_env
        _documents, as_request, vector_size = _qar_embedders(backend)
        built = (in_batches(as_request), vector_size, str(embedder_id_from_env() or backend or "local")) if as_request is not None else (None, 0, "")
    except Exception as exc:  # noqa: BLE001
        built = (None, 0, "")
        problem(f"no embedder ({type(exc).__name__})")
    if built[0] is None:
        problem(f"no embedder for QAR_EMBEDDER_BACKEND={backend or 'unset'}")
        return built
    with state_lock:
        return embedders.setdefault(backend, built)


def ensure_collection(client: Any, collection: str, vector_size: int) -> bool:
    try:
        from qdrant_client.models import Distance, VectorParams
        if not client.collection_exists(collection_name=collection):
            client.create_collection(collection_name=collection, vectors_config=VectorParams(size=vector_size, distance=Distance.COSINE))
        return True
    except Exception as exc:  # noqa: BLE001
        problem(f"collection {collection} could not be prepared ({type(exc).__name__})")
        return False


def examples_digest(operations: Sequence[Mapping[str, Any]]) -> str:
    items = sorted((item["operation"], item["example"]) for item in examples_of(operations))
    return hashlib.sha256(repr(items).encode("utf-8")).hexdigest()


class SyncOutcome:
    """What ``sync_examples`` did: truthy when the store was brought in step, with the counts. ``added`` points were embedded and written, ``removed``
    declared points were taken away, ``held`` points learned from use were left alone. ``reason`` says why a failed sync failed."""

    def __init__(self, ok: bool, added: int = 0, removed: int = 0, held: int = 0, reason: str = ""):
        self.ok, self.added, self.removed, self.held, self.reason = ok, added, removed, held, reason

    def __bool__(self) -> bool:
        return self.ok


def failed_outcome() -> SyncOutcome:
    return SyncOutcome(False, reason=store_state()["problem"] or "the labeled examples could not be synced")


def sync_examples(client: Any, collection: str, operations: Sequence[Mapping[str, Any]], embed: Callable[[List[str]], List[List[float]]],
                   vector_size: int) -> SyncOutcome:
    """Upserts one point per declared example, idempotently (unchanged examples keep their point, nothing is re-embedded for them), and removes a
    declared point whose example is no longer declared. Points learned from use are left alone. Never raises; the result is falsy when the store was not
    brought in step (``reason`` says why) and carries the counts of what was added, removed and held."""
    try:
        from qdrant_client.models import PointStruct
        if not ensure_collection(client, collection, vector_size):
            return failed_outcome()
        wanted = {point_id_for(item["operation"], item["example"]): item for item in examples_of(operations)}
        existing: Dict[Any, str] = {}
        offset = None
        while True:
            points, offset = client.scroll(collection_name=collection, limit=256, offset=offset, with_payload=["source"], with_vectors=False)
            existing.update({point.id: str((point.payload or {}).get("source") or DECLARED) for point in points})
            if offset is None:
                break
        stale = [pid for pid, source in existing.items() if source == DECLARED and pid not in wanted]
        if stale:
            client.delete(collection_name=collection, points_selector=stale)
        missing = [pid for pid in wanted if pid not in existing]
        for start in range(0, len(missing), WRITE_BATCH):   # one embedding call and one write per batch: a large set never times out in one request,
            part = missing[start:start + WRITE_BATCH]          # and what was written stays written when a later batch fails (the next sync adds the rest)
            vectors = embed([wanted[pid]["example"] for pid in part])
            if not vectors or len(vectors) != len(part):
                problem("the embedder returned no vectors for the labeled examples")
                return failed_outcome()
            written = [PointStruct(id=pid, vector=list(vector), payload={"operation": wanted[pid]["operation"], "example": wanted[pid]["example"],
                                                                           "source": DECLARED})
                       for pid, vector in zip(part, vectors)]
            client.upsert(collection_name=collection, points=written)
        return SyncOutcome(True, added=len(missing), removed=len(stale), held=sum(1 for source in existing.values() if source != DECLARED))
    except Exception as exc:  # noqa: BLE001 -- a sync failure leaves search over whatever was already indexed, never an error
        problem(f"labeled examples could not be synced ({type(exc).__name__}: {str(exc)[:160]})")
        return failed_outcome()


def sync_once(client: Any, collection: str, operations: Sequence[Mapping[str, Any]], embed: Callable[[List[str]], List[List[float]]], vector_size: int) -> None:
    """Syncs ``operations`` into ``collection`` only when the declaration's own set of examples has changed since this process last synced it there. A
    failed sync is tried again on the next search."""
    digest = examples_digest(operations)
    with state_lock:
        if synced_digest.get(collection) == digest:
            return
    if sync_examples(client, collection, operations, embed, vector_size):
        with state_lock:
            synced_digest[collection] = digest


def search_store(client: Any, collection: str, embed: Callable[[List[str]], List[List[float]]], request: str, k: int) -> List[Dict[str, Any]]:
    """Nearest labeled examples for ``request``, each ``{"operation", "example", "score"}`` (``score`` is the cosine similarity, held to 0..1, higher is
    closer). ``[]`` on any failure."""
    with state_lock:
        state["searched"] += 1
    try:
        vectors = embed([request])
        if not vectors:
            problem("the embedder returned no vector for the request")
            return []
        response = client.query_points(collection_name=collection, query=list(vectors[0]), limit=max(k, 0), with_payload=True)
        hits: List[Dict[str, Any]] = []
        for point in response.points:
            payload = point.payload or {}
            hits.append({"operation": str(payload.get("operation") or ""), "example": str(payload.get("example") or ""),
                         "score": max(0.0, min(1.0, float(point.score)))})
        with state_lock:
            state["answered"] += 1
            state["problem"] = ""
        return hits
    except Exception as exc:  # noqa: BLE001 -- a supporting step: the planner plans as before when the store cannot be searched
        problem(f"search failed ({type(exc).__name__})")
        return []


def add_example(operation: str, example: str, collection: Optional[str] = None, cards_dir: Optional[str] = None, source: str = LEARNED) -> bool:
    """Learning from use: one more labeled example for ``operation`` (a request a person made that the operation served rightly), kept beside the
    declared ones and found by the next search. The caller decides what is worth learning and never passes private text it may not keep. False when
    the store is not available. ``source`` marks the point (``LEARNED`` by default; a deployment's own private examples pass ``PRIVATE``)."""
    operation, example = str(operation or "").strip(), " ".join(str(example or "").split())
    client = client_from_env(cards_dir)
    embed, vector_size, embedder_id = embedder_from_env()
    if not operation or not example or client is None or embed is None:
        return False
    name = collection_for(collection or collection_name(), embedder_id, vector_size)
    try:
        from qdrant_client.models import PointStruct
        if not ensure_collection(client, name, vector_size):
            return False
        vectors = embed([example])
        client.upsert(collection_name=name, points=[PointStruct(id=point_id_for(operation, example), vector=list(vectors[0]),
                                                                 payload={"operation": operation, "example": example, "source": source})])
        return True
    except Exception as exc:  # noqa: BLE001
        problem(f"a learned example could not be kept ({type(exc).__name__})")
        return False


def remove_example(operation: str, example: str, collection: Optional[str] = None, cards_dir: Optional[str] = None) -> bool:
    """Unlearning: take away the example ``add_example`` kept for ``operation`` (a request a person then corrected or undid). Only a point learned from use is
    removed, never a declared one. False when the store is not available or nothing learned was there."""
    operation, example = str(operation or "").strip(), " ".join(str(example or "").split())
    client = client_from_env(cards_dir)
    embed, vector_size, embedder_id = embedder_from_env()
    if not operation or not example or client is None or embed is None:
        return False
    name = collection_for(collection or collection_name(), embedder_id, vector_size)
    point = point_id_for(operation, example)
    try:
        found = client.retrieve(collection_name=name, ids=[point], with_payload=["source"], with_vectors=False)
        if not found or str((found[0].payload or {}).get("source") or DECLARED) != LEARNED:
            return False
        client.delete(collection_name=name, points_selector=[point])
        return True
    except Exception as exc:  # noqa: BLE001
        problem(f"a learned example could not be removed ({type(exc).__name__})")
        return False


def sync_private_examples(examples: Sequence[Mapping[str, str]]) -> Dict[str, Any]:
    """Brings the points marked ``PRIVATE`` in step with ``examples`` (each ``{"operation", "example"}``, a deployment's own record): missing ones are
    embedded and added, ones no longer in the record are removed. Declared points and points learned from use are never touched, and the declared sync
    leaves these alone. Returns ``{"ok", "added", "removed", "kept", "reason"}``. Never raises."""
    result: Dict[str, Any] = {"ok": False, "added": 0, "removed": 0, "kept": 0, "reason": ""}
    try:
        client = client_from_env()
        embed, vector_size, embedder_id = embedder_from_env()
        if client is None or embed is None:
            result["reason"] = store_state()["problem"] or "no Qdrant connection or embedder"
            return result
        from qdrant_client.models import PointStruct
        name = collection_for(collection_name(), embedder_id, vector_size)
        if not ensure_collection(client, name, vector_size):
            result["reason"] = store_state()["problem"] or "the collection could not be prepared"
            return result
        wanted = {point_id_for(str(e.get("operation") or "").strip(), " ".join(str(e.get("example") or "").split())): (str(e.get("operation") or "").strip(), " ".join(str(e.get("example") or "").split()))
                  for e in examples if str(e.get("operation") or "").strip() and str(e.get("example") or "").strip()}
        present: Dict[Any, str] = {}
        offset = None
        while True:
            points, offset = client.scroll(collection_name=name, limit=256, offset=offset, with_payload=["source"], with_vectors=False)
            present.update({point.id: str((point.payload or {}).get("source") or DECLARED) for point in points})
            if offset is None:
                break
        private = {pid for pid, source in present.items() if source == PRIVATE}
        stale = [pid for pid in private if pid not in wanted]
        if stale:
            client.delete(collection_name=name, points_selector=stale)
        missing = [pid for pid in wanted if pid not in present]
        for start in range(0, len(missing), WRITE_BATCH):
            part = missing[start:start + WRITE_BATCH]
            vectors = embed([wanted[pid][1] for pid in part])
            if not vectors or len(vectors) != len(part):
                result["reason"] = "the embedder returned no vectors for the private examples"
                return result
            client.upsert(collection_name=name, points=[PointStruct(id=pid, vector=list(vector), payload={"operation": wanted[pid][0], "example": wanted[pid][1], "source": PRIVATE})
                                                         for pid, vector in zip(part, vectors)])
        result.update(ok=True, added=len(missing), removed=len(stale), kept=len(private) - len(stale))
        return result
    except Exception as exc:  # noqa: BLE001 -- reported to the host, never raised
        result["reason"] = f"{type(exc).__name__}: {str(exc)[:160]}"
        return result


def declared_examples_digest() -> str:
    """A hash of everything that decides what the store should hold: the declared examples (Quest's standard operations, grown examples included), the
    embedder that turns them into vectors and its size, and the collection base name. A change of any of them changes the digest, so a host that keeps
    the store in step on a schedule resyncs exactly then. No network: the embedder is only named, never called."""
    from quest_ai_runner.body.muscle_memory.standard_operations import standard_operations
    _embed, vector_size, embedder_id = embedder_from_env()
    backend = (os.getenv("QAR_EMBEDDER_BACKEND") or "").strip().lower()
    parts = [examples_digest(standard_operations()), embedder_id or f"none:{backend}", str(vector_size), collection_name()]
    return hashlib.sha256("\x00".join(parts).encode("utf-8")).hexdigest()


def sync_declared_examples() -> Dict[str, Any]:
    """Brings the vector store in step with the declared examples now, for a host that runs it on deploy. Returns ``{"ok", "added", "removed", "held",
    "collection", "reason"}``; unlike the search path's sync it says plainly why it could not (no Qdrant connection, no embedder or key, a store error).
    ``held`` counts points learned from use, which are never touched. Never raises."""
    result: Dict[str, Any] = {"ok": False, "added": 0, "removed": 0, "held": 0, "collection": "", "reason": ""}
    try:
        client = client_from_env()
        if client is None:
            result["reason"] = store_state()["problem"] or "no Qdrant connection"
            return result
        embed, vector_size, embedder_id = embedder_from_env()
        if embed is None:
            result["reason"] = store_state()["problem"] or "no embedder (check QAR_EMBEDDER_BACKEND and its key)"
            return result
        from quest_ai_runner.body.muscle_memory.standard_operations import standard_operations
        declared = standard_operations()
        if not examples_of(declared):       # an import fault or an empty declaration must never wipe a deployment's declared examples
            result["reason"] = "no examples declared"
            return result
        name = collection_for(collection_name(), embedder_id, vector_size)
        result["collection"] = name
        outcome = sync_examples(client, name, declared, embed, vector_size)
        result.update(ok=bool(outcome), added=outcome.added, removed=outcome.removed, held=outcome.held, reason=outcome.reason)
        if outcome:
            with state_lock:
                synced_digest[name] = examples_digest(declared)
        return result
    except Exception as exc:  # noqa: BLE001 -- reported to the host, never raised
        result["reason"] = f"{type(exc).__name__}: {str(exc)[:160]}"
        return result


def build_search(collection: Optional[str] = None, cards_dir: Optional[str] = None,
                 operations: Optional[Sequence[Mapping[str, Any]]] = None) -> Callable[[str, int], Sequence[Mapping[str, Any]]]:
    """The ``search(request, k)`` the hub's ``LabeledExamples`` calls: connects once per process, brings the store in step with ``operations`` (the same
    declaration recall is run over; QAR's standard one when None) on first use and whenever it changes, then searches. Returns ``[]`` for every call when
    the store or the embedder is not available, so the hub's arm recalls nothing and the turn is unaffected."""
    base = collection or collection_name()

    def search(request: str, k: int) -> Sequence[Mapping[str, Any]]:
        client = client_from_env(cards_dir)
        embed, vector_size, embedder_id = embedder_from_env()
        if client is None or embed is None:
            return []
        declared = operations
        if declared is None:
            from quest_ai_runner.body.muscle_memory.standard_operations import standard_operations
            declared = standard_operations()
        name = collection_for(base, embedder_id, vector_size)
        sync_once(client, name, declared, embed, vector_size)
        return search_store(client, name, embed, request, max(k, SEARCH_K))

    return search


# Which Example Matching arm ranks Quest's operations: the nearest single example, not the hub's default (the vote of the nearest three). Measured on
# 2026-12-14: on the hub's small catalogs the vote won, but on Quest's 62 entries the nearest example put the right entry among the top 5 in 230 of 269
# requests against 221 of 269 for the vote.
RANKING = NearestExample


@implementation("answer-requests-with-practiced-operations", "quest_labeled_examples")
class QuestLabeledExamples(LabeledExamples):
    """The hub's labeled-examples arm over Quest's declared operations, with the examples kept and searched in the vector store Quest hosts."""
    REQUIRES = ()

    def __init__(self, operations: Optional[Sequence[Mapping[str, Any]]] = None, tool_names: Optional[Iterable[str]] = None,
                 collection: Optional[str] = None, search: Optional[Callable[[str, int], Sequence[Mapping[str, Any]]]] = None,
                 confirm: Optional[Callable[[str, Sequence[Mapping[str, Any]]], str]] = None):
        from quest_ai_runner.body.muscle_memory.standard_operations import standard_operations
        declared = standard_operations() if operations is None else operations
        super().__init__(available_operations(declared, tool_names), search=search if search is not None else build_search(collection, operations=declared), confirm=confirm,
                         ranking=RANKING)
