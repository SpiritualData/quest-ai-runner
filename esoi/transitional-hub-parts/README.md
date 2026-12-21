# Transitional Hub Parts

**Vision statement:** Quest AI Runner's copies of hub intelligence stand here until the hub's own parts take their place.

Breadcrumb: [Top](../README.md) > Transitional Hub Parts

This sub-intent is an implementation of the solution `fit-the-hub-to-quest` of its parent intent [`quest-ai-runner`](../README.md).

## Diagram

Each arrow points to a solution that uses the outputs of the one it comes from, and its label names those outputs.

```mermaid
flowchart LR
    s0["Store and find cards<br/>(store-and-find-cards)"]
    s1["Take in requests from anywhere<br/>(take-in-the-world)"]
    s2["Describe an attachment<br/>(describe-an-attachment)"]
    s3["Translate success into metrics<br/>(translate-success-into-metrics)"]
    s4["Check goal completion<br/>(check-goal-completion)"]
    s5["Plan a request into pieces<br/>(plan-a-request-into-pieces)"]
    s6["Signal risks before risky steps<br/>(signal-risks-before-risky-steps)"]
    s7["Propose cards from files<br/>(propose-cards-from-files)"]
    s8["Choose a model for each tier<br/>(choose-a-model-for-each-tier)"]
    s9["Call a vendor's model<br/>(call-a-vendors-model)"]
    s4 --> s6
    s5 --> s1
    s7 --> s0
    s8 --> s6
    s9 --> s2
    s9 --> s3
    s9 --> s5
    s9 --> s6
```

## Code view

Each solution as a function call: inputs by position, parameters by name, outputs on the left.

```python
search_hits, counts, deleted_count = index_by_meaning(search_input, upsert_input, collection_prefix=collection_prefix, storage=storage, embedder=embedder, per_call=per_call)
spec_selection = spec_selection(request_text, index, model_provider, vector_search, k_lexical=k_lexical, k_vector=k_vector, batch_size=batch_size, max_workers=max_workers, expand=expand, model=model)
assembled_context = search_cards_and_specs(task, stores, spec_index, candidate_pool=candidate_pool, fusion_weights=fusion_weights, gate_thresholds=gate_thresholds, record_kind_ranking=record_kind_ranking, tags=tags, char_budget=char_budget, deadline=deadline)
stored_listing, queued_writes = cache_cards(listing, failed_writes, cache_folder=cache_folder, no_tuning=no_tuning)
recent_records = recall_recent_context(record_input, load_input, file_store=file_store, scope_keys=scope_keys)
store_and_find_cards()
routed_turn = take_in_the_world(incoming_item)
drain_result, peek_result = receive_input_mid_run(push_input, drain_peek_input, no_tuning=no_tuning, storage_settings=storage_settings)
prepared_attachments = describe_an_attachment(attached_files, model_tier=model_tier, module_cap=module_cap)
prioritize_what_competes_for_attention()
run_an_ai_session_in_a_terminal()
apply_changes_to_esoi_specifications()
translate_success_into_metrics()
check_goal_completion()
judge_response_quality()
check_a_decision_with_independent_views()
remember_across_requests()
guide_toward_longer_term_outcomes()
reply = guide_toward_the_long_term_goal(quest_context, conversation, message, directive_text=directive_text, word_limit=word_limit, model_tier=model_tier)
merge_context_into_one_view()
plan_a_request_into_pieces()
run_result = replay_known_operations(user_request, tool_registry, recipe_store=recipe_store, min_match_score=min_match_score, scope_tags=scope_tags, planner_model_tier=planner_model_tier)
route_a_request()
resolve_a_reference()
signal_risks_before_risky_steps()
due_triggers = start_standing_work_when_due()
retrieve_context_within_a_token_budget()
surface_useful_information_unasked()
propose_cards_from_files()
offer_steps_that_similar_requests_needed()
build_a_world_for_a_request_to_act_on()
choose_a_model_for_each_tier()
call_a_vendors_model()
search_the_web()
delegate_work_to_agent_sessions()
edit_files_as_asked()
verdict, usage_limit_signal = detect_a_stalled_run(run_signals, review_interval=review_interval, review_model=review_model, call_timeout=call_timeout, prompt_template=prompt_template)
```

## Problems and ideals

**Problems**

