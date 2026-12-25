# Specifications of transitional-hub-parts

**Transitional Hub Parts**
*Generated from the CSV files in this folder by `esoi check --write-docs` (or `esoi specs pages`). You may edit the fields below, here on GitHub or in an editor: write each field as `**Name**: text`, a list as bullets, a new specification as a `### new` heading with its fields under the kind it belongs to. A field written by a person carries `[human]` inside its bold name (generated; leave it as it is). Then run `esoi specs apply`, which writes your changes into the CSV files; `esoi check` reports a page with changes not yet applied. Lines that start with `>` are generated and are not read back.*

**Go to**: [Overview of this folder](README.md) · Parent intent: [Quest AI Runner](../SPECS.md#quest-ai-runner)

## Intent

### transitional-hub-parts

<!-- esoi-base: name=c58d71e4 vision_statement=b7f77e0d implements=33dc2076 artifacts=a48fb52c description=04d3a39d advantages=d873c48e disadvantages=b3336677 -->

**Name:** Transitional Hub Parts

**Vision statement:** Quest AI Runner's copies of hub intelligence stand here until the hub's own parts take their place.

**Implements:** [fit-the-hub-to-quest](../../quest_ai_runner/SPECS.md#fit-the-hub-to-quest) (Fit the hub to Quest)

**Artifacts:**
- [quest_ai_runner/intelligence](../../quest_ai_runner/intelligence)
- [quest_ai_runner/body](../../quest_ai_runner/body)
- [quest_ai_runner/consciousness](../../quest_ai_runner/consciousness)
- [quest_ai_runner/world](../../quest_ai_runner/world)

**Description [human]:** Spec-only intent: the Quest AI Runner solutions that specialize or duplicate a hub solution and wait in the hub-migration backlog; each moves to the hub when the hub's arm wins by metric. Its artifacts name the code folders.

**Advantages [human]:** What is Quest's own and what is hub intelligence are told apart in the structure, so the backlog is one list.

**Disadvantages [human]:** A spec-only intent: its code stays in the folders its artifacts name until each part moves to the hub.

> Not filled in (add a line such as `**Opportunities:** text` to fill one): Opportunities, Solution coherence, Solution diagram, Definitions, Uses solution ids.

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
- [quest-context](../../quest_ai_runner/body/SPECS.md#quest-context) (Give each request the person's own Quest context)
- [spec-selection](#spec-selection) (Select specifications for a request)
- [search-cards-and-specs](#search-cards-and-specs) (Search cards and specifications together)

**Ideal ids:**
- [ideal-self-explaining-app](../../quest_ai_runner/intelligence/subconscious/context_retriever/SPECS.md#ideal-self-explaining-app) (Self-Explaining App)

**Parent problem ids:**
- [QP2](../../quest_ai_runner/body/SPECS.md#qp2) (Help That Does Not Know The Person)

> Not filled in (add a line such as `**Context:** text` to fill one): Context, Constraints.

## Solutions

> **Solutions of this intent at a glance** (generated)
>
> - [index-by-meaning](#index-by-meaning): Embeds each item and ranks stored items by how close their meaning is to the question. Chosen now: [Qdrant-Backed Vector Store](../../quest_ai_runner/intelligence/subconscious/context_retriever/SPECS.md#index-by-meaningqdrant) (it is the one selected).
> - [spec-selection](#spec-selection): Select the records an input concerns from a specification index, and return none when no record concerns it. Chosen now: [Lexical Vector Gated](../../quest_ai_runner/intelligence/subconscious/context_retriever/SPECS.md#spec-selectionlexical-vector-gated) (it is the one selected and it leads the metric, 70 of 76 cases).
> - [search-cards-and-specs](#search-cards-and-specs): Select a run's cards and specification records from one combined search, labelled by kind and by source. Chosen now: [Cards, Solutions and Problems Ranked; Intents, Ideals and Metrics Reached Thr...](../../quest_ai_runner/intelligence/subconscious/context_retriever/SPECS.md#search-cards-and-specssolutions_and_problems_with_links) (it is the one selected and the metric determines it best, 14 of 17 cases).
> - [cache-cards](#cache-cards): Serve the last known card listing and hold every failed write for replay whenever the card backend is unreachable. Chosen now: [Durable File Cache](../../quest_ai_runner/body/internal_context/card_store/SPECS.md#cache-cardsfile) (it is the one selected). [Durable File Cache Under Outage Scenarios](../../quest_ai_runner/body/internal_context/SPECS.md#cache-cardsfile_cache) is a challenger at offline.
> - [recall-recent-context](#recall-recent-context): Stores each turn's selected cards under the work item's key and returns the relevant ones at the start of the next turn. Chosen now: [Lexical-Gated Scoped File Store](../../quest_ai_runner/intelligence/higher_mind/objectives/SPECS.md#recall-recent-contextfile) (it is the one selected).

### index-by-meaning

<!-- esoi-base: name=0d9d885a approach=a298b2df purpose=7717844d description=8fe3d2b3 out_of_scope=3ac75bb4 measures_of_success=23a43eb3 milestones=0ec92cca knowledge=6acc11b7 parameters=0d6caeab inputs=03e81e0f outputs=ec54d7a4 effects=f52da7dd usage_notes=94b62295 application_question=8656b43e operator=10e83148 specializes=0100df55 problem_ids=4421a273 ideal_ids=4b361c2b metric_ids=8dcb4f31 implementations=cfc35d18 selected=cfc35d18 interface_name=c547afb8 authoritative_metric_id=8dcb4f31 milestones_sentence=19263dbf -->

> Chosen now: [Qdrant-Backed Vector Store](../../quest_ai_runner/intelligence/subconscious/context_retriever/SPECS.md#index-by-meaningqdrant) (it is the one selected).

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

**Operator:** the card store (automation)

**Specializes:** @hub/retrieve-context-within-a-token-budget

**Problem ids:**
- [QP2](../../quest_ai_runner/body/SPECS.md#qp2) (Help That Does Not Know The Person)

**Ideal ids:**
- [QI2](../../quest_ai_runner/body/SPECS.md#qi2) (Personally Grounded Help)

**Metric ids:**
- [metric-index-by-meaning](../../quest_ai_runner/intelligence/subconscious/context_retriever/SPECS.md#metric-for-index-by-meaning)

**Implementations:**
- [qdrant](../../quest_ai_runner/intelligence/subconscious/context_retriever/SPECS.md#index-by-meaningqdrant) (Qdrant-Backed Vector Store)

**Selected:** [qdrant](../../quest_ai_runner/intelligence/subconscious/context_retriever/SPECS.md#index-by-meaningqdrant) (Qdrant-Backed Vector Store)

**Interface name:** MeaningIndexing

**Authoritative metric id:** [metric-index-by-meaning](../../quest_ai_runner/intelligence/subconscious/context_retriever/SPECS.md#metric-for-index-by-meaning)

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Limitations:** text` to fill one): Limitations, Tags, Adopts.

### spec-selection

<!-- esoi-base: name=4a032206 approach=72a4b314 purpose=8fddd66f description=6d62ef8d out_of_scope=467ebce4 measures_of_success=b0cf1122 milestones=a92e45eb knowledge=25406145 parameters=4be1b928 inputs=82b99309 outputs=d166182f effects=34ac1417 usage_notes=a84e9b70 application_question=b1a4f385 specializes=0100df55 problem_ids=ba819c74 ideal_ids=11a2e27c metric_ids=38ca078b implementations=a0d0c561 selected=969b3a17 interface_name=68e876b9 authoritative_metric_id=38ca078b milestones_sentence=b302b610 -->

> Chosen now: [Lexical Vector Gated](../../quest_ai_runner/intelligence/subconscious/context_retriever/SPECS.md#spec-selectionlexical-vector-gated) (it is the one selected and it leads the metric, 70 of 76 cases).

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

**Specializes:** @hub/retrieve-context-within-a-token-budget

**Problem ids:**
- [prob-app-help-unreliable](#prob-app-help-unreliable) (Unreliable Help With The App)

**Ideal ids:**
- [ideal-self-explaining-app](../../quest_ai_runner/intelligence/subconscious/context_retriever/SPECS.md#ideal-self-explaining-app) (Self-Explaining App)

**Metric ids:**
- [metric-spec-selection](../../quest_ai_runner/intelligence/critical_thinking/esoi_application/SPECS.md#metric-for-select-specifications-for-a-request)

**Implementations:**
- [lexical-vector-llm](../../quest_ai_runner/intelligence/subconscious/context_retriever/SPECS.md#spec-selectionlexical-vector-llm) (Lexical TF-IDF, Optional Vector Search, Parallel Batched Model Judging)
- [lexical-only](../../quest_ai_runner/intelligence/subconscious/context_retriever/SPECS.md#spec-selectionlexical-only) (Lexical Top Few Only)
- [lexical-vector-gated](../../quest_ai_runner/intelligence/subconscious/context_retriever/SPECS.md#spec-selectionlexical-vector-gated) (Lexical Vector Gated)
- [quest-records-idf](../../quest_ai_runner/intelligence/subconscious/context_retriever/SPECS.md#spec-selectionquest-records-idf) (Rarity-Weighted Overlap for One Quest's Milestones)

**Selected:** [lexical-vector-gated](../../quest_ai_runner/intelligence/subconscious/context_retriever/SPECS.md#spec-selectionlexical-vector-gated) (Lexical Vector Gated)

**Interface name:** select_specs

**Authoritative metric id:** [metric-spec-selection](../../quest_ai_runner/intelligence/critical_thinking/esoi_application/SPECS.md#metric-for-select-specifications-for-a-request)

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Limitations:** text` to fill one): Limitations, Tags, Operator, Adopts.

### search-cards-and-specs

<!-- esoi-base: name=31889031 approach=572ce00f purpose=51aa0a8a description=4c70ae34 out_of_scope=4ed17e24 measures_of_success=00c7119a milestones=6766e83c knowledge=1e9fd727 parameters=389c09fe inputs=03471040 outputs=5af37dae effects=b8cf0a85 usage_notes=9e0fb827 application_question=4e845b7e specializes=0100df55 problem_ids=ba819c74 ideal_ids=11a2e27c metric_ids=4bc179e8 implementations=a50696f0 selected=2d3d0b58 interface_name=14dfa75c authoritative_metric_id=4bc179e8 milestones_sentence=cf4de355 -->

> Chosen now: [Cards, Solutions and Problems Ranked; Intents, Ideals and Metrics Reached Thr...](../../quest_ai_runner/intelligence/subconscious/context_retriever/SPECS.md#search-cards-and-specssolutions_and_problems_with_links) (it is the one selected and the metric determines it best, 14 of 17 cases).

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

**Specializes:** @hub/retrieve-context-within-a-token-budget

**Problem ids:**
- [prob-app-help-unreliable](#prob-app-help-unreliable) (Unreliable Help With The App)

**Ideal ids:**
- [ideal-self-explaining-app](../../quest_ai_runner/intelligence/subconscious/context_retriever/SPECS.md#ideal-self-explaining-app) (Self-Explaining App)

**Metric ids:**
- [metric-search-cards-and-specs](../../quest_ai_runner/intelligence/subconscious/context_retriever/SPECS.md#metric-for-search-cards-and-specifications-together)

**Implementations:**
- [two_pipelines](../../quest_ai_runner/intelligence/subconscious/context_retriever/SPECS.md#search-cards-and-specstwo_pipelines) (Two Pipelines Side by Side (Today))
- [every_record_a_view](../../quest_ai_runner/intelligence/subconscious/context_retriever/SPECS.md#search-cards-and-specsevery_record_a_view) (Every Record Kind Ranked Beside Cards (Planned))
- [solutions_and_problems_with_links](../../quest_ai_runner/intelligence/subconscious/context_retriever/SPECS.md#search-cards-and-specssolutions_and_problems_with_links) (Cards, Solutions and Problems Ranked; Intents, Ideals and Metrics Reached Thr...)

**Selected:** [solutions_and_problems_with_links](../../quest_ai_runner/intelligence/subconscious/context_retriever/SPECS.md#search-cards-and-specssolutions_and_problems_with_links) (Cards, Solutions and Problems Ranked; Intents, Ideals and Metrics Reached Thr...)

**Interface name:** search_cards_and_specs

**Authoritative metric id:** [metric-search-cards-and-specs](../../quest_ai_runner/intelligence/subconscious/context_retriever/SPECS.md#metric-for-search-cards-and-specifications-together)

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Limitations:** text` to fill one): Limitations, Tags, Operator, Adopts.

### cache-cards

<!-- esoi-base: name=784fd388 approach=212a8572 purpose=b28ae7a2 description=ef2ca9d9 out_of_scope=08dc82d5 measures_of_success=4ee7ec32 milestones=bf7d5642 knowledge=8196116e parameters=e61d4399 inputs=3b82307c outputs=2c21f30a effects=ce7b6004 usage_notes=a50e6556 application_question=56366309 operator=10e83148 problem_ids=2ef331ed ideal_ids=7a8dcd91 metric_ids=bd16730c implementations=7191c4b6 selected=3b9c358f interface_name=651b3c4d authoritative_metric_id=bd16730c milestones_sentence=85505bc6 -->

> Chosen now: [Durable File Cache](../../quest_ai_runner/body/internal_context/card_store/SPECS.md#cache-cardsfile) (it is the one selected). [Durable File Cache Under Outage Scenarios](../../quest_ai_runner/body/internal_context/SPECS.md#cache-cardsfile_cache) is a challenger at offline.

**Name:** Cache cards

**Approach:** Serve the last known card listing and hold every failed write for replay whenever the card backend is unreachable.

**Purpose:** Keep an assistant working through a card backend outage by serving the last known listing and holding failed writes for replay.

**Description:** A card backend outage costs the person no write.

**Out of scope:** Storing cards durably or choosing which store holds them (persist-cards does that), and sharing one cache between hosts, since the file cache is single-host.

**Measures of success:** On a card API that can go down, callers see identical behaviour, the stored listing is served on a cold start, and every failed write is replayed. Standing conditions: Keep caller-visible behaviour the same with or without a cache. Keep the outage loud. Keep the listing across restarts. Lose no failed write.

**Milestones:**
- outage-cases-passed [met=2026-10-22 | metric=metric-cache-cards@tier-2]
  - **Sentence:** Outage cases passed by the file cache: 12 of 12, including a cold start during an outage and every failed write replayed.
- outage-cases-passed-2 [metric=metric-cache-cards@tier-2]
  - **Sentence:** Outage cases passed by a cache shared across hosts, so every host serves the same listing.

**Knowledge:** The repository never depends on a cache for correctness, and every backend failure is logged, counted and surfaced as a degraded status. A cold start during an outage is the case that separates a durable cache from a memory one. A file cache is single-host.

**Parameters:** cache_folder (the folder where the cache is kept; memory only when none is given), no_tuning (the seam has no tuning parameters)

**Inputs:** listing (a full or delta listing with its latest update time), failed_writes (failed writes as card id, card and team id)

**Outputs:** stored_listing (the stored listing with its update time, or none), queued_writes (the queued writes oldest first)

**Effects:** store_listing_and_outbox (stores the listing and an outbox on each call), durable_cache_writes (the durable cache writes files atomically and swallows its own I/O errors)

**Usage notes:** Choose the durable cache for any lane that must survive an outage across restarts; keep the null cache where failing loudly is wanted. Check the repository's health status to see degradation.

**Application question:** Where should your assistant keep a copy of your cards so it can keep working when Quest cannot be reached?

**Operator:** the card store (automation)

**Problem ids:**
- [prob-account-state-contradicts](../quest-holdings-declaration/SPECS.md#prob-account-state-contradicts) (Contradictory Account State)

**Ideal ids:**
- [ideal-consistent-account-state](../../quest_ai_runner/body/SPECS.md#ideal-consistent-account-state) (Consistent Account State)

**Metric ids:**
- [metric-cache-cards](../../quest_ai_runner/intelligence/subconscious/SPECS.md#metric-for-cache-cards)

**Implementations:**
- [null](../../quest_ai_runner/body/internal_context/card_store/SPECS.md#cache-cardsnull) (Card Repository with a Cache Seam and a Null Cache)
- [file](../../quest_ai_runner/body/internal_context/card_store/SPECS.md#cache-cardsfile) (Durable File Cache)
- [null_cache](../../quest_ai_runner/body/internal_context/SPECS.md#cache-cardsnull_cache) (No-Op Cache (Shipped Default of the Seam))
- [memory_cache](../../quest_ai_runner/body/internal_context/SPECS.md#cache-cardsmemory_cache) (In-Process Memory Cache)
- [file_cache](../../quest_ai_runner/body/internal_context/SPECS.md#cache-cardsfile_cache) (Durable File Cache Under Outage Scenarios)

**Selected:** [file](../../quest_ai_runner/body/internal_context/card_store/SPECS.md#cache-cardsfile) (Durable File Cache)

**Interface name:** CardCache

**Authoritative metric id:** [metric-cache-cards](../../quest_ai_runner/intelligence/subconscious/SPECS.md#metric-for-cache-cards)

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Limitations:** text` to fill one): Limitations, Tags, Specializes, Adopts.

### recall-recent-context

<!-- esoi-base: name=bcb563e5 approach=70d778f3 purpose=730c1d80 description=42fe8a91 out_of_scope=e81de08a measures_of_success=80151db3 milestones=30e6cee5 knowledge=22bce78d parameters=e51af71f inputs=e306873b outputs=bc3309ca effects=e51f2a90 usage_notes=5d7d03ba application_question=5b8db2d4 operator=10e83148 problem_ids=94d76bfd ideal_ids=4b0bb344 metric_ids=f0eae231 implementations=3b9c358f selected=3b9c358f interface_name=420a243c authoritative_metric_id=f0eae231 milestones_sentence=af2f0952 -->

> Chosen now: [Lexical-Gated Scoped File Store](../../quest_ai_runner/intelligence/higher_mind/objectives/SPECS.md#recall-recent-contextfile) (it is the one selected).

**Name:** Recall recent context

**Approach:** Stores each turn's selected cards under the work item's key and returns the relevant ones at the start of the next turn.

**Purpose:** Hands the next turn of a conversation the cards its last turns already found, so a short follow-up needs no restating.

**Description:** A follow-up turn starts from the cards the last turns already found.

**Out of scope:** Finding cards by meaning, and a follow-up that shares no words with the earlier turns it refers to.

**Measures of success:** On synthetic multi-turn cases the right earlier cards come back for a follow-up, and no stale or cross-work-item card is ever returned. Standing conditions: Keep stale and cross-work-item cards from being returned. Spend no model call.

**Milestones:**
- synthetic-multi-turn [metric=metric-recall-recent-context@tier-3]
  - **Sentence:** Every synthetic multi-turn follow-up case returns the right earlier cards, and no stale or cross-work-item card is returned.

**Knowledge:** Cards are re-selected from scratch each turn under a short budget, so a follow-up paid full cost and a timeout left a turn with nothing. Scope tags fence one work item's records from another's, while untagged legacy records stay visible. A purely lexical gate misses a paraphrase that shares no word, which is a known limit.;Owner feedback, said once (2026-04-13): the AI can read the results of every earlier execution in the conversation, not only the last;Owner feedback, said once (2026-04-23): conversation history loads the latest messages, not the first hundred;Owner feedback, said once (2026-10-01): when a later message disagrees with the first, the later one wins, and the first is carried out only while it is not completed and no later message contradicts it

**Parameters:** file_store (the file store takes a root directory and caps for turns, cards, preview length, record age and items per card, with separate larger caps for the global scope), scope_keys (scope keys name a conversation, a work item or the global scope)

**Inputs:** record_input (for record: scope keys, the selected cards and the user's text), load_input (for load: scope keys, then the current turn's text for filtering)

**Outputs:** recent_records (recent card records merged across scopes, narrower scope winning, deduplicated by card id, then filtered by relevance, with optional item-usage hints and rendered blocks)

**Effects:** scope_file_writes (writes small per-scope files atomically), best_effort (both calls are best effort and never raise)

**Usage notes:** Record after each turn that selected cards and load at the start of the next. Always pass the work item's key so the fence applies, and treat the result as a warm fallback beside, not instead of, normal retrieval.

**Application question:** Where should recent turns be remembered, and how many turns and cards should carry into your next message?

**Operator:** the card store (automation)

**Problem ids:**
- [prob-private-data-crosses-scope](../../quest_ai_runner/body/internal_context/SPECS.md#prob-private-data-crosses-scope) (Private Data Crossing Scope)

**Ideal ids:**
- [ideal-contained-scope](../../quest_ai_runner/body/internal_context/SPECS.md#ideal-contained-scope) (Contained Scope)

**Metric ids:**
- [metric-recall-recent-context](../../quest_ai_runner/intelligence/higher_mind/objectives/SPECS.md#metric-for-recall-recent-context)

**Implementations:**
- [file](../../quest_ai_runner/intelligence/higher_mind/objectives/SPECS.md#recall-recent-contextfile) (Lexical-Gated Scoped File Store)

**Selected:** [file](../../quest_ai_runner/intelligence/higher_mind/objectives/SPECS.md#recall-recent-contextfile) (Lexical-Gated Scoped File Store)

**Interface name:** RecentContextStore

**Authoritative metric id:** [metric-recall-recent-context](../../quest_ai_runner/intelligence/higher_mind/objectives/SPECS.md#metric-for-recall-recent-context)

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Limitations:** text` to fill one): Limitations, Tags, Specializes, Adopts.
