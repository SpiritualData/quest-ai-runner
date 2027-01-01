# Quest Context

**Vision statement:** The AI knows each person's own Quest, nobody else's.

Breadcrumb: [Top](../../../esoi/README.md) > [Quest Body](../README.md) > Quest Context

This sub-intent is an implementation of the solution `quest-context` of its parent intent [`body`](../README.md).

**Opportunities:** A person's Quest holds more than any one request can read, and each piece belongs to one person, so how it is fed, stored and kept apart is a question the parent solution leaves open.

**Description:** Queries the Quest backend for goal metadata, notes, related goals, task history, decisions and reflections, and skips Quest queries when a task is local-only. It is designed to sit inside the composite beside file and database adapters.

**Advantages:** Gives the planner the product's own structured context, including cross-environment discovery, in one source.

**Disadvantages:** It is keyed by goal and quest identifiers rather than by a free-text question, so it cannot be ranked on question-driven retrieval and is pinned by decision tests instead. Keyed by goal and quest ids against the Quest API, not by a question, so it cannot be driven offline.

**Artifacts:** [quest_ai_runner/body/internal_context/quest/quest_retrieval_adapter.py](quest/quest_retrieval_adapter.py)

## How the solutions fit together

Quest Context knows each person's own Quest and nobody else's. Card Store keeps the person's context cards where they must live. Persist Cards writes them to a folder, a vector database or Quest itself. Cache Cards serves the last listing and holds failed writes while a backend is down. Feed Context Sources tells the assistant what is new in a quest since it last looked.

## Definitions

- **Hub** ([defined in Quest AI Runner](../../../esoi/README.md)): The AI Hub of Hubs, the shared library that does the thinking any product could use: choosing what to read, planning, calling AI models, checking the work and learning from corrections.
- **Quest** ([defined in Quest AI Runner](../../../esoi/README.md)): The app where a person keeps what they are working toward, with its goals, habits, notes and tasks.
- **A quest** ([defined in Quest AI Runner](../../../esoi/README.md)): One thing a person is working toward in Quest, with everything recorded about it.
- **Representative** ([defined in Quest AI Runner](../../../esoi/README.md)): The AI character that answers for a person or a team in Quest.

## Code view

Each solution as a function call: inputs by position, parameters by name, outputs on the left.

```python
store_and_find_cards()
context_updates, open_asks = feed_context_sources(work_item, last_look_time, delivered_history, channel_client_returns, sources=sources, always_checked_channels=always_checked_channels)
load_all, read_result, write_delete_result, revision = persist_cards(write_input, id_input, backend=backend, scope=scope)
```

## Problems and ideals

**Problems**

