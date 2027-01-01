# Transitional Hub Parts

**Vision statement:** Quest AI Runner's copies of hub intelligence stand here until the hub's own parts take their place.

Breadcrumb: [Top](../README.md) > Transitional Hub Parts

This sub-intent is an implementation of the solution `fit-the-hub-to-quest` of its parent intent [`quest-ai-runner`](../README.md).

**Description [human]:** Spec-only intent: the Quest AI Runner solutions that specialize or duplicate a hub solution and wait in the hub-migration backlog; each moves to the hub when the hub's arm wins by metric. Its artifacts name the code folders.

**Advantages [human]:** What is Quest's own and what is hub intelligence are told apart in the structure, so the backlog is one list.

**Disadvantages [human]:** A spec-only intent: its code stays in the folders its artifacts name until each part moves to the hub.

**Artifacts:** [quest_ai_runner/intelligence](../../quest_ai_runner/intelligence); [quest_ai_runner/body](../../quest_ai_runner/body); [quest_ai_runner/consciousness](../../quest_ai_runner/consciousness); [quest_ai_runner/world](../../quest_ai_runner/world)

## Definitions

- **Hub** ([defined in Quest AI Runner](../README.md)): The AI Hub of Hubs, the shared library that does the thinking any product could use: choosing what to read, planning, calling AI models, checking the work and learning from corrections.
- **Quest** ([defined in Quest AI Runner](../README.md)): The app where a person keeps what they are working toward, with its goals, habits, notes and tasks.
- **A quest** ([defined in Quest AI Runner](../README.md)): One thing a person is working toward in Quest, with everything recorded about it.
- **Representative** ([defined in Quest AI Runner](../README.md)): The AI character that answers for a person or a team in Quest.

## Code view

Each solution as a function call: inputs by position, parameters by name, outputs on the left.

```python
stored_listing, queued_writes = cache_cards(listing, failed_writes, cache_folder=cache_folder, no_tuning=no_tuning)
recent_records = recall_recent_context(record_input, load_input, file_store=file_store, scope_keys=scope_keys)
```

## Problems and ideals

**Problems**

