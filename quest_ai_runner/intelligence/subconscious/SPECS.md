# Specifications of subconscious

**Subconscious**
*Generated from the CSV files in this folder by `esoi check --write-docs` (or `esoi specs pages`). You may edit the fields below, here on GitHub or in an editor: write each field as `**Name**: text`, a list as bullets, a new specification as a `### new` heading with its fields under the kind it belongs to. A field written by a person carries `[human]` inside its bold name (generated; leave it as it is). Then run `esoi specs apply`, which writes your changes into the CSV files; `esoi check` reports a page with changes not yet applied. Lines that start with `>` are generated and are not read back.*

**Go to**: [Overview of this folder](README.md) · Parent intent: [Intelligence](../SPECS.md#intelligence)

**Sub-intents**:
- [context_retriever](context_retriever/SPECS.md#context_retriever) (Chosen Context)

## Intent

### subconscious

<!-- esoi-base: name=c68a7a2d vision_statement=b2ff526e implements=f1229e8e opportunities=22c04b00 uses_solution_ids=71e31faa artifacts=76f66719 description=2f38fad2 advantages=6912de37 disadvantages=0e15271c solution_coherence=822f751e -->

**Name**: Subconscious

**Vision statement**: The right part of a person's own knowledge is already in mind when they ask.

**Implements**: [the-subconscious](../SPECS.md#the-subconscious) (Subconscious)

**Opportunities**: The cards a person's work leaves behind are copies of what lives elsewhere, so the store itself raises questions the parent solution does not ask: when a card has drifted from its source file, how an assistant keeps serving the last known listing while a backend is down and replays the writes that failed, how a store is kept proportionate to its sources instead of inflating with copies from a backups folder, which folders a corpus may index at all, and how a card is found by meaning when the person asks in other words. Each has alternatives that can be measured against each other.

**Uses solution ids**:
- [card-store](../../body/internal_context/SPECS.md#card-store) (Card Store)
- [context-retriever](context_retriever/SPECS.md#context-retriever) (Context Retriever)

**Artifacts**:
- [quest_ai_runner/intelligence/mind/context_intake/planner_context.py](../mind/context_intake/planner_context.py)

**Description**: Cards are filtered once from the request text at the start of the run; afterwards every observation is admitted, the newest few in full and older ones in one line.

**Advantages**: Built; no model call per step; a short run sees everything it read.

**Disadvantages**: Blind to the goal: a finding that matters can be collapsed and a near miss is admitted like a match; the scope fence is applied per store rather than at one gate.

**Solution coherence**: Subconscious has the right part of a person's own knowledge ready before they ask. Intuition remembers what the AI expected to happen so a surprise can be noticed. Cards From Files builds topic cards from a person's own files and history, so no card is made for every file. Choose The Context picks the cards, files and conversations the request concerns.

> Not filled in (add a line such as `**Solution diagram**: text` to fill one): Solution diagram.

## Problems

### prob-records-too-large-to-read

<!-- esoi-base: name=a8d766d1 description=90207606 who_has_it=1706c690 significance=8d6c4b60 impediment=54b2d63c workarounds=724cecf8 solution_ids=89e4142a ideal_ids=dfd19013 parent_problem_ids=4421a273 -->

**Name**: Records Too Large To Read Whole

**Description**: A step that needs something from hundreds of the person's records either puts them all in one prompt, which costs more with every entry and buries what matters, or reads a few and misses the rest, and nothing says which record a statement rests on.

**Who has it**: Anyone whose notes, insights and logs have grown past what one prompt holds, and every step of Quest AI that is asked something those records answer.

**Significance**: A statement that cannot be traced to a record cannot be checked, and a cost that grows with the person's history makes the people with the most to draw on the most expensive to help.

**Impediment**: What bears on a need is not known until the records are read, a model that summarizes can invent a citation, and the same records are asked about again and again with different needs.

**Workarounds**: Pasting everything into one prompt; keyword or vector search that returns a few records without reading the rest; one running summary of the collection that serves no particular need.

**Solution ids**:
- [digest-records-for-a-need](#digest-records-for-a-need) (Digest Records For A Need)

**Ideal ids**:
- [ideal-findings-traced-to-records](#ideal-findings-traced-to-records) (Findings Traced To Records)

**Parent problem ids**:
- [QP2](../../body/SPECS.md#qp2) (Help That Does Not Know The Person)

> Not filled in (add a line such as `**Constraints**: text` to fill one): Constraints.

## Ideals

### ideal-findings-traced-to-records

<!-- esoi-base: name=1fe26b9b principle=d573893f state_description=87720b46 hints_of_measurement=d6aaf91e problem_ids=2ee1dc1d solution_ids=89e4142a parent_ideal_ids=4b361c2b -->

**Name**: Findings Traced To Records

**Principle**: What a step is told about the person's records is the part that bears on its need, and every statement names the record it rests on.

**State description**: Asking something of a thousand entries costs about what asking it of a few dozen does; the answer is a few lines, each pointing at records the person can open, and a record that could not be read is said to be unread.

**Hints of measurement**: Cited ids are exactly the expected ones, no prompt passes its cap, an unchanged group costs no second read, and a failed group is reported without failing the call.

**Problem ids**:
- [prob-records-too-large-to-read](#prob-records-too-large-to-read) (Records Too Large To Read Whole)

**Solution ids**:
- [digest-records-for-a-need](#digest-records-for-a-need) (Digest Records For A Need)

**Parent ideal ids**:
- [QI2](../../body/SPECS.md#qi2) (Personally Grounded Help)

## Solutions

> **Solutions of this intent at a glance** (generated)
>
> - [intuition](#intuition) Chosen now: [Atomic file prediction store](intuition/SPECS.md#intuitionfile) (it is the one selected).
> - [cards-from-files](#cards-from-files) Chosen now: [QAR topic bootstrap](cards_from_files/SPECS.md#cards-from-filesqar_topic_bootstrap) (it is the one selected). [Bootstrap guards against re-import](#cards-from-filesbootstrap_guards) is a challenger at offline.
> - [choose-the-context](#choose-the-context): Composes the lane's context assembler, the resolver that follows a card's pointer to current text, the one ranking over cards and specification records, and the meaning index, each handed in as a seat and built on first use; a request that brings source groups is handed to digest-records-for-a-need. Chosen now: [Chosen Context](context_retriever/SPECS.md#context_retriever) (it is the one selected and the metric determines it best, 2 of 2 cases).
> - [digest-records-for-a-need](#digest-records-for-a-need): One cheap-tier sub-analysis per window of one source group returns the findings that bear on the need with the ids they rest on; an id not in the window is dropped in code; the reduce step is code; digests are cached under the need, the background and the window's content. Chosen now: [Digest by need (sub-analyses over source groups)](#digest-records-for-a-needdigest_by_need) (it is the one selected and the metric determines it best, 3 of 3 cases).
> - [neural-pathways](#neural-pathways) Chosen now: [Quest turn reads ahead](neural_pathways/SPECS.md#neural-pathwaysquest_turn) (it is the one selected and the metric determines it best, 6 of 6 cases).

### intuition

<!-- esoi-base: name=680274b2 metric_ids=9d05281a implementations=f42a48b8 interface_name=bcabb341 selected=3b9c358f adopts=b645175c -->

> Chosen now: [Atomic file prediction store](intuition/SPECS.md#intuitionfile) (it is the one selected).

**Name**: Intuition

**Description**:

**Purpose**:

**Approach**:

**Measures of success**:

**Milestones**:

**Metric ids**:
- [metric-persist-predictions](../higher_mind/objectives/SPECS.md#metric-persist-predictions)

**Implementations**:
- [file](intuition/SPECS.md#intuitionfile) (Atomic file prediction store)
- [memory_store](#intuitionmemory_store) (In-memory reference store)

**Interface name**: PredictionStore

**Selected**: [file](intuition/SPECS.md#intuitionfile) (Atomic file prediction store)

**Adopts**: @hub/intuition

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations**: text`.

> Not filled in (add a line such as `**Out of scope**: text` to fill one): Out of scope, Knowledge, Tags, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Problem ids, Ideal ids, Authoritative metric id, Change driver, Delegates to, Specializes.

### cards-from-files

<!-- esoi-base: name=933c1d5a usage_notes=ba7fd0b4 metric_ids=6aa289ed implementations=34973afb interface_name=e61486f9 selected=bf59d077 authoritative_metric_id=8eb822ab adopts=95012418 -->

> Chosen now: [QAR topic bootstrap](cards_from_files/SPECS.md#cards-from-filesqar_topic_bootstrap) (it is the one selected). [Bootstrap guards against re-import](#cards-from-filesbootstrap_guards) is a challenger at offline.

**Name**: Cards From Files

**Description**:

**Purpose**:

**Approach**:

**Measures of success**:

**Milestones**:

**Usage notes**: Volume guard (index_llm_guard.py): a pass with over 3000 files to analyse or over 3000 stored cards skips every model stage, warns once and writes llm_stages_skipped.json; otherwise at most 300 new files and 100 stale cards go to the model per run, the rest carry over (QAR_INDEX_LLM_MAX_FILES, QAR_INDEX_LLM_MAX_CARDS, QAR_INDEX_MAX_NEW_FILES_PER_RUN, QAR_INDEX_MAX_STALE_CARDS_PER_RUN).

**Metric ids**:
- [metric-bound-card-growth](#metric-bound-card-growth)
- [metric-choose-what-to-index](#metric-choose-what-to-index)
- [metric-label-context-cards](#metric-label-context-cards)

**Implementations**:
- [fast_model_labels](cards_from_files/SPECS.md#cards-from-filesfast_model_labels) (Fast-tier model writes metadata and categories (today))
- [qar_topic_bootstrap](cards_from_files/SPECS.md#cards-from-filesqar_topic_bootstrap) (QAR topic bootstrap)
- [no_cleanup](#cards-from-filesno_cleanup) (Copy mode with no guard)
- [bootstrap_guards](#cards-from-filesbootstrap_guards) (Bootstrap guards against re-import)
- [risk_gate](#cards-from-filesrisk_gate) (Risk-gated folder review)
- [review_only](#cards-from-filesreview_only) (Model-judged folder review before the gate)
- [index_everything](#cards-from-filesindex_everything) (Index everything (broken baseline))
- [path_rules](#cards-from-filespath_rules) (Path and title rules, no model call (floor, proposed))

**Interface name**: CardBuilding;FolderGate

**Selected**: [qar_topic_bootstrap](cards_from_files/SPECS.md#cards-from-filesqar_topic_bootstrap) (QAR topic bootstrap)

**Authoritative metric id**: [metric-bound-card-growth](#metric-bound-card-growth)

**Adopts**: @hub/cards-from-files

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations**: text`.

> Not filled in (add a line such as `**Out of scope**: text` to fill one): Out of scope, Knowledge, Tags, Parameters, Inputs, Outputs, Effects, Application question, Problem ids, Ideal ids, Change driver, Delegates to, Specializes.

### choose-the-context

<!-- esoi-base: name=112ba8f5 description=e2f8aad6 purpose=c4295f0f approach=adf2668c out_of_scope=b0cf8e63 measures_of_success=1619fdc7 milestones=90ce538e knowledge=0747868b parameters=4d784a21 inputs=1d213252 outputs=f7e40c4e effects=a8e33ea5 usage_notes=792e2801 application_question=f36ab21e problem_ids=4421a273 ideal_ids=4b361c2b metric_ids=cdd87dc1 implementations=3cb18a44 interface_name=58683a5f selected=3cb18a44 authoritative_metric_id=cdd87dc1 change_driver=fdf9ba08 delegates_to=b529f05b specializes=ac242b91 milestones_sentence=27fb7007 -->

> Chosen now: [Chosen Context](context_retriever/SPECS.md#context_retriever) (it is the one selected and the metric determines it best, 2 of 2 cases).

**Name**: Choose The Context

**Description**: A run starts grounded in the cards the request concerns.

**Purpose**: Gives the planner the right material at little cost, so a run starts grounded in the person's own knowledge without re-discovering it.

**Approach**: Composes the lane's context assembler, the resolver that follows a card's pointer to current text, the one ranking over cards and specification records, and the meaning index, each handed in as a seat and built on first use; a request that brings source groups is handed to digest-records-for-a-need.

**Out of scope**: Reading a large body of records for one need (digest-records-for-a-need), keeping and refreshing the cards themselves (Subconscious), ranking which cards a request needs (context-retriever does that), and acting on what was chosen.

**Measures of success**: The context chosen for a request is the material it concerns; a reference resolves to current text; nothing is added before the reply.

**Milestones**:
- area-arm-context [metric=metric-choose-the-context@tier-3]
  - **Sentence**: The area arm context_retriever hands each line to the member that owns it, with no change to what the lane's assembler returns.

**Knowledge**: The area existed as four solutions the library reached through the lane's configuration; the specification owner asked (2026-11-04) that it be a top-level solution built the way the other areas are, so the hierarchy matches the code.

**Parameters**: Which assembler the lane runs and how its stores are built, set by the lane's configuration.

**Inputs**: A request's text and the lane's stores.

**Outputs**: The assembled context, the ids of the cards it drew on, a resolved reference, a ranked list of cards and records, or the cards nearest a query by meaning.

**Effects**: Reads only; no writes.

**Usage notes**: Selected today: context_retriever.

**Application question**: What do you want to work on, and what stores of your own knowledge may it draw from?

**Problem ids**:
- [QP2](../../body/SPECS.md#qp2) (Help That Does Not Know The Person)

**Ideal ids**:
- [QI2](../../body/SPECS.md#qi2) (Personally Grounded Help)

**Metric ids**:
- [metric-choose-the-context](../SPECS.md#metric-choose-the-context)

**Implementations**:
- [context_retriever](context_retriever/SPECS.md#context_retriever) (Chosen Context)

**Interface name**: ContextChoosing

**Selected**: [context_retriever](context_retriever/SPECS.md#context_retriever) (Chosen Context)

**Authoritative metric id**: [metric-choose-the-context](../SPECS.md#metric-choose-the-context)

**Change driver**: ML task accuracy

**Delegates to**:
- [context-retriever](context_retriever/SPECS.md#context-retriever) (Context Retriever)
- [search-cards-and-specs](context_retriever/SPECS.md#search-cards-and-specs) (Search Cards And Specs)
- [index-by-meaning](context_retriever/SPECS.md#index-by-meaning) (Index By Meaning)
- [digest-records-for-a-need](#digest-records-for-a-need) (Digest Records For A Need)

**Specializes**: @hub/context-retriever

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations**: text`.

> Not filled in (add a line such as `**Tags**: text` to fill one): Tags, Adopts.

### digest-records-for-a-need

<!-- esoi-base: name=220d0ffb description=fe437f5d purpose=b65e96c6 approach=4dc91ac4 out_of_scope=513c269b measures_of_success=ffb589e9 milestones=5e0fdd57 knowledge=38806798 parameters=1cefacd1 inputs=c6fbe5c8 outputs=318f7d00 effects=a9b2c1de usage_notes=a1301c6b application_question=1d2b1c1c problem_ids=2ee1dc1d ideal_ids=dfd19013 metric_ids=eeabad2f implementations=d6b4cc39 interface_name=9df40770 selected=91ee61eb authoritative_metric_id=eeabad2f change_driver=fdf9ba08 delegates_to=9f13165c milestones_sentence=9cd1df8c -->

> Chosen now: [Digest by need (sub-analyses over source groups)](#digest-records-for-a-needdigest_by_need) (it is the one selected and the metric determines it best, 3 of 3 cases).

**Name**: Digest Records For A Need

**Description**: A need over a large body of the person's records reaches the planner as a few cited findings.

**Purpose**: Lets a step that needs something from hundreds of records read all of them without a prompt that holds them, so cost and prompt size stay bounded and every finding can be traced to a record the person can open.

**Approach**: One cheap-tier sub-analysis per window of one source group returns the findings that bear on the need with the ids they rest on; an id not in the window is dropped in code; the reduce step is code; digests are cached under the need, the background and the window's content.

**Out of scope**: Choosing which cards a request reads (choose-the-context), ranking cards (context-retriever), building the source groups (the host that owns the records), and any claim a record does not support.

**Measures of success**: The ids cited are the ones the need rests on, no prompt passes its cap, an unchanged group costs nothing the second time, and a group that cannot be read is reported without failing the call.

**Milestones**:
- selected-arm-digest [metric=metric-digest-by-need@tier-3]
  - **Sentence**: The selected arm digest_by_need passes the offline cases (citations exact, caps held, second read free, a failed group reported).
- real-body-digested [metric=metric-digest-by-need@tier-3]
  - **Sentence**: One real body digested by a real cheap model and hand-read, run only by decision under the metric run policy.

**Knowledge**: It began (2026-11-09) as an arm of choose-the-context that a host had to pin by name, which showed its purpose differs from the arms beside it (those pick cards, this reads records for a need); it is a nested Subconscious solution so the host calls one line and the selected arm answers.

**Parameters**: Window, record and finding sizes, the number of sub-analyses per call and the concurrency, each overridable by name in meta.

**Inputs**: The need as text and, in meta, the source groups, the background and any cap.

**Outputs**: The cited findings, the ids they rest on with their titles, and the status of every group.

**Effects**: Model calls on the fast tier only for groups not already cached; reads only otherwise.

**Usage notes**: Selected today: digest_by_need. Reached with quest_ai_runner.run('digest-records-for-a-need', ...); a model caller is provided by the host.

**Application question**: What do you need to know from your records, from what sources, and what is the most you will spend on it?

**Problem ids**:
- [prob-records-too-large-to-read](#prob-records-too-large-to-read) (Records Too Large To Read Whole)

**Ideal ids**:
- [ideal-findings-traced-to-records](#ideal-findings-traced-to-records) (Findings Traced To Records)

**Metric ids**:
- [metric-digest-by-need](../SPECS.md#metric-digest-by-need)

**Implementations**:
- [digest_by_need](#digest-records-for-a-needdigest_by_need) (Digest by need (sub-analyses over source groups))
- [whole_collection](#digest-records-for-a-needwhole_collection) (Whole collection in one prompt (broken baseline))

**Interface name**: NeedDigesting

**Selected**: [digest_by_need](#digest-records-for-a-needdigest_by_need) (Digest by need (sub-analyses over source groups))

**Authoritative metric id**: [metric-digest-by-need](../SPECS.md#metric-digest-by-need)

**Change driver**: ML task accuracy

**Delegates to**:
- [vendor-model-caller](../../world/model_plumbing/SPECS.md#vendor-model-caller) (Vendor Model Caller)

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations**: text`.

> Not filled in (add a line such as `**Tags**: text` to fill one): Tags, Adopts, Specializes.

### neural-pathways

<!-- esoi-base: name=9002fade milestones=0eedd966 metric_ids=300dbf3c implementations=b1aa4312 interface_name=d7707a07 selected=b1aa4312 authoritative_metric_id=300dbf3c adopts=253bcdd4 milestones_sentence=1714e324 -->

> Chosen now: [Quest turn reads ahead](neural_pathways/SPECS.md#neural-pathwaysquest_turn) (it is the one selected and the metric determines it best, 6 of 6 cases).

**Name**: Neural Pathways

**Description**:

**Purpose**:

**Approach**:

**Measures of success**:

**Milestones**:
- reads-ahead-never-write [metric=metric-quest-reads-ready@tier-2]
  - **Sentence**: On scripted turns the reads a person's similar requests needed are done before the first plan, and no step that changes the account runs ahead.
- planner-calls-fall [metric=metric-quest-reads-ready@tier-3]
  - **Sentence**: On a real schedule turn against a dev account, the planner makes fewer calls with a learned pathway than without one.

**Metric ids**:
- [metric-quest-reads-ready](neural_pathways/SPECS.md#metric-quest-reads-ready)

**Implementations**:
- [quest_turn](neural_pathways/SPECS.md#neural-pathwaysquest_turn) (Quest turn reads ahead)

**Interface name**: Pathing

**Selected**: [quest_turn](neural_pathways/SPECS.md#neural-pathwaysquest_turn) (Quest turn reads ahead)

**Authoritative metric id**: [metric-quest-reads-ready](neural_pathways/SPECS.md#metric-quest-reads-ready)

**Adopts**: @hub/neural-pathways

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations**: text`.

> Not filled in (add a line such as `**Out of scope**: text` to fill one): Out of scope, Knowledge, Tags, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Problem ids, Ideal ids, Change driver, Delegates to, Specializes.

## Implementations

### intuition:memory_store

<!-- esoi-base: solution_id=207dcab2 name=470cbd07 description=2a1e65af advantages=85ac7fa8 disadvantages=f4dd3205 artifacts=150df131 -->

**Solution id**: [intuition](#intuition) (Intuition)

**Name**: In-memory reference store

**Description**: Satisfies the same port with plain dictionaries, giving a reference a consumer with its own database can match.

**Advantages**: Trivial and fast, useful as a contract reference and in tests.

**Disadvantages**: Keeps nothing across store objects, so it fails the restart scenario by design and is not suitable for production. The in-memory reference fails the restart scenario by design.

**Artifacts**:
- [evaluation/components/persist_predictions/impls/memory_store.py](../../../evaluation/components/persist_predictions/impls/memory_store.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### cards-from-files:no_cleanup

<!-- esoi-base: solution_id=4871c0da name=bd432b3b description=2876bb50 advantages=76864cd9 disadvantages=a5ccca86 artifacts=dffddaac -->

**Solution id**: [cards-from-files](#cards-from-files) (Cards From Files)

**Name**: Copy mode with no guard

**Description**: The floor for prevention: nothing holds the store, so every namespaced copy a bootstrap pass adds stays in the index. Measured by the card_growth no_cleanup arm, which leaves an inflated store as copy mode left it.

**Advantages**: Costs nothing and refuses nothing: the floor a growth guard must beat.

**Disadvantages**: Grows with every re-import pass; duplicates crowd the view, and every copy is fingerprinted and embedded again.

**Artifacts**:
- [evaluation/components/card_growth/impls/no_cleanup.py](../../../evaluation/components/card_growth/impls/no_cleanup.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### cards-from-files:bootstrap_guards

<!-- esoi-base: solution_id=4871c0da name=9e61cb93 description=77559a1d advantages=782e21c0 disadvantages=0c80aac2 artifacts=b0b320fb -->

**Solution id**: [cards-from-files](#cards-from-files) (Cards From Files)

**Name**: Bootstrap guards against re-import

**Description**: Committed on 2026-10-22 in the library itself (commit 3a59e57, with the review fixes of commits a1fff6f, 2b8e379 and ac61f64): a copy's id is made of its origin, so it cannot grow by hop and a store never imports its own cards; a store is never its own import source; every repository write refuses an id that repeats a namespace segment or is a vector point id; indexing under a root other than the store's recorded one is refused; a copy pinning the same files as a card the store holds is not kept; and the card limit (adapters/card_limit.py, QAR_MAX_CARDS, 1000 by default, 0 removes it) refuses new derived cards at the limit and announces it. The limit never trims by itself. On a local folder a new learned or quest card at the limit moves the coldest derived card into _quarantine/limit; on the Quest backend and Qdrant a learned card is admitted over the limit, because it cannot be rebuilt from the files and making room would delete shared data, while a new bootstrap card is refused, and the notice says both. The notice leads with the tidy command (repair-a-card-store) and names raising QAR_MAX_CARDS second. The card_store_growth arm builds stores through repeated passes with these guards; the card_growth arm opens an inflated store as the runner opens it, so its score on that component also includes the runner's tidy at open (repair-a-card-store:local_folder_tidy), with the self_heal setting read from config_assembler.py.

**Advantages**: Stops compounding at its cause, on every backend, with no operator step; a refused write is logged as an error naming the id; the limit never deletes and always says what fills the store and how to change it; on a backend it never removes shared data to make room.

**Disadvantages**: A store above its limit stays there until it is repaired (repair-a-card-store): the limit refuses, it does not trim, and on a backend learned cards keep arriving over it. Growth paths found by two reviews on 2026-10-22 and still open in committed code: copy mode is still the default (QAR_CARD_MOUNT, card_store_mounts.mount_mode_from_env); two stores keep their own folder reviews, which can disagree on the same folder with nothing reconciling them; and moving a card out leaves its vector point behind, which only context migrate-imports --prune-points removes. Closed since the reviews: what may never be moved is one definition (card_origin.protection, commit a1fff6f); a copy someone added to joins its replacement before it is retired (commit 2b8e379); one risk gate (context_risk_gate.folder_gate, commit ac61f64) is asked by every card source; and its copy-of-self signal now also flags a snapshot folder with no card store of its own (commit d00777b).

**Artifacts**:
- [evaluation/components/card_growth/impls/bootstrap_guards.py](../../../evaluation/components/card_growth/impls/bootstrap_guards.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### cards-from-files:risk_gate

<!-- esoi-base: solution_id=4871c0da name=58d2513a description=240b7bbe advantages=0c98bc18 disadvantages=6807eb83 artifacts=e2b7654d -->

**Solution id**: [cards-from-files](#cards-from-files) (Cards From Files)

**Name**: Risk-gated folder review

**Description**: Committed in the library (adapters/context_risk_gate.py, commit ac61f64; the arm calls folder_gate unchanged). One cheap walk gathers structural signals with no model: three or more card stores under one folder, a series of three or more sibling folders named like dates, timestamps or versions that share one child structure, and a very large folder. A folder with a signal is always put to the folder review, below the file-count floor too, with the signal in the prompt; the verdict is cached in folder_review.json with source risk_signal and stays human-editable. When the review cannot run, a folder with a stores or series signal is not indexed, not entered, and no store beneath it is imported or mounted, with one warning naming the override. Ancestor stores in a series of copies are ignored the same way. Every card source asks this one function, and everything without a signal keeps the review as it was. A copy of the corpus itself is flagged by its copy-of-self signal (the same store id, the same recorded root, or a folder that repeats most of the root's top-level folders); since commit d00777b that layout test is asked of every folder the walk meets, so a snapshot folder with no card store of its own is flagged too, put to the review whatever the corpus size, and turned away when the review cannot run. The gate runs during bootstrap and backfill with nobody watching, so its fail-closed verdicts are the only check before a card source reads.

**Advantages**: Keeps a snapshot series out whether or not a model is available, at the cost of one batched review call for the flagged folders; one answer for every card source; the legitimate nested store and ordinary folders are untouched; a person overrides it in the same file as every other verdict.

**Disadvantages**: Open weaknesses: two stores keep their own folder_review.json, which can disagree on the same folder with nothing reconciling them; the large-folder signal never blocks by itself, so a huge folder with no copies is read in full when the review cannot run; a reviewer or person answering index is obeyed, so a wrong model verdict lets the series in; and it has not been run over a real backups folder of 155 stores, only over the fixture. A copy that repeats too few of the root's top-level folders, alone and with no date or version in its name, still carries no signal and is read when the review cannot run.

**Artifacts**:
- [evaluation/components/choose_what_to_index/impls/risk_gate.py](../../../evaluation/components/choose_what_to_index/impls/risk_gate.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### cards-from-files:review_only

<!-- esoi-base: solution_id=4871c0da name=a3d9ae95 description=40a823e3 advantages=04ed8e16 disadvantages=d6d41836 artifacts=671d39d9 -->

**Solution id**: [cards-from-files](#cards-from-files) (Cards From Files)

**Name**: Model-judged folder review before the gate

**Description**: The folder review as it was before the risk gate (review_corpus with no risk signals, still reachable as _folder_review): below a floor of 2,000 indexable files nothing is judged; above it the nested-repository and duplicate-tree safeguards run without a model, then batched model calls judge folders shallow first and open up only large kept or mixed ones, with verdicts cached in folder_review.json. If the review is off, has no provider or fails, nothing is excluded.

**Advantages**: Cheap: a few batched calls per corpus, per folder not per file; keeps an unreviewable ordinary corpus fully indexed; a correct model above the floor keeps the snapshots out.

**Disadvantages**: Fails open exactly where the risk is: with no model, the review switched off or a failed call, every snapshot store is imported or mounted and every snapshot is walked; below the floor the snapshots are never even asked about; and it decides only for the file walk's ordinary folders, so nothing names a series of copies as the reason.

**Artifacts**:
- [evaluation/components/choose_what_to_index/impls/review_only.py](../../../evaluation/components/choose_what_to_index/impls/review_only.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### cards-from-files:index_everything

<!-- esoi-base: solution_id=4871c0da name=55982fa8 description=66daedc9 advantages=1aefe362 disadvantages=b0cc05f0 artifacts=150f23b4 -->

**Solution id**: [cards-from-files](#cards-from-files) (Cards From Files)

**Name**: Index everything (broken baseline)

**Description**: No folder decision: extension filtering and the skip list only, so every folder is walked and every card store found is imported or mounted.

**Advantages**: No model call and no rule to get wrong; nothing real is ever left out.

**Disadvantages**: Every snapshot of a backups folder becomes cards, imports or mounts, which is the incident itself; kept only as the floor the cases must fail.

**Artifacts**:
- [evaluation/components/choose_what_to_index/broken/index_everything.py](../../../evaluation/components/choose_what_to_index/broken/index_everything.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### cards-from-files:path_rules

<!-- esoi-base: solution_id=4871c0da name=122889b7 description=537432e3 advantages=9d07935f disadvantages=0bb61673 artifacts=bcdb33a2 -->

**Solution id**: [cards-from-files](#cards-from-files) (Cards From Files)

**Name**: Path and title rules, no model call (floor, proposed)

**Description**: Proposed. Metadata comes from the card's own title and sources; files are placed by path prefix.

**Advantages**: No cost, deterministic.

**Disadvantages**: Misses meaning that is not in the path; not built.

**Artifacts**:
- [evaluation/components/label_context_cards/impls/path_rules.py](../../../evaluation/components/label_context_cards/impls/path_rules.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### digest-records-for-a-need:digest_by_need

<!-- esoi-base: solution_id=89e4142a name=18991afd description=baad3aed advantages=328cea1d disadvantages=54af0701 artifacts=09ed6a57 uses_solution_ids=9f13165c -->

**Solution id**: [digest-records-for-a-need](#digest-records-for-a-need) (Digest Records For A Need)

**Name**: Digest by need (sub-analyses over source groups)

**Description**: Reads a large body of records one source group at a time for one need. Each window of one group goes to a cheap-tier sub-analysis that returns the findings bearing on the need with the ids it rests on (an id not in the window is dropped in code); the reduce step is code (findings merged by group id, clipped to a cap). Digests are cached under the need, the background and the window's content, so an unchanged window is never read again and another need makes another digest. Windows, concurrency and the number of sub-analyses per call are capped; a group that cannot be read or answered is reported failed or skipped with its reason; a body small enough to read whole is handed on as it is. The prompts are built with PromptLayers (rules, need and background as the cached head, the group as the tail).

**Advantages**: A prompt never holds a whole collection, so cost and prompt size stay bounded however many entries there are; every finding cites records the person can open; an unchanged group costs nothing on the next call or for another step that shares the need; a failure is visible in the coverage and never fails the call; Quest-free, so any host supplies its records as source groups.

**Disadvantages**: Spends one cheap-tier call per window on a first read of a large body; a finding is only as good as the cheap model that wrote it (ids are checked in code, wording is not); a record beyond the per-group cap is not read; not selected by default because it needs a host to supply source groups, and no live measurement has been run (the offline metric uses a stub model).

**Artifacts**:
- [quest_ai_runner/intelligence/subconscious/digest_by_need.py](digest_by_need.py)

**Uses solution ids**:
- [vendor-model-caller](../../world/model_plumbing/SPECS.md#vendor-model-caller) (Vendor Model Caller)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent.

### digest-records-for-a-need:whole_collection

<!-- esoi-base: solution_id=89e4142a name=c08db910 description=29b599d5 advantages=04b37d42 disadvantages=233d9eb1 artifacts=a67c4445 -->

**Solution id**: [digest-records-for-a-need](#digest-records-for-a-need) (Digest Records For A Need)

**Name**: Whole collection in one prompt (broken baseline)

**Description**: Every record of every group goes into one prompt for the need: no sub-analysis, no citations checked, no cache.

**Advantages**: No model-side logic to get wrong; the floor a digest must beat.

**Disadvantages**: The prompt grows with the collection, cost is paid again on every call, and nothing says which record a statement rests on.

**Artifacts**:
- [evaluation/components/digest_by_need/broken/whole_collection.py](../../../evaluation/components/digest_by_need/broken/whole_collection.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

## Metrics

### metric-persist-cards

<!-- esoi-base: record=89d29169 cascading_conditionals=2b4e5f28 cascading_conditionals_when=879bd4f1 solution_ids=2d0cdb74 measuring_solution_ids=ef3edf3e parameters=21afa607 command=0a7d8e91 parent_metric_ids=339a1e74 -->

**Record**: The pass rate, passed cases out of cases run, of the live implementation on the rule's cases, recorded as a row of the results file pinned to the commit and the cases hash; a rule holds or does not, so the implementations are never ranked and a deliberately broken baseline must fail the same cases. Cannot see: A Qdrant server and the live Quest API are not driven, and the fake follows the documented contract.

**Cascading conditionals**:
- idea [kind=idea | scale=default | tier=1]
  - **When**: a new alternative is described: rate its description on the five questions of the scale before it is built
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When**: the quest_api offline arm of persist_cards runs the whole case set with no model call
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When**: a single real case runs end to end and is hand-read: esoi run persist_cards --impl filesystem --only PCD-001 --max-calls 0

**Solution ids**:
- [persist-cards](../../body/internal_context/SPECS.md#persist-cards) (Persist Cards)

**Measuring solution ids**:
- [measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)
- [scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)

**Parameters**: {"measurement-harness": "One kind of case: one conformance case set run through the CardRepository port on the filesystem, embedded Qdrant and Quest API (fake card API) backends; every case must hold on every backend, so none is better than another when it conforms. Pass rate of the live implementation, gate: all pass; a rule holds or does not, so implementations are never ranked and a deliberately broken baseline must fail the same cases.", "scripted-check": "The promises of the card repository: roundtrip, overwrite, no loss at volume and across pages, no duplicate, delete (also after restart), concurrent writers, restart, change stamp, tolerance. The situation that would break a person relying on them: a card lost, duplicated or resurrected on one backend. The fake card API follows the documented contract."}

**Command**: esoi run persist_cards --impl quest_api

**Parent metric ids**:
- [metric-repair-a-card-store](#metric-repair-a-card-store)
- [metric-act-as-the-body](../../body/SPECS.md#metric-act-as-the-body)
- [metric-hold-the-long-view](../SPECS.md#metric-hold-the-long-view)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Name**: text` to fill one): Name, Purpose, Limitations, Expiration, Ideal ids.

### metric-detect-stale-cards

<!-- esoi-base: record=102dc271 cascading_conditionals=2b4e5f28 cascading_conditionals_when=0b7e65ec solution_ids=eb487a67 measuring_solution_ids=cd4c6f6b parameters=10df6e03 command=1e13bc7d parent_metric_ids=5eac7e06 -->

**Record**: The pass rate, passed cases out of cases run, of each implementation on the same cases, with the recorded cost as the tie-break; each run is one row of the results file pinned to the commit and the cases hash, and the leaderboard compares rows only when the hash matches. Cannot see: An edit that restores the mtime and size is trusted as unchanged, a deliberate speed trade for the mtime fast path.

**Cascading conditionals**:
- idea [kind=idea | scale=default | tier=1]
  - **When**: a new alternative is described: rate its description on the five questions of the scale before it is built
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When**: the store_sha256 offline arm of staleness runs the whole case set with no model call
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When**: a single real case runs end to end and is hand-read: esoi run staleness --impl store_sha256 --only STL-001 --max-calls 0

**Solution ids**:
- [card-store](../../body/internal_context/SPECS.md#card-store) (Card Store)

**Measuring solution ids**:
- [measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)
- [labelled-answer-check](../../self/measuring_methods/SPECS.md#labelled-answer-check)

**Parameters**: {"measurement-harness": "One kind of case: synthetic mutation cases, zero model calls. Better means: precision and recall of staleness detection rise. Pass rate of each implementation on the same cases, recorded cost as the tie-break; rows compared only when the cases hash matches. Gate: all pass. Cascade: idea, offline, one.", "labelled-answer-check": "Each mutation case is labelled stale or unchanged; the implementation's call is scored against the label (precision and recall). The labels are synthetic and fixed."}

**Command**: esoi run staleness --impl store_sha256

**Parent metric ids**:
- [metric-admit-to-the-mind](../SPECS.md#metric-admit-to-the-mind)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Name**: text` to fill one): Name, Purpose, Limitations, Expiration, Ideal ids.

### metric-cache-cards

<!-- esoi-base: record=5da8840b cascading_conditionals=4a64665a cascading_conditionals_when=12968e33 solution_ids=d84d78bf measuring_solution_ids=ef3edf3e parameters=258777c9 command=e9de3752 parent_metric_ids=5eac7e06 -->

**Record**: The pass rate, passed cases out of cases run, of each implementation on the same cases, with the recorded cost as the tie-break; each run is one row of the results file pinned to the commit and the cases hash, and the leaderboard compares rows only when the hash matches. Cannot see: The shipped null cache and an in-process double lose the listing and the outbox, and the file cache is single-host, so a card backend shared by several hosts has no shared cache.

**Cascading conditionals**:
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When**: the file_cache offline arm of cache_cards runs the whole case set with no model call

**Solution ids**:
- [cache-cards](../../body/internal_context/SPECS.md#cache-cards) (Cache Cards)

**Measuring solution ids**:
- [measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)
- [scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)

**Parameters**: {"measurement-harness": "One kind of case: offline cases on the live QuestApiCardRepository against an in-process card API that can go down, no model. Pass rate of each implementation on the same cases, recorded cost as the tie-break; rows compared only when the cases hash matches. Gate: all pass.", "scripted-check": "The promises: caller-visible behaviour during an outage, the stored listing, the failed-write outbox, cold start during an outage. The situation that would break a person relying on them: the card list or a write lost when the card API is down."}

**Command**: esoi run cache_cards --impl file_cache

**Parent metric ids**:
- [metric-admit-to-the-mind](../SPECS.md#metric-admit-to-the-mind)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Name**: text` to fill one): Name, Purpose, Limitations, Expiration, Ideal ids.

### metric-repair-a-card-store

<!-- esoi-base: record=de427430 cascading_conditionals=4a64665a cascading_conditionals_when=1c94d07e solution_ids=eb487a67 measuring_solution_ids=ef3edf3e parameters=7b18a196 command=8f9db654 parent_metric_ids=5eac7e06 -->

**Record**: Per case: cards before and after, distinct groups, cards per group, duplicate share, groups lost, whether the cards a repair must leave alone remain and whether a run's note is still held; a case passes with one card per group, no group lost, every protected card kept and the note kept. One row per arm per run in the results log pinned to the commit and the cases hash, with no model call.

**Cascading conditionals**:
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When**: the repository_tidy offline arm of card_growth runs the whole case set with no model call

**Solution ids**:
- [card-store](../../body/internal_context/SPECS.md#card-store) (Card Store)

**Measuring solution ids**:
- [measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)
- [scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)

**Parameters**: {"measurement-harness": "Kinds of case: the card_growth fixture stores, inflated the way copy mode inflated real ones, with a taught card, a managed card, a card a person wrote with no provenance, a note a run added to a compounded copy and two distinct topics of one file. A case passes with one card per group, no group lost, every protected card kept and the note kept. Per case: cards before and after, distinct groups, cards per group, duplicate share, groups lost, whether the cards a repair must leave alone remain and whether a run's note is still held. One row per arm per run pinned to the commit and the cases hash, with no model call; gate: all pass. Better means: lower cards per group toward one and the duplicate share toward none, with no group lost and nothing a person or a run wrote lost.", "scripted-check": "The promise is that a repair brings an inflated store back to one card per distinct topic of its source files without losing what a person or a run wrote. Arms: repository_tidy (loads each store into a backend-shaped repository in memory and applies the tidy as a lane with card_tidy = apply does), quarantine_tool (runs the script with --apply) and no_cleanup (the floor). The local-folder tidy at open has no arm of its own and is read through the bootstrap_guards arm of card_growth."}

**Command**: esoi run card_growth --impl repository_tidy; esoi run card_growth --impl quarantine_tool; esoi run card_growth --impl no_cleanup

**Parent metric ids**:
- [metric-admit-to-the-mind](../SPECS.md#metric-admit-to-the-mind)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Name**: text` to fill one): Name, Purpose, Limitations, Expiration, Ideal ids.

### metric-bound-card-growth

<!-- esoi-base: record=af02045b cascading_conditionals=4a64665a cascading_conditionals_when=9a71f85a solution_ids=4871c0da measuring_solution_ids=ef3edf3e parameters=1d28aa44 command=8dd38619 parent_metric_ids=5eac7e06 -->

**Record**: Per case: cards before and after, distinct groups, cards per group, duplicate share, groups lost, whether the cards that must be left alone remain and whether a run's note is still held; a card_growth case passes with one card per group, no group lost, every protected card kept and the note kept; a card_store_growth case passes when its stated invariant holds after the passes. One row per arm per run in the results log pinned to the commit and the cases hash, with no model call. The broken baseline is run by hand (esoi run card_growth --impl card_growth.broken.drop_every_import:build) because a metric command names arms under impls/ only.

**Cascading conditionals**:
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When**: the bootstrap_guards offline arm of card_growth runs the whole case set with no model call

**Solution ids**:
- [cards-from-files](#cards-from-files) (Cards From Files)

**Measuring solution ids**:
- [measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)
- [scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)

**Parameters**: {"measurement-harness": "Kinds of case: card_growth fixture stores inflated the way copy mode inflated real ones (two stores, one nested in the other's corpus, copying each other's current cards for a stated number of bootstrap passes, plus a taught card and a managed card, and in some cases two bootstrap cards for one topic pinning the same file, a card a person wrote with no provenance, a note a run added to a compounded copy, and two distinct topics of one file), and card_store_growth cases that build stores through repeated passes. A card_growth case passes with one card per group, no group lost, every protected card kept and the note kept; a card_store_growth case passes when its stated invariant holds after the passes. A group is the files a card pins together with its topic name. Per case: cards before and after, distinct groups, cards per group, duplicate share, groups lost, whether cards that must be left alone remain and whether a run's note is still held. One row per arm per run pinned to the commit and the cases hash, no model call; gate: all pass. Better means: lower cards per group toward one and the duplicate share toward none, with no group lost and nothing a person or a run wrote lost.", "scripted-check": "The promise is that a card store stays at one card per distinct topic of its source files as the runner builds and opens it. The card_store_growth arm builds stores through repeated passes with the library's guards and the runner's shipped settings: nested stores, a legacy store opened as a runner opens it, and the card limit. The bootstrap_guards arm opens the fixture stores as the runner does, so that score includes the runner's tidy at open. no_cleanup is the floor. The broken baseline is run by hand (esoi run card_growth --impl card_growth.broken.drop_every_import:build) because a metric command names arms under impls/ only."}

**Command**: esoi run card_growth --impl bootstrap_guards; esoi run card_store_growth --impl live_store; esoi run card_growth --impl no_cleanup

**Parent metric ids**:
- [metric-admit-to-the-mind](../SPECS.md#metric-admit-to-the-mind)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Name**: text` to fill one): Name, Purpose, Limitations, Expiration, Ideal ids.

### metric-choose-what-to-index

<!-- esoi-base: record=0b9456ea cascading_conditionals=4a64665a cascading_conditionals_when=9554d416 solution_ids=4871c0da measuring_solution_ids=ef3edf3e parameters=805ed916 command=1bb48897 parent_metric_ids=3c30cef4 -->

**Record**: Per case: cards imported or stores mounted from the series, snapshot folders the walk may enter, whether the nested store was taken in, whether the docs folder stayed indexed, and the folder review calls answered; a case passes when the series is kept out (or, under an index verdict, let in) and the nested store and docs are kept. One row per arm in the results log pinned to the commit and the cases hash, with no model call; the index-everything baseline is run by hand (esoi run choose_what_to_index --impl choose_what_to_index.broken.index_everything:build) because a metric command names arms under impls/ only. Cannot see: Not scored: whether a model judges a folder rightly. A lone snapshot is kept as a known gap.

**Cascading conditionals**:
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When**: the risk_gate offline arm of choose_what_to_index runs the whole case set with no model call

**Solution ids**:
- [cards-from-files](#cards-from-files) (Cards From Files)

**Measuring solution ids**:
- [measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)
- [scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)

**Parameters**: {"measurement-harness": "Kinds of case: a lane whose corpus root sits above a backups folder of dated snapshots, each carrying a card store and a copy of the corpus's nested store, beside one legitimate nested store and an ordinary docs folder; the library's real bootstrap runs in copy mode and in mount mode, with the folder review unavailable (no provider), switched off, failing on every call, answering skip for the snapshots, or answering index for everything; plus a corpus over the review's file-count floor, a person's index verdict in folder_review.json, a pair of snapshots, and a lone snapshot (kept as a known gap). A case passes when the series is kept out (or, under an index verdict, let in) and the nested store and docs are kept. Per case: cards imported or stores mounted from the series, snapshot folders the walk may enter, whether the nested store was taken in, whether the docs folder stayed indexed, and the folder review calls answered. One row per arm pinned to the commit and the cases hash, no model call; gate: all pass. Better means: series cards, mounts and open snapshot folders toward none where they should be kept out, with nothing real lost and no index verdict overruled.", "scripted-check": "The promise is the gate the bootstrap and the walk ask: the solution is installed at that seam and must keep copies out and real material in whatever the review does. The review's answers are fixed per case, so what is measured is how each implementation acts on each verdict, not whether a model judges a folder rightly. Arms: risk_gate and review_only; the index-everything baseline is run by hand (esoi run choose_what_to_index --impl choose_what_to_index.broken.index_everything:build) because a metric command names arms under impls/ only."}

**Command**: esoi run choose_what_to_index --impl risk_gate; esoi run choose_what_to_index --impl review_only

**Parent metric ids**:
- [metric-repair-a-card-store](#metric-repair-a-card-store)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Name**: text` to fill one): Name, Purpose, Limitations, Expiration, Ideal ids.

### metric-label-context-cards

<!-- esoi-base: record=1c6d63b1 cascading_conditionals=59985653 cascading_conditionals_when=da536ff0 solution_ids=4871c0da measuring_solution_ids=df7138e5 parameters=58a2520b command=789b44a6 parent_metric_ids=5eac7e06 -->

**Record**: Per implementation on the same cases, with cost per use and time per use; one row per run pinned to the commit and the cases hash. NOT BUILT: unmeasured until its arm exists. Cannot see: Not built: no case set or arm exists yet. NOT BUILT: unmeasured until its arm exists. Labelled placement cases are small and written by hand; a live arm needs model calls and runs only by decision.

**Cascading conditionals**:
- idea [kind=idea | scale=default | tier=1]
  - **When**: a new alternative is described: rate its description on the five questions of the scale before it is built
- offline [sample=full | real=no | gate=competitive | tier=2]
  - **When**: the path_rules no-model floor arm of label_context_cards runs the whole case set with no model call, validating the cases and scorer before any model is paid for
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When**: a single real case runs end to end and is hand-read
- live [real=yes | max-age-days=90 | tier=4]
  - **When**: a person approved the spend under the metric run policy

**Solution ids**:
- [cards-from-files](#cards-from-files) (Cards From Files)

**Measuring solution ids**:
- [measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)
- [labelled-answer-check](../../self/measuring_methods/SPECS.md#labelled-answer-check)
- [resource-metering](../../self/measuring_methods/SPECS.md#resource-metering)

**Parameters**: {"measurement-harness": "Kinds of case: offline cases of cards and labelled files. Per implementation on the same cases, with cost per use and time per use; one row per run pinned to the commit and the cases hash. Better means: maximise the card retrieval hit rate with the metadata against without it and the share of files placed in their labelled card (value). A label that changes no retrieval or placement result is cost without value. Cascade: idea, offline (competitive), one, live (rows no older than 90 days).", "labelled-answer-check": "Labelled cases: files with the card each belongs in (placement) and cards with the retrieval they should answer, scored with the metadata and without it.", "resource-metering": "Cost per card or file must be below the cost of the retrieval misses it removes; run only on creation or refresh so no reply waits on it."}

**Command**: esoi run label_context_cards --impl fast_model_labels

**Parent metric ids**:
- [metric-admit-to-the-mind](../SPECS.md#metric-admit-to-the-mind)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Name**: text` to fill one): Name, Purpose, Limitations, Expiration, Ideal ids.
