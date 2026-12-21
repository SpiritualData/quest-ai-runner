# Chosen Context

**Vision statement:** The planner reads the material the request concerns, however the request is worded.

Breadcrumb: [Top](../../../../esoi/README.md) > [Intelligence](../../README.md) > [Subconscious](../README.md) > Chosen Context

This sub-intent is an implementation of the solution `choose-the-context` of its parent intent [`subconscious`](../README.md).

Opportunities: Which material a planner reads is a retrieval problem with its own alternatives and its own public evidence, which the parent solution does not weigh: lexical, vector and hybrid rankers over a person's cards, files and conversations, a ranker per representative, references that must resolve to current text without failing a turn, and one ranking that holds the cards and the specification records of a repository together so a run also sees when no solution covers its request. Public benchmarks of similar rankers are shown beside the measurements made here.

## How the solutions fit together

Choose The Context gives the request the material a request concerns, however it is worded. Context Retriever ranks the cards, files and conversations and keeps what is confident enough. Index By Meaning finds a card by what it means, so a question phrased differently still reaches it. Spec Selection returns the few specification records that bear on a request. Search Cards And Specs shows the cards and specification records together, and says when no solution covers a problem.

## Code view

Each solution as a function call: inputs by position, parameters by name, outputs on the left.

```python
retrieve_context_within_a_token_budget()
search_hits, counts, deleted_count = index_by_meaning(search_input, upsert_input, collection_prefix=collection_prefix, storage=storage, embedder=embedder, per_call=per_call)
spec_selection = spec_selection(request_text, index, model_provider, vector_search, k_lexical=k_lexical, k_vector=k_vector, batch_size=batch_size, max_workers=max_workers, expand=expand, model=model)
assembled_context = search_cards_and_specs(task, stores, spec_index, candidate_pool=candidate_pool, fusion_weights=fusion_weights, gate_thresholds=gate_thresholds, record_kind_ranking=record_kind_ranking, tags=tags, char_budget=char_budget, deadline=deadline)
```

## Problems and ideals

**Problems**

