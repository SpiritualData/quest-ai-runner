# card_store

Breadcrumb: [Top](../../../../esoi/README.md) > [Quest Body](../../README.md) > [Quest Context](../README.md) > card_store

Part of [Quest Context](../README.md)

## Definitions

- **Hub** ([defined in Quest AI Runner](../../../../esoi/README.md)): The AI Hub of Hubs, the shared library that does the thinking any product could use: choosing what to read, planning, calling AI models, checking the work and learning from corrections.
- **Quest** ([defined in Quest AI Runner](../../../../esoi/README.md)): The app where a person keeps what they are working toward, with its goals, habits, notes and tasks.
- **A quest** ([defined in Quest AI Runner](../../../../esoi/README.md)): One thing a person is working toward in Quest, with everything recorded about it.
- **Representative** ([defined in Quest AI Runner](../../../../esoi/README.md)): The AI character that answers for a person or a team in Quest.

### Top implementations of Cache cards

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Durable File Cache Under Outage Scenarios (`file_cache`) | 100% (48 of 48 in 4 runs of 12 cases) | free |  |
| 2 | In-Process Memory Cache (`memory_cache`) | 100% (48 of 48 in 4 runs of 12 cases) | free |  |
| 3 | No-Op Cache (Shipped Default of the Seam) (`null_cache`) | 50% (24 of 48 in 4 runs of 12 cases) | free |  |

How sure: `file_cache` and `memory_cache` are level.

