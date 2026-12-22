# Transitional Hub Parts

**Vision statement:** Quest AI Runner's copies of hub intelligence stand here until the hub's own parts take their place.

Breadcrumb: [Top](../README.md) > Transitional Hub Parts

This sub-intent is an implementation of the solution `fit-the-hub-to-quest` of its parent intent [`quest-ai-runner`](../README.md).

**Description [human]:** Spec-only intent: the Quest AI Runner solutions that specialize or duplicate a hub solution and wait in the hub-migration backlog; each moves to the hub when the hub's arm wins by metric. Its artifacts name the code folders.

**Advantages [human]:** What is Quest's own and what is hub intelligence are told apart in the structure, so the backlog is one list.

**Disadvantages [human]:** A spec-only intent: its code stays in the folders its artifacts name until each part moves to the hub.

**Artifacts:** [quest_ai_runner/intelligence](../../quest_ai_runner/intelligence); [quest_ai_runner/body](../../quest_ai_runner/body); [quest_ai_runner/consciousness](../../quest_ai_runner/consciousness); [quest_ai_runner/world](../../quest_ai_runner/world)

## Code view

Each solution as a function call: inputs by position, parameters by name, outputs on the left.

```python
search_hits, counts, deleted_count = index_by_meaning(search_input, upsert_input, collection_prefix=collection_prefix, storage=storage, embedder=embedder, per_call=per_call)
spec_selection = spec_selection(request_text, index, model_provider, vector_search, k_lexical=k_lexical, k_vector=k_vector, batch_size=batch_size, max_workers=max_workers, expand=expand, model=model)
assembled_context = search_cards_and_specs(task, stores, spec_index, candidate_pool=candidate_pool, fusion_weights=fusion_weights, gate_thresholds=gate_thresholds, record_kind_ranking=record_kind_ranking, tags=tags, char_budget=char_budget, deadline=deadline)
stored_listing, queued_writes = cache_cards(listing, failed_writes, cache_folder=cache_folder, no_tuning=no_tuning)
recent_records = recall_recent_context(record_input, load_input, file_store=file_store, scope_keys=scope_keys)
```

## Problems and ideals

**Problems**