- **[Unreliable Help With The App](SPECS.md#prob-app-help-unreliable):** Questions about how to use Quest, or what its AI can do for the person, are answered from guesses instead of the product's documentation and actual reach: the AI describes a capability it does not have, or says it cannot do something it can.

**Ideals**

- **[Self-Explaining App](SPECS.md#ideal-self-explaining-app):** Any question about how to use the app gets a correct answer from its own documentation, and the AI knows what it can do.

## Solutions

### [Retrieve context within a token budget](SPECS.md#retrieve-context-within-a-token-budget) (`retrieve-context-within-a-token-budget`)

- **Used by:** [Prepare information for the Mind](../../SPECS.md#prepare-information-for-the-mind), [Think critically about a request](../../SPECS.md#think-critically-about-a-request), [Work from the person's quests](../../SPECS.md#quest-intents), [Choose the context](../SPECS.md#choose-the-context)
- **Entry call:** `quest_ai_runner.run("retrieve-context-within-a-token-budget", 'What should I work on first this week?')`
- **Selected implementation:** **[Blind Text Search](SPECS.md#retrieve-context-within-a-token-budgetblind_grep):** Counts how many distinct task tokens appear anywhere in each source file and ranks by that count, with no cards, docstrings or index. It is a real method (how a coding agent finds context with grep) and the one any context layer must beat to justify existing.
- **Metric:** **[Measure implementations on real cases](SPECS.md#metric-for-retrieve-context-within-a-token-budget):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.2), (reference-set-check, 0.2), (resource-metering, 0.2), (real-use-replay, 0.2), (parent-confirmation, 0.2)]
  - **Measured by:**
    - **[measurement-harness](../../../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[reference-set-check](../../../self/measuring_methods/SPECS.md#reference-set-check)**
    - **[resource-metering](../../../self/measuring_methods/SPECS.md#resource-metering)**
    - **[real-use-replay](../../../self/measuring_methods/SPECS.md#real-use-replay)**
    - **[parent-confirmation](../../../self/measuring_methods/SPECS.md#parent-confirmation)**

#### Top implementations of Retrieve context within a token budget

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | BM25 and Dense Fused by Reciprocal Rank (Hub) (`hub_hybrid_rrf`) | score 0.72 (114 of 185 cases) | $0.0013 |  |
| 2 | Fielded BM25 over Title, Path and Body (Hub) (`hub_bm25_fielded`) | score 0.69 (105 of 185 cases) | $0.0013 |  |
| 3 | Dense Retrieval with the Local Bge-Small Embedder (Hub) (`hub_dense_bge_small`) | score 0.66 (97 of 185 cases) | $0.0017 |  |
| 17 | Blind Text Search (`blind_grep`) | score 0.35 (67 of 738 cases) | $0.0250 | selected |

The one in use is chosen at the deciding stage of the cascade (see the leaderboard), which can differ from the latest run ranked here.

15 more compared; the full list is in the results log.

**How it is scored:** **[Measure implementations on real cases](SPECS.md#metric-for-retrieve-context-within-a-token-budget)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### [Index by meaning](SPECS.md#index-by-meaning) (`index-by-meaning`)

**Purpose:** Helps a person or a run find the card or note they need by meaning, including when they ask in different words.

**Approach:** Embeds each item and ranks stored items by how close their meaning is to the question.

**Application question:** What do you want to find by meaning, and how many results do you want back?

**Out of scope:** Looking up an exact identifier or literal string, which needs keyword or content search, keeping the record of the cards it indexes (persist-cards does that) and choosing which cards a request reads (retrieve-context-within-a-token-budget does that).

- **Problems:**
  - **[Help That Does Not Know The Person](../../../body/SPECS.md#qp2):** A general assistant answers from general knowledge. It does not know the person's quests, notes, decisions, past conversations, team or preferences, so its help is plausible but not theirs, and it can state things about their account that are not true.
- **Ideals:**
  - **[Personally Grounded Help](../../../body/SPECS.md#qi2):** Every answer and action rests on the person's own goals, material and preferences, and never on another person's.
- **Used by:** [Choose the context](../SPECS.md#choose-the-context)
- **Entry call:** `quest_ai_runner.run("index-by-meaning", 'rust release')`
- **Selected implementation:** **[Qdrant-Backed Vector Store](SPECS.md#index-by-meaningqdrant):** Embeds text with a pluggable or local embedder and stores it in one collection keyed by embedding dimension, with a hashed scope field filtered at search time. Sync compares stored fingerprints and re-embeds only changed or missing items, and optional capacity methods count and evict the oldest.
- **Metric:** **[Measure implementations on real cases](SPECS.md#metric-for-index-by-meaning):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.3333), (reference-set-check, 0.3333), (resource-metering, 0.3333)]
  - **Measured by:**
    - **[measurement-harness](../../../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[reference-set-check](../../../self/measuring_methods/SPECS.md#reference-set-check)**
    - **[resource-metering](../../../self/measuring_methods/SPECS.md#resource-metering)**

#### Top implementations of Index by meaning

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | `memory_cosine` | 94% (16 of 17 cases) | free |  |
| 2 | `qdrant_embedded` | 94% (16 of 17 cases) | free |  |

The one in use is chosen at the deciding stage of the cascade (see the leaderboard), which can differ from the latest run ranked here.

**How it is scored:** **[Measure implementations on real cases](SPECS.md#metric-for-index-by-meaning)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### [Select specifications for a request](SPECS.md#spec-selection) (`spec-selection`)

**Purpose:** Choose, from an ESOI specification index, the few records a new request concerns and their linked records, so the work starts from the intent that applies.

**Approach:** Select the records an input concerns from a specification index, and return none when no record concerns it.

**Application question:** What are you trying to do, and how widely should the search reach for matching specification records?

**Out of scope:** Building the specification index, reading the chosen records in full, and ranking context cards (retrieve-context-within-a-token-budget does that).

- **Problems:**
  - **[Unreliable Help With The App](SPECS.md#prob-app-help-unreliable):** Questions about how to use Quest, or what its AI can do for the person, are answered from guesses instead of the product's documentation and actual reach: the AI describes a capability it does not have, or says it cannot do something it can.
- **Ideals:**
  - **[Self-Explaining App](SPECS.md#ideal-self-explaining-app):** Any question about how to use the app gets a correct answer from its own documentation, and the AI knows what it can do.
- **Used by:** [Choose the context](../SPECS.md#choose-the-context)
- **Entry call:** `esoi spec index --out FILE`
- **Selected implementation:** **[Lexical Vector Gated](SPECS.md#spec-selectionlexical-vector-gated):** Lexical plus vector candidates, then a confidence gate: a clear case is answered from the two searches' agreement and an empty case returns nothing, both with no model call; every other request costs one call that judges the best ``GATE_POOL`` candidates together. Cheaper and faster than judging every request in batches, with the model kept for the requests that need it. With no provider the ambiguous requests return the best fused candidates.
- **Metric:** **[Measure implementations on real cases](../../critical_thinking/esoi_application/SPECS.md#metric-for-select-specifications-for-a-request):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.25), (reference-set-check, 0.25), (resource-metering, 0.25), (when-metrics-are-run, 0.25)]
  - **Measured by:**
    - **[measurement-harness](../../../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[reference-set-check](../../../self/measuring_methods/SPECS.md#reference-set-check)**
    - **[resource-metering](../../../self/measuring_methods/SPECS.md#resource-metering)**
    - **[when-metrics-are-run](../../../self/measuring_methods/SPECS.md#when-metrics-are-run)**

#### Top implementations of Select specifications for a request

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | `lexical_vector_gated` | score 0.90 (70 of 76 cases) | $0.0005 |  |
| 2 | `lexical_vector` | score 0.82 (56 of 76 cases) | free |  |
| 3 | `lexical_only` | score 0.79 (53 of 76 cases) | free |  |

The one in use is chosen at the deciding stage of the cascade (see the leaderboard), which can differ from the latest run ranked here.

2 more compared; the full list is in the results log.

**How it is scored:** **[Measure implementations on real cases](../../critical_thinking/esoi_application/SPECS.md#metric-for-select-specifications-for-a-request)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### [Search cards and specifications together](SPECS.md#search-cards-and-specs) (`search-cards-and-specs`)

**Purpose:** Help each run see the cards and specification records it concerns in one ranked set, and see when no solution covers its request yet.

**Approach:** Select a run's cards and specification records from one combined search, labelled by kind and by source.

**Application question:** What do you want to find in your cards and specification, and how much text may come back?

**Out of scope:** Drafting the wording of a new solution, which a run does when this search reports that none covers the request (apply-changes-to-esoi-specifications does that); its arms use spec-selection for records and retrieve-context-within-a-token-budget for cards.

- **Problems:**
  - **[Unreliable Help With The App](SPECS.md#prob-app-help-unreliable):** Questions about how to use Quest, or what its AI can do for the person, are answered from guesses instead of the product's documentation and actual reach: the AI describes a capability it does not have, or says it cannot do something it can.
- **Ideals:**
  - **[Self-Explaining App](SPECS.md#ideal-self-explaining-app):** Any question about how to use the app gets a correct answer from its own documentation, and the AI knows what it can do.
- **Used by:** [Choose the context](../SPECS.md#choose-the-context)
- **Entry call:** No entry declared
- **Selected implementation:** **[Cards, Solutions and Problems Ranked; Intents, Ideals and Metrics Reached Through Links](SPECS.md#search-cards-and-specssolutions_and_problems_with_links):** Cards, solution records and problem records are ranked together. A solution brings its ideals, its metrics and its intent's frame; a problem brings its ideals and its intent. When the best match is a problem or an intent with no solution, the result says "no solution yet" and the run defines one. A quest, being an intent, is reached through the ground-in-intent frame. Built in quest_ai_runner/intelligence/subconscious/context_retriever/unified_search.py (cards from a store through adapters/card_views.py) and reached through the read-only tool search_cards_and_specs beside find_specs; tags filter or boost, off by default.
- **Metric:** **[Measure implementations on real cases](SPECS.md#metric-for-search-cards-and-specifications-together):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.25), (reference-set-check, 0.25), (resource-metering, 0.25), (parent-confirmation, 0.25)]
  - **Measured by:**
    - **[measurement-harness](../../../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[reference-set-check](../../../self/measuring_methods/SPECS.md#reference-set-check)**
    - **[resource-metering](../../../self/measuring_methods/SPECS.md#resource-metering)**
    - **[parent-confirmation](../../../self/measuring_methods/SPECS.md#parent-confirmation)**

#### Top implementations of Search cards and specifications together

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Cards, Solutions and Problems Ranked; Intents, Ideals and Metrics Reached Through Links (`solutions_and_problems_with_links`) | 82% (14 of 17 cases) | free | selected |
| 2 | Two Pipelines Side by Side (Today) (`two_pipelines`) | 59% (10 of 17 cases) | free |  |
| 3 | `context_and_specs.broken.keyword_overlap:build` | 24% (4 of 17 cases) | free |  |

**How it is scored:** **[Measure implementations on real cases](SPECS.md#metric-for-search-cards-and-specifications-together)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

## One level below

This intent is implemented by the sub-intents and solutions below it; each shows whether it goes deeper. A link to SPECS.md goes to a solution with no page of its own: its full specification, with its implementations, is there.

- **[Retrieve context within a token budget](SPECS.md#retrieve-context-within-a-token-budget)**
- **[Index by meaning](SPECS.md#index-by-meaning)**: Helps a person or a run find the card or note they need by meaning, including when they ask in different words.
- **[Select specifications for a request](SPECS.md#spec-selection)**: Choose, from an ESOI specification index, the few records a new request concerns and their linked records, so the work starts from the intent that applies.
- **[Search cards and specifications together](SPECS.md#search-cards-and-specs)**: Help each run see the cards and specification records it concerns in one ranked set, and see when no solution covers its request yet.

## Solutions from a library

- [Retrieve context within a token budget](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/subconscious/README.md) (`retrieve-context-within-a-token-budget`): Cuts a corpus (files, the text of cards, or the turns of a conversation) into units at natural boundaries and returns, for a request, the units that answer it best first within a token budget, or nothing when the request needs no context. Adopted from the library `hub`.
- [Retrieve context within a token budget](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/subconscious/README.md) (`index-by-meaning`): Cuts a corpus (files, the text of cards, or the turns of a conversation) into units at natural boundaries and returns, for a request, the units that answer it best first within a token budget, or nothing when the request needs no context. Specializes the library `hub`.
- [Retrieve context within a token budget](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/subconscious/README.md) (`spec-selection`): Cuts a corpus (files, the text of cards, or the turns of a conversation) into units at natural boundaries and returns, for a request, the units that answer it best first within a token budget, or nothing when the request needs no context. Specializes the library `hub`.
- [Retrieve context within a token budget](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/subconscious/README.md) (`search-cards-and-specs`): Cuts a corpus (files, the text of cards, or the turns of a conversation) into units at natural boundaries and returns, for a request, the units that answer it best first within a token budget, or nothing when the request needs no context. Specializes the library `hub`.

## Metrics

- **[Measure implementations on real cases](SPECS.md#metric-for-give-each-request-the-persons-own-quest-context-resolve-references):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use. (leader `card_resolvers`, 16 of 16 cases)

## Specification files

- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)
- Specifications: [intent.csv](intent.csv), [problems.csv](problems.csv), [ideals.csv](ideals.csv), [solutions.csv](solutions.csv), [implementations.csv](implementations.csv), [metrics.csv](metrics.csv)

*Generated from the CSV files beside this page by `esoi readmes`. Edit the CSV files, not this page.*
