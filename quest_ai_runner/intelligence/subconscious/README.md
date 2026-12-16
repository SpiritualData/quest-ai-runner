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
| Intuition | `intuition` | `quest_ai_runner.run("intuition", 'quest-id')` | Atomic file prediction store (`file`) | none yet |
| Cards From Files | `cards-from-files` | `quest_ai_runner.run("cards-from-files", {'root': '.', 'files': [], 'existing': {}})` | QAR topic bootstrap (`qar_topic_bootstrap`) | none yet |
| Choose The Context: Composes the lane's context assembler, the resolver that follows a card's pointer to current text, the one ranking over cards and specification records, and the meaning index, each handed in as a seat and built on first use; a request that brings source groups is handed to digest-records-for-a-need. | `choose-the-context` | `quest_ai_runner.run("choose-the-context", 'What should I work on first this week?')` | Chosen Context (`context_retriever`) | none yet |
| Digest Records For A Need: One cheap-tier sub-analysis per window of one source group returns the findings that bear on the need with the ids they rest on; an id not in the window is dropped in code; the reduce step is code; digests are cached under the need, the background and the window's content. | `digest-records-for-a-need` | `quest_ai_runner.run("digest-records-for-a-need", 'What do my notes say about why I sleep badly?')` | Digest by need (sub-analyses over source groups) (`digest_by_need`) | none yet |
| Neural Pathways | `neural-pathways` | no entry declared | Quest turn reads ahead (`quest_turn`) | none yet |

### Top implementations of Intuition

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | `file_store` | 100% (12 of 12 cases) | free |  |

The one in use is chosen at the deciding stage of the cascade (see the leaderboard), which can differ from the latest run ranked here.

**How it is scored:** Real measurement. Measure every implementation as it is truly used.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### Top implementations of Cards From Files

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Bootstrap guards against re-import (`bootstrap_guards`) | 100% (12 of 12 cases) | free |  |
| 2 | `repository_tidy` | 100% (12 of 12 cases) | free |  |
| 3 | `quarantine_tool` | 83% (10 of 12 cases) | free |  |

The one in use is chosen at the deciding stage of the cascade (see the leaderboard), which can differ from the latest run ranked here.

2 more compared; the full list is in the results log.

**How it is scored:** Real measurement. Measure every implementation as it is truly used.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### Top implementations of Digest Records For A Need

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Digest by need (sub-analyses over source groups) (`digest_by_need`) | 100% (3 of 3 cases) | free | selected |

**How it is scored:** Real measurement. Measure every implementation as it is truly used.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### Top implementations of Neural Pathways

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Quest turn reads ahead (`quest_turn`) | 100% (6 of 6 cases) | free | selected |

**How it is scored:** Real measurement. Measure every implementation as it is truly used.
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

- Real measurement (`metric-persist-cards`): Measure every implementation as it is truly used.: leader `filesystem`, 14 of 14 cases
- Real measurement (`metric-detect-stale-cards`): Measure every implementation as it is truly used.: leader `store_sha256`, 5 of 6 cases
- Real measurement (`metric-cache-cards`): Measure every implementation as it is truly used.: leader `file_cache`, 12 of 12 cases
- Real measurement (`metric-repair-a-card-store`): Measure every implementation as it is truly used.: leader `bootstrap_guards`, 12 of 12 cases
- Real measurement (`metric-bound-card-growth`): Measure every implementation as it is truly used.: leader `bootstrap_guards`, 12 of 12 cases
- Real measurement (`metric-choose-what-to-index`): Measure every implementation as it is truly used.: leader `risk_gate`, 16 of 16 cases
- Real measurement (`metric-label-context-cards`): Measure every implementation as it is truly used.: leader `fast_model_labels_fast`, 10 of 11 cases
- Real measurement (`metric-quest-reads-ready`): Measure every implementation as it is truly used.: leader `quest_turn`, 6 of 6 cases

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
| Intuition | `intuition` | Atomic file prediction store (`file`) | none yet |
| Cards From Files | `cards-from-files` | QAR topic bootstrap (`qar_topic_bootstrap`) | none yet |
| Choose The Context: Composes the lane's context assembler, the resolver that follows a card's pointer to current text, the one ranking over cards and specification records, and the meaning index, each handed in as a seat and built on first use; a request that brings source groups is handed to digest-records-for-a-need. | `choose-the-context` | Chosen Context (`context_retriever`) | none yet |
| Digest Records For A Need: One cheap-tier sub-analysis per window of one source group returns the findings that bear on the need with the ids they rest on; an id not in the window is dropped in code; the reduce step is code; digests are cached under the need, the background and the window's content. | `digest-records-for-a-need` | Digest by need (sub-analyses over source groups) (`digest_by_need`) | none yet |
| Neural Pathways | `neural-pathways` | Quest turn reads ahead (`quest_turn`) | none yet |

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

- Real measurement (`metric-persist-cards`): Measure every implementation as it is truly used.; `esoi run persist_cards --impl quest_api`
- Real measurement (`metric-detect-stale-cards`): Measure every implementation as it is truly used.; `esoi run staleness --impl store_sha256`
- Real measurement (`metric-cache-cards`): Measure every implementation as it is truly used.; `esoi run cache_cards --impl file_cache`
- Real measurement (`metric-repair-a-card-store`): Measure every implementation as it is truly used.; `esoi run card_growth --impl repository_tidy; esoi run card_growth --impl quarantine_tool; esoi run card_growth --impl no_cleanup`
- Real measurement (`metric-bound-card-growth`): Measure every implementation as it is truly used.; `esoi run card_growth --impl bootstrap_guards; esoi run card_store_growth --impl live_store; esoi run card_growth --impl no_cleanup`
- Real measurement (`metric-choose-what-to-index`): Measure every implementation as it is truly used.; `esoi run choose_what_to_index --impl risk_gate; esoi run choose_what_to_index --impl review_only`
- Real measurement (`metric-label-context-cards`): Measure every implementation as it is truly used.; `esoi run label_context_cards --impl fast_model_labels`
- Real measurement (`metric-quest-reads-ready`): Measure every implementation as it is truly used.; `esoi run quest_reads_ready --impl quest_turn`


*Generated from the CSV files beside this page by `esoi readmes`. Edit the CSV files, not this page.*
