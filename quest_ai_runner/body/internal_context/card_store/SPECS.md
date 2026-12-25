# Specifications of card_store

*Generated from the CSV files in this folder by `esoi check --write-docs` (or `esoi specs pages`). You may edit the fields below, here on GitHub or in an editor: write each field as `**Name**: text`, a list as bullets, a new specification as a `### new` heading with its fields under the kind it belongs to. A field written by a person carries `[human]` inside its bold name (generated; leave it as it is). Then run `esoi specs apply`, which writes your changes into the CSV files; `esoi check` reports a page with changes not yet applied. Lines that start with `>` are generated and are not read back.*

**Go to**: [Overview of this folder](README.md) · Part of intent: [Quest Context](../SPECS.md#internal_context)

## Implementations

### persist-cards:qdrant

<!-- esoi-base: name=86644892 description=0c796951 advantages=ce6c403e disadvantages=29a0e837 artifacts=9befcd7c solution_id=2d0cdb74 uses_solution_ids=61eb08a5 -->

**Name:** Vector Database Repository

**Description:** Stores each card as one point in a Qdrant collection, embedding it once at write time with a consumer-supplied embedder, with an optional scope payload filter so tenants cannot see each other's cards. It pages through the collection for listing and offers native card search. Measured by the same conformance scenarios on an embedded local folder with a deterministic hash embedder, closing the client on restart.

**Advantages:** Combines persistence and semantic search without a separate index, supports tenant isolation, and runs embedded or against a server; the measurement exercises paging, restart and scope behaviour without any model or server.

**Disadvantages:** Needs the optional dependency and an embedder, and writes cost an embedding. The server variant is not exercised by the evaluation, and a hash embedder says nothing about retrieval quality.

**Artifacts:**
- [quest_ai_runner/body/internal_context/card_store/qdrant_card_repository.py](qdrant_card_repository.py)

**Solution id:** [persist-cards](../SPECS.md#persist-cards) (Persist cards)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.

### persist-cards:quest_api

<!-- esoi-base: name=b56e1d9f description=e579123c advantages=1644b698 disadvantages=7de666ef artifacts=8bd8d8d2 solution_id=2d0cdb74 uses_solution_ids=61eb08a5 -->

**Name:** Hosted Card API Repository

**Description:** Reads and writes cards through the host application's card API with a bearer key, choosing a private, team or organisation scope per call, resolving id collisions in favour of the write scope, and server-side embedding and search. Failures are logged loudly, counted and kept. Measured by the same conformance scenarios against an in-process fake of the documented card contract.

**Advantages:** Shared across lanes and devices with server-enforced access, and no local embedding or index is needed; the measurement checks the client against the documented contract, including volume, paging and concurrent writers, without a live service. Selected because: QAR_CARDS_SCOPE and card store mounts

**Disadvantages:** Depends on network and a running service, so latency and outages matter, and the evaluation uses a fake of the contract rather than the live service, so real server behaviour can still differ.

**Artifacts:**
- [quest_ai_runner/body/internal_context/card_store/quest_api_card_repository.py](quest_api_card_repository.py)

**Solution id:** [persist-cards](../SPECS.md#persist-cards) (Persist cards)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.

### cache-cards:null

<!-- esoi-base: name=cca76344 description=af665a95 advantages=f01d769c disadvantages=e796a1d9 artifacts=8bd8d8d2 solution_id=d84d78bf uses_solution_ids=61eb08a5 -->

**Name:** Card Repository with a Cache Seam and a Null Cache

**Description:** The repository that talks to the card backend defines the cache protocol and the null cache, refreshes the listing in full or by delta, stores it after each success, offers failed writes to the cache, and serves the cached listing on a cold start during an outage while reporting degraded health.

**Advantages:** Outages are visible but survivable, and correctness never depends on the cache.

**Disadvantages:** The cache contract is narrow, so replay policy and conflict handling sit inside the repository, which makes it large and harder to reason about.

**Artifacts:**
- [quest_ai_runner/body/internal_context/card_store/quest_api_card_repository.py](quest_api_card_repository.py)

**Solution id:** [cache-cards](../../../../esoi/transitional-hub-parts/SPECS.md#cache-cards) (Cache cards)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.

### cache-cards:file

<!-- esoi-base: name=0f1a59cb description=a7443f8b advantages=5a6c6c76 disadvantages=aab3e4e7 artifacts=64332190 solution_id=d84d78bf uses_solution_ids=61eb08a5 -->

**Name:** Durable File Cache

**Description:** Keeps a listing file and an outbox file in one directory, each written atomically through a temp file, with a lock for threads and swallowed I/O errors.

**Advantages:** Survives restarts and crashes, so a cold start during an outage still serves cards and no queued write is lost. Selected because: core/selection_table.py cache-cards (default file)

**Disadvantages:** Single-host only, so several hosts against one backend share nothing, and the file can go stale without notice.

**Artifacts:**
- [quest_ai_runner/body/internal_context/card_store/card_cache_file.py](card_cache_file.py)

**Solution id:** [cache-cards](../../../../esoi/transitional-hub-parts/SPECS.md#cache-cards) (Cache cards)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.

### store-and-find-cards:repository_tidy

<!-- esoi-base: name=22692fef description=48911d6a advantages=2f0a4d50 disadvantages=05c795ca artifacts=8faa59e1 solution_id=7fdda0d1 uses_solution_ids=912dcdf1 -->

**Name:** Repository Tidy

**Description:** adapters/card_store_tidy.py with the pure planner adapters/card_store_tidy_plan.py (the rules of scripts/quarantine_cards.py, moved into the library; the script imports them): one tidy for a local folder, the Quest backend and Qdrant, through the CardRepository port. It plans over the cards the store owns with the default reasons (vector point ids, compounded copies with a survivor, cards mostly under folders the folder review excludes, surplus cards of the same files and the same name, thin cards). Applying, it first writes a complete local export of every card it will touch and of each keeper (tidy-state under the lane's card folder, mode 600), then per keeper re-reads revisions, joins what the removed cards hold and their keywords onto the keeper, writes the keeper, and removes each card in paced batches, stopping on the first failure, then lists the store again to verify. A removed card is moved into _quarantine on a local folder and deleted on the Quest backend and Qdrant; cards tidy --undo with the run's manifest re-creates it from the export through the same port. The runner runs it at startup, in the background, when a store is over its card limit or (off a local folder) holds copies its ids prove, and RunnerConfig.card_tidy decides what happens: unset, a local folder applies and a lane with only Quest credentials (the backend) plans. With plan nothing changes: the plan is written to tidy-state/last-plan.json, with cards_after and, for a store that would still be over its limit, a second_step (the merge-topics join) with its own entries and cards_after, and it is announced once per distinct plan on the log, the startup callback and the next task's progress feed, with the apply command, the card_tidy = apply opt-in and the export and undo. With apply, the normal tidy and the merge-topics join run as one run with one export and one manifest, and what was done is announced the same way. The arm runs it on a backend-shaped store in memory (evaluation/components/card_growth/backend_fake.py), as a lane that set card_tidy = apply.

**Advantages:** Repairs an inflated store on any backend with no operator step and no access to the machine that holds it; a lane with only Quest credentials is told the plan, the command and the opt-in on its own task feed, and nothing shared changes until its owner opts in; reversible on a backend with no quarantine folder (the export and manifest); skips a card another writer changed since the plan; a second run finds nothing; never removes a card a person wrote, used or managed, apart from provable copies whose holdings join their keeper; both steps share one export, one manifest and one undo.

**Disadvantages:** On the Quest backend and Qdrant a removed card is deleted, not moved: shared team data, removed unattended at startup once a lane sets card_tidy = apply, and recoverable only through the export and manifest. The export sits under the lane's own card folder, on the same disk as the lane, so losing that disk loses the only copy of every deleted card. On a shared backend it only plans until the owner opts in, so a store there stays inflated until someone applies the plan. The lane does not know its own config file, so the apply command it announces for a backend store shows a placeholder for it unless QAR_CONFIG_FILE is set. The merge-topics step blurs keyword precision on the survivors, since each keeper takes the union of the keywords of the cards joined onto it (on one real store a survivor went from 7 to 123 keywords). The Quest repository path is tested with an in-memory fake (backend_fake.py and tests/test_card_store_tidy.py), not against the real Quest API. A card stored under a vector point id cannot be re-created through any repository by an undo (every writer refuses that id), so it stays in the export only. A backend undo re-writes a card through the backend, which sets its own server fields again. On a local folder the provable copies are still tidied by the tidy at open (local_folder_tidy), a second code path for the same reasons.

**Artifacts:**
- [quest_ai_runner/body/internal_context/card_store/card_store_tidy.py](card_store_tidy.py)

**Solution id:** [store-and-find-cards](../SPECS.md#store-and-find-cards) (Store and find cards)

**Uses solution ids:**
- [propose-cards-from-files](../../../intelligence/subconscious/SPECS.md#propose-cards-from-files) (Propose cards from files)
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.

### store-and-find-cards:local_folder_tidy

<!-- esoi-base: name=2b79d44a description=8dbff3e1 advantages=fdf60c7d disadvantages=ae01838c artifacts=1b119156 solution_id=7fdda0d1 uses_solution_ids=61eb08a5 -->

**Name:** Tidy at Open of a Local Folder

**Description:** adapters/card_store_hygiene.py, run by FileContextStore.tidy (adapters/context_store_heal.py) when a local folder store built with self_heal opens and at the end of a pass: it moves into _quarantine/<reason> the cards that are provably copies of another card of the store (compounded ids whose files another card pins, cards pinning exactly the same files under the same name, cards stored under a vector point id, whose notes are folded into the card they were meant for), says so once, and writes a manifest beside the moved files. The runner's builders pass self_heal on since commit 1503d38. It has no arm of its own: the card_growth bootstrap_guards arm opens the inflated fixture stores with the runner's self_heal setting, so that arm's score on card_growth is this tidy's.

**Advantages:** Needs no setting and no operator; a move, never a delete, undone by moving the file back; a clean store pays one listing of names at startup; never touches a card that was used, learned from a run or managed elsewhere.

**Disadvantages:** A local folder only; provable copies only, so cards about excluded folders, surplus and thin cards wait for the repository tidy or the quarantine script; a second code path beside the repository tidy for the same reasons; no arm of its own, so its score is read through the bootstrap_guards arm.

**Artifacts:**
- [quest_ai_runner/body/internal_context/card_store/context_store_heal.py](context_store_heal.py)

**Solution id:** [store-and-find-cards](../SPECS.md#store-and-find-cards) (Store and find cards)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.

### store-and-find-cards:qar-card-repository

<!-- esoi-base: name=b5820062 description=255c2bc4 advantages=1fbbc20d disadvantages=c5c9692d artifacts=db94b27a solution_id=7fdda0d1 uses_solution_ids=61eb08a5 -->

**Name:** QAR Card Repository

**Description:** Keeps hub cards in a QAR card repository, mapping a card's text to the summary, its tags to keywords and its source to provenance, and delegating add, get, search, delete and count to the repository.

**Advantages:** Any repository, files or the Quest API, can stand in the hub's store-and-find-cards seat, so a hub consumer gets QAR's persistence without a second store.

**Disadvantages:** The consumer must pass the repository in; search reads every stored card and matches the query words as substrings, with no ranked selection.

**Artifacts:**
- [quest_ai_runner/body/internal_context/card_store/hub_card_store.py](hub_card_store.py)

**Solution id:** [store-and-find-cards](../SPECS.md#store-and-find-cards) (Store and find cards)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.

### store-and-find-cards:quest-api-cards

<!-- esoi-base: name=6354fe9b description=2c4a76d7 advantages=e1ec128c disadvantages=65231f6f artifacts=db94b27a solution_id=7fdda0d1 uses_solution_ids=61eb08a5 -->

**Name:** Quest Backend Card API from the Environment

**Description:** Keeps hub cards in the Quest backend card API named by QUEST_BASE_URL and QUEST_API_KEY, so a consumer with a Quest account passes no repository.

**Advantages:** Nothing to pass once the Quest keys are set; the cards live where every Quest deployment keeps them.

**Disadvantages:** Needs a reachable Quest backend; a consumer that keeps cards elsewhere passes qar-card-repository with its own repository.

**Artifacts:**
- [quest_ai_runner/body/internal_context/card_store/hub_card_store.py](hub_card_store.py)

**Solution id:** [store-and-find-cards](../SPECS.md#store-and-find-cards) (Store and find cards)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.