- **[Unreliable Help With The App](SPECS.md#prob-app-help-unreliable):** Questions about how to use Quest, or what its AI can do for the person, are answered from guesses instead of the product's documentation and actual reach: the AI describes a capability it does not have, or says it cannot do something it can.
- **[Lost Or Unreported Tasks](SPECS.md#qp1):** Quest tasks attached to goals can be lost, run twice, or end without an outcome the person sees.
- **[General Question Answered As A Records Question](SPECS.md#prob-general-question-answered-as-records-question):** A person asks a general question (how to practice, learn or improve something) inside a quest, and the answer is a decline ("your records do not cover this") or a thin line, or reads the question in an everyday sense instead of the quest's own subject.

## Solutions

### [Index by meaning](SPECS.md#index-by-meaning) (`index-by-meaning`)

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

### [Select specifications for a request](SPECS.md#spec-selection) (`spec-selection`)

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

### [Search cards and specifications together](SPECS.md#search-cards-and-specs) (`search-cards-and-specs`)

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

### [Cache cards](SPECS.md#cache-cards) (`cache-cards`)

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

### [Recall recent context](SPECS.md#recall-recent-context) (`recall-recent-context`)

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

### [Store and find cards](SPECS.md#store-and-find-cards) (`store-and-find-cards`)

- **Uses:** [Propose cards from files](SPECS.md#propose-cards-from-files)
- **Used by:** [State an account as it is now](../quest-holdings-declaration/SPECS.md#quest-account-truth), [Fit the hub to Quest](../../quest_ai_runner/README.md), [Prepare information for the Mind](../../quest_ai_runner/intelligence/SPECS.md#prepare-information-for-the-mind), [Work from the person's quests](../../quest_ai_runner/intelligence/SPECS.md#quest-intents)
- **Entry call:** `quest_ai_runner.run("store-and-find-cards", 'rust release')`
- **Selected implementation:** **[Quest Backend Card API from the Environment](../../quest_ai_runner/body/internal_context/card_store/SPECS.md#store-and-find-cardsquest-api-cards):** Keeps hub cards in the Quest backend card API named by QUEST_BASE_URL and QUEST_API_KEY, so a consumer with a Quest account passes no repository.
- **Metric:** **[Measure implementations on real cases](../../quest_ai_runner/intelligence/subconscious/SPECS.md#metric-for-store-and-find-cards-detect-stale-cards):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.5), (labelled-answer-check, 0.5)]
  - **Measured by:**
    - **[measurement-harness](../../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)**
    - **[labelled-answer-check](../../quest_ai_runner/self/measuring_methods/SPECS.md#labelled-answer-check)**
- **Metric:** **[Measure implementations on real cases](../../quest_ai_runner/intelligence/subconscious/SPECS.md#metric-for-store-and-find-cards-repair-a-card-store):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]
  - **Measured by:**
    - **[measurement-harness](../../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)**
    - **[scripted-check](../../quest_ai_runner/self/measuring_methods/SPECS.md#scripted-check)**

#### Top implementations of Store and find cards

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Content-Hash Fingerprint Check (`store_sha256`) | 83% (5 of 6 cases) | free |  |
| 2 | Timestamp-and-Size Baseline (`mtime_size`) | 67% (4 of 6 cases) | free |  |

The one in use is chosen at the deciding stage of the cascade (see the leaderboard), which can differ from the latest run ranked here.

**How it is scored:** **[Measure implementations on real cases](../../quest_ai_runner/intelligence/subconscious/SPECS.md#metric-for-store-and-find-cards-detect-stale-cards)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### [Take in requests from anywhere](SPECS.md#take-in-the-world) (`take-in-the-world`)

**Purpose:** Let a person or a program reach the runner from wherever they work and be understood the same way.

**Approach:** Accept each request through its own channel, describe what came with it, and route it to the handling it needs.

**Application question:** What do you want to ask or hand over, in a message, command or attachment?

**Out of scope:** Turning a request into an answer or a run (the Mind does that), classifying it as a message route (the Planner does that) and reading its attachments (describe-an-attachment does that).

- **Problems:**
  - **[Different Answers On Different Surfaces](../../quest_ai_runner/SPECS.md#qp4):** The same request can get a different answer depending on the Quest surface it came from.
- **Ideals:**
  - **[Same Assistant Everywhere](../../quest_ai_runner/SPECS.md#qi4):** A person gets the same assistant, with the same answer to the same request, on every Quest surface.
- **Uses:** [Plan a request into pieces](SPECS.md#plan-a-request-into-pieces), [Declare and read request sources](../../quest_ai_runner/body/SPECS.md#declare-and-read-request-sources), [Give each request the person's own Quest context](../../quest_ai_runner/body/SPECS.md#quest-context), [Verify system integrity](../../quest_ai_runner/self/SPECS.md#verify-system-integrity)
- **Used by:** [Fit the hub to Quest](../../quest_ai_runner/README.md)
- **Entry call:** `quest_ai_runner.run("take-in-the-world", 'Save a note that the launch moves to Friday.')`
- **Selected implementation:** **[Channels, Terminal and Package as Ways In](../../quest_ai_runner/consciousness/request_intake/SPECS.md#take-in-the-worldways_in):** Each way in is its own measured solution, and every one hands its request to the same router. The package's front door is taught by its documents (explain-qar), shown by its examples (learn-by-example) and set up through one layered configuration (configure-a-lane).
- **Metric:** **[Measure implementations on real cases](../../quest_ai_runner/SPECS.md#metric-for-take-in-requests-from-anywhere):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 1)]
  - **Measured by:**
    - **[measurement-harness](../../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)**
- **Metric:** **[Measure implementations on real cases](../../quest_ai_runner/consciousness/request_intake/SPECS.md#metric-for-take-in-requests-from-anywhere-expose-the-public-api):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]
  - **Measured by:**
    - **[measurement-harness](../../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)**
    - **[scripted-check](../../quest_ai_runner/self/measuring_methods/SPECS.md#scripted-check)**
- **Metric:** **[Measure implementations on real cases](../../quest_ai_runner/consciousness/request_intake/SPECS.md#metric-for-take-in-requests-from-anywhere-learn-by-example):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]
  - **Measured by:**
    - **[measurement-harness](../../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)**
    - **[scripted-check](../../quest_ai_runner/self/measuring_methods/SPECS.md#scripted-check)**
- **Metric:** **[Measure implementations on real cases](../../quest_ai_runner/consciousness/request_intake/SPECS.md#metric-for-take-in-requests-from-anywhere-operate-from-a-terminal):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]
  - **Measured by:**
    - **[measurement-harness](../../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)**
    - **[scripted-check](../../quest_ai_runner/self/measuring_methods/SPECS.md#scripted-check)**
- **Metric:** **[Measure implementations on real cases](../../quest_ai_runner/consciousness/request_intake/SPECS.md#metric-for-take-in-requests-from-anywhere-explain-qar):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]
  - **Measured by:**
    - **[measurement-harness](../../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)**
    - **[scripted-check](../../quest_ai_runner/self/measuring_methods/SPECS.md#scripted-check)**

### [Receive input mid run](SPECS.md#receive-input-mid-run) (`receive-input-mid-run`)

**Purpose:** Lets a person change direction, pause or stop an assistant while it works, and be heard at its next decision.

**Approach:** Holds each message a person sends during a run and delivers it once to the next decision of that same run.

**Application question:** What do you want to change, pause or stop while your assistant is working?

**Out of scope:** Ordering messages across different conversations, and choosing how a run responds to what it is told.

- **Problems:**
  - **[Lost Or Unreported Tasks](SPECS.md#qp1):** Quest tasks attached to goals can be lost, run twice, or end without an outcome the person sees.
- **Ideals:**
  - **[Dependable Delivery](../../quest_ai_runner/consciousness/request_intake/SPECS.md#ideal-dependable-delivery):** What is handed to the system arrives once, in order, and is accounted for.
- **Used by:** [Fit the hub to Quest](../../quest_ai_runner/README.md)
- **Entry call:** `quest_ai_runner.run("receive-input-mid-run", 'conversation-1')`
- **Selected implementation:** **[In-Memory Thread-Safe Inbox](../../quest_ai_runner/consciousness/request_intake/SPECS.md#receive-input-mid-runin_memory):** Holds a dictionary of per-conversation lists behind a lock inside the library's inbox module, satisfying the port with push, drain and peek. The orchestrator drains it between planner steps. Measured by plugging it into the live orchestrator and running synthetic cases where messages are pushed before or during a run, plus direct port-contract operations, with no model calls.
- **Metric:** **[Measure implementations on real cases](../../quest_ai_runner/consciousness/request_intake/SPECS.md#metric-for-receive-input-mid-run):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.3333), (scripted-check, 0.3333), (resource-metering, 0.3333)]
  - **Measured by:**
    - **[measurement-harness](../../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)**
    - **[scripted-check](../../quest_ai_runner/self/measuring_methods/SPECS.md#scripted-check)**
    - **[resource-metering](../../quest_ai_runner/self/measuring_methods/SPECS.md#resource-metering)**

#### Top implementations of Receive input mid run

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | In-Memory Thread-Safe Inbox (`in_memory`) | 100% (13 of 13 cases) | free | selected |

**How it is scored:** **[Measure implementations on real cases](../../quest_ai_runner/consciousness/request_intake/SPECS.md#metric-for-receive-input-mid-run)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### [Describe an attachment](SPECS.md#describe-an-attachment) (`describe-an-attachment`)

**Purpose:** Gives a person the text a vision model writes for an image a person attached at a cost and delay that its metric accepts.

**Approach:** A prompt declared as a prompt spec makes one model call to describe an attached image so a reply can be grounded in it.

**Application question:** What images have you attached, and how much cost or waiting will you accept to have them described?

**Out of scope:** Choosing the model tier (choose-a-model-for-each-tier does that), receiving the attachment (take-in-the-world does that) and the surrounding turn or run.

- **Problems:**
  - **[Help That Does Not Know The Person](../../quest_ai_runner/body/SPECS.md#qp2):** A general assistant answers from general knowledge. It does not know the person's quests, notes, decisions, past conversations, team or preferences, so its help is plausible but not theirs, and it can state things about their account that are not true.
- **Ideals:**
  - **[Personally Grounded Help](../../quest_ai_runner/body/SPECS.md#qi2):** Every answer and action rests on the person's own goals, material and preferences, and never on another person's.
- **Uses:** [Call a vendor's model](SPECS.md#call-a-vendors-model)
- **Used by:** [Fit the hub to Quest](../../quest_ai_runner/README.md)
- **Entry call:** `quest_ai_runner.run("describe-an-attachment", ...)`
- **Selected implementation:** **[One Vision-Model Call per Image (Today)](../../quest_ai_runner/consciousness/request_intake/SPECS.md#describe-an-attachmentvision_description):** Each attached image is sent to the configured vision model with a describe prompt and the text is added to the grounding.
- **Metric:** **[Measure implementations on real cases](../../quest_ai_runner/consciousness/request_intake/SPECS.md#metric-for-describe-an-attachment):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.3333), (when-metrics-are-run, 0.3333), (resource-metering, 0.3333)]
  - **Measured by:**
    - **[measurement-harness](../../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)**
    - **[when-metrics-are-run](../../quest_ai_runner/self/measuring_methods/SPECS.md#when-metrics-are-run)**
    - **[resource-metering](../../quest_ai_runner/self/measuring_methods/SPECS.md#resource-metering)**

#### Top implementations of Describe an attachment

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | No Description, the Image Is Named Only (Proposed) (`skip_images`) | score 0.40 (2 of 10 cases) | $0.0010 |  |
| 2 | One Vision-Model Call per Image (Today) (`vision_description`) | score 0.33 (1 of 10 cases) | $0.0020 | selected |

The one in use is chosen at the deciding stage of the cascade (see the leaderboard), which can differ from the latest run ranked here.

**How it is scored:** **[Measure implementations on real cases](../../quest_ai_runner/consciousness/request_intake/SPECS.md#metric-for-describe-an-attachment)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### [Prioritize what competes for attention](SPECS.md#prioritize-what-competes-for-attention) (`prioritize-what-competes-for-attention`)

- **Used by:** [Fit the hub to Quest](../../quest_ai_runner/README.md), [Work from the person's quests](../../quest_ai_runner/intelligence/SPECS.md#quest-intents)
- **Entry call:** No entry declared
- **Selected implementation:** **[Quest Ordering](../../quest_ai_runner/consciousness/prioritization/SPECS.md#prioritize-what-competes-for-attentionquest_ordering):** Composes the hub's stated_fields arm (called through hubofhubs.api) and overrides only Quest's own rules. Everything generic is the hub's: what the person stated, a blocked item after the unblocked, the deadline, the age of an ask, people waiting, what answering an ask or reaching a milestone frees, effort, met milestones and the batch limit. What Quest adds, handed to the hub in the fields it reads: a person's rank map with the creator's legacy rank counting only for the creator, open asks before goals before ideas for the work to start, the shorter goal horizon before the deadline, completed goals after open ones, a goal the AI rep handles after the person's own, undated asks put to the person newest first, a metric measured longest ago first. It orders the three subjects of the hub (work, asks, goals) and three goal levels: solution milestones, a quest's period goals and the day's goals, which are tasks. Scheduling a day has no rule or case in Quest yet and is not ordered here. One to one: a period goal is the milestone of the solution it is for, linked by Quest's spec_solution_id (a goal's spec_metric_id and metric_target_value are optional), and is ordered as that milestone, with no ranking of its own.
- **Metric:** **[Measure implementations on real cases](../../quest_ai_runner/consciousness/SPECS.md#metric-for-prioritize-what-competes-for-attention):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.3333), (labelled-answer-check, 0.3333), (resource-metering, 0.3333)]
  - **Measured by:**
    - **[measurement-harness](../../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)**
    - **[labelled-answer-check](../../quest_ai_runner/self/measuring_methods/SPECS.md#labelled-answer-check)**
    - **[resource-metering](../../quest_ai_runner/self/measuring_methods/SPECS.md#resource-metering)**

#### Top implementations of Prioritize what competes for attention

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Quest Ordering (`quest_ordering`) | score 1.00 (55 of 55 cases) | free | selected |
| 2 | `hub_stated_fields` | score 0.80 (39 of 55 cases) | free |  |
| 3 | `hub_as_given` | score 0.33 (2 of 55 cases) | free |  |

**How it is scored:** **[Measure implementations on real cases](../../quest_ai_runner/consciousness/SPECS.md#metric-for-prioritize-what-competes-for-attention)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### [Run an AI session in a terminal](SPECS.md#run-an-ai-session-in-a-terminal) (`run-an-ai-session-in-a-terminal`)

- **Used by:** [Fit the hub to Quest](../../quest_ai_runner/README.md)
- **Entry call:** No entry declared
- **Selected implementation:** **[Conversation in the Hub's Selected Terminal (Opencode)](../../quest_ai_runner/consciousness/SPECS.md#run-an-ai-session-in-a-terminalopencode_terminal):** This package's attended conversation drawn by the terminal the hub selected, the stock opencode client, through the hub's library entry point (`host_in_opencode`): each message is one run of the orchestrator's stream (grounded in the matched or selected quest, kept like the Textual screen's turn), the header says the quest, the persona, the model and the line of saved notes the turn looked at, the slash commands are the session's own handlers (`/quest` lists and selects, `/rep`, `/reps`, `/file`, `/model`, `/save`, `/load`, `/sessions`, `/status` and the rest of the supported set), and the client's model picker lists auto, the hub's tiers and the models it serves. A note typed while it works steers the live worker. The default of `chat` when the client is installed (`--screen auto`); `QAR_SCREEN=chat` or `--screen chat` keeps the Textual screen, which is also the fallback when the client is missing or of another major version.
- **Metric:** **[Measure implementations on real cases](../../quest_ai_runner/consciousness/request_intake/SPECS.md#metric-for-run-an-ai-session-in-a-terminal-assist-a-terminal-session):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.25), (labelled-answer-check, 0.25), (resource-metering, 0.25), (when-metrics-are-run, 0.25)]
  - **Measured by:**
    - **[measurement-harness](../../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)**
    - **[labelled-answer-check](../../quest_ai_runner/self/measuring_methods/SPECS.md#labelled-answer-check)**
    - **[resource-metering](../../quest_ai_runner/self/measuring_methods/SPECS.md#resource-metering)**
    - **[when-metrics-are-run](../../quest_ai_runner/self/measuring_methods/SPECS.md#when-metrics-are-run)**
- **Metric:** **[Measure implementations on real cases](../../quest_ai_runner/intelligence/mind/SPECS.md#metric-for-run-an-ai-session-in-a-terminal-terminal-uses-hub-renderers):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]
  - **Measured by:**
    - **[measurement-harness](../../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)**
    - **[scripted-check](../../quest_ai_runner/self/measuring_methods/SPECS.md#scripted-check)**
- **Metric:** **[Measure implementations on real cases](../../quest_ai_runner/intelligence/mind/SPECS.md#metric-for-run-an-ai-session-in-a-terminal-terminal-requirements):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]
  - **Measured by:**
    - **[measurement-harness](../../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)**
    - **[scripted-check](../../quest_ai_runner/self/measuring_methods/SPECS.md#scripted-check)**

#### Top implementations of Run an AI session in a terminal

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | `fast_model_helpers` | score 0.96 (30 of 32 cases) | free |  |
| 2 | `fast_model_helpers_live` | score 0.91 (25 of 26 cases) | $0.0000 |  |
| 3 | `rules_only` | score 0.74 (20 of 32 cases) | free |  |

The one in use is chosen at the deciding stage of the cascade (see the leaderboard), which can differ from the latest run ranked here.

**How it is scored:** **[Measure implementations on real cases](../../quest_ai_runner/consciousness/request_intake/SPECS.md#metric-for-run-an-ai-session-in-a-terminal-assist-a-terminal-session)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### [Apply changes to ESOI specifications](SPECS.md#apply-changes-to-esoi-specifications) (`apply-changes-to-esoi-specifications`)

- **Used by:** [Fit the hub to Quest](../../quest_ai_runner/README.md), [Verify system integrity](../../quest_ai_runner/self/SPECS.md#verify-system-integrity)
- **Entry call:** `quest_ai_runner.run("apply-changes-to-esoi-specifications", {'change': {}})`
- **Selected implementation:** **[Edit a Quest's Specification in Quest](../../quest_ai_runner/intelligence/critical_thinking/SPECS.md#apply-changes-to-esoi-specificationsquest_spec_records):** The hub's field edit and ensure-one additions with Quest as the records location: the quest's problems, ideals, solutions, implementations, metrics and milestones are read and written through Quest's specification endpoints, under Quest's own access, autopilot, edited-by-a-person and approval rules. An edit Quest holds for the owner is reported as proposed, never as done. The tool and the prompts that propose or create solutions say to keep an intent's solutions in priority order (what it needs first, and what others depend on, comes first), to place a new one by priority rather than append it (a created solution is sent to Quest with the id of the solution it comes before, and last when none is named; the rule text is the hub's prompt standard), and to elaborate a solution only through a sub-intent.
- **Metric:** **[Measure implementations on real cases](../../quest_ai_runner/intelligence/critical_thinking/esoi_application/SPECS.md#metric-for-apply-changes-to-esoi-specifications-work-classification):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.5), (labelled-answer-check, 0.5)]
  - **Measured by:**
    - **[measurement-harness](../../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)**
    - **[labelled-answer-check](../../quest_ai_runner/self/measuring_methods/SPECS.md#labelled-answer-check)**
- **Metric:** **[Measure implementations on real cases](../../quest_ai_runner/intelligence/critical_thinking/esoi_application/SPECS.md#metric-for-apply-changes-to-esoi-specifications-work-esoi-application):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.5), (judge-response-quality, 0.5)]
  - **Measured by:**
    - **[measurement-harness](../../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)**
    - **[Judge response quality](SPECS.md#judge-response-quality)**
- **Metric:** **[Measure implementations on real cases](../../quest_ai_runner/intelligence/critical_thinking/esoi_application/SPECS.md#metric-for-apply-changes-to-esoi-specifications-work-harness):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 1)]
  - **Measured by:**
    - **[measurement-harness](../../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)**

### [Translate success into metrics](SPECS.md#translate-success-into-metrics) (`translate-success-into-metrics`)

- **Uses:** [Call a vendor's model](SPECS.md#call-a-vendors-model), [Declare what Quest holds and can do](../../quest_ai_runner/README.md)
- **Used by:** [Fit the hub to Quest](../../quest_ai_runner/README.md)
- **Entry call:** `quest_ai_runner.run("translate-success-into-metrics", ...)`
- **Selected implementation:** **[Capped Model Draft per Task (Today)](../../quest_ai_runner/intelligence/critical_thinking/SPECS.md#translate-success-into-metricscapped_model_draft):** A model drafts a metric from the task, bounded by a maximum number of calls per task.
- **Metric:** **[Measure implementations on real cases](../../quest_ai_runner/intelligence/critical_thinking/SPECS.md#metric-for-translate-success-into-metrics):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.25), (outcome-observation, 0.25), (resource-metering, 0.25), (when-metrics-are-run, 0.25)]
  - **Measured by:**
    - **[measurement-harness](../../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)**
    - **[outcome-observation](../../quest_ai_runner/self/measuring_methods/SPECS.md#outcome-observation)**
    - **[resource-metering](../../quest_ai_runner/self/measuring_methods/SPECS.md#resource-metering)**
    - **[when-metrics-are-run](../../quest_ai_runner/self/measuring_methods/SPECS.md#when-metrics-are-run)**

#### Top implementations of Translate success into metrics

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Capped Model Draft per Task (Today) (`capped_model_draft`) | 100% (10 of 10 cases) | $0.0006 | selected |
| 2 | `capped_model_draft_fast` | 90% (9 of 10 cases) | $0.0001 |  |
| 3 | Ask the Owner to Write It (Floor, Proposed) (`ask_owner`) | 40% (4 of 10 cases) | free |  |

**How it is scored:** **[Measure implementations on real cases](../../quest_ai_runner/intelligence/critical_thinking/SPECS.md#metric-for-translate-success-into-metrics)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### [Check goal completion](SPECS.md#check-goal-completion) (`check-goal-completion`)

- **Used by:** [Put each request with its fitting representative](../request-and-decision-routing/SPECS.md#quest-representatives), [Prepare information for the Mind](../../quest_ai_runner/intelligence/SPECS.md#prepare-information-for-the-mind), [Signal risks before risky steps](SPECS.md#signal-risks-before-risky-steps), [Fit the hub to Quest](../../quest_ai_runner/README.md)
- **Entry call:** `quest_ai_runner.run("check-goal-completion", ...)`
- **Selected implementation:** **[Production Judges Under a Scripted Provider](../../quest_ai_runner/intelligence/critical_thinking/SPECS.md#check-goal-completionqar_judges):** Calls the real overseer, reach-judge parser and block builder, quest ranker and sufficiency helpers with a scripted provider that returns fixed output or raises, so only the deterministic halves are exercised.
- **Metric:** **[Measure implementations on real cases](../../quest_ai_runner/intelligence/critical_thinking/SPECS.md#metric-for-check-goal-completion):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]
  - **Measured by:**
    - **[measurement-harness](../../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)**
    - **[scripted-check](../../quest_ai_runner/self/measuring_methods/SPECS.md#scripted-check)**

#### Top implementations of Check goal completion

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Production Judges Under a Scripted Provider (`qar_judges`) | 100% (61 of 61 cases) | free | selected |

**How it is scored:** **[Measure implementations on real cases](../../quest_ai_runner/intelligence/critical_thinking/SPECS.md#metric-for-check-goal-completion)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### [Judge response quality](SPECS.md#judge-response-quality) (`judge-response-quality`)

- **Used by:** [Fit the hub to Quest](../../quest_ai_runner/README.md), [Verify system integrity](../../quest_ai_runner/self/SPECS.md#verify-system-integrity)
- **Entry call:** `quest_ai_runner.run("judge-response-quality", 'See https://example.org/a for details.')`
- **Selected implementation:** **[Production Guard Engines Under Test](../../quest_ai_runner/intelligence/critical_thinking/SPECS.md#judge-response-qualityqar_guards):** Calls the real link guard with a fake fetch table, link extraction, an in-memory recipe store and the pure anticipation functions directly, with no model or network.
- **Metric:** **[Measure implementations on real cases](../../quest_ai_runner/intelligence/critical_thinking/SPECS.md#metric-for-judge-response-quality-guard-a-reply):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]
  - **Measured by:**
    - **[measurement-harness](../../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)**
    - **[scripted-check](../../quest_ai_runner/self/measuring_methods/SPECS.md#scripted-check)**
- **Metric:** **[Measure implementations on real cases](../../quest_ai_runner/self/integrity/SPECS.md#metric-for-judge-response-quality-judge-esoi-behavior):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.3333), (labelled-answer-check, 0.3333), (second-reading, 0.3333)]
  - **Measured by:**
    - **[measurement-harness](../../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)**
    - **[labelled-answer-check](../../quest_ai_runner/self/measuring_methods/SPECS.md#labelled-answer-check)**
    - **[second-reading](../../quest_ai_runner/self/measuring_methods/SPECS.md#second-reading)**

#### Top implementations of Judge response quality

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Production Guard Engines Under Test (`qar_guards`) | 100% (54 of 54 cases) | free | selected |

**How it is scored:** **[Measure implementations on real cases](../../quest_ai_runner/intelligence/critical_thinking/SPECS.md#metric-for-judge-response-quality-guard-a-reply)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### [Check a decision with independent views](SPECS.md#check-a-decision-with-independent-views) (`check-a-decision-with-independent-views`)

- **Used by:** [Fit the hub to Quest](../../quest_ai_runner/README.md)
- **Entry call:** No entry declared
- **Selected implementation:** None selected

### [Remember across requests](SPECS.md#remember-across-requests) (`remember-across-requests`)

- **Uses:** [Learn from feedback](../../quest_ai_runner/consciousness/feedback_learning/README.md), [Put each request with its fitting representative](../request-and-decision-routing/SPECS.md#quest-representatives)
- **Used by:** [Work from the person's quests](../../quest_ai_runner/intelligence/SPECS.md#quest-intents), [Fit the hub to Quest](../../quest_ai_runner/README.md)
- **Entry call:** `quest_ai_runner.run("remember-across-requests", ...)`
- **Selected implementation:** **[Local Session-File Conversation Store](../../quest_ai_runner/intelligence/higher_mind/objectives/SPECS.md#remember-across-requestssession_file):** Reads local Claude session files and answers related-conversation queries in two stages: a cached per-file digest ranks every file by term relevance with a small recency boost and a recency floor, then only a capped shortlist is fully parsed, scope-filtered and sampled into slices. Parsed conversations sit in a small least-recently-used cache validated by modification time and size.
- **Metric:** **[Measure implementations on real cases](../../quest_ai_runner/intelligence/higher_mind/objectives/SPECS.md#metric-for-remember-across-requests):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.3333), (reference-set-check, 0.3333), (resource-metering, 0.3333)]
  - **Measured by:**
    - **[measurement-harness](../../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)**
    - **[reference-set-check](../../quest_ai_runner/self/measuring_methods/SPECS.md#reference-set-check)**
    - **[resource-metering](../../quest_ai_runner/self/measuring_methods/SPECS.md#resource-metering)**

#### Top implementations of Remember across requests

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | `session_files` | 90% (9 of 10 cases) | free |  |
| 2 | `most_recent` | 50% (5 of 10 cases) | free |  |

The one in use is chosen at the deciding stage of the cascade (see the leaderboard), which can differ from the latest run ranked here.

**How it is scored:** **[Measure implementations on real cases](../../quest_ai_runner/intelligence/higher_mind/objectives/SPECS.md#metric-for-remember-across-requests)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### [Guide toward longer-term outcomes](SPECS.md#guide-toward-longer-term-outcomes) (`guide-toward-longer-term-outcomes`)

- **Uses:** [Declare what Quest holds and can do](../../quest_ai_runner/README.md)
- **Used by:** [Think critically about a request](../../quest_ai_runner/intelligence/SPECS.md#think-critically-about-a-request), [Work from the person's quests](../../quest_ai_runner/intelligence/SPECS.md#quest-intents), [Fit the hub to Quest](../../quest_ai_runner/README.md)
- **Entry call:** `quest_ai_runner.run("guide-toward-longer-term-outcomes", 'quest-id')`
- **Selected implementation:** **[Computed Frame in the Prompt](../../quest_ai_runner/intelligence/higher_mind/objectives/SPECS.md#guide-toward-longer-term-outcomesframe-line):** The server computes a short frame from stored ids and the autopilot brief, the chat quest facts and the quest card carry it; no model call.
- **Metric:** **[Measure implementations on real cases](../../quest_ai_runner/intelligence/critical_thinking/SPECS.md#metric-for-guide-toward-longer-term-outcomes):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.25), (judge-response-quality, 0.25), (resource-metering, 0.25), (when-metrics-are-run, 0.25)]
  - **Measured by:**
    - **[measurement-harness](../../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)**
    - **[Judge response quality](SPECS.md#judge-response-quality)**
    - **[resource-metering](../../quest_ai_runner/self/measuring_methods/SPECS.md#resource-metering)**
    - **[when-metrics-are-run](../../quest_ai_runner/self/measuring_methods/SPECS.md#when-metrics-are-run)**

#### Top implementations of Guide toward longer-term outcomes

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | `frame_line` | 100% (3 of 3 cases) | $0.0223 |  |
| 2 | Prompts Without the Intent Frame (`none`) | 50% (5 of 10 cases) | $0.0249 |  |

The one in use is chosen at the deciding stage of the cascade (see the leaderboard), which can differ from the latest run ranked here.

**How it is scored:** **[Measure implementations on real cases](../../quest_ai_runner/intelligence/critical_thinking/SPECS.md#metric-for-guide-toward-longer-term-outcomes)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### [Guide toward the long-term goal](SPECS.md#guide-toward-the-long-term-goal) (`guide-toward-the-long-term-goal`)

**Purpose:** Keeps the person moving toward the end they are working for, without hijacking a simple question or nagging.

**Approach:** The reply voice answers first. A directive about the long-term goal is added to it, saying when to add one short pointer, at which level, with the real milestone and reading, and when to leave it out; a grader checks both sides on labelled cases.

**Application question:** What long-term goal are you working toward, and how short should the reminder of it be?

**Out of scope:** Choosing the milestone or the metric (the quest and its intent hold them), creating or linking intents (only a person does), the representative's standing view (quest-intents holds it) and correcting a repeated mistake (guide-by-feedback does that).

- **Problems:**
  - **[Long-Term Goal Goes Quiet](../../quest_ai_runner/consciousness/SPECS.md#prob-long-term-goal-goes-quiet):** The AI answers the request in front of it and lets the person's long-term goal go quiet, so each small task is done without the end in sight; a pointer to the goal in every reply nags, hijacks a simple question or lands on a person who is in a hurry or upset.
- **Ideals:**
  - **[Moves Me Forward Without Nagging](../../quest_ai_runner/consciousness/SPECS.md#ideal-moves-me-forward):** From the call: every reply answers what was asked first and, at a natural moment, keeps the person's next milestone in view, at the intent level they are working at.
- **Used by:** [Fit the hub to Quest](../../quest_ai_runner/README.md)
- **Entry call:** `quest_ai_runner.run("guide-toward-the-long-term-goal", 'What should I work on first this week?')`
- **Selected implementation:** **[Long-Term Guidance Section in the Reply Voice](../../quest_ai_runner/intelligence/higher_mind/objectives/SPECS.md#guide-toward-the-long-term-goalguided_v2):** The shipped reply voice carries a LONG_TERM_GUIDANCE section: decide first when the answer stands alone (urgent, upset, narrow, unrelated, already raised), otherwise answer fully and end with exactly one sentence naming the next target and its current reading at the goal, quest or portfolio level the context holds.
- **Metric:** **[Measure implementations on real cases](../../quest_ai_runner/intelligence/higher_mind/objectives/SPECS.md#metric-for-guide-toward-the-long-term-goal):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.3333), (judge-response-quality, 0.3333), (resource-metering, 0.3333)]
  - **Measured by:**
    - **[measurement-harness](../../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)**
    - **[Judge response quality](SPECS.md#judge-response-quality)**
    - **[resource-metering](../../quest_ai_runner/self/measuring_methods/SPECS.md#resource-metering)**

#### Top implementations of Guide toward the long-term goal

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Long-Term Guidance Section in the Reply Voice (`guided_v2`) | 90% (9 of 10 cases) | $0.0087 | selected |
| 2 | Reply Voice Plus a Long-Term Guidance Directive (Proposed) (`guided`) | 67% (16 of 24 cases) | $0.0111 |  |
| 3 | Plain Answer Only (Floor) (`no_nudge`) | 50% (12 of 24 cases) | $0.0060 |  |

2 more compared; the full list is in the results log.

**How it is scored:** **[Measure implementations on real cases](../../quest_ai_runner/intelligence/higher_mind/objectives/SPECS.md#metric-for-guide-toward-the-long-term-goal)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### [Merge context into one view](SPECS.md#merge-context-into-one-view) (`merge-context-into-one-view`)

- **Used by:** [Plan and respond to a request](../../quest_ai_runner/intelligence/SPECS.md#plan-and-respond-to-a-request), [Fit the hub to Quest](../../quest_ai_runner/README.md)
- **Entry call:** `quest_ai_runner.run("merge-context-into-one-view", 'What should I work on first this week?')`
- **Selected implementation:** **[The Planner Prompt Written by the Real Loop](../../quest_ai_runner/intelligence/mind/SPECS.md#merge-context-into-one-viewplanner_prompt):** The real planner builds the prompt for a message over a model that only records what it is asked, so the prompt is what the loop would send, with no model call.
- **Metric:** **[Measure implementations on real cases](../../quest_ai_runner/intelligence/mind/SPECS.md#metric-for-merge-context-into-one-view-assemble-a-prompt):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]
  - **Measured by:**
    - **[measurement-harness](../../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)**
    - **[scripted-check](../../quest_ai_runner/self/measuring_methods/SPECS.md#scripted-check)**
- **Metric:** **[Measure implementations on real cases](../../quest_ai_runner/intelligence/mind/SPECS.md#metric-for-merge-context-into-one-view-dashboard-suggestion-answers):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.25), (scripted-check, 0.25), (build-a-world-for-a-request-to-act-on, 0.25), (second-reading, 0.25)]
  - **Measured by:**
    - **[measurement-harness](../../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)**
    - **[scripted-check](../../quest_ai_runner/self/measuring_methods/SPECS.md#scripted-check)**
    - **[build-a-world-for-a-request-to-act-on](SPECS.md#build-a-world-for-a-request-to-act-on)**
    - **[second-reading](../../quest_ai_runner/self/measuring_methods/SPECS.md#second-reading)**

#### Top implementations of Merge context into one view

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Live Assembly-Point Driver (`live`) | 97% (28 of 29 cases) | free |  |
| 2 | Planner Prompt with Only the Rules That Apply to the Turn (`situational`) | 97% (28 of 29 cases) | free |  |

The one in use is chosen at the deciding stage of the cascade (see the leaderboard), which can differ from the latest run ranked here.

**How it is scored:** **[Measure implementations on real cases](../../quest_ai_runner/intelligence/mind/SPECS.md#metric-for-merge-context-into-one-view-assemble-a-prompt)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### [Plan a request into pieces](SPECS.md#plan-a-request-into-pieces) (`plan-a-request-into-pieces`)

- **Problems:**
  - **[General Question Answered As A Records Question](SPECS.md#prob-general-question-answered-as-records-question):** A person asks a general question (how to practice, learn or improve something) inside a quest, and the answer is a decline ("your records do not cover this") or a thin line, or reads the question in an everyday sense instead of the quest's own subject.
- **Ideals:**
  - **[Answers In The Quest's Own Sense](../../quest_ai_runner/intelligence/mind/SPECS.md#ideal-answers-in-the-sense-of-the-quest):** A general question asked inside a quest is answered in full, from general knowledge, about the quest's own subject, and the answer states its basis once and briefly.
- **Uses:** [Call a vendor's model](SPECS.md#call-a-vendors-model)
- **Used by:** [Prepare information for the Mind](../../quest_ai_runner/intelligence/SPECS.md#prepare-information-for-the-mind), [Take in requests from anywhere](SPECS.md#take-in-the-world), [Fit the hub to Quest](../../quest_ai_runner/README.md), [Use the best tool of each category](../../quest_ai_runner/world/SPECS.md#use-the-best-tool-of-each-category)
- **Entry call:** `quest_ai_runner.run("plan-a-request-into-pieces", 'Save a note that the launch moves to Friday.')`
- **Selected implementation:** **[The Loop Planner Decides the Route](../../quest_ai_runner/intelligence/mind/planner/SPECS.md#plan-a-request-into-piecesplanner_route):** The loop makes one planning call over the model and its decision is the route, returned as data; no tool runs and no worker starts.
- **Metric:** **[Measure implementations on real cases](../../quest_ai_runner/consciousness/request_intake/SPECS.md#metric-for-plan-a-request-into-pieces-route-a-message):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.3333), (when-metrics-are-run, 0.3333), (labelled-answer-check, 0.3333)]
  - **Measured by:**
    - **[measurement-harness](../../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)**
    - **[when-metrics-are-run](../../quest_ai_runner/self/measuring_methods/SPECS.md#when-metrics-are-run)**
    - **[labelled-answer-check](../../quest_ai_runner/self/measuring_methods/SPECS.md#labelled-answer-check)**
- **Metric:** **[Measure implementations on real cases](../../quest_ai_runner/intelligence/mind/SPECS.md#metric-for-plan-a-request-into-pieces-core-ml-tasks):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.3333), (labelled-answer-check, 0.3333), (resource-metering, 0.3333)]
  - **Measured by:**
    - **[measurement-harness](../../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)**
    - **[labelled-answer-check](../../quest_ai_runner/self/measuring_methods/SPECS.md#labelled-answer-check)**
    - **[resource-metering](../../quest_ai_runner/self/measuring_methods/SPECS.md#resource-metering)**

#### Top implementations of Plan a request into pieces

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | `single_prompt` | 96% (52 of 54 cases) | $0.0011 |  |
| 2 | Full Planner Decision (`qar_planner`) | 91% (49 of 54 cases) | $0.0051 |  |
| 3 | `pre_route_then_planner` | 89% (48 of 54 cases) | $0.0015 |  |

The one in use is chosen at the deciding stage of the cascade (see the leaderboard), which can differ from the latest run ranked here.

1 more compared; the full list is in the results log.

**How it is scored:** **[Measure implementations on real cases](../../quest_ai_runner/consciousness/request_intake/SPECS.md#metric-for-plan-a-request-into-pieces-route-a-message)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### [Replay known operations](SPECS.md#replay-known-operations) (`replay-known-operations`)

**Purpose:** Speeds up a quest's repeated operations by recognising a request that worked before and replaying the known steps.

**Approach:** Recognises a repeated request by its match to a recorded successful operation and replays it, filling only the arguments.

**Application question:** Where should repeated operations be remembered, and how closely must a new request match one before it is replayed?

**Out of scope:** Lookalike writes that only resemble a recorded operation, and plain conversation.

- **Problems:**
  - **[Unrequested Or Partial Changes](../../quest_ai_runner/world/tools/SPECS.md#prob-unrequested-or-partial-changes):** A request to change a quest leads to changes that were not asked for, to only part of what was asked, or to the same change made twice.
- **Ideals:**
  - **[Exact Change](../../quest_ai_runner/world/tools/SPECS.md#ideal-exact-change):** The final state matches the request: everything asked, nothing else, once.
- **Used by:** [Fit the hub to Quest](../../quest_ai_runner/README.md)
- **Entry call:** `quest_ai_runner.run("replay-known-operations", 'Add a note that the launch moves to Friday')`
- **Selected implementation:** **[The Recipe Store of the Loop](../../quest_ai_runner/intelligence/mind/SPECS.md#replay-known-operationsstored_recipes):** Finds the recipes learned from earlier requests that a new request repeats, best first, from one JSON file or from memory.
- **Metric:** **[Measure implementations on real cases](../../quest_ai_runner/intelligence/mind/SPECS.md#metric-for-replay-known-operations):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.3333), (scripted-check, 0.3333), (resource-metering, 0.3333)]
  - **Measured by:**
    - **[measurement-harness](../../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)**
    - **[scripted-check](../../quest_ai_runner/self/measuring_methods/SPECS.md#scripted-check)**
    - **[resource-metering](../../quest_ai_runner/self/measuring_methods/SPECS.md#resource-metering)**

#### Top implementations of Replay known operations

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Offline Planner-Only Baseline (`planner_only_offline`) | 100% (30 of 30 cases) | free |  |
| 2 | Offline Recipe Replay Arm (`recipe_replay_offline`) | 100% (30 of 30 cases) | free |  |

The one in use is chosen at the deciding stage of the cascade (see the leaderboard), which can differ from the latest run ranked here.

**How it is scored:** **[Measure implementations on real cases](../../quest_ai_runner/intelligence/mind/SPECS.md#metric-for-replay-known-operations)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### [Route a request](SPECS.md#route-a-request) (`route-a-request`)

- **Used by:** [Fit the hub to Quest](../../quest_ai_runner/README.md)
- **Entry call:** No entry declared
- **Selected implementation:** **[One call over the nearest labelled requests](../../quest_ai_runner/intelligence/mind/SPECS.md#route-a-requestexamples_classifier):** The hub's examples classifier over the deployment's labelled requests: the nearest in meaning (Voyage embeddings) are shown with the table of paths, where the message came from and the message before it, and one cheap call names the path. Replaces the chain of judges that each decided a part of the path. When it is the selected arm a live typed turn asks it for the path first (it declares DECIDES_PATH), and a how-the-product-works path reads the documentation and answers. Measured by metric-route-a-request on the private tagged real requests, cross-validated over fixed folds (a case is never an example for itself or its fold; the requests and labels stay private), against the vote of the nearest, the commonest-path floor and, on staged samples, the planner-derived chain; and held to the whole turn by end_to_end run with this arm as the route. The counts are in the results log.
- **Metric:** **[Measure implementations on real cases](../../quest_ai_runner/intelligence/mind/SPECS.md#metric-for-route-a-request):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.2), (labelled-answer-check, 0.2), (real-use-replay, 0.2), (parent-confirmation, 0.2), (when-metrics-are-run, 0.2)]
  - **Measured by:**
    - **[measurement-harness](../../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)**
    - **[labelled-answer-check](../../quest_ai_runner/self/measuring_methods/SPECS.md#labelled-answer-check)**
    - **[real-use-replay](../../quest_ai_runner/self/measuring_methods/SPECS.md#real-use-replay)**
    - **[parent-confirmation](../../quest_ai_runner/self/measuring_methods/SPECS.md#parent-confirmation)**
    - **[when-metrics-are-run](../../quest_ai_runner/self/measuring_methods/SPECS.md#when-metrics-are-run)**

#### Top implementations of Route a request

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Route Read Off the Planner Decision (`planner_derived`) | 90% (9 of 10 cases) | $0.0296 |  |
| 2 | One call over the nearest labelled requests (`examples_classifier`) | 83% (25 of 30 cases) | $0.0005 | selected |
| 3 | Vote of the nearest labelled requests (`nearest_vote`) | 60% (217 of 364 cases) | free |  |

The one in use is chosen at the deciding stage of the cascade (see the leaderboard), which can differ from the latest run ranked here.

1 more compared; the full list is in the results log.

**How it is scored:** **[Measure implementations on real cases](../../quest_ai_runner/intelligence/mind/SPECS.md#metric-for-route-a-request)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### [Resolve a reference](SPECS.md#resolve-a-reference) (`resolve-a-reference`)

- **Used by:** [Fit the hub to Quest](../../quest_ai_runner/README.md)
- **Entry call:** No entry declared
- **Selected implementation:** None selected

### [Signal risks before risky steps](SPECS.md#signal-risks-before-risky-steps) (`signal-risks-before-risky-steps`)

- **Uses:** [Check goal completion](SPECS.md#check-goal-completion), [Choose a model for each tier](SPECS.md#choose-a-model-for-each-tier), [Send a decision to the person it belongs to](../request-and-decision-routing/SPECS.md#quest-decision-requests), [Call a vendor's model](SPECS.md#call-a-vendors-model)
- **Used by:** [Fit the hub to Quest](../../quest_ai_runner/README.md)
- **Entry call:** `quest_ai_runner.run("signal-risks-before-risky-steps", 'delete the old backup folder')`
- **Selected implementation:** **[Digest-Driven Overseer](../../quest_ai_runner/intelligence/nervous_system/SPECS.md#signal-risks-before-risky-stepsoverseer):** Builds a capped compact digest of the run, makes one structured model call with a fixed prompt and tool schema, validates the answer against the five signals, and returns proceed on any error, non-object response or unknown signal.
- **Metric:** **[Measure implementations on real cases](../SPECS.md#metric-for-signal-risks-before-risky-steps):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.3333), (labelled-answer-check, 0.3333), (scripted-check, 0.3333)]
  - **Measured by:**
    - **[measurement-harness](../../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)**
    - **[labelled-answer-check](../../quest_ai_runner/self/measuring_methods/SPECS.md#labelled-answer-check)**
    - **[scripted-check](../../quest_ai_runner/self/measuring_methods/SPECS.md#scripted-check)**

#### Top implementations of Signal risks before risky steps

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | No-Judgement Digest Probe (`digest_probe`) | 100% (16 of 16 cases) | free |  |
| 2 | Live Overseer Model Arm (`live_model`) | 88% (14 of 16 cases) | $0.0010 |  |
| 3 | No Overseer (Configuration Off) (`no_overseer`) | 38% (6 of 16 cases) | free |  |

The one in use is chosen at the deciding stage of the cascade (see the leaderboard), which can differ from the latest run ranked here.

**How it is scored:** **[Measure implementations on real cases](../SPECS.md#metric-for-signal-risks-before-risky-steps)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### [Start standing work when due](SPECS.md#start-standing-work-when-due) (`start-standing-work-when-due`)

- **Used by:** [Run Quest work unasked when allowed](../run-and-cost-declaration/SPECS.md#quest-autopilot), [Fit the hub to Quest](../../quest_ai_runner/README.md)
- **Entry call:** No entry declared
- **Selected implementation:** None selected

### [Retrieve context within a token budget](SPECS.md#retrieve-context-within-a-token-budget) (`retrieve-context-within-a-token-budget`)

- **Used by:** [Prepare information for the Mind](../../quest_ai_runner/intelligence/SPECS.md#prepare-information-for-the-mind), [Think critically about a request](../../quest_ai_runner/intelligence/SPECS.md#think-critically-about-a-request), [Work from the person's quests](../../quest_ai_runner/intelligence/SPECS.md#quest-intents), [Fit the hub to Quest](../../quest_ai_runner/README.md)
- **Entry call:** `quest_ai_runner.run("retrieve-context-within-a-token-budget", 'What should I work on first this week?')`
- **Selected implementation:** **[Blind Text Search](../../quest_ai_runner/intelligence/subconscious/context_retriever/SPECS.md#retrieve-context-within-a-token-budgetblind_grep):** Counts how many distinct task tokens appear anywhere in each source file and ranks by that count, with no cards, docstrings or index. It is a real method (how a coding agent finds context with grep) and the one any context layer must beat to justify existing.
- **Metric:** **[Measure implementations on real cases](../../quest_ai_runner/intelligence/subconscious/context_retriever/SPECS.md#metric-for-retrieve-context-within-a-token-budget):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.2), (reference-set-check, 0.2), (resource-metering, 0.2), (real-use-replay, 0.2), (parent-confirmation, 0.2)]
  - **Measured by:**
    - **[measurement-harness](../../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)**
    - **[reference-set-check](../../quest_ai_runner/self/measuring_methods/SPECS.md#reference-set-check)**
    - **[resource-metering](../../quest_ai_runner/self/measuring_methods/SPECS.md#resource-metering)**
    - **[real-use-replay](../../quest_ai_runner/self/measuring_methods/SPECS.md#real-use-replay)**
    - **[parent-confirmation](../../quest_ai_runner/self/measuring_methods/SPECS.md#parent-confirmation)**

#### Top implementations of Retrieve context within a token budget

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | BM25 and Dense Fused by Reciprocal Rank (Hub) (`hub_hybrid_rrf`) | score 0.72 (114 of 185 cases) | $0.0013 |  |
| 2 | Fielded BM25 over Title, Path and Body (Hub) (`hub_bm25_fielded`) | score 0.69 (105 of 185 cases) | $0.0013 |  |
| 3 | Dense Retrieval with the Local Bge-Small Embedder (Hub) (`hub_dense_bge_small`) | score 0.66 (97 of 185 cases) | $0.0017 |  |
| 17 | Blind Text Search (`blind_grep`) | score 0.35 (67 of 738 cases) | $0.0250 | selected |

The one in use is chosen at the deciding stage of the cascade (see the leaderboard), which can differ from the latest run ranked here.

15 more compared; the full list is in the results log.

**How it is scored:** **[Measure implementations on real cases](../../quest_ai_runner/intelligence/subconscious/context_retriever/SPECS.md#metric-for-retrieve-context-within-a-token-budget)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### [Surface useful information unasked](SPECS.md#surface-useful-information-unasked) (`surface-useful-information-unasked`)

- **Used by:** [Prepare information for the Mind](../../quest_ai_runner/intelligence/SPECS.md#prepare-information-for-the-mind), [Fit the hub to Quest](../../quest_ai_runner/README.md), [Work from the person's quests](../../quest_ai_runner/intelligence/SPECS.md#quest-intents)
- **Entry call:** `quest_ai_runner.run("surface-useful-information-unasked", 'quest-id')`
- **Selected implementation:** **[Atomic File Prediction Store](../../quest_ai_runner/intelligence/subconscious/intuition/SPECS.md#surface-useful-information-unaskedfile):** Keeps one JSON file per scope, written atomically, plus an append-only outcome log, drops expired predictions on load and swallows storage errors so a failure never reaches a turn.
- **Metric:** **[Measure implementations on real cases](../../quest_ai_runner/intelligence/higher_mind/objectives/SPECS.md#metric-for-surface-useful-information-unasked):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]
  - **Measured by:**
    - **[measurement-harness](../../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)**
    - **[scripted-check](../../quest_ai_runner/self/measuring_methods/SPECS.md#scripted-check)**

#### Top implementations of Surface useful information unasked

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | `file_store` | 100% (12 of 12 cases) | free |  |

The one in use is chosen at the deciding stage of the cascade (see the leaderboard), which can differ from the latest run ranked here.

**How it is scored:** **[Measure implementations on real cases](../../quest_ai_runner/intelligence/higher_mind/objectives/SPECS.md#metric-for-surface-useful-information-unasked)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### [Propose cards from files](SPECS.md#propose-cards-from-files) (`propose-cards-from-files`)

- **Used by:** [Store and find cards](SPECS.md#store-and-find-cards), [Fit the hub to Quest](../../quest_ai_runner/README.md)
- **Entry call:** `quest_ai_runner.run("propose-cards-from-files", {'root': '.', 'files': [], 'existing': {}})`
- **Selected implementation:** **[QAR Topic Bootstrap](../../quest_ai_runner/intelligence/subconscious/cards_from_files/SPECS.md#propose-cards-from-filesqar_topic_bootstrap):** The topic cards QAR's bootstrap proposes for files no card covers: areas discovered, topics written per area, duplicates folded into the cards ``existing`` holds. Returns ``{id, name, keywords, summary, files}`` (files as paths); the bootstrap stamps, limits and writes them. With no model nothing can be identified and the answer is an empty list.
- **Metric:** **[Measure implementations on real cases](../../quest_ai_runner/intelligence/subconscious/SPECS.md#metric-for-propose-cards-from-files-bound-card-growth):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]
  - **Measured by:**
    - **[measurement-harness](../../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)**
    - **[scripted-check](../../quest_ai_runner/self/measuring_methods/SPECS.md#scripted-check)**
- **Metric:** **[Measure implementations on real cases](../../quest_ai_runner/intelligence/subconscious/SPECS.md#metric-for-propose-cards-from-files-choose-what-to-index):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]
  - **Measured by:**
    - **[measurement-harness](../../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)**
    - **[scripted-check](../../quest_ai_runner/self/measuring_methods/SPECS.md#scripted-check)**
- **Metric:** **[Measure implementations on real cases](../../quest_ai_runner/intelligence/subconscious/SPECS.md#metric-for-propose-cards-from-files-label-context-cards):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.3333), (labelled-answer-check, 0.3333), (resource-metering, 0.3333)]
  - **Measured by:**
    - **[measurement-harness](../../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)**
    - **[labelled-answer-check](../../quest_ai_runner/self/measuring_methods/SPECS.md#labelled-answer-check)**
    - **[resource-metering](../../quest_ai_runner/self/measuring_methods/SPECS.md#resource-metering)**

#### Top implementations of Propose cards from files

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Bootstrap Guards against Re-Import (`bootstrap_guards`) | 100% (12 of 12 cases) | free |  |
| 2 | `repository_tidy` | 100% (12 of 12 cases) | free |  |
| 3 | `quarantine_tool` | 83% (10 of 12 cases) | free |  |

The one in use is chosen at the deciding stage of the cascade (see the leaderboard), which can differ from the latest run ranked here.

2 more compared; the full list is in the results log.

**How it is scored:** **[Measure implementations on real cases](../../quest_ai_runner/intelligence/subconscious/SPECS.md#metric-for-propose-cards-from-files-bound-card-growth)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### [Offer steps that similar requests needed](SPECS.md#offer-steps-that-similar-requests-needed) (`offer-steps-that-similar-requests-needed`)

- **Used by:** [Fit the hub to Quest](../../quest_ai_runner/README.md)
- **Entry call:** No entry declared
- **Selected implementation:** **[Quest Turn Reads Ahead](../../quest_ai_runner/intelligence/subconscious/neural_pathways/SPECS.md#offer-steps-that-similar-requests-neededquest_turn):** Runs the hub's read-ahead inside a Quest turn: the steps a person's similar requests took are read from the log the host supplies, the ones that change nothing run through the planner's own reads and tools before the first plan, and the turn's steps are recorded when it ends.
- **Metric:** **[Measure implementations on real cases](../../quest_ai_runner/intelligence/subconscious/neural_pathways/SPECS.md#metric-for-offer-steps-that-similar-requests-needed):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]
  - **Measured by:**
    - **[measurement-harness](../../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)**
    - **[scripted-check](../../quest_ai_runner/self/measuring_methods/SPECS.md#scripted-check)**

#### Top implementations of Offer steps that similar requests needed

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Quest Turn Reads Ahead (`quest_turn`) | 100% (6 of 6 cases) | free | selected |

**How it is scored:** **[Measure implementations on real cases](../../quest_ai_runner/intelligence/subconscious/neural_pathways/SPECS.md#metric-for-offer-steps-that-similar-requests-needed)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### [build-a-world-for-a-request-to-act-on](SPECS.md#build-a-world-for-a-request-to-act-on) (`build-a-world-for-a-request-to-act-on`)

- **Used by:** [Fit the hub to Quest](../../quest_ai_runner/README.md)
- **Entry call:** No entry declared
- **Selected implementation:** None selected

### [Choose a model for each tier](SPECS.md#choose-a-model-for-each-tier) (`choose-a-model-for-each-tier`)

- **Used by:** [Signal risks before risky steps](SPECS.md#signal-risks-before-risky-steps), [Fit the hub to Quest](../../quest_ai_runner/README.md), [Plan and respond to a request](../../quest_ai_runner/intelligence/SPECS.md#plan-and-respond-to-a-request)
- **Entry call:** `quest_ai_runner.run("choose-a-model-for-each-tier", {'available': ['anthropic']})`
- **Selected implementation:** **[Live Tier Registry](../../quest_ai_runner/world/model_plumbing/model_tier_chooser/SPECS.md#choose-a-model-for-each-tiermodel_registry):** Maps a tier name to the newest live model id by bucketing a provider's latest-first list by family, caching the result, using a last-known fallback only when the live list is empty, and exposing the next lower tier and vision capability.
- **Metric:** **[Measure implementations on real cases](../../quest_ai_runner/world/model_plumbing/SPECS.md#metric-for-choose-a-model-for-each-tier):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]
  - **Measured by:**
    - **[measurement-harness](../../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)**
    - **[scripted-check](../../quest_ai_runner/self/measuring_methods/SPECS.md#scripted-check)**

#### Top implementations of Choose a model for each tier

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Live Selection Evaluation Arm (`qar_selection`) | 100% (42 of 42 cases) | free |  |

The one in use is chosen at the deciding stage of the cascade (see the leaderboard), which can differ from the latest run ranked here.

**How it is scored:** **[Measure implementations on real cases](../../quest_ai_runner/world/model_plumbing/SPECS.md#metric-for-choose-a-model-for-each-tier)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### [Call a vendor's model](SPECS.md#call-a-vendors-model) (`call-a-vendors-model`)

- **Uses:** [Send model calls through one path](../../quest_ai_runner/world/SPECS.md#send-model-calls-through-one-path)
- **Used by:** [Hold the assistant to what a Quest user meets in a day](../../quest_ai_runner/README.md), [Take in Quest requests](../../quest_ai_runner/consciousness/SPECS.md#quest-requests), [Hand off a goal](../request-and-decision-routing/SPECS.md#hand-off-a-goal), [Plan and respond to a request](../../quest_ai_runner/intelligence/SPECS.md#plan-and-respond-to-a-request), [Work from the person's quests](../../quest_ai_runner/intelligence/SPECS.md#quest-intents), [Use the best tool of each category](../../quest_ai_runner/world/SPECS.md#use-the-best-tool-of-each-category), [Describe an attachment](SPECS.md#describe-an-attachment), [Translate success into metrics](SPECS.md#translate-success-into-metrics), [Signal risks before risky steps](SPECS.md#signal-risks-before-risky-steps), [Digest records for a need](../../quest_ai_runner/intelligence/subconscious/SPECS.md#digest-records-for-a-need), [Change a quest as asked, once](../../quest_ai_runner/world/tools/SPECS.md#quest-change-executor), [Plan a request into pieces](SPECS.md#plan-a-request-into-pieces), [Fit the hub to Quest](../../quest_ai_runner/README.md)
- **Entry call:** `quest_ai_runner.run("call-a-vendors-model", ...)`
- **Selected implementation:** **[Prefix-Routing Multi-Provider](../../quest_ai_runner/world/model_plumbing/vendor_model_caller/SPECS.md#call-a-vendors-modelmulti_provider):** Wraps a primary provider and a set of vendor providers, routes each call by model-name prefix, steps down a tier when a quota error occurs, and applies shared retry for transient errors. Callers see one provider.
- **Metric:** **[Measure implementations on real cases](../SPECS.md#metric-for-call-a-vendors-model):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]
  - **Measured by:**
    - **[measurement-harness](../../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)**
    - **[scripted-check](../../quest_ai_runner/self/measuring_methods/SPECS.md#scripted-check)**

#### Top implementations of Call a vendor's model

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Prefix-Routing Multi-Provider (`multi_provider`) | 100% (56 of 56 cases) | free | selected |
| 2 | Single Flat Provider Floor (`single_provider`) | 29% (16 of 56 cases) | free |  |

**How it is scored:** **[Measure implementations on real cases](../SPECS.md#metric-for-call-a-vendors-model)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### [Search the web](SPECS.md#search-the-web) (`search-the-web`)

- **Used by:** [Bring in public science](../../quest_ai_runner/world/SPECS.md#bring-in-public-science), [Fit the hub to Quest](../../quest_ai_runner/README.md)
- **Entry call:** `quest_ai_runner.run("search-the-web", 'latest Rust release')`
- **Selected implementation:** **[Gemini Grounded Search Backend](../../quest_ai_runner/world/science/SPECS.md#search-the-webgemini):** Searches via Gemini's native Google Search grounding tool (google.genai) with its own client and resolves redirect links to the real source pages.
- **Metric:** **[Measure implementations on real cases](../../quest_ai_runner/world/science/SPECS.md#metric-for-search-the-web):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.3333), (scripted-check, 0.3333), (resource-metering, 0.3333)]
  - **Measured by:**
    - **[measurement-harness](../../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)**
    - **[scripted-check](../../quest_ai_runner/self/measuring_methods/SPECS.md#scripted-check)**
    - **[resource-metering](../../quest_ai_runner/self/measuring_methods/SPECS.md#resource-metering)**

#### Top implementations of Search the web

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | `web_research` | 100% (10 of 10 cases) | $0.0350 |  |

The one in use is chosen at the deciding stage of the cascade (see the leaderboard), which can differ from the latest run ranked here.

**How it is scored:** **[Measure implementations on real cases](../../quest_ai_runner/world/science/SPECS.md#metric-for-search-the-web)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### [Delegate work to agent sessions](SPECS.md#delegate-work-to-agent-sessions) (`delegate-work-to-agent-sessions`)

- **Used by:** [State an account as it is now](../quest-holdings-declaration/SPECS.md#quest-account-truth), [Fit the hub to Quest](../../quest_ai_runner/README.md), [Think critically about a request](../../quest_ai_runner/intelligence/SPECS.md#think-critically-about-a-request)
- **Entry call:** `quest_ai_runner.run("delegate-work-to-agent-sessions", ...)`
- **Selected implementation:** **[Subprocess Goal Runner](../../quest_ai_runner/world/tools/SPECS.md#delegate-work-to-agent-sessionssubprocess):** Wraps any worker with the goal contract (composing the goal and brief, enforcing the turn bound, reading met versus limit) and provides the reference worker that spawns headless Claude Code with a goal directive. Working directory, binary, model and preamble are configuration, and a periodic liveness review can stop a stalled run.
- **Metric:** **[Measure implementations on real cases](../../quest_ai_runner/body/SPECS.md#metric-for-delegate-work-to-agent-sessions-run-deep-work):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]
  - **Measured by:**
    - **[measurement-harness](../../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)**
    - **[scripted-check](../../quest_ai_runner/self/measuring_methods/SPECS.md#scripted-check)**
- **Metric:** **[Measure implementations on real cases](../../quest_ai_runner/body/SPECS.md#metric-for-delegate-work-to-agent-sessions-goal-met-by-evidence-and-coverage):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]
  - **Measured by:**
    - **[measurement-harness](../../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)**
    - **[scripted-check](../../quest_ai_runner/self/measuring_methods/SPECS.md#scripted-check)**
- **Metric:** **[Measure implementations on real cases](../../quest_ai_runner/body/SPECS.md#metric-for-delegate-work-to-agent-sessions-harness-context-subagents-recursion-ranked):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 1)]
  - **Measured by:**
    - **[measurement-harness](../../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)**

#### Top implementations of Delegate work to agent sessions

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Agent-Protocol Runner Scenarios (`acp_runner`) | 100% (11 of 11 cases) | free |  |
| 2 | `real_process` | 100% (11 of 11 cases) | free |  |
| 3 | Subprocess Runner Scenarios (`subprocess_runner`) | 100% (11 of 11 cases) | free |  |

The one in use is chosen at the deciding stage of the cascade (see the leaderboard), which can differ from the latest run ranked here.

**How it is scored:** **[Measure implementations on real cases](../../quest_ai_runner/body/SPECS.md#metric-for-delegate-work-to-agent-sessions-run-deep-work)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### [Edit files as asked](SPECS.md#edit-files-as-asked) (`edit-files-as-asked`)

- **Used by:** [State an account as it is now](../quest-holdings-declaration/SPECS.md#quest-account-truth), [Fit the hub to Quest](../../quest_ai_runner/README.md)
- **Entry call:** `quest_ai_runner.run("edit-files-as-asked", 'NOTES.md')`
- **Selected implementation:** **[Contained Backed-Up Writer](../../quest_ai_runner/world/tools/file_editing/SPECS.md#edit-files-as-askedfiles):** Resolves every path through the same containment function the reader uses, refuses secret-like names, binary files and oversize payloads, copies the previous content to a backup outside the corpus before replacing it, and returns a result value instead of raising.
- **Metric:** **[Measure implementations on real cases](../../quest_ai_runner/body/SPECS.md#metric-for-edit-files-as-asked):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]
  - **Measured by:**
    - **[measurement-harness](../../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)**
    - **[scripted-check](../../quest_ai_runner/self/measuring_methods/SPECS.md#scripted-check)**

#### Top implementations of Edit files as asked

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Scratch-Tree Boundary Check (`bounded_writer`) | 100% (20 of 20 cases) | free |  |

The one in use is chosen at the deciding stage of the cascade (see the leaderboard), which can differ from the latest run ranked here.

**How it is scored:** **[Measure implementations on real cases](../../quest_ai_runner/body/SPECS.md#metric-for-edit-files-as-asked)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### [Detect a stalled run](SPECS.md#detect-a-stalled-run) (`detect-a-stalled-run`)

**Purpose:** Tells a stuck run from a slow one by reading its live activity, so stuck work stops and slow work finishes.

**Approach:** Reads a run's live activity log and decides whether it should keep running or stop.

**Application question:** How often should a long-running job be checked for being stuck?

**Out of scope:** Stopping a run because it has taken a long time, and judging whether a run achieved its goal.

- **Problems:**
  - **[Unreadable Work](../../quest_ai_runner/intelligence/mind/SPECS.md#prob-progress-unreadable):** A person cannot see what their AI is doing for them: whether background work is moving, or what an answer rests on.
- **Ideals:**
  - **[Legible Work](../../quest_ai_runner/intelligence/mind/SPECS.md#ideal-legible-progress):** A person can see what their AI is doing for them and what an answer rests on, as much as they need and no more, for the mode they are in.
- **Used by:** [Fit the hub to Quest](../../quest_ai_runner/README.md)
- **Entry call:** `quest_ai_runner.run("detect-a-stalled-run", ...)`
- **Selected implementation:** **[Live Model Reviewer Arm](../../quest_ai_runner/world/tools/SPECS.md#detect-a-stalled-runlive_reviewer):** Fills the production review prompt exactly as the runner does, sends it through the same one-shot call and reads it with the production parser, scored against hand-labelled logs. It needs the command-line tool and a small call per log.
- **Metric:** **[Measure implementations on real cases](../../quest_ai_runner/intelligence/critical_thinking/SPECS.md#metric-for-detect-a-stalled-run):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.25), (labelled-answer-check, 0.25), (real-use-replay, 0.25), (resource-metering, 0.25)]
  - **Measured by:**
    - **[measurement-harness](../../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)**
    - **[labelled-answer-check](../../quest_ai_runner/self/measuring_methods/SPECS.md#labelled-answer-check)**
    - **[real-use-replay](../../quest_ai_runner/self/measuring_methods/SPECS.md#real-use-replay)**
    - **[resource-metering](../../quest_ai_runner/self/measuring_methods/SPECS.md#resource-metering)**

#### Top implementations of Detect a stalled run

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Keyword and Threshold Rule Floor (`rule_floor`) | 100% (3 of 3 cases) | free |  |
| 2 | Live Model Reviewer Arm (`live_reviewer`) | 100% (3 of 3 cases) | 1.0 calls | selected |

The one in use is chosen at the deciding stage of the cascade (see the leaderboard), which can differ from the latest run ranked here.

**How it is scored:** **[Measure implementations on real cases](../../quest_ai_runner/intelligence/critical_thinking/SPECS.md#metric-for-detect-a-stalled-run)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### Not yet measured

*No implementation of Take in requests from anywhere, Apply changes to ESOI specifications has a recorded result yet, so those choices are not backed by a measurement.*

## One level below

This intent is implemented by the sub-intents and solutions below it; each shows whether it goes deeper. A link to SPECS.md goes to a solution with no page of its own: its full specification, with its implementations, is there.

- **[Index by meaning](SPECS.md#index-by-meaning)**: Helps a person or a run find the card or note they need by meaning, including when they ask in different words.
- **[Select specifications for a request](SPECS.md#spec-selection)**: Choose, from an ESOI specification index, the few records a new request concerns and their linked records, so the work starts from the intent that applies.
- **[Search cards and specifications together](SPECS.md#search-cards-and-specs)**: Help each run see the cards and specification records it concerns in one ranked set, and see when no solution covers its request yet.
- **[Cache cards](SPECS.md#cache-cards)**: Keep an assistant working through a card backend outage by serving the last known listing and holding failed writes for replay.
- **[Recall recent context](SPECS.md#recall-recent-context)**: Hands the next turn of a conversation the cards its last turns already found, so a short follow-up needs no restating.
- **[Store and find cards](SPECS.md#store-and-find-cards)**
- **[Take in requests from anywhere](SPECS.md#take-in-the-world)**: Let a person or a program reach the runner from wherever they work and be understood the same way.
- **[Receive input mid run](SPECS.md#receive-input-mid-run)**: Lets a person change direction, pause or stop an assistant while it works, and be heard at its next decision.
- **[Describe an attachment](SPECS.md#describe-an-attachment)**: Gives a person the text a vision model writes for an image a person attached at a cost and delay that its metric accepts.
- **[Prioritize what competes for attention](SPECS.md#prioritize-what-competes-for-attention)**
- **[Run an AI session in a terminal](SPECS.md#run-an-ai-session-in-a-terminal)**
- **[Apply changes to ESOI specifications](SPECS.md#apply-changes-to-esoi-specifications)**
- **[Translate success into metrics](SPECS.md#translate-success-into-metrics)**
- **[Check goal completion](SPECS.md#check-goal-completion)**
- **[Judge response quality](SPECS.md#judge-response-quality)**
- **[Check a decision with independent views](SPECS.md#check-a-decision-with-independent-views)**
- **[Remember across requests](SPECS.md#remember-across-requests)**
- **[Guide toward longer-term outcomes](SPECS.md#guide-toward-longer-term-outcomes)**
- **[Guide toward the long-term goal](SPECS.md#guide-toward-the-long-term-goal)**: Keeps the person moving toward the end they are working for, without hijacking a simple question or nagging.
- **[Merge context into one view](SPECS.md#merge-context-into-one-view)**
- **[Plan a request into pieces](SPECS.md#plan-a-request-into-pieces)**
- **[Replay known operations](SPECS.md#replay-known-operations)**: Speeds up a quest's repeated operations by recognising a request that worked before and replaying the known steps.
- **[Route a request](SPECS.md#route-a-request)**
- **[Resolve a reference](SPECS.md#resolve-a-reference)**
- **[Signal risks before risky steps](SPECS.md#signal-risks-before-risky-steps)**
- **[Start standing work when due](SPECS.md#start-standing-work-when-due)**
- **[Retrieve context within a token budget](SPECS.md#retrieve-context-within-a-token-budget)**
- **[Surface useful information unasked](SPECS.md#surface-useful-information-unasked)**
- **[Propose cards from files](SPECS.md#propose-cards-from-files)**
- **[Offer steps that similar requests needed](SPECS.md#offer-steps-that-similar-requests-needed)**
- **[build-a-world-for-a-request-to-act-on](SPECS.md#build-a-world-for-a-request-to-act-on)**
- **[Choose a model for each tier](SPECS.md#choose-a-model-for-each-tier)**
- **[Call a vendor's model](SPECS.md#call-a-vendors-model)**
- **[Search the web](SPECS.md#search-the-web)**
- **[Delegate work to agent sessions](SPECS.md#delegate-work-to-agent-sessions)**
- **[Edit files as asked](SPECS.md#edit-files-as-asked)**
- **[Detect a stalled run](SPECS.md#detect-a-stalled-run)**: Tells a stuck run from a slow one by reading its live activity, so stuck work stops and slow work finishes.

## Solutions from a library

- [Retrieve context within a token budget](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/subconscious/README.md) (`index-by-meaning`): Cuts a corpus (files, the text of cards, or the turns of a conversation) into units at natural boundaries and returns, for a request, the units that answer it best first within a token budget, or nothing when the request needs no context. Specializes the library `hub`.
- [Retrieve context within a token budget](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/subconscious/README.md) (`spec-selection`): Cuts a corpus (files, the text of cards, or the turns of a conversation) into units at natural boundaries and returns, for a request, the units that answer it best first within a token budget, or nothing when the request needs no context. Specializes the library `hub`.
- [Retrieve context within a token budget](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/subconscious/README.md) (`search-cards-and-specs`): Cuts a corpus (files, the text of cards, or the turns of a conversation) into units at natural boundaries and returns, for a request, the units that answer it best first within a token budget, or nothing when the request needs no context. Specializes the library `hub`.
- [Store and find cards](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/body/README.md) (`cache-cards`): A small store that keeps cards, the hub's own memory unit, and finds them again by words or a tag. Specializes the library `hub`.
- [Remember across requests](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/higher_mind/README.md) (`recall-recent-context`): The retention policy and the recall over the Body's store for one subject, a person or an AI representative: what is kept across requests, for how long, how it is found again and which askers may see it. Specializes the library `hub`.
- [Store and find cards](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/body/README.md) (`store-and-find-cards`): A small store that keeps cards, the hub's own memory unit, and finds them again by words or a tag. Adopted from the library `hub`.
- [Take in requests once](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/consciousness/README.md) (`take-in-the-world`): Takes in the requests people make from every source Body declares and attaches each to the person who made it, so the rest of the flow can ask for that person's Representative. Specializes the library `hub`.
- [Take in requests once](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/consciousness/README.md) (`receive-input-mid-run`): Takes in the requests people make from every source Body declares and attaches each to the person who made it, so the rest of the flow can ask for that person's Representative. Specializes the library `hub`.
- [Take in requests once](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/consciousness/README.md) (`describe-an-attachment`): Takes in the requests people make from every source Body declares and attaches each to the person who made it, so the rest of the flow can ask for that person's Representative. Specializes the library `hub`.
- [Prioritize what competes for attention](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/consciousness/README.md) (`prioritize-what-competes-for-attention`): The one solution that orders, for a person, the three things that compete for their attention: the work the AI is about to start unasked (tasks, standing-work triggers), the asks the AI puts to the person (questions, decisions and approvals waiting for them), and the person's own goals, which in the hub are the milestones of the solutions of their intents. Adopted from the library `hub`.
- [Run an AI session in a terminal](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/consciousness/ai_session_experience/README.md) (`run-an-ai-session-in-a-terminal`): Lets a person work with the AI from a plain terminal: converse with the hub line by line, or watch any harness live, with each step and helper in place, Escape to stop and keep the session, resume, a correction shown as sent and taken up, a risky step waiting for y or n, the structure of the work as lines, and the closing report. Adopted from the library `hub`.
- [Apply changes to ESOI specifications](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/critical_thinking/README.md) (`apply-changes-to-esoi-specifications`): Applies a proposed change to the specs and metrics of the system, as an edit to one field of one record and never as a longer prompt, so what a request needs becomes a measured specification. Adopted from the library `hub`.
- [Translate success into metrics](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/critical_thinking/README.md) (`translate-success-into-metrics`): Turns a request into a metric with a target value or an improvement, adjustable in real time, and applies the same step recursively to each sub-goal, rolling each up to its parent objective. Adopted from the library `hub`.
- [Check goal completion](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/critical_thinking/README.md) (`check-goal-completion`): Says whether the goal condition of a request or sub-goal was met, against the done-standard its metric names, and whether iteration the person did not ask for should go on. Adopted from the library `hub`.
- [Judge response quality](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/critical_thinking/README.md) (`judge-response-quality`): Whatever is to be judged is judged by the asker's own criteria, never by a standard built into the judge: a person's own standard for a reply, or a metric's own questions and scale for a rating. Adopted from the library `hub`.
- [Check a decision with independent views](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/critical_thinking/README.md) (`check-a-decision-with-independent-views`): Checks a draft decision (a pick among options, or a reply) by small independent checks, each a short structured call that sees only the slice of evidence it needs, so that a cheap model gives a reliable decision through structure. Adopted from the library `hub`.
- [Remember across requests](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/higher_mind/README.md) (`remember-across-requests`): The retention policy and the recall over the Body's store for one subject, a person or an AI representative: what is kept across requests, for how long, how it is found again and which askers may see it. Adopted from the library `hub`.
- [Guide toward longer-term outcomes](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/higher_mind/README.md) (`guide-toward-longer-term-outcomes`): An infrequent, longer-term nudge to the Planner, drawn from the objectives, and the context-specific criteria for what a good response is in this situation. Adopted from the library `hub`.
- [Guide toward longer-term outcomes](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/higher_mind/README.md) (`guide-toward-the-long-term-goal`): An infrequent, longer-term nudge to the Planner, drawn from the objectives, and the context-specific criteria for what a good response is in this situation. Specializes the library `hub`.
- [Merge context into one view](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/mind/README.md) (`merge-context-into-one-view`): The one intake of the Mind. Adopted from the library `hub`.
- [Plan a request into pieces](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/mind/README.md) (`plan-a-request-into-pieces`): Breaks a request into pieces, each with the sub-goal it must meet and the worker category that fits it; on a replan it plans again only what failed. Adopted from the library `hub`.
- [Plan a request into pieces](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/mind/README.md) (`replay-known-operations`): Breaks a request into pieces, each with the sub-goal it must meet and the worker category that fits it; on a replan it plans again only what failed. Specializes the library `hub`.
- [Route a request](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/mind/README.md) (`route-a-request`): Decides once which way a request is served: the cheapest path that fully serves it (no action, a direct reply, one practiced operation, a read of the person's own data, the product's documentation, a web search, an external environment, one question first, or a decline), and from it the coarse route (information, act, draft or clarify). Adopted from the library `hub`.
- [Resolve a reference](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/mind/README.md) (`resolve-a-reference`): Says which one of a list of candidates a phrase refers to (a person for an owner's name, a goal for a draft's title, a post for a version of it), or abstains. Adopted from the library `hub`.
- [Signal risks before risky steps](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/README.md) (`signal-risks-before-risky-steps`): Watches a run and raises the top risk signals for each step, most important first, each with a severity, a risk class and a reason, when a step cannot be undone or belongs to a person, and leaves ordinary work alone. Adopted from the library `hub`.
- [Start standing work when due](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/README.md) (`start-standing-work-when-due`): Says which of the system's standing schedules are due, by calendar period in their own zone, on the days of the week and at the time of day a schedule keeps (with a grace window), by a requested run or by an event since the last run, so the system acts without being asked. Adopted from the library `hub`.
- [Retrieve context within a token budget](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/subconscious/README.md) (`retrieve-context-within-a-token-budget`): Cuts a corpus (files, the text of cards, or the turns of a conversation) into units at natural boundaries and returns, for a request, the units that answer it best first within a token budget, or nothing when the request needs no context. Adopted from the library `hub`.
- [Surface useful information unasked](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/subconscious/README.md) (`surface-useful-information-unasked`): What comes to mind for a request without being asked for: cards and facts the Subconscious offers because they are close to the request, which the Mind may take or ignore. Adopted from the library `hub`.
- [Propose cards from files](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/subconscious/README.md) (`propose-cards-from-files`): Proposes a proportionate, current set of cards for material a consumer already keeps in files, without writing them. Adopted from the library `hub`.
- [Offer steps that similar requests needed](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/subconscious/README.md) (`offer-steps-that-similar-requests-needed`): Before the Mind plans, the information a request needs is already gathered: the reads that earlier requests like it needed, and the reads a system declares for requests like it, found by nearness in meaning and run ahead because they change nothing. Adopted from the library `hub`.
- [Build a world for a request to act on](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/self/integrity/measuring_methods/README.md) (`build-a-world-for-a-request-to-act-on`): The accounts and records a request acts on, and the outside services it calls, are built for each case and the request is run end to end in them, so what changed can be checked against what must and must not change. Adopted from the library `hub`.
- [Choose a model for each tier](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/world/model_plumbing/README.md) (`choose-a-model-for-each-tier`): Picks, for each of the four model tiers (fast, balanced, quality, best), the provider, model and reasoning effort that is the cheapest and fastest of the arms at least as good as the tier's held default on public evaluations (capability only for best); which tier each call role uses is decided by the role-tier metric (role_tiers.csv over role_tier_metrics.csv): for a per-call role the lowest tier unless the next tier up shows a significant gain on the public evaluations that speak to the role's kind of call, with the owner's hard constraints applied after (connected system operations stays on quality by a stated constraint: a wrong operation on a connected system can have a significant downstream effect and no measurement of the tiers on such operations exists); for every deep-run role (deep-work sessions, the main session, sub-agents, the resumed turn after the check, and file editing, which is judged on its own recorded component instead of the deep-work cases, only on a run within 90 days under the model the tier names that day) the cheapest tier whose recorded pass rate on the deep-work cases meets the sufficiency bar, raised only by the person (the current request, then standing guidance on model tiers) or, for one failed task, by the planner one rung with a recorded reason. Adopted from the library `hub`.
- [Call a vendor's model](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/world/model_plumbing/README.md) (`call-a-vendors-model`): Plans, answers and lists models for one vendor, or for several through a router that steps to the next model when a provider fails. Adopted from the library `hub`.
- [Search the web](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/world/tools/README.md) (`search-the-web`): One narrow call: a query in, a response of hits out. Adopted from the library `hub`.
- [Delegate work to agent sessions](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/world/tools/README.md) (`delegate-work-to-agent-sessions`): Hands open-ended work to an agent that runs in its own session and reports back. Adopted from the library `hub`.
- [Edit files as asked](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/world/tools/README.md) (`edit-files-as-asked`): Changes a file by instruction and reports what changed. Adopted from the library `hub`.
- [Delegate work to agent sessions](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/world/tools/README.md) (`detect-a-stalled-run`): Hands open-ended work to an agent that runs in its own session and reports back. Specializes the library `hub`.

## Specification files

- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)
- Specifications: [intent.csv](intent.csv), [problems.csv](problems.csv), [ideals.csv](ideals.csv), [solutions.csv](solutions.csv), [implementations.csv](implementations.csv), [metrics.csv](metrics.csv)
- Diagram page: [diagram.md](diagram.md)

*Generated from the CSV files beside this page by `esoi readmes`. Edit the CSV files, not this page.*