- **[Private Data Crossing Scope](SPECS.md#prob-private-data-crosses-scope):** Data from one user, team or quest reaches another one's prompt or store, through retrieval, caches, conversation recall, shared stores or the sources fed to the AI.

**Ideals**

- **[Contained Scope](SPECS.md#ideal-contained-scope):** Data stays inside the user, team and quest it belongs to, on every read and write path.

## Solutions

### [Store and find cards](SPECS.md#store-and-find-cards) ([`store-and-find-cards`](SPECS.md#store-and-find-cards))

- **Uses:** `@esoi/evolve-python-code`, [Propose cards from files](../../intelligence/subconscious/SPECS.md#propose-cards-from-files)
- **Used by:** [State an account as it is now](../../../esoi/quest-holdings-declaration/SPECS.md#quest-account-truth), [Give each request the person's own Quest context](../SPECS.md#quest-context), [Prepare information for the Mind](../../intelligence/SPECS.md#prepare-information-for-the-mind), [Work from the person's quests](../../intelligence/SPECS.md#quest-intents)
- **Entry call:** `quest_ai_runner.run("store-and-find-cards", 'rust release')`
- **Selected implementation:** **[Quest Backend Card API from the Environment](card_store/SPECS.md#store-and-find-cardsquest-api-cards):** Keeps hub cards in the Quest backend card API named by QUEST_BASE_URL and QUEST_API_KEY, so a consumer with a Quest account passes no repository.
- **Metric:** **[Measure implementations on real cases](../../intelligence/subconscious/SPECS.md#metric-for-store-and-find-cards-detect-stale-cards):** The pass rate, passed cases out of cases run, of each implementation on the same cases, with the recorded cost as the tie-break; each run is one row of the results file pinned to the commit and the cases hash, and the leaderboard compares rows only when the hash matches. Cannot see: An edit that restores the mtime and size is trusted as unchanged, a deliberate speed trade for the mtime fast path.
  - **Formula:** [(measurement-harness, 0.5), (labelled-answer-check, 0.5)]
  - **Measured by:**
    - **[measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[labelled-answer-check](../../self/measuring_methods/SPECS.md#labelled-answer-check)**
- **Metric:** **[Measure implementations on real cases](../../intelligence/subconscious/SPECS.md#metric-for-store-and-find-cards-repair-a-card-store):** Per case: cards before and after, distinct groups, cards per group, duplicate share, groups lost, whether the cards a repair must leave alone remain and whether a run's note is still held; a case passes with one card per group, no group lost, every protected card kept and the note kept. One row per arm per run in the results log pinned to the commit and the cases hash, with no model call.
  - **Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]
  - **Measured by:**
    - **[measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)**

#### Top implementations of Store and find cards

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Content-Hash Fingerprint Check (`store_sha256`) | 83% (10 of 12 in 2 runs of 6 cases) | free |  |
| 2 | Timestamp-and-Size Baseline (`mtime_size`) | 67% (8 of 12 in 2 runs of 6 cases) | free |  |

How sure: not yet. The lead of `store_sha256` over `mtime_size` isn't enough to expect the same on other cases, and more would settle it.

**How it is scored:** **[Measure implementations on real cases](../../intelligence/subconscious/SPECS.md#metric-for-store-and-find-cards-detect-stale-cards)**. The pass rate, passed cases out of cases run, of each implementation on the same cases, with the recorded cost as the tie-break; each run is one row of the results file pinned to the commit and the cases hash, and the leaderboard compares rows only when the hash matches.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### [Feed context sources](SPECS.md#feed-context-sources) ([`feed-context-sources`](SPECS.md#feed-context-sources))

**Purpose:** Help an assistant catch up on a work item where people left off, so it answers what is new and open and not what it has already seen.

**Approach:** Collect the items added to a work item since the assistant last looked and mark which of them ask for something.

**Application question:** Where do your updates come from (notes, goal updates, decisions, other channels), and what should always be checked?

**Out of scope:** Finding older background that is not new since the last look, and deciding when standing work starts (Proactivity does that) or what matters first (Prioritization does that).

**Normally carried out by:** the context feed (automation)

- **Problems:**
  - **[Private Data Crossing Scope](SPECS.md#prob-private-data-crosses-scope):** Data from one user, team or quest reaches another one's prompt or store, through retrieval, caches, conversation recall, shared stores or the sources fed to the AI.
- **Ideals:**
  - **[Contained Scope](SPECS.md#ideal-contained-scope):** Data stays inside the user, team and quest it belongs to, on every read and write path.
- **Uses:** `@esoi/evolve-python-code`
- **Used by:** [Give each request the person's own Quest context](../SPECS.md#quest-context)
- **Entry call:** `quest_ai_runner.run("feed-context-sources", {'quest_id': 'quest-id'})`
- **Selected implementation:** **[The Update Engine over Its Built-in Channels](SPECS.md#feed-context-sourcesquest_channels):** Gathers what changed on a card since it was last looked at from the channels the card watches (quest notes, goal updates, decisions, reflections, insights, Drive, mail, Notion, Google Chat) into one bundle, with no Quest client until a caller builds one.
- **Metric:** **[Measure implementations on real cases](../../consciousness/request_intake/SPECS.md#metric-for-feed-context-sources):** The pass rate, passed cases out of cases run, of the live implementation on the rule's cases, recorded as a row of the results file pinned to the commit and the cases hash; a rule holds or does not, so the implementations are never ranked and a deliberately broken baseline must fail the same cases. Cannot see: Covers the quest channels only; Drive, inbound mail, Notion and chat sources need real accounts. The cases state rules the code already follows, so passing is a regression pin, not evidence a rule is right.
  - **Formula:** [(measurement-harness, 0.5), (build-a-world-for-a-request-to-act-on, 0.5)]
  - **Measured by:**
    - **[measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[build-a-world-for-a-request-to-act-on](../../self/measuring_methods/SPECS.md#build-a-world-for-a-request-to-act-on)**

#### Top implementations of Feed context sources

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | The Update Engine over Its Built-in Channels (`quest_channels`) | 100% (40 of 40 in 2 runs of 20 cases) | free | selected |
| 2 | Live Engine over Fake Quest Channels (`update_engine`) | 100% (40 of 40 in 2 runs of 20 cases) | free |  |

How sure: `quest_channels` and `update_engine` are level.

**How it is scored:** **[Measure implementations on real cases](../../consciousness/request_intake/SPECS.md#metric-for-feed-context-sources)**. The pass rate, passed cases out of cases run, of the live implementation on the rule's cases, recorded as a row of the results file pinned to the commit and the cases hash; a rule holds or does not, so the implementations are never ranked and a deliberately broken baseline must fail the same cases.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### [Persist cards](SPECS.md#persist-cards) ([`persist-cards`](SPECS.md#persist-cards))

**Purpose:** Keeps context cards safe and retrievable wherever a person needs them to live, from a local folder to the Quest backend.

**Approach:** Writes, reads, lists and deletes context cards in the chosen store, with no card lost and none duplicated.

**Application question:** Who may see your context cards?

**Out of scope:** Deciding which cards suit a turn (retrieve-context-within-a-token-budget does that), serving a listing while the backend is down and replaying failed writes (cache-cards does that), and backend-specific logic in card handling.

**Normally carried out by:** the card store (automation)

- **Problems:**
  - **[Private Data Crossing Scope](SPECS.md#prob-private-data-crosses-scope):** Data from one user, team or quest reaches another one's prompt or store, through retrieval, caches, conversation recall, shared stores or the sources fed to the AI.
- **Ideals:**
  - **[Contained Scope](SPECS.md#ideal-contained-scope):** Data stays inside the user, team and quest it belongs to, on every read and write path.
- **Uses:** `@esoi/evolve-python-code`
- **Used by:** [Give each request the person's own Quest context](../SPECS.md#quest-context)
- **Entry call:** `quest_ai_runner.run("persist-cards", 'card-1')`
- **Selected implementation:** **[Hosted Card API Repository](card_store/SPECS.md#persist-cardsquest_api):** Reads and writes cards through the host application's card API with a bearer key, choosing a private, team or organisation scope per call, resolving id collisions in favour of the write scope, and server-side embedding and search. Failures are logged loudly, counted and kept. Measured by the same conformance scenarios against an in-process fake of the documented card contract.
- **Metric:** **[Measure implementations on real cases](../../intelligence/subconscious/SPECS.md#metric-for-persist-cards):** The pass rate, passed cases out of cases run, of the live implementation on the rule's cases, recorded as a row of the results file pinned to the commit and the cases hash; a rule holds or does not, so the implementations are never ranked and a deliberately broken baseline must fail the same cases. Cannot see: A Qdrant server and the live Quest API are not driven, and the fake follows the documented contract.
  - **Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]
  - **Measured by:**
    - **[measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)**

#### Top implementations of Persist cards

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Atomic JSON File Repository (`filesystem`) | 100% (28 of 28 in 2 runs of 14 cases) | free |  |
| 2 | Vector Database Repository (`qdrant`) | 100% (56 of 56 in 4 runs of 14 cases) | free |  |
| 3 | Hosted Card API Repository (`quest_api`) | 100% (56 of 56 in 4 runs of 14 cases) | free | selected |

How sure: `filesystem` and `qdrant`, `quest_api` are level.

The one in use is chosen at the deciding stage of the cascade (see the leaderboard), which can differ from the latest run ranked here.

**How it is scored:** **[Measure implementations on real cases](../../intelligence/subconscious/SPECS.md#metric-for-persist-cards)**. The pass rate, passed cases out of cases run, of the live implementation on the rule's cases, recorded as a row of the results file pinned to the commit and the cases hash; a rule holds or does not, so the implementations are never ranked and a deliberately broken baseline must fail the same cases.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

## One level below

This intent is implemented by the sub-intents and solutions below it; each shows whether it goes deeper. A link to SPECS.md goes to a solution with no page of its own: its full specification, with its implementations, is there.

- **[Store and find cards](SPECS.md#store-and-find-cards)**
- **[Feed context sources](SPECS.md#feed-context-sources)**: Help an assistant catch up on a work item where people left off, so it answers what is new and open and not what it has already seen.
- **[Persist cards](SPECS.md#persist-cards)**: Keeps context cards safe and retrievable wherever a person needs them to live, from a local folder to the Quest backend.

## Solutions from a library

- [Store and find cards](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/body/README.md) (`store-and-find-cards`): A small store that keeps cards, the hub's own memory unit, and finds them again by words or a tag. Adopted from the library `hub`.

## Specification files

- Specifications beside the code: [quest_ai_runner/body/internal_context/card_store](card_store/README.md)
- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)
- Specifications: [intent.csv](intent.csv), [problems.csv](problems.csv), [ideals.csv](ideals.csv), [solutions.csv](solutions.csv), [implementations.csv](implementations.csv)
- This intent's solutions, problems and ideals are kept in the folders beside the code listed above; `esoi specs where ID` names the file of any specification

*Generated from the CSV files beside this page by `esoi readmes`. Edit the CSV files, not this page.*
