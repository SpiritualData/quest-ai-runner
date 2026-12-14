# Chosen Context

**Vision statement:** The planner reads the material the request concerns, however the request is worded.

Breadcrumb: [Top](../../../../esoi/README.md) > [Intelligence](../../README.md) > [Subconscious](../README.md) > Chosen Context

This sub-intent is an implementation of the solution `choose-the-context` of its parent intent [`subconscious`](../README.md). Opportunities: Which material a planner reads is a retrieval problem with its own alternatives and its own public evidence, which the parent solution does not weigh: lexical, vector and hybrid rankers over a person's cards, files and conversations, a ranker per representative, references that must resolve to current text without failing a turn, and one ranking that holds the cards and the specification records of a repository together so a run also sees when no solution covers its request. Public benchmarks of similar rankers are shown beside the measurements made here.

## How the solutions fit together

Choose The Context gives the request the material a request concerns, however it is worded. Context Retriever ranks the cards, files and conversations and keeps what is confident enough. Index By Meaning finds a card by what it means, so a question phrased differently still reaches it. Spec Selection returns the few specification records that bear on a request. Search Cards And Specs shows the cards and specification records together, and says when no solution covers a problem.

## One level below

This intent is implemented by the sub-intents and solutions below it; each shows whether it goes deeper.

