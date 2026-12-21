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

> Not filled in (add a line such as `**Opportunities:** text` to fill one): Opportunities, Solution coherence, Solution diagram, Uses solution ids.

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

> Not filled in (add a line such as `**Constraints:** text` to fill one): Constraints.

### QP1

<!-- esoi-base: name=89ade307 description=56d36a62 who_has_it=5e89eff0 significance=df9e24b7 impediment=cbd5de51 workarounds=cecfa34c solution_ids=0192bdcd ideal_ids=9ca4276a -->

**Name:** Lost Or Unreported Tasks

**Description:** Quest tasks attached to goals can be lost, run twice, or end without an outcome the person sees.

**Who has it:** Quest users and teams who delegate research, drafting, checking and follow-up to AI, and the operators who run the worker.

**Significance:** Delegated work that does not happen, or happens twice, stalls the goals it was meant to move, and people who cannot rely on it stop delegating.

**Impediment:** Several workers can poll the same queue and claims race, tasks have schedules and representatives, the worker can stop between claim and report, and a task has to be understood in the context of its goal.

**Workarounds:** Doing the task by hand in a general chat assistant; scheduled scripts; a single worker; a database claim flag; manual re-queueing.

**Solution ids:**
- [quest-requests](../../quest_ai_runner/consciousness/SPECS.md#quest-requests) (Take in Quest requests)
- [quest-consciousness](../../quest_ai_runner/SPECS.md#quest-consciousness) (Make the assistant each Quest user's own)
- [receive-input-mid-run](#receive-input-mid-run) (Receive input mid run)

**Ideal ids:**
- [ideal-dependable-delivery](../../quest_ai_runner/consciousness/request_intake/SPECS.md#ideal-dependable-delivery) (Dependable Delivery)

> Not filled in (add a line such as `**Constraints:** text` to fill one): Constraints, Parent problem ids.

### prob-general-question-answered-as-records-question

<!-- esoi-base: name=4b0ba7ad description=acc99922 who_has_it=83c3fe49 significance=7fefb3f8 impediment=a0b165d2 workarounds=9e1dc93a solution_ids=52ff1c49 ideal_ids=927f5517 parent_problem_ids=7c37f46d -->

**Name:** General Question Answered As A Records Question

**Description:** A person asks a general question (how to practice, learn or improve something) inside a quest, and the answer is a decline ("your records do not cover this") or a thin line, or reads the question in an everyday sense instead of the quest's own subject.

**Who has it:** People who ask their AI for practical help on the subject of their own quest.

**Significance:** The most common useful question is the one the records cannot settle, and a declined or generic answer teaches the person the assistant is of no use outside their data.

**Impediment:** The same words are a records question in one turn and a general one in the next; a reply standard written for records questions (three sentences, no list) fits it badly; a declined answer is stored and retrieved back into later turns; and a question's terms mean what the quest's subject says they mean.

**Workarounds:** A reply voice rule against declining; a longer answer when the person asks for detail.

**Solution ids:**
- [plan-a-request-into-pieces](#plan-a-request-into-pieces) (Plan a request into pieces)

**Ideal ids:**
- [ideal-answers-in-the-sense-of-the-quest](../../quest_ai_runner/intelligence/mind/SPECS.md#ideal-answers-in-the-sense-of-the-quest) (Answers In The Quest's Own Sense)

**Parent problem ids:**
- [QP3](../request-and-decision-routing/SPECS.md#qp3) (Decisions Not Reaching The Person)

> Not filled in (add a line such as `**Constraints:** text` to fill one): Constraints.

## Solutions

> **Solutions of this intent at a glance** (generated)
>
> - [index-by-meaning](#index-by-meaning): Embeds each item and ranks stored items by how close their meaning is to the question. Chosen now: [Qdrant-Backed Vector Store](../../quest_ai_runner/intelligence/subconscious/context_retriever/SPECS.md#index-by-meaningqdrant) (it is the one selected).
> - [spec-selection](#spec-selection): Select the records an input concerns from a specification index, and return none when no record concerns it. Chosen now: [Lexical Vector Gated](../../quest_ai_runner/intelligence/subconscious/context_retriever/SPECS.md#spec-selectionlexical-vector-gated) (it is the one selected and it leads the metric, 70 of 76 cases).
> - [search-cards-and-specs](#search-cards-and-specs): Select a run's cards and specification records from one combined search, labelled by kind and by source. Chosen now: [Cards, Solutions and Problems Ranked; Intents, Ideals and Metrics Reached Thr...](../../quest_ai_runner/intelligence/subconscious/context_retriever/SPECS.md#search-cards-and-specssolutions_and_problems_with_links) (it is the one selected and the metric determines it best, 14 of 17 cases).
> - [cache-cards](#cache-cards): Serve the last known card listing and hold every failed write for replay whenever the card backend is unreachable. Chosen now: [Durable File Cache](../../quest_ai_runner/body/internal_context/card_store/SPECS.md#cache-cardsfile) (it is the one selected). [Durable File Cache Under Outage Scenarios](../../quest_ai_runner/body/internal_context/SPECS.md#cache-cardsfile_cache) is a challenger at offline.
> - [recall-recent-context](#recall-recent-context): Stores each turn's selected cards under the work item's key and returns the relevant ones at the start of the next turn. Chosen now: [Lexical-Gated Scoped File Store](../../quest_ai_runner/intelligence/higher_mind/objectives/SPECS.md#recall-recent-contextfile) (it is the one selected).
> - [store-and-find-cards](#store-and-find-cards) Chosen now: [Quest Backend Card API from the Environment](../../quest_ai_runner/body/internal_context/card_store/SPECS.md#store-and-find-cardsquest-api-cards) (it is the one selected). [Content-Hash Fingerprint Check](../../quest_ai_runner/body/internal_context/SPECS.md#store-and-find-cardsstore_sha256) is a challenger at offline.
> - [take-in-the-world](#take-in-the-world): Accept each request through its own channel, describe what came with it, and route it to the handling it needs. Chosen now: [Channels, Terminal and Package as Ways In](../../quest_ai_runner/consciousness/request_intake/SPECS.md#take-in-the-worldways_in) (it is the one selected).
> - [receive-input-mid-run](#receive-input-mid-run): Holds each message a person sends during a run and delivers it once to the next decision of that same run. Chosen now: [In-Memory Thread-Safe Inbox](../../quest_ai_runner/consciousness/request_intake/SPECS.md#receive-input-mid-runin_memory) (it is the one selected and the metric determines it best, 13 of 13 cases).
> - [describe-an-attachment](#describe-an-attachment): A prompt declared as a prompt spec makes one model call to describe an attached image so a reply can be grounded in it. Chosen now: [One Vision-Model Call per Image (Today)](../../quest_ai_runner/consciousness/request_intake/SPECS.md#describe-an-attachmentvision_description) (it is the one selected). The metric's leader is [No Description, the Image Is Named Only (Proposed)](../../quest_ai_runner/consciousness/request_intake/SPECS.md#describe-an-attachmentskip_images).
> - [prioritize-what-competes-for-attention](#prioritize-what-competes-for-attention) Chosen now: [Quest Ordering](../../quest_ai_runner/consciousness/prioritization/SPECS.md#prioritize-what-competes-for-attentionquest_ordering) (it is the one selected and it leads the metric, 55 of 55 cases).
> - [run-an-ai-session-in-a-terminal](#run-an-ai-session-in-a-terminal) Chosen now: [Conversation in the Hub's Selected Terminal (Opencode)](../../quest_ai_runner/consciousness/SPECS.md#run-an-ai-session-in-a-terminalopencode_terminal) (it is the one selected).
> - [apply-changes-to-esoi-specifications](#apply-changes-to-esoi-specifications) Chosen now: [Edit a Quest's Specification in Quest](../../quest_ai_runner/intelligence/critical_thinking/SPECS.md#apply-changes-to-esoi-specificationsquest_spec_records) (it is the one selected).
> - [translate-success-into-metrics](#translate-success-into-metrics) Chosen now: [Capped Model Draft per Task (Today)](../../quest_ai_runner/intelligence/critical_thinking/SPECS.md#translate-success-into-metricscapped_model_draft) (it is the one selected and the metric determines it best, 10 of 10 cases).
> - [check-goal-completion](#check-goal-completion) Chosen now: [Production Judges Under a Scripted Provider](../../quest_ai_runner/intelligence/critical_thinking/SPECS.md#check-goal-completionqar_judges) (it is the one selected and the metric determines it best, 61 of 61 cases).
> - [judge-response-quality](#judge-response-quality) Chosen now: [Production Guard Engines Under Test](../../quest_ai_runner/intelligence/critical_thinking/SPECS.md#judge-response-qualityqar_guards) (it is the one selected and the metric determines it best, 54 of 54 cases).
> - [check-a-decision-with-independent-views](#check-a-decision-with-independent-views) No implementation is selected yet.
> - [remember-across-requests](#remember-across-requests) Chosen now: [Local Session-File Conversation Store](../../quest_ai_runner/intelligence/higher_mind/objectives/SPECS.md#remember-across-requestssession_file) (it is the one selected).
> - [guide-toward-longer-term-outcomes](#guide-toward-longer-term-outcomes) Chosen now: [Computed Frame in the Prompt](../../quest_ai_runner/intelligence/higher_mind/objectives/SPECS.md#guide-toward-longer-term-outcomesframe-line) (it is the one selected and it leads the metric, 3 of 3 cases).
> - [guide-toward-the-long-term-goal](#guide-toward-the-long-term-goal): The reply voice answers first. A directive about the long-term goal is added to it, saying when to add one short pointer, at which level, with the real milestone and reading, and when to leave it out; a grader checks both sides on labelled cases. Chosen now: [Long-Term Guidance Section in the Reply Voice](../../quest_ai_runner/intelligence/higher_mind/objectives/SPECS.md#guide-toward-the-long-term-goalguided_v2) (it is the one selected and it leads the metric, 9 of 10 cases).
> - [merge-context-into-one-view](#merge-context-into-one-view) Chosen now: [The Planner Prompt Written by the Real Loop](../../quest_ai_runner/intelligence/mind/SPECS.md#merge-context-into-one-viewplanner_prompt) (it is the one selected). The metric's leader is [Live Assembly-Point Driver](../../quest_ai_runner/intelligence/mind/SPECS.md#merge-context-into-one-viewlive).
> - [plan-a-request-into-pieces](#plan-a-request-into-pieces) Chosen now: [The Loop Planner Decides the Route](../../quest_ai_runner/intelligence/mind/planner/SPECS.md#plan-a-request-into-piecesplanner_route) (it is the one selected). [Keyword Rules Floor](../../quest_ai_runner/intelligence/mind/SPECS.md#plan-a-request-into-pieceskeyword_rules) is a challenger at three.
> - [replay-known-operations](#replay-known-operations): Recognises a repeated request by its match to a recorded successful operation and replays it, filling only the arguments. Chosen now: [The Recipe Store of the Loop](../../quest_ai_runner/intelligence/mind/SPECS.md#replay-known-operationsstored_recipes) (it is the one selected). [Offline Planner-Only Baseline](../../quest_ai_runner/intelligence/mind/SPECS.md#replay-known-operationsplanner_only_offline) is a challenger at live.
> - [route-a-request](#route-a-request) Chosen now: [One call over the nearest labelled requests](../../quest_ai_runner/intelligence/mind/SPECS.md#route-a-requestexamples_classifier) (it is the one selected). The metric's leader is [Route Read Off the Planner Decision](../../quest_ai_runner/intelligence/mind/SPECS.md#route-a-requestplanner_derived).
> - [resolve-a-reference](#resolve-a-reference) No implementation is selected yet.
> - [signal-risks-before-risky-steps](#signal-risks-before-risky-steps) Chosen now: [Digest-Driven Overseer](../../quest_ai_runner/intelligence/nervous_system/SPECS.md#signal-risks-before-risky-stepsoverseer) (it is the one selected). The metric's leader is [No-Judgement Digest Probe](../../evaluation/components/overseer_signals/impls/SPECS.md#signal-risks-before-risky-stepsdigest_probe).
> - [start-standing-work-when-due](#start-standing-work-when-due) No implementation is selected yet.
> - [retrieve-context-within-a-token-budget](#retrieve-context-within-a-token-budget) Chosen now: [Blind Text Search](../../quest_ai_runner/intelligence/subconscious/context_retriever/SPECS.md#retrieve-context-within-a-token-budgetblind_grep) (it is the one selected). The metric's leader is [BM25 and Dense Fused by Reciprocal Rank (Hub)](../../quest_ai_runner/intelligence/subconscious/context_retriever/SPECS.md#retrieve-context-within-a-token-budgethub_hybrid_rrf).
> - [surface-useful-information-unasked](#surface-useful-information-unasked) Chosen now: [Atomic File Prediction Store](../../quest_ai_runner/intelligence/subconscious/intuition/SPECS.md#surface-useful-information-unaskedfile) (it is the one selected).
> - [propose-cards-from-files](#propose-cards-from-files) Chosen now: [QAR Topic Bootstrap](../../quest_ai_runner/intelligence/subconscious/cards_from_files/SPECS.md#propose-cards-from-filesqar_topic_bootstrap) (it is the one selected). [Bootstrap Guards against Re-Import](../../quest_ai_runner/intelligence/subconscious/SPECS.md#propose-cards-from-filesbootstrap_guards) is a challenger at offline.
> - [offer-steps-that-similar-requests-needed](#offer-steps-that-similar-requests-needed) Chosen now: [Quest Turn Reads Ahead](../../quest_ai_runner/intelligence/subconscious/neural_pathways/SPECS.md#offer-steps-that-similar-requests-neededquest_turn) (it is the one selected and the metric determines it best, 6 of 6 cases).
> - [build-a-world-for-a-request-to-act-on](#build-a-world-for-a-request-to-act-on) No implementation is selected yet.
> - [choose-a-model-for-each-tier](#choose-a-model-for-each-tier) Chosen now: [Live Tier Registry](../../quest_ai_runner/world/model_plumbing/model_tier_chooser/SPECS.md#choose-a-model-for-each-tiermodel_registry) (it is the one selected). The metric's leader is [Live Selection Evaluation Arm](../../evaluation/components/choose_a_model_tier/impls/SPECS.md#choose-a-model-for-each-tierqar_selection).
> - [call-a-vendors-model](#call-a-vendors-model) Chosen now: [Prefix-Routing Multi-Provider](../../quest_ai_runner/world/model_plumbing/vendor_model_caller/SPECS.md#call-a-vendors-modelmulti_provider) (it is the one selected and the metric determines it best, 56 of 56 cases).
> - [search-the-web](#search-the-web) Chosen now: [Gemini Grounded Search Backend](../../quest_ai_runner/world/science/SPECS.md#search-the-webgemini) (it is the one selected).
> - [delegate-work-to-agent-sessions](#delegate-work-to-agent-sessions) Chosen now: [Subprocess Goal Runner](../../quest_ai_runner/world/tools/SPECS.md#delegate-work-to-agent-sessionssubprocess) (it is the one selected). [Agent-Protocol Runner Scenarios](../../evaluation/components/deep_runner/impls/SPECS.md#delegate-work-to-agent-sessionsacp_runner) is a challenger at offline.
> - [edit-files-as-asked](#edit-files-as-asked) Chosen now: [Contained Backed-Up Writer](../../quest_ai_runner/world/tools/file_editing/SPECS.md#edit-files-as-askedfiles) (it is the one selected). [Scratch-Tree Boundary Check](../../evaluation/components/write_files/impls/SPECS.md#edit-files-as-askedbounded_writer) is a challenger at offline.
> - [detect-a-stalled-run](#detect-a-stalled-run): Reads a run's live activity log and decides whether it should keep running or stop. Chosen now: [Live Model Reviewer Arm](../../quest_ai_runner/world/tools/SPECS.md#detect-a-stalled-runlive_reviewer) (it is the one selected). [Keyword and Threshold Rule Floor](../../quest_ai_runner/world/tools/SPECS.md#detect-a-stalled-runrule_floor) is a challenger at live.

### index-by-meaning

<!-- esoi-base: name=0d9d885a approach=a298b2df purpose=7717844d description=8fe3d2b3 out_of_scope=3ac75bb4 measures_of_success=23a43eb3 milestones=0ec92cca knowledge=6acc11b7 parameters=0d6caeab inputs=03e81e0f outputs=ec54d7a4 effects=f52da7dd usage_notes=94b62295 application_question=8656b43e problem_ids=4421a273 ideal_ids=4b361c2b metric_ids=8dcb4f31 implementations=cfc35d18 selected=cfc35d18 interface_name=c547afb8 authoritative_metric_id=8dcb4f31 specializes=0100df55 milestones_sentence=19263dbf -->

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

**Specializes:** @hub/retrieve-context-within-a-token-budget

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Limitations:** text` to fill one): Limitations, Tags, Adopts.

### spec-selection

<!-- esoi-base: name=4a032206 approach=72a4b314 purpose=8fddd66f description=6d62ef8d out_of_scope=467ebce4 measures_of_success=b0cf1122 milestones=a92e45eb knowledge=25406145 parameters=4be1b928 inputs=82b99309 outputs=d166182f effects=34ac1417 usage_notes=a84e9b70 application_question=b1a4f385 problem_ids=ba819c74 ideal_ids=11a2e27c metric_ids=38ca078b implementations=a0d0c561 selected=969b3a17 interface_name=68e876b9 authoritative_metric_id=38ca078b specializes=0100df55 milestones_sentence=b302b610 -->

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

**Specializes:** @hub/retrieve-context-within-a-token-budget

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Limitations:** text` to fill one): Limitations, Tags, Adopts.

### search-cards-and-specs

<!-- esoi-base: name=31889031 approach=572ce00f purpose=51aa0a8a description=4c70ae34 out_of_scope=4ed17e24 measures_of_success=00c7119a milestones=6766e83c knowledge=1e9fd727 parameters=389c09fe inputs=03471040 outputs=5af37dae effects=b8cf0a85 usage_notes=9e0fb827 application_question=4e845b7e problem_ids=ba819c74 ideal_ids=11a2e27c metric_ids=4bc179e8 implementations=a50696f0 selected=2d3d0b58 interface_name=14dfa75c authoritative_metric_id=4bc179e8 specializes=0100df55 milestones_sentence=cf4de355 -->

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

**Specializes:** @hub/retrieve-context-within-a-token-budget

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Limitations:** text` to fill one): Limitations, Tags, Adopts.

### cache-cards

<!-- esoi-base: name=784fd388 approach=212a8572 purpose=b28ae7a2 description=ef2ca9d9 out_of_scope=08dc82d5 measures_of_success=4ee7ec32 milestones=bf7d5642 knowledge=8196116e parameters=e61d4399 inputs=3b82307c outputs=2c21f30a effects=ce7b6004 usage_notes=a50e6556 application_question=56366309 problem_ids=2ef331ed ideal_ids=7a8dcd91 metric_ids=bd16730c implementations=7191c4b6 selected=3b9c358f interface_name=651b3c4d authoritative_metric_id=bd16730c specializes=48b8e7ad milestones_sentence=85505bc6 -->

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

**Specializes:** @hub/store-and-find-cards

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Limitations:** text` to fill one): Limitations, Tags, Adopts.

### recall-recent-context

<!-- esoi-base: name=bcb563e5 approach=70d778f3 purpose=730c1d80 description=42fe8a91 out_of_scope=e81de08a measures_of_success=80151db3 milestones=30e6cee5 knowledge=22bce78d parameters=e51af71f inputs=e306873b outputs=bc3309ca effects=e51f2a90 usage_notes=5d7d03ba application_question=5b8db2d4 problem_ids=94d76bfd ideal_ids=4b0bb344 metric_ids=f0eae231 implementations=3b9c358f selected=3b9c358f interface_name=420a243c authoritative_metric_id=f0eae231 specializes=e8573e95 milestones_sentence=af2f0952 -->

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

**Specializes:** @hub/remember-across-requests

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Limitations:** text` to fill one): Limitations, Tags, Adopts.

### store-and-find-cards

<!-- esoi-base: name=d20d760f metric_ids=059f53ca implementations=b9d536f2 selected=e161a9de interface_name=354b846b authoritative_metric_id=f474611b adopts=48b8e7ad -->

> Chosen now: [Quest Backend Card API from the Environment](../../quest_ai_runner/body/internal_context/card_store/SPECS.md#store-and-find-cardsquest-api-cards) (it is the one selected). [Content-Hash Fingerprint Check](../../quest_ai_runner/body/internal_context/SPECS.md#store-and-find-cardsstore_sha256) is a challenger at offline.

**Name:** Store and find cards

**Approach:**

**Purpose:**

**Description:**

**Measures of success:**

**Milestones:**

**Metric ids:**
- [metric-detect-stale-cards](../../quest_ai_runner/intelligence/subconscious/SPECS.md#metric-for-store-and-find-cards-detect-stale-cards)
- [metric-repair-a-card-store](../../quest_ai_runner/intelligence/subconscious/SPECS.md#metric-for-store-and-find-cards-repair-a-card-store)

**Implementations:**
- [store_sha256](../../quest_ai_runner/body/internal_context/SPECS.md#store-and-find-cardsstore_sha256) (Content-Hash Fingerprint Check)
- [mtime_size](../../quest_ai_runner/body/internal_context/SPECS.md#store-and-find-cardsmtime_size) (Timestamp-and-Size Baseline)
- [quarantine_tool](../../quest_ai_runner/body/internal_context/SPECS.md#store-and-find-cardsquarantine_tool) (Card Quarantine Tool)
- [repository_tidy](../../quest_ai_runner/body/internal_context/card_store/SPECS.md#store-and-find-cardsrepository_tidy) (Repository Tidy)
- [local_folder_tidy](../../quest_ai_runner/body/internal_context/card_store/SPECS.md#store-and-find-cardslocal_folder_tidy) (Tidy at Open of a Local Folder)
- [no_cleanup](../../quest_ai_runner/body/internal_context/SPECS.md#store-and-find-cardsno_cleanup) (Store as Copy Mode Leaves It)
- [qar-card-repository](../../quest_ai_runner/body/internal_context/card_store/SPECS.md#store-and-find-cardsqar-card-repository) (QAR Card Repository)
- [quest-api-cards](../../quest_ai_runner/body/internal_context/card_store/SPECS.md#store-and-find-cardsquest-api-cards) (Quest Backend Card API from the Environment)

**Selected:** [quest-api-cards](../../quest_ai_runner/body/internal_context/card_store/SPECS.md#store-and-find-cardsquest-api-cards) (Quest Backend Card API from the Environment)

**Interface name:** CardKeeping

**Authoritative metric id:** [metric-detect-stale-cards](../../quest_ai_runner/intelligence/subconscious/SPECS.md#metric-for-store-and-find-cards-detect-stale-cards)

**Adopts:** @hub/store-and-find-cards

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Out of scope:** text` to fill one): Out of scope, Limitations, Knowledge, Tags, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Problem ids, Ideal ids, Specializes.

### take-in-the-world

<!-- esoi-base: name=7dea9176 approach=ec904fa8 purpose=a027633d description=18b07375 out_of_scope=2ea98f4e measures_of_success=2c4268bc milestones=dc014f94 parameters=903ea500 inputs=9ce5cc0b outputs=5f2c64b7 usage_notes=97d5290e application_question=e4986317 problem_ids=afa0cf13 ideal_ids=34c09ad5 metric_ids=02229d07 implementations=b4c5eb5a selected=b4c5eb5a interface_name=c50eb83f authoritative_metric_id=c7b389da specializes=73e8946c milestones_sentence=f5b40a0b -->

> Chosen now: [Channels, Terminal and Package as Ways In](../../quest_ai_runner/consciousness/request_intake/SPECS.md#take-in-the-worldways_in) (it is the one selected).

**Name:** Take in requests from anywhere

**Approach:** Accept each request through its own channel, describe what came with it, and route it to the handling it needs.

**Purpose:** Let a person or a program reach the runner from wherever they work and be understood the same way.

**Description:** The AI can be reached from wherever the person works.

**Out of scope:** Turning a request into an answer or a run (the Mind does that), classifying it as a message route (the Planner does that) and reading its attachments (describe-an-attachment does that).

**Measures of success:** Each way in passes its own metric; no request is misrouted or lost between channels.

**Milestones:**
- way-measured-solution [metric=metric-take-in-the-world@tier-2]
  - **Sentence:** Every way in is a measured solution beneath this one (each with its own metric).

**Parameters:** None.

**Inputs:** incoming_item (a message, a terminal command, an attachment or a library call)

**Outputs:** routed_turn (one routed turn with its context sources)

**Usage notes:** A container: its parts are measured, not the whole.

**Application question:** What do you want to ask or hand over, in a message, command or attachment?

**Problem ids:**
- [QP4](../../quest_ai_runner/SPECS.md#qp4) (Different Answers On Different Surfaces)

**Ideal ids:**
- [QI4](../../quest_ai_runner/SPECS.md#qi4) (Same Assistant Everywhere)

**Metric ids:**
- [metric-take-in-the-world](../../quest_ai_runner/SPECS.md#metric-for-take-in-requests-from-anywhere)
- [metric-expose-the-public-api](../../quest_ai_runner/consciousness/request_intake/SPECS.md#metric-for-take-in-requests-from-anywhere-expose-the-public-api)
- [metric-learn-by-example](../../quest_ai_runner/consciousness/request_intake/SPECS.md#metric-for-take-in-requests-from-anywhere-learn-by-example)
- [metric-operate-from-a-terminal](../../quest_ai_runner/consciousness/request_intake/SPECS.md#metric-for-take-in-requests-from-anywhere-operate-from-a-terminal)
- [metric-explain-qar](../../quest_ai_runner/consciousness/request_intake/SPECS.md#metric-for-take-in-requests-from-anywhere-explain-qar)

**Implementations:**
- [ways_in](../../quest_ai_runner/consciousness/request_intake/SPECS.md#take-in-the-worldways_in) (Channels, Terminal and Package as Ways In)

**Selected:** [ways_in](../../quest_ai_runner/consciousness/request_intake/SPECS.md#take-in-the-worldways_in) (Channels, Terminal and Package as Ways In)

**Interface name:** RequestTakingIn

**Authoritative metric id:** [metric-take-in-the-world](../../quest_ai_runner/SPECS.md#metric-for-take-in-requests-from-anywhere)

**Specializes:** @hub/take-in-requests-once

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Limitations:** text` to fill one): Limitations, Knowledge, Tags, Effects, Adopts.

### receive-input-mid-run

<!-- esoi-base: name=7db19af0 approach=59c5cf66 purpose=18bf4bef description=37da64c1 out_of_scope=45a26f6d measures_of_success=0dddeeeb milestones=415de229 knowledge=a85f9e5f parameters=96aa090e inputs=2af4f071 outputs=0fe33a1e effects=37594493 usage_notes=45c490e5 application_question=14584393 problem_ids=d0488842 ideal_ids=9ca4276a metric_ids=d9276340 implementations=f16d854a selected=f35aacd3 interface_name=ac249f13 authoritative_metric_id=d9276340 specializes=73e8946c milestones_sentence=1d11481b -->

> Chosen now: [In-Memory Thread-Safe Inbox](../../quest_ai_runner/consciousness/request_intake/SPECS.md#receive-input-mid-runin_memory) (it is the one selected and the metric determines it best, 13 of 13 cases).

**Name:** Receive input mid run

**Approach:** Holds each message a person sends during a run and delivers it once to the next decision of that same run.

**Purpose:** Lets a person change direction, pause or stop an assistant while it works, and be heard at its next decision.

**Description:** A person can redirect an assistant while it works.

**Out of scope:** Ordering messages across different conversations, and choosing how a run responds to what it is told.

**Measures of success:** A message pushed before or during a run reaches the next planner decision once, only for its own conversation, through a real orchestrator, and the port contract holds. For a deep worker with a live session: every message is written once and only to its own run (two concurrent runs never cross), one that lands as the run finishes is delivered once or left unclaimed, none is lost (a message written but not confirmed seen comes back as unseen), and work finished before a stop or pause is kept. Measured next to those: send-to-seen latency (p50 and p90 seconds, from the push to the model receiving it), acted-on share (steer cases whose required change happened, checked deterministically), stop-to-quiet time (from the stop request to the last tool event) and cost per run (dollars the run reports). Standing conditions: Deliver every pushed message to the next decision of the planner or of the running worker, exactly once, only for its own run. Lose none silently.

**Milestones:**
- message-reaches-its [metric=metric-receive-input-mid-run@tier-2]
  - **Sentence:** Each message reaches its own run's next decision exactly once, with send-to-seen latency, acted-on share, stop-to-quiet time and cost per run recorded on live stream-json runs at 3, then 10, then 30 runs, cheapest model first.

**Knowledge:** Interfaces used to hand-wire pending-input callables, so one generic, application-agnostic inbox replaced them. A running deep worker CAN be re-prompted: Claude Code's stream-json session takes a user message on stdin while a tool runs and reads it at its next step (0.4 s after that tool finished in a probe on this machine, 2026-10-19), and takes an interrupt that stops the running step and keeps the session. The one-shot subprocess runner cannot, so there a message is seen only at the next attempt boundary; the stream_json deep runner (run-deep-work) is the alternative that closes that gap. A priority flag documented to move running work to the background did not do so in the probe, so only the default priority is used.;Owner feedback, said once (2026-04-17): the person can stop the current processing completely and at once, turning off auto-run mid-run asks for acceptance of the next code run even if it is a retry, and the person can type or send a message while it is processing and the AI acts on it when ready

**Parameters:** no_tuning (no tuning parameters: the contract is three calls keyed by a conversation id: push, drain, peek), storage_settings (a distributed implementation chooses its own storage settings)

**Inputs:** push_input (a conversation id and a message string on push), drain_peek_input (a conversation id on drain and peek)

**Outputs:** drain_result (drain returns and removes the pending messages in arrival order), peek_result (peek returns them without removing)

**Effects:** drain_empties_queue (drain empties that conversation's queue), orchestrator_drain (the orchestrator drains between goal-loop steps when an inbox is wired)

**Usage notes:** Push once per incoming message from whatever interface receives it and wire the same inbox into the orchestrator. Supply a shared implementation when several processes serve one conversation.

**Application question:** What do you want to change, pause or stop while your assistant is working?

**Problem ids:**
- [QP1](#qp1) (Lost Or Unreported Tasks)

**Ideal ids:**
- [ideal-dependable-delivery](../../quest_ai_runner/consciousness/request_intake/SPECS.md#ideal-dependable-delivery) (Dependable Delivery)

**Metric ids:**
- [metric-receive-input-mid-run](../../quest_ai_runner/consciousness/request_intake/SPECS.md#metric-for-receive-input-mid-run)

**Implementations:**
- [in_memory](../../quest_ai_runner/consciousness/request_intake/SPECS.md#receive-input-mid-runin_memory) (In-Memory Thread-Safe Inbox)
- [resume_session](../../quest_ai_runner/intelligence/mind/SPECS.md#receive-input-mid-runresume_session) (Resume the Stored Session (the Person's Short Message))

**Selected:** [in_memory](../../quest_ai_runner/consciousness/request_intake/SPECS.md#receive-input-mid-runin_memory) (In-Memory Thread-Safe Inbox)

**Interface name:** InputInbox

**Authoritative metric id:** [metric-receive-input-mid-run](../../quest_ai_runner/consciousness/request_intake/SPECS.md#metric-for-receive-input-mid-run)

**Specializes:** @hub/take-in-requests-once

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Limitations:** text` to fill one): Limitations, Tags, Adopts.

### describe-an-attachment

<!-- esoi-base: name=a0b660a6 approach=187c8e48 purpose=e01c95b0 description=362fd40f out_of_scope=5b6ac96a measures_of_success=d1fd9513 milestones=15f06979 knowledge=2f24696f parameters=1969c055 inputs=0eafe3e6 outputs=4045a220 effects=249584c8 usage_notes=43b49aaf application_question=0c974b69 problem_ids=4421a273 ideal_ids=4b361c2b metric_ids=576a04cc implementations=2e502b53 selected=f33aa046 interface_name=8df2668d authoritative_metric_id=576a04cc specializes=73e8946c milestones_sentence=bfbfcdcf -->

> Chosen now: [One Vision-Model Call per Image (Today)](../../quest_ai_runner/consciousness/request_intake/SPECS.md#describe-an-attachmentvision_description) (it is the one selected). The metric's leader is [No Description, the Image Is Named Only (Proposed)](../../quest_ai_runner/consciousness/request_intake/SPECS.md#describe-an-attachmentskip_images).

**Name:** Describe an attachment

**Approach:** A prompt declared as a prompt spec makes one model call to describe an attached image so a reply can be grounded in it.

**Purpose:** Gives a person the text a vision model writes for an image a person attached at a cost and delay that its metric accepts.

**Description:** An attached image reaches the AI as text it can use.

**Out of scope:** Choosing the model tier (choose-a-model-for-each-tier does that), receiving the attachment (take-in-the-world does that) and the surrounding turn or run.

**Measures of success:** The metric is read from the cases without invented readings. Standing conditions: Never invent a reading. Add no time before a chat reply.

**Milestones:**
- its-metric-has
  - **Sentence:** Its metric has a case set and a recorded result for the current arm and the no-model floor.
- model-call-stays
  - **Sentence:** The model call stays only while it beats the floor on the metric.

**Knowledge:** Proposed 2026-10-28 so that this prompt has a solution and a metric that justify its cost, time and value; not built, so the metric is unmeasured and the current call is a direction, not a measured win.

**Parameters:** model_tier (the model tier), module_cap (any cap the module states)

**Inputs:** attached_files (the files a person attached: file name, media type and bytes)

**Outputs:** prepared_attachments (the prepared attachments: an image for a vision model or the text that describes it, and the text of a file)

**Effects:** one_model_call (one model call; no write beyond the text it returns)

**Usage notes:** Selected today: vision_description. The floor is a proposed arm with no model call.

**Application question:** What images have you attached, and how much cost or waiting will you accept to have them described?

**Problem ids:**
- [QP2](../../quest_ai_runner/body/SPECS.md#qp2) (Help That Does Not Know The Person)

**Ideal ids:**
- [QI2](../../quest_ai_runner/body/SPECS.md#qi2) (Personally Grounded Help)

**Metric ids:**
- [metric-describe-an-attachment](../../quest_ai_runner/consciousness/request_intake/SPECS.md#metric-for-describe-an-attachment)

**Implementations:**
- [vision_description](../../quest_ai_runner/consciousness/request_intake/SPECS.md#describe-an-attachmentvision_description) (One Vision-Model Call per Image (Today))
- [skip_images](../../quest_ai_runner/consciousness/request_intake/SPECS.md#describe-an-attachmentskip_images) (No Description, the Image Is Named Only (Proposed))

**Selected:** [vision_description](../../quest_ai_runner/consciousness/request_intake/SPECS.md#describe-an-attachmentvision_description) (One Vision-Model Call per Image (Today))

**Interface name:** AttachmentPreparing

**Authoritative metric id:** [metric-describe-an-attachment](../../quest_ai_runner/consciousness/request_intake/SPECS.md#metric-for-describe-an-attachment)

**Specializes:** @hub/take-in-requests-once

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Limitations:** text` to fill one): Limitations, Tags, Adopts.

### prioritize-what-competes-for-attention

<!-- esoi-base: name=fdef35d0 metric_ids=cdf51184 implementations=f1df325f selected=f1df325f interface_name=09a9179e adopts=32e31742 -->

> Chosen now: [Quest Ordering](../../quest_ai_runner/consciousness/prioritization/SPECS.md#prioritize-what-competes-for-attentionquest_ordering) (it is the one selected and it leads the metric, 55 of 55 cases).

**Name:** Prioritize what competes for attention

**Approach:**

**Purpose:**

**Description:**

**Measures of success:**

**Milestones:**

**Metric ids:**
- [metric-order-quest-work](../../quest_ai_runner/consciousness/SPECS.md#metric-for-prioritize-what-competes-for-attention)

**Implementations:**
- [quest_ordering](../../quest_ai_runner/consciousness/prioritization/SPECS.md#prioritize-what-competes-for-attentionquest_ordering) (Quest Ordering)

**Selected:** [quest_ordering](../../quest_ai_runner/consciousness/prioritization/SPECS.md#prioritize-what-competes-for-attentionquest_ordering) (Quest Ordering)

**Interface name:** Prioritizing

**Adopts:** @hub/prioritize-what-competes-for-attention

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Out of scope:** text` to fill one): Out of scope, Limitations, Knowledge, Tags, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Problem ids, Ideal ids, Authoritative metric id, Specializes.

### run-an-ai-session-in-a-terminal

<!-- esoi-base: name=b08f30ab metric_ids=3edc5c64 implementations=990fd3a0 selected=b6b19bb2 authoritative_metric_id=4bcfa7f2 adopts=87aeb726 -->

> Chosen now: [Conversation in the Hub's Selected Terminal (Opencode)](../../quest_ai_runner/consciousness/SPECS.md#run-an-ai-session-in-a-terminalopencode_terminal) (it is the one selected).

**Name:** Run an AI session in a terminal

**Approach:**

**Purpose:**

**Description:**

**Measures of success:**

**Milestones:**

**Metric ids:**
- [metric-terminal-requirements](../../quest_ai_runner/intelligence/mind/SPECS.md#metric-for-run-an-ai-session-in-a-terminal-terminal-requirements)
- [metric-assist-a-terminal-session](../../quest_ai_runner/consciousness/request_intake/SPECS.md#metric-for-run-an-ai-session-in-a-terminal-assist-a-terminal-session)
- [metric-terminal-uses-hub-renderers](../../quest_ai_runner/intelligence/mind/SPECS.md#metric-for-run-an-ai-session-in-a-terminal-terminal-uses-hub-renderers)

**Implementations:**
- [textual_screen](../../quest_ai_runner/consciousness/SPECS.md#run-an-ai-session-in-a-terminaltextual_screen) (Conversation Screen (Textual))
- [hub_terminal](../../quest_ai_runner/consciousness/SPECS.md#run-an-ai-session-in-a-terminalhub_terminal) (The Hub's Terminal with This Package's Binding)
- [opencode_terminal](../../quest_ai_runner/consciousness/SPECS.md#run-an-ai-session-in-a-terminalopencode_terminal) (Conversation in the Hub's Selected Terminal (Opencode))

**Selected:** [opencode_terminal](../../quest_ai_runner/consciousness/SPECS.md#run-an-ai-session-in-a-terminalopencode_terminal) (Conversation in the Hub's Selected Terminal (Opencode))

**Authoritative metric id:** [metric-terminal-requirements](../../quest_ai_runner/intelligence/mind/SPECS.md#metric-for-run-an-ai-session-in-a-terminal-terminal-requirements)

**Adopts:** @hub/run-an-ai-session-in-a-terminal

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Out of scope:** text` to fill one): Out of scope, Limitations, Knowledge, Tags, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Problem ids, Ideal ids, Interface name, Specializes.

### apply-changes-to-esoi-specifications

<!-- esoi-base: name=93ef3fc7 implementations=d0aba70a selected=64e4325d interface_name=bdc78ab4 authoritative_metric_id=f8f761a8 adopts=db8cbfe7 -->

> Chosen now: [Edit a Quest's Specification in Quest](../../quest_ai_runner/intelligence/critical_thinking/SPECS.md#apply-changes-to-esoi-specificationsquest_spec_records) (it is the one selected).

**Name:** Apply changes to ESOI specifications

**Approach:**

**Purpose:**

**Description:**

**Measures of success:**

**Milestones:**

**Implementations:**
- [quest_spec_records](../../quest_ai_runner/intelligence/critical_thinking/SPECS.md#apply-changes-to-esoi-specificationsquest_spec_records) (Edit a Quest's Specification in Quest)
- [metric_source](../../quest_ai_runner/intelligence/critical_thinking/SPECS.md#apply-changes-to-esoi-specificationsmetric_source) (Read a Metric's Current Value from Its Named Source)
- [derived_flag](../../quest_ai_runner/intelligence/critical_thinking/SPECS.md#apply-changes-to-esoi-specificationsderived_flag) (Skip a Quest's Own Rows by the Wire Derived Flag)

**Selected:** [quest_spec_records](../../quest_ai_runner/intelligence/critical_thinking/SPECS.md#apply-changes-to-esoi-specificationsquest_spec_records) (Edit a Quest's Specification in Quest)

**Interface name:** RecordsEditing

**Authoritative metric id:** [metric-work-esoi-application](../../quest_ai_runner/intelligence/critical_thinking/esoi_application/SPECS.md#metric-for-apply-changes-to-esoi-specifications-work-esoi-application)

**Adopts:** @hub/apply-changes-to-esoi-specifications

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Out of scope:** text` to fill one): Out of scope, Limitations, Knowledge, Tags, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Problem ids, Ideal ids, Metric ids, Specializes.

### translate-success-into-metrics

<!-- esoi-base: name=e450ba1d metric_ids=1c3bc8ba implementations=9b97d436 selected=6457dc65 interface_name=e58b5635 adopts=e121daa4 -->

> Chosen now: [Capped Model Draft per Task (Today)](../../quest_ai_runner/intelligence/critical_thinking/SPECS.md#translate-success-into-metricscapped_model_draft) (it is the one selected and the metric determines it best, 10 of 10 cases).

**Name:** Translate success into metrics

**Approach:**

**Purpose:**

**Description:**

**Measures of success:**

**Milestones:**

**Metric ids:**
- [metric-draft-a-metric](../../quest_ai_runner/intelligence/critical_thinking/SPECS.md#metric-for-translate-success-into-metrics)

**Implementations:**
- [capped_model_draft](../../quest_ai_runner/intelligence/critical_thinking/SPECS.md#translate-success-into-metricscapped_model_draft) (Capped Model Draft per Task (Today))
- [ask_owner](../../quest_ai_runner/intelligence/critical_thinking/SPECS.md#translate-success-into-metricsask_owner) (Ask the Owner to Write It (Floor, Proposed))

**Selected:** [capped_model_draft](../../quest_ai_runner/intelligence/critical_thinking/SPECS.md#translate-success-into-metricscapped_model_draft) (Capped Model Draft per Task (Today))

**Interface name:** MetricDrafting

**Adopts:** @hub/translate-success-into-metrics

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Out of scope:** text` to fill one): Out of scope, Limitations, Knowledge, Tags, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Problem ids, Ideal ids, Authoritative metric id, Specializes.

### check-goal-completion

<!-- esoi-base: name=ff86d367 metric_ids=f2818347 implementations=0a05c322 selected=f498efc7 interface_name=065e0f99 adopts=9a8a387b -->

> Chosen now: [Production Judges Under a Scripted Provider](../../quest_ai_runner/intelligence/critical_thinking/SPECS.md#check-goal-completionqar_judges) (it is the one selected and the metric determines it best, 61 of 61 cases).

**Name:** Check goal completion

**Approach:**

**Purpose:**

**Description:**

**Measures of success:**

**Milestones:**

**Metric ids:**
- [metric-judge-a-decision](../../quest_ai_runner/intelligence/critical_thinking/SPECS.md#metric-for-check-goal-completion)

**Implementations:**
- [qar_judges](../../quest_ai_runner/intelligence/critical_thinking/SPECS.md#check-goal-completionqar_judges) (Production Judges Under a Scripted Provider)
- [no_call_floor](../../quest_ai_runner/intelligence/critical_thinking/SPECS.md#check-goal-completionno_call_floor) (No-Call Floor of the Quest Ranker and Reach Judge)
- [live_judges](../../quest_ai_runner/intelligence/critical_thinking/SPECS.md#check-goal-completionlive_judges) (Live Quest Ranker and Reach Judge on a Small Model)

**Selected:** [qar_judges](../../quest_ai_runner/intelligence/critical_thinking/SPECS.md#check-goal-completionqar_judges) (Production Judges Under a Scripted Provider)

**Interface name:** DecisionJudging

**Adopts:** @hub/check-goal-completion

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Out of scope:** text` to fill one): Out of scope, Limitations, Knowledge, Tags, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Problem ids, Ideal ids, Authoritative metric id, Specializes.

### judge-response-quality

<!-- esoi-base: name=5410d6f0 knowledge=ac1812db metric_ids=17e16786 implementations=ec6b107c selected=a1e6a4ef interface_name=1440da8a authoritative_metric_id=094481a2 adopts=91c86fad -->

> Chosen now: [Production Guard Engines Under Test](../../quest_ai_runner/intelligence/critical_thinking/SPECS.md#judge-response-qualityqar_guards) (it is the one selected and the metric determines it best, 54 of 54 cases).

**Name:** Judge response quality

**Approach:**

**Purpose:**

**Description:**

**Measures of success:**

**Milestones:**

**Knowledge:** 2026-12-15, measured on real-shaped cases and read by a person: a reply cut a true due date because the date check counted the 50 and 10 inside a quest's own name (Sub-50 10K) as readings the date was carried from; numbers inside names the evidence holds are not figures. A question about one named thing (a supplier, a purchase) answered through the quest-wide status snapshot got the quest's counts and the next goal of another part of it; it is answered from only the goals it is about. A how-does-it-stand sentence written from goals alone ignored the quest's state and notes in context; the sentence is now given them. Detail-read gate read the notes of tool names listed like quests. A conditional order whose condition is false (add a goal if over the cap) must be declared act_declined, else the act-without-write gate replans it as tool steps and the planner hunts for entries the context already holds (the run spent many more model calls than the context needed, and now spends far fewer). 2026-12-15 (later, read by a person on production-shaped cases): a request for one day's plan (the analyser's plans_one_day, beside plans_period) is answered from today alone with a one-day directive, no counts line and no week layout, with assumptions in one short sentence after the plan, since a week-shaped snapshot spread a day's blocks over several days and opened with a status line; clock times in a plan are its own proposal and need no source; an order's reply (user_intent act) is held to the settled standard whatever default-like shape the planner named (brief, readback), since a brief shape let a write turn add unasked next-up lines about other goals; an empty schedule read says nothing is scheduled (the end-to-end world now answers get_schedule in production's shape, so the placeholder that made the reply say the lookup returned nothing is gone); the detail-read gate no longer reads a practiced operation's name (place_goal_at_time) as a quest, which cost two planner steps and lost the plan shape on every plan turn.

**Metric ids:**
- [metric-guard-a-reply](../../quest_ai_runner/intelligence/critical_thinking/SPECS.md#metric-for-judge-response-quality-guard-a-reply)
- [metric-judge-esoi-behavior](../../quest_ai_runner/self/integrity/SPECS.md#metric-for-judge-response-quality-judge-esoi-behavior)

**Implementations:**
- [qar_guards](../../quest_ai_runner/intelligence/critical_thinking/SPECS.md#judge-response-qualityqar_guards) (Production Guard Engines Under Test)
- [model_judge](../../quest_ai_runner/intelligence/critical_thinking/SPECS.md#judge-response-qualitymodel_judge) (Rubric-Based Model Judge)
- [regex_only](../../quest_ai_runner/intelligence/critical_thinking/SPECS.md#judge-response-qualityregex_only) (Regex-Check Floor)

**Selected:** [qar_guards](../../quest_ai_runner/intelligence/critical_thinking/SPECS.md#judge-response-qualityqar_guards) (Production Guard Engines Under Test)

**Interface name:** ReplyGuarding

**Authoritative metric id:** [metric-guard-a-reply](../../quest_ai_runner/intelligence/critical_thinking/SPECS.md#metric-for-judge-response-quality-guard-a-reply)

**Adopts:** @hub/judge-response-quality

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Out of scope:** text` to fill one): Out of scope, Limitations, Tags, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Problem ids, Ideal ids, Specializes.

### check-a-decision-with-independent-views

<!-- esoi-base: name=7abacb59 implementations=2ea904a5 adopts=f254df50 -->

> No implementation is selected yet.

**Name:** Check a decision with independent views

**Approach:**

**Purpose:**

**Description:**

**Measures of success:**

**Milestones:**

**Implementations:**
- [chat_reply_views](../../quest_ai_runner/intelligence/critical_thinking/SPECS.md#check-a-decision-with-independent-viewschat_reply_views) (Chat Reply Held to the Turn's Reads and Executed Actions)

**Adopts:** @hub/check-a-decision-with-independent-views

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Out of scope:** text` to fill one): Out of scope, Limitations, Knowledge, Tags, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Problem ids, Ideal ids, Metric ids, Selected, Interface name, Authoritative metric id, Specializes.

### remember-across-requests

<!-- esoi-base: name=9d63afdd tags=98f47878 metric_ids=22e2992a implementations=9926d4fa selected=5bbc793e interface_name=c9154977 authoritative_metric_id=22e2992a adopts=e8573e95 -->

> Chosen now: [Local Session-File Conversation Store](../../quest_ai_runner/intelligence/higher_mind/objectives/SPECS.md#remember-across-requestssession_file) (it is the one selected).

**Name:** Remember across requests

**Approach:**

**Purpose:**

**Description:**

**Measures of success:**

**Milestones:**

**Tags:** [{"tag": "private-data", "risk_ids": []}]

**Metric ids:**
- [metric-remember-conversations](../../quest_ai_runner/intelligence/higher_mind/objectives/SPECS.md#metric-for-remember-across-requests)

**Implementations:**
- [session_file](../../quest_ai_runner/intelligence/higher_mind/objectives/SPECS.md#remember-across-requestssession_file) (Local Session-File Conversation Store)
- [rep_notes](../../quest_ai_runner/intelligence/higher_mind/objectives/SPECS.md#remember-across-requestsrep_notes) (Representative's Learned Notes)

**Selected:** [session_file](../../quest_ai_runner/intelligence/higher_mind/objectives/SPECS.md#remember-across-requestssession_file) (Local Session-File Conversation Store)

**Interface name:** ConversationRemembering

**Authoritative metric id:** [metric-remember-conversations](../../quest_ai_runner/intelligence/higher_mind/objectives/SPECS.md#metric-for-remember-across-requests)

**Adopts:** @hub/remember-across-requests

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Out of scope:** text` to fill one): Out of scope, Limitations, Knowledge, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Problem ids, Ideal ids, Specializes.

### guide-toward-longer-term-outcomes

<!-- esoi-base: name=6c7a0e88 metric_ids=afee16a0 implementations=56e49ff4 selected=8fde66e8 interface_name=3f63cfe7 authoritative_metric_id=afee16a0 adopts=42173e7c -->

> Chosen now: [Computed Frame in the Prompt](../../quest_ai_runner/intelligence/higher_mind/objectives/SPECS.md#guide-toward-longer-term-outcomesframe-line) (it is the one selected and it leads the metric, 3 of 3 cases).

**Name:** Guide toward longer-term outcomes

**Approach:**

**Purpose:**

**Description:**

**Measures of success:**

**Milestones:**

**Metric ids:**
- [metric-ground-in-intent](../../quest_ai_runner/intelligence/critical_thinking/SPECS.md#metric-for-guide-toward-longer-term-outcomes)

**Implementations:**
- [none](../../quest_ai_runner/intelligence/higher_mind/objectives/SPECS.md#guide-toward-longer-term-outcomesnone) (Prompts Without the Intent Frame)
- [frame-line](../../quest_ai_runner/intelligence/higher_mind/objectives/SPECS.md#guide-toward-longer-term-outcomesframe-line) (Computed Frame in the Prompt)
- [frame-card-drilldown](../../quest_ai_runner/intelligence/higher_mind/objectives/SPECS.md#guide-toward-longer-term-outcomesframe-card-drilldown) (Frame Plus Intent Card and Record Drill-Down)
- [frame-lazy-spec](../../quest_ai_runner/intelligence/higher_mind/objectives/SPECS.md#guide-toward-longer-term-outcomesframe-lazy-spec) (Frame Plus a Lazily Generated Quest Specification)

**Selected:** [frame-line](../../quest_ai_runner/intelligence/higher_mind/objectives/SPECS.md#guide-toward-longer-term-outcomesframe-line) (Computed Frame in the Prompt)

**Interface name:** IntentGrounding

**Authoritative metric id:** [metric-ground-in-intent](../../quest_ai_runner/intelligence/critical_thinking/SPECS.md#metric-for-guide-toward-longer-term-outcomes)

**Adopts:** @hub/guide-toward-longer-term-outcomes

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Out of scope:** text` to fill one): Out of scope, Limitations, Knowledge, Tags, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Problem ids, Ideal ids, Specializes.

### guide-toward-the-long-term-goal

<!-- esoi-base: name=5225dc2a approach=d0698a67 purpose=d045581d description=0089c95d out_of_scope=b8c132b2 measures_of_success=19acff6b milestones=6612ca6c knowledge=c38cce30 parameters=095e5240 inputs=561071a7 outputs=68c13850 effects=eb2216cf usage_notes=5ae00178 application_question=e09d4093 problem_ids=29cf9f9b ideal_ids=da3d8476 metric_ids=f25ab502 implementations=8be0c17c selected=6d20c1d9 interface_name=b20ef487 authoritative_metric_id=f25ab502 specializes=42173e7c milestones_sentence=f131d976 -->

> Chosen now: [Long-Term Guidance Section in the Reply Voice](../../quest_ai_runner/intelligence/higher_mind/objectives/SPECS.md#guide-toward-the-long-term-goalguided_v2) (it is the one selected and it leads the metric, 9 of 10 cases).

**Name:** Guide toward the long-term goal

**Approach:** The reply voice answers first. A directive about the long-term goal is added to it, saying when to add one short pointer, at which level, with the real milestone and reading, and when to leave it out; a grader checks both sides on labelled cases.

**Purpose:** Keeps the person moving toward the end they are working for, without hijacking a simple question or nagging.

**Description:** A reply points the person toward their quest's next step without nagging.

**Out of scope:** Choosing the milestone or the metric (the quest and its intent hold them), creating or linking intents (only a person does), the representative's standing view (quest-intents holds it) and correcting a repeated mistake (guide-by-feedback does that).

**Measures of success:** Nudge cases right and restraint cases right rise together, per intent level. Standing conditions: Never invent a milestone, date or figure. Answer the request first. Add no model call before the reply.

**Milestones:**
- two-sided-metric
  - **Sentence:** The two-sided metric has a case set and a recorded result for the floor, the current reply voice and the guided arm.
- guided-arm-beats
  - **Sentence:** The guided arm beats the current reply voice on the two-sided value, with no invented figure and no more awkward restraint cases.

**Knowledge:** Proposed 2026-10-29 from the 2026-10-27 accountability meeting transcript (spiritual_data_funding/human_context/meetings/transcripts/2026-10-27-accountability-meeting-1JByS08XMyrA7HJk5rVpRQaRJqG29wMyzUk9QfHMba8k.txt, 49:15 to 50:27) and the 2026-10-28 excerpt (hierarchy of intents, 24:44 to 25:50). The direction: the assistant should generally encourage the person to move forward on the long-term goal, thinking in ESOI terms, aware of the next target milestone and the current metric, at whatever intent level makes sense for the context, and the metric must also catch awkward use of it.

**Parameters:** directive_text (the directive text), word_limit (the word limit of the reply), model_tier (the model tier)

**Inputs:** quest_context (the quest, its next milestone and metric reading, the intent hierarchy it sits under or, for a representative, its assigned quests), conversation (the conversation so far), message (the message)

**Outputs:** reply (the reply, with or without one short pointer)

**Effects:** reply_text_only (none beyond the reply text; no added call)

**Usage notes:** Selected: guided_v2 (the LONG_TERM_GUIDANCE section of REPLY_VOICE_SYSTEM). reply_voice is the reply voice before it, guided the first candidate directive, no_nudge the floor.

**Application question:** What long-term goal are you working toward, and how short should the reminder of it be?

**Problem ids:**
- [prob-long-term-goal-goes-quiet](../../quest_ai_runner/consciousness/SPECS.md#prob-long-term-goal-goes-quiet) (Long-Term Goal Goes Quiet)

**Ideal ids:**
- [ideal-moves-me-forward](../../quest_ai_runner/consciousness/SPECS.md#ideal-moves-me-forward) (Moves Me Forward Without Nagging)

**Metric ids:**
- [metric-guide-toward-the-long-term-goal](../../quest_ai_runner/intelligence/higher_mind/objectives/SPECS.md#metric-for-guide-toward-the-long-term-goal)

**Implementations:**
- [reply_voice](../../quest_ai_runner/intelligence/higher_mind/objectives/SPECS.md#guide-toward-the-long-term-goalreply_voice) (Reply Voice Before the Long-Term Guidance Section (Prior))
- [guided](../../quest_ai_runner/intelligence/higher_mind/objectives/SPECS.md#guide-toward-the-long-term-goalguided) (Reply Voice Plus a Long-Term Guidance Directive (Proposed))
- [no_nudge](../../quest_ai_runner/intelligence/higher_mind/objectives/SPECS.md#guide-toward-the-long-term-goalno_nudge) (Plain Answer Only (Floor))
- [guided_v2](../../quest_ai_runner/intelligence/higher_mind/objectives/SPECS.md#guide-toward-the-long-term-goalguided_v2) (Long-Term Guidance Section in the Reply Voice)

**Selected:** [guided_v2](../../quest_ai_runner/intelligence/higher_mind/objectives/SPECS.md#guide-toward-the-long-term-goalguided_v2) (Long-Term Guidance Section in the Reply Voice)

**Interface name:** LongTermGuiding

**Authoritative metric id:** [metric-guide-toward-the-long-term-goal](../../quest_ai_runner/intelligence/higher_mind/objectives/SPECS.md#metric-for-guide-toward-the-long-term-goal)

**Specializes:** @hub/guide-toward-longer-term-outcomes

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Limitations:** text` to fill one): Limitations, Tags, Adopts.

### merge-context-into-one-view

<!-- esoi-base: name=306e2d3d metric_ids=228c4d2b implementations=7b87f9d4 selected=0d8d230c interface_name=0c5169ce authoritative_metric_id=7ab55571 adopts=b20c125c -->

> Chosen now: [The Planner Prompt Written by the Real Loop](../../quest_ai_runner/intelligence/mind/SPECS.md#merge-context-into-one-viewplanner_prompt) (it is the one selected). The metric's leader is [Live Assembly-Point Driver](../../quest_ai_runner/intelligence/mind/SPECS.md#merge-context-into-one-viewlive).

**Name:** Merge context into one view

**Approach:**

**Purpose:**

**Description:**

**Measures of success:**

**Milestones:**

**Metric ids:**
- [metric-assemble-a-prompt](../../quest_ai_runner/intelligence/mind/SPECS.md#metric-for-merge-context-into-one-view-assemble-a-prompt)
- [metric-dashboard-suggestion-answers](../../quest_ai_runner/intelligence/mind/SPECS.md#metric-for-merge-context-into-one-view-dashboard-suggestion-answers)

**Implementations:**
- [live](../../quest_ai_runner/intelligence/mind/SPECS.md#merge-context-into-one-viewlive) (Live Assembly-Point Driver)
- [situational](../../quest_ai_runner/intelligence/mind/SPECS.md#merge-context-into-one-viewsituational) (Planner Prompt with Only the Rules That Apply to the Turn)
- [planner_prompt](../../quest_ai_runner/intelligence/mind/SPECS.md#merge-context-into-one-viewplanner_prompt) (The Planner Prompt Written by the Real Loop)

**Selected:** [planner_prompt](../../quest_ai_runner/intelligence/mind/SPECS.md#merge-context-into-one-viewplanner_prompt) (The Planner Prompt Written by the Real Loop)

**Interface name:** PromptAssembling

**Authoritative metric id:** [metric-assemble-a-prompt](../../quest_ai_runner/intelligence/mind/SPECS.md#metric-for-merge-context-into-one-view-assemble-a-prompt)

**Adopts:** @hub/merge-context-into-one-view

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Out of scope:** text` to fill one): Out of scope, Limitations, Knowledge, Tags, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Problem ids, Ideal ids, Specializes.

### plan-a-request-into-pieces

<!-- esoi-base: name=e9bde20f problem_ids=e5f739ea ideal_ids=927f5517 metric_ids=fb2967e2 implementations=e45774a6 selected=ef3a42e3 interface_name=602eb537 authoritative_metric_id=741141a3 adopts=5e23138b -->

> Chosen now: [The Loop Planner Decides the Route](../../quest_ai_runner/intelligence/mind/planner/SPECS.md#plan-a-request-into-piecesplanner_route) (it is the one selected). [Keyword Rules Floor](../../quest_ai_runner/intelligence/mind/SPECS.md#plan-a-request-into-pieceskeyword_rules) is a challenger at three.

**Name:** Plan a request into pieces

**Approach:**

**Purpose:**

**Description:**

**Measures of success:**

**Milestones:**

**Problem ids:**
- [prob-general-question-answered-as-records-question](#prob-general-question-answered-as-records-question) (General Question Answered As A Records Question)

**Ideal ids:**
- [ideal-answers-in-the-sense-of-the-quest](../../quest_ai_runner/intelligence/mind/SPECS.md#ideal-answers-in-the-sense-of-the-quest) (Answers In The Quest's Own Sense)

**Metric ids:**
- [metric-route-a-message](../../quest_ai_runner/consciousness/request_intake/SPECS.md#metric-for-plan-a-request-into-pieces-route-a-message)
- [metric-core-ml-tasks](../../quest_ai_runner/intelligence/mind/SPECS.md#metric-for-plan-a-request-into-pieces-core-ml-tasks)

**Implementations:**
- [qar_planner](../../quest_ai_runner/intelligence/mind/SPECS.md#plan-a-request-into-piecesqar_planner) (Full Planner Decision)
- [keyword_rules](../../quest_ai_runner/intelligence/mind/SPECS.md#plan-a-request-into-pieceskeyword_rules) (Keyword Rules Floor)
- [planner_route](../../quest_ai_runner/intelligence/mind/planner/SPECS.md#plan-a-request-into-piecesplanner_route) (The Loop Planner Decides the Route)
- [message-route-family](../../quest_ai_runner/intelligence/mind/SPECS.md#plan-a-request-into-piecesmessage-route-family) (Classify Through the Message Router Alternatives)
- [registry-conditioned-routing](../../quest_ai_runner/intelligence/mind/SPECS.md#plan-a-request-into-piecesregistry-conditioned-routing) (Route with the Registry of Examples, by Model Tier)
- [labelled_rows](../../quest_ai_runner/intelligence/mind/SPECS.md#plan-a-request-into-pieceslabelled_rows) (Measured Only on Labelled Rows)
- [none_mapped](../../quest_ai_runner/intelligence/mind/SPECS.md#plan-a-request-into-piecesnone_mapped) (No Task Mapped to a Measure)

**Selected:** [planner_route](../../quest_ai_runner/intelligence/mind/planner/SPECS.md#plan-a-request-into-piecesplanner_route) (The Loop Planner Decides the Route)

**Interface name:** MessageRouting

**Authoritative metric id:** [metric-route-a-message](../../quest_ai_runner/consciousness/request_intake/SPECS.md#metric-for-plan-a-request-into-pieces-route-a-message)

**Adopts:** @hub/plan-a-request-into-pieces

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Out of scope:** text` to fill one): Out of scope, Limitations, Knowledge, Tags, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Specializes.

### replay-known-operations

<!-- esoi-base: name=77eea01f approach=58d4d725 purpose=2dc96b5a description=6eba9183 out_of_scope=6508e377 measures_of_success=8cd9aeb0 milestones=58567590 knowledge=bdabf63e parameters=f1964afa inputs=c6bd5429 outputs=f1803e6e effects=9865285d usage_notes=298a121e application_question=01839680 problem_ids=01210caf ideal_ids=204e0a94 metric_ids=0e3e015b implementations=6f773687 selected=2cb200de interface_name=cc6d6c8d authoritative_metric_id=0e3e015b specializes=5e23138b milestones_sentence=509778fb -->

> Chosen now: [The Recipe Store of the Loop](../../quest_ai_runner/intelligence/mind/SPECS.md#replay-known-operationsstored_recipes) (it is the one selected). [Offline Planner-Only Baseline](../../quest_ai_runner/intelligence/mind/SPECS.md#replay-known-operationsplanner_only_offline) is a challenger at live.

**Name:** Replay known operations

**Approach:** Recognises a repeated request by its match to a recorded successful operation and replays it, filling only the arguments.

**Purpose:** Speeds up a quest's repeated operations by recognising a request that worked before and replaying the known steps.

**Description:** A request that worked before is answered without planning again.

**Out of scope:** Lookalike writes that only resemble a recorded operation, and plain conversation.

**Measures of success:** Right tool and arguments on a repeat, no tool on a near miss or on chat, a large share of repeats served from recipes, and fewer model calls than the planner-only path at the same pass rate.

**Milestones:**
- recipe-replay-planner [metric=metric-replay-known-operations@tier-4]
  - **Sentence:** Recipe replay and the planner-only path reach the same pass rate on repeat requests when both run live through the claude CLI, with recipe replay making fewer model calls and its hit rate recorded.

**Knowledge:** A lookalike request must never trigger a write, so replay carries a guard for mutating operations and a minimum match score. The offline arm uses a rule model written with the cases in view, so it proves the engine, not a real model's judgment. Recipes are learned only from successes.;Owner feedback, said once more (2026-12-05, strengthens the recipe rule): a simple standard operation finishes within 20 seconds, and testing continues until such requests work in the chat

**Parameters:** recipe_store (the recipe store path, or none for memory only), min_match_score (the minimum match score), scope_tags (scope tags for learning and matching), planner_model_tier (the planner model tier)

**Inputs:** user_request (a user request), tool_registry (the registry of available tools)

**Outputs:** run_result (the reply text and exit reason of the run, with the tool executed and its arguments when a recipe fired)

**Effects:** learn_recipe (learns a new recipe after a successful operation and rewrites the recipe file atomically under a lock), execute_tool (may execute a tool)

**Usage notes:** Enable by configuring a recipe store on the orchestrator; compare against a planner-only run on the same tasks before trusting it, and keep mutating operations behind the guard.

**Application question:** Where should repeated operations be remembered, and how closely must a new request match one before it is replayed?

**Problem ids:**
- [prob-unrequested-or-partial-changes](../../quest_ai_runner/world/tools/SPECS.md#prob-unrequested-or-partial-changes) (Unrequested Or Partial Changes)

**Ideal ids:**
- [ideal-exact-change](../../quest_ai_runner/world/tools/SPECS.md#ideal-exact-change) (Exact Change)

**Metric ids:**
- [metric-replay-known-operations](../../quest_ai_runner/intelligence/mind/SPECS.md#metric-for-replay-known-operations)

**Implementations:**
- [recipe_replay](../../quest_ai_runner/intelligence/mind/SPECS.md#replay-known-operationsrecipe_replay) (Live Recipe Replay Arm)
- [planner_only](../../quest_ai_runner/intelligence/mind/SPECS.md#replay-known-operationsplanner_only) (Live Planner-Only Baseline)
- [recipe_replay_offline](../../quest_ai_runner/intelligence/mind/SPECS.md#replay-known-operationsrecipe_replay_offline) (Offline Recipe Replay Arm)
- [planner_only_offline](../../quest_ai_runner/intelligence/mind/SPECS.md#replay-known-operationsplanner_only_offline) (Offline Planner-Only Baseline)
- [stored_recipes](../../quest_ai_runner/intelligence/mind/SPECS.md#replay-known-operationsstored_recipes) (The Recipe Store of the Loop)

**Selected:** [stored_recipes](../../quest_ai_runner/intelligence/mind/SPECS.md#replay-known-operationsstored_recipes) (The Recipe Store of the Loop)

**Interface name:** OperationReplaying

**Authoritative metric id:** [metric-replay-known-operations](../../quest_ai_runner/intelligence/mind/SPECS.md#metric-for-replay-known-operations)

**Specializes:** @hub/plan-a-request-into-pieces

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Limitations:** text` to fill one): Limitations, Tags, Adopts.

### route-a-request

<!-- esoi-base: name=b6ce87c2 knowledge=3ac996ae metric_ids=61b05dbc implementations=b1b4f4ad selected=7c56aa13 interface_name=c5341f85 authoritative_metric_id=61b05dbc adopts=51a6e41e -->

> Chosen now: [One call over the nearest labelled requests](../../quest_ai_runner/intelligence/mind/SPECS.md#route-a-requestexamples_classifier) (it is the one selected). The metric's leader is [Route Read Off the Planner Decision](../../quest_ai_runner/intelligence/mind/SPECS.md#route-a-requestplanner_derived).

**Name:** Route a request

**Approach:**

**Purpose:**

**Description:**

**Measures of success:**

**Milestones:**

**Knowledge:** Measured on 2026-12-15, counts in the results log and none of the private requests or labels in this repository. On the tagged real requests, cross-validated, the one-call arm over the nearest labelled requests names an accepted path far more often than the vote of the nearest or the commonest-path floor, and on a staged sample it led the planner-derived chain. A live typed turn asks the selected arm for the path first when the arm decides it in one call (DECIDES_PATH); no flag does this. Held to the whole turn (end_to_end with the arm as the route) neither arm met the 0.95 the cascade requires at its staged stage on a stratified sample, and the failures were the same in both except one wording check (a multi-part add that did only one goal, a web question answered without a search, a latency limit on a goal add), so they are not the path call's. The metric therefore does not yet choose between the arms; the shared failures are what to fix next.

**Metric ids:**
- [metric-route-a-request](../../quest_ai_runner/intelligence/mind/SPECS.md#metric-for-route-a-request)

**Implementations:**
- [planner_derived](../../quest_ai_runner/intelligence/mind/SPECS.md#route-a-requestplanner_derived) (Route Read Off the Planner Decision)
- [single_classifier](../../quest_ai_runner/intelligence/mind/SPECS.md#route-a-requestsingle_classifier) (One Cheap Classifier Call)
- [majority_floor](../../quest_ai_runner/intelligence/mind/SPECS.md#route-a-requestmajority_floor) (Always Information)
- [examples_classifier](../../quest_ai_runner/intelligence/mind/SPECS.md#route-a-requestexamples_classifier) (One call over the nearest labelled requests)
- [nearest_vote](../../quest_ai_runner/intelligence/mind/SPECS.md#route-a-requestnearest_vote) (Vote of the nearest labelled requests)

**Selected:** [examples_classifier](../../quest_ai_runner/intelligence/mind/SPECS.md#route-a-requestexamples_classifier) (One call over the nearest labelled requests)

**Interface name:** RequestRouting

**Authoritative metric id:** [metric-route-a-request](../../quest_ai_runner/intelligence/mind/SPECS.md#metric-for-route-a-request)

**Adopts:** @hub/route-a-request

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Out of scope:** text` to fill one): Out of scope, Limitations, Tags, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Problem ids, Ideal ids, Specializes.

### resolve-a-reference

<!-- esoi-base: name=bbab93cd interface_name=6d278b4e adopts=b0daf10c -->

> No implementation is selected yet.

**Name:** Resolve a reference

**Approach:**

**Purpose:**

**Description:**

**Measures of success:**

**Milestones:**

**Interface name:** ReferenceResolving

**Adopts:** @hub/resolve-a-reference

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Out of scope:** text` to fill one): Out of scope, Limitations, Knowledge, Tags, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Problem ids, Ideal ids, Metric ids, Implementations, Selected, Authoritative metric id, Specializes.

### signal-risks-before-risky-steps

<!-- esoi-base: name=b7ef2a1e tags=3619981d metric_ids=fc148c94 implementations=7d347c7c selected=e117fc61 interface_name=3e6cc7ca adopts=99713b0b -->

> Chosen now: [Digest-Driven Overseer](../../quest_ai_runner/intelligence/nervous_system/SPECS.md#signal-risks-before-risky-stepsoverseer) (it is the one selected). The metric's leader is [No-Judgement Digest Probe](../../evaluation/components/overseer_signals/impls/SPECS.md#signal-risks-before-risky-stepsdigest_probe).

**Name:** Signal risks before risky steps

**Approach:**

**Purpose:**

**Description:**

**Measures of success:**

**Milestones:**

**Tags:** [{"tag": "unattended", "risk_ids": []}]

**Metric ids:**
- [metric-watch-a-run](../SPECS.md#metric-for-signal-risks-before-risky-steps)

**Implementations:**
- [fact_questions](../../quest_ai_runner/intelligence/SPECS.md#signal-risks-before-risky-stepsfact_questions) (Overseer That Asks Questions of Fact (Proposed))
- [per_risk_response](../../quest_ai_runner/intelligence/SPECS.md#signal-risks-before-risky-stepsper_risk_response) (Per-Risk Response Chosen by Metric (Proposed))
- [digest_probe](../../evaluation/components/overseer_signals/impls/SPECS.md#signal-risks-before-risky-stepsdigest_probe) (No-Judgement Digest Probe)
- [live_model](../../evaluation/components/overseer_signals/impls/SPECS.md#signal-risks-before-risky-stepslive_model) (Live Overseer Model Arm)
- [overseer](../../quest_ai_runner/intelligence/nervous_system/SPECS.md#signal-risks-before-risky-stepsoverseer) (Digest-Driven Overseer)
- [no_overseer](../../quest_ai_runner/intelligence/SPECS.md#signal-risks-before-risky-stepsno_overseer) (No Overseer (Configuration Off))

**Selected:** [overseer](../../quest_ai_runner/intelligence/nervous_system/SPECS.md#signal-risks-before-risky-stepsoverseer) (Digest-Driven Overseer)

**Interface name:** RunWatching

**Adopts:** @hub/signal-risks-before-risky-steps

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Out of scope:** text` to fill one): Out of scope, Limitations, Knowledge, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Problem ids, Ideal ids, Authoritative metric id, Specializes.

### start-standing-work-when-due

<!-- esoi-base: name=cb3ebf22 outputs=984a35bd interface_name=bc82f7f1 adopts=d88c0ccc -->

> No implementation is selected yet.

**Name:** Start standing work when due

**Approach:**

**Purpose:**

**Description:**

**Measures of success:**

**Milestones:**

**Outputs:** due_triggers (the triggers that are due now, each with why it is due)

**Interface name:** Proactive

**Adopts:** @hub/start-standing-work-when-due

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Out of scope:** text` to fill one): Out of scope, Limitations, Knowledge, Tags, Parameters, Inputs, Effects, Usage notes, Application question, Problem ids, Ideal ids, Metric ids, Implementations, Selected, Authoritative metric id, Specializes.

### retrieve-context-within-a-token-budget

<!-- esoi-base: name=93b37d82 metric_ids=a34a6638 implementations=a4ad0cc2 selected=695863e2 interface_name=1c0b8b99 authoritative_metric_id=a34a6638 adopts=0100df55 -->

> Chosen now: [Blind Text Search](../../quest_ai_runner/intelligence/subconscious/context_retriever/SPECS.md#retrieve-context-within-a-token-budgetblind_grep) (it is the one selected). The metric's leader is [BM25 and Dense Fused by Reciprocal Rank (Hub)](../../quest_ai_runner/intelligence/subconscious/context_retriever/SPECS.md#retrieve-context-within-a-token-budgethub_hybrid_rrf).

**Name:** Retrieve context within a token budget

**Approach:**

**Purpose:**

**Description:**

**Measures of success:**

**Milestones:**

**Metric ids:**
- [metric-select-context](../../quest_ai_runner/intelligence/subconscious/context_retriever/SPECS.md#metric-for-retrieve-context-within-a-token-budget)

**Implementations:**
- [idf_docstrings](../../quest_ai_runner/intelligence/subconscious/context_retriever/SPECS.md#retrieve-context-within-a-token-budgetidf_docstrings) (Field-Weighted Keyword Arm)
- [idf_paths_only](../../quest_ai_runner/intelligence/subconscious/context_retriever/SPECS.md#retrieve-context-within-a-token-budgetidf_paths_only) (Docstring Ablation of the Keyword Arm)
- [blind_grep](../../quest_ai_runner/intelligence/subconscious/context_retriever/SPECS.md#retrieve-context-within-a-token-budgetblind_grep) (Blind Text Search)
- [vector_bge_small](../../quest_ai_runner/intelligence/subconscious/context_retriever/SPECS.md#retrieve-context-within-a-token-budgetvector_bge_small) (Plain Cosine Semantic Baseline)
- [hybrid_union](../../quest_ai_runner/intelligence/subconscious/context_retriever/SPECS.md#retrieve-context-within-a-token-budgethybrid_union) (Keyword Plus Vector Fusion (Measured Live Class))
- [file](../../quest_ai_runner/intelligence/subconscious/context_retriever/SPECS.md#retrieve-context-within-a-token-budgetfile) (Card-File Keyword Store)
- [vector](../../quest_ai_runner/intelligence/subconscious/context_retriever/SPECS.md#retrieve-context-within-a-token-budgetvector) (Semantic Card Retrieval)
- [hybrid](../../quest_ai_runner/intelligence/subconscious/context_retriever/SPECS.md#retrieve-context-within-a-token-budgethybrid) (Parallel Keyword and Vector Fusion)
- [bm25](../../quest_ai_runner/intelligence/subconscious/context_retriever/SPECS.md#retrieve-context-within-a-token-budgetbm25) (Exact-Content BM25 Arm)
- [rep](../../quest_ai_runner/intelligence/subconscious/context_retriever/SPECS.md#retrieve-context-within-a-token-budgetrep) (Per-Agent Preference Wrapper)
- [composite](../../quest_ai_runner/intelligence/subconscious/context_retriever/SPECS.md#retrieve-context-within-a-token-budgetcomposite) (Ordered Assembler Composition)
- [seeded_keyword_store](../../quest_ai_runner/intelligence/subconscious/context_retriever/SPECS.md#retrieve-context-within-a-token-budgetseeded_keyword_store) (Seeded Keyword Card-Quality Arm)
- [seeded_keyword_open](../../quest_ai_runner/intelligence/subconscious/context_retriever/SPECS.md#retrieve-context-within-a-token-budgetseeded_keyword_open) (Open-Gate Ablation of the Card-Quality Arm)
- [live_updater_hybrid](../../quest_ai_runner/intelligence/subconscious/context_retriever/SPECS.md#retrieve-context-within-a-token-budgetlive_updater_hybrid) (Live Learner Plus Hybrid Store Arm)
- [idf_hint](../../quest_ai_runner/intelligence/subconscious/context_retriever/SPECS.md#retrieve-context-within-a-token-budgetidf_hint) (Offline Warm-Hint Builder)
- [cold_claude](../../quest_ai_runner/intelligence/subconscious/context_retriever/SPECS.md#retrieve-context-within-a-token-budgetcold_claude) (Agent Without Hint)
- [warm_claude](../../quest_ai_runner/intelligence/subconscious/context_retriever/SPECS.md#retrieve-context-within-a-token-budgetwarm_claude) (Agent with Hint)
- [hub_per_file_symbols](../../quest_ai_runner/intelligence/subconscious/context_retriever/SPECS.md#retrieve-context-within-a-token-budgethub_per_file_symbols) (The Hub's Per-File Card Arm)
- [hub_folder_cards](../../quest_ai_runner/intelligence/subconscious/context_retriever/SPECS.md#retrieve-context-within-a-token-budgethub_folder_cards) (One Card per Folder, from the Hub's Card Helpers)
- [hub_bm25_body](../../quest_ai_runner/intelligence/subconscious/context_retriever/SPECS.md#retrieve-context-within-a-token-budgethub_bm25_body) (BM25 over Unit Bodies (Hub))
- [hub_bm25_fielded](../../quest_ai_runner/intelligence/subconscious/context_retriever/SPECS.md#retrieve-context-within-a-token-budgethub_bm25_fielded) (Fielded BM25 over Title, Path and Body (Hub))
- [hub_bm25_whole_files](../../quest_ai_runner/intelligence/subconscious/context_retriever/SPECS.md#retrieve-context-within-a-token-budgethub_bm25_whole_files) (BM25 over Whole Files (Hub))
- [hub_dense_bge_small](../../quest_ai_runner/intelligence/subconscious/context_retriever/SPECS.md#retrieve-context-within-a-token-budgethub_dense_bge_small) (Dense Retrieval with the Local Bge-Small Embedder (Hub))
- [hub_lsi](../../quest_ai_runner/intelligence/subconscious/context_retriever/SPECS.md#retrieve-context-within-a-token-budgethub_lsi) (Latent Semantic Indexing (Hub))
- [hub_hybrid_rrf](../../quest_ai_runner/intelligence/subconscious/context_retriever/SPECS.md#retrieve-context-within-a-token-budgethub_hybrid_rrf) (BM25 and Dense Fused by Reciprocal Rank (Hub))
- [hub_feature_rerank](../../quest_ai_runner/intelligence/subconscious/context_retriever/SPECS.md#retrieve-context-within-a-token-budgethub_feature_rerank) (Hybrid Reranked by Weighted Features and Priors (Hub))
- [hub_feature_rerank_no_priors](../../quest_ai_runner/intelligence/subconscious/context_retriever/SPECS.md#retrieve-context-within-a-token-budgethub_feature_rerank_no_priors) (Feature Rerank Without Link and Co-Change Priors (Hub))
- [hub_abstaining_hybrid](../../quest_ai_runner/intelligence/subconscious/context_retriever/SPECS.md#retrieve-context-within-a-token-budgethub_abstaining_hybrid) (Hybrid That Returns Nothing When the Corpus Does Not Answer (Hub))
- [hub_learned_rerank](../../quest_ai_runner/intelligence/subconscious/context_retriever/SPECS.md#retrieve-context-within-a-token-budgethub_learned_rerank) (Hybrid Reranked by a Model Trained on Past Commits (Repository) or on Earlier...)
- [hub_abstaining_learned](../../quest_ai_runner/intelligence/subconscious/context_retriever/SPECS.md#retrieve-context-within-a-token-budgethub_abstaining_learned) (Learned Reranker That Returns Nothing When the Corpus Does Not Answer (Hub))

**Selected:** [blind_grep](../../quest_ai_runner/intelligence/subconscious/context_retriever/SPECS.md#retrieve-context-within-a-token-budgetblind_grep) (Blind Text Search)

**Interface name:** ContextSelecting;VectorStore

**Authoritative metric id:** [metric-select-context](../../quest_ai_runner/intelligence/subconscious/context_retriever/SPECS.md#metric-for-retrieve-context-within-a-token-budget)

**Adopts:** @hub/retrieve-context-within-a-token-budget

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Out of scope:** text` to fill one): Out of scope, Limitations, Knowledge, Tags, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Problem ids, Ideal ids, Specializes.

### surface-useful-information-unasked

<!-- esoi-base: name=9a9db73c metric_ids=9d05281a implementations=f42a48b8 selected=3b9c358f interface_name=bcabb341 adopts=8fbedac9 -->

> Chosen now: [Atomic File Prediction Store](../../quest_ai_runner/intelligence/subconscious/intuition/SPECS.md#surface-useful-information-unaskedfile) (it is the one selected).

**Name:** Surface useful information unasked

**Approach:**

**Purpose:**

**Description:**

**Measures of success:**

**Milestones:**

**Metric ids:**
- [metric-persist-predictions](../../quest_ai_runner/intelligence/higher_mind/objectives/SPECS.md#metric-for-surface-useful-information-unasked)

**Implementations:**
- [file](../../quest_ai_runner/intelligence/subconscious/intuition/SPECS.md#surface-useful-information-unaskedfile) (Atomic File Prediction Store)
- [memory_store](../../quest_ai_runner/intelligence/subconscious/SPECS.md#surface-useful-information-unaskedmemory_store) (In-Memory Reference Store)

**Selected:** [file](../../quest_ai_runner/intelligence/subconscious/intuition/SPECS.md#surface-useful-information-unaskedfile) (Atomic File Prediction Store)

**Interface name:** PredictionStore

**Adopts:** @hub/surface-useful-information-unasked

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Out of scope:** text` to fill one): Out of scope, Limitations, Knowledge, Tags, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Problem ids, Ideal ids, Authoritative metric id, Specializes.

### propose-cards-from-files

<!-- esoi-base: name=f7ab021f usage_notes=ba7fd0b4 metric_ids=6aa289ed implementations=34973afb selected=bf59d077 interface_name=e61486f9 authoritative_metric_id=8eb822ab adopts=5652bd15 -->

> Chosen now: [QAR Topic Bootstrap](../../quest_ai_runner/intelligence/subconscious/cards_from_files/SPECS.md#propose-cards-from-filesqar_topic_bootstrap) (it is the one selected). [Bootstrap Guards against Re-Import](../../quest_ai_runner/intelligence/subconscious/SPECS.md#propose-cards-from-filesbootstrap_guards) is a challenger at offline.

**Name:** Propose cards from files

**Approach:**

**Purpose:**

**Description:**

**Measures of success:**

**Milestones:**

**Usage notes:** Volume guard (index_llm_guard.py): a pass with over 3000 files to analyse or over 3000 stored cards skips every model stage, warns once and writes llm_stages_skipped.json; otherwise at most 300 new files and 100 stale cards go to the model per run, the rest carry over (QAR_INDEX_LLM_MAX_FILES, QAR_INDEX_LLM_MAX_CARDS, QAR_INDEX_MAX_NEW_FILES_PER_RUN, QAR_INDEX_MAX_STALE_CARDS_PER_RUN).

**Metric ids:**
- [metric-bound-card-growth](../../quest_ai_runner/intelligence/subconscious/SPECS.md#metric-for-propose-cards-from-files-bound-card-growth)
- [metric-choose-what-to-index](../../quest_ai_runner/intelligence/subconscious/SPECS.md#metric-for-propose-cards-from-files-choose-what-to-index)
- [metric-label-context-cards](../../quest_ai_runner/intelligence/subconscious/SPECS.md#metric-for-propose-cards-from-files-label-context-cards)

**Implementations:**
- [fast_model_labels](../../quest_ai_runner/intelligence/subconscious/cards_from_files/SPECS.md#propose-cards-from-filesfast_model_labels) (Fast-Tier Model Writes Metadata and Categories (Today))
- [qar_topic_bootstrap](../../quest_ai_runner/intelligence/subconscious/cards_from_files/SPECS.md#propose-cards-from-filesqar_topic_bootstrap) (QAR Topic Bootstrap)
- [no_cleanup](../../quest_ai_runner/intelligence/subconscious/SPECS.md#propose-cards-from-filesno_cleanup) (Copy Mode with No Guard)
- [bootstrap_guards](../../quest_ai_runner/intelligence/subconscious/SPECS.md#propose-cards-from-filesbootstrap_guards) (Bootstrap Guards against Re-Import)
- [risk_gate](../../quest_ai_runner/intelligence/subconscious/SPECS.md#propose-cards-from-filesrisk_gate) (Risk-Gated Folder Review)
- [review_only](../../quest_ai_runner/intelligence/subconscious/SPECS.md#propose-cards-from-filesreview_only) (Model-Judged Folder Review Before the Gate)
- [index_everything](../../quest_ai_runner/intelligence/subconscious/SPECS.md#propose-cards-from-filesindex_everything) (Index Everything (Broken Baseline))
- [path_rules](../../quest_ai_runner/intelligence/subconscious/SPECS.md#propose-cards-from-filespath_rules) (Path and Title Rules, No Model Call (Floor, Proposed))

**Selected:** [qar_topic_bootstrap](../../quest_ai_runner/intelligence/subconscious/cards_from_files/SPECS.md#propose-cards-from-filesqar_topic_bootstrap) (QAR Topic Bootstrap)

**Interface name:** CardBuilding;FolderGate

**Authoritative metric id:** [metric-bound-card-growth](../../quest_ai_runner/intelligence/subconscious/SPECS.md#metric-for-propose-cards-from-files-bound-card-growth)

**Adopts:** @hub/propose-cards-from-files

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Out of scope:** text` to fill one): Out of scope, Limitations, Knowledge, Tags, Parameters, Inputs, Outputs, Effects, Application question, Problem ids, Ideal ids, Specializes.

### offer-steps-that-similar-requests-needed

<!-- esoi-base: name=036a6589 milestones=0eedd966 metric_ids=300dbf3c implementations=b1aa4312 selected=b1aa4312 interface_name=d7707a07 authoritative_metric_id=300dbf3c adopts=67fd0c3e milestones_sentence=1714e324 -->

> Chosen now: [Quest Turn Reads Ahead](../../quest_ai_runner/intelligence/subconscious/neural_pathways/SPECS.md#offer-steps-that-similar-requests-neededquest_turn) (it is the one selected and the metric determines it best, 6 of 6 cases).

**Name:** Offer steps that similar requests needed

**Approach:**

**Purpose:**

**Description:**

**Measures of success:**

**Milestones:**
- reads-ahead-never-write [metric=metric-quest-reads-ready@tier-2]
  - **Sentence:** On scripted turns the reads a person's similar requests needed are done before the first plan, and no step that changes the account runs ahead.
- planner-calls-fall [metric=metric-quest-reads-ready@tier-3]
  - **Sentence:** On a real schedule turn against a dev account, the planner makes fewer calls with a learned pathway than without one.

**Metric ids:**
- [metric-quest-reads-ready](../../quest_ai_runner/intelligence/subconscious/neural_pathways/SPECS.md#metric-for-offer-steps-that-similar-requests-needed)

**Implementations:**
- [quest_turn](../../quest_ai_runner/intelligence/subconscious/neural_pathways/SPECS.md#offer-steps-that-similar-requests-neededquest_turn) (Quest Turn Reads Ahead)

**Selected:** [quest_turn](../../quest_ai_runner/intelligence/subconscious/neural_pathways/SPECS.md#offer-steps-that-similar-requests-neededquest_turn) (Quest Turn Reads Ahead)

**Interface name:** Pathing

**Authoritative metric id:** [metric-quest-reads-ready](../../quest_ai_runner/intelligence/subconscious/neural_pathways/SPECS.md#metric-for-offer-steps-that-similar-requests-needed)

**Adopts:** @hub/offer-steps-that-similar-requests-needed

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Out of scope:** text` to fill one): Out of scope, Limitations, Knowledge, Tags, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Problem ids, Ideal ids, Specializes.

### build-a-world-for-a-request-to-act-on

<!-- esoi-base: adopts=96fdda5f -->

> No implementation is selected yet.

**Name:**

**Approach:**

**Purpose:**

**Description:**

**Measures of success:**

**Milestones:**

**Adopts:** @hub/build-a-world-for-a-request-to-act-on

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Out of scope:** text` to fill one): Out of scope, Limitations, Knowledge, Tags, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Problem ids, Ideal ids, Metric ids, Implementations, Selected, Interface name, Authoritative metric id, Specializes.

### choose-a-model-for-each-tier

<!-- esoi-base: name=2f8e88eb metric_ids=b632b5ac implementations=383092b0 selected=03ea82cc interface_name=7da016d5 adopts=d08056db -->

> Chosen now: [Live Tier Registry](../../quest_ai_runner/world/model_plumbing/model_tier_chooser/SPECS.md#choose-a-model-for-each-tiermodel_registry) (it is the one selected). The metric's leader is [Live Selection Evaluation Arm](../../evaluation/components/choose_a_model_tier/impls/SPECS.md#choose-a-model-for-each-tierqar_selection).

**Name:** Choose a model for each tier

**Approach:**

**Purpose:**

**Description:**

**Measures of success:**

**Milestones:**

**Metric ids:**
- [metric-choose-a-model-tier](../../quest_ai_runner/world/model_plumbing/SPECS.md#metric-for-choose-a-model-for-each-tier)

**Implementations:**
- [qar_selection](../../evaluation/components/choose_a_model_tier/impls/SPECS.md#choose-a-model-for-each-tierqar_selection) (Live Selection Evaluation Arm)
- [deep_model_selection](../../quest_ai_runner/world/model_plumbing/model_tier_chooser/SPECS.md#choose-a-model-for-each-tierdeep_model_selection) (Hub Tier Rule for a Deep Run)
- [model_registry](../../quest_ai_runner/world/model_plumbing/model_tier_chooser/SPECS.md#choose-a-model-for-each-tiermodel_registry) (Live Tier Registry)
- [usage_limit](../../quest_ai_runner/world/model_plumbing/model_tier_chooser/SPECS.md#choose-a-model-for-each-tierusage_limit) (Subscription Allowance Limit Detector)
- [call_roles](../../quest_ai_runner/world/model_plumbing/model_tier_chooser/SPECS.md#choose-a-model-for-each-tiercall_roles) (Call Roles over the Hub's Tier Table)

**Selected:** [model_registry](../../quest_ai_runner/world/model_plumbing/model_tier_chooser/SPECS.md#choose-a-model-for-each-tiermodel_registry) (Live Tier Registry)

**Interface name:** RegistryTierSelection

**Adopts:** @hub/choose-a-model-for-each-tier

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Out of scope:** text` to fill one): Out of scope, Limitations, Knowledge, Tags, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Problem ids, Ideal ids, Authoritative metric id, Specializes.

### call-a-vendors-model

<!-- esoi-base: name=753878f9 usage_notes=e4432ad5 metric_ids=8ee2aef7 implementations=75546843 selected=775e17be interface_name=73b29271 authoritative_metric_id=8ee2aef7 adopts=245e605b -->

> Chosen now: [Prefix-Routing Multi-Provider](../../quest_ai_runner/world/model_plumbing/vendor_model_caller/SPECS.md#call-a-vendors-modelmulti_provider) (it is the one selected and the metric determines it best, 56 of 56 cases).

**Name:** Call a vendor's model

**Approach:**

**Purpose:**

**Description:**

**Measures of success:**

**Milestones:**

**Usage notes:** Call budget (spend/llm_budget.py): QAR_MAX_LLM_CALLS_PER_JOB (200) and QAR_MAX_LLM_CALLS_PER_HOUR (600) are applied by the hub call guard (hubofhubs.api.CallGuard), built from QAR_* variables in spend/llm_budget.py.

**Metric ids:**
- [metric-call-a-model](../SPECS.md#metric-for-call-a-vendors-model)

**Implementations:**
- [single_provider](../../evaluation/components/model_providers/impls/SPECS.md#call-a-vendors-modelsingle_provider) (Single Flat Provider Floor)
- [multi_provider](../../quest_ai_runner/world/model_plumbing/vendor_model_caller/SPECS.md#call-a-vendors-modelmulti_provider) (Prefix-Routing Multi-Provider)
- [claude_cli](../../quest_ai_runner/world/model_plumbing/vendor_model_caller/SPECS.md#call-a-vendors-modelclaude_cli) (Keyless Command-Line Provider)

**Selected:** [multi_provider](../../quest_ai_runner/world/model_plumbing/vendor_model_caller/SPECS.md#call-a-vendors-modelmulti_provider) (Prefix-Routing Multi-Provider)

**Interface name:** RoutedModelCalling

**Authoritative metric id:** [metric-call-a-model](../SPECS.md#metric-for-call-a-vendors-model)

**Adopts:** @hub/call-a-vendors-model

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Out of scope:** text` to fill one): Out of scope, Limitations, Knowledge, Tags, Parameters, Inputs, Outputs, Effects, Application question, Problem ids, Ideal ids, Specializes.

### search-the-web

<!-- esoi-base: name=0d3d9dd6 tags=98f47878 metric_ids=1b356574 implementations=890a1609 selected=5d724362 interface_name=7b5a6a6c authoritative_metric_id=1b356574 adopts=4d6cb0d9 -->

> Chosen now: [Gemini Grounded Search Backend](../../quest_ai_runner/world/science/SPECS.md#search-the-webgemini) (it is the one selected).

**Name:** Search the web

**Approach:**

**Purpose:**

**Description:**

**Measures of success:**

**Milestones:**

**Tags:** [{"tag": "private-data", "risk_ids": []}]

**Metric ids:**
- [metric-search-the-web](../../quest_ai_runner/world/science/SPECS.md#metric-for-search-the-web)

**Implementations:**
- [provider_web_search](../../quest_ai_runner/world/science/SPECS.md#search-the-webprovider_web_search) (Model-Native Search)
- [serper](../../quest_ai_runner/world/science/SPECS.md#search-the-webserper) (Pluggable Search Backends with Fallback)
- [brave](../../quest_ai_runner/world/science/SPECS.md#search-the-webbrave) (Brave Search Backend)
- [gemini](../../quest_ai_runner/world/science/SPECS.md#search-the-webgemini) (Gemini Grounded Search Backend)
- [provider](../../quest_ai_runner/world/science/SPECS.md#search-the-webprovider) (Provider-Native Search Backend)
- [searxng](../../quest_ai_runner/world/science/SPECS.md#search-the-websearxng) (SearXNG Search Backend)
- [tavily](../../quest_ai_runner/world/science/SPECS.md#search-the-webtavily) (Tavily Search Backend)
- [claude_login](../../quest_ai_runner/world/tools/web_search/SPECS.md#search-the-webclaude_login) (Claude Code Login Search)

**Selected:** [gemini](../../quest_ai_runner/world/science/SPECS.md#search-the-webgemini) (Gemini Grounded Search Backend)

**Interface name:** WebSearching;WebResearch;SearchBackend

**Authoritative metric id:** [metric-search-the-web](../../quest_ai_runner/world/science/SPECS.md#metric-for-search-the-web)

**Adopts:** @hub/search-the-web

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Out of scope:** text` to fill one): Out of scope, Limitations, Knowledge, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Problem ids, Ideal ids, Specializes.

### delegate-work-to-agent-sessions

<!-- esoi-base: name=8b8aaa0a tags=3619981d metric_ids=97dc23d4 implementations=44f1a4cf selected=f77b7310 interface_name=fc11a6ef authoritative_metric_id=5686cf23 adopts=400bfc69 -->

> Chosen now: [Subprocess Goal Runner](../../quest_ai_runner/world/tools/SPECS.md#delegate-work-to-agent-sessionssubprocess) (it is the one selected). [Agent-Protocol Runner Scenarios](../../evaluation/components/deep_runner/impls/SPECS.md#delegate-work-to-agent-sessionsacp_runner) is a challenger at offline.

**Name:** Delegate work to agent sessions

**Approach:**

**Purpose:**

**Description:**

**Measures of success:**

**Milestones:**

**Tags:** [{"tag": "unattended", "risk_ids": []}]

**Metric ids:**
- [metric-run-deep-work](../../quest_ai_runner/body/SPECS.md#metric-for-delegate-work-to-agent-sessions-run-deep-work)
- [metric-goal-met-by-evidence-and-coverage](../../quest_ai_runner/body/SPECS.md#metric-for-delegate-work-to-agent-sessions-goal-met-by-evidence-and-coverage)
- [metric-harness-context-subagents-recursion-ranked](../../quest_ai_runner/body/SPECS.md#metric-for-delegate-work-to-agent-sessions-harness-context-subagents-recursion-ranked)

**Implementations:**
- [goal_contract](../../evaluation/components/deep_run/impls/SPECS.md#delegate-work-to-agent-sessionsgoal_contract) (Goal Contract Rules Check)
- [subprocess_runner](../../evaluation/components/deep_runner/impls/SPECS.md#delegate-work-to-agent-sessionssubprocess_runner) (Subprocess Runner Scenarios)
- [acp_runner](../../evaluation/components/deep_runner/impls/SPECS.md#delegate-work-to-agent-sessionsacp_runner) (Agent-Protocol Runner Scenarios)
- [fast_edit](../../quest_ai_runner/world/tools/SPECS.md#delegate-work-to-agent-sessionsfast_edit) (One-Call Fast File Editor)
- [mcp_write](../../quest_ai_runner/world/tools/SPECS.md#delegate-work-to-agent-sessionsmcp_write) (One-Call MCP Operation Runner)
- [lean_guarded](../../quest_ai_runner/world/tools/SPECS.md#delegate-work-to-agent-sessionslean_guarded) (Lean Guarded Launch of the Deep Worker)
- [subprocess](../../quest_ai_runner/world/tools/SPECS.md#delegate-work-to-agent-sessionssubprocess) (Subprocess Goal Runner)
- [acp](../../quest_ai_runner/world/tools/delegated_agent_sessions/SPECS.md#delegate-work-to-agent-sessionsacp) (Agent-Protocol Deep Runner)
- [stream_json](../../quest_ai_runner/world/tools/delegated_agent_sessions/SPECS.md#delegate-work-to-agent-sessionsstream_json) (Persistent Stream-Json Runner)
- [hub_loop](../../quest_ai_runner/world/tools/delegated_agent_sessions/SPECS.md#delegate-work-to-agent-sessionshub_loop) (Hub's Own Tool Loop)
- [native_loop](../../quest_ai_runner/world/tools/delegated_agent_sessions/SPECS.md#delegate-work-to-agent-sessionsnative_loop) (Hub's Frame on the Model's Own Tool Loop)
- [solution_agents_loop](../../quest_ai_runner/world/tools/delegated_agent_sessions/SPECS.md#delegate-work-to-agent-sessionssolution_agents_loop) (Hub's Framed Session with Sub-Agents of the Task's Quest Solutions)

**Selected:** [subprocess](../../quest_ai_runner/world/tools/SPECS.md#delegate-work-to-agent-sessionssubprocess) (Subprocess Goal Runner)

**Interface name:** DeepSessions;GoalIteration;MetricLedger;MetricMeter;SliceSource;StagedPlanRunner

**Authoritative metric id:** [metric-run-deep-work](../../quest_ai_runner/body/SPECS.md#metric-for-delegate-work-to-agent-sessions-run-deep-work)

**Adopts:** @hub/delegate-work-to-agent-sessions

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Out of scope:** text` to fill one): Out of scope, Limitations, Knowledge, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Problem ids, Ideal ids, Specializes.

### edit-files-as-asked

<!-- esoi-base: name=23eec762 tags=1b390617 metric_ids=00d3d531 implementations=0c722edd selected=3d7db37d interface_name=69fe871a adopts=95fd1ba6 -->

> Chosen now: [Contained Backed-Up Writer](../../quest_ai_runner/world/tools/file_editing/SPECS.md#edit-files-as-askedfiles) (it is the one selected). [Scratch-Tree Boundary Check](../../evaluation/components/write_files/impls/SPECS.md#edit-files-as-askedbounded_writer) is a challenger at offline.

**Name:** Edit files as asked

**Approach:**

**Purpose:**

**Description:**

**Measures of success:**

**Milestones:**

**Tags:** [{"tag": "irreversible", "risk_ids": []}]

**Metric ids:**
- [metric-write-files](../../quest_ai_runner/body/SPECS.md#metric-for-edit-files-as-asked)

**Implementations:**
- [bounded_writer](../../evaluation/components/write_files/impls/SPECS.md#edit-files-as-askedbounded_writer) (Scratch-Tree Boundary Check)
- [files](../../quest_ai_runner/world/tools/file_editing/SPECS.md#edit-files-as-askedfiles) (Contained Backed-Up Writer)

**Selected:** [files](../../quest_ai_runner/world/tools/file_editing/SPECS.md#edit-files-as-askedfiles) (Contained Backed-Up Writer)

**Interface name:** FileWriting

**Adopts:** @hub/edit-files-as-asked

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Out of scope:** text` to fill one): Out of scope, Limitations, Knowledge, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Problem ids, Ideal ids, Authoritative metric id, Specializes.

### detect-a-stalled-run

<!-- esoi-base: name=7f6b4b91 approach=298560b5 purpose=09d3a964 description=0fd149ab out_of_scope=08a4c13f measures_of_success=35e97b96 milestones=99f81ddd knowledge=fd480f9e parameters=96093fff inputs=9b2e4faa outputs=ba264efe effects=3d4bc140 usage_notes=e0c20d60 application_question=8d74c1d5 problem_ids=2f53e786 ideal_ids=593d2407 metric_ids=d0f40b3f implementations=fd988ad9 selected=4b156c28 interface_name=1ae859f2 authoritative_metric_id=d0f40b3f specializes=400bfc69 milestones_sentence=1f01b504 -->

> Chosen now: [Live Model Reviewer Arm](../../quest_ai_runner/world/tools/SPECS.md#detect-a-stalled-runlive_reviewer) (it is the one selected). [Keyword and Threshold Rule Floor](../../quest_ai_runner/world/tools/SPECS.md#detect-a-stalled-runrule_floor) is a challenger at live.

**Name:** Detect a stalled run

**Approach:** Reads a run's live activity log and decides whether it should keep running or stop.

**Purpose:** Tells a stuck run from a slow one by reading its live activity, so stuck work stops and slow work finishes.

**Description:** A run is stopped only when it is truly stuck.

**Out of scope:** Stopping a run because it has taken a long time, and judging whether a run achieved its goal.

**Measures of success:** Verdicts match hand-labelled logs, with no false stops and few missed stops, and the unreadable-verdict case degrades to keep running.

**Milestones:**
- stop-continue-verdicts [metric=metric-detect-a-stalled-run@tier-4]
  - **Sentence:** Stop-or-continue verdicts match hand-labelled live logs with zero false stops at each re-score.

**Knowledge:** A wrong stop loses work that was about to land, so the reviewer fails open: any problem reaching or reading it means keep running. A quiet parent log while a subagent works is real work. Builds, tests and downloads look idle but are alive. A rule floor written with the cases in view is an optimistic ceiling for a rule, not a blind result.

**Parameters:** review_interval (review interval), review_model (review model), call_timeout (call timeout), prompt_template (the prompt template with elapsed time, idle time and log tail)

**Inputs:** run_signals (elapsed run time, time since the log last changed, and a tail of the session activity)

**Outputs:** verdict (a verdict of stop or keep running with a one-sentence reason), usage_limit_signal (a usage-limit signal when relevant)

**Effects:** review_call (one small model call per review for a model-based reviewer), worker_stop (the verdict triggers a stop of the worker)

**Usage notes:** Review periodically, skip the model when a subagent is plainly working, and treat an unreadable verdict as keep running. Re-score with held-out logs whenever the prompt changes.

**Application question:** How often should a long-running job be checked for being stuck?

**Problem ids:**
- [prob-progress-unreadable](../../quest_ai_runner/intelligence/mind/SPECS.md#prob-progress-unreadable) (Unreadable Work)

**Ideal ids:**
- [ideal-legible-progress](../../quest_ai_runner/intelligence/mind/SPECS.md#ideal-legible-progress) (Legible Work)

**Metric ids:**
- [metric-detect-a-stalled-run](../../quest_ai_runner/intelligence/critical_thinking/SPECS.md#metric-for-detect-a-stalled-run)

**Implementations:**
- [goal_runner](../../quest_ai_runner/world/tools/SPECS.md#detect-a-stalled-rungoal_runner) (Production Liveness Review in the Goal Runner)
- [live_reviewer](../../quest_ai_runner/world/tools/SPECS.md#detect-a-stalled-runlive_reviewer) (Live Model Reviewer Arm)
- [rule_floor](../../quest_ai_runner/world/tools/SPECS.md#detect-a-stalled-runrule_floor) (Keyword and Threshold Rule Floor)

**Selected:** [live_reviewer](../../quest_ai_runner/world/tools/SPECS.md#detect-a-stalled-runlive_reviewer) (Live Model Reviewer Arm)

**Interface name:** StallDetecting

**Authoritative metric id:** [metric-detect-a-stalled-run](../../quest_ai_runner/intelligence/critical_thinking/SPECS.md#metric-for-detect-a-stalled-run)

**Specializes:** @hub/delegate-work-to-agent-sessions

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Limitations:** text` to fill one): Limitations, Tags, Adopts.
