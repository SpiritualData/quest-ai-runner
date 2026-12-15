# Subconscious

**Vision statement:** The right part of a person's own knowledge is already in mind when they ask.

Breadcrumb: [Top](../../../esoi/README.md) > [Intelligence](../README.md) > Subconscious

This sub-intent is an implementation of the solution `the-subconscious` of its parent intent [`intelligence`](../README.md). Opportunities: The cards a person's work leaves behind are copies of what lives elsewhere, so the store itself raises questions the parent solution does not ask: when a card has drifted from its source file, how an assistant keeps serving the last known listing while a backend is down and replays the writes that failed, how a store is kept proportionate to its sources instead of inflating with copies from a backups folder, which folders a corpus may index at all, and how a card is found by meaning when the person asks in other words. Each has alternatives that can be measured against each other.

## How the solutions fit together

Subconscious has the right part of a person's own knowledge ready before they ask. Intuition remembers what the AI expected to happen so a surprise can be noticed. Cards From Files builds topic cards from a person's own files and history, so no card is made for every file. Choose The Context picks the cards, files and conversations the request concerns.

## One level below

This intent is implemented by the sub-intents and solutions below it; each shows whether it goes deeper.

- [Chosen Context](context_retriever/README.md) (sub-intent): The planner reads the material the request concerns, however the request is worded.
- Intuition (solution with no page of its own, its implementations are in this intent's specifications)
- Cards From Files (solution with no page of its own, its implementations are in this intent's specifications)
- Digest Records For A Need (solution with no page of its own, its implementations are in this intent's specifications): Lets a step that needs something from hundreds of records read all of them without a prompt that holds them, so cost and prompt size stay bounded and every finding can be traced to a record the person can open.
- Neural Pathways (solution with no page of its own, its implementations are in this intent's specifications)

## Solutions at a glance

| Solution | Handle | Entry call | Selected implementation | Metric |
|---|---|---|---|---|
| Intuition | `intuition` | `quest_ai_runner.run("intuition", 'quest-id')` | Atomic file prediction store (`file`) | Prediction store contract pass rate |
| Cards From Files | `cards-from-files` | `quest_ai_runner.run("cards-from-files", {'root': '.', 'files': [], 'existing': {}})` | QAR topic bootstrap (`qar_topic_bootstrap`) | Cards per source-file group after repeated passes, for the guards that prevent growth, Copies kept out with real material kept in, by review availability, Retrieval hits and category precision per unit of cost |
| Choose The Context: Composes the lane's context assembler, the resolver that follows a card's pointer to current text, the one ranking over cards and specification records, and the meaning index, each handed in as a seat and built on first use; a request that brings source groups is handed to digest-records-for-a-need. | `choose-the-context` | `quest_ai_runner.run("choose-the-context", 'What should I work on first this week?')` | Chosen Context (`context_retriever`) | Context handed to the planner |
| Digest Records For A Need: One cheap-tier sub-analysis per window of one source group returns the findings that bear on the need with the ids they rest on; an id not in the window is dropped in code; the reduce step is code; digests are cached under the need, the background and the window's content. | `digest-records-for-a-need` | `quest_ai_runner.run("digest-records-for-a-need", 'What do my notes say about why I sleep badly?')` | Digest by need (sub-analyses over source groups) (`digest_by_need`) | Cited findings from a large body of records, bounded and cached |
| Neural Pathways | `neural-pathways` | no entry declared | Quest turn reads ahead (`quest_turn`) | Reads a Quest request always needs are ready at the first plan |

### Top implementations of Intuition

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | `file_store` | 100% (12 of 12 cases) | free |  |

The one in use is chosen at the deciding stage of the cascade (see the leaderboard), which can differ from the latest run ranked here.

**How it is scored:** Prediction store contract pass rate. share of persistence contract scenarios (roundtrip, isolation, replace, expiry, view, clear, log, restart, tolerance) the store passes; a share held out Read in this direction: maximise exact round trip of saved data; maximise scope isolation; maximise correct expiry; maximise survival across a restart; ensure no store call raises.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### Top implementations of Cards From Files

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Bootstrap guards against re-import (`bootstrap_guards`) | 100% (12 of 12 cases) | free |  |
| 2 | `repository_tidy` | 100% (12 of 12 cases) | free |  |
| 3 | `quarantine_tool` | 83% (10 of 12 cases) | free |  |

The one in use is chosen at the deciding stage of the cascade (see the leaderboard), which can differ from the latest run ranked here.

2 more compared; the full list is in the results log.

**How it is scored:** Cards per source-file group after repeated passes, for the guards that prevent growth. Measures, offline, whether a card store stays at one card per distinct topic of its source files as the runner builds and opens it.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### Top implementations of Digest Records For A Need

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Digest by need (sub-analyses over source groups) (`digest_by_need`) | 100% (3 of 3 cases) | free | selected |

**How it is scored:** Cited findings from a large body of records, bounded and cached. Measures whether a need over a large body of records reaches the planner as the few findings that bear on it.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### Top implementations of Neural Pathways

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Quest turn reads ahead (`quest_turn`) | 100% (6 of 6 cases) | free | selected |

**How it is scored:** Reads a Quest request always needs are ready at the first plan. Ensures the reads a person's similar requests always needed are done before the first plan, and that nothing which changes the account runs ahead.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

## Solutions from a library

- [Intuition](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/subconscious/README.md) (`intuition`): What comes to mind for a request without being asked for: cards and facts the Subconscious offers because they are close to the request, which the Mind may take or ignore. Adopted from the library `hub`.
- [Cards From Files](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/subconscious/README.md) (`cards-from-files`): Proposes a proportionate, current set of cards for material a consumer already keeps in files, without writing them. Adopted from the library `hub`.
- [Context Retriever](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/subconscious/README.md) (`choose-the-context`): Cuts a corpus (files, the text of cards, or the turns of a conversation) into units at natural boundaries and returns, for a request, the units that answer it best first within a token budget, or nothing when the request needs no context. Specializes the library `hub`.
- [Neural Pathways](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/subconscious/README.md) (`neural-pathways`): Before the Mind plans, the information a request needs is already gathered: the reads that earlier requests like it needed, and the reads a system declares for requests like it, found by nearness in meaning and run ahead because they change nothing. Adopted from the library `hub`.

## Problems and ideals

**Problems**

- Records Too Large To Read Whole (`prob-records-too-large-to-read`): A step that needs something from hundreds of the person's records either puts them all in one prompt, which costs more with every entry and buries what matters, or reads a few and misses the rest, and nothing says which record a statement rests on.

**Ideals**

- Findings Traced To Records (`ideal-findings-traced-to-records`): What a step is told about the person's records is the part that bears on its need, and every statement names the record it rests on.

## Metrics and their leaders

- Card repository conformance across backends (`metric-persist-cards`): One conformance case set through the CardRepository port on the filesystem, embedded Qdrant and Quest API (fake card API) backends: roundtrip, overwrite, no loss at volume and across pages, no duplicate, delete (also after restart), concurrent writers, restart, change stamp, tolerance. Every case must hold on every backend Every backend must pass the same conformance cases, so none is better than another when it conforms. A Qdrant server and the live Quest API are not driven, and the fake follows the documented contract.: leader `filesystem`, 14 of 14 cases
- Staleness detection precision and recall over mutation cases (`metric-detect-stale-cards`): precision and recall over synthetic mutation cases, zero model calls An edit that restores the mtime and size is trusted as unchanged, a deliberate speed trade for the mtime fast path.: leader `store_sha256`, 5 of 6 cases
- Outage resilience of the card repository (`metric-cache-cards`): Offline cases on the live QuestApiCardRepository against an in-process card API that can go down: caller-visible behaviour, stored listing, failed-write outbox, cold start during an outage The shipped null cache and an in-process double lose the listing and the outbox, and the file cache is single-host, so a card backend shared by several hosts has no shared cache.: leader `file_cache`, 12 of 12 cases
- Cards per source-file group and duplicate share after a repair of an inflated store (`metric-repair-a-card-store`): Measures, offline, whether a repair brings a card store that already inflated back to one card per distinct topic of its source files without losing what a person or a run wrote, on the card_growth fixture stores (inflated the way copy mode inflated real ones, with a taught card, a managed card, a card a person wrote with no provenance, a note a run added to a compounded copy and two distinct topics of one file). The repository_tidy arm loads each store into a backend-shaped repository in memory and applies the tidy as a lane with card_tidy = apply does; the quarantine_tool arm runs the script with --apply; the no_cleanup arm is the floor. The local-folder tidy at open has no arm of its own and is read through the bootstrap_guards arm of card_growth. Read in this direction: lower cards per group toward one and the duplicate share toward none, with no group lost and nothing a person or a run wrote lost.: leader `bootstrap_guards`, 12 of 12 cases
- Cards per source-file group after repeated passes, for the guards that prevent growth (`metric-bound-card-growth`): Measures, offline, whether a card store stays at one card per distinct topic of its source files as the runner builds and opens it. The card_store_growth arm builds stores through repeated passes with the library's guards and the runner's shipped settings: nested stores, a legacy store opened as a runner opens it, and the card limit. The card_growth component's fixture stores are inflated the way copy mode inflated real ones (two stores, one nested in the other's corpus, copying each other's current cards for a stated number of bootstrap passes, plus a taught card and a managed card, and in some cases two bootstrap cards for one topic pinning the same file, a card a person wrote with no provenance, a note a run added to a compounded copy, and two distinct topics of one file); its bootstrap_guards arm opens them as the runner does, so that score includes the runner's tidy at open. A group is the files a card pins together with its topic name. Read in this direction: lower cards per group toward one and the duplicate share toward none, with no group lost and nothing a person or a run wrote lost.: leader `bootstrap_guards`, 12 of 12 cases
- Copies kept out with real material kept in, by review availability (`metric-choose-what-to-index`): Measures, offline, what a lane takes in when its corpus root sits above a backups folder of dated snapshots, each carrying a card store and a copy of the corpus's nested store, beside one legitimate nested store and an ordinary docs folder. The solution is installed at the gate seam the bootstrap and the walk ask, and the library's real bootstrap runs in copy mode and in mount mode, with the folder review unavailable (no provider), switched off, failing on every call, answering skip for the snapshots, or answering index for everything; plus a corpus over the review's file-count floor, a person's index verdict in folder_review.json, a pair of snapshots, and a lone snapshot (kept as a known gap). The review's answers are fixed per case, so what is measured is how each implementation acts on each verdict, not whether a model judges a folder rightly. Read in this direction: series cards, mounts and open snapshot folders toward none where they should be kept out, with nothing real lost and no index verdict overruled.: leader `risk_gate`, 16 of 16 cases
- Retrieval hits and category precision per unit of cost (`metric-label-context-cards`): offline cases of cards and labelled files: maximise the card retrieval hit rate with the metadata against without it and the share of files placed in their labelled card (value), at a cost per card or file below the cost of the retrieval misses it removes (cost), run only on creation or refresh so no reply waits on it (time). A label that changes no retrieval or placement result is cost without value.: leader `fast_model_labels_fast`, 10 of 11 cases
- Reads a Quest request always needs are ready at the first plan (`metric-quest-reads-ready`): Ensures the reads a person's similar requests always needed are done before the first plan, and that nothing which changes the account runs ahead.: leader `quest_turn`, 6 of 6 cases

## Where to go next

- Sub-intent: [Chosen Context](context_retriever/README.md): The planner reads the material the request concerns, however the request is worded.
- Parent intent: [Intelligence](../README.md)
- Repository: [top README](../../../README.md)
- Specifications beside the code: [quest_ai_runner/intelligence/subconscious/cards_from_files](cards_from_files/README.md), [quest_ai_runner/intelligence/subconscious/intuition](intuition/README.md), [quest_ai_runner/intelligence/subconscious/neural_pathways](neural_pathways/README.md)
- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)
- Specifications: [intent.csv](intent.csv), [problems.csv](problems.csv), [ideals.csv](ideals.csv), [solutions.csv](solutions.csv), [implementations.csv](implementations.csv), [metrics.csv](metrics.csv)
- This intent's solutions, problems and ideals are kept in the folders beside the code listed above; `esoi specs where ID` names the file of any specification

---

## The full specifications

### Problems

- Records Too Large To Read Whole (`prob-records-too-large-to-read`): A step that needs something from hundreds of the person's records either puts them all in one prompt, which costs more with every entry and buries what matters, or reads a few and misses the rest, and nothing says which record a statement rests on.

### Ideals

- Findings Traced To Records (`ideal-findings-traced-to-records`): What a step is told about the person's records is the part that bears on its need, and every statement names the record it rests on.

### Solutions

| Solution | Handle | Selected | Metric |
|---|---|---|---|
| Intuition | `intuition` | Atomic file prediction store (`file`) | Prediction store contract pass rate |
| Cards From Files | `cards-from-files` | QAR topic bootstrap (`qar_topic_bootstrap`) | Cards per source-file group after repeated passes, for the guards that prevent growth, Copies kept out with real material kept in, by review availability, Retrieval hits and category precision per unit of cost |
| Choose The Context: Composes the lane's context assembler, the resolver that follows a card's pointer to current text, the one ranking over cards and specification records, and the meaning index, each handed in as a seat and built on first use; a request that brings source groups is handed to digest-records-for-a-need. | `choose-the-context` | Chosen Context (`context_retriever`) | Context handed to the planner |
| Digest Records For A Need: One cheap-tier sub-analysis per window of one source group returns the findings that bear on the need with the ids they rest on; an id not in the window is dropped in code; the reduce step is code; digests are cached under the need, the background and the window's content. | `digest-records-for-a-need` | Digest by need (sub-analyses over source groups) (`digest_by_need`) | Cited findings from a large body of records, bounded and cached |
| Neural Pathways | `neural-pathways` | Quest turn reads ahead (`quest_turn`) | Reads a Quest request always needs are ready at the first plan |

### Implementations

| Implementation | Handle | Where | Sub-intent |
|---|---|---|---|
| In-memory reference store | `intuition:memory_store` | [evaluation/components/persist_predictions/impls/memory_store.py](../../../evaluation/components/persist_predictions/impls/memory_store.py) |  |
| Copy mode with no guard | `cards-from-files:no_cleanup` | [evaluation/components/card_growth/impls/no_cleanup.py](../../../evaluation/components/card_growth/impls/no_cleanup.py) |  |
| Bootstrap guards against re-import | `cards-from-files:bootstrap_guards` | [evaluation/components/card_growth/impls/bootstrap_guards.py](../../../evaluation/components/card_growth/impls/bootstrap_guards.py) |  |
| Risk-gated folder review | `cards-from-files:risk_gate` | [evaluation/components/choose_what_to_index/impls/risk_gate.py](../../../evaluation/components/choose_what_to_index/impls/risk_gate.py) |  |
| Model-judged folder review before the gate | `cards-from-files:review_only` | [evaluation/components/choose_what_to_index/impls/review_only.py](../../../evaluation/components/choose_what_to_index/impls/review_only.py) |  |
| Index everything (broken baseline) | `cards-from-files:index_everything` | [evaluation/components/choose_what_to_index/broken/index_everything.py](../../../evaluation/components/choose_what_to_index/broken/index_everything.py) |  |
| Path and title rules, no model call (floor, proposed) | `cards-from-files:path_rules` | [evaluation/components/label_context_cards/impls/path_rules.py](../../../evaluation/components/label_context_cards/impls/path_rules.py) |  |
| Digest by need (sub-analyses over source groups) | `digest-records-for-a-need:digest_by_need` | [quest_ai_runner/intelligence/subconscious/digest_by_need.py](digest_by_need.py) |  |
| Whole collection in one prompt (broken baseline) | `digest-records-for-a-need:whole_collection` | [evaluation/components/digest_by_need/broken/whole_collection.py](../../../evaluation/components/digest_by_need/broken/whole_collection.py) |  |
| Fast-tier model writes metadata and categories (today) | `cards-from-files:fast_model_labels` | [quest_ai_runner/intelligence/subconscious/cards_from_files/card_metadata_generator.py](cards_from_files/card_metadata_generator.py) |  |
| QAR topic bootstrap | `cards-from-files:qar_topic_bootstrap` | [quest_ai_runner/intelligence/subconscious/cards_from_files/qar_topic_bootstrap.py](cards_from_files/qar_topic_bootstrap.py) |  |
| Atomic file prediction store | `intuition:file` | [quest_ai_runner/intelligence/subconscious/intuition/anticipation_store.py](intuition/anticipation_store.py) |  |
| Quest turn reads ahead | `neural-pathways:quest_turn` | [quest_ai_runner/intelligence/subconscious/neural_pathways/turn_pathways.py](neural_pathways/turn_pathways.py) |  |
| Chosen Context | `choose-the-context:context_retriever` | [quest_ai_runner/intelligence/subconscious/area_context_retriever.py](area_context_retriever.py) | [context_retriever](context_retriever/README.md) |

### Metrics

- Card repository conformance across backends (`metric-persist-cards`): One conformance case set through the CardRepository port on the filesystem, embedded Qdrant and Quest API (fake card API) backends: roundtrip, overwrite, no loss at volume and across pages, no duplicate, delete (also after restart), concurrent writers, restart, change stamp, tolerance. Every case must hold on every backend Every backend must pass the same conformance cases, so none is better than another when it conforms. A Qdrant server and the live Quest API are not driven, and the fake follows the documented contract.; `esoi run persist_cards --impl quest_api`
- Staleness detection precision and recall over mutation cases (`metric-detect-stale-cards`): precision and recall over synthetic mutation cases, zero model calls An edit that restores the mtime and size is trusted as unchanged, a deliberate speed trade for the mtime fast path.; `esoi run staleness --impl store_sha256`
- Outage resilience of the card repository (`metric-cache-cards`): Offline cases on the live QuestApiCardRepository against an in-process card API that can go down: caller-visible behaviour, stored listing, failed-write outbox, cold start during an outage The shipped null cache and an in-process double lose the listing and the outbox, and the file cache is single-host, so a card backend shared by several hosts has no shared cache.; `esoi run cache_cards --impl file_cache`
- Cards per source-file group and duplicate share after a repair of an inflated store (`metric-repair-a-card-store`): Measures, offline, whether a repair brings a card store that already inflated back to one card per distinct topic of its source files without losing what a person or a run wrote, on the card_growth fixture stores (inflated the way copy mode inflated real ones, with a taught card, a managed card, a card a person wrote with no provenance, a note a run added to a compounded copy and two distinct topics of one file). The repository_tidy arm loads each store into a backend-shaped repository in memory and applies the tidy as a lane with card_tidy = apply does; the quarantine_tool arm runs the script with --apply; the no_cleanup arm is the floor. The local-folder tidy at open has no arm of its own and is read through the bootstrap_guards arm of card_growth. Read in this direction: lower cards per group toward one and the duplicate share toward none, with no group lost and nothing a person or a run wrote lost.; `esoi run card_growth --impl repository_tidy; esoi run card_growth --impl quarantine_tool; esoi run card_growth --impl no_cleanup`
- Cards per source-file group after repeated passes, for the guards that prevent growth (`metric-bound-card-growth`): Measures, offline, whether a card store stays at one card per distinct topic of its source files as the runner builds and opens it. The card_store_growth arm builds stores through repeated passes with the library's guards and the runner's shipped settings: nested stores, a legacy store opened as a runner opens it, and the card limit. The card_growth component's fixture stores are inflated the way copy mode inflated real ones (two stores, one nested in the other's corpus, copying each other's current cards for a stated number of bootstrap passes, plus a taught card and a managed card, and in some cases two bootstrap cards for one topic pinning the same file, a card a person wrote with no provenance, a note a run added to a compounded copy, and two distinct topics of one file); its bootstrap_guards arm opens them as the runner does, so that score includes the runner's tidy at open. A group is the files a card pins together with its topic name. Read in this direction: lower cards per group toward one and the duplicate share toward none, with no group lost and nothing a person or a run wrote lost.; `esoi run card_growth --impl bootstrap_guards; esoi run card_store_growth --impl live_store; esoi run card_growth --impl no_cleanup`
- Copies kept out with real material kept in, by review availability (`metric-choose-what-to-index`): Measures, offline, what a lane takes in when its corpus root sits above a backups folder of dated snapshots, each carrying a card store and a copy of the corpus's nested store, beside one legitimate nested store and an ordinary docs folder. The solution is installed at the gate seam the bootstrap and the walk ask, and the library's real bootstrap runs in copy mode and in mount mode, with the folder review unavailable (no provider), switched off, failing on every call, answering skip for the snapshots, or answering index for everything; plus a corpus over the review's file-count floor, a person's index verdict in folder_review.json, a pair of snapshots, and a lone snapshot (kept as a known gap). The review's answers are fixed per case, so what is measured is how each implementation acts on each verdict, not whether a model judges a folder rightly. Read in this direction: series cards, mounts and open snapshot folders toward none where they should be kept out, with nothing real lost and no index verdict overruled.; `esoi run choose_what_to_index --impl risk_gate; esoi run choose_what_to_index --impl review_only`
- Retrieval hits and category precision per unit of cost (`metric-label-context-cards`): offline cases of cards and labelled files: maximise the card retrieval hit rate with the metadata against without it and the share of files placed in their labelled card (value), at a cost per card or file below the cost of the retrieval misses it removes (cost), run only on creation or refresh so no reply waits on it (time). A label that changes no retrieval or placement result is cost without value.; `esoi run label_context_cards --impl fast_model_labels`
- Reads a Quest request always needs are ready at the first plan (`metric-quest-reads-ready`): Ensures the reads a person's similar requests always needed are done before the first plan, and that nothing which changes the account runs ahead.; `esoi run quest_reads_ready --impl quest_turn`


*Generated from the CSV files beside this page by `esoi readmes`. Edit the CSV files, not this page.*