- Context Retriever (solution with no page of its own, its implementations are in this intent's specifications)
- Index By Meaning (solution with no page of its own, its implementations are in this intent's specifications): Helps a person or a run find the card or note they need by meaning, including when they ask in different words.
- Spec Selection (solution with no page of its own, its implementations are in this intent's specifications): Choose, from an ESOI specification index, the few records a new request concerns and their linked records, so the work starts from the intent that applies.
- Search Cards And Specs (solution with no page of its own, its implementations are in this intent's specifications): Help each run see the cards and specification records it concerns in one ranked set, and see when no solution covers its request yet.

## Solutions at a glance

| Solution | Handle | Entry call | Selected implementation | Metric |
|---|---|---|---|---|
| Context Retriever | `context-retriever` | `quest_ai_runner.run("context-retriever", 'What should I work on first this week?')` | Blind text search (`blind_grep`) | Context selection ranking accuracy and card-quality outcome |
| Index By Meaning: Embeds each item and ranks stored items by how close their meaning is to the question. | `index-by-meaning` | `quest_ai_runner.run("index-by-meaning", 'rust release')` | Qdrant-backed vector store (`qdrant`) | Semantic recall and query latency on the synthetic handbook |
| Spec Selection: Select the records an input concerns from a specification index, and return none when no record concerns it. | `spec-selection` | `esoi spec index --out FILE` | Lexical vector gated (`lexical-vector-gated`) | Specification selection pass rate |
| Search Cards And Specs: Select a run's cards and specification records from one combined search, labelled by kind and by source. | `search-cards-and-specs` | no entry declared | Cards, solutions and problems ranked; intents, ideals and metrics reached through links (`solutions_and_problems_with_links`) | Mixed card and specification selection, with both existing selection metrics held |

### Top implementations of Context Retriever

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | BM25 and dense fused by reciprocal rank (hub) (`hub_hybrid_rrf`) | score 0.72 (114 of 185 cases) | $0.0013 |  |
| 2 | Fielded BM25 over title, path and body (hub) (`hub_bm25_fielded`) | score 0.69 (105 of 185 cases) | $0.0013 |  |
| 3 | Dense retrieval with the local bge-small embedder (hub) (`hub_dense_bge_small`) | score 0.66 (97 of 185 cases) | $0.0017 |  |
| 17 | Blind text search (`blind_grep`) | score 0.35 (67 of 738 cases) | $0.0250 | selected |

The one in use is chosen at the deciding stage of the cascade (see the leaderboard), which can differ from the latest run ranked here.

15 more compared; the full list is in the results log.

**How it is scored:** Context selection ranking accuracy and card-quality outcome. One balanced number per arm (accuracy, cost and time, with weights fixed before any arm was scored in esoi.toml [balance.context_selection]) that BUILDS ON the hub's metrics and does not re-run them: the hub's context_retrieval metric (file, topic, orientation and no-context requests over the pinned corpus, with the hub's cases and scorer) and, as its own solution, the hub's cards_from_files metric (building a store from source files), each at the share esoi.toml [builds_on.context_selection.*] states.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### Top implementations of Index By Meaning

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | `memory_cosine` | 94% (16 of 17 cases) | free |  |
| 2 | `qdrant_embedded` | 94% (16 of 17 cases) | free |  |

The one in use is chosen at the deciding stage of the cascade (see the leaderboard), which can differ from the latest run ranked here.

**How it is scored:** Semantic recall and query latency on the synthetic handbook. Labelled card in the top three over the questions (most of them paraphrases) on the synthetic handbook, live embedded QdrantVectorStore, and query latency (p50 and p95 milliseconds, each within the cap written in the case data) at a fixed corpus size with deterministic filler cards; the query is embedded by the model for real Read in this direction: raise recall of the labelled item within the first few results, hold query latency inside an interactive budget at a fixed corpus size, and avoid re-embedding unchanged items.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### Top implementations of Spec Selection

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | `lexical_vector_gated` | score 0.90 (70 of 76 cases) | $0.0005 |  |
| 2 | `lexical_vector` | score 0.82 (56 of 76 cases) | free |  |
| 3 | `lexical_only` | score 0.79 (53 of 76 cases) | free |  |

The one in use is chosen at the deciding stage of the cascade (see the leaderboard), which can differ from the latest run ranked here.

2 more compared; the full list is in the results log.

**How it is scored:** Specification selection pass rate. Measures whether a request is answered with the records it concerns (and with nothing when no record concerns it) without returning a crowd, over the real index of the ESOI repository's records, with a real cheap-model judge and a real local vector search.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### Top implementations of Search Cards And Specs

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Cards, solutions and problems ranked; intents, ideals and metrics reached through links (`solutions_and_problems_with_links`) | 82% (14 of 17 cases) | free | selected |
| 2 | Two pipelines side by side (today) (`two_pipelines`) | 59% (10 of 17 cases) | free |  |
| 3 | `context_and_specs.broken.keyword_overlap:build` | 24% (4 of 17 cases) | free |  |

**How it is scored:** Mixed card and specification selection, with both existing selection metrics held. Measures whether one search puts the right cards and the right records in view together.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

## Solutions from a library

- [Context Retriever](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/subconscious/README.md) (`context-retriever`): Cuts a corpus (files, the text of cards, or the turns of a conversation) into units at natural boundaries and returns, for a request, the units that answer it best first within a token budget, or nothing when the request needs no context. Adopted from the library `hub`.
- [Context Retriever](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/subconscious/README.md) (`index-by-meaning`): Cuts a corpus (files, the text of cards, or the turns of a conversation) into units at natural boundaries and returns, for a request, the units that answer it best first within a token budget, or nothing when the request needs no context. Specializes the library `hub`.
- [Context Retriever](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/subconscious/README.md) (`spec-selection`): Cuts a corpus (files, the text of cards, or the turns of a conversation) into units at natural boundaries and returns, for a request, the units that answer it best first within a token budget, or nothing when the request needs no context. Specializes the library `hub`.
- [Context Retriever](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/subconscious/README.md) (`search-cards-and-specs`): Cuts a corpus (files, the text of cards, or the turns of a conversation) into units at natural boundaries and returns, for a request, the units that answer it best first within a token budget, or nothing when the request needs no context. Specializes the library `hub`.

## Problems and ideals

**Problems**

- Unreliable Help With The App (`prob-app-help-unreliable`): Questions about how to use Quest, or what its AI can do for the person, are answered from guesses instead of the product's documentation and actual reach: the AI describes a capability it does not have, or says it cannot do something it can.

**Ideals**

- Self-Explaining App (`ideal-self-explaining-app`): Any question about how to use the app gets a correct answer from its own documentation, and the AI knows what it can do.

## Metrics and their leaders

- Context selection ranking accuracy and card-quality outcome (`metric-select-context`): One balanced number per arm (accuracy, cost and time, with weights fixed before any arm was scored in esoi.toml [balance.context_selection]) that BUILDS ON the hub's metrics and does not re-run them: the hub's context_retrieval metric (file, topic, orientation and no-context requests over the pinned corpus, with the hub's cases and scorer) and, as its own solution, the hub's cards_from_files metric (building a store from source files), each at the share esoi.toml [builds_on.context_selection.*] states. An arm named hub_<x> IS the hub's arm <x> and reuses the hub's recorded per-case results while they are current (same arm, same cases digest, unchanged code); any other arm is run through the hub's own scorer by evaluation/components/context_selection/foundation_adapter.py; a stale hub result is never mixed in, so a new hub case kind or a scorer fix reaches this number the next time it is run. QAR keeps no copy of those cases or scorers. What QAR adds is what only QAR can measure: when the private dataset named by QAR_PRIVATE_CONTEXT_DATASET is present, real inputs with labelled candidate items (QAR_PRIVATE_CONTEXT_DATASET may name several folders separated by the path separator, each loaded when it holds cases; items carry source, author, channel, recency, quest-relation and quest-title metadata that is rendered at the start of the item's card, items with a path are given that path in the throwaway corpus, and the request's quest and goal titles lead the task text; scored as an arm's cards over the case's own items; accuracy is the harmonic mean of needed-item recall and one minus noise; the size of what is selected is charged as cost; the row note also reports edit_recall, the share of needed edit-target items selected, and cross_quest_recall, the share of needed items from outside the request's own quest or goal selected, so a selector that fences items by quest scope scores 0 there). The real inputs carry the share the hub's metrics leave (about a third) and follow the dataset manifest's proportions of self-contained, single-item and several-item needs. Reading the candidate items from the Quest server is source access: metered per request, priced at the constants of [balance.context_selection.source_access], and bounded by gates (no full scan of a source, a per-request read budget, nothing read outside the Quest scope) that may tighten the hub's and never loosen them (esoi rule S47). Cost is model dollars plus a store charge that grows with the share of the card limit the arm's store fills. Every arm makes zero model calls. A row states in its details how many cases of each source were present, never case text, and its cases digest covers the private files when present (private:absent otherwise). Outcome arm (evaluation/components/card_quality): after cards are learned from three finished tasks, a new query selects the right collection with its references resolved fresh, without spraying every card or leaking an unrelated one. Second outcome arm (evaluation/components/claude_code_ab): does the warm hint help an agent find the file? Claude Code with the hint against Claude Code alone, on the same which-file tasks; the offline arm scores what the hint would contain Read in this direction: raise the rate at which the right file or card is ranked first and within the first few, lower the tokens spent on context, keep unrelated cards out, and keep the rendered view stable between identical selections so prompt caches hold. On the grown task set the hybrid ties the keyword arm alone on strict top 3 and the vector arm adds recall only past the third card, never rank, so a tie is not a win. The embedder is the small local one and the tasks are synthetic; whether the hint helps an agent (the claude_code_ab live arms) is unmeasured.: leader `hub_hybrid_rrf`, 114 of 185 cases
- Pointer-resolution safety over offline cases (`metric-resolve-references`): offline cases: built-in note and file resolvers, consumer resolvers (object and callable, override), unresolved-pointer lines for every type, one failing resolver costs nothing else, abridged summaries, character budget, item cap, pointer only for files Consumer data layers are scripted fakes.: leader `card_resolvers`, 16 of 16 cases
- Mixed card and specification selection, with both existing selection metrics held (`metric-search-cards-and-specs`): Measures whether one search puts the right cards and the right records in view together. Runs on a combined labelled set of requests and on the existing context_selection and spec_selection cases as its two halves, so a merged pipeline is compared with the two separate ones on the same cases. The combined set is evaluation/components/context_and_specs (generic fixture cards beside the spec_selection fixture index, with a problem and an intent that no solution serves and a fixture tag), with three kinds of request: ones whose right answer mixes a source (a file, a note, a conversation) and the solution, problem or metric it served; ones whose best match is a problem or an intent with no solution yet, labelled with that record and "no solution yet"; and ones that match only an ideal or a metric, labelled with the record a link should bring. The mixed set also holds a card alone, a solution alone, a runbook, a file with a failing metric, paraphrases, a past conversation, a change named by a tag (R3), two overlapping solutions (R1), an unrelated request, a note with its problem and an implementation's name; an ambiguous request is live only. The offline arms call no model. The merged arm runs on the two halves as esoi run spec_selection --impl solutions_and_problems_with_links and esoi run context_selection --impl solutions_and_problems_with_links, free arms only, compared with the best free arm already recorded there (lexical_vector and hybrid_union or idf_docstrings); the gated paid spec arm is not re-run for it.: leader `solutions_and_problems_with_links`, 14 of 17 cases
- Semantic recall and query latency on the synthetic handbook (`metric-index-by-meaning`): Labelled card in the top three over the questions (most of them paraphrases) on the synthetic handbook, live embedded QdrantVectorStore, and query latency (p50 and p95 milliseconds, each within the cap written in the case data) at a fixed corpus size with deterministic filler cards; the query is embedded by the model for real Read in this direction: raise recall of the labelled item within the first few results, hold query latency inside an interactive budget at a fixed corpus size, and avoid re-embedding unchanged items. The embedder is the local bge-small, not the deployed one, and latency is of the embedded local store on this host, not a Qdrant server over a network.: leader `memory_cosine`, 16 of 17 cases

## Where to go next

- Parent intent: [Subconscious](../README.md)
- Repository: [top README](../../../../README.md)
- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)
- Specifications: [intent.csv](intent.csv), [problems.csv](problems.csv), [ideals.csv](ideals.csv), [solutions.csv](solutions.csv), [implementations.csv](implementations.csv), [metrics.csv](metrics.csv)

---

## The full specifications

### Problems

- Unreliable Help With The App (`prob-app-help-unreliable`): Questions about how to use Quest, or what its AI can do for the person, are answered from guesses instead of the product's documentation and actual reach: the AI describes a capability it does not have, or says it cannot do something it can.

### Ideals

- Self-Explaining App (`ideal-self-explaining-app`): Any question about how to use the app gets a correct answer from its own documentation, and the AI knows what it can do.

### Solutions

| Solution | Handle | Selected | Metric |
|---|---|---|---|
| Context Retriever | `context-retriever` | Blind text search (`blind_grep`) | Context selection ranking accuracy and card-quality outcome |
| Index By Meaning: Embeds each item and ranks stored items by how close their meaning is to the question. | `index-by-meaning` | Qdrant-backed vector store (`qdrant`) | Semantic recall and query latency on the synthetic handbook |
| Spec Selection: Select the records an input concerns from a specification index, and return none when no record concerns it. | `spec-selection` | Lexical vector gated (`lexical-vector-gated`) | Specification selection pass rate |
| Search Cards And Specs: Select a run's cards and specification records from one combined search, labelled by kind and by source. | `search-cards-and-specs` | Cards, solutions and problems ranked; intents, ideals and metrics reached through links (`solutions_and_problems_with_links`) | Mixed card and specification selection, with both existing selection metrics held |

### Implementations

| Implementation | Handle | Where | Sub-intent |
|---|---|---|---|
| Lexical TF-IDF, optional vector search, parallel batched model judging | `spec-selection:lexical-vector-llm` | [quest_ai_runner/intelligence/critical_thinking/esoi_application/spec_selection.py](../../critical_thinking/esoi_application/spec_selection.py) |  |
| Lexical top few only | `spec-selection:lexical-only` | [quest_ai_runner/intelligence/critical_thinking/esoi_application/spec_selection.py](../../critical_thinking/esoi_application/spec_selection.py) |  |
| Lexical vector gated | `spec-selection:lexical-vector-gated` | [quest_ai_runner/intelligence/critical_thinking/esoi_application/spec_selection.py](../../critical_thinking/esoi_application/spec_selection.py) |  |
| Rarity-weighted overlap for one quest's milestones | `spec-selection:quest-records-idf` | [quest_ai_runner/intelligence/critical_thinking/esoi_application/spec_selection.py](../../critical_thinking/esoi_application/spec_selection.py) |  |
| Field-weighted keyword arm | `context-retriever:idf_docstrings` | [evaluation/components/context_selection/impls/idf_docstrings.py](../../../../evaluation/components/context_selection/impls/idf_docstrings.py) |  |
| Docstring ablation of the keyword arm | `context-retriever:idf_paths_only` | [evaluation/components/context_selection/impls/idf_paths_only.py](../../../../evaluation/components/context_selection/impls/idf_paths_only.py) |  |
| Blind text search | `context-retriever:blind_grep` | [quest_ai_runner/intelligence/subconscious/context_retriever/retrieval_assembler.py](retrieval_assembler.py) |  |
| Plain cosine semantic baseline | `context-retriever:vector_bge_small` | [evaluation/components/context_selection/impls/vector_bge_small.py](../../../../evaluation/components/context_selection/impls/vector_bge_small.py) |  |
| Keyword plus vector fusion (measured live class) | `context-retriever:hybrid_union` | [evaluation/components/context_selection/impls/hybrid_union.py](../../../../evaluation/components/context_selection/impls/hybrid_union.py) |  |
| Card-file keyword store | `context-retriever:file` | [quest_ai_runner/body/internal_context/card_store/file_context_store.py](../../../body/internal_context/card_store/file_context_store.py) |  |
| Semantic card retrieval | `context-retriever:vector` | [quest_ai_runner/intelligence/subconscious/context_retriever/vector_context_assembler.py](vector_context_assembler.py) |  |
| Parallel keyword and vector fusion | `context-retriever:hybrid` | [quest_ai_runner/intelligence/subconscious/context_retriever/hybrid_context_assembler.py](hybrid_context_assembler.py) |  |
| Exact-content BM25 arm | `context-retriever:bm25` | [quest_ai_runner/intelligence/subconscious/context_retriever/bm25_content_store.py](bm25_content_store.py) |  |
| Per-agent preference wrapper | `context-retriever:rep` | [quest_ai_runner/intelligence/subconscious/context_retriever/rep_context_assembler.py](rep_context_assembler.py) |  |
| Ordered assembler composition | `context-retriever:composite` | [quest_ai_runner/body/configuration/config_assembler.py](../../../body/configuration/config_assembler.py) |  |
| Seeded keyword card-quality arm | `context-retriever:seeded_keyword_store` | [evaluation/components/card_quality/impls/seeded_keyword_store.py](../../../../evaluation/components/card_quality/impls/seeded_keyword_store.py) |  |
| Open-gate ablation of the card-quality arm | `context-retriever:seeded_keyword_open` | [evaluation/components/card_quality/impls/seeded_keyword_open.py](../../../../evaluation/components/card_quality/impls/seeded_keyword_open.py) |  |
| Live learner plus hybrid store arm | `context-retriever:live_updater_hybrid` | [evaluation/components/card_quality/impls/live_updater_hybrid.py](../../../../evaluation/components/card_quality/impls/live_updater_hybrid.py) |  |
| Offline warm-hint builder | `context-retriever:idf_hint` | [evaluation/components/claude_code_ab/impls/idf_hint.py](../../../../evaluation/components/claude_code_ab/impls/idf_hint.py) |  |
| Agent without hint | `context-retriever:cold_claude` | [evaluation/components/claude_code_ab/impls/cold_claude.py](../../../../evaluation/components/claude_code_ab/impls/cold_claude.py) |  |
| Agent with hint | `context-retriever:warm_claude` | [evaluation/components/claude_code_ab/impls/warm_claude.py](../../../../evaluation/components/claude_code_ab/impls/warm_claude.py) |  |
| Two pipelines side by side (today) | `search-cards-and-specs:two_pipelines` | [quest_ai_runner/intelligence/subconscious/context_retriever/unified_search.py](unified_search.py) |  |
| Every record kind ranked beside cards (planned) | `search-cards-and-specs:every_record_a_view` |  |  |
| Cards, solutions and problems ranked; intents, ideals and metrics reached through links | `search-cards-and-specs:solutions_and_problems_with_links` | [quest_ai_runner/intelligence/subconscious/context_retriever/unified_search.py](unified_search.py) |  |
| The hub's per-file card arm | `context-retriever:hub_per_file_symbols` | [evaluation/components/context_selection/impls/hub_per_file_symbols.py](../../../../evaluation/components/context_selection/impls/hub_per_file_symbols.py) |  |
| One card per folder, from the hub's card helpers | `context-retriever:hub_folder_cards` | [evaluation/components/context_selection/impls/hub_folder_cards.py](../../../../evaluation/components/context_selection/impls/hub_folder_cards.py) |  |
| Qdrant-backed vector store | `index-by-meaning:qdrant` | [quest_ai_runner/body/internal_context/card_store/qdrant_vector_store.py](../../../body/internal_context/card_store/qdrant_vector_store.py) |  |
| BM25 over unit bodies (hub) | `context-retriever:hub_bm25_body` | [evaluation/components/context_selection/impls/hub_bm25_body.py](../../../../evaluation/components/context_selection/impls/hub_bm25_body.py) |  |
| Fielded BM25 over title, path and body (hub) | `context-retriever:hub_bm25_fielded` | [evaluation/components/context_selection/impls/hub_bm25_fielded.py](../../../../evaluation/components/context_selection/impls/hub_bm25_fielded.py) |  |
| BM25 over whole files (hub) | `context-retriever:hub_bm25_whole_files` | [evaluation/components/context_selection/impls/hub_bm25_whole_files.py](../../../../evaluation/components/context_selection/impls/hub_bm25_whole_files.py) |  |
| Dense retrieval with the local bge-small embedder (hub) | `context-retriever:hub_dense_bge_small` | [evaluation/components/context_selection/impls/hub_dense_bge_small.py](../../../../evaluation/components/context_selection/impls/hub_dense_bge_small.py) |  |
| Latent semantic indexing (hub) | `context-retriever:hub_lsi` | [evaluation/components/context_selection/impls/hub_lsi.py](../../../../evaluation/components/context_selection/impls/hub_lsi.py) |  |
| BM25 and dense fused by reciprocal rank (hub) | `context-retriever:hub_hybrid_rrf` | [evaluation/components/context_selection/impls/hub_hybrid_rrf.py](../../../../evaluation/components/context_selection/impls/hub_hybrid_rrf.py) |  |
| Hybrid reranked by weighted features and priors (hub) | `context-retriever:hub_feature_rerank` | [quest_ai_runner/intelligence/subconscious/context_retriever/retrieval_assembler.py](retrieval_assembler.py) |  |
| Feature rerank without link and co-change priors (hub) | `context-retriever:hub_feature_rerank_no_priors` | [evaluation/components/context_selection/impls/hub_feature_rerank_no_priors.py](../../../../evaluation/components/context_selection/impls/hub_feature_rerank_no_priors.py) |  |
| Hybrid that returns nothing when the corpus does not answer (hub) | `context-retriever:hub_abstaining_hybrid` | [evaluation/components/context_selection/impls/hub_abstaining_hybrid.py](../../../../evaluation/components/context_selection/impls/hub_abstaining_hybrid.py) |  |
| Hybrid reranked by a model trained on past commits (repository) or on earlier private cases (hub) | `context-retriever:hub_learned_rerank` | [evaluation/components/context_selection/impls/hub_learned_rerank.py](../../../../evaluation/components/context_selection/impls/hub_learned_rerank.py) |  |
| Learned reranker that returns nothing when the corpus does not answer (hub) | `context-retriever:hub_abstaining_learned` | [evaluation/components/context_selection/impls/hub_abstaining_learned.py](../../../../evaluation/components/context_selection/impls/hub_abstaining_learned.py) |  |

### Metrics

- Context selection ranking accuracy and card-quality outcome (`metric-select-context`): One balanced number per arm (accuracy, cost and time, with weights fixed before any arm was scored in esoi.toml [balance.context_selection]) that BUILDS ON the hub's metrics and does not re-run them: the hub's context_retrieval metric (file, topic, orientation and no-context requests over the pinned corpus, with the hub's cases and scorer) and, as its own solution, the hub's cards_from_files metric (building a store from source files), each at the share esoi.toml [builds_on.context_selection.*] states. An arm named hub_<x> IS the hub's arm <x> and reuses the hub's recorded per-case results while they are current (same arm, same cases digest, unchanged code); any other arm is run through the hub's own scorer by evaluation/components/context_selection/foundation_adapter.py; a stale hub result is never mixed in, so a new hub case kind or a scorer fix reaches this number the next time it is run. QAR keeps no copy of those cases or scorers. What QAR adds is what only QAR can measure: when the private dataset named by QAR_PRIVATE_CONTEXT_DATASET is present, real inputs with labelled candidate items (QAR_PRIVATE_CONTEXT_DATASET may name several folders separated by the path separator, each loaded when it holds cases; items carry source, author, channel, recency, quest-relation and quest-title metadata that is rendered at the start of the item's card, items with a path are given that path in the throwaway corpus, and the request's quest and goal titles lead the task text; scored as an arm's cards over the case's own items; accuracy is the harmonic mean of needed-item recall and one minus noise; the size of what is selected is charged as cost; the row note also reports edit_recall, the share of needed edit-target items selected, and cross_quest_recall, the share of needed items from outside the request's own quest or goal selected, so a selector that fences items by quest scope scores 0 there). The real inputs carry the share the hub's metrics leave (about a third) and follow the dataset manifest's proportions of self-contained, single-item and several-item needs. Reading the candidate items from the Quest server is source access: metered per request, priced at the constants of [balance.context_selection.source_access], and bounded by gates (no full scan of a source, a per-request read budget, nothing read outside the Quest scope) that may tighten the hub's and never loosen them (esoi rule S47). Cost is model dollars plus a store charge that grows with the share of the card limit the arm's store fills. Every arm makes zero model calls. A row states in its details how many cases of each source were present, never case text, and its cases digest covers the private files when present (private:absent otherwise). Outcome arm (evaluation/components/card_quality): after cards are learned from three finished tasks, a new query selects the right collection with its references resolved fresh, without spraying every card or leaking an unrelated one. Second outcome arm (evaluation/components/claude_code_ab): does the warm hint help an agent find the file? Claude Code with the hint against Claude Code alone, on the same which-file tasks; the offline arm scores what the hint would contain Read in this direction: raise the rate at which the right file or card is ranked first and within the first few, lower the tokens spent on context, keep unrelated cards out, and keep the rendered view stable between identical selections so prompt caches hold. On the grown task set the hybrid ties the keyword arm alone on strict top 3 and the vector arm adds recall only past the third card, never rank, so a tie is not a win. The embedder is the small local one and the tasks are synthetic; whether the hint helps an agent (the claude_code_ab live arms) is unmeasured.; `esoi run context_selection --impl hybrid_union; esoi run card_quality --impl seeded_keyword_store; esoi run claude_code_ab --impl idf_hint`
- Pointer-resolution safety over offline cases (`metric-resolve-references`): offline cases: built-in note and file resolvers, consumer resolvers (object and callable, override), unresolved-pointer lines for every type, one failing resolver costs nothing else, abridged summaries, character budget, item cap, pointer only for files Consumer data layers are scripted fakes.; `esoi run resolve_references --impl card_resolvers`
- Mixed card and specification selection, with both existing selection metrics held (`metric-search-cards-and-specs`): Measures whether one search puts the right cards and the right records in view together. Runs on a combined labelled set of requests and on the existing context_selection and spec_selection cases as its two halves, so a merged pipeline is compared with the two separate ones on the same cases. The combined set is evaluation/components/context_and_specs (generic fixture cards beside the spec_selection fixture index, with a problem and an intent that no solution serves and a fixture tag), with three kinds of request: ones whose right answer mixes a source (a file, a note, a conversation) and the solution, problem or metric it served; ones whose best match is a problem or an intent with no solution yet, labelled with that record and "no solution yet"; and ones that match only an ideal or a metric, labelled with the record a link should bring. The mixed set also holds a card alone, a solution alone, a runbook, a file with a failing metric, paraphrases, a past conversation, a change named by a tag (R3), two overlapping solutions (R1), an unrelated request, a note with its problem and an implementation's name; an ambiguous request is live only. The offline arms call no model. The merged arm runs on the two halves as esoi run spec_selection --impl solutions_and_problems_with_links and esoi run context_selection --impl solutions_and_problems_with_links, free arms only, compared with the best free arm already recorded there (lexical_vector and hybrid_union or idf_docstrings); the gated paid spec arm is not re-run for it.; `esoi run context_and_specs --impl solutions_and_problems_with_links; esoi run spec_selection --impl solutions_and_problems_with_links; esoi run context_selection --impl solutions_and_problems_with_links`
- Semantic recall and query latency on the synthetic handbook (`metric-index-by-meaning`): Labelled card in the top three over the questions (most of them paraphrases) on the synthetic handbook, live embedded QdrantVectorStore, and query latency (p50 and p95 milliseconds, each within the cap written in the case data) at a fixed corpus size with deterministic filler cards; the query is embedded by the model for real Read in this direction: raise recall of the labelled item within the first few results, hold query latency inside an interactive budget at a fixed corpus size, and avoid re-embedding unchanged items. The embedder is the local bge-small, not the deployed one, and latency is of the embedded local store on this host, not a Qdrant server over a network.; `esoi run vector_recall --impl qdrant_embedded`


*Generated from the CSV files beside this page by `esoi readmes`. Edit the CSV files, not this page.*
