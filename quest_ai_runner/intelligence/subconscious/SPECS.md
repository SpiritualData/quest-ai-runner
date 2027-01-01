# Specifications of subconscious

**Subconscious**
*Generated from the CSV files in this folder by `esoi check --write-docs` (or `esoi specs pages`). You may edit the fields below, here on GitHub or in an editor: write each field as `**Name**: text`, a list as bullets, a new specification as a `### new` heading with its fields under the kind it belongs to. A field written by a person carries `[human]` inside its bold name (generated; leave it as it is). Then run `esoi specs apply`, which writes your changes into the CSV files; `esoi check` reports a page with changes not yet applied. Lines that start with `>` are generated and are not read back.*

**Go to**: [Overview of this folder](README.md) · Parent intent: [Intelligence](../SPECS.md#intelligence)

**Sub-intents**:
- [context_retriever](context_retriever/SPECS.md#context_retriever) (Chosen Context)

## Intent

### subconscious

<!-- esoi-base: name=c68a7a2d vision_statement=b2ff526e opportunities=22c04b00 solution_coherence=822f751e implements=430c9acd uses_solution_ids=42643933 artifacts=959f61e4 description=2f38fad2 advantages=6912de37 disadvantages=0e15271c -->

**Name:** Subconscious

**Vision statement:** The right part of a person's own knowledge is already in mind when they ask.

**Opportunities:** The cards a person's work leaves behind are copies of what lives elsewhere, so the store itself raises questions the parent solution does not ask: when a card has drifted from its source file, how an assistant keeps serving the last known listing while a backend is down and replays the writes that failed, how a store is kept proportionate to its sources instead of inflating with copies from a backups folder, which folders a corpus may index at all, and how a card is found by meaning when the person asks in other words. Each has alternatives that can be measured against each other.

**Solution coherence:** Subconscious has the right part of a person's own knowledge ready before they ask. Intuition remembers what the AI expected to happen so a surprise can be noticed. Cards From Files builds topic cards from a person's own files and history, so no card is made for every file. Choose The Context picks the cards, files and conversations the request concerns.

**Implements:** [prepare-information-for-the-mind](../SPECS.md#prepare-information-for-the-mind) (Prepare information for the Mind)

**Uses solution ids:**
- [store-and-find-cards](../../body/internal_context/SPECS.md#store-and-find-cards) (Store and find cards)
- [retrieve-context-within-a-token-budget](context_retriever/SPECS.md#retrieve-context-within-a-token-budget) (Retrieve context within a token budget)
- @esoi/evolve-python-code

**Artifacts:**
- [quest_ai_runner/intelligence/subconscious/recency_window.py](recency_window.py)

**Description:** Cards are filtered once from the request text at the start of the run; afterwards every observation is admitted, the newest few in full and older ones in one line.

**Advantages:** Built; no model call per step; a short run sees everything it read.

**Disadvantages:** Blind to the goal: a finding that matters can be collapsed and a near miss is admitted like a match; the scope fence is applied per store rather than at one gate.

> Not filled in (add a line such as `**Solution diagram:** text` to fill one): Solution diagram, Definitions.

> **Definitions inherited from the intents above** (generated)
>
> - **Hub** ([defined in Quest AI Runner](../../../esoi/SPECS.md#quest-ai-runner)): The AI Hub of Hubs, the shared library that does the thinking any product could use: choosing what to read, planning, calling AI models, checking the work and learning from corrections.
> - **Quest** ([defined in Quest AI Runner](../../../esoi/SPECS.md#quest-ai-runner)): The app where a person keeps what they are working toward, with its goals, habits, notes and tasks.
> - **A quest** ([defined in Quest AI Runner](../../../esoi/SPECS.md#quest-ai-runner)): One thing a person is working toward in Quest, with everything recorded about it.
> - **Representative** ([defined in Quest AI Runner](../../../esoi/SPECS.md#quest-ai-runner)): The AI character that answers for a person or a team in Quest.

## Problems

### prob-records-too-large-to-read

<!-- esoi-base: name=a8d766d1 description=90207606 who_has_it=1706c690 significance=8d6c4b60 impediment=54b2d63c workarounds=724cecf8 solution_ids=89e4142a ideal_ids=dfd19013 parent_problem_ids=4421a273 -->

**Name:** Records Too Large To Read Whole

**Description:** A step that needs something from hundreds of the person's records either puts them all in one prompt, which costs more with every entry and buries what matters, or reads a few and misses the rest, and nothing says which record a statement rests on.

**Who has it:** Anyone whose notes, insights and logs have grown past what one prompt holds, and every step of Quest AI that is asked something those records answer.

**Significance:** A statement that cannot be traced to a record cannot be checked, and a cost that grows with the person's history makes the people with the most to draw on the most expensive to help.

**Impediment:** What bears on a need is not known until the records are read, a model that summarizes can invent a citation, and the same records are asked about again and again with different needs.

**Workarounds:** Pasting everything into one prompt; keyword or vector search that returns a few records without reading the rest; one running summary of the collection that serves no particular need.

**Solution ids:**
- [digest-records-for-a-need](#digest-records-for-a-need) (Digest records for a need)

**Ideal ids:**
- [ideal-findings-traced-to-records](#ideal-findings-traced-to-records) (Findings Traced To Records)

**Parent problem ids:**
- [QP2](../../body/SPECS.md#qp2) (Help That Does Not Know The Person)

> Not filled in (add a line such as `**Context:** text` to fill one): Context, Constraints.

## Ideals

### ideal-findings-traced-to-records

<!-- esoi-base: name=1fe26b9b principle=d573893f state_description=87720b46 hints_of_measurement=d6aaf91e problem_ids=2ee1dc1d solution_ids=89e4142a parent_ideal_ids=4b361c2b -->

**Name:** Findings Traced To Records

**Principle:** What a step is told about the person's records is the part that bears on its need, and every statement names the record it rests on.

**State description:** Asking something of a thousand entries costs about what asking it of a few dozen does; the answer is a few lines, each pointing at records the person can open, and a record that could not be read is said to be unread.

**Hints of measurement:** Cited ids are exactly the expected ones, no prompt passes its cap, an unchanged group costs no second read, and a failed group is reported without failing the call.

**Problem ids:**
- [prob-records-too-large-to-read](#prob-records-too-large-to-read) (Records Too Large To Read Whole)

**Solution ids:**
- [digest-records-for-a-need](#digest-records-for-a-need) (Digest records for a need)

**Parent ideal ids:**
- [QI2](../../body/SPECS.md#qi2) (Personally Grounded Help)

## Solutions

> **Solutions of this intent at a glance** (generated)
>
> - [surface-useful-information-unasked](#surface-useful-information-unasked) Chosen now: [Atomic File Prediction Store](intuition/SPECS.md#surface-useful-information-unaskedfile) (it is the one selected).
> - [propose-cards-from-files](#propose-cards-from-files) Chosen now: [QAR Topic Bootstrap](cards_from_files/SPECS.md#propose-cards-from-filesqar_topic_bootstrap) (it is the one selected). [Bootstrap Guards against Re-Import](#propose-cards-from-filesbootstrap_guards) is a challenger at offline.
> - [choose-the-context](#choose-the-context): Composes the lane's context assembler, the resolver that follows a card's pointer to current text, the one ranking over cards and specification records, and the meaning index, each handed in as a seat and built on first use; a request that brings source groups is handed to digest-records-for-a-need. Chosen now: [Chosen Context](context_retriever/SPECS.md#context_retriever) (it is the one selected and the metric determines it best, 4 of 4 in 2 runs of 2 cases).
> - [digest-records-for-a-need](#digest-records-for-a-need): One cheap-tier sub-analysis per window of one source group returns the findings that bear on the need with the ids they rest on; an id not in the window is dropped in code; the reduce step is code; digests are cached under the need, the background and the window's content. Chosen now: [Digest by Need (Sub-Analyses over Source Groups)](#digest-records-for-a-needdigest_by_need) (it is the one selected and the metric determines it best, 3 of 3 cases).
> - [offer-steps-that-similar-requests-needed](#offer-steps-that-similar-requests-needed) No implementation is selected yet.

### surface-useful-information-unasked

<!-- esoi-base: name=9a9db73c metric_ids=9d05281a implementations=f42a48b8 interface_name=bcabb341 selected=3b9c358f adopts=8fbedac9 -->

> Chosen now: [Atomic File Prediction Store](intuition/SPECS.md#surface-useful-information-unaskedfile) (it is the one selected).

**Name:** Surface useful information unasked

**Approach:**

**Purpose:**

**Description:**

**Measures of success:**

**Milestones:**

**Metric ids:**
- [metric-persist-predictions](../higher_mind/objectives/SPECS.md#metric-for-surface-useful-information-unasked)

**Implementations:**
- [file](intuition/SPECS.md#surface-useful-information-unaskedfile) (Atomic File Prediction Store)
- [memory_store](#surface-useful-information-unaskedmemory_store) (In-Memory Reference Store)

**Interface name:** PredictionStore

**Selected:** [file](intuition/SPECS.md#surface-useful-information-unaskedfile) (Atomic File Prediction Store)

**Adopts:** @hub/surface-useful-information-unasked

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Out of scope:** text` to fill one): Out of scope, Knowledge, Tags, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Specializes, Problem ids, Ideal ids, Authoritative metric id.

### propose-cards-from-files

<!-- esoi-base: name=f7ab021f usage_notes=ba7fd0b4 metric_ids=6aa289ed implementations=34973afb interface_name=e61486f9 selected=bf59d077 authoritative_metric_id=8eb822ab adopts=5652bd15 -->

> Chosen now: [QAR Topic Bootstrap](cards_from_files/SPECS.md#propose-cards-from-filesqar_topic_bootstrap) (it is the one selected). [Bootstrap Guards against Re-Import](#propose-cards-from-filesbootstrap_guards) is a challenger at offline.

**Name:** Propose cards from files

**Approach:**

**Purpose:**

**Description:**

**Measures of success:**

**Milestones:**

**Usage notes:** Volume guard (index_llm_guard.py): a pass with over 3000 files to analyse or over 3000 stored cards skips every model stage, warns once and writes llm_stages_skipped.json; otherwise at most 300 new files and 100 stale cards go to the model per run, the rest carry over (QAR_INDEX_LLM_MAX_FILES, QAR_INDEX_LLM_MAX_CARDS, QAR_INDEX_MAX_NEW_FILES_PER_RUN, QAR_INDEX_MAX_STALE_CARDS_PER_RUN).

**Metric ids:**
- [metric-bound-card-growth](#metric-for-propose-cards-from-files-bound-card-growth)
- [metric-choose-what-to-index](#metric-for-propose-cards-from-files-choose-what-to-index)
- [metric-label-context-cards](#metric-for-propose-cards-from-files-label-context-cards)

**Implementations:**
- [fast_model_labels](cards_from_files/SPECS.md#propose-cards-from-filesfast_model_labels) (Fast-Tier Model Writes Metadata and Categories (Today))
- [qar_topic_bootstrap](cards_from_files/SPECS.md#propose-cards-from-filesqar_topic_bootstrap) (QAR Topic Bootstrap)
- [no_cleanup](#propose-cards-from-filesno_cleanup) (Copy Mode with No Guard)
- [bootstrap_guards](#propose-cards-from-filesbootstrap_guards) (Bootstrap Guards against Re-Import)
- [risk_gate](#propose-cards-from-filesrisk_gate) (Risk-Gated Folder Review)
- [review_only](#propose-cards-from-filesreview_only) (Model-Judged Folder Review Before the Gate)
- [index_everything](#propose-cards-from-filesindex_everything) (Index Everything (Broken Baseline))
- [path_rules](#propose-cards-from-filespath_rules) (Path and Title Rules, No Model Call (Floor, Proposed))

**Interface name:** CardBuilding;FolderGate

**Selected:** [qar_topic_bootstrap](cards_from_files/SPECS.md#propose-cards-from-filesqar_topic_bootstrap) (QAR Topic Bootstrap)

**Authoritative metric id:** [metric-bound-card-growth](#metric-for-propose-cards-from-files-bound-card-growth)

**Adopts:** @hub/propose-cards-from-files

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Out of scope:** text` to fill one): Out of scope, Knowledge, Tags, Parameters, Inputs, Outputs, Effects, Application question, Specializes, Problem ids, Ideal ids.

### choose-the-context

<!-- esoi-base: name=3880248c approach=adf2668c purpose=c4295f0f description=e2f8aad6 out_of_scope=1533416c measures_of_success=1619fdc7 milestones=90ce538e knowledge=c0f64557 parameters=4fb835ed inputs=0da01f68 outputs=75cf6604 effects=46d4b569 usage_notes=792e2801 application_question=faaa6d51 problem_ids=4421a273 ideal_ids=4b361c2b metric_ids=b74a3968 implementations=3cb18a44 interface_name=58683a5f selected=3cb18a44 authoritative_metric_id=cdd87dc1 milestones_sentence=27fb7007 -->

> Chosen now: [Chosen Context](context_retriever/SPECS.md#context_retriever) (it is the one selected and the metric determines it best, 4 of 4 in 2 runs of 2 cases).

**Name:** Choose the context

**Approach:** Composes the lane's context assembler, the resolver that follows a card's pointer to current text, the one ranking over cards and specification records, and the meaning index, each handed in as a seat and built on first use; a request that brings source groups is handed to digest-records-for-a-need.

**Purpose:** Gives the planner the right material at little cost, so a run starts grounded in the person's own knowledge without re-discovering it.

**Description:** A run starts grounded in the cards the request concerns.

**Out of scope:** Reading a large body of records for one need (digest-records-for-a-need), keeping and refreshing the cards themselves (Subconscious), ranking which cards a request needs (retrieve-context-within-a-token-budget does that), and acting on what was chosen.

**Measures of success:** The context chosen for a request is the material it concerns; a reference resolves to current text; nothing is added before the reply.

**Milestones:**
- area-arm-context [metric=metric-choose-the-context@tier-3]
  - **Sentence:** The area arm context_retriever hands each line to the member that owns it, with no change to what the lane's assembler returns.

**Knowledge:** The area existed as four solutions the library reached through the lane's configuration; the specification owner asked (2026-11-04) that it be a top-level solution built the way the other areas are, so the hierarchy matches the code.;Owner feedback, said 3 times (2026-04-11, 2026-04-13 twice): a classifier names which collections a request needs and only those parts of the schema and tool documentation go into the prompt, kept very short in tokens but with every function parameter present, so the context is not large. If a run finds mid-way that it needs another collection, that collection's schema must be reachable then. The classifier assumes data functions exist for anything the person refers to (insights, quests, collections, goals, habits) and fetches it instead of asking the person to supply it;Owner feedback, said once (2026-10-23): fewer context cards per request, so that the runner does not spend many model calls on context;Owner feedback, said once (2026-11-16): a prompt is not expected to hold complete files. The context-gathering module decides which text reaches a prompt, using a representative part of that prompt as its input

**Parameters:** assembler_choice (which assembler the lane runs and how its stores are built, set by the lane's configuration)

**Inputs:** request_and_stores (a request's text and the lane's stores)

**Outputs:** context_result (the assembled context, the ids of the cards it drew on, a resolved reference, a ranked list of cards and records, or the cards nearest a query by meaning)

**Effects:** reads_only (reads only; no writes)

**Usage notes:** Selected today: context_retriever.

**Application question:** What stores of your own knowledge may your assistant draw from?

**Problem ids:**
- [QP2](../../body/SPECS.md#qp2) (Help That Does Not Know The Person)

**Ideal ids:**
- [QI2](../../body/SPECS.md#qi2) (Personally Grounded Help)

**Metric ids:**
- [metric-choose-the-context](../SPECS.md#metric-for-choose-the-context)
- [metric-index-by-meaning](context_retriever/SPECS.md#metric-for-choose-the-context-index-by-meaning)
- [metric-spec-selection](../critical_thinking/esoi_application/SPECS.md#metric-for-choose-the-context-spec-selection)
- [metric-search-cards-and-specs](context_retriever/SPECS.md#metric-for-choose-the-context-search-cards-and-specs)

**Implementations:**
- [context_retriever](context_retriever/SPECS.md#context_retriever) (Chosen Context)

**Interface name:** ContextChoosing

**Selected:** [context_retriever](context_retriever/SPECS.md#context_retriever) (Chosen Context)

**Authoritative metric id:** [metric-choose-the-context](../SPECS.md#metric-for-choose-the-context)

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Tags:** text` to fill one): Tags, Specializes, Adopts.

### digest-records-for-a-need

<!-- esoi-base: name=663aae86 approach=4dc91ac4 purpose=b65e96c6 description=fe437f5d out_of_scope=43280c58 measures_of_success=ffb589e9 milestones=5e0fdd57 knowledge=a7f3178e parameters=3cba1a6f inputs=876ab96b outputs=0f8531e7 effects=a877ac46 usage_notes=a1301c6b problem_ids=2ee1dc1d ideal_ids=dfd19013 metric_ids=eeabad2f implementations=d6b4cc39 interface_name=9df40770 selected=91ee61eb authoritative_metric_id=eeabad2f milestones_sentence=9cd1df8c -->

> Chosen now: [Digest by Need (Sub-Analyses over Source Groups)](#digest-records-for-a-needdigest_by_need) (it is the one selected and the metric determines it best, 3 of 3 cases).

**Name:** Digest records for a need

**Approach:** One cheap-tier sub-analysis per window of one source group returns the findings that bear on the need with the ids they rest on; an id not in the window is dropped in code; the reduce step is code; digests are cached under the need, the background and the window's content.

**Purpose:** Lets a step that needs something from hundreds of records read all of them without a prompt that holds them, so cost and prompt size stay bounded and every finding can be traced to a record the person can open.

**Description:** A need over a large body of the person's records reaches the planner as a few cited findings.

**Out of scope:** Choosing which cards a request reads (choose-the-context), ranking cards (retrieve-context-within-a-token-budget), building the source groups (the host that owns the records), and any claim a record does not support.

**Measures of success:** The ids cited are the ones the need rests on, no prompt passes its cap, an unchanged group costs nothing the second time, and a group that cannot be read is reported without failing the call.

**Milestones:**
- selected-arm-digest [metric=metric-digest-by-need@tier-3]
  - **Sentence:** The selected arm digest_by_need passes the offline cases (citations exact, caps held, second read free, a failed group reported).
- real-body-digested [metric=metric-digest-by-need@tier-3]
  - **Sentence:** One real body digested by a real cheap model and hand-read, run only by decision under the metric run policy.

**Knowledge:** It began (2026-11-09) as an arm of choose-the-context that a host had to pin by name, which showed its purpose differs from the arms beside it (those pick cards, this reads records for a need); it is a nested Subconscious solution so the host calls one line and the selected arm answers.;Owner feedback (2026-12-26): what a person told the AI is found by what it bears on, with no age limit on where it comes from. A window of recent days is no memory: a fixed one of 14 days, and then of 90, forgot a money limit that the person had named, and the advice went against it. Everything a person wrote (chats, notes, logs) is a candidate for each request; only the bound on what a prompt holds stays.

**Parameters:** sizes_and_concurrency (window, record and finding sizes, the number of sub-analyses per call and the concurrency, each overridable by name in meta)

**Inputs:** need (the need as text), meta (in meta, the source groups, the background and any cap)

**Outputs:** findings (the cited findings), source_ids (the ids they rest on with their titles), group_status (the status of every group)

**Effects:** fast_tier_calls (model calls on the fast tier only for groups not already cached; reads only otherwise)

**Usage notes:** Selected today: digest_by_need. Reached with quest_ai_runner.run('digest-records-for-a-need', ...); a model caller is provided by the host.

**Problem ids:**
- [prob-records-too-large-to-read](#prob-records-too-large-to-read) (Records Too Large To Read Whole)

**Ideal ids:**
- [ideal-findings-traced-to-records](#ideal-findings-traced-to-records) (Findings Traced To Records)

**Metric ids:**
- [metric-digest-by-need](../SPECS.md#metric-for-digest-records-for-a-need)

**Implementations:**
- [digest_by_need](#digest-records-for-a-needdigest_by_need) (Digest by Need (Sub-Analyses over Source Groups))
- [whole_collection](#digest-records-for-a-needwhole_collection) (Whole Collection in One Prompt (Broken Baseline))

**Interface name:** NeedDigesting

**Selected:** [digest_by_need](#digest-records-for-a-needdigest_by_need) (Digest by Need (Sub-Analyses over Source Groups))

**Authoritative metric id:** [metric-digest-by-need](../SPECS.md#metric-for-digest-records-for-a-need)

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Tags:** text` to fill one): Tags, Application question, Specializes, Adopts.

### offer-steps-that-similar-requests-needed

<!-- esoi-base: name=036a6589 milestones=0eedd966 metric_ids=300dbf3c implementations=b1aa4312 interface_name=d7707a07 authoritative_metric_id=300dbf3c adopts=67fd0c3e milestones_sentence=1714e324 -->

> No implementation is selected yet.
> - Ruled out: Quest Turn Reads Ahead, because: The old request loop is removed and the request flow reads no practiced steps ahead. Last commit holding this code: fadee15a21e828bd4f9692a5184be5aca2207b3a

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
- [metric-quest-reads-ready](neural_pathways/SPECS.md#metric-for-offer-steps-that-similar-requests-needed)

**Implementations:**
- [quest_turn](neural_pathways/SPECS.md#offer-steps-that-similar-requests-neededquest_turn) (Quest Turn Reads Ahead)

**Interface name:** Pathing

**Authoritative metric id:** [metric-quest-reads-ready](neural_pathways/SPECS.md#metric-for-offer-steps-that-similar-requests-needed)

**Adopts:** @hub/offer-steps-that-similar-requests-needed

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Out of scope:** text` to fill one): Out of scope, Knowledge, Tags, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Specializes, Problem ids, Ideal ids, Selected.

## Implementations

### surface-useful-information-unasked:memory_store

<!-- esoi-base: name=9b761ce3 description=2a1e65af advantages=85ac7fa8 disadvantages=f4dd3205 artifacts=150df131 solution_id=9a33735c uses_solution_ids=61eb08a5 -->

**Name:** In-Memory Reference Store

**Description:** Satisfies the same port with plain dictionaries, giving a reference a consumer with its own database can match.

**Advantages:** Trivial and fast, useful as a contract reference and in tests.

**Disadvantages:** Keeps nothing across store objects, so it fails the restart scenario by design and is not suitable for production. The in-memory reference fails the restart scenario by design.

**Artifacts:**
- [evaluation/components/persist_predictions/impls/memory_store.py](../../../evaluation/components/persist_predictions/impls/memory_store.py)

**Solution id:** [surface-useful-information-unasked](#surface-useful-information-unasked) (Surface useful information unasked)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.

### propose-cards-from-files:no_cleanup

<!-- esoi-base: name=d5fe0c29 description=2876bb50 advantages=76864cd9 disadvantages=a5ccca86 artifacts=dffddaac solution_id=23515b21 uses_solution_ids=61eb08a5 -->

**Name:** Copy Mode with No Guard

**Description:** The floor for prevention: nothing holds the store, so every namespaced copy a bootstrap pass adds stays in the index. Measured by the card_growth no_cleanup arm, which leaves an inflated store as copy mode left it.

**Advantages:** Costs nothing and refuses nothing: the floor a growth guard must beat.

**Disadvantages:** Grows with every re-import pass; duplicates crowd the view, and every copy is fingerprinted and embedded again.

**Artifacts:**
- [evaluation/components/card_growth/impls/no_cleanup.py](../../../evaluation/components/card_growth/impls/no_cleanup.py)

**Solution id:** [propose-cards-from-files](#propose-cards-from-files) (Propose cards from files)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.

### propose-cards-from-files:bootstrap_guards

<!-- esoi-base: name=11d8c95b description=77559a1d advantages=782e21c0 disadvantages=0c80aac2 artifacts=b0b320fb solution_id=23515b21 uses_solution_ids=61eb08a5 -->

**Name:** Bootstrap Guards against Re-Import

**Description:** Committed on 2026-10-22 in the library itself (commit 3a59e57, with the review fixes of commits a1fff6f, 2b8e379 and ac61f64): a copy's id is made of its origin, so it cannot grow by hop and a store never imports its own cards; a store is never its own import source; every repository write refuses an id that repeats a namespace segment or is a vector point id; indexing under a root other than the store's recorded one is refused; a copy pinning the same files as a card the store holds is not kept; and the card limit (adapters/card_limit.py, QAR_MAX_CARDS, 1000 by default, 0 removes it) refuses new derived cards at the limit and announces it. The limit never trims by itself. On a local folder a new learned or quest card at the limit moves the coldest derived card into _quarantine/limit; on the Quest backend and Qdrant a learned card is admitted over the limit, because it cannot be rebuilt from the files and making room would delete shared data, while a new bootstrap card is refused, and the notice says both. The notice leads with the tidy command (repair-a-card-store) and names raising QAR_MAX_CARDS second. The card_store_growth arm builds stores through repeated passes with these guards; the card_growth arm opens an inflated store as the runner opens it, so its score on that component also includes the runner's tidy at open (repair-a-card-store:local_folder_tidy), with the self_heal setting read from config_assembler.py.

**Advantages:** Stops compounding at its cause, on every backend, with no operator step; a refused write is logged as an error naming the id; the limit never deletes and always says what fills the store and how to change it; on a backend it never removes shared data to make room.

**Disadvantages:** A store above its limit stays there until it is repaired (repair-a-card-store): the limit refuses, it does not trim, and on a backend learned cards keep arriving over it. Growth paths found by two reviews on 2026-10-22 and still open in committed code: copy mode is still the default (QAR_CARD_MOUNT, card_store_mounts.mount_mode_from_env); two stores keep their own folder reviews, which can disagree on the same folder with nothing reconciling them; and moving a card out leaves its vector point behind, which only context migrate-imports --prune-points removes. Closed since the reviews: what may never be moved is one definition (card_origin.protection, commit a1fff6f); a copy someone added to joins its replacement before it is retired (commit 2b8e379); one risk gate (context_risk_gate.folder_gate, commit ac61f64) is asked by every card source; and its copy-of-self signal now also flags a snapshot folder with no card store of its own (commit d00777b).

**Artifacts:**
- [evaluation/components/card_growth/impls/bootstrap_guards.py](../../../evaluation/components/card_growth/impls/bootstrap_guards.py)

**Solution id:** [propose-cards-from-files](#propose-cards-from-files) (Propose cards from files)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.

### propose-cards-from-files:risk_gate

<!-- esoi-base: name=3046a8ce description=240b7bbe advantages=0c98bc18 disadvantages=6807eb83 artifacts=e2b7654d solution_id=23515b21 uses_solution_ids=61eb08a5 -->

**Name:** Risk-Gated Folder Review

**Description:** Committed in the library (adapters/context_risk_gate.py, commit ac61f64; the arm calls folder_gate unchanged). One cheap walk gathers structural signals with no model: three or more card stores under one folder, a series of three or more sibling folders named like dates, timestamps or versions that share one child structure, and a very large folder. A folder with a signal is always put to the folder review, below the file-count floor too, with the signal in the prompt; the verdict is cached in folder_review.json with source risk_signal and stays human-editable. When the review cannot run, a folder with a stores or series signal is not indexed, not entered, and no store beneath it is imported or mounted, with one warning naming the override. Ancestor stores in a series of copies are ignored the same way. Every card source asks this one function, and everything without a signal keeps the review as it was. A copy of the corpus itself is flagged by its copy-of-self signal (the same store id, the same recorded root, or a folder that repeats most of the root's top-level folders); since commit d00777b that layout test is asked of every folder the walk meets, so a snapshot folder with no card store of its own is flagged too, put to the review whatever the corpus size, and turned away when the review cannot run. The gate runs during bootstrap and backfill with nobody watching, so its fail-closed verdicts are the only check before a card source reads.

**Advantages:** Keeps a snapshot series out whether or not a model is available, at the cost of one batched review call for the flagged folders; one answer for every card source; the legitimate nested store and ordinary folders are untouched; a person overrides it in the same file as every other verdict.

**Disadvantages:** Open weaknesses: two stores keep their own folder_review.json, which can disagree on the same folder with nothing reconciling them; the large-folder signal never blocks by itself, so a huge folder with no copies is read in full when the review cannot run; a reviewer or person answering index is obeyed, so a wrong model verdict lets the series in; and it has not been run over a real backups folder of 155 stores, only over the fixture. A copy that repeats too few of the root's top-level folders, alone and with no date or version in its name, still carries no signal and is read when the review cannot run.

**Artifacts:**
- [evaluation/components/choose_what_to_index/impls/risk_gate.py](../../../evaluation/components/choose_what_to_index/impls/risk_gate.py)

**Solution id:** [propose-cards-from-files](#propose-cards-from-files) (Propose cards from files)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.

### propose-cards-from-files:review_only

<!-- esoi-base: name=141dafc0 description=40a823e3 advantages=04ed8e16 disadvantages=d6d41836 artifacts=671d39d9 solution_id=23515b21 uses_solution_ids=61eb08a5 -->

**Name:** Model-Judged Folder Review Before the Gate

**Description:** The folder review as it was before the risk gate (review_corpus with no risk signals, still reachable as _folder_review): below a floor of 2,000 indexable files nothing is judged; above it the nested-repository and duplicate-tree safeguards run without a model, then batched model calls judge folders shallow first and open up only large kept or mixed ones, with verdicts cached in folder_review.json. If the review is off, has no provider or fails, nothing is excluded.

**Advantages:** Cheap: a few batched calls per corpus, per folder not per file; keeps an unreviewable ordinary corpus fully indexed; a correct model above the floor keeps the snapshots out.

**Disadvantages:** Fails open exactly where the risk is: with no model, the review switched off or a failed call, every snapshot store is imported or mounted and every snapshot is walked; below the floor the snapshots are never even asked about; and it decides only for the file walk's ordinary folders, so nothing names a series of copies as the reason.

**Artifacts:**
- [evaluation/components/choose_what_to_index/impls/review_only.py](../../../evaluation/components/choose_what_to_index/impls/review_only.py)

**Solution id:** [propose-cards-from-files](#propose-cards-from-files) (Propose cards from files)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.

### propose-cards-from-files:index_everything

<!-- esoi-base: name=5ea79171 description=66daedc9 advantages=1aefe362 disadvantages=b0cc05f0 artifacts=150f23b4 solution_id=23515b21 uses_solution_ids=61eb08a5 -->

**Name:** Index Everything (Broken Baseline)

**Description:** No folder decision: extension filtering and the skip list only, so every folder is walked and every card store found is imported or mounted.

**Advantages:** No model call and no rule to get wrong; nothing real is ever left out.

**Disadvantages:** Every snapshot of a backups folder becomes cards, imports or mounts, which is the incident itself; kept only as the floor the cases must fail.

**Artifacts:**
- [evaluation/components/choose_what_to_index/broken/index_everything.py](../../../evaluation/components/choose_what_to_index/broken/index_everything.py)

**Solution id:** [propose-cards-from-files](#propose-cards-from-files) (Propose cards from files)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.

### propose-cards-from-files:path_rules

<!-- esoi-base: name=21e38bb8 description=537432e3 advantages=9d07935f disadvantages=0bb61673 artifacts=bcdb33a2 solution_id=23515b21 uses_solution_ids=61eb08a5 -->

**Name:** Path and Title Rules, No Model Call (Floor, Proposed)

**Description:** Proposed. Metadata comes from the card's own title and sources; files are placed by path prefix.

**Advantages:** No cost, deterministic.

**Disadvantages:** Misses meaning that is not in the path; not built.

**Artifacts:**
- [evaluation/components/label_context_cards/impls/path_rules.py](../../../evaluation/components/label_context_cards/impls/path_rules.py)

**Solution id:** [propose-cards-from-files](#propose-cards-from-files) (Propose cards from files)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.

### digest-records-for-a-need:digest_by_need

<!-- esoi-base: name=4b32960b description=b3eecd14 advantages=328cea1d disadvantages=54af0701 artifacts=f9266f7e solution_id=89e4142a uses_solution_ids=2dd1a8e3 -->

**Name:** Digest by Need (Sub-Analyses over Source Groups)

**Description:** Reads a large body of records one source group at a time for one need. Each window of one group goes to a cheap-tier sub-analysis that returns the findings bearing on the need with the ids it rests on (an id not in the window is dropped in code); the reduce step is code (findings merged by group id, clipped to a cap). Digests are cached under the need, the background and the window's content, so an unchanged window is never read again and another need makes another digest. Windows, concurrency and the number of sub-analyses per call are capped; a group that cannot be read or answered is reported failed or skipped with its reason; a body small enough to read whole is handed on as it is. The engine is the hub's (hubofhubs.api.digest_by_need); each sub-analysis asks the hub's prompt solution find-what-records-say-about-a-need, formed from its record, so QAR holds no wording of it.

**Advantages:** A prompt never holds a whole collection, so cost and prompt size stay bounded however many entries there are; every finding cites records the person can open; an unchanged group costs nothing on the next call or for another step that shares the need; a failure is visible in the coverage and never fails the call; Quest-free, so any host supplies its records as source groups.

**Disadvantages:** Spends one cheap-tier call per window on a first read of a large body; a finding is only as good as the cheap model that wrote it (ids are checked in code, wording is not); a record beyond the per-group cap is not read; not selected by default because it needs a host to supply source groups, and no live measurement has been run (the offline metric uses a stub model).

**Artifacts:**
- [quest_ai_runner/intelligence/subconscious/digest_by_need.py](digest_by_need.py)
- [quest_ai_runner/intelligence/subconscious/told_before.py](told_before.py)

**Solution id:** [digest-records-for-a-need](#digest-records-for-a-need) (Digest records for a need)

**Uses solution ids:**
- [call-a-vendors-model](../../world/model_plumbing/SPECS.md#call-a-vendors-model) (Call a vendor's model)
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.

### digest-records-for-a-need:whole_collection

<!-- esoi-base: name=fc2b5095 description=29b599d5 advantages=04b37d42 disadvantages=233d9eb1 artifacts=a67c4445 solution_id=89e4142a uses_solution_ids=61eb08a5 -->

**Name:** Whole Collection in One Prompt (Broken Baseline)

**Description:** Every record of every group goes into one prompt for the need: no sub-analysis, no citations checked, no cache.

**Advantages:** No model-side logic to get wrong; the floor a digest must beat.

**Disadvantages:** The prompt grows with the collection, cost is paid again on every call, and nothing says which record a statement rests on.

**Artifacts:**
- [evaluation/components/digest_by_need/broken/whole_collection.py](../../../evaluation/components/digest_by_need/broken/whole_collection.py)

**Solution id:** [digest-records-for-a-need](#digest-records-for-a-need) (Digest records for a need)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.

## Metrics

### Metric for Persist cards

<!-- esoi-base: purpose=89d29169 cascading_conditionals=2b4e5f28 formula=99ce181c cascading_conditionals_when=879bd4f1 solution_ids=2d0cdb74 measuring_solution_ids=ef3edf3e command=0a7d8e91 parent_metric_ids=339a1e74 -->

**Metric id:** metric-persist-cards · **Measures:** [persist-cards](../../body/internal_context/SPECS.md#persist-cards)

**Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness))
> - **scripted-check** ([scripted-check](../../self/measuring_methods/SPECS.md#scripted-check))

**Purpose:** The pass rate, passed cases out of cases run, of the live implementation on the rule's cases, recorded as a row of the results file pinned to the commit and the cases hash; a rule holds or does not, so the implementations are never ranked and a deliberately broken baseline must fail the same cases. Cannot see: A Qdrant server and the live Quest API are not driven, and the fake follows the documented contract.

**Cascading conditionals:**
- idea [kind=idea | scale=default | tier=1]
  - **When:** a new alternative is described: rate its description on the five questions of the scale before it is built
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When:** the quest_api offline arm of persist_cards runs the whole case set with no model call
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When:** a single real case runs end to end and is hand-read: esoi run persist_cards --impl filesystem --only PCD-001 --max-calls 0

**Solution ids:**
- [persist-cards](../../body/internal_context/SPECS.md#persist-cards) (Persist cards)

**Measuring solution ids:**
- [measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)
- [scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)

**Command:** esoi run persist_cards --impl quest_api

**Parent metric ids:**
- [metric-repair-a-card-store](#metric-for-store-and-find-cards-repair-a-card-store)
- [metric-act-as-the-body](../../body/SPECS.md#metric-for-state-an-account-as-it-is-now)
- [metric-hold-the-long-view](../SPECS.md#metric-for-work-from-the-persons-quests)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Expiration, Parameters, Ideal ids.

### Metric for Store and find cards (detect-stale-cards)

<!-- esoi-base: purpose=102dc271 cascading_conditionals=2b4e5f28 formula=16033b7b cascading_conditionals_when=0b7e65ec solution_ids=7fdda0d1 measuring_solution_ids=cd4c6f6b command=1e13bc7d parent_metric_ids=5eac7e06 -->

**Metric id:** metric-detect-stale-cards · **Measures:** [store-and-find-cards](../../body/internal_context/SPECS.md#store-and-find-cards)

**Formula:** [(measurement-harness, 0.5), (labelled-answer-check, 0.5)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness))
> - **labelled-answer-check** ([labelled-answer-check](../../self/measuring_methods/SPECS.md#labelled-answer-check))

**Purpose:** The pass rate, passed cases out of cases run, of each implementation on the same cases, with the recorded cost as the tie-break; each run is one row of the results file pinned to the commit and the cases hash, and the leaderboard compares rows only when the hash matches. Cannot see: An edit that restores the mtime and size is trusted as unchanged, a deliberate speed trade for the mtime fast path.

**Cascading conditionals:**
- idea [kind=idea | scale=default | tier=1]
  - **When:** a new alternative is described: rate its description on the five questions of the scale before it is built
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When:** the store_sha256 offline arm of staleness runs the whole case set with no model call
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When:** a single real case runs end to end and is hand-read: esoi run staleness --impl store_sha256 --only STL-001 --max-calls 0

**Solution ids:**
- [store-and-find-cards](../../body/internal_context/SPECS.md#store-and-find-cards) (Store and find cards)

**Measuring solution ids:**
- [measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)
- [labelled-answer-check](../../self/measuring_methods/SPECS.md#labelled-answer-check)

**Command:** esoi run staleness --impl store_sha256

**Parent metric ids:**
- [metric-admit-to-the-mind](../SPECS.md#metric-for-prepare-information-for-the-mind)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Expiration, Parameters, Ideal ids.

### Metric for Cache cards

<!-- esoi-base: purpose=5da8840b cascading_conditionals=4a64665a formula=99ce181c cascading_conditionals_when=12968e33 solution_ids=d84d78bf measuring_solution_ids=ef3edf3e command=e9de3752 parent_metric_ids=5eac7e06 -->

**Metric id:** metric-cache-cards · **Measures:** [cache-cards](../../../esoi/transitional-hub-parts/SPECS.md#cache-cards)

**Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness))
> - **scripted-check** ([scripted-check](../../self/measuring_methods/SPECS.md#scripted-check))

**Purpose:** The pass rate, passed cases out of cases run, of each implementation on the same cases, with the recorded cost as the tie-break; each run is one row of the results file pinned to the commit and the cases hash, and the leaderboard compares rows only when the hash matches. Cannot see: The shipped null cache and an in-process double lose the listing and the outbox, and the file cache is single-host, so a card backend shared by several hosts has no shared cache.

**Cascading conditionals:**
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When:** the file_cache offline arm of cache_cards runs the whole case set with no model call

**Solution ids:**
- [cache-cards](../../../esoi/transitional-hub-parts/SPECS.md#cache-cards) (Cache cards)

**Measuring solution ids:**
- [measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)
- [scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)

**Command:** esoi run cache_cards --impl file_cache

**Parent metric ids:**
- [metric-admit-to-the-mind](../SPECS.md#metric-for-prepare-information-for-the-mind)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Expiration, Parameters, Ideal ids.

### Metric for Store and find cards (repair-a-card-store)

<!-- esoi-base: purpose=de427430 cascading_conditionals=4a64665a formula=99ce181c cascading_conditionals_when=1c94d07e solution_ids=7fdda0d1 measuring_solution_ids=ef3edf3e command=8f9db654 parent_metric_ids=5eac7e06 -->

**Metric id:** metric-repair-a-card-store · **Measures:** [store-and-find-cards](../../body/internal_context/SPECS.md#store-and-find-cards)

**Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness))
> - **scripted-check** ([scripted-check](../../self/measuring_methods/SPECS.md#scripted-check))

**Purpose:** Per case: cards before and after, distinct groups, cards per group, duplicate share, groups lost, whether the cards a repair must leave alone remain and whether a run's note is still held; a case passes with one card per group, no group lost, every protected card kept and the note kept. One row per arm per run in the results log pinned to the commit and the cases hash, with no model call.

**Cascading conditionals:**
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When:** the repository_tidy offline arm of card_growth runs the whole case set with no model call

**Solution ids:**
- [store-and-find-cards](../../body/internal_context/SPECS.md#store-and-find-cards) (Store and find cards)

**Measuring solution ids:**
- [measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)
- [scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)

**Command:** esoi run card_growth --impl repository_tidy; esoi run card_growth --impl quarantine_tool; esoi run card_growth --impl no_cleanup

**Parent metric ids:**
- [metric-admit-to-the-mind](../SPECS.md#metric-for-prepare-information-for-the-mind)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Expiration, Parameters, Ideal ids.

### Metric for Propose cards from files (bound-card-growth)

<!-- esoi-base: purpose=af02045b cascading_conditionals=4a64665a formula=99ce181c cascading_conditionals_when=9a71f85a solution_ids=23515b21 measuring_solution_ids=ef3edf3e command=8dd38619 parent_metric_ids=5eac7e06 -->

**Metric id:** metric-bound-card-growth · **Measures:** [propose-cards-from-files](#propose-cards-from-files)

**Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness))
> - **scripted-check** ([scripted-check](../../self/measuring_methods/SPECS.md#scripted-check))

**Purpose:** Per case: cards before and after, distinct groups, cards per group, duplicate share, groups lost, whether the cards that must be left alone remain and whether a run's note is still held; a card_growth case passes with one card per group, no group lost, every protected card kept and the note kept; a card_store_growth case passes when its stated invariant holds after the passes. One row per arm per run in the results log pinned to the commit and the cases hash, with no model call. The broken baseline is run by hand (esoi run card_growth --impl card_growth.broken.drop_every_import:build) because a metric command names arms under impls/ only.

**Cascading conditionals:**
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When:** the bootstrap_guards offline arm of card_growth runs the whole case set with no model call

**Solution ids:**
- [propose-cards-from-files](#propose-cards-from-files) (Propose cards from files)

**Measuring solution ids:**
- [measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)
- [scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)

**Command:** esoi run card_growth --impl bootstrap_guards; esoi run card_store_growth --impl live_store; esoi run card_growth --impl no_cleanup

**Parent metric ids:**
- [metric-admit-to-the-mind](../SPECS.md#metric-for-prepare-information-for-the-mind)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Expiration, Parameters, Ideal ids.

### Metric for Propose cards from files (choose-what-to-index)

<!-- esoi-base: purpose=0b9456ea cascading_conditionals=4a64665a formula=99ce181c cascading_conditionals_when=9554d416 solution_ids=23515b21 measuring_solution_ids=ef3edf3e command=1bb48897 parent_metric_ids=3c30cef4 -->

**Metric id:** metric-choose-what-to-index · **Measures:** [propose-cards-from-files](#propose-cards-from-files)

**Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness))
> - **scripted-check** ([scripted-check](../../self/measuring_methods/SPECS.md#scripted-check))

**Purpose:** Per case: cards imported or stores mounted from the series, snapshot folders the walk may enter, whether the nested store was taken in, whether the docs folder stayed indexed, and the folder review calls answered; a case passes when the series is kept out (or, under an index verdict, let in) and the nested store and docs are kept. One row per arm in the results log pinned to the commit and the cases hash, with no model call; the index-everything baseline is run by hand (esoi run choose_what_to_index --impl choose_what_to_index.broken.index_everything:build) because a metric command names arms under impls/ only. Cannot see: Not scored: whether a model judges a folder rightly. A lone snapshot is kept as a known gap.

**Cascading conditionals:**
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When:** the risk_gate offline arm of choose_what_to_index runs the whole case set with no model call

**Solution ids:**
- [propose-cards-from-files](#propose-cards-from-files) (Propose cards from files)

**Measuring solution ids:**
- [measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)
- [scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)

**Command:** esoi run choose_what_to_index --impl risk_gate; esoi run choose_what_to_index --impl review_only

**Parent metric ids:**
- [metric-repair-a-card-store](#metric-for-store-and-find-cards-repair-a-card-store)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Expiration, Parameters, Ideal ids.

### Metric for Propose cards from files (label-context-cards)

<!-- esoi-base: purpose=1c6d63b1 cascading_conditionals=59985653 formula=b802b04e cascading_conditionals_when=da536ff0 solution_ids=23515b21 measuring_solution_ids=df7138e5 command=789b44a6 parent_metric_ids=5eac7e06 -->

**Metric id:** metric-label-context-cards · **Measures:** [propose-cards-from-files](#propose-cards-from-files)

**Formula:** [(measurement-harness, 0.3333), (labelled-answer-check, 0.3333), (resource-metering, 0.3333)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness))
> - **labelled-answer-check** ([labelled-answer-check](../../self/measuring_methods/SPECS.md#labelled-answer-check))
> - **resource-metering** ([resource-metering](../../self/measuring_methods/SPECS.md#resource-metering))

**Purpose:** Per implementation on the same cases, with cost per use and time per use; one row per run pinned to the commit and the cases hash. NOT BUILT: unmeasured until its arm exists. Cannot see: Not built: no case set or arm exists yet. NOT BUILT: unmeasured until its arm exists. Labelled placement cases are small and written by hand; a live arm needs model calls and runs only by decision.

**Cascading conditionals:**
- idea [kind=idea | scale=default | tier=1]
  - **When:** a new alternative is described: rate its description on the five questions of the scale before it is built
- offline [sample=full | real=no | gate=competitive | tier=2]
  - **When:** the path_rules no-model floor arm of label_context_cards runs the whole case set with no model call, validating the cases and scorer before any model is paid for
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When:** a single real case runs end to end and is hand-read
- live [real=yes | max-age-days=90 | tier=4]
  - **When:** a person approved the spend under the metric run policy

**Solution ids:**
- [propose-cards-from-files](#propose-cards-from-files) (Propose cards from files)

**Measuring solution ids:**
- [measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)
- [labelled-answer-check](../../self/measuring_methods/SPECS.md#labelled-answer-check)
- [resource-metering](../../self/measuring_methods/SPECS.md#resource-metering)

**Command:** esoi run label_context_cards --impl fast_model_labels

**Parent metric ids:**
- [metric-admit-to-the-mind](../SPECS.md#metric-for-prepare-information-for-the-mind)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Expiration, Parameters, Ideal ids.
