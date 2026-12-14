"""The wording arm first (free); only when it recalls nothing, the labeled-examples arm over Quest's REAL embedder, confirmed by one real
fast-tier model call (the claude Code subscription, through the repo's own provider path, ``live_arm.build``). LIVE ARM: needs Quest's real
embedder credentials in the process environment (``QAR_EMBEDDER_BACKEND=voyage``, ``VOYAGE_API_KEY``, ``VOYAGE_MODEL``) and the claude CLI
logged in; it cannot run offline, so it cannot be recorded at the metric's offline tier. Uses an embedded local Qdrant collection dedicated to
this evaluation (never the hosted store): no ``QAR_QDRANT_URL`` is read here, so ``labeled_examples_store.client_from_env`` falls back to its
local embedded path. Stay on the ladder of ``esoi/metric-run-policy.md`` and always pass ``--max-calls``."""
PAID = True

import live_arm
from quest_ai_runner.body.muscle_memory.standard_operations import OFFER_LIMIT, RECALL_LABELED_EXAMPLES, recall_arm


COLLECTION = "eval_practiced_operation_examples_confirmed"


def build(meter):
    provider, model = live_arm.build(meter, "subscription")

    def ask(prompt):
        return provider.answer([{"role": "user", "content": prompt}], model=model) or ""

    from quest_ai_runner.body.muscle_memory.labeled_examples_store import build_search
    search = build_search(collection=COLLECTION)

    arm = recall_arm(None, None, RECALL_LABELED_EXAMPLES, ask, search)

    def recall(request):
        fits = arm.recall(request, OFFER_LIMIT)
        return fits[0]["name"] if fits else ""

    return recall