**How it is scored:** **[Measure implementations on real cases](../../../intelligence/subconscious/SPECS.md#metric-for-cache-cards)**. The pass rate, passed cases out of cases run, of each implementation on the same cases, with the recorded cost as the tie-break; each run is one row of the results file pinned to the commit and the cases hash, and the leaderboard compares rows only when the hash matches.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### Top implementations of Store and find cards

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Content-Hash Fingerprint Check (`store_sha256`) | 83% (10 of 12 in 2 runs of 6 cases) | free |  |
| 2 | Timestamp-and-Size Baseline (`mtime_size`) | 67% (8 of 12 in 2 runs of 6 cases) | free |  |

How sure: not yet. The lead of `store_sha256` over `mtime_size` isn't enough to expect the same on other cases, and more would settle it.

**How it is scored:** **[Measure implementations on real cases](../../../intelligence/subconscious/SPECS.md#metric-for-store-and-find-cards-detect-stale-cards)**. The pass rate, passed cases out of cases run, of each implementation on the same cases, with the recorded cost as the tie-break; each run is one row of the results file pinned to the commit and the cases hash, and the leaderboard compares rows only when the hash matches.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### Top implementations of Persist cards

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Atomic JSON File Repository (`filesystem`) | 100% (28 of 28 in 2 runs of 14 cases) | free |  |
| 2 | Vector Database Repository (`qdrant`) | 100% (56 of 56 in 4 runs of 14 cases) | free |  |
| 3 | Hosted Card API Repository (`quest_api`) | 100% (56 of 56 in 4 runs of 14 cases) | free | selected |

How sure: `filesystem` and `qdrant`, `quest_api` are level.

The one in use is chosen at the deciding stage of the cascade (see the leaderboard), which can differ from the latest run ranked here.

**How it is scored:** **[Measure implementations on real cases](../../../intelligence/subconscious/SPECS.md#metric-for-persist-cards)**. The pass rate, passed cases out of cases run, of the live implementation on the rule's cases, recorded as a row of the results file pinned to the commit and the cases hash; a rule holds or does not, so the implementations are never ranked and a deliberately broken baseline must fail the same cases.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

## Implementations

| Implementation | Handle | Purpose | Code | Selected | Depends on |
|---|---|---|---|---|---|
| **[Vector Database Repository](SPECS.md#persist-cardsqdrant)** | `persist-cards:qdrant` | Stores each card as one point in a Qdrant collection, embedding it once at write time with a consumer-supplied embedder, with an optional scope payload filter so tenants cannot see each other's cards. It pages through the collection for listing and offers native card search. Measured by the same conformance scenarios on an embedded local folder with a deterministic hash embedder, closing the client on restart. | [`qdrant_card_repository.py`](qdrant_card_repository.py) |  | `@esoi/evolve-python-code` |
| **[Hosted Card API Repository](SPECS.md#persist-cardsquest_api)** | `persist-cards:quest_api` | Reads and writes cards through the host application's card API with a bearer key, choosing a private, team or organisation scope per call, resolving id collisions in favour of the write scope, and server-side embedding and search. Failures are logged loudly, counted and kept. Measured by the same conformance scenarios against an in-process fake of the documented card contract. | [`quest_api_card_repository.py`](quest_api_card_repository.py) | selected | `@esoi/evolve-python-code` |
| **[Card Repository with a Cache Seam and a Null Cache](SPECS.md#cache-cardsnull)** | `cache-cards:null` | The repository that talks to the card backend defines the cache protocol and the null cache, refreshes the listing in full or by delta, stores it after each success, offers failed writes to the cache, and serves the cached listing on a cold start during an outage while reporting degraded health. | [`quest_api_card_repository.py`](quest_api_card_repository.py) |  | `@esoi/evolve-python-code` |
| **[Durable File Cache](SPECS.md#cache-cardsfile)** | `cache-cards:file` | Keeps a listing file and an outbox file in one directory, each written atomically through a temp file, with a lock for threads and swallowed I/O errors. | [`card_cache_file.py`](card_cache_file.py) | selected | `@esoi/evolve-python-code` |
| **[Repository Tidy](SPECS.md#store-and-find-cardsrepository_tidy)** | `store-and-find-cards:repository_tidy` | adapters/card_store_tidy.py with the pure planner adapters/card_store_tidy_plan.py (the rules of scripts/quarantine_cards.py, moved into the library; the script imports them): one tidy for a local folder, the Quest backend and Qdrant, through the CardRepository port. It plans over the cards the store owns with the default reasons (vector point ids, compounded copies with a survivor, cards mostly under folders the folder review excludes, surplus cards of the same files and the same name, thin cards). Applying, it first writes a complete local export of every card it will touch and of each keeper (tidy-state under the lane's card folder, mode 600), then per keeper re-reads revisions, joins what the removed cards hold and their keywords onto the keeper, writes the keeper, and removes each card in paced batches, stopping on the first failure, then lists the store again to verify. A removed card is moved into _quarantine on a local folder and deleted on the Quest backend and Qdrant; cards tidy --undo with the run's manifest re-creates it from the export through the same port. The runner runs it at startup, in the background, when a store is over its card limit or (off a local folder) holds copies its ids prove, and RunnerConfig.card_tidy decides what happens: unset, a local folder applies and a lane with only Quest credentials (the backend) plans. With plan nothing changes: the plan is written to tidy-state/last-plan.json, with cards_after and, for a store that would still be over its limit, a second_step (the merge-topics join) with its own entries and cards_after, and it is announced once per distinct plan on the log, the startup callback and the next task's progress feed, with the apply command, the card_tidy = apply opt-in and the export and undo. With apply, the normal tidy and the merge-topics join run as one run with one export and one manifest, and what was done is announced the same way. The arm runs it on a backend-shaped store in memory (evaluation/components/card_growth/backend_fake.py), as a lane that set card_tidy = apply. | [`card_store_tidy.py`](card_store_tidy.py) |  | [Propose cards from files](../../../intelligence/subconscious/SPECS.md#propose-cards-from-files), `@esoi/evolve-python-code` |
| **[Tidy at Open of a Local Folder](SPECS.md#store-and-find-cardslocal_folder_tidy)** | `store-and-find-cards:local_folder_tidy` | adapters/card_store_hygiene.py, run by FileContextStore.tidy (adapters/context_store_heal.py) when a local folder store built with self_heal opens and at the end of a pass: it moves into _quarantine/<reason> the cards that are provably copies of another card of the store (compounded ids whose files another card pins, cards pinning exactly the same files under the same name, cards stored under a vector point id, whose notes are folded into the card they were meant for), says so once, and writes a manifest beside the moved files. The runner's builders pass self_heal on since commit 1503d38. It has no arm of its own: the card_growth bootstrap_guards arm opens the inflated fixture stores with the runner's self_heal setting, so that arm's score on card_growth is this tidy's. | [`context_store_heal.py`](context_store_heal.py) |  | `@esoi/evolve-python-code` |
| **[QAR Card Repository](SPECS.md#store-and-find-cardsqar-card-repository)** | `store-and-find-cards:qar-card-repository` | Keeps hub cards in a QAR card repository, mapping a card's text to the summary, its tags to keywords and its source to provenance, and delegating add, get, search, delete and count to the repository. | [`hub_card_store.py`](hub_card_store.py) |  | `@esoi/evolve-python-code` |
| **[Quest Backend Card API from the Environment](SPECS.md#store-and-find-cardsquest-api-cards)** | `store-and-find-cards:quest-api-cards` | Keeps hub cards in the Quest backend card API named by QUEST_BASE_URL and QUEST_API_KEY, so a consumer with a Quest account passes no repository. | [`hub_card_store.py`](hub_card_store.py) | selected | `@esoi/evolve-python-code` |

## Where to go next

- Up: [quest_ai_runner](../../../README.md)
- Intent: [Quest Context](../README.md)
- Repository: [top README](../../../../README.md)
- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)

*Generated from the CSV files in this folder by `esoi readmes`. Edit the CSV files, not this page.*
