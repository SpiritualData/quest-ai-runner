# Subconscious

**Vision statement:** The right part of a person's own knowledge is already in mind when they ask.

Breadcrumb: [Top](../../../esoi/README.md) > [Intelligence](../README.md) > Subconscious

This sub-intent is an implementation of the solution `prepare-information-for-the-mind` of its parent intent [`intelligence`](../README.md).

**Opportunities:** The cards a person's work leaves behind are copies of what lives elsewhere, so the store itself raises questions the parent solution does not ask: when a card has drifted from its source file, how an assistant keeps serving the last known listing while a backend is down and replays the writes that failed, how a store is kept proportionate to its sources instead of inflating with copies from a backups folder, which folders a corpus may index at all, and how a card is found by meaning when the person asks in other words. Each has alternatives that can be measured against each other.

**Description:** Cards are filtered once from the request text at the start of the run; afterwards every observation is admitted, the newest few in full and older ones in one line.

**Advantages:** Built; no model call per step; a short run sees everything it read.

**Disadvantages:** Blind to the goal: a finding that matters can be collapsed and a near miss is admitted like a match; the scope fence is applied per store rather than at one gate.

**Artifacts:** [quest_ai_runner/intelligence/subconscious/recency_window.py](recency_window.py)

## Already decided

These hold until whoever decided changes them (`esoi override`). Don't start on what was ruled out: ask them first.

