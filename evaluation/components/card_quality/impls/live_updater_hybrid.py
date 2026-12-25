"""LIVE ARM: the original standalone-script flow behind the component interface. (1) The real async card
updater (``CardUpdater.update``, a model call per learned task) writes cards into a Qdrant
card repository; (2) the store is the production backend recipe: a keyword ``FileContextStore`` over that
repository fused with a query-only Voyage vector arm (``HybridContextAssembler``, vector floor 0.45), both
resolving ``collection`` references through the stub resolver; (3) each query is assembled and the view returned.

Needs a model backend (``QAR_MODEL_BACKEND``), ``qdrant_client`` and a Voyage key (``VOYAGE_API_KEY``). It was moved
here from the script without a live run (no model on the host that did the move), so treat its first run as a
shake-down. It cannot run, and so cannot be recorded, offline (waivers.csv S10 persist-cards live arm)."""
import os
import tempfile
from pathlib import Path

import offline_services
from card_quality.impls.seeded_keyword_store import StubCollectionResolver


def build(meter):
    if not os.environ.get("VOYAGE_API_KEY"):
        raise SystemExit("live_updater_hybrid needs VOYAGE_API_KEY (and a model backend); use --impl seeded_keyword_store offline")
    from qdrant_client import QdrantClient
    from quest_ai_runner.consciousness.request_intake.task_edge import card_updater
    from quest_ai_runner.intelligence.subconscious.context_retriever.card_update import Learning
    from quest_ai_runner.body.internal_context.card_store.qdrant_card_repository import QdrantCardRepository, QdrantCardVectorStore
    from quest_ai_runner.intelligence.subconscious.context_retriever.hybrid_context_assembler import HybridContextAssembler
    from quest_ai_runner.intelligence.subconscious.context_retriever.vector_context_assembler import VectorContextAssembler
    from quest_ai_runner.body.internal_context.card_store.file_context_store import FileContextStore
    from quest_ai_runner.body.internal_context.card_store.qdrant_vector_store import make_voyage_embedder

    state = {}

    def seed(world):
        services = offline_services.build_offline_services(meter)
        resolver = StubCollectionResolver()
        client = QdrantClient(path=tempfile.mkdtemp(prefix="qar_card_qdrant_"))
        scope = {"user_id": "evaluser"}
        repo = QdrantCardRepository(client=client, collection="cards", embedder=make_voyage_embedder(input_type="document"),
                                    vector_size=1024, scope=scope)
        keyword = FileContextStore(tempfile.mkdtemp(prefix="qar_card_quality_"), auto_bootstrap=False,
                                   confidence_threshold=0.0, provider=services.provider,
                                   reference_resolvers={"collection": resolver}, card_repository=repo)
        vstore = QdrantCardVectorStore(client=client, collection="cards",
                                       query_embedder=make_voyage_embedder(input_type="query"), scope=scope)
        vec = VectorContextAssembler(vstore, provider=services.provider, seed_source=None,
                                     reference_resolvers={"collection": resolver}, confidence_min_score=0.45)
        store = HybridContextAssembler(keyword=keyword, vector=vec)
        services.context_assembler = store
        for item in world["learn"]:
            card_updater(services).update(Learning(item["request"], item["executed"], item["future_context"], {"user_id": "evaluser"}))
        return store

    def select(query, world):
        if "store" not in state:
            state["store"] = seed(world)
        assembled = state["store"].assemble(query)
        return {"view": assembled.context_view or "",
                "titles": [c.get("title") or c.get("id") for c in (assembled.card_metadata or [])]}
    return select
