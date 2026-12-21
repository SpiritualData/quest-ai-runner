# Specifications of context_retriever

**Chosen Context**
*Generated from the CSV files in this folder by `esoi check --write-docs` (or `esoi specs pages`). You may edit the fields below, here on GitHub or in an editor: write each field as `**Name**: text`, a list as bullets, a new specification as a `### new` heading with its fields under the kind it belongs to. A field written by a person carries `[human]` inside its bold name (generated; leave it as it is). Then run `esoi specs apply`, which writes your changes into the CSV files; `esoi check` reports a page with changes not yet applied. Lines that start with `>` are generated and are not read back.*

**Go to**: [Overview of this folder](README.md) · Parent intent: [Subconscious](../SPECS.md#subconscious)

## Intent

### context_retriever

<!-- esoi-base: name=4263a71d vision_statement=825d0302 opportunities=f5c05554 solution_coherence=7064aa57 implements=0a967177 uses_solution_ids=6643fd32 artifacts=d13780e8 description=5f118f08 advantages=44c027a0 disadvantages=805d8a75 -->

**Name:** Chosen Context

**Vision statement:** The planner reads the material the request concerns, however the request is worded.

**Opportunities:** Which material a planner reads is a retrieval problem with its own alternatives and its own public evidence, which the parent solution does not weigh: lexical, vector and hybrid rankers over a person's cards, files and conversations, a ranker per representative, references that must resolve to current text without failing a turn, and one ranking that holds the cards and the specification records of a repository together so a run also sees when no solution covers its request. Public benchmarks of similar rankers are shown beside the measurements made here.

**Solution coherence:** Choose The Context gives the request the material a request concerns, however it is worded. Context Retriever ranks the cards, files and conversations and keeps what is confident enough. Index By Meaning finds a card by what it means, so a question phrased differently still reaches it. Spec Selection returns the few specification records that bear on a request. Search Cards And Specs shows the cards and specification records together, and says when no solution covers a problem.

**Implements:** [choose-the-context](../SPECS.md#choose-the-context) (Choose the context)

**Uses solution ids:**
- [quest-context](../../../body/SPECS.md#quest-context) (Give each request the person's own Quest context)

**Artifacts:**
- [quest_ai_runner/intelligence/subconscious/area_context_retriever.py](../area_context_retriever.py)

**Description:** The lane's context assembler, reference resolver, mixed card and specification search and vector index, each handed in as a seat and built on first use; each line delegates to the member that owns it.

**Advantages:** Built; adds nothing before the reply and changes nothing the lane's assembler returns; the members stay separately measured and swappable.

**Disadvantages:** The assembler the lane runs is still chosen in the lane's configuration, not by this arm.

> Not filled in (add a line such as `**Solution diagram:** text` to fill one): Solution diagram.

## Problems

### prob-app-help-unreliable

<!-- esoi-base: name=bf372933 description=0ee58188 who_has_it=b38b36f3 significance=f31251a3 impediment=819d619b workarounds=0fe1baa5 solution_ids=818da98b ideal_ids=11a2e27c parent_problem_ids=4421a273 -->

**Name:** Unreliable Help With The App

**Description:** Questions about how to use Quest, or what its AI can do for the person, are answered from guesses instead of the product's documentation and actual reach: the AI describes a capability it does not have, or says it cannot do something it can.

**Who has it:** New users finding their way around the app, and team members who use only a fraction of its features.

**Significance:** Guiding a person through the app is one of the AI's largest opportunities: a person who cannot find a feature does not use it, and a person told the AI cannot do something often stops asking. In production one person was told about a submission script that does not exist and two others were told AI work was switched off in their settings when the request could have been done.

**Impediment:** A usage question has to be told apart from a request to act; the documentation changes with every release; what the AI can reach differs per person, team and deployment, and a model fills a gap in its prompt with a plausible capability.

**Workarounds:** The product documentation kept current and included in the chat's context; the message router; tool descriptions with when-to-use text; an answer check that flags claims of unexecuted work.

**Solution ids:**
- [quest-context](../../../body/SPECS.md#quest-context) (Give each request the person's own Quest context)
- [spec-selection](#spec-selection) (Select specifications for a request)
- [search-cards-and-specs](#search-cards-and-specs) (Search cards and specifications together)

**Ideal ids:**
- [ideal-self-explaining-app](#ideal-self-explaining-app) (Self-Explaining App)

**Parent problem ids:**
- [QP2](../../../body/SPECS.md#qp2) (Help That Does Not Know The Person)

> Not filled in (add a line such as `**Constraints:** text` to fill one): Constraints.

## Ideals

### ideal-self-explaining-app

<!-- esoi-base: name=ee835a2e principle=f95673d3 state_description=bd077c39 hints_of_measurement=1a2f9982 problem_ids=ba819c74 solution_ids=818da98b parent_ideal_ids=4b361c2b -->

**Name:** Self-Explaining App

**Principle:** Any question about how to use the app gets a correct answer from its own documentation, and the AI knows what it can do.

**State description:** A new user asks how to do something and is shown the way; nobody is told the AI cannot do something it can.

**Hints of measurement:** Usage questions are recognised and answered correctly from the documentation; claims about what the AI can do in the app are true.

**Problem ids:**
- [prob-app-help-unreliable](#prob-app-help-unreliable) (Unreliable Help With The App)

**Solution ids:**
- [quest-context](../../../body/SPECS.md#quest-context) (Give each request the person's own Quest context)
- [spec-selection](#spec-selection) (Select specifications for a request)
- [search-cards-and-specs](#search-cards-and-specs) (Search cards and specifications together)

**Parent ideal ids:**
- [QI2](../../../body/SPECS.md#qi2) (Personally Grounded Help)

## Solutions

> **Solutions of this intent at a glance** (generated)
>
> - [retrieve-context-within-a-token-budget](#retrieve-context-within-a-token-budget) Chosen now: [Blind Text Search](#retrieve-context-within-a-token-budgetblind_grep) (it is the one selected). The metric's leader is [BM25 and Dense Fused by Reciprocal Rank (Hub)](#retrieve-context-within-a-token-budgethub_hybrid_rrf).
> - [index-by-meaning](#index-by-meaning): Embeds each item and ranks stored items by how close their meaning is to the question. Chosen now: [Qdrant-Backed Vector Store](#index-by-meaningqdrant) (it is the one selected).
> - [spec-selection](#spec-selection): Select the records an input concerns from a specification index, and return none when no record concerns it. Chosen now: [Lexical Vector Gated](#spec-selectionlexical-vector-gated) (it is the one selected and it leads the metric, 70 of 76 cases).
> - [search-cards-and-specs](#search-cards-and-specs): Select a run's cards and specification records from one combined search, labelled by kind and by source. Chosen now: [Cards, Solutions and Problems Ranked; Intents, Ideals and Metrics Reached Thr...](#search-cards-and-specssolutions_and_problems_with_links) (it is the one selected and the metric determines it best, 14 of 17 cases).

### retrieve-context-within-a-token-budget

<!-- esoi-base: name=93b37d82 metric_ids=a34a6638 implementations=a4ad0cc2 interface_name=1c0b8b99 selected=695863e2 authoritative_metric_id=a34a6638 adopts=0100df55 -->

> Chosen now: [Blind Text Search](#retrieve-context-within-a-token-budgetblind_grep) (it is the one selected). The metric's leader is [BM25 and Dense Fused by Reciprocal Rank (Hub)](#retrieve-context-within-a-token-budgethub_hybrid_rrf).

**Name:** Retrieve context within a token budget

**Approach:**

**Purpose:**

**Description:**

**Measures of success:**

**Milestones:**

**Metric ids:**
- [metric-select-context](#metric-for-retrieve-context-within-a-token-budget)

**Implementations:**
- [idf_docstrings](#retrieve-context-within-a-token-budgetidf_docstrings) (Field-Weighted Keyword Arm)
- [idf_paths_only](#retrieve-context-within-a-token-budgetidf_paths_only) (Docstring Ablation of the Keyword Arm)
- [blind_grep](#retrieve-context-within-a-token-budgetblind_grep) (Blind Text Search)
- [vector_bge_small](#retrieve-context-within-a-token-budgetvector_bge_small) (Plain Cosine Semantic Baseline)
- [hybrid_union](#retrieve-context-within-a-token-budgethybrid_union) (Keyword Plus Vector Fusion (Measured Live Class))
- [file](#retrieve-context-within-a-token-budgetfile) (Card-File Keyword Store)
- [vector](#retrieve-context-within-a-token-budgetvector) (Semantic Card Retrieval)
- [hybrid](#retrieve-context-within-a-token-budgethybrid) (Parallel Keyword and Vector Fusion)
- [bm25](#retrieve-context-within-a-token-budgetbm25) (Exact-Content BM25 Arm)
- [rep](#retrieve-context-within-a-token-budgetrep) (Per-Agent Preference Wrapper)
- [composite](#retrieve-context-within-a-token-budgetcomposite) (Ordered Assembler Composition)
- [seeded_keyword_store](#retrieve-context-within-a-token-budgetseeded_keyword_store) (Seeded Keyword Card-Quality Arm)
- [seeded_keyword_open](#retrieve-context-within-a-token-budgetseeded_keyword_open) (Open-Gate Ablation of the Card-Quality Arm)
- [live_updater_hybrid](#retrieve-context-within-a-token-budgetlive_updater_hybrid) (Live Learner Plus Hybrid Store Arm)
- [idf_hint](#retrieve-context-within-a-token-budgetidf_hint) (Offline Warm-Hint Builder)
- [cold_claude](#retrieve-context-within-a-token-budgetcold_claude) (Agent Without Hint)
- [warm_claude](#retrieve-context-within-a-token-budgetwarm_claude) (Agent with Hint)
- [hub_per_file_symbols](#retrieve-context-within-a-token-budgethub_per_file_symbols) (The Hub's Per-File Card Arm)
- [hub_folder_cards](#retrieve-context-within-a-token-budgethub_folder_cards) (One Card per Folder, from the Hub's Card Helpers)
- [hub_bm25_body](#retrieve-context-within-a-token-budgethub_bm25_body) (BM25 over Unit Bodies (Hub))
- [hub_bm25_fielded](#retrieve-context-within-a-token-budgethub_bm25_fielded) (Fielded BM25 over Title, Path and Body (Hub))
- [hub_bm25_whole_files](#retrieve-context-within-a-token-budgethub_bm25_whole_files) (BM25 over Whole Files (Hub))
- [hub_dense_bge_small](#retrieve-context-within-a-token-budgethub_dense_bge_small) (Dense Retrieval with the Local Bge-Small Embedder (Hub))
- [hub_lsi](#retrieve-context-within-a-token-budgethub_lsi) (Latent Semantic Indexing (Hub))
- [hub_hybrid_rrf](#retrieve-context-within-a-token-budgethub_hybrid_rrf) (BM25 and Dense Fused by Reciprocal Rank (Hub))
- [hub_feature_rerank](#retrieve-context-within-a-token-budgethub_feature_rerank) (Hybrid Reranked by Weighted Features and Priors (Hub))
- [hub_feature_rerank_no_priors](#retrieve-context-within-a-token-budgethub_feature_rerank_no_priors) (Feature Rerank Without Link and Co-Change Priors (Hub))
- [hub_abstaining_hybrid](#retrieve-context-within-a-token-budgethub_abstaining_hybrid) (Hybrid That Returns Nothing When the Corpus Does Not Answer (Hub))
- [hub_learned_rerank](#retrieve-context-within-a-token-budgethub_learned_rerank) (Hybrid Reranked by a Model Trained on Past Commits (Repository) or on Earlier...)
- [hub_abstaining_learned](#retrieve-context-within-a-token-budgethub_abstaining_learned) (Learned Reranker That Returns Nothing When the Corpus Does Not Answer (Hub))

**Interface name:** ContextSelecting;VectorStore

**Selected:** [blind_grep](#retrieve-context-within-a-token-budgetblind_grep) (Blind Text Search)

**Authoritative metric id:** [metric-select-context](#metric-for-retrieve-context-within-a-token-budget)

**Adopts:** @hub/retrieve-context-within-a-token-budget

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Out of scope:** text` to fill one): Out of scope, Knowledge, Tags, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Problem ids, Ideal ids, Specializes.

### index-by-meaning

<!-- esoi-base: name=0d9d885a approach=a298b2df purpose=7717844d description=8fe3d2b3 out_of_scope=3ac75bb4 measures_of_success=23a43eb3 milestones=0ec92cca knowledge=6acc11b7 parameters=0d6caeab inputs=03e81e0f outputs=ec54d7a4 effects=f52da7dd usage_notes=94b62295 application_question=8656b43e problem_ids=4421a273 ideal_ids=4b361c2b metric_ids=8dcb4f31 implementations=cfc35d18 interface_name=c547afb8 selected=cfc35d18 authoritative_metric_id=8dcb4f31 specializes=0100df55 milestones_sentence=19263dbf -->

> Chosen now: [Qdrant-Backed Vector Store](#index-by-meaningqdrant) (it is the one selected).

**Name:** Index by meaning

**Approach:** Embeds each item and ranks stored items by how close their meaning is to the question.

**Purpose:** Helps a person or a run find the card or note they need by meaning, including when they ask in different words.

**Description:** A card is found by what it means, however the question is worded.

**Out of scope:** Looking up an exact identifier or literal string, which needs keyword or content search, keeping the record of the cards it indexes (persist-cards does that) and choosing which cards a request reads (retrieve-context-within-a-token-budget does that).

**Measures of success:** The labelled card is among the first few results for most questions, mostly paraphrases, and median and tail latency stay under the interactive caps at the stated corpus size.

**Milestones:**
- labelled-card-among [metric=metric-index-by-meaning@tier-3]
  - **Sentence:** The labelled card is among the first three results for most questions, and median and tail query latency stay under the interactive caps at a fixed corpus size, measured against a Qdrant server.

**Knowledge:** Embedding only the start of a long item loses facts near its end, an incident pinned by a failing case. Latency of an embedded local store is not the latency of a networked server, and the local embedder is smaller than the deployed one. Multi-tenant isolation by payload filter is preferred over a collection per tenant.

**Parameters:** collection_prefix (collection prefix), storage (storage path or server url), embedder (embedder and vector size), per_call (per-call scope and number of results)

**Inputs:** search_input (a query string and optional scope for search), upsert_input (item dictionaries with id, text, payload and fingerprint for upsert and sync)

**Outputs:** search_hits (ranked hits with id, score, text and payload for search), counts (counts for sync and count), deleted_count (the number deleted for eviction)

**Effects:** write_points (writes embedded points to the collection and re-embeds only items whose fingerprint changed), never_raises (never raises, returning empty or zero on error)

**Usage notes:** Call sync on every run to keep the index fresh, pass a scope so private points stay private, and treat unscoped points as shared. Add a second store by implementing the protocol.

**Application question:** What do you want to find by meaning, and how many results do you want back?

**Problem ids:**
- [QP2](../../../body/SPECS.md#qp2) (Help That Does Not Know The Person)

**Ideal ids:**
- [QI2](../../../body/SPECS.md#qi2) (Personally Grounded Help)

**Metric ids:**
- [metric-index-by-meaning](#metric-for-index-by-meaning)

**Implementations:**
- [qdrant](#index-by-meaningqdrant) (Qdrant-Backed Vector Store)

**Interface name:** MeaningIndexing

**Selected:** [qdrant](#index-by-meaningqdrant) (Qdrant-Backed Vector Store)

**Authoritative metric id:** [metric-index-by-meaning](#metric-for-index-by-meaning)

**Specializes:** @hub/retrieve-context-within-a-token-budget

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Tags:** text` to fill one): Tags, Adopts.

### spec-selection

<!-- esoi-base: name=4a032206 approach=72a4b314 purpose=8fddd66f description=6d62ef8d out_of_scope=467ebce4 measures_of_success=b0cf1122 milestones=a92e45eb knowledge=25406145 parameters=4be1b928 inputs=82b99309 outputs=d166182f effects=34ac1417 usage_notes=a84e9b70 application_question=b1a4f385 problem_ids=ba819c74 ideal_ids=11a2e27c metric_ids=38ca078b implementations=a0d0c561 interface_name=68e876b9 selected=969b3a17 authoritative_metric_id=38ca078b specializes=0100df55 milestones_sentence=b302b610 -->

> Chosen now: [Lexical Vector Gated](#spec-selectionlexical-vector-gated) (it is the one selected and it leads the metric, 70 of 76 cases).

**Name:** Select specifications for a request

**Approach:** Select the records an input concerns from a specification index, and return none when no record concerns it.

**Purpose:** Choose, from an ESOI specification index, the few records a new request concerns and their linked records, so the work starts from the intent that applies.

**Description:** The few specification records a request concerns are the ones in view.

**Out of scope:** Building the specification index, reading the chosen records in full, and ranking context cards (retrieve-context-within-a-token-budget does that).

**Measures of success:** On labelled inputs every expected record is selected; a failed vector or model call never removes a candidate; calls equal batches. Standing conditions: The records an input concerns are selected from the whole tree in one model call's latency, with no invented ids and no loss when a call fails.

**Milestones:**
- labelled-requests-passed [metric=metric-spec-selection@tier-4]
  - **Sentence:** Labelled requests passed by the gated lexical and vector arm: 76 of 76, with every expected record present and no more than the ceiling returned.

**Knowledge:** The ESOI specification index (version 1 JSON: entries, weighted terms, document frequencies); TF-IDF and reciprocal rank fusion; parallel batched LLM selection as in the card filter.

**Parameters:** k_lexical (k_lexical), k_vector (k_vector), batch_size (batch_size), max_workers (max_workers), expand (expand), model (model)

**Inputs:** request_text (the request text), index (the loaded index), model_provider (an optional model provider), vector_search (an optional vector search callable returning entry ids)

**Outputs:** spec_selection (a SpecSelection: ids best first then linked ids, the candidates shown to the model, which source proposed each, the number of calls and failed batches)

**Effects:** model_calls (one cheap model call per batch of candidates; none without a provider)

**Usage notes:** Load the index with load_spec_index (write it with `esoi spec index --out FILE`; its digest says when it is stale), pass the run's provider and the consumer's own vector search over the same entries, then read in full only the returned ids.

**Application question:** What are you trying to do, and how widely should the search reach for matching specification records?

**Problem ids:**
- [prob-app-help-unreliable](#prob-app-help-unreliable) (Unreliable Help With The App)

**Ideal ids:**
- [ideal-self-explaining-app](#ideal-self-explaining-app) (Self-Explaining App)

**Metric ids:**
- [metric-spec-selection](../../critical_thinking/esoi_application/SPECS.md#metric-for-select-specifications-for-a-request)

**Implementations:**
- [lexical-vector-llm](#spec-selectionlexical-vector-llm) (Lexical TF-IDF, Optional Vector Search, Parallel Batched Model Judging)
- [lexical-only](#spec-selectionlexical-only) (Lexical Top Few Only)
- [lexical-vector-gated](#spec-selectionlexical-vector-gated) (Lexical Vector Gated)
- [quest-records-idf](#spec-selectionquest-records-idf) (Rarity-Weighted Overlap for One Quest's Milestones)

**Interface name:** select_specs

**Selected:** [lexical-vector-gated](#spec-selectionlexical-vector-gated) (Lexical Vector Gated)

**Authoritative metric id:** [metric-spec-selection](../../critical_thinking/esoi_application/SPECS.md#metric-for-select-specifications-for-a-request)

**Specializes:** @hub/retrieve-context-within-a-token-budget

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Tags:** text` to fill one): Tags, Adopts.

### search-cards-and-specs

<!-- esoi-base: name=31889031 approach=572ce00f purpose=51aa0a8a description=4c70ae34 out_of_scope=4ed17e24 measures_of_success=00c7119a milestones=6766e83c knowledge=1e9fd727 parameters=389c09fe inputs=03471040 outputs=5af37dae effects=b8cf0a85 usage_notes=9e0fb827 application_question=4e845b7e problem_ids=ba819c74 ideal_ids=11a2e27c metric_ids=4bc179e8 implementations=a50696f0 interface_name=14dfa75c selected=2d3d0b58 authoritative_metric_id=4bc179e8 specializes=0100df55 milestones_sentence=cf4de355 -->

> Chosen now: [Cards, Solutions and Problems Ranked; Intents, Ideals and Metrics Reached Thr...](#search-cards-and-specssolutions_and_problems_with_links) (it is the one selected and the metric determines it best, 14 of 17 cases).

**Name:** Search cards and specifications together

**Approach:** Select a run's cards and specification records from one combined search, labelled by kind and by source.

**Purpose:** Help each run see the cards and specification records it concerns in one ranked set, and see when no solution covers its request yet.

**Description:** One search shows the cards and specification records a run concerns.

**Out of scope:** Drafting the wording of a new solution, which a run does when this search reports that none covers the request (apply-changes-to-esoi-specifications does that); its arms use spec-selection for records and retrieve-context-within-a-token-budget for cards.

**Measures of success:** On the mixed cases the expected cards and records are in view under one budget; a request with no solution yet returns its problem or intent with "no solution yet"; on each half neither existing metric drops; an assembly makes one model call or none. Standing conditions: Never copy a record into a card store. Label every result with its kind and its source.

**Milestones:**
- combined-labelled-case [met=2026-10-22 | metric=metric-search-cards-and-specs@tier-2]
  - **Sentence:** A combined labelled case set exists, with requests whose right answer mixes cards and records, requests with no solution yet, and requests that match only an ideal or a metric.
- merged-pipeline-scores [metric=metric-search-cards-and-specs@tier-2]
  - **Sentence:** The merged pipeline scores at or above the recorded spec_selection balanced score and context_selection pass rate on their own cases, and ahead of the two separate pipelines on the mixed cases.

**Knowledge:** How the two pipelines differ today, stage by stage. Candidates: cards from the card repository; records from the ESOI spec index, rebuilt when a record file changes. Lexical: IDF over a card's name, keywords, summary, terms, symbols and content (adapters/context_store_assembly.py), against field-weighted TF-IDF over the index's own terms (core/spec_selection.py). Vector: the card vector store or the Quest backend's search, against an injected local embedder over record lines (core/repo_specs.py). Fusion: weighted reciprocal-rank fusion with keyword above vector (select_context/hybrid_context_assembler.py), against plain reciprocal-rank fusion. Choice: a balanced-tier filter and a consolidation pass (core/card_filter.py), against a confidence gate that calls a model only for an unclear case. Output: a card result carries no kind, a record result does. Wiring: cards are assembled at the start of every run (core/orchestrator_run_begin.py); records only through tools (core/tools_repo_specs.py) or the deep-goal slice (core/spec_slice.py). A mounted store is read in place and never copied; the same principle holds for records. Context a run needs that is not a solution, read against the evolvable-structure skill: ideals decide what better means ("there are one or more ideals defined for every solution, and a practical metric to compare how well each implementation achieves the relevant ideals"), so a run choosing among alternatives or writing a new solution needs them; metrics are how a change is judged ("alternative implementations are compared via metrics"); an intent's vision statement settles which way to go when a request is ambiguous; problems are the entry point when nothing is built yet ("all solutions are motivated by a defined problem"). Reached by link in the working default: a solution brings its ideals, its metrics and its intent's frame; a problem brings its ideals and its intent. Not reached: a request whose words match only an ideal or a metric, when neither the linked problem nor the linked solution matches it; an intent whose folder holds no problem or solution. Folding the names of a solution's ideals and metric into its searchable text, as a card folds in its keywords, is the planned remedy, unmeasured. Tags (esoi/tags.csv) are a cheap filter or boost for the same search, planned and unmeasured.

**Parameters:** candidate_pool (candidate pool size per source), fusion_weights (fusion weights per source and kind), gate_thresholds (the gate thresholds), record_kind_ranking (which record kinds are ranked directly and which are reached through links), tags (whether tags filter or boost), char_budget (the shared character budget), deadline (the assembly deadline)

**Inputs:** task (the task text and run metadata: scope tags, deadline), stores (the card repository and vector store), spec_index (the ESOI spec index of the repository root when one is found)

**Outputs:** assembled_context (one assembled context: ranked items, each with its kind (card, or a record kind), source and id, the linked records each brings, a "no solution yet" mark on a problem or intent that no solution serves, the rendered view under one budget, and the sources for the answer's explanation)

**Effects:** reads_and_model_call (reads cards and records and writes neither; at most one cheap model call, none for a clear or an empty case)

**Usage notes:** Built: solutions_and_problems_with_links (core/unified_search.py, with adapters/card_views.py for a card store) answers the read-only tool search_cards_and_specs beside find_specs. A run's context is still assembled by the two pipelines side by side (two_pipelines), and what is selected follows the metric: on 2026-10-22 the merged arm led the mixed cases but held neither half against the best free arm on its own cases (spec_selection, context_selection; numbers in the results log), so two_pipelines stays selected. every_record_a_view stays recorded as the alternative and is not built. A "no solution yet" result is the trigger for the run to define a solution, recorded through track-runs-on-records.

**Application question:** What do you want to find in your cards and specification, and how much text may come back?

**Problem ids:**
- [prob-app-help-unreliable](#prob-app-help-unreliable) (Unreliable Help With The App)

**Ideal ids:**
- [ideal-self-explaining-app](#ideal-self-explaining-app) (Self-Explaining App)

**Metric ids:**
- [metric-search-cards-and-specs](#metric-for-search-cards-and-specifications-together)

**Implementations:**
- [two_pipelines](#search-cards-and-specstwo_pipelines) (Two Pipelines Side by Side (Today))
- [every_record_a_view](#search-cards-and-specsevery_record_a_view) (Every Record Kind Ranked Beside Cards (Planned))
- [solutions_and_problems_with_links](#search-cards-and-specssolutions_and_problems_with_links) (Cards, Solutions and Problems Ranked; Intents, Ideals and Metrics Reached Thr...)

**Interface name:** search_cards_and_specs

**Selected:** [solutions_and_problems_with_links](#search-cards-and-specssolutions_and_problems_with_links) (Cards, Solutions and Problems Ranked; Intents, Ideals and Metrics Reached Thr...)

**Authoritative metric id:** [metric-search-cards-and-specs](#metric-for-search-cards-and-specifications-together)

**Specializes:** @hub/retrieve-context-within-a-token-budget

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Tags:** text` to fill one): Tags, Adopts.

## Implementations

### spec-selection:lexical-vector-llm

<!-- esoi-base: name=27ba9439 description=98c2e78b advantages=0029851d disadvantages=bfe95b96 artifacts=086b23b0 solution_id=b7757a2d -->

**Name:** Lexical TF-IDF, Optional Vector Search, Parallel Batched Model Judging

**Description:** Field-weighted TF-IDF over the index's own terms proposes candidates; an injected vector search proposes more, fused by reciprocal rank; the candidates' one-line descriptions are cut into batches and a cheap model judges all batches in parallel; ids not offered are dropped, a failed batch keeps its candidates, and each selected record brings its links.

**Advantages:** Words, meaning and judgement each do what they are good at; latency is one call; degrades to the lexical candidates when a model or vector call fails.

**Disadvantages:** Costs one cheap model call per batch of candidates; the vector search is the consumer's to supply.

**Artifacts:**
- [quest_ai_runner/intelligence/critical_thinking/esoi_application/spec_selection.py](../../critical_thinking/esoi_application/spec_selection.py)

**Solution id:** [spec-selection](#spec-selection) (Select specifications for a request)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### spec-selection:lexical-only

<!-- esoi-base: name=fd30aa69 description=e634f481 advantages=d0fd05a7 disadvantages=16dd6233 artifacts=086b23b0 solution_id=b7757a2d -->

**Name:** Lexical Top Few Only

**Description:** The best few lexical matches and their links, with no vector search and no model.

**Advantages:** Free and instant; the baseline for what the rest adds.

**Disadvantages:** Misses a record that shares no word with the request, and cannot tell a keyword match that does not apply.

**Artifacts:**
- [quest_ai_runner/intelligence/critical_thinking/esoi_application/spec_selection.py](../../critical_thinking/esoi_application/spec_selection.py)

**Solution id:** [spec-selection](#spec-selection) (Select specifications for a request)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### spec-selection:lexical-vector-gated

<!-- esoi-base: name=0c574610 description=b3ea0607 advantages=e0e5a0e9 disadvantages=73fdb001 artifacts=086b23b0 solution_id=b7757a2d -->

**Name:** Lexical Vector Gated

**Description:** Lexical plus vector candidates, then a confidence gate: a clear case is answered from the two searches' agreement and an empty case returns nothing, both with no model call; every other request costs one call that judges the best ``GATE_POOL`` candidates together. Cheaper and faster than judging every request in batches, with the model kept for the requests that need it. With no provider the ambiguous requests return the best fused candidates.

**Advantages:** One model call (or none) per request instead of one per batch: a clear case and an empty case are answered from the two searches alone, so it is cheaper and faster than judging every request. Selected because: the 2026-10-20 run of metric-spec-selection on the labelled requests (the results log has the commit and the cases) ranked lexical-vector-gated first on the balanced score, above lexical-vector-llm (which returned a crowd), lexical-vector and lexical-only

**Disadvantages:** The gate thresholds are tuned on this dataset and can answer a clear-looking wrong case without a model's check; needs a vector search that returns scores.

**Artifacts:**
- [quest_ai_runner/intelligence/critical_thinking/esoi_application/spec_selection.py](../../critical_thinking/esoi_application/spec_selection.py)

**Solution id:** [spec-selection](#spec-selection) (Select specifications for a request)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### spec-selection:quest-records-idf

<!-- esoi-base: name=c88bc9ad description=b529aad2 advantages=f31c7597 disadvantages=3b3956ab artifacts=086b23b0 solution_id=b7757a2d -->

**Name:** Rarity-Weighted Overlap for One Quest's Milestones

**Description:** Scores each milestone record of a pinned quest by the words a short cue shares with its name, metric names and text, each word weighted by how rare it is among the milestones; returns the best and any near-equal one in the quest's own order. No model, no vector search.

**Advantages:** Free and instant; finds the milestone a cue such as 'get the store release moving' concerns from the quest's own records, which a code-oriented spec index does not hold.

**Disadvantages:** Words only: a cue that shares no word with its milestone finds nothing, and no recorded measure with this metric yet.

**Artifacts:**
- [quest_ai_runner/intelligence/critical_thinking/esoi_application/spec_selection.py](../../critical_thinking/esoi_application/spec_selection.py)

**Solution id:** [spec-selection](#spec-selection) (Select specifications for a request)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### retrieve-context-within-a-token-budget:idf_docstrings

<!-- esoi-base: name=35e21f40 description=53297b05 advantages=eb824af1 disadvantages=a046e8c6 artifacts=86344d03 solution_id=f8329745 -->

**Name:** Field-Weighted Keyword Arm

**Description:** Runs the production keyword store over one deterministic card per file (name, symbols, docstring summary), scoring task tokens with field-weighted inverse document frequency and returning the files of the ranked cards, with the confidence gate off so a ranking always comes back.

**Advantages:** No model, no network, no embedder; strong on exact identifiers and symptoms and the best cheap arm in the measured set. Is the live keyword path, so it tracks production.

**Disadvantages:** Blind to meaning: a paraphrase sharing no rare word with a card misses. Quality depends on docstrings being present and informative.

**Artifacts:**
- [evaluation/components/context_selection/impls/idf_docstrings.py](../../../../evaluation/components/context_selection/impls/idf_docstrings.py)

**Solution id:** [retrieve-context-within-a-token-budget](#retrieve-context-within-a-token-budget) (Retrieve context within a token budget)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### retrieve-context-within-a-token-budget:idf_paths_only

<!-- esoi-base: name=401f1b9c description=b29eeaf6 advantages=93b22c44 disadvantages=d31a82fc artifacts=91a5605a solution_id=f8329745 -->

**Name:** Docstring Ablation of the Keyword Arm

**Description:** The same keyword store with each card's summary and description blanked so only path tokens and symbol names remain. It is an ablation that measures how much the orientation text contributes, not a way anyone would deploy.

**Advantages:** Shows cleanly that docstring text matters, and needs no extra data. Cheapest possible card.

**Disadvantages:** Clearly worse than the full arm on paraphrase and hard tasks; relies on good file and symbol naming. Not a candidate for production.

**Artifacts:**
- [evaluation/components/context_selection/impls/idf_paths_only.py](../../../../evaluation/components/context_selection/impls/idf_paths_only.py)

**Solution id:** [retrieve-context-within-a-token-budget](#retrieve-context-within-a-token-budget) (Retrieve context within a token budget)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### retrieve-context-within-a-token-budget:blind_grep

<!-- esoi-base: name=f54d28fd description=3a23d0c3 advantages=efcbd296 disadvantages=0d416662 artifacts=1301e987 solution_id=f8329745 -->

**Name:** Blind Text Search

**Description:** Counts how many distinct task tokens appear anywhere in each source file and ranks by that count, with no cards, docstrings or index. It is a real method (how a coding agent finds context with grep) and the one any context layer must beat to justify existing.

**Advantages:** Trivial, needs no preparation, and finds literal strings the card text may not mention.

**Disadvantages:** Common words swamp the signal, long files win by accident, and it reads every file per task so it scales poorly. On the balanced score of file and topic cases it ranks first, because it keeps no store to charge for.

**Artifacts:**
- [quest_ai_runner/intelligence/subconscious/context_retriever/retrieval_assembler.py](retrieval_assembler.py)

**Solution id:** [retrieve-context-within-a-token-budget](#retrieve-context-within-a-token-budget) (Retrieve context within a token budget)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### retrieve-context-within-a-token-budget:vector_bge_small

<!-- esoi-base: name=800eaa94 description=9ba87a6c advantages=ac3f9088 disadvantages=5f482e3a artifacts=a19e125a solution_id=f8329745 -->

**Name:** Plain Cosine Semantic Baseline

**Description:** Embeds each file card with a small local embedder using the same embed text as production and ranks by cosine similarity to the embedded task. It reimplements the ranking rather than wrapping the live vector assembler, so it is a baseline for the semantic idea, not a measurement of the live class.

**Advantages:** Catches paraphrase and intent that keywords miss, and is competitive on the grown task set. Runs offline with a local model.

**Disadvantages:** Misses exact identifiers that the keyword arm nails, needs an embedder, and uses a small local embedding rather than the production one, so the result is only indicative.

**Artifacts:**
- [evaluation/components/context_selection/impls/vector_bge_small.py](../../../../evaluation/components/context_selection/impls/vector_bge_small.py)

**Solution id:** [retrieve-context-within-a-token-budget](#retrieve-context-within-a-token-budget) (Retrieve context within a token budget)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### retrieve-context-within-a-token-budget:hybrid_union

<!-- esoi-base: name=031c0943 description=4a87f190 advantages=462bdc6a disadvantages=1f0cd438 artifacts=c2990eef solution_id=f8329745 -->

**Name:** Keyword Plus Vector Fusion (Measured Live Class)

**Description:** Drives the real hybrid assembler offline: the live keyword store and the live vector assembler over an in-memory store are run together and fused by reciprocal rank with the vector rank at reduced weight, each arm capped, and read at the strict top few. Only the consolidating model pass is switched off.

**Advantages:** Measures the class that production actually selects, and it is the only arm that can recover a paraphrase while keeping keyword precision on identifiers.

**Disadvantages:** On the grown proxy it only ties the keyword arm on strict top few, so its extra cost (embedding, a second arm, more latency) has no measured rank benefit yet. The embedder and tasks are not production.

**Artifacts:**
- [evaluation/components/context_selection/impls/hybrid_union.py](../../../../evaluation/components/context_selection/impls/hybrid_union.py)

**Solution id:** [retrieve-context-within-a-token-budget](#retrieve-context-within-a-token-budget) (Retrieve context within a token budget)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### retrieve-context-within-a-token-budget:file

<!-- esoi-base: name=060e9475 description=ff22a84f advantages=cf97085c disadvantages=fe9b25fc artifacts=d47fec3d solution_id=f8329745 -->

**Name:** Card-File Keyword Store

**Description:** Stores each context card as a JSON document through a pluggable card repository and selects cards by field-weighted keyword overlap with a confidence gate. It checks each pinned file's hash and modification time to flag stale cards, renders fresh cards with typed references (files, collections, conversations) resolved at read time, and learns by updating cards after runs.

**Advantages:** Standard library only, deterministic and cheap, with stable render order and usage-aware ordering inside a card. Keeps cards fresh and lets a consumer own protected fields.

**Disadvantages:** Keyword recall only, so paraphrases miss when the gate is strict and over-select when it is open. Learning quality depends on the updater model and on the sources the cards point to.

**Artifacts:**
- [quest_ai_runner/body/internal_context/card_store/file_context_store.py](../../../body/internal_context/card_store/file_context_store.py)

**Solution id:** [retrieve-context-within-a-token-budget](#retrieve-context-within-a-token-budget) (Retrieve context within a token budget)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### retrieve-context-within-a-token-budget:vector

<!-- esoi-base: name=66e6e684 description=6deae4f9 advantages=18cb20dc disadvantages=59cfa2a4 artifacts=088eb39f solution_id=f8329745 -->

**Name:** Semantic Card Retrieval

**Description:** Searches a vector store with the task text and optionally several model-generated queries in parallel, optionally has a model review the hits, applies a raw-similarity confidence floor so an unrelated query returns nothing, resolves card references fresh, and renders survivors in a stable order by card id so prompt caches stay valid.

**Advantages:** Finds paraphrased and conceptual matches, abstains on unrelated queries, and works with any vector store behind the protocol.

**Disadvantages:** Needs an embedder and index, the agentic variants add model calls and latency, and a card is embedded from its beginning so facts deep inside a long card can be missed.

**Artifacts:**
- [quest_ai_runner/intelligence/subconscious/context_retriever/vector_context_assembler.py](vector_context_assembler.py)

**Solution id:** [retrieve-context-within-a-token-budget](#retrieve-context-within-a-token-budget) (Retrieve context within a token budget)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### retrieve-context-within-a-token-budget:hybrid

<!-- esoi-base: name=c93a3e44 description=33d222d4 advantages=8680dafb disadvantages=2f055c32 artifacts=832643ad solution_id=f8329745 -->

**Name:** Parallel Keyword and Vector Fusion

**Description:** Runs the keyword and vector assemblers in parallel, fuses their cards by reciprocal rank into one labelled view, honours a call deadline by returning the finished arm as a partial result, and can run a consolidating model pass to prefer previously useful items. If both arms are empty it returns nothing so the caller proceeds plainly.

**Advantages:** Highest recall of the live options, tolerant of one arm failing or being slow, and keeps both stores learning through shared record calls. Selected because: config.resolve_context_assembler (hybrid when QAR_VECTOR_STORE is set)

**Disadvantages:** More moving parts and cost than either arm, and the benefit over the keyword arm alone is not yet demonstrated. The union can inflate the prompt if caps are loose.

**Artifacts:**
- [quest_ai_runner/intelligence/subconscious/context_retriever/hybrid_context_assembler.py](hybrid_context_assembler.py)

**Solution id:** [retrieve-context-within-a-token-budget](#retrieve-context-within-a-token-budget) (Retrieve context within a token budget)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### retrieve-context-within-a-token-budget:bm25

<!-- esoi-base: name=4db204f5 description=03ea40e6 advantages=8a3330ff disadvantages=98870c4e artifacts=fc8e0015 solution_id=f8329745 -->

**Name:** Exact-Content BM25 Arm

**Description:** Indexes the actual text of files in a corpus with BM25, refreshing only files whose hash changed, and optionally has a model generate several keyword queries that are searched in parallel and merged by best score per path.

**Advantages:** Finds rare identifiers and exact phrases that neither card summaries nor embeddings contain, and updates itself cheaply.

**Disadvantages:** Needs an optional dependency and indexes whole file bodies, so memory and build time grow with the corpus. It matches words, not meaning, and is not part of the measured default path.

**Artifacts:**
- [quest_ai_runner/intelligence/subconscious/context_retriever/bm25_content_store.py](bm25_content_store.py)

**Solution id:** [retrieve-context-within-a-token-budget](#retrieve-context-within-a-token-budget) (Retrieve context within a token budget)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### retrieve-context-within-a-token-budget:rep

<!-- esoi-base: name=f3acafc3 description=4a2f8139 advantages=fd3292bc disadvantages=7fe12832 artifacts=7f26cd3e solution_id=f8329745 -->

**Name:** Per-Agent Preference Wrapper

**Description:** Wraps any inner assembler, prepends the learned context preferences of the agent identity handling the run, and after a run that really consulted sources pushes one concise, de-duplicated preference back to that agent's profile. It leaves persona and corrections to the library's other paths so nothing is doubled.

**Advantages:** Captures that different agents lean on different sources, without polluting the shared card store, and degrades to no block on any failure.

**Disadvantages:** Depends on an external profile service and on the current agent being known to the worker thread. It adds a fetch per call and can only reflect what runs actually read.

**Artifacts:**
- [quest_ai_runner/intelligence/subconscious/context_retriever/rep_context_assembler.py](rep_context_assembler.py)

**Solution id:** [retrieve-context-within-a-token-budget](#retrieve-context-within-a-token-budget) (Retrieve context within a token budget)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### retrieve-context-within-a-token-budget:composite

<!-- esoi-base: name=d111a22f description=a4a74a73 advantages=ac2cf5d4 disadvantages=df671ea5 artifacts=d5421121 solution_id=f8329745 -->

**Name:** Ordered Assembler Composition

**Description:** Calls each member assembler in order, concatenates their context views, merges card ids, stale lists, sources and metadata, keeps the first tier hint, isolates a failing member, and forwards record and card rendering to the members. It also provides the walker that finds a store of a given kind inside wrapped assemblers.

**Advantages:** Lets unrelated sources be combined without a bespoke class, and one member failing never loses the others.

**Disadvantages:** Does no ranking or de-duplication across members, so overlapping sources can repeat content and the order alone decides what leads.

**Artifacts:**
- [quest_ai_runner/body/configuration/config_assembler.py](../../../body/configuration/config_assembler.py)

**Solution id:** [retrieve-context-within-a-token-budget](#retrieve-context-within-a-token-budget) (Retrieve context within a token budget)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### retrieve-context-within-a-token-budget:seeded_keyword_store

<!-- esoi-base: name=abf19979 description=4158fee9 advantages=f2520069 disadvantages=a1d1e032 artifacts=cc13b4f5 solution_id=f8329745 -->

**Name:** Seeded Keyword Card-Quality Arm

**Description:** Writes cards from a small world of learned tasks with a deterministic extractor (keywords, summary, typed collection references), reads them back through the real keyword store with its default confidence gate, and a stub resolver returns identifiable fresh rows. It measures the persisted-card path (selection, fresh resolution, no leak), not a model's learning of cards.

**Advantages:** Offline and deterministic, with no model or network, and it tests the gate that prevents spraying unrelated cards.

**Disadvantages:** A paraphrase that shares no rare word is not selected at all, and the extractor is not the real learner, so card writing quality is untested.

**Artifacts:**
- [evaluation/components/card_quality/impls/seeded_keyword_store.py](../../../../evaluation/components/card_quality/impls/seeded_keyword_store.py)

**Solution id:** [retrieve-context-within-a-token-budget](#retrieve-context-within-a-token-budget) (Retrieve context within a token budget)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### retrieve-context-within-a-token-budget:seeded_keyword_open

<!-- esoi-base: name=ba4cb36a description=89e5364a advantages=d7d1654a disadvantages=5fb452ce artifacts=d13aa766 solution_id=f8329745 -->

**Name:** Open-Gate Ablation of the Card-Quality Arm

**Description:** The same seeded cards and real store with the confidence threshold at zero, as an older script had it. With no vector arm to filter, it selects a best-scoring card for any query, showing what the keyword arm does when it never abstains.

**Advantages:** Never misses for lack of confidence, and documents why the gate exists.

**Disadvantages:** Selects a card even for an unrelated query, so it leaks irrelevant context; it is a diagnostic, not a deployable setting.

**Artifacts:**
- [evaluation/components/card_quality/impls/seeded_keyword_open.py](../../../../evaluation/components/card_quality/impls/seeded_keyword_open.py)

**Solution id:** [retrieve-context-within-a-token-budget](#retrieve-context-within-a-token-budget) (Retrieve context within a token budget)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### retrieve-context-within-a-token-budget:live_updater_hybrid

<!-- esoi-base: name=3aaf422a description=4993a41c advantages=c3bea757 disadvantages=6bfa1f2d artifacts=c99a7e86 solution_id=f8329745 -->

**Name:** Live Learner Plus Hybrid Store Arm

**Description:** Runs the real asynchronous card updater (a model call per learned task) into a vector-backed card repository, then assembles queries through a keyword store fused with a query-only vector arm using a similarity floor. It is the end-to-end outcome path, not yet run.

**Advantages:** Tests the full learn-then-select loop including the model's card writing and the production backend recipe.

**Disadvantages:** Needs a model backend, a vector client and an embedding key, spends tokens, is unrecorded, and its first run is expected to need shake-down.

**Artifacts:**
- [evaluation/components/card_quality/impls/live_updater_hybrid.py](../../../../evaluation/components/card_quality/impls/live_updater_hybrid.py)

**Solution id:** [retrieve-context-within-a-token-budget](#retrieve-context-within-a-token-budget) (Retrieve context within a token budget)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### retrieve-context-within-a-token-budget:idf_hint

<!-- esoi-base: name=f6c8bfa3 description=4d0fdbf0 advantages=2e4478a0 disadvantages=86fcbaea artifacts=1b1b00d4 solution_id=f8329745 -->

**Name:** Offline Warm-Hint Builder

**Description:** Builds the hint an agent would receive (the top few files from the keyword arm) and reports it as the answer, so the arm scores what the hint would contain without running an agent.

**Advantages:** Zero model cost, and it isolates hint quality from agent behaviour.

**Disadvantages:** Does not show that an agent actually finds files faster with the hint; it only shows the hint is right.

**Artifacts:**
- [evaluation/components/claude_code_ab/impls/idf_hint.py](../../../../evaluation/components/claude_code_ab/impls/idf_hint.py)

**Solution id:** [retrieve-context-within-a-token-budget](#retrieve-context-within-a-token-budget) (Retrieve context within a token budget)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### retrieve-context-within-a-token-budget:cold_claude

<!-- esoi-base: name=69bad519 description=2b35ea5c advantages=8bb61dec disadvantages=cebce2a4 artifacts=f1d2b454 solution_id=f8329745 -->

**Name:** Agent Without Hint

**Description:** Runs the coding agent headless in a copy of the repository with no hint and asks it to locate the file. It is the control for whether warm context helps.

**Advantages:** A fair, real-world control on the same tasks.

**Disadvantages:** Spends model tokens, needs the agent CLI, and is not recorded, so the control is unmeasured.

**Artifacts:**
- [evaluation/components/claude_code_ab/impls/cold_claude.py](../../../../evaluation/components/claude_code_ab/impls/cold_claude.py)

**Solution id:** [retrieve-context-within-a-token-budget](#retrieve-context-within-a-token-budget) (Retrieve context within a token budget)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### retrieve-context-within-a-token-budget:warm_claude

<!-- esoi-base: name=ef07a412 description=e62b9cf5 advantages=d2b21a1c disadvantages=e96692a5 artifacts=5fc140d9 solution_id=f8329745 -->

**Name:** Agent with Hint

**Description:** Runs the same headless agent given the offline keyword hint, or a deliberately wrong hint on some cases, to test both the benefit and the harm of a bad hint.

**Advantages:** Measures the real end effect the context layer is meant to have, including the cost of a misleading hint.

**Disadvantages:** Spends tokens, needs the CLI, is not recorded, and results vary run to run.

**Artifacts:**
- [evaluation/components/claude_code_ab/impls/warm_claude.py](../../../../evaluation/components/claude_code_ab/impls/warm_claude.py)

**Solution id:** [retrieve-context-within-a-token-budget](#retrieve-context-within-a-token-budget) (Retrieve context within a token budget)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### search-cards-and-specs:two_pipelines

<!-- esoi-base: name=994ac573 description=3e598a0e advantages=05c473fa disadvantages=e16798d2 artifacts=7d1165b8 solution_id=7eb45251 -->

**Name:** Two Pipelines Side by Side (Today)

**Description:** select-context assembles cards into every run's context, and spec-selection answers the find_specs family of tools and the deep-goal slice, each with its own index, stages, budget and output. Declared as two_pipelines in core/unified_search.py: the cards an injected select-context assembler returns, then the records lexical_vector_gated returns over the record views with one link each, side by side and unchanged.

**Advantages:** Both are built and measured; each is tuned to its own kind of item.

**Disadvantages:** Duplicated stages and model calls; records are not in a run's context unless it calls a tool; no shared budget; card results carry no kind.

**Artifacts:**
- [quest_ai_runner/intelligence/subconscious/context_retriever/unified_search.py](unified_search.py)

**Solution id:** [search-cards-and-specs](#search-cards-and-specs) (Search cards and specifications together)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### search-cards-and-specs:every_record_a_view

<!-- esoi-base: name=008d1133 description=6ea3429b advantages=10799fbc disadvantages=edbba4eb solution_id=7eb45251 -->

**Name:** Every Record Kind Ranked Beside Cards (Planned)

**Description:** Planned. Each ESOI record (intent, problem, ideal, solution, metric) is a read-only view keyed by source and record id, read from esoi/*.csv at query time and ranked with the cards in one lexical stage, one vector stage, one fusion and one gated model choice.

**Advantages:** Simplest merge: one candidate pool, nothing about records left out of ranking.

**Disadvantages:** Intents, ideals and metrics compete for the budget with the items a run acts on; a run may get the why without the solution it serves; more candidates for the model to judge. It does reach a request that matches only an ideal or a metric.

**Solution id:** [search-cards-and-specs](#search-cards-and-specs) (Search cards and specifications together)

> Not filled in (add a line such as `**Artifacts:** text` to fill one): Artifacts, Sub intent, Uses solution ids.

### search-cards-and-specs:solutions_and_problems_with_links

<!-- esoi-base: name=1a2f15df description=783e5ba7 advantages=34a665f9 disadvantages=1768d70f artifacts=7d1165b8 solution_id=7eb45251 -->

**Name:** Cards, Solutions and Problems Ranked; Intents, Ideals and Metrics Reached Through Links

**Description:** Cards, solution records and problem records are ranked together. A solution brings its ideals, its metrics and its intent's frame; a problem brings its ideals and its intent. When the best match is a problem or an intent with no solution, the result says "no solution yet" and the run defines one. A quest, being an intent, is reached through the ground-in-intent frame. Built in quest_ai_runner/intelligence/subconscious/context_retriever/unified_search.py (cards from a store through adapters/card_views.py) and reached through the read-only tool search_cards_and_specs beside find_specs; tags filter or boost, off by default.

**Advantages:** Ranks what a run acts on (cards, solutions) and where new work starts (problems); the why arrives with what it explains; a missing solution becomes a visible cue instead of an empty result.

**Disadvantages:** A request that matches only an ideal or a metric, with no matching problem or solution, finds nothing; an intent with no problem or solution is not reachable; depends on links being complete. An implementation named in a request is reached only after a solution's ideal, metric and intent links, so the default link budget leaves it out. Measured on the two halves (2026-10-22, free arms), it holds neither: well below lexical_vector on the spec_selection requests, because five ranked items break the ceiling of four and ideals and metrics are linked, not ranked, and one task below the best keyword and hybrid arms on context_selection.

**Artifacts:**
- [quest_ai_runner/intelligence/subconscious/context_retriever/unified_search.py](unified_search.py)

**Solution id:** [search-cards-and-specs](#search-cards-and-specs) (Search cards and specifications together)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### retrieve-context-within-a-token-budget:hub_per_file_symbols

<!-- esoi-base: name=df9160f8 description=201786da advantages=89c4f2fa disadvantages=75cb339b artifacts=1acff370 solution_id=f8329745 -->

**Name:** The Hub's Per-File Card Arm

**Description:** Builds one card per file with the hub's selected free propose-cards-from-files arm (per_file_symbols), resolved through QAR's Assembler, and ranks them with the same fixed keyword store as the field-weighted arm. Zero model calls.

**Advantages:** Shows where the hub's own best free card builder stands on QAR's cases and QAR's tree, and picks up the hub's improvements to it without a copy.

**Disadvantages:** Its store holds a card per file, a file index and not a set of topics, so the topic cases refuse it and it is never a candidate for QAR's card store; it finds files about as well as the field-weighted arm because the cards are the same.

**Artifacts:**
- [evaluation/components/context_selection/impls/hub_per_file_symbols.py](../../../../evaluation/components/context_selection/impls/hub_per_file_symbols.py)

**Solution id:** [retrieve-context-within-a-token-budget](#retrieve-context-within-a-token-budget) (Retrieve context within a token budget)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### retrieve-context-within-a-token-budget:hub_folder_cards

<!-- esoi-base: name=11f6ae07 description=56308a8b advantages=92392462 disadvantages=9eaeabd9 artifacts=7f920d29 solution_id=f8329745 -->

**Name:** One Card per Folder, from the Hub's Card Helpers

**Description:** Groups the files of each folder into one card with the hub's own card helpers and ranks the cards with the same fixed keyword store. Zero model calls.

**Advantages:** A free grouped store far under the topic cap, the cheapest arm that can pass a topic case, so a model-written grouping has a floor to beat.

**Disadvantages:** A folder is not a topic: a card lists every file of the folder, so the files a task needs sit far down the view and it finds almost no single file.

**Artifacts:**
- [evaluation/components/context_selection/impls/hub_folder_cards.py](../../../../evaluation/components/context_selection/impls/hub_folder_cards.py)

**Solution id:** [retrieve-context-within-a-token-budget](#retrieve-context-within-a-token-budget) (Retrieve context within a token budget)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### index-by-meaning:qdrant

<!-- esoi-base: name=f3b9b56b description=d8c29136 advantages=218a5d08 disadvantages=54abbb61 artifacts=7566fc4e solution_id=d838e880 -->

**Name:** Qdrant-Backed Vector Store

**Description:** Embeds text with a pluggable or local embedder and stores it in one collection keyed by embedding dimension, with a hashed scope field filtered at search time. Sync compares stored fingerprints and re-embeds only changed or missing items, and optional capacity methods count and evict the oldest.

**Advantages:** Runs embedded with no server or remotely at scale, isolates tenants without many collections, and keeps itself fresh with little cost. Selected because: QAR_VECTOR_STORE

**Disadvantages:** A long card is embedded from its start only, so deep answers are missed. Embedded latency and the small local embedder are not production figures, and it has no second implementation to compare against.

**Artifacts:**
- [quest_ai_runner/body/internal_context/card_store/qdrant_vector_store.py](../../../body/internal_context/card_store/qdrant_vector_store.py)

**Solution id:** [index-by-meaning](#index-by-meaning) (Index by meaning)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### retrieve-context-within-a-token-budget:hub_bm25_body

<!-- esoi-base: name=59ec49de description=43f76683 advantages=db1af931 disadvantages=2b2a74e3 artifacts=e19abab4 solution_id=f8329745 -->

**Name:** BM25 over Unit Bodies (Hub)

**Description:** The hub's retrieve-context arm bm25_body (hubofhubs.retrieval) answering the context-selection cases through the hub's own class, delegated and not copied, so a hub improvement reaches QAR the next time the arm runs. No model call.

**Advantages:** Follows the hub seat automatically; competes on the same one number as every arm.

**Disadvantages:** Keeps an in-memory index, not cards, so it does not use the card store, the Quest items or the production assembler stack; not wired into production.

**Artifacts:**
- [evaluation/components/context_selection/impls/hub_bm25_body.py](../../../../evaluation/components/context_selection/impls/hub_bm25_body.py)

**Solution id:** [retrieve-context-within-a-token-budget](#retrieve-context-within-a-token-budget) (Retrieve context within a token budget)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### retrieve-context-within-a-token-budget:hub_bm25_fielded

<!-- esoi-base: name=d9e127e7 description=81e4601c advantages=db1af931 disadvantages=2b2a74e3 artifacts=7a138369 solution_id=f8329745 -->

**Name:** Fielded BM25 over Title, Path and Body (Hub)

**Description:** The hub's retrieve-context arm bm25_fielded (hubofhubs.retrieval) answering the context-selection cases through the hub's own class, delegated and not copied, so a hub improvement reaches QAR the next time the arm runs. No model call.

**Advantages:** Follows the hub seat automatically; competes on the same one number as every arm.

**Disadvantages:** Keeps an in-memory index, not cards, so it does not use the card store, the Quest items or the production assembler stack; not wired into production.

**Artifacts:**
- [evaluation/components/context_selection/impls/hub_bm25_fielded.py](../../../../evaluation/components/context_selection/impls/hub_bm25_fielded.py)

**Solution id:** [retrieve-context-within-a-token-budget](#retrieve-context-within-a-token-budget) (Retrieve context within a token budget)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### retrieve-context-within-a-token-budget:hub_bm25_whole_files

<!-- esoi-base: name=59595672 description=a1d7165c advantages=db1af931 disadvantages=2b2a74e3 artifacts=54b82df3 solution_id=f8329745 -->

**Name:** BM25 over Whole Files (Hub)

**Description:** The hub's retrieve-context arm bm25_whole_files (hubofhubs.retrieval) answering the context-selection cases through the hub's own class, delegated and not copied, so a hub improvement reaches QAR the next time the arm runs. No model call.

**Advantages:** Follows the hub seat automatically; competes on the same one number as every arm.

**Disadvantages:** Keeps an in-memory index, not cards, so it does not use the card store, the Quest items or the production assembler stack; not wired into production.

**Artifacts:**
- [evaluation/components/context_selection/impls/hub_bm25_whole_files.py](../../../../evaluation/components/context_selection/impls/hub_bm25_whole_files.py)

**Solution id:** [retrieve-context-within-a-token-budget](#retrieve-context-within-a-token-budget) (Retrieve context within a token budget)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### retrieve-context-within-a-token-budget:hub_dense_bge_small

<!-- esoi-base: name=976462e0 description=7182ae81 advantages=db1af931 disadvantages=2b2a74e3 artifacts=701facbe solution_id=f8329745 -->

**Name:** Dense Retrieval with the Local Bge-Small Embedder (Hub)

**Description:** The hub's retrieve-context arm dense_bge_small (hubofhubs.retrieval) answering the context-selection cases through the hub's own class, delegated and not copied, so a hub improvement reaches QAR the next time the arm runs. No model call.

**Advantages:** Follows the hub seat automatically; competes on the same one number as every arm.

**Disadvantages:** Keeps an in-memory index, not cards, so it does not use the card store, the Quest items or the production assembler stack; not wired into production.

**Artifacts:**
- [evaluation/components/context_selection/impls/hub_dense_bge_small.py](../../../../evaluation/components/context_selection/impls/hub_dense_bge_small.py)

**Solution id:** [retrieve-context-within-a-token-budget](#retrieve-context-within-a-token-budget) (Retrieve context within a token budget)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### retrieve-context-within-a-token-budget:hub_lsi

<!-- esoi-base: name=23993356 description=66511047 advantages=db1af931 disadvantages=2b2a74e3 artifacts=2bff52e9 solution_id=f8329745 -->

**Name:** Latent Semantic Indexing (Hub)

**Description:** The hub's retrieve-context arm lsi (hubofhubs.retrieval) answering the context-selection cases through the hub's own class, delegated and not copied, so a hub improvement reaches QAR the next time the arm runs. No model call.

**Advantages:** Follows the hub seat automatically; competes on the same one number as every arm.

**Disadvantages:** Keeps an in-memory index, not cards, so it does not use the card store, the Quest items or the production assembler stack; not wired into production.

**Artifacts:**
- [evaluation/components/context_selection/impls/hub_lsi.py](../../../../evaluation/components/context_selection/impls/hub_lsi.py)

**Solution id:** [retrieve-context-within-a-token-budget](#retrieve-context-within-a-token-budget) (Retrieve context within a token budget)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### retrieve-context-within-a-token-budget:hub_hybrid_rrf

<!-- esoi-base: name=21e90d02 description=205b5850 advantages=db1af931 disadvantages=2b2a74e3 artifacts=14d9de09 solution_id=f8329745 -->

**Name:** BM25 and Dense Fused by Reciprocal Rank (Hub)

**Description:** The hub's retrieve-context arm hybrid_rrf (hubofhubs.retrieval) answering the context-selection cases through the hub's own class, delegated and not copied, so a hub improvement reaches QAR the next time the arm runs. No model call.

**Advantages:** Follows the hub seat automatically; competes on the same one number as every arm.

**Disadvantages:** Keeps an in-memory index, not cards, so it does not use the card store, the Quest items or the production assembler stack; not wired into production.

**Artifacts:**
- [evaluation/components/context_selection/impls/hub_hybrid_rrf.py](../../../../evaluation/components/context_selection/impls/hub_hybrid_rrf.py)

**Solution id:** [retrieve-context-within-a-token-budget](#retrieve-context-within-a-token-budget) (Retrieve context within a token budget)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### retrieve-context-within-a-token-budget:hub_feature_rerank

<!-- esoi-base: name=d120391f description=553be00f advantages=db1af931 disadvantages=2b2a74e3 artifacts=1301e987 solution_id=f8329745 -->

**Name:** Hybrid Reranked by Weighted Features and Priors (Hub)

**Description:** The hub's retrieve-context arm feature_rerank (hubofhubs.retrieval) answering the context-selection cases through the hub's own class, delegated and not copied, so a hub improvement reaches QAR the next time the arm runs. No model call.

**Advantages:** Follows the hub seat automatically; competes on the same one number as every arm.

**Disadvantages:** Keeps an in-memory index, not cards, so it does not use the card store, the Quest items or the production assembler stack; not wired into production.

**Artifacts:**
- [quest_ai_runner/intelligence/subconscious/context_retriever/retrieval_assembler.py](retrieval_assembler.py)

**Solution id:** [retrieve-context-within-a-token-budget](#retrieve-context-within-a-token-budget) (Retrieve context within a token budget)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### retrieve-context-within-a-token-budget:hub_feature_rerank_no_priors

<!-- esoi-base: name=8dfc35c1 description=0768d41c advantages=db1af931 disadvantages=2b2a74e3 artifacts=9ab8dc21 solution_id=f8329745 -->

**Name:** Feature Rerank Without Link and Co-Change Priors (Hub)

**Description:** The hub's retrieve-context arm feature_rerank_no_priors (hubofhubs.retrieval) answering the context-selection cases through the hub's own class, delegated and not copied, so a hub improvement reaches QAR the next time the arm runs. No model call.

**Advantages:** Follows the hub seat automatically; competes on the same one number as every arm.

**Disadvantages:** Keeps an in-memory index, not cards, so it does not use the card store, the Quest items or the production assembler stack; not wired into production.

**Artifacts:**
- [evaluation/components/context_selection/impls/hub_feature_rerank_no_priors.py](../../../../evaluation/components/context_selection/impls/hub_feature_rerank_no_priors.py)

**Solution id:** [retrieve-context-within-a-token-budget](#retrieve-context-within-a-token-budget) (Retrieve context within a token budget)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### retrieve-context-within-a-token-budget:hub_abstaining_hybrid

<!-- esoi-base: name=bbfaa615 description=4efe27f8 advantages=db1af931 disadvantages=2b2a74e3 artifacts=14a4564c solution_id=f8329745 -->

**Name:** Hybrid That Returns Nothing When the Corpus Does Not Answer (Hub)

**Description:** The hub's retrieve-context arm abstaining_hybrid (hubofhubs.retrieval) answering the context-selection cases through the hub's own class, delegated and not copied, so a hub improvement reaches QAR the next time the arm runs. No model call.

**Advantages:** Follows the hub seat automatically; competes on the same one number as every arm.

**Disadvantages:** Keeps an in-memory index, not cards, so it does not use the card store, the Quest items or the production assembler stack; not wired into production.

**Artifacts:**
- [evaluation/components/context_selection/impls/hub_abstaining_hybrid.py](../../../../evaluation/components/context_selection/impls/hub_abstaining_hybrid.py)

**Solution id:** [retrieve-context-within-a-token-budget](#retrieve-context-within-a-token-budget) (Retrieve context within a token budget)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### retrieve-context-within-a-token-budget:hub_learned_rerank

<!-- esoi-base: name=45f7402b description=b59e5746 advantages=db1af931 disadvantages=2b2a74e3 artifacts=8f47c899 solution_id=f8329745 -->

**Name:** Hybrid Reranked by a Model Trained on Past Commits (Repository) or on Earlier Private Cases (Hub)

**Description:** The hub's retrieve-context arm learned_rerank (hubofhubs.retrieval) answering the context-selection cases through the hub's own class, delegated and not copied, so a hub improvement reaches QAR the next time the arm runs. No model call.

**Advantages:** Follows the hub seat automatically; competes on the same one number as every arm.

**Disadvantages:** Keeps an in-memory index, not cards, so it does not use the card store, the Quest items or the production assembler stack; not wired into production.

**Artifacts:**
- [evaluation/components/context_selection/impls/hub_learned_rerank.py](../../../../evaluation/components/context_selection/impls/hub_learned_rerank.py)

**Solution id:** [retrieve-context-within-a-token-budget](#retrieve-context-within-a-token-budget) (Retrieve context within a token budget)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### retrieve-context-within-a-token-budget:hub_abstaining_learned

<!-- esoi-base: name=70576d09 description=d6211f59 advantages=db1af931 disadvantages=2b2a74e3 artifacts=0899084c solution_id=f8329745 -->

**Name:** Learned Reranker That Returns Nothing When the Corpus Does Not Answer (Hub)

**Description:** The hub's retrieve-context arm abstaining_learned (hubofhubs.retrieval) answering the context-selection cases through the hub's own class, delegated and not copied, so a hub improvement reaches QAR the next time the arm runs. No model call.

**Advantages:** Follows the hub seat automatically; competes on the same one number as every arm.

**Disadvantages:** Keeps an in-memory index, not cards, so it does not use the card store, the Quest items or the production assembler stack; not wired into production.

**Artifacts:**
- [evaluation/components/context_selection/impls/hub_abstaining_learned.py](../../../../evaluation/components/context_selection/impls/hub_abstaining_learned.py)

**Solution id:** [retrieve-context-within-a-token-budget](#retrieve-context-within-a-token-budget) (Retrieve context within a token budget)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

## Metrics

### Metric for Retrieve context within a token budget

<!-- esoi-base: purpose=092160f7 cascading_conditionals=9ee05a53 formula=75e38204 cascading_conditionals_when=13b1654c solution_ids=f8329745 measuring_solution_ids=90140f72 command=8aac1295 parent_metric_ids=5eac7e06 -->

**Metric id:** metric-select-context · **Measures:** [retrieve-context-within-a-token-budget](#retrieve-context-within-a-token-budget)

**Formula:** [(measurement-harness, 0.2), (reference-set-check, 0.2), (resource-metering, 0.2), (real-use-replay, 0.2), (parent-confirmation, 0.2)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](../../../self/measuring_methods/SPECS.md#measurement-harness))
> - **reference-set-check** ([reference-set-check](../../../self/measuring_methods/SPECS.md#reference-set-check))
> - **resource-metering** ([resource-metering](../../../self/measuring_methods/SPECS.md#resource-metering))
> - **real-use-replay** ([real-use-replay](../../../self/measuring_methods/SPECS.md#real-use-replay))
> - **parent-confirmation** ([parent-confirmation](../../../self/measuring_methods/SPECS.md#parent-confirmation))

**Purpose:** The pass rate, passed cases out of cases run, of each implementation on the same cases, with the recorded cost as the tie-break; each run is one row of the results file pinned to the commit and the cases hash, and the leaderboard compares rows only when the hash matches. Cannot see: The embedder is the small local one and the tasks are synthetic; whether the hint helps an agent (the claude_code_ab live arms) is unmeasured.

**Cascading conditionals:**
- idea [kind=idea | scale=default | tier=1]
  - **When:** a new alternative is described: rate its description on the five questions of the scale before it is built
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When:** the hybrid_union offline arm of context_selection runs the whole case set with no model call
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When:** a single real case runs end to end and is hand-read: esoi run claude_code_ab --impl warm_claude --only CAB-001 --max-calls 3
- live [real=yes | max-age-days=90 | tier=4]
  - **When:** a person approved the spend under the metric run policy

**Solution ids:**
- [retrieve-context-within-a-token-budget](#retrieve-context-within-a-token-budget) (Retrieve context within a token budget)

**Measuring solution ids:**
- [measurement-harness](../../../self/measuring_methods/SPECS.md#measurement-harness)
- [reference-set-check](../../../self/measuring_methods/SPECS.md#reference-set-check)
- [resource-metering](../../../self/measuring_methods/SPECS.md#resource-metering)
- [real-use-replay](../../../self/measuring_methods/SPECS.md#real-use-replay)
- [parent-confirmation](../../../self/measuring_methods/SPECS.md#parent-confirmation)

**Command:** esoi run context_selection --impl hybrid_union; esoi run card_quality --impl seeded_keyword_store; esoi run claude_code_ab --impl idf_hint

**Parent metric ids:**
- [metric-admit-to-the-mind](../../SPECS.md#metric-for-prepare-information-for-the-mind)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Expiration, Parameters, Ideal ids.

### Metric for Give each request the person's own Quest context (resolve-references)

<!-- esoi-base: purpose=3188f911 cascading_conditionals=4a64665a formula=99ce181c cascading_conditionals_when=981ba6c0 solution_ids=6643fd32 measuring_solution_ids=ef3edf3e command=f7becf86 parent_metric_ids=a34a6638 -->

**Metric id:** metric-resolve-references · **Measures:** [quest-context](../../../body/SPECS.md#quest-context)

**Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](../../../self/measuring_methods/SPECS.md#measurement-harness))
> - **scripted-check** ([scripted-check](../../../self/measuring_methods/SPECS.md#scripted-check))

**Purpose:** The pass rate, passed cases out of cases run, of the live implementation on the rule's cases, recorded as a row of the results file pinned to the commit and the cases hash; a rule holds or does not, so the implementations are never ranked and a deliberately broken baseline must fail the same cases.

**Cascading conditionals:**
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When:** the card_resolvers offline arm of resolve_references runs the whole case set with no model call

**Solution ids:**
- [quest-context](../../../body/SPECS.md#quest-context) (Give each request the person's own Quest context)

**Measuring solution ids:**
- [measurement-harness](../../../self/measuring_methods/SPECS.md#measurement-harness)
- [scripted-check](../../../self/measuring_methods/SPECS.md#scripted-check)

**Command:** esoi run resolve_references --impl card_resolvers

**Parent metric ids:**
- [metric-select-context](#metric-for-retrieve-context-within-a-token-budget)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Expiration, Parameters, Ideal ids.

### Metric for Search cards and specifications together

<!-- esoi-base: purpose=b842840f cascading_conditionals=4a64665a formula=99f65e94 cascading_conditionals_when=621e97c0 solution_ids=7eb45251 measuring_solution_ids=8ae96da0 command=fd5fe8c4 parent_metric_ids=a34a6638 -->

**Metric id:** metric-search-cards-and-specs · **Measures:** [search-cards-and-specs](#search-cards-and-specs)

**Formula:** [(measurement-harness, 0.25), (reference-set-check, 0.25), (resource-metering, 0.25), (parent-confirmation, 0.25)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](../../../self/measuring_methods/SPECS.md#measurement-harness))
> - **reference-set-check** ([reference-set-check](../../../self/measuring_methods/SPECS.md#reference-set-check))
> - **resource-metering** ([resource-metering](../../../self/measuring_methods/SPECS.md#resource-metering))
> - **parent-confirmation** ([parent-confirmation](../../../self/measuring_methods/SPECS.md#parent-confirmation))

**Purpose:** Per arm on the same cases: the mixed-case pass rate (every expected card and record present, no more than the ceiling returned, the "no solution yet" mark where expected), the spec_selection balanced score and the context_selection pass rate on their own cases, and model calls per assembly; one row per run pinned to the commit and the cases hash. An arm that drops either existing metric does not win.

**Cascading conditionals:**
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When:** the solutions_and_problems_with_links offline arm of context_and_specs runs the whole case set with no model call

**Solution ids:**
- [search-cards-and-specs](#search-cards-and-specs) (Search cards and specifications together)

**Measuring solution ids:**
- [measurement-harness](../../../self/measuring_methods/SPECS.md#measurement-harness)
- [reference-set-check](../../../self/measuring_methods/SPECS.md#reference-set-check)
- [resource-metering](../../../self/measuring_methods/SPECS.md#resource-metering)
- [parent-confirmation](../../../self/measuring_methods/SPECS.md#parent-confirmation)

**Command:** esoi run context_and_specs --impl solutions_and_problems_with_links; esoi run spec_selection --impl solutions_and_problems_with_links; esoi run context_selection --impl solutions_and_problems_with_links

**Parent metric ids:**
- [metric-select-context](#metric-for-retrieve-context-within-a-token-budget)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Expiration, Parameters, Ideal ids.

### Metric for Index by meaning

<!-- esoi-base: purpose=87c9fb48 cascading_conditionals=2b4e5f28 formula=4e9aeaed cascading_conditionals_when=9c92375c solution_ids=d838e880 measuring_solution_ids=d1df679e command=efb17e89 parent_metric_ids=5eac7e06 -->

**Metric id:** metric-index-by-meaning · **Measures:** [index-by-meaning](#index-by-meaning)

**Formula:** [(measurement-harness, 0.3333), (reference-set-check, 0.3333), (resource-metering, 0.3333)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](../../../self/measuring_methods/SPECS.md#measurement-harness))
> - **reference-set-check** ([reference-set-check](../../../self/measuring_methods/SPECS.md#reference-set-check))
> - **resource-metering** ([resource-metering](../../../self/measuring_methods/SPECS.md#resource-metering))

**Purpose:** The pass rate, passed cases out of cases run, of each implementation on the same cases, with the recorded cost as the tie-break; each run is one row of the results file pinned to the commit and the cases hash, and the leaderboard compares rows only when the hash matches. Cannot see: A card is embedded from its first 2000 characters, so VEC-012 (answer at the end of a long card) misses.

**Cascading conditionals:**
- idea [kind=idea | scale=default | tier=1]
  - **When:** a new alternative is described: rate its description on the five questions of the scale before it is built
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When:** the qdrant_embedded offline arm of vector_recall runs the whole case set with no model call
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When:** a single real case runs end to end and is hand-read: esoi run vector_recall --impl qdrant_embedded --only VEC-001 --max-calls 0

**Solution ids:**
- [index-by-meaning](#index-by-meaning) (Index by meaning)

**Measuring solution ids:**
- [measurement-harness](../../../self/measuring_methods/SPECS.md#measurement-harness)
- [reference-set-check](../../../self/measuring_methods/SPECS.md#reference-set-check)
- [resource-metering](../../../self/measuring_methods/SPECS.md#resource-metering)

**Command:** esoi run vector_recall --impl qdrant_embedded

**Parent metric ids:**
- [metric-admit-to-the-mind](../../SPECS.md#metric-for-prepare-information-for-the-mind)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Expiration, Parameters, Ideal ids.