- **[Offer steps that similar requests needed](SPECS.md#offer-steps-that-similar-requests-needed):** In use: Quest Turn Reads Ahead
  - Ruled out: Quest Turn Reads Ahead, because: The old request loop is removed and the request flow reads no practiced steps ahead. Last commit holding this code: fadee15a21e828bd4f9692a5184be5aca2207b3a

## How the solutions fit together

Subconscious has the right part of a person's own knowledge ready before they ask. Intuition remembers what the AI expected to happen so a surprise can be noticed. Cards From Files builds topic cards from a person's own files and history, so no card is made for every file. Choose The Context picks the cards, files and conversations the request concerns.

## Definitions

- **Hub** ([defined in Quest AI Runner](../../../esoi/README.md)): The AI Hub of Hubs, the shared library that does the thinking any product could use: choosing what to read, planning, calling AI models, checking the work and learning from corrections.
- **Quest** ([defined in Quest AI Runner](../../../esoi/README.md)): The app where a person keeps what they are working toward, with its goals, habits, notes and tasks.
- **A quest** ([defined in Quest AI Runner](../../../esoi/README.md)): One thing a person is working toward in Quest, with everything recorded about it.
- **Representative** ([defined in Quest AI Runner](../../../esoi/README.md)): The AI character that answers for a person or a team in Quest.

## Code view

Each solution as a function call: inputs by position, parameters by name, outputs on the left.

```python
surface_useful_information_unasked()
propose_cards_from_files()
context_result = choose_the_context(request_and_stores, assembler_choice=assembler_choice)
findings, source_ids, group_status = digest_records_for_a_need(need, meta, sizes_and_concurrency=sizes_and_concurrency)
offer_steps_that_similar_requests_needed()
```

## Problems and ideals

**Problems**

- **[Records Too Large To Read Whole](SPECS.md#prob-records-too-large-to-read):** A step that needs something from hundreds of the person's records either puts them all in one prompt, which costs more with every entry and buries what matters, or reads a few and misses the rest, and nothing says which record a statement rests on.

**Ideals**

- **[Findings Traced To Records](SPECS.md#ideal-findings-traced-to-records):** What a step is told about the person's records is the part that bears on its need, and every statement names the record it rests on.

## Solutions

### [Surface useful information unasked](SPECS.md#surface-useful-information-unasked) ([`surface-useful-information-unasked`](SPECS.md#surface-useful-information-unasked))

- **Uses:** `@esoi/evolve-python-code`
- **Used by:** [Prepare information for the Mind](../SPECS.md#prepare-information-for-the-mind), [Work from the person's quests](../SPECS.md#quest-intents)
- **Entry call:** `quest_ai_runner.run("surface-useful-information-unasked", 'quest-id')`
- **Selected implementation:** **[Atomic File Prediction Store](intuition/SPECS.md#surface-useful-information-unaskedfile):** Keeps one JSON file per scope, written atomically, plus an append-only outcome log, drops expired predictions on load and swallows storage errors so a failure never reaches a turn.
- **Metric:** **[Measure implementations on real cases](../higher_mind/objectives/SPECS.md#metric-for-surface-useful-information-unasked):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]
  - **Measured by:**
    - **[measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)**

#### Top implementations of Surface useful information unasked

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | `file_store` | 100% (12 of 12 cases) | free |  |

The one in use is chosen at the deciding stage of the cascade (see the leaderboard), which can differ from the latest run ranked here.

**How it is scored:** **[Measure implementations on real cases](../higher_mind/objectives/SPECS.md#metric-for-surface-useful-information-unasked)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### [Propose cards from files](SPECS.md#propose-cards-from-files) ([`propose-cards-from-files`](SPECS.md#propose-cards-from-files))

- **Uses:** `@esoi/evolve-python-code`
- **Used by:** [Store and find cards](../../body/internal_context/SPECS.md#store-and-find-cards), [Prepare information for the Mind](../SPECS.md#prepare-information-for-the-mind)
- **Entry call:** `quest_ai_runner.run("propose-cards-from-files", {'root': '.', 'files': [], 'existing': {}})`
- **Selected implementation:** **[QAR Topic Bootstrap](cards_from_files/SPECS.md#propose-cards-from-filesqar_topic_bootstrap):** The topic cards QAR's bootstrap proposes for files no card covers: areas discovered, topics written per area, duplicates folded into the cards ``existing`` holds. Returns ``{id, name, keywords, summary, files}`` (files as paths); the bootstrap stamps, limits and writes them. With no model nothing can be identified and the answer is an empty list.
- **Metric:** **[Measure implementations on real cases](SPECS.md#metric-for-propose-cards-from-files-bound-card-growth):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]
  - **Measured by:**
    - **[measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)**
- **Metric:** **[Measure implementations on real cases](SPECS.md#metric-for-propose-cards-from-files-choose-what-to-index):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]
  - **Measured by:**
    - **[measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)**
- **Metric:** **[Measure implementations on real cases](SPECS.md#metric-for-propose-cards-from-files-label-context-cards):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.3333), (labelled-answer-check, 0.3333), (resource-metering, 0.3333)]
  - **Measured by:**
    - **[measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[labelled-answer-check](../../self/measuring_methods/SPECS.md#labelled-answer-check)**
    - **[resource-metering](../../self/measuring_methods/SPECS.md#resource-metering)**

#### Top implementations of Propose cards from files

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Bootstrap Guards against Re-Import (`bootstrap_guards`) | 100% (12 of 12 cases) | free |  |
| 2 | `repository_tidy` | 100% (12 of 12 cases) | free |  |
| 3 | `quarantine_tool` | 83% (10 of 12 cases) | free |  |

How sure: `bootstrap_guards` and `repository_tidy` are level.

The one in use is chosen at the deciding stage of the cascade (see the leaderboard), which can differ from the latest run ranked here.

2 more compared; the full list is in the results log.

**How it is scored:** **[Measure implementations on real cases](SPECS.md#metric-for-propose-cards-from-files-bound-card-growth)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### [Choose the context](SPECS.md#choose-the-context) ([`choose-the-context`](SPECS.md#choose-the-context))

**Purpose:** Gives the planner the right material at little cost, so a run starts grounded in the person's own knowledge without re-discovering it.

**Approach:** Composes the lane's context assembler, the resolver that follows a card's pointer to current text, the one ranking over cards and specification records, and the meaning index, each handed in as a seat and built on first use; a request that brings source groups is handed to digest-records-for-a-need.

**Application question:** What stores of your own knowledge may your assistant draw from?

**Out of scope:** Reading a large body of records for one need (digest-records-for-a-need), keeping and refreshing the cards themselves (Subconscious), ranking which cards a request needs (retrieve-context-within-a-token-budget does that), and acting on what was chosen.

- **Problems:**
  - **[Help That Does Not Know The Person](../../body/SPECS.md#qp2):** A general assistant answers from general knowledge. It does not know the person's quests, notes, decisions, past conversations, team or preferences, so its help is plausible but not theirs, and it can state things about their account that are not true.
- **Ideals:**
  - **[Personally Grounded Help](../../body/SPECS.md#qi2):** Every answer and action rests on the person's own goals, material and preferences, and never on another person's.
- **Uses:** [Give each request the person's own Quest context](../../body/SPECS.md#quest-context), `@hub/index-by-meaning`, `@esoi/spec-search`, `@esoi/evolve-python-code`, [Retrieve context within a token budget](context_retriever/SPECS.md#retrieve-context-within-a-token-budget)
- **Used by:** [Prepare information for the Mind](../SPECS.md#prepare-information-for-the-mind)
- **Entry call:** `quest_ai_runner.run("choose-the-context", 'What should I work on first this week?')`
- **Selected implementation:** **[Chosen Context](context_retriever/README.md):** The lane's context assembler, reference resolver, mixed card and specification search and vector index, each handed in as a seat and built on first use; each line delegates to the member that owns it.
- **Latest result:** `blind_grep`, score 0.35 (67 of 738 cases), 2026-11-05
- **Metric:** **[Measure implementations on real cases](../SPECS.md#metric-for-choose-the-context):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]
  - **Measured by:**
    - **[measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)**
- **Metric:** **[Measure implementations on real cases](../critical_thinking/esoi_application/SPECS.md#metric-for-choose-the-context-spec-selection):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.25), (reference-set-check, 0.25), (resource-metering, 0.25), (when-metrics-are-run, 0.25)]
  - **Measured by:**
    - **[measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[reference-set-check](../../self/measuring_methods/SPECS.md#reference-set-check)**
    - **[resource-metering](../../self/measuring_methods/SPECS.md#resource-metering)**
    - **[when-metrics-are-run](../../self/measuring_methods/SPECS.md#when-metrics-are-run)**
- **Metric:** **[Measure implementations on real cases](context_retriever/SPECS.md#metric-for-choose-the-context-search-cards-and-specs):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.25), (reference-set-check, 0.25), (resource-metering, 0.25), (parent-confirmation, 0.25)]
  - **Measured by:**
    - **[measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[reference-set-check](../../self/measuring_methods/SPECS.md#reference-set-check)**
    - **[resource-metering](../../self/measuring_methods/SPECS.md#resource-metering)**
    - **[parent-confirmation](../../self/measuring_methods/SPECS.md#parent-confirmation)**
- **Metric:** **[Measure implementations on real cases](context_retriever/SPECS.md#metric-for-choose-the-context-index-by-meaning):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.3333), (reference-set-check, 0.3333), (resource-metering, 0.3333)]
  - **Measured by:**
    - **[measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[reference-set-check](../../self/measuring_methods/SPECS.md#reference-set-check)**
    - **[resource-metering](../../self/measuring_methods/SPECS.md#resource-metering)**

### [Digest records for a need](SPECS.md#digest-records-for-a-need) ([`digest-records-for-a-need`](SPECS.md#digest-records-for-a-need))

**Purpose:** Lets a step that needs something from hundreds of records read all of them without a prompt that holds them, so cost and prompt size stay bounded and every finding can be traced to a record the person can open.

**Approach:** One cheap-tier sub-analysis per window of one source group returns the findings that bear on the need with the ids they rest on; an id not in the window is dropped in code; the reduce step is code; digests are cached under the need, the background and the window's content.

**Out of scope:** Choosing which cards a request reads (choose-the-context), ranking cards (retrieve-context-within-a-token-budget), building the source groups (the host that owns the records), and any claim a record does not support.

- **Problems:**
  - **[Records Too Large To Read Whole](SPECS.md#prob-records-too-large-to-read):** A step that needs something from hundreds of the person's records either puts them all in one prompt, which costs more with every entry and buries what matters, or reads a few and misses the rest, and nothing says which record a statement rests on.
- **Ideals:**
  - **[Findings Traced To Records](SPECS.md#ideal-findings-traced-to-records):** What a step is told about the person's records is the part that bears on its need, and every statement names the record it rests on.
- **Uses:** [Call a vendor's model](../../world/model_plumbing/SPECS.md#call-a-vendors-model), `@esoi/evolve-python-code`
- **Used by:** [Prepare information for the Mind](../SPECS.md#prepare-information-for-the-mind)
- **Entry call:** `quest_ai_runner.run("digest-records-for-a-need", 'What do my notes say about why I sleep badly?')`
- **Selected implementation:** **[Digest by Need (Sub-Analyses over Source Groups)](SPECS.md#digest-records-for-a-needdigest_by_need):** Reads a large body of records one source group at a time for one need. Each window of one group goes to a cheap-tier sub-analysis that returns the findings bearing on the need with the ids it rests on (an id not in the window is dropped in code); the reduce step is code (findings merged by group id, clipped to a cap). Digests are cached under the need, the background and the window's content, so an unchanged window is never read again and another need makes another digest. Windows, concurrency and the number of sub-analyses per call are capped; a group that cannot be read or answered is reported failed or skipped with its reason; a body small enough to read whole is handed on as it is. The engine is the hub's (hubofhubs.api.digest_by_need); each sub-analysis asks the hub's prompt solution find-what-records-say-about-a-need, formed from its record, so QAR holds no wording of it.
- **Metric:** **[Measure implementations on real cases](../SPECS.md#metric-for-digest-records-for-a-need):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.3333), (scripted-check, 0.3333), (reference-set-check, 0.3333)]
  - **Measured by:**
    - **[measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)**
    - **[reference-set-check](../../self/measuring_methods/SPECS.md#reference-set-check)**

#### Top implementations of Digest records for a need

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Digest by Need (Sub-Analyses over Source Groups) (`digest_by_need`) | 100% (3 of 3 cases) | free | selected |

**How it is scored:** **[Measure implementations on real cases](../SPECS.md#metric-for-digest-records-for-a-need)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### [Offer steps that similar requests needed](SPECS.md#offer-steps-that-similar-requests-needed) ([`offer-steps-that-similar-requests-needed`](SPECS.md#offer-steps-that-similar-requests-needed))

- **Uses:** `@esoi/evolve-python-code`
- **Used by:** [Prepare information for the Mind](../SPECS.md#prepare-information-for-the-mind)
- **Entry call:** No entry declared
- **Selected implementation (retired: choose another):** **[Quest Turn Reads Ahead](neural_pathways/SPECS.md#offer-steps-that-similar-requests-neededquest_turn):** Runs the hub's read-ahead inside a Quest turn: the steps a person's similar requests took are read from the log the host supplies, the ones that change nothing run through the planner's own reads and tools before the first plan, and the turn's steps are recorded when it ends.
- **Metric:** **[Measure implementations on real cases](neural_pathways/SPECS.md#metric-for-offer-steps-that-similar-requests-needed):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]
  - **Measured by:**
    - **[measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)**

#### Top implementations of Offer steps that similar requests needed

| Implementation | Result | In use |
|---|---|---|
| Quest Turn Reads Ahead (`quest_turn`, retired) | not measured | selected |

*No implementation has a recorded result yet, so the choice is not backed by a measurement.*

**How it is scored:** **[Measure implementations on real cases](neural_pathways/SPECS.md#metric-for-offer-steps-that-similar-requests-needed)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

## One level below

This intent is implemented by the sub-intents and solutions below it; each shows whether it goes deeper. A link to SPECS.md goes to a solution with no page of its own: its full specification, with its implementations, is there.

- **[Chosen Context](context_retriever/README.md)** (sub-intent): The planner reads the material the request concerns, however the request is worded.
- **[Surface useful information unasked](SPECS.md#surface-useful-information-unasked)**
- **[Propose cards from files](SPECS.md#propose-cards-from-files)**
- **[Digest records for a need](SPECS.md#digest-records-for-a-need)**: Lets a step that needs something from hundreds of records read all of them without a prompt that holds them, so cost and prompt size stay bounded and every finding can be traced to a record the person can open.
- **[Offer steps that similar requests needed](SPECS.md#offer-steps-that-similar-requests-needed)**

## Solutions from a library

- [Surface useful information unasked](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/subconscious/README.md) (`surface-useful-information-unasked`): What comes to mind for a request without being asked for: cards and facts the Subconscious offers because they are close to the request, which the Mind may take or ignore. Adopted from the library `hub`.
- [Propose cards from files](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/subconscious/README.md) (`propose-cards-from-files`): Proposes a proportionate, current set of cards for material a consumer already keeps in files, without writing them. Adopted from the library `hub`.
- [Offer steps that similar requests needed](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/subconscious/README.md) (`offer-steps-that-similar-requests-needed`): Before the Mind plans, the information a request needs is already gathered: the reads that earlier requests like it needed, and the reads a system declares for requests like it, found by nearness in meaning and run ahead because they change nothing. Adopted from the library `hub`.

## Metrics

- **[Measure implementations on real cases](SPECS.md#metric-for-persist-cards):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use. (leader `filesystem`, 14 of 14 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-store-and-find-cards-detect-stale-cards):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use. (leader `store_sha256`, 5 of 6 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-cache-cards):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use. (leader `file_cache`, 12 of 12 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-store-and-find-cards-repair-a-card-store):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use. (leader `bootstrap_guards`, 12 of 12 cases)

## Specification files

- Specifications beside the code: [quest_ai_runner/intelligence/subconscious/cards_from_files](cards_from_files/README.md), [quest_ai_runner/intelligence/subconscious/intuition](intuition/README.md), [quest_ai_runner/intelligence/subconscious/neural_pathways](neural_pathways/README.md)
- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)
- Specifications: [intent.csv](intent.csv), [problems.csv](problems.csv), [ideals.csv](ideals.csv), [solutions.csv](solutions.csv), [implementations.csv](implementations.csv), [metrics.csv](metrics.csv)
- This intent's solutions, problems and ideals are kept in the folders beside the code listed above; `esoi specs where ID` names the file of any specification

*Generated from the CSV files beside this page by `esoi readmes`. Edit the CSV files, not this page.*