- **[Unreliable Help With The App](SPECS.md#prob-app-help-unreliable):** Questions about how to use Quest, or what its AI can do for the person, are answered from guesses instead of the product's documentation and actual reach: the AI describes a capability it does not have, or says it cannot do something it can.

## Solutions

### [Cache cards](SPECS.md#cache-cards) ([`cache-cards`](SPECS.md#cache-cards))

**Purpose:** Keep an assistant working through a card backend outage by serving the last known listing and holding failed writes for replay.

**Approach:** Serve the last known card listing and hold every failed write for replay whenever the card backend is unreachable.

**Out of scope:** Storing cards durably or choosing which store holds them (persist-cards does that), and sharing one cache between hosts, since the file cache is single-host.

**Normally carried out by:** the card store (automation)

- **Problems:**
  - **[Contradictory Account State](../quest-holdings-declaration/SPECS.md#prob-account-state-contradicts):** What the AI says about the person's own account (which quests exist, what changed, whether a change ran) is re-derived each turn from whatever slice it read, and a change it made is not read back, so within one session it can report the same state two ways, repeat a change it already made, or propose again what it said was done.
- **Ideals:**
  - **[Consistent Account State](../../quest_ai_runner/body/SPECS.md#ideal-consistent-account-state):** What the AI says about the person's own account is true of the account when it says it, every time in a session.
- **Uses:** `@esoi/evolve-python-code`
- **Used by:** [Fit the hub to Quest](../../quest_ai_runner/README.md)
- **Entry call:** `quest_ai_runner.run("cache-cards")`
- **Selected implementation:** **[Durable File Cache](../../quest_ai_runner/body/internal_context/card_store/SPECS.md#cache-cardsfile):** Keeps a listing file and an outbox file in one directory, each written atomically through a temp file, with a lock for threads and swallowed I/O errors.
- **Metric:** **[Measure implementations on real cases](../../quest_ai_runner/intelligence/subconscious/SPECS.md#metric-for-cache-cards):** The pass rate, passed cases out of cases run, of each implementation on the same cases, with the recorded cost as the tie-break; each run is one row of the results file pinned to the commit and the cases hash, and the leaderboard compares rows only when the hash matches. Cannot see: The shipped null cache and an in-process double lose the listing and the outbox, and the file cache is single-host, so a card backend shared by several hosts has no shared cache.
  - **Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]
  - **Measured by:**
    - **[measurement-harness](../../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)**
    - **[scripted-check](../../quest_ai_runner/self/measuring_methods/SPECS.md#scripted-check)**

#### Top implementations of Cache cards

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Durable File Cache Under Outage Scenarios (`file_cache`) | 100% (48 of 48 in 4 runs of 12 cases) | free |  |
| 2 | In-Process Memory Cache (`memory_cache`) | 100% (48 of 48 in 4 runs of 12 cases) | free |  |
| 3 | No-Op Cache (Shipped Default of the Seam) (`null_cache`) | 50% (24 of 48 in 4 runs of 12 cases) | free |  |

How sure: `file_cache` and `memory_cache` are level.

**How it is scored:** **[Measure implementations on real cases](../../quest_ai_runner/intelligence/subconscious/SPECS.md#metric-for-cache-cards)**. The pass rate, passed cases out of cases run, of each implementation on the same cases, with the recorded cost as the tie-break; each run is one row of the results file pinned to the commit and the cases hash, and the leaderboard compares rows only when the hash matches.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### [Recall recent context](SPECS.md#recall-recent-context) ([`recall-recent-context`](SPECS.md#recall-recent-context))

**Purpose:** Hands the next turn of a conversation the cards its last turns already found, so a short follow-up needs no restating.

**Approach:** Stores each turn's selected cards under the work item's key and returns the relevant ones at the start of the next turn.

**Out of scope:** Finding cards by meaning, and a follow-up that shares no words with the earlier turns it refers to.

**Normally carried out by:** the card store (automation)

- **Problems:**
  - **[Private Data Crossing Scope](../../quest_ai_runner/body/internal_context/SPECS.md#prob-private-data-crosses-scope):** Data from one user, team or quest reaches another one's prompt or store, through retrieval, caches, conversation recall, shared stores or the sources fed to the AI.
- **Ideals:**
  - **[Contained Scope](../../quest_ai_runner/body/internal_context/SPECS.md#ideal-contained-scope):** Data stays inside the user, team and quest it belongs to, on every read and write path.
- **Uses:** `@esoi/evolve-python-code`
- **Used by:** [Fit the hub to Quest](../../quest_ai_runner/README.md)
- **Entry call:** `quest_ai_runner.run("recall-recent-context", 'quest-id')`
- **Selected implementation:** **[Lexical-Gated Scoped File Store](../../quest_ai_runner/intelligence/higher_mind/objectives/SPECS.md#recall-recent-contextfile):** Keeps one small JSON file per scope (conversation, work item, global), merges them with the narrowest scope winning, drops records whose scope tags do not match the requested work item, and passes only cards that clear a no-model lexical overlap gate weighted by scope and recency. The immediately previous turn's conversation cards pass automatically on a follow-up.
- **Metric:** **[Measure implementations on real cases](../../quest_ai_runner/intelligence/higher_mind/objectives/SPECS.md#metric-for-recall-recent-context):** The pass rate, passed cases out of cases run, of each implementation on the same cases, with the recorded cost as the tie-break; each run is one row of the results file pinned to the commit and the cases hash, and the leaderboard compares rows only when the hash matches. Cannot see: Only the lexical gate is scored, and RCT-010 pins that a paraphrase sharing no word is missed. Item-level ranking (render_recent_cards, build_item_usage_hint) is covered only by tests/test_recent_context.py.
  - **Formula:** [(measurement-harness, 0.3333), (reference-set-check, 0.3333), (resource-metering, 0.3333)]
  - **Measured by:**
    - **[measurement-harness](../../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)**
    - **[reference-set-check](../../quest_ai_runner/self/measuring_methods/SPECS.md#reference-set-check)**
    - **[resource-metering](../../quest_ai_runner/self/measuring_methods/SPECS.md#resource-metering)**

#### Top implementations of Recall recent context

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | `file_store_filter` | 90% (9 of 10 cases) | free |  |
| 2 | `last_turn` | 60% (12 of 20 in 2 runs of 10 cases) | free |  |

How sure: not yet. The lead of `file_store_filter` over `last_turn` isn't enough to expect the same on other cases, and more would settle it.

**How it is scored:** **[Measure implementations on real cases](../../quest_ai_runner/intelligence/higher_mind/objectives/SPECS.md#metric-for-recall-recent-context)**. The pass rate, passed cases out of cases run, of each implementation on the same cases, with the recorded cost as the tie-break; each run is one row of the results file pinned to the commit and the cases hash, and the leaderboard compares rows only when the hash matches.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

## One level below

This intent is implemented by the sub-intents and solutions below it; each shows whether it goes deeper. A link to SPECS.md goes to a solution with no page of its own: its full specification, with its implementations, is there.

- **[Cache cards](SPECS.md#cache-cards)**: Keep an assistant working through a card backend outage by serving the last known listing and holding failed writes for replay.
- **[Recall recent context](SPECS.md#recall-recent-context)**: Hands the next turn of a conversation the cards its last turns already found, so a short follow-up needs no restating.

## Specification files

- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)
- Specifications: [intent.csv](intent.csv), [problems.csv](problems.csv), [ideals.csv](ideals.csv), [solutions.csv](solutions.csv), [implementations.csv](implementations.csv), [metrics.csv](metrics.csv)

*Generated from the CSV files beside this page by `esoi readmes`. Edit the CSV files, not this page.*
