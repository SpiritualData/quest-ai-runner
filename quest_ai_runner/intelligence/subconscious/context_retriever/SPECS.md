# Specifications of context_retriever

**Chosen Context**
*Generated from the CSV files in this folder by `esoi check --write-docs` (or `esoi specs pages`). You may edit the fields below, here on GitHub or in an editor: write each field as `**Name**: text`, a list as bullets, a new specification as a `### new` heading with its fields under the kind it belongs to. A field written by a person carries `[human]` inside its bold name (generated; leave it as it is). Then run `esoi specs apply`, which writes your changes into the CSV files; `esoi check` reports a page with changes not yet applied. Lines that start with `>` are generated and are not read back.*

**Go to**: [Overview of this folder](README.md) · Parent intent: [Subconscious](../SPECS.md#subconscious)

## Intent

### context_retriever

<!-- esoi-base: name=4263a71d vision_statement=825d0302 implements=0a967177 opportunities=f5c05554 uses_solution_ids=6643fd32 artifacts=d13780e8 description=5f118f08 advantages=44c027a0 disadvantages=805d8a75 solution_coherence=7064aa57 -->

**Name**: Chosen Context

**Vision statement**: The planner reads the material the request concerns, however the request is worded.

**Implements**: [choose-the-context](../SPECS.md#choose-the-context) (Choose The Context)

**Opportunities**: Which material a planner reads is a retrieval problem with its own alternatives and its own public evidence, which the parent solution does not weigh: lexical, vector and hybrid rankers over a person's cards, files and conversations, a ranker per representative, references that must resolve to current text without failing a turn, and one ranking that holds the cards and the specification records of a repository together so a run also sees when no solution covers its request. Public benchmarks of similar rankers are shown beside the measurements made here.

**Uses solution ids**:
- [quest-context](../../../body/SPECS.md#quest-context) (Quest Context)

**Artifacts**:
- [quest_ai_runner/intelligence/subconscious/area_context_retriever.py](../area_context_retriever.py)

**Description**: The lane's context assembler, reference resolver, mixed card and specification search and vector index, each handed in as a seat and built on first use; each line delegates to the member that owns it.

**Advantages**: Built; adds nothing before the reply and changes nothing the lane's assembler returns; the members stay separately measured and swappable.

**Disadvantages**: The assembler the lane runs is still chosen in the lane's configuration, not by this arm.

**Solution coherence**: Choose The Context gives the request the material a request concerns, however it is worded. Context Retriever ranks the cards, files and conversations and keeps what is confident enough. Index By Meaning finds a card by what it means, so a question phrased differently still reaches it. Spec Selection returns the few specification records that bear on a request. Search Cards And Specs shows the cards and specification records together, and says when no solution covers a problem.

> Not filled in (add a line such as `**Solution diagram**: text` to fill one): Solution diagram.

## Problems

### prob-app-help-unreliable

<!-- esoi-base: name=bf372933 description=0ee58188 who_has_it=b38b36f3 significance=f31251a3 impediment=819d619b workarounds=0fe1baa5 solution_ids=818da98b ideal_ids=11a2e27c parent_problem_ids=4421a273 -->

**Name**: Unreliable Help With The App

**Description**: Questions about how to use Quest, or what its AI can do for the person, are answered from guesses instead of the product's documentation and actual reach: the AI describes a capability it does not have, or says it cannot do something it can.

**Who has it**: New users finding their way around the app, and team members who use only a fraction of its features.

**Significance**: Guiding a person through the app is one of the AI's largest opportunities: a person who cannot find a feature does not use it, and a person told the AI cannot do something often stops asking. In production one person was told about a submission script that does not exist and two others were told AI work was switched off in their settings when the request could have been done.

**Impediment**: A usage question has to be told apart from a request to act; the documentation changes with every release; what the AI can reach differs per person, team and deployment, and a model fills a gap in its prompt with a plausible capability.

**Workarounds**: The product documentation kept current and included in the chat's context; the message router; tool descriptions with when-to-use text; an answer check that flags claims of unexecuted work.

**Solution ids**:
- [quest-context](../../../body/SPECS.md#quest-context) (Quest Context)
- [spec-selection](#spec-selection) (Spec Selection)
- [search-cards-and-specs](#search-cards-and-specs) (Search Cards And Specs)

**Ideal ids**:
- [ideal-self-explaining-app](#ideal-self-explaining-app) (Self-Explaining App)

**Parent problem ids**:
- [QP2](../../../body/SPECS.md#qp2) (Help That Does Not Know The Person)

> Not filled in (add a line such as `**Constraints**: text` to fill one): Constraints.

## Ideals

### ideal-self-explaining-app

<!-- esoi-base: name=ee835a2e principle=f95673d3 state_description=bd077c39 hints_of_measurement=1a2f9982 problem_ids=ba819c74 solution_ids=818da98b parent_ideal_ids=4b361c2b -->

**Name**: Self-Explaining App

**Principle**: Any question about how to use the app gets a correct answer from its own documentation, and the AI knows what it can do.

**State description**: A new user asks how to do something and is shown the way; nobody is told the AI cannot do something it can.

**Hints of measurement**: Usage questions are recognised and answered correctly from the documentation; claims about what the AI can do in the app are true.

**Problem ids**:
- [prob-app-help-unreliable](#prob-app-help-unreliable) (Unreliable Help With The App)

**Solution ids**:
- [quest-context](../../../body/SPECS.md#quest-context) (Quest Context)
- [spec-selection](#spec-selection) (Spec Selection)
- [search-cards-and-specs](#search-cards-and-specs) (Search Cards And Specs)

**Parent ideal ids**:
- [QI2](../../../body/SPECS.md#qi2) (Personally Grounded Help)

## Solutions

> **Solutions of this intent at a glance** (generated)
>
> - [context-retriever](#context-retriever) Chosen now: [Blind text search](#context-retrieverblind_grep) (it is the one selected). The metric's leader is [BM25 and dense fused by reciprocal rank (hub)](#context-retrieverhub_hybrid_rrf).
> - [index-by-meaning](#index-by-meaning): Embeds each item and ranks stored items by how close their meaning is to the question. Chosen now: [Qdrant-backed vector store](#index-by-meaningqdrant) (it is the one selected).
> - [spec-selection](#spec-selection): Select the records an input concerns from a specification index, and return none when no record concerns it. Chosen now: [Lexical vector gated](#spec-selectionlexical-vector-gated) (it is the one selected and it leads the metric, 70 of 76 cases).
> - [search-cards-and-specs](#search-cards-and-specs): Select a run's cards and specification records from one combined search, labelled by kind and by source. Chosen now: [Cards, solutions and problems ranked; intents, ideals and metrics reached thr...](#search-cards-and-specssolutions_and_problems_with_links) (it is the one selected and the metric determines it best, 14 of 17 cases).

### context-retriever

<!-- esoi-base: name=f1396ceb metric_ids=a34a6638 implementations=a4ad0cc2 interface_name=1c0b8b99 selected=695863e2 authoritative_metric_id=a34a6638 adopts=ac242b91 -->

> Chosen now: [Blind text search](#context-retrieverblind_grep) (it is the one selected). The metric's leader is [BM25 and dense fused by reciprocal rank (hub)](#context-retrieverhub_hybrid_rrf).

**Name**: Context Retriever

**Description**:

**Purpose**:

**Approach**:

**Measures of success**:

**Milestones**:

**Metric ids**:
- [metric-select-context](#metric-select-context)

**Implementations**:
- [idf_docstrings](#context-retrieveridf_docstrings) (Field-weighted keyword arm)
- [idf_paths_only](#context-retrieveridf_paths_only) (Docstring ablation of the keyword arm)
- [blind_grep](#context-retrieverblind_grep) (Blind text search)
- [vector_bge_small](#context-retrievervector_bge_small) (Plain cosine semantic baseline)
- [hybrid_union](#context-retrieverhybrid_union) (Keyword plus vector fusion (measured live class))
- [file](#context-retrieverfile) (Card-file keyword store)
- [vector](#context-retrievervector) (Semantic card retrieval)
- [hybrid](#context-retrieverhybrid) (Parallel keyword and vector fusion)
- [bm25](#context-retrieverbm25) (Exact-content BM25 arm)
- [rep](#context-retrieverrep) (Per-agent preference wrapper)
- [composite](#context-retrievercomposite) (Ordered assembler composition)
- [seeded_keyword_store](#context-retrieverseeded_keyword_store) (Seeded keyword card-quality arm)
- [seeded_keyword_open](#context-retrieverseeded_keyword_open) (Open-gate ablation of the card-quality arm)
- [live_updater_hybrid](#context-retrieverlive_updater_hybrid) (Live learner plus hybrid store arm)
- [idf_hint](#context-retrieveridf_hint) (Offline warm-hint builder)
- [cold_claude](#context-retrievercold_claude) (Agent without hint)
- [warm_claude](#context-retrieverwarm_claude) (Agent with hint)
- [hub_per_file_symbols](#context-retrieverhub_per_file_symbols) (The hub's per-file card arm)
- [hub_folder_cards](#context-retrieverhub_folder_cards) (One card per folder, from the hub's card helpers)
- [hub_bm25_body](#context-retrieverhub_bm25_body) (BM25 over unit bodies (hub))
- [hub_bm25_fielded](#context-retrieverhub_bm25_fielded) (Fielded BM25 over title, path and body (hub))
- [hub_bm25_whole_files](#context-retrieverhub_bm25_whole_files) (BM25 over whole files (hub))
- [hub_dense_bge_small](#context-retrieverhub_dense_bge_small) (Dense retrieval with the local bge-small embedder (hub))
- [hub_lsi](#context-retrieverhub_lsi) (Latent semantic indexing (hub))
- [hub_hybrid_rrf](#context-retrieverhub_hybrid_rrf) (BM25 and dense fused by reciprocal rank (hub))
- [hub_feature_rerank](#context-retrieverhub_feature_rerank) (Hybrid reranked by weighted features and priors (hub))
- [hub_feature_rerank_no_priors](#context-retrieverhub_feature_rerank_no_priors) (Feature rerank without link and co-change priors (hub))
- [hub_abstaining_hybrid](#context-retrieverhub_abstaining_hybrid) (Hybrid that returns nothing when the corpus does not answer (hub))
- [hub_learned_rerank](#context-retrieverhub_learned_rerank) (Hybrid reranked by a model trained on past commits (repository) or on earlier...)
- [hub_abstaining_learned](#context-retrieverhub_abstaining_learned) (Learned reranker that returns nothing when the corpus does not answer (hub))

**Interface name**: ContextSelecting;VectorStore

**Selected**: [blind_grep](#context-retrieverblind_grep) (Blind text search)

**Authoritative metric id**: [metric-select-context](#metric-select-context)

**Adopts**: @hub/context-retriever

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations**: text`.

> Not filled in (add a line such as `**Out of scope**: text` to fill one): Out of scope, Knowledge, Tags, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Problem ids, Ideal ids, Change driver, Delegates to, Specializes.

### index-by-meaning

<!-- esoi-base: name=df489bd6 description=8fe3d2b3 purpose=7717844d approach=a298b2df out_of_scope=7e993075 measures_of_success=23a43eb3 milestones=0ec92cca knowledge=6acc11b7 parameters=92d087f1 inputs=04fdf420 outputs=92247f2d effects=04940e5e usage_notes=94b62295 application_question=8656b43e problem_ids=4421a273 ideal_ids=4b361c2b metric_ids=8dcb4f31 implementations=cfc35d18 interface_name=c547afb8 selected=cfc35d18 authoritative_metric_id=8dcb4f31 delegates_to=b32fec73 specializes=ac242b91 milestones_sentence=19263dbf -->

> Chosen now: [Qdrant-backed vector store](#index-by-meaningqdrant) (it is the one selected).

**Name**: Index By Meaning

**Description**: A card is found by what it means, however the question is worded.

**Purpose**: Helps a person or a run find the card or note they need by meaning, including when they ask in different words.

**Approach**: Embeds each item and ranks stored items by how close their meaning is to the question.

**Out of scope**: Looking up an exact identifier or literal string, which needs keyword or content search, keeping the record of the cards it indexes (persist-cards does that) and choosing which cards a request reads (context-retriever does that).

**Measures of success**: The labelled card is among the first few results for most questions, mostly paraphrases, and median and tail latency stay under the interactive caps at the stated corpus size.

**Milestones**:
- labelled-card-among [metric=metric-index-by-meaning@tier-3]
  - **Sentence**: The labelled card is among the first three results for most questions, and median and tail query latency stay under the interactive caps at a fixed corpus size, measured against a Qdrant server.

**Knowledge**: Embedding only the start of a long item loses facts near its end, an incident pinned by a failing case. Latency of an embedded local store is not the latency of a networked server, and the local embedder is smaller than the deployed one. Multi-tenant isolation by payload filter is preferred over a collection per tenant.

**Parameters**: Collection prefix, storage path or server url, embedder and vector size, and per-call scope and number of results.

**Inputs**: A query string and optional scope for search; item dictionaries with id, text, payload and fingerprint for upsert and sync.

**Outputs**: Ranked hits with id, score, text and payload for search; counts for sync and count; the number deleted for eviction.

**Effects**: Writes embedded points to the collection and re-embeds only items whose fingerprint changed; never raises, returning empty or zero on error.

**Usage notes**: Call sync on every run to keep the index fresh, pass a scope so private points stay private, and treat unscoped points as shared. Add a second store by implementing the protocol.

**Application question**: What do you want to find by meaning, and how many results do you want back?

**Problem ids**:
- [QP2](../../../body/SPECS.md#qp2) (Help That Does Not Know The Person)

**Ideal ids**:
- [QI2](../../../body/SPECS.md#qi2) (Personally Grounded Help)

**Metric ids**:
- [metric-index-by-meaning](#metric-index-by-meaning)

**Implementations**:
- [qdrant](#index-by-meaningqdrant) (Qdrant-backed vector store)

**Interface name**: MeaningIndexing

**Selected**: [qdrant](#index-by-meaningqdrant) (Qdrant-backed vector store)

**Authoritative metric id**: [metric-index-by-meaning](#metric-index-by-meaning)

**Delegates to**:
- [persist-cards](../../../body/internal_context/SPECS.md#persist-cards) (Persist Cards)
- [context-retriever](#context-retriever) (Context Retriever)

**Specializes**: @hub/context-retriever

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations**: text`.

> Not filled in (add a line such as `**Tags**: text` to fill one): Tags, Change driver, Adopts.

### spec-selection

<!-- esoi-base: name=c0c42a89 description=6d62ef8d purpose=8fddd66f approach=72a4b314 out_of_scope=b177169a measures_of_success=b0cf1122 milestones=a92e45eb knowledge=25406145 parameters=e331291b inputs=1e35e8f4 outputs=f8aadd64 effects=226ec637 usage_notes=a84e9b70 application_question=b1a4f385 problem_ids=ba819c74 ideal_ids=11a2e27c metric_ids=38ca078b implementations=a0d0c561 interface_name=68e876b9 selected=969b3a17 authoritative_metric_id=38ca078b delegates_to=21aff281 specializes=ac242b91 milestones_sentence=b302b610 -->

> Chosen now: [Lexical vector gated](#spec-selectionlexical-vector-gated) (it is the one selected and it leads the metric, 70 of 76 cases).

**Name**: Spec Selection

**Description**: The few specification records a request concerns are the ones in view.

**Purpose**: Choose, from an ESOI specification index, the few records a new request concerns and their linked records, so the work starts from the intent that applies.

**Approach**: Select the records an input concerns from a specification index, and return none when no record concerns it.

**Out of scope**: Building the specification index, reading the chosen records in full, and ranking context cards (context-retriever does that).

**Measures of success**: On labelled inputs every expected record is selected; a failed vector or model call never removes a candidate; calls equal batches. Standing conditions: The records an input concerns are selected from the whole tree in one model call's latency, with no invented ids and no loss when a call fails.

**Milestones**:
- labelled-requests-passed [metric=metric-spec-selection@tier-4]
  - **Sentence**: Labelled requests passed by the gated lexical and vector arm: 76 of 76, with every expected record present and no more than the ceiling returned.

**Knowledge**: The ESOI specification index (version 1 JSON: entries, weighted terms, document frequencies); TF-IDF and reciprocal rank fusion; parallel batched LLM selection as in the card filter.

**Parameters**: k_lexical, k_vector, batch_size, max_workers, expand, model.

**Inputs**: The request text, the loaded index, an optional model provider, an optional vector search callable returning entry ids.

**Outputs**: A SpecSelection: ids best first then linked ids, the candidates shown to the model, which source proposed each, the number of calls and failed batches.

**Effects**: One cheap model call per batch of candidates; none without a provider.

**Usage notes**: Load the index with load_spec_index (write it with `esoi spec index --out FILE`; its digest says when it is stale), pass the run's provider and the consumer's own vector search over the same entries, then read in full only the returned ids.

**Application question**: What are you trying to do, and how widely should the search reach for matching specification records?

**Problem ids**:
- [prob-app-help-unreliable](#prob-app-help-unreliable) (Unreliable Help With The App)

**Ideal ids**:
- [ideal-self-explaining-app](#ideal-self-explaining-app) (Self-Explaining App)

**Metric ids**:
- [metric-spec-selection](../../critical_thinking/esoi_application/SPECS.md#metric-spec-selection)

**Implementations**:
- [lexical-vector-llm](#spec-selectionlexical-vector-llm) (Lexical TF-IDF, optional vector search, parallel batched model judging)
- [lexical-only](#spec-selectionlexical-only) (Lexical top few only)
- [lexical-vector-gated](#spec-selectionlexical-vector-gated) (Lexical vector gated)
- [quest-records-idf](#spec-selectionquest-records-idf) (Rarity-weighted overlap for one quest's milestones)

**Interface name**: select_specs

**Selected**: [lexical-vector-gated](#spec-selectionlexical-vector-gated) (Lexical vector gated)

**Authoritative metric id**: [metric-spec-selection](../../critical_thinking/esoi_application/SPECS.md#metric-spec-selection)

**Delegates to**:
- [esoi-application](../../critical_thinking/SPECS.md#esoi-application) (ESOI Application)

**Specializes**: @hub/context-retriever

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations**: text`.

> Not filled in (add a line such as `**Tags**: text` to fill one): Tags, Change driver, Adopts.

### search-cards-and-specs

<!-- esoi-base: name=df7037e2 description=4c70ae34 purpose=51aa0a8a approach=572ce00f out_of_scope=615ed786 measures_of_success=00c7119a milestones=6766e83c knowledge=1e9fd727 parameters=4a4aeaf1 inputs=1c016871 outputs=6d535e48 effects=13b7b9a6 usage_notes=9e0fb827 application_question=4e845b7e problem_ids=ba819c74 ideal_ids=11a2e27c metric_ids=4bc179e8 implementations=a50696f0 interface_name=14dfa75c selected=2d3d0b58 authoritative_metric_id=4bc179e8 delegates_to=34b131bf specializes=ac242b91 milestones_sentence=cf4de355 -->

> Chosen now: [Cards, solutions and problems ranked; intents, ideals and metrics reached thr...](#search-cards-and-specssolutions_and_problems_with_links) (it is the one selected and the metric determines it best, 14 of 17 cases).

**Name**: Search Cards And Specs

**Description**: One search shows the cards and specification records a run concerns.

**Purpose**: Help each run see the cards and specification records it concerns in one ranked set, and see when no solution covers its request yet.

**Approach**: Select a run's cards and specification records from one combined search, labelled by kind and by source.

**Out of scope**: Drafting the wording of a new solution, which a run does when this search reports that none covers the request (esoi-application does that); its arms use spec-selection for records and context-retriever for cards.

**Measures of success**: On the mixed cases the expected cards and records are in view under one budget; a request with no solution yet returns its problem or intent with "no solution yet"; on each half neither existing metric drops; an assembly makes one model call or none. Standing conditions: Never copy a record into a card store. Label every result with its kind and its source.

**Milestones**:
- combined-labelled-case [met=2026-10-22 | metric=metric-search-cards-and-specs@tier-2]
  - **Sentence**: A combined labelled case set exists, with requests whose right answer mixes cards and records, requests with no solution yet, and requests that match only an ideal or a metric.
- merged-pipeline-scores [metric=metric-search-cards-and-specs@tier-2]
  - **Sentence**: The merged pipeline scores at or above the recorded spec_selection balanced score and context_selection pass rate on their own cases, and ahead of the two separate pipelines on the mixed cases.

**Knowledge**: How the two pipelines differ today, stage by stage. Candidates: cards from the card repository; records from the ESOI spec index, rebuilt when a record file changes. Lexical: IDF over a card's name, keywords, summary, terms, symbols and content (adapters/context_store_assembly.py), against field-weighted TF-IDF over the index's own terms (core/spec_selection.py). Vector: the card vector store or the Quest backend's search, against an injected local embedder over record lines (core/repo_specs.py). Fusion: weighted reciprocal-rank fusion with keyword above vector (select_context/hybrid_context_assembler.py), against plain reciprocal-rank fusion. Choice: a balanced-tier filter and a consolidation pass (core/card_filter.py), against a confidence gate that calls a model only for an unclear case. Output: a card result carries no kind, a record result does. Wiring: cards are assembled at the start of every run (core/orchestrator_run_begin.py); records only through tools (core/tools_repo_specs.py) or the deep-goal slice (core/spec_slice.py). A mounted store is read in place and never copied; the same principle holds for records. Context a run needs that is not a solution, read against the evolvable-structure skill: ideals decide what better means ("there are one or more ideals defined for every solution, and a practical metric to compare how well each implementation achieves the relevant ideals"), so a run choosing among alternatives or writing a new solution needs them; metrics are how a change is judged ("alternative implementations are compared via metrics"); an intent's vision statement settles which way to go when a request is ambiguous; problems are the entry point when nothing is built yet ("all solutions are motivated by a defined problem"). Reached by link in the working default: a solution brings its ideals, its metrics and its intent's frame; a problem brings its ideals and its intent. Not reached: a request whose words match only an ideal or a metric, when neither the linked problem nor the linked solution matches it; an intent whose folder holds no problem or solution. Folding the names of a solution's ideals and metric into its searchable text, as a card folds in its keywords, is the planned remedy, unmeasured. Tags (esoi/tags.csv) are a cheap filter or boost for the same search, planned and unmeasured.

**Parameters**: Candidate pool size per source, fusion weights per source and kind, the gate thresholds, which record kinds are ranked directly and which are reached through links, whether tags filter or boost, the shared character budget, and the assembly deadline.

**Inputs**: The task text and run metadata (scope tags, deadline), the card repository and vector store, and the ESOI spec index of the repository root when one is found.

**Outputs**: One assembled context: ranked items, each with its kind (card, or a record kind), source and id, the linked records each brings, a "no solution yet" mark on a problem or intent that no solution serves, the rendered view under one budget, and the sources for the answer's explanation.

**Effects**: Reads cards and records and writes neither; at most one cheap model call, none for a clear or an empty case.

**Usage notes**: Built: solutions_and_problems_with_links (core/unified_search.py, with adapters/card_views.py for a card store) answers the read-only tool search_cards_and_specs beside find_specs. A run's context is still assembled by the two pipelines side by side (two_pipelines), and what is selected follows the metric: on 2026-10-22 the merged arm led the mixed cases but held neither half against the best free arm on its own cases (spec_selection, context_selection; numbers in the results log), so two_pipelines stays selected. every_record_a_view stays recorded as the alternative and is not built. A "no solution yet" result is the trigger for the run to define a solution, recorded through track-runs-on-records.

**Application question**: What do you want to find in your cards and specification, and how much text may come back?

**Problem ids**:
- [prob-app-help-unreliable](#prob-app-help-unreliable) (Unreliable Help With The App)

**Ideal ids**:
- [ideal-self-explaining-app](#ideal-self-explaining-app) (Self-Explaining App)

**Metric ids**:
- [metric-search-cards-and-specs](#metric-search-cards-and-specs)

**Implementations**:
- [two_pipelines](#search-cards-and-specstwo_pipelines) (Two pipelines side by side (today))
- [every_record_a_view](#search-cards-and-specsevery_record_a_view) (Every record kind ranked beside cards (planned))
- [solutions_and_problems_with_links](#search-cards-and-specssolutions_and_problems_with_links) (Cards, solutions and problems ranked; intents, ideals and metrics reached thr...)

**Interface name**: search_cards_and_specs

**Selected**: [solutions_and_problems_with_links](#search-cards-and-specssolutions_and_problems_with_links) (Cards, solutions and problems ranked; intents, ideals and metrics reached thr...)

**Authoritative metric id**: [metric-search-cards-and-specs](#metric-search-cards-and-specs)

**Delegates to**:
- [spec-selection](#spec-selection) (Spec Selection)
- [context-retriever](#context-retriever) (Context Retriever)
- [esoi-application](../../critical_thinking/SPECS.md#esoi-application) (ESOI Application)

**Specializes**: @hub/context-retriever

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations**: text`.

> Not filled in (add a line such as `**Tags**: text` to fill one): Tags, Change driver, Adopts.

## Implementations

### spec-selection:lexical-vector-llm

<!-- esoi-base: solution_id=b7757a2d name=28db5411 description=98c2e78b advantages=0029851d disadvantages=bfe95b96 artifacts=086b23b0 -->

**Solution id**: [spec-selection](#spec-selection) (Spec Selection)

**Name**: Lexical TF-IDF, optional vector search, parallel batched model judging

**Description**: Field-weighted TF-IDF over the index's own terms proposes candidates; an injected vector search proposes more, fused by reciprocal rank; the candidates' one-line descriptions are cut into batches and a cheap model judges all batches in parallel; ids not offered are dropped, a failed batch keeps its candidates, and each selected record brings its links.

**Advantages**: Words, meaning and judgement each do what they are good at; latency is one call; degrades to the lexical candidates when a model or vector call fails.

**Disadvantages**: Costs one cheap model call per batch of candidates; the vector search is the consumer's to supply.

**Artifacts**:
- [quest_ai_runner/intelligence/critical_thinking/esoi_application/spec_selection.py](../../critical_thinking/esoi_application/spec_selection.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### spec-selection:lexical-only

<!-- esoi-base: solution_id=b7757a2d name=484eb4b6 description=e634f481 advantages=d0fd05a7 disadvantages=16dd6233 artifacts=086b23b0 -->

**Solution id**: [spec-selection](#spec-selection) (Spec Selection)

**Name**: Lexical top few only

**Description**: The best few lexical matches and their links, with no vector search and no model.

**Advantages**: Free and instant; the baseline for what the rest adds.

**Disadvantages**: Misses a record that shares no word with the request, and cannot tell a keyword match that does not apply.

**Artifacts**:
- [quest_ai_runner/intelligence/critical_thinking/esoi_application/spec_selection.py](../../critical_thinking/esoi_application/spec_selection.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### spec-selection:lexical-vector-gated

<!-- esoi-base: solution_id=b7757a2d name=ac26cd00 description=b3ea0607 advantages=e0e5a0e9 disadvantages=73fdb001 artifacts=086b23b0 -->

**Solution id**: [spec-selection](#spec-selection) (Spec Selection)

**Name**: Lexical vector gated

**Description**: Lexical plus vector candidates, then a confidence gate: a clear case is answered from the two searches' agreement and an empty case returns nothing, both with no model call; every other request costs one call that judges the best ``GATE_POOL`` candidates together. Cheaper and faster than judging every request in batches, with the model kept for the requests that need it. With no provider the ambiguous requests return the best fused candidates.

**Advantages**: One model call (or none) per request instead of one per batch: a clear case and an empty case are answered from the two searches alone, so it is cheaper and faster than judging every request. Selected because: the 2026-10-20 run of metric-spec-selection on the labelled requests (the results log has the commit and the cases) ranked lexical-vector-gated first on the balanced score, above lexical-vector-llm (which returned a crowd), lexical-vector and lexical-only

**Disadvantages**: The gate thresholds are tuned on this dataset and can answer a clear-looking wrong case without a model's check; needs a vector search that returns scores.

**Artifacts**:
- [quest_ai_runner/intelligence/critical_thinking/esoi_application/spec_selection.py](../../critical_thinking/esoi_application/spec_selection.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### spec-selection:quest-records-idf

<!-- esoi-base: solution_id=b7757a2d name=e442dd0a description=b529aad2 advantages=f31c7597 disadvantages=3b3956ab artifacts=086b23b0 -->

**Solution id**: [spec-selection](#spec-selection) (Spec Selection)

**Name**: Rarity-weighted overlap for one quest's milestones

**Description**: Scores each milestone record of a pinned quest by the words a short cue shares with its name, metric names and text, each word weighted by how rare it is among the milestones; returns the best and any near-equal one in the quest's own order. No model, no vector search.

**Advantages**: Free and instant; finds the milestone a cue such as 'get the store release moving' concerns from the quest's own records, which a code-oriented spec index does not hold.

**Disadvantages**: Words only: a cue that shares no word with its milestone finds nothing, and no recorded measure with this metric yet.

**Artifacts**:
- [quest_ai_runner/intelligence/critical_thinking/esoi_application/spec_selection.py](../../critical_thinking/esoi_application/spec_selection.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### context-retriever:idf_docstrings

<!-- esoi-base: solution_id=6362c6e4 name=96d2ae39 description=53297b05 advantages=eb824af1 disadvantages=a046e8c6 artifacts=86344d03 -->

**Solution id**: [context-retriever](#context-retriever) (Context Retriever)

**Name**: Field-weighted keyword arm

**Description**: Runs the production keyword store over one deterministic card per file (name, symbols, docstring summary), scoring task tokens with field-weighted inverse document frequency and returning the files of the ranked cards, with the confidence gate off so a ranking always comes back.

**Advantages**: No model, no network, no embedder; strong on exact identifiers and symptoms and the best cheap arm in the measured set. Is the live keyword path, so it tracks production.

**Disadvantages**: Blind to meaning: a paraphrase sharing no rare word with a card misses. Quality depends on docstrings being present and informative.

**Artifacts**:
- [evaluation/components/context_selection/impls/idf_docstrings.py](../../../../evaluation/components/context_selection/impls/idf_docstrings.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### context-retriever:idf_paths_only

<!-- esoi-base: solution_id=6362c6e4 name=dd581b18 description=b29eeaf6 advantages=93b22c44 disadvantages=d31a82fc artifacts=91a5605a -->

**Solution id**: [context-retriever](#context-retriever) (Context Retriever)

**Name**: Docstring ablation of the keyword arm

**Description**: The same keyword store with each card's summary and description blanked so only path tokens and symbol names remain. It is an ablation that measures how much the orientation text contributes, not a way anyone would deploy.

**Advantages**: Shows cleanly that docstring text matters, and needs no extra data. Cheapest possible card.

**Disadvantages**: Clearly worse than the full arm on paraphrase and hard tasks; relies on good file and symbol naming. Not a candidate for production.

**Artifacts**:
- [evaluation/components/context_selection/impls/idf_paths_only.py](../../../../evaluation/components/context_selection/impls/idf_paths_only.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### context-retriever:blind_grep

<!-- esoi-base: solution_id=6362c6e4 name=39649a09 description=3a23d0c3 advantages=efcbd296 disadvantages=0d416662 artifacts=1301e987 -->

**Solution id**: [context-retriever](#context-retriever) (Context Retriever)

**Name**: Blind text search

**Description**: Counts how many distinct task tokens appear anywhere in each source file and ranks by that count, with no cards, docstrings or index. It is a real method (how a coding agent finds context with grep) and the one any context layer must beat to justify existing.

**Advantages**: Trivial, needs no preparation, and finds literal strings the card text may not mention.

**Disadvantages**: Common words swamp the signal, long files win by accident, and it reads every file per task so it scales poorly. On the balanced score of file and topic cases it ranks first, because it keeps no store to charge for.

**Artifacts**:
- [quest_ai_runner/intelligence/subconscious/context_retriever/retrieval_assembler.py](retrieval_assembler.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### context-retriever:vector_bge_small

<!-- esoi-base: solution_id=6362c6e4 name=d7f25680 description=9ba87a6c advantages=ac3f9088 disadvantages=5f482e3a artifacts=a19e125a -->

**Solution id**: [context-retriever](#context-retriever) (Context Retriever)

**Name**: Plain cosine semantic baseline

**Description**: Embeds each file card with a small local embedder using the same embed text as production and ranks by cosine similarity to the embedded task. It reimplements the ranking rather than wrapping the live vector assembler, so it is a baseline for the semantic idea, not a measurement of the live class.

**Advantages**: Catches paraphrase and intent that keywords miss, and is competitive on the grown task set. Runs offline with a local model.

**Disadvantages**: Misses exact identifiers that the keyword arm nails, needs an embedder, and uses a small local embedding rather than the production one, so the result is only indicative.

**Artifacts**:
- [evaluation/components/context_selection/impls/vector_bge_small.py](../../../../evaluation/components/context_selection/impls/vector_bge_small.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### context-retriever:hybrid_union

<!-- esoi-base: solution_id=6362c6e4 name=a0a1ce33 description=4a87f190 advantages=462bdc6a disadvantages=1f0cd438 artifacts=c2990eef -->

**Solution id**: [context-retriever](#context-retriever) (Context Retriever)

**Name**: Keyword plus vector fusion (measured live class)

**Description**: Drives the real hybrid assembler offline: the live keyword store and the live vector assembler over an in-memory store are run together and fused by reciprocal rank with the vector rank at reduced weight, each arm capped, and read at the strict top few. Only the consolidating model pass is switched off.

**Advantages**: Measures the class that production actually selects, and it is the only arm that can recover a paraphrase while keeping keyword precision on identifiers.

**Disadvantages**: On the grown proxy it only ties the keyword arm on strict top few, so its extra cost (embedding, a second arm, more latency) has no measured rank benefit yet. The embedder and tasks are not production.

**Artifacts**:
- [evaluation/components/context_selection/impls/hybrid_union.py](../../../../evaluation/components/context_selection/impls/hybrid_union.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### context-retriever:file

<!-- esoi-base: solution_id=6362c6e4 name=dc39d8c5 description=ff22a84f advantages=cf97085c disadvantages=fe9b25fc artifacts=d47fec3d -->

**Solution id**: [context-retriever](#context-retriever) (Context Retriever)

**Name**: Card-file keyword store

**Description**: Stores each context card as a JSON document through a pluggable card repository and selects cards by field-weighted keyword overlap with a confidence gate. It checks each pinned file's hash and modification time to flag stale cards, renders fresh cards with typed references (files, collections, conversations) resolved at read time, and learns by updating cards after runs.

**Advantages**: Standard library only, deterministic and cheap, with stable render order and usage-aware ordering inside a card. Keeps cards fresh and lets a consumer own protected fields.

**Disadvantages**: Keyword recall only, so paraphrases miss when the gate is strict and over-select when it is open. Learning quality depends on the updater model and on the sources the cards point to.

**Artifacts**:
- [quest_ai_runner/body/internal_context/card_store/file_context_store.py](../../../body/internal_context/card_store/file_context_store.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### context-retriever:vector

<!-- esoi-base: solution_id=6362c6e4 name=2d23d4e4 description=6deae4f9 advantages=18cb20dc disadvantages=59cfa2a4 artifacts=088eb39f -->

**Solution id**: [context-retriever](#context-retriever) (Context Retriever)

**Name**: Semantic card retrieval

**Description**: Searches a vector store with the task text and optionally several model-generated queries in parallel, optionally has a model review the hits, applies a raw-similarity confidence floor so an unrelated query returns nothing, resolves card references fresh, and renders survivors in a stable order by card id so prompt caches stay valid.

**Advantages**: Finds paraphrased and conceptual matches, abstains on unrelated queries, and works with any vector store behind the protocol.

**Disadvantages**: Needs an embedder and index, the agentic variants add model calls and latency, and a card is embedded from its beginning so facts deep inside a long card can be missed.

**Artifacts**:
- [quest_ai_runner/intelligence/subconscious/context_retriever/vector_context_assembler.py](vector_context_assembler.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### context-retriever:hybrid

<!-- esoi-base: solution_id=6362c6e4 name=026fd692 description=33d222d4 advantages=8680dafb disadvantages=2f055c32 artifacts=832643ad -->

**Solution id**: [context-retriever](#context-retriever) (Context Retriever)

**Name**: Parallel keyword and vector fusion

**Description**: Runs the keyword and vector assemblers in parallel, fuses their cards by reciprocal rank into one labelled view, honours a call deadline by returning the finished arm as a partial result, and can run a consolidating model pass to prefer previously useful items. If both arms are empty it returns nothing so the caller proceeds plainly.

**Advantages**: Highest recall of the live options, tolerant of one arm failing or being slow, and keeps both stores learning through shared record calls. Selected because: config.resolve_context_assembler (hybrid when QAR_VECTOR_STORE is set)

**Disadvantages**: More moving parts and cost than either arm, and the benefit over the keyword arm alone is not yet demonstrated. The union can inflate the prompt if caps are loose.

**Artifacts**:
- [quest_ai_runner/intelligence/subconscious/context_retriever/hybrid_context_assembler.py](hybrid_context_assembler.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### context-retriever:bm25

<!-- esoi-base: solution_id=6362c6e4 name=8221ce68 description=03ea40e6 advantages=8a3330ff disadvantages=98870c4e artifacts=fc8e0015 -->

**Solution id**: [context-retriever](#context-retriever) (Context Retriever)

**Name**: Exact-content BM25 arm

**Description**: Indexes the actual text of files in a corpus with BM25, refreshing only files whose hash changed, and optionally has a model generate several keyword queries that are searched in parallel and merged by best score per path.

**Advantages**: Finds rare identifiers and exact phrases that neither card summaries nor embeddings contain, and updates itself cheaply.

**Disadvantages**: Needs an optional dependency and indexes whole file bodies, so memory and build time grow with the corpus. It matches words, not meaning, and is not part of the measured default path.

**Artifacts**:
- [quest_ai_runner/intelligence/subconscious/context_retriever/bm25_content_store.py](bm25_content_store.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### context-retriever:rep

<!-- esoi-base: solution_id=6362c6e4 name=2e07029c description=4a2f8139 advantages=fd3292bc disadvantages=7fe12832 artifacts=7f26cd3e -->

**Solution id**: [context-retriever](#context-retriever) (Context Retriever)

**Name**: Per-agent preference wrapper

**Description**: Wraps any inner assembler, prepends the learned context preferences of the agent identity handling the run, and after a run that really consulted sources pushes one concise, de-duplicated preference back to that agent's profile. It leaves persona and corrections to the library's other paths so nothing is doubled.

**Advantages**: Captures that different agents lean on different sources, without polluting the shared card store, and degrades to no block on any failure.

**Disadvantages**: Depends on an external profile service and on the current agent being known to the worker thread. It adds a fetch per call and can only reflect what runs actually read.

**Artifacts**:
- [quest_ai_runner/intelligence/subconscious/context_retriever/rep_context_assembler.py](rep_context_assembler.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### context-retriever:composite

<!-- esoi-base: solution_id=6362c6e4 name=230e77f5 description=a4a74a73 advantages=ac2cf5d4 disadvantages=df671ea5 artifacts=d5421121 -->

**Solution id**: [context-retriever](#context-retriever) (Context Retriever)

**Name**: Ordered assembler composition

**Description**: Calls each member assembler in order, concatenates their context views, merges card ids, stale lists, sources and metadata, keeps the first tier hint, isolates a failing member, and forwards record and card rendering to the members. It also provides the walker that finds a store of a given kind inside wrapped assemblers.

**Advantages**: Lets unrelated sources be combined without a bespoke class, and one member failing never loses the others.

**Disadvantages**: Does no ranking or de-duplication across members, so overlapping sources can repeat content and the order alone decides what leads.

**Artifacts**:
- [quest_ai_runner/body/configuration/config_assembler.py](../../../body/configuration/config_assembler.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### context-retriever:seeded_keyword_store

<!-- esoi-base: solution_id=6362c6e4 name=8b0e71cc description=4158fee9 advantages=f2520069 disadvantages=a1d1e032 artifacts=cc13b4f5 -->

**Solution id**: [context-retriever](#context-retriever) (Context Retriever)

**Name**: Seeded keyword card-quality arm

**Description**: Writes cards from a small world of learned tasks with a deterministic extractor (keywords, summary, typed collection references), reads them back through the real keyword store with its default confidence gate, and a stub resolver returns identifiable fresh rows. It measures the persisted-card path (selection, fresh resolution, no leak), not a model's learning of cards.

**Advantages**: Offline and deterministic, with no model or network, and it tests the gate that prevents spraying unrelated cards.

**Disadvantages**: A paraphrase that shares no rare word is not selected at all, and the extractor is not the real learner, so card writing quality is untested.

**Artifacts**:
- [evaluation/components/card_quality/impls/seeded_keyword_store.py](../../../../evaluation/components/card_quality/impls/seeded_keyword_store.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### context-retriever:seeded_keyword_open

<!-- esoi-base: solution_id=6362c6e4 name=d9422023 description=89e5364a advantages=d7d1654a disadvantages=5fb452ce artifacts=d13aa766 -->

**Solution id**: [context-retriever](#context-retriever) (Context Retriever)

**Name**: Open-gate ablation of the card-quality arm

**Description**: The same seeded cards and real store with the confidence threshold at zero, as an older script had it. With no vector arm to filter, it selects a best-scoring card for any query, showing what the keyword arm does when it never abstains.

**Advantages**: Never misses for lack of confidence, and documents why the gate exists.

**Disadvantages**: Selects a card even for an unrelated query, so it leaks irrelevant context; it is a diagnostic, not a deployable setting.

**Artifacts**:
- [evaluation/components/card_quality/impls/seeded_keyword_open.py](../../../../evaluation/components/card_quality/impls/seeded_keyword_open.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### context-retriever:live_updater_hybrid

<!-- esoi-base: solution_id=6362c6e4 name=c6607dd9 description=4993a41c advantages=c3bea757 disadvantages=6bfa1f2d artifacts=c99a7e86 -->

**Solution id**: [context-retriever](#context-retriever) (Context Retriever)

**Name**: Live learner plus hybrid store arm

**Description**: Runs the real asynchronous card updater (a model call per learned task) into a vector-backed card repository, then assembles queries through a keyword store fused with a query-only vector arm using a similarity floor. It is the end-to-end outcome path, not yet run.

**Advantages**: Tests the full learn-then-select loop including the model's card writing and the production backend recipe.

**Disadvantages**: Needs a model backend, a vector client and an embedding key, spends tokens, is unrecorded, and its first run is expected to need shake-down.

**Artifacts**:
- [evaluation/components/card_quality/impls/live_updater_hybrid.py](../../../../evaluation/components/card_quality/impls/live_updater_hybrid.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### context-retriever:idf_hint

<!-- esoi-base: solution_id=6362c6e4 name=673a7462 description=4d0fdbf0 advantages=2e4478a0 disadvantages=86fcbaea artifacts=1b1b00d4 -->

**Solution id**: [context-retriever](#context-retriever) (Context Retriever)

**Name**: Offline warm-hint builder

**Description**: Builds the hint an agent would receive (the top few files from the keyword arm) and reports it as the answer, so the arm scores what the hint would contain without running an agent.

**Advantages**: Zero model cost, and it isolates hint quality from agent behaviour.

**Disadvantages**: Does not show that an agent actually finds files faster with the hint; it only shows the hint is right.

**Artifacts**:
- [evaluation/components/claude_code_ab/impls/idf_hint.py](../../../../evaluation/components/claude_code_ab/impls/idf_hint.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### context-retriever:cold_claude

<!-- esoi-base: solution_id=6362c6e4 name=828e2b36 description=2b35ea5c advantages=8bb61dec disadvantages=cebce2a4 artifacts=f1d2b454 -->

**Solution id**: [context-retriever](#context-retriever) (Context Retriever)

**Name**: Agent without hint

**Description**: Runs the coding agent headless in a copy of the repository with no hint and asks it to locate the file. It is the control for whether warm context helps.

**Advantages**: A fair, real-world control on the same tasks.

**Disadvantages**: Spends model tokens, needs the agent CLI, and is not recorded, so the control is unmeasured.

**Artifacts**:
- [evaluation/components/claude_code_ab/impls/cold_claude.py](../../../../evaluation/components/claude_code_ab/impls/cold_claude.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### context-retriever:warm_claude

<!-- esoi-base: solution_id=6362c6e4 name=89ec5822 description=e62b9cf5 advantages=d2b21a1c disadvantages=e96692a5 artifacts=5fc140d9 -->

**Solution id**: [context-retriever](#context-retriever) (Context Retriever)

**Name**: Agent with hint

**Description**: Runs the same headless agent given the offline keyword hint, or a deliberately wrong hint on some cases, to test both the benefit and the harm of a bad hint.

**Advantages**: Measures the real end effect the context layer is meant to have, including the cost of a misleading hint.

**Disadvantages**: Spends tokens, needs the CLI, is not recorded, and results vary run to run.

**Artifacts**:
- [evaluation/components/claude_code_ab/impls/warm_claude.py](../../../../evaluation/components/claude_code_ab/impls/warm_claude.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### search-cards-and-specs:two_pipelines

<!-- esoi-base: solution_id=7eb45251 name=c4c4e84e description=3e598a0e advantages=05c473fa disadvantages=e16798d2 artifacts=7d1165b8 -->

**Solution id**: [search-cards-and-specs](#search-cards-and-specs) (Search Cards And Specs)

**Name**: Two pipelines side by side (today)

**Description**: select-context assembles cards into every run's context, and spec-selection answers the find_specs family of tools and the deep-goal slice, each with its own index, stages, budget and output. Declared as two_pipelines in core/unified_search.py: the cards an injected select-context assembler returns, then the records lexical_vector_gated returns over the record views with one link each, side by side and unchanged.

**Advantages**: Both are built and measured; each is tuned to its own kind of item.

**Disadvantages**: Duplicated stages and model calls; records are not in a run's context unless it calls a tool; no shared budget; card results carry no kind.

**Artifacts**:
- [quest_ai_runner/intelligence/subconscious/context_retriever/unified_search.py](unified_search.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### search-cards-and-specs:every_record_a_view

<!-- esoi-base: solution_id=7eb45251 name=b2e3ab4e description=6ea3429b advantages=10799fbc disadvantages=edbba4eb -->

**Solution id**: [search-cards-and-specs](#search-cards-and-specs) (Search Cards And Specs)

**Name**: Every record kind ranked beside cards (planned)

**Description**: Planned. Each ESOI record (intent, problem, ideal, solution, metric) is a read-only view keyed by source and record id, read from esoi/*.csv at query time and ranked with the cards in one lexical stage, one vector stage, one fusion and one gated model choice.

**Advantages**: Simplest merge: one candidate pool, nothing about records left out of ranking.

**Disadvantages**: Intents, ideals and metrics compete for the budget with the items a run acts on; a run may get the why without the solution it serves; more candidates for the model to judge. It does reach a request that matches only an ideal or a metric.

> Not filled in (add a line such as `**Artifacts**: text` to fill one): Artifacts, Sub intent, Uses solution ids.

### search-cards-and-specs:solutions_and_problems_with_links

<!-- esoi-base: solution_id=7eb45251 name=38c1c9da description=783e5ba7 advantages=34a665f9 disadvantages=1768d70f artifacts=7d1165b8 -->

**Solution id**: [search-cards-and-specs](#search-cards-and-specs) (Search Cards And Specs)

**Name**: Cards, solutions and problems ranked; intents, ideals and metrics reached through links

**Description**: Cards, solution records and problem records are ranked together. A solution brings its ideals, its metrics and its intent's frame; a problem brings its ideals and its intent. When the best match is a problem or an intent with no solution, the result says "no solution yet" and the run defines one. A quest, being an intent, is reached through the ground-in-intent frame. Built in quest_ai_runner/intelligence/subconscious/context_retriever/unified_search.py (cards from a store through adapters/card_views.py) and reached through the read-only tool search_cards_and_specs beside find_specs; tags filter or boost, off by default.

**Advantages**: Ranks what a run acts on (cards, solutions) and where new work starts (problems); the why arrives with what it explains; a missing solution becomes a visible cue instead of an empty result.

**Disadvantages**: A request that matches only an ideal or a metric, with no matching problem or solution, finds nothing; an intent with no problem or solution is not reachable; depends on links being complete. An implementation named in a request is reached only after a solution's ideal, metric and intent links, so the default link budget leaves it out. Measured on the two halves (2026-10-22, free arms), it holds neither: well below lexical_vector on the spec_selection requests, because five ranked items break the ceiling of four and ideals and metrics are linked, not ranked, and one task below the best keyword and hybrid arms on context_selection.

**Artifacts**:
- [quest_ai_runner/intelligence/subconscious/context_retriever/unified_search.py](unified_search.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### context-retriever:hub_per_file_symbols

<!-- esoi-base: solution_id=6362c6e4 name=b727d58a description=e97fb012 advantages=89c4f2fa disadvantages=75cb339b artifacts=1acff370 -->

**Solution id**: [context-retriever](#context-retriever) (Context Retriever)

**Name**: The hub's per-file card arm

**Description**: Builds one card per file with the hub's selected free cards-from-files arm (per_file_symbols), resolved through QAR's Assembler, and ranks them with the same fixed keyword store as the field-weighted arm. Zero model calls.

**Advantages**: Shows where the hub's own best free card builder stands on QAR's cases and QAR's tree, and picks up the hub's improvements to it without a copy.

**Disadvantages**: Its store holds a card per file, a file index and not a set of topics, so the topic cases refuse it and it is never a candidate for QAR's card store; it finds files about as well as the field-weighted arm because the cards are the same.

**Artifacts**:
- [evaluation/components/context_selection/impls/hub_per_file_symbols.py](../../../../evaluation/components/context_selection/impls/hub_per_file_symbols.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### context-retriever:hub_folder_cards

<!-- esoi-base: solution_id=6362c6e4 name=ffed3c76 description=56308a8b advantages=92392462 disadvantages=9eaeabd9 artifacts=7f920d29 -->

**Solution id**: [context-retriever](#context-retriever) (Context Retriever)

**Name**: One card per folder, from the hub's card helpers

**Description**: Groups the files of each folder into one card with the hub's own card helpers and ranks the cards with the same fixed keyword store. Zero model calls.

**Advantages**: A free grouped store far under the topic cap, the cheapest arm that can pass a topic case, so a model-written grouping has a floor to beat.

**Disadvantages**: A folder is not a topic: a card lists every file of the folder, so the files a task needs sit far down the view and it finds almost no single file.

**Artifacts**:
- [evaluation/components/context_selection/impls/hub_folder_cards.py](../../../../evaluation/components/context_selection/impls/hub_folder_cards.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### index-by-meaning:qdrant

<!-- esoi-base: solution_id=d838e880 name=89755814 description=d8c29136 advantages=218a5d08 disadvantages=54abbb61 artifacts=7566fc4e -->

**Solution id**: [index-by-meaning](#index-by-meaning) (Index By Meaning)

**Name**: Qdrant-backed vector store

**Description**: Embeds text with a pluggable or local embedder and stores it in one collection keyed by embedding dimension, with a hashed scope field filtered at search time. Sync compares stored fingerprints and re-embeds only changed or missing items, and optional capacity methods count and evict the oldest.

**Advantages**: Runs embedded with no server or remotely at scale, isolates tenants without many collections, and keeps itself fresh with little cost. Selected because: QAR_VECTOR_STORE

**Disadvantages**: A long card is embedded from its start only, so deep answers are missed. Embedded latency and the small local embedder are not production figures, and it has no second implementation to compare against.

**Artifacts**:
- [quest_ai_runner/body/internal_context/card_store/qdrant_vector_store.py](../../../body/internal_context/card_store/qdrant_vector_store.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### context-retriever:hub_bm25_body

<!-- esoi-base: solution_id=6362c6e4 name=fc078879 description=43f76683 advantages=db1af931 disadvantages=2b2a74e3 artifacts=e19abab4 -->

**Solution id**: [context-retriever](#context-retriever) (Context Retriever)

**Name**: BM25 over unit bodies (hub)

**Description**: The hub's retrieve-context arm bm25_body (hubofhubs.retrieval) answering the context-selection cases through the hub's own class, delegated and not copied, so a hub improvement reaches QAR the next time the arm runs. No model call.

**Advantages**: Follows the hub seat automatically; competes on the same one number as every arm.

**Disadvantages**: Keeps an in-memory index, not cards, so it does not use the card store, the Quest items or the production assembler stack; not wired into production.

**Artifacts**:
- [evaluation/components/context_selection/impls/hub_bm25_body.py](../../../../evaluation/components/context_selection/impls/hub_bm25_body.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### context-retriever:hub_bm25_fielded

<!-- esoi-base: solution_id=6362c6e4 name=6ae8e9f3 description=81e4601c advantages=db1af931 disadvantages=2b2a74e3 artifacts=7a138369 -->

**Solution id**: [context-retriever](#context-retriever) (Context Retriever)

**Name**: Fielded BM25 over title, path and body (hub)

**Description**: The hub's retrieve-context arm bm25_fielded (hubofhubs.retrieval) answering the context-selection cases through the hub's own class, delegated and not copied, so a hub improvement reaches QAR the next time the arm runs. No model call.

**Advantages**: Follows the hub seat automatically; competes on the same one number as every arm.

**Disadvantages**: Keeps an in-memory index, not cards, so it does not use the card store, the Quest items or the production assembler stack; not wired into production.

**Artifacts**:
- [evaluation/components/context_selection/impls/hub_bm25_fielded.py](../../../../evaluation/components/context_selection/impls/hub_bm25_fielded.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### context-retriever:hub_bm25_whole_files

<!-- esoi-base: solution_id=6362c6e4 name=ba9fb6db description=a1d7165c advantages=db1af931 disadvantages=2b2a74e3 artifacts=54b82df3 -->

**Solution id**: [context-retriever](#context-retriever) (Context Retriever)

**Name**: BM25 over whole files (hub)

**Description**: The hub's retrieve-context arm bm25_whole_files (hubofhubs.retrieval) answering the context-selection cases through the hub's own class, delegated and not copied, so a hub improvement reaches QAR the next time the arm runs. No model call.

**Advantages**: Follows the hub seat automatically; competes on the same one number as every arm.

**Disadvantages**: Keeps an in-memory index, not cards, so it does not use the card store, the Quest items or the production assembler stack; not wired into production.

**Artifacts**:
- [evaluation/components/context_selection/impls/hub_bm25_whole_files.py](../../../../evaluation/components/context_selection/impls/hub_bm25_whole_files.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### context-retriever:hub_dense_bge_small

<!-- esoi-base: solution_id=6362c6e4 name=8fd591c1 description=7182ae81 advantages=db1af931 disadvantages=2b2a74e3 artifacts=701facbe -->

**Solution id**: [context-retriever](#context-retriever) (Context Retriever)

**Name**: Dense retrieval with the local bge-small embedder (hub)

**Description**: The hub's retrieve-context arm dense_bge_small (hubofhubs.retrieval) answering the context-selection cases through the hub's own class, delegated and not copied, so a hub improvement reaches QAR the next time the arm runs. No model call.

**Advantages**: Follows the hub seat automatically; competes on the same one number as every arm.

**Disadvantages**: Keeps an in-memory index, not cards, so it does not use the card store, the Quest items or the production assembler stack; not wired into production.

**Artifacts**:
- [evaluation/components/context_selection/impls/hub_dense_bge_small.py](../../../../evaluation/components/context_selection/impls/hub_dense_bge_small.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### context-retriever:hub_lsi

<!-- esoi-base: solution_id=6362c6e4 name=5818d372 description=66511047 advantages=db1af931 disadvantages=2b2a74e3 artifacts=2bff52e9 -->

**Solution id**: [context-retriever](#context-retriever) (Context Retriever)

**Name**: Latent semantic indexing (hub)

**Description**: The hub's retrieve-context arm lsi (hubofhubs.retrieval) answering the context-selection cases through the hub's own class, delegated and not copied, so a hub improvement reaches QAR the next time the arm runs. No model call.

**Advantages**: Follows the hub seat automatically; competes on the same one number as every arm.

**Disadvantages**: Keeps an in-memory index, not cards, so it does not use the card store, the Quest items or the production assembler stack; not wired into production.

**Artifacts**:
- [evaluation/components/context_selection/impls/hub_lsi.py](../../../../evaluation/components/context_selection/impls/hub_lsi.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### context-retriever:hub_hybrid_rrf

<!-- esoi-base: solution_id=6362c6e4 name=7af90db1 description=205b5850 advantages=db1af931 disadvantages=2b2a74e3 artifacts=14d9de09 -->

**Solution id**: [context-retriever](#context-retriever) (Context Retriever)

**Name**: BM25 and dense fused by reciprocal rank (hub)

**Description**: The hub's retrieve-context arm hybrid_rrf (hubofhubs.retrieval) answering the context-selection cases through the hub's own class, delegated and not copied, so a hub improvement reaches QAR the next time the arm runs. No model call.

**Advantages**: Follows the hub seat automatically; competes on the same one number as every arm.

**Disadvantages**: Keeps an in-memory index, not cards, so it does not use the card store, the Quest items or the production assembler stack; not wired into production.

**Artifacts**:
- [evaluation/components/context_selection/impls/hub_hybrid_rrf.py](../../../../evaluation/components/context_selection/impls/hub_hybrid_rrf.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### context-retriever:hub_feature_rerank

<!-- esoi-base: solution_id=6362c6e4 name=3c065380 description=553be00f advantages=db1af931 disadvantages=2b2a74e3 artifacts=1301e987 -->

**Solution id**: [context-retriever](#context-retriever) (Context Retriever)

**Name**: Hybrid reranked by weighted features and priors (hub)

**Description**: The hub's retrieve-context arm feature_rerank (hubofhubs.retrieval) answering the context-selection cases through the hub's own class, delegated and not copied, so a hub improvement reaches QAR the next time the arm runs. No model call.

**Advantages**: Follows the hub seat automatically; competes on the same one number as every arm.

**Disadvantages**: Keeps an in-memory index, not cards, so it does not use the card store, the Quest items or the production assembler stack; not wired into production.

**Artifacts**:
- [quest_ai_runner/intelligence/subconscious/context_retriever/retrieval_assembler.py](retrieval_assembler.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### context-retriever:hub_feature_rerank_no_priors

<!-- esoi-base: solution_id=6362c6e4 name=5fcc4492 description=0768d41c advantages=db1af931 disadvantages=2b2a74e3 artifacts=9ab8dc21 -->

**Solution id**: [context-retriever](#context-retriever) (Context Retriever)

**Name**: Feature rerank without link and co-change priors (hub)

**Description**: The hub's retrieve-context arm feature_rerank_no_priors (hubofhubs.retrieval) answering the context-selection cases through the hub's own class, delegated and not copied, so a hub improvement reaches QAR the next time the arm runs. No model call.

**Advantages**: Follows the hub seat automatically; competes on the same one number as every arm.

**Disadvantages**: Keeps an in-memory index, not cards, so it does not use the card store, the Quest items or the production assembler stack; not wired into production.

**Artifacts**:
- [evaluation/components/context_selection/impls/hub_feature_rerank_no_priors.py](../../../../evaluation/components/context_selection/impls/hub_feature_rerank_no_priors.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### context-retriever:hub_abstaining_hybrid

<!-- esoi-base: solution_id=6362c6e4 name=01d105b8 description=4efe27f8 advantages=db1af931 disadvantages=2b2a74e3 artifacts=14a4564c -->

**Solution id**: [context-retriever](#context-retriever) (Context Retriever)

**Name**: Hybrid that returns nothing when the corpus does not answer (hub)

**Description**: The hub's retrieve-context arm abstaining_hybrid (hubofhubs.retrieval) answering the context-selection cases through the hub's own class, delegated and not copied, so a hub improvement reaches QAR the next time the arm runs. No model call.

**Advantages**: Follows the hub seat automatically; competes on the same one number as every arm.

**Disadvantages**: Keeps an in-memory index, not cards, so it does not use the card store, the Quest items or the production assembler stack; not wired into production.

**Artifacts**:
- [evaluation/components/context_selection/impls/hub_abstaining_hybrid.py](../../../../evaluation/components/context_selection/impls/hub_abstaining_hybrid.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### context-retriever:hub_learned_rerank

<!-- esoi-base: solution_id=6362c6e4 name=cfde2482 description=b59e5746 advantages=db1af931 disadvantages=2b2a74e3 artifacts=8f47c899 -->

**Solution id**: [context-retriever](#context-retriever) (Context Retriever)

**Name**: Hybrid reranked by a model trained on past commits (repository) or on earlier private cases (hub)

**Description**: The hub's retrieve-context arm learned_rerank (hubofhubs.retrieval) answering the context-selection cases through the hub's own class, delegated and not copied, so a hub improvement reaches QAR the next time the arm runs. No model call.

**Advantages**: Follows the hub seat automatically; competes on the same one number as every arm.

**Disadvantages**: Keeps an in-memory index, not cards, so it does not use the card store, the Quest items or the production assembler stack; not wired into production.

**Artifacts**:
- [evaluation/components/context_selection/impls/hub_learned_rerank.py](../../../../evaluation/components/context_selection/impls/hub_learned_rerank.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### context-retriever:hub_abstaining_learned

<!-- esoi-base: solution_id=6362c6e4 name=debb6d40 description=d6211f59 advantages=db1af931 disadvantages=2b2a74e3 artifacts=0899084c -->

**Solution id**: [context-retriever](#context-retriever) (Context Retriever)

**Name**: Learned reranker that returns nothing when the corpus does not answer (hub)

**Description**: The hub's retrieve-context arm abstaining_learned (hubofhubs.retrieval) answering the context-selection cases through the hub's own class, delegated and not copied, so a hub improvement reaches QAR the next time the arm runs. No model call.

**Advantages**: Follows the hub seat automatically; competes on the same one number as every arm.

**Disadvantages**: Keeps an in-memory index, not cards, so it does not use the card store, the Quest items or the production assembler stack; not wired into production.

**Artifacts**:
- [evaluation/components/context_selection/impls/hub_abstaining_learned.py](../../../../evaluation/components/context_selection/impls/hub_abstaining_learned.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

## Metrics

### metric-select-context

<!-- esoi-base: record=092160f7 cascading_conditionals=9ee05a53 cascading_conditionals_when=13b1654c solution_ids=6362c6e4 measuring_solution_ids=90140f72 parameters=59a3c0c3 command=8aac1295 parent_metric_ids=5eac7e06 -->

**Record**: The pass rate, passed cases out of cases run, of each implementation on the same cases, with the recorded cost as the tie-break; each run is one row of the results file pinned to the commit and the cases hash, and the leaderboard compares rows only when the hash matches. Cannot see: The embedder is the small local one and the tasks are synthetic; whether the hint helps an agent (the claude_code_ab live arms) is unmeasured.

**Cascading conditionals**:
- idea [kind=idea | scale=default | tier=1]
  - **When**: a new alternative is described: rate its description on the five questions of the scale before it is built
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When**: the hybrid_union offline arm of context_selection runs the whole case set with no model call
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When**: a single real case runs end to end and is hand-read: esoi run claude_code_ab --impl warm_claude --only CAB-001 --max-calls 3
- live [real=yes | max-age-days=90 | tier=4]
  - **When**: a person approved the spend under the metric run policy

**Solution ids**:
- [context-retriever](#context-retriever) (Context Retriever)

**Measuring solution ids**:
- [measurement-harness](../../../self/measuring_methods/SPECS.md#measurement-harness)
- [reference-set-check](../../../self/measuring_methods/SPECS.md#reference-set-check)
- [resource-metering](../../../self/measuring_methods/SPECS.md#resource-metering)
- [real-use-replay](../../../self/measuring_methods/SPECS.md#real-use-replay)
- [parent-confirmation](../../../self/measuring_methods/SPECS.md#parent-confirmation)

**Parameters**: {"measurement-harness": "One balanced number per arm (accuracy, cost and time, weights fixed before any arm was scored in [balance.context_selection]: accuracy 0.70, cost 0.15, time 0.15). Kinds of case: the hub's context_retrieval cases (file, topic, orientation and no-context requests over the pinned corpus, with the hub's cases and scorer) at share 0.50; the hub's cards_from_files cases (building a store from source files) at share 0.17; and what only QAR can measure, real inputs with labelled candidate items, which carry the share the hub's metrics leave (about a third) and follow the dataset manifest's proportions of self-contained, single-item and several-item needs. Two outcome arms: card_quality (after cards are learned from three finished tasks, a new query selects the right collection with its references resolved fresh, without spraying every card or leaking an unrelated one) and claude_code_ab (does the warm hint help an agent find the file: Claude Code with the hint against Claude Code alone on the same which-file tasks; the offline arm scores what the hint would contain). Every arm makes zero model calls. A row states in its details how many cases of each source were present, never case text, and its cases digest covers the private files when present (private:absent otherwise). Rows are compared only when the cases hash matches. Better means: raise the rate at which the right file or card is ranked first and within the first few, lower the tokens spent on context, keep unrelated cards out, and keep the rendered view stable between identical selections so prompt caches hold. On the grown task set the hybrid ties the keyword arm alone on strict top 3 and the vector arm adds recall only past the third card, never rank, so a tie is not a win. Cascade: idea, offline, one, live (rows no older than 90 days).", "reference-set-check": "Needed: the labelled needed items of each case (accuracy is the harmonic mean of needed-item recall and one minus noise; the row note also reports edit_recall, the share of needed edit-target items selected, and cross_quest_recall, the share of needed items from outside the request's own quest or goal selected, so a selector that fences items by quest scope scores 0 there). Never returned: unrelated items (noise), and nothing read outside the Quest scope. Cap: the size of what is selected is charged as cost, and the card limit bounds what a store fills.", "resource-metering": "Cost is model dollars plus a store charge that grows with the share of the card limit the arm's store fills; every arm makes zero model calls. Reading the candidate items from the Quest server is source access: metered per request and priced at 0.00001 dollars per record, 0.01 per MB and 0.0001 per call, bounded by gates (no full scan of a source, at most 200 records per request, nothing read outside the Quest scope) that may tighten the hub's and never loosen them (esoi rule S47). Cost per case 0.02 dollars and 12 seconds per case ([balance.context_selection]).", "real-use-replay": "When the private dataset named by QAR_PRIVATE_CONTEXT_DATASET is present (it may name several folders separated by the path separator, each loaded when it holds cases), real inputs with labelled candidate items are replayed: items carry source, author, channel, recency, quest-relation and quest-title metadata rendered at the start of the item's card, items with a path are given that path in the throwaway corpus, the request's quest and goal titles lead the task text, and each is scored as an arm's cards over the case's own items.", "parent-confirmation": "The metric BUILDS ON the hub's metrics and does not re-run them: the hub's context_retrieval metric (file, topic, orientation and no-context requests) at share 0.50 and, as its own solution, the hub's cards_from_files metric at share 0.17 ([builds_on.context_selection.*]). An arm named hub_<x> IS the hub's arm <x> and reuses the hub's recorded per-case results while they are current (same arm, same cases digest, unchanged code); any other arm is run through the hub's own scorer by the foundation adapter; a stale hub result is never mixed in, so a new hub case kind or a scorer fix reaches this number the next time it is run. QAR keeps no copy of those cases or scorers."}

**Command**: esoi run context_selection --impl hybrid_union; esoi run card_quality --impl seeded_keyword_store; esoi run claude_code_ab --impl idf_hint

**Parent metric ids**:
- [metric-admit-to-the-mind](../../SPECS.md#metric-admit-to-the-mind)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Name**: text` to fill one): Name, Purpose, Limitations, Expiration, Ideal ids.

### metric-resolve-references

<!-- esoi-base: record=3188f911 cascading_conditionals=4a64665a cascading_conditionals_when=981ba6c0 solution_ids=6643fd32 measuring_solution_ids=ef3edf3e parameters=98d81490 command=f7becf86 parent_metric_ids=a34a6638 -->

**Record**: The pass rate, passed cases out of cases run, of the live implementation on the rule's cases, recorded as a row of the results file pinned to the commit and the cases hash; a rule holds or does not, so the implementations are never ranked and a deliberately broken baseline must fail the same cases.

**Cascading conditionals**:
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When**: the card_resolvers offline arm of resolve_references runs the whole case set with no model call

**Solution ids**:
- [quest-context](../../../body/SPECS.md#quest-context) (Quest Context)

**Measuring solution ids**:
- [measurement-harness](../../../self/measuring_methods/SPECS.md#measurement-harness)
- [scripted-check](../../../self/measuring_methods/SPECS.md#scripted-check)

**Parameters**: {"measurement-harness": "One kind of case: offline cases with scripted fake consumer data layers, no model; pass rate (passed cases out of cases run) of the live implementation, gate: all pass. A rule holds or does not, so implementations are never ranked and a deliberately broken baseline must fail the same cases.", "scripted-check": "The promises: built-in note and file resolvers, consumer resolvers (object and callable, override), unresolved-pointer lines for every type, one failing resolver costs nothing else, abridged summaries, character budget, item cap, pointer only for files. Consumer data layers are scripted fakes. The situation that would break a reader: one failing resolver taking the other items down, or a budget or cap overrun."}

**Command**: esoi run resolve_references --impl card_resolvers

**Parent metric ids**:
- [metric-select-context](#metric-select-context)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Name**: text` to fill one): Name, Purpose, Limitations, Expiration, Ideal ids.

### metric-search-cards-and-specs

<!-- esoi-base: record=b842840f cascading_conditionals=4a64665a cascading_conditionals_when=621e97c0 solution_ids=7eb45251 measuring_solution_ids=8ae96da0 parameters=2d978ffd command=fd5fe8c4 parent_metric_ids=a34a6638 -->

**Record**: Per arm on the same cases: the mixed-case pass rate (every expected card and record present, no more than the ceiling returned, the "no solution yet" mark where expected), the spec_selection balanced score and the context_selection pass rate on their own cases, and model calls per assembly; one row per run pinned to the commit and the cases hash. An arm that drops either existing metric does not win.

**Cascading conditionals**:
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When**: the solutions_and_problems_with_links offline arm of context_and_specs runs the whole case set with no model call

**Solution ids**:
- [search-cards-and-specs](#search-cards-and-specs) (Search Cards And Specs)

**Measuring solution ids**:
- [measurement-harness](../../../self/measuring_methods/SPECS.md#measurement-harness)
- [reference-set-check](../../../self/measuring_methods/SPECS.md#reference-set-check)
- [resource-metering](../../../self/measuring_methods/SPECS.md#resource-metering)
- [parent-confirmation](../../../self/measuring_methods/SPECS.md#parent-confirmation)

**Parameters**: {"measurement-harness": "Kinds of case: the combined labelled set (generic fixture cards beside the spec_selection fixture index, with a problem and an intent that no solution serves and a fixture tag) with three kinds of request: ones whose right answer mixes a source (a file, a note, a conversation) and the solution, problem or metric it served; ones whose best match is a problem or an intent with no solution yet, labelled with that record and the mark no solution yet; and ones that match only an ideal or a metric, labelled with the record a link should bring. The mixed set also holds a card alone, a solution alone, a runbook, a file with a failing metric, paraphrases, a past conversation, a change named by a tag (R3), two overlapping solutions (R1), an unrelated request, a note with its problem and an implementation's name; an ambiguous request is live only. Plus the existing context_selection and spec_selection cases as the two halves. A case passes when every expected card and record is present, no more than the ceiling is returned, and the no solution yet mark is present where expected. Offline arms call no model; gate: all pass. An arm that drops either existing metric does not win.", "reference-set-check": "Needed: every expected card and record, and the no solution yet mark where expected. Never returned: unrelated items and records. Cap: no more than the ceiling returned.", "resource-metering": "Model calls per assembly are recorded for each arm. The merged arm is run on the free arms only and compared with the best free arm already recorded (lexical_vector and hybrid_union or idf_docstrings); the gated paid spec arm is not re-run for it.", "parent-confirmation": "The merged pipeline feeds the context selection metric and is held against both existing selection metrics on their own cases: the spec_selection balanced score and the context_selection pass rate, run as esoi run spec_selection and esoi run context_selection with the same arm, so a merged pipeline is compared with the two separate ones on the same cases."}

**Command**: esoi run context_and_specs --impl solutions_and_problems_with_links; esoi run spec_selection --impl solutions_and_problems_with_links; esoi run context_selection --impl solutions_and_problems_with_links

**Parent metric ids**:
- [metric-select-context](#metric-select-context)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Name**: text` to fill one): Name, Purpose, Limitations, Expiration, Ideal ids.

### metric-index-by-meaning

<!-- esoi-base: record=87c9fb48 cascading_conditionals=2b4e5f28 cascading_conditionals_when=9c92375c solution_ids=d838e880 measuring_solution_ids=d1df679e parameters=5f173bc5 command=efb17e89 parent_metric_ids=5eac7e06 -->

**Record**: The pass rate, passed cases out of cases run, of each implementation on the same cases, with the recorded cost as the tie-break; each run is one row of the results file pinned to the commit and the cases hash, and the leaderboard compares rows only when the hash matches. Cannot see: A card is embedded from its first 2000 characters, so VEC-012 (answer at the end of a long card) misses.

**Cascading conditionals**:
- idea [kind=idea | scale=default | tier=1]
  - **When**: a new alternative is described: rate its description on the five questions of the scale before it is built
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When**: the qdrant_embedded offline arm of vector_recall runs the whole case set with no model call
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When**: a single real case runs end to end and is hand-read: esoi run vector_recall --impl qdrant_embedded --only VEC-001 --max-calls 0

**Solution ids**:
- [index-by-meaning](#index-by-meaning) (Index By Meaning)

**Measuring solution ids**:
- [measurement-harness](../../../self/measuring_methods/SPECS.md#measurement-harness)
- [reference-set-check](../../../self/measuring_methods/SPECS.md#reference-set-check)
- [resource-metering](../../../self/measuring_methods/SPECS.md#resource-metering)

**Parameters**: {"measurement-harness": "Kinds of case: questions (most of them paraphrases) on the synthetic handbook, run on the live embedded QdrantVectorStore with the query embedded by the model for real, plus latency cases at a fixed corpus size with deterministic filler cards. A case passes when the labelled card is in the top three (and latency p50 and p95 each within the cap written in the case data). Gate: all pass. Rows compared only when the cases hash matches. Better means: raise recall of the labelled item within the first few results, hold query latency inside an interactive budget at a fixed corpus size, and avoid re-embedding unchanged items. Cascade: idea, offline, one. The embedder is the local bge-small, not the deployed one, and latency is of the embedded local store on this host, not a Qdrant server over a network.", "reference-set-check": "Needed: the labelled card, within the top three results. Never returned: not scored. Cap: top three.", "resource-metering": "Query latency at a fixed corpus size, p50 and p95 in milliseconds, each within the cap written in the case data; recorded cost is the tie-break between implementations."}

**Command**: esoi run vector_recall --impl qdrant_embedded

**Parent metric ids**:
- [metric-admit-to-the-mind](../../SPECS.md#metric-admit-to-the-mind)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Name**: text` to fill one): Name, Purpose, Limitations, Expiration, Ideal ids.