- **[Unreliable Help With The App](SPECS.md#prob-app-help-unreliable):** Questions about how to use Quest, or what its AI can do for the person, are answered from guesses instead of the product's documentation and actual reach: the AI describes a capability it does not have, or says it cannot do something it can.

## Solutions

### [Index by meaning](SPECS.md#index-by-meaning) ([`index-by-meaning`](SPECS.md#index-by-meaning))

**Purpose:** Helps a person or a run find the card or note they need by meaning, including when they ask in different words.

**Approach:** Embeds each item and ranks stored items by how close their meaning is to the question.

**Application question:** What do you want to find by meaning, and how many results do you want back?

**Out of scope:** Looking up an exact identifier or literal string, which needs keyword or content search, keeping the record of the cards it indexes (persist-cards does that) and choosing which cards a request reads (retrieve-context-within-a-token-budget does that).

- **Problems:**
  - **[Help That Does Not Know The Person](../../quest_ai_runner/body/SPECS.md#qp2):** A general assistant answers from general knowledge. It does not know the person's quests, notes, decisions, past conversations, team or preferences, so its help is plausible but not theirs, and it can state things about their account that are not true.
- **Ideals:**
  - **[Personally Grounded Help](../../quest_ai_runner/body/SPECS.md#qi2):** Every answer and action rests on the person's own goals, material and preferences, and never on another person's.
- **Used by:** [Fit the hub to Quest](../../quest_ai_runner/README.md)
- **Entry call:** `quest_ai_runner.run("index-by-meaning", 'rust release')`
- **Selected implementation:** **[Qdrant-Backed Vector Store](../../quest_ai_runner/intelligence/subconscious/context_retriever/SPECS.md#index-by-meaningqdrant):** Embeds text with a pluggable or local embedder and stores it in one collection keyed by embedding dimension, with a hashed scope field filtered at search time. Sync compares stored fingerprints and re-embeds only changed or missing items, and optional capacity methods count and evict the oldest.
- **Metric:** **[Measure implementations on real cases](../../quest_ai_runner/intelligence/subconscious/context_retriever/SPECS.md#metric-for-index-by-meaning):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.3333), (reference-set-check, 0.3333), (resource-metering, 0.3333)]
  - **Measured by:**
    - **[measurement-harness](../../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)**
    - **[reference-set-check](../../quest_ai_runner/self/measuring_methods/SPECS.md#reference-set-check)**
    - **[resource-metering](../../quest_ai_runner/self/measuring_methods/SPECS.md#resource-metering)**

#### Top implementations of Index by meaning

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | `memory_cosine` | 94% (16 of 17 cases) | free |  |
| 2 | `qdrant_embedded` | 94% (16 of 17 cases) | free |  |

The one in use is chosen at the deciding stage of the cascade (see the leaderboard), which can differ from the latest run ranked here.

**How it is scored:** **[Measure implementations on real cases](../../quest_ai_runner/intelligence/subconscious/context_retriever/SPECS.md#metric-for-index-by-meaning)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### [Select specifications for a request](SPECS.md#spec-selection) ([`spec-selection`](SPECS.md#spec-selection))

**Purpose:** Choose, from an ESOI specification index, the few records a new request concerns and their linked records, so the work starts from the intent that applies.

**Approach:** Select the records an input concerns from a specification index, and return none when no record concerns it.

**Application question:** What are you trying to do, and how widely should the search reach for matching specification records?

**Out of scope:** Building the specification index, reading the chosen records in full, and ranking context cards (retrieve-context-within-a-token-budget does that).

- **Problems:**
  - **[Unreliable Help With The App](SPECS.md#prob-app-help-unreliable):** Questions about how to use Quest, or what its AI can do for the person, are answered from guesses instead of the product's documentation and actual reach: the AI describes a capability it does not have, or says it cannot do something it can.
- **Ideals:**
  - **[Self-Explaining App](../../quest_ai_runner/intelligence/subconscious/context_retriever/SPECS.md#ideal-self-explaining-app):** Any question about how to use the app gets a correct answer from its own documentation, and the AI knows what it can do.
- **Used by:** [Fit the hub to Quest](../../quest_ai_runner/README.md)
- **Entry call:** `esoi spec index --out FILE`
- **Selected implementation:** **[Lexical Vector Gated](../../quest_ai_runner/intelligence/subconscious/context_retriever/SPECS.md#spec-selectionlexical-vector-gated):** Lexical plus vector candidates, then a confidence gate: a clear case is answered from the two searches' agreement and an empty case returns nothing, both with no model call; every other request costs one call that judges the best ``GATE_POOL`` candidates together. Cheaper and faster than judging every request in batches, with the model kept for the requests that need it. With no provider the ambiguous requests return the best fused candidates.
- **Metric:** **[Measure implementations on real cases](../../quest_ai_runner/intelligence/critical_thinking/esoi_application/SPECS.md#metric-for-select-specifications-for-a-request):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.25), (reference-set-check, 0.25), (resource-metering, 0.25), (when-metrics-are-run, 0.25)]
  - **Measured by:**
    - **[measurement-harness](../../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)**
    - **[reference-set-check](../../quest_ai_runner/self/measuring_methods/SPECS.md#reference-set-check)**
    - **[resource-metering](../../quest_ai_runner/self/measuring_methods/SPECS.md#resource-metering)**
    - **[when-metrics-are-run](../../quest_ai_runner/self/measuring_methods/SPECS.md#when-metrics-are-run)**

#### Top implementations of Select specifications for a request

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | `lexical_vector_gated` | score 0.90 (70 of 76 cases) | $0.0005 |  |
| 2 | `lexical_vector` | score 0.82 (56 of 76 cases) | free |  |
| 3 | `lexical_only` | score 0.79 (53 of 76 cases) | free |  |

The one in use is chosen at the deciding stage of the cascade (see the leaderboard), which can differ from the latest run ranked here.

2 more compared; the full list is in the results log.

**How it is scored:** **[Measure implementations on real cases](../../quest_ai_runner/intelligence/critical_thinking/esoi_application/SPECS.md#metric-for-select-specifications-for-a-request)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### [Search cards and specifications together](SPECS.md#search-cards-and-specs) ([`search-cards-and-specs`](SPECS.md#search-cards-and-specs))

**Purpose:** Help each run see the cards and specification records it concerns in one ranked set, and see when no solution covers its request yet.

**Approach:** Select a run's cards and specification records from one combined search, labelled by kind and by source.

**Application question:** What do you want to find in your cards and specification, and how much text may come back?

**Out of scope:** Drafting the wording of a new solution, which a run does when this search reports that none covers the request (apply-changes-to-esoi-specifications does that); its arms use spec-selection for records and retrieve-context-within-a-token-budget for cards.

- **Problems:**
  - **[Unreliable Help With The App](SPECS.md#prob-app-help-unreliable):** Questions about how to use Quest, or what its AI can do for the person, are answered from guesses instead of the product's documentation and actual reach: the AI describes a capability it does not have, or says it cannot do something it can.
- **Ideals:**
  - **[Self-Explaining App](../../quest_ai_runner/intelligence/subconscious/context_retriever/SPECS.md#ideal-self-explaining-app):** Any question about how to use the app gets a correct answer from its own documentation, and the AI knows what it can do.
- **Used by:** [Fit the hub to Quest](../../quest_ai_runner/README.md)
- **Entry call:** No entry declared
- **Selected implementation:** **[Cards, Solutions and Problems Ranked; Intents, Ideals and Metrics Reached Through Links](../../quest_ai_runner/intelligence/subconscious/context_retriever/SPECS.md#search-cards-and-specssolutions_and_problems_with_links):** Cards, solution records and problem records are ranked together. A solution brings its ideals, its metrics and its intent's frame; a problem brings its ideals and its intent. When the best match is a problem or an intent with no solution, the result says "no solution yet" and the run defines one. A quest, being an intent, is reached through the ground-in-intent frame. Built in quest_ai_runner/intelligence/subconscious/context_retriever/unified_search.py (cards from a store through adapters/card_views.py) and reached through the read-only tool search_cards_and_specs beside find_specs; tags filter or boost, off by default.
- **Metric:** **[Measure implementations on real cases](../../quest_ai_runner/intelligence/subconscious/context_retriever/SPECS.md#metric-for-search-cards-and-specifications-together):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.25), (reference-set-check, 0.25), (resource-metering, 0.25), (parent-confirmation, 0.25)]
  - **Measured by:**
    - **[measurement-harness](../../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)**
    - **[reference-set-check](../../quest_ai_runner/self/measuring_methods/SPECS.md#reference-set-check)**
    - **[resource-metering](../../quest_ai_runner/self/measuring_methods/SPECS.md#resource-metering)**
    - **[parent-confirmation](../../quest_ai_runner/self/measuring_methods/SPECS.md#parent-confirmation)**

#### Top implementations of Search cards and specifications together

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Cards, Solutions and Problems Ranked; Intents, Ideals and Metrics Reached Through Links (`solutions_and_problems_with_links`) | 82% (14 of 17 cases) | free | selected |
| 2 | Two Pipelines Side by Side (Today) (`two_pipelines`) | 59% (10 of 17 cases) | free |  |
| 3 | `context_and_specs.broken.keyword_overlap:build` | 24% (4 of 17 cases) | free |  |

**How it is scored:** **[Measure implementations on real cases](../../quest_ai_runner/intelligence/subconscious/context_retriever/SPECS.md#metric-for-search-cards-and-specifications-together)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### [Cache cards](SPECS.md#cache-cards) ([`cache-cards`](SPECS.md#cache-cards))

**Purpose:** Keep an assistant working through a card backend outage by serving the last known listing and holding failed writes for replay.

**Approach:** Serve the last known card listing and hold every failed write for replay whenever the card backend is unreachable.

**Application question:** Where should your assistant keep a copy of your cards so it can keep working when Quest cannot be reached?

**Out of scope:** Storing cards durably or choosing which store holds them (persist-cards does that), and sharing one cache between hosts, since the file cache is single-host.

- **Problems:**
  - **[Contradictory Account State](../quest-holdings-declaration/SPECS.md#prob-account-state-contradicts):** What the AI says about the person's own account (which quests exist, what changed, whether a change ran) is re-derived each turn from whatever slice it read, and a change it made is not read back, so within one session it can report the same state two ways, repeat a change it already made, or propose again what it said was done.
- **Ideals:**
  - **[Consistent Account State](../../quest_ai_runner/body/SPECS.md#ideal-consistent-account-state):** What the AI says about the person's own account is true of the account when it says it, every time in a session.
- **Used by:** [Fit the hub to Quest](../../quest_ai_runner/README.md)
- **Entry call:** `quest_ai_runner.run("cache-cards")`
- **Selected implementation:** **[Durable File Cache](../../quest_ai_runner/body/internal_context/card_store/SPECS.md#cache-cardsfile):** Keeps a listing file and an outbox file in one directory, each written atomically through a temp file, with a lock for threads and swallowed I/O errors.
- **Metric:** **[Measure implementations on real cases](../../quest_ai_runner/intelligence/subconscious/SPECS.md#metric-for-cache-cards):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]
  - **Measured by:**
    - **[measurement-harness](../../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)**
    - **[scripted-check](../../quest_ai_runner/self/measuring_methods/SPECS.md#scripted-check)**

#### Top implementations of Cache cards

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Durable File Cache Under Outage Scenarios (`file_cache`) | 100% (12 of 12 cases) | free |  |
| 2 | In-Process Memory Cache (`memory_cache`) | 100% (12 of 12 cases) | free |  |
| 3 | No-Op Cache (Shipped Default of the Seam) (`null_cache`) | 50% (6 of 12 cases) | free |  |

The one in use is chosen at the deciding stage of the cascade (see the leaderboard), which can differ from the latest run ranked here.

**How it is scored:** **[Measure implementations on real cases](../../quest_ai_runner/intelligence/subconscious/SPECS.md#metric-for-cache-cards)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### [Recall recent context](SPECS.md#recall-recent-context) ([`recall-recent-context`](SPECS.md#recall-recent-context))

**Purpose:** Hands the next turn of a conversation the cards its last turns already found, so a short follow-up needs no restating.

**Approach:** Stores each turn's selected cards under the work item's key and returns the relevant ones at the start of the next turn.

**Application question:** Where should recent turns be remembered, and how many turns and cards should carry into your next message?

**Out of scope:** Finding cards by meaning, and a follow-up that shares no words with the earlier turns it refers to.

- **Problems:**
  - **[Private Data Crossing Scope](../../quest_ai_runner/body/internal_context/SPECS.md#prob-private-data-crosses-scope):** Data from one user, team or quest reaches another one's prompt or store, through retrieval, caches, conversation recall, shared stores or the sources fed to the AI.
- **Ideals:**
  - **[Contained Scope](../../quest_ai_runner/body/internal_context/SPECS.md#ideal-contained-scope):** Data stays inside the user, team and quest it belongs to, on every read and write path.
- **Used by:** [Fit the hub to Quest](../../quest_ai_runner/README.md)
- **Entry call:** `quest_ai_runner.run("recall-recent-context", 'quest-id')`
- **Selected implementation:** **[Lexical-Gated Scoped File Store](../../quest_ai_runner/intelligence/higher_mind/objectives/SPECS.md#recall-recent-contextfile):** Keeps one small JSON file per scope (conversation, work item, global), merges them with the narrowest scope winning, drops records whose scope tags do not match the requested work item, and passes only cards that clear a no-model lexical overlap gate weighted by scope and recency. The immediately previous turn's conversation cards pass automatically on a follow-up.
- **Metric:** **[Measure implementations on real cases](../../quest_ai_runner/intelligence/higher_mind/objectives/SPECS.md#metric-for-recall-recent-context):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.3333), (reference-set-check, 0.3333), (resource-metering, 0.3333)]
  - **Measured by:**
    - **[measurement-harness](../../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)**
    - **[reference-set-check](../../quest_ai_runner/self/measuring_methods/SPECS.md#reference-set-check)**
    - **[resource-metering](../../quest_ai_runner/self/measuring_methods/SPECS.md#resource-metering)**

#### Top implementations of Recall recent context

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | `file_store_filter` | 90% (9 of 10 cases) | free |  |
| 2 | `last_turn` | 60% (6 of 10 cases) | free |  |

The one in use is chosen at the deciding stage of the cascade (see the leaderboard), which can differ from the latest run ranked here.

**How it is scored:** **[Measure implementations on real cases](../../quest_ai_runner/intelligence/higher_mind/objectives/SPECS.md#metric-for-recall-recent-context)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

## One level below

This intent is implemented by the sub-intents and solutions below it; each shows whether it goes deeper. A link to SPECS.md goes to a solution with no page of its own: its full specification, with its implementations, is there.

- **[Index by meaning](SPECS.md#index-by-meaning)**: Helps a person or a run find the card or note they need by meaning, including when they ask in different words.
- **[Select specifications for a request](SPECS.md#spec-selection)**: Choose, from an ESOI specification index, the few records a new request concerns and their linked records, so the work starts from the intent that applies.
- **[Search cards and specifications together](SPECS.md#search-cards-and-specs)**: Help each run see the cards and specification records it concerns in one ranked set, and see when no solution covers its request yet.
- **[Cache cards](SPECS.md#cache-cards)**: Keep an assistant working through a card backend outage by serving the last known listing and holding failed writes for replay.
- **[Recall recent context](SPECS.md#recall-recent-context)**: Hands the next turn of a conversation the cards its last turns already found, so a short follow-up needs no restating.

## Solutions from a library

- [Retrieve context within a token budget](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/subconscious/README.md) (`index-by-meaning`): Cuts a corpus (files, the text of cards, or the turns of a conversation) into units at natural boundaries and returns, for a request, the units that answer it best first within a token budget, or nothing when the request needs no context. Specializes the library `hub`.
- [Retrieve context within a token budget](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/subconscious/README.md) (`spec-selection`): Cuts a corpus (files, the text of cards, or the turns of a conversation) into units at natural boundaries and returns, for a request, the units that answer it best first within a token budget, or nothing when the request needs no context. Specializes the library `hub`.
- [Retrieve context within a token budget](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/subconscious/README.md) (`search-cards-and-specs`): Cuts a corpus (files, the text of cards, or the turns of a conversation) into units at natural boundaries and returns, for a request, the units that answer it best first within a token budget, or nothing when the request needs no context. Specializes the library `hub`.
- [Store and find cards](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/body/README.md) (`cache-cards`): A small store that keeps cards, the hub's own memory unit, and finds them again by words or a tag. Specializes the library `hub`.
- [Remember across requests](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/higher_mind/README.md) (`recall-recent-context`): The retention policy and the recall over the Body's store for one subject, a person or an AI representative: what is kept across requests, for how long, how it is found again and which askers may see it. Specializes the library `hub`.

## Specification files

- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)
- Specifications: [intent.csv](intent.csv), [problems.csv](problems.csv), [ideals.csv](ideals.csv), [solutions.csv](solutions.csv), [implementations.csv](implementations.csv), [metrics.csv](metrics.csv)

*Generated from the CSV files beside this page by `esoi readmes`. Edit the CSV files, not this page.*
