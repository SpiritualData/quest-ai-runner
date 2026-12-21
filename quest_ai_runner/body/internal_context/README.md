# Quest Context

**Vision statement:** The AI knows each person's own Quest, nobody else's.

Breadcrumb: [Top](../../../esoi/README.md) > [Quest Body](../README.md) > Quest Context

This sub-intent is an implementation of the solution `quest-context` of its parent intent [`body`](../README.md).

Opportunities: A person's Quest holds more than any one request can read, and each piece belongs to one person, so how it is fed, stored and kept apart is a question the parent solution leaves open.

## How the solutions fit together

Quest Context knows each person's own Quest and nobody else's. Card Store keeps the person's context cards where they must live. Persist Cards writes them to a folder, a vector database or Quest itself. Cache Cards serves the last listing and holds failed writes while a backend is down. Feed Context Sources tells the assistant what is new in a quest since it last looked.

## Code view

Each solution as a function call: inputs by position, parameters by name, outputs on the left.

```python
store_and_find_cards()
context_updates, open_asks = feed_context_sources(work_item, last_look_time, delivered_history, channel_client_returns, sources=sources, always_checked_channels=always_checked_channels)
stored_listing, queued_writes = cache_cards(listing, failed_writes, cache_folder=cache_folder, no_tuning=no_tuning)
load_all, read_result, write_delete_result, revision = persist_cards(write_input, id_input, backend=backend, scope=scope)
```

## Problems and ideals

**Problems**

- **[Private Data Crossing Scope](SPECS.md#prob-private-data-crosses-scope):** Data from one user, team or quest reaches another one's prompt or store, through retrieval, caches, conversation recall, shared stores or the sources fed to the AI.

**Ideals**

- **[Contained Scope](SPECS.md#ideal-contained-scope):** Data stays inside the user, team and quest it belongs to, on every read and write path.

## Solutions

### [Store and find cards](SPECS.md#store-and-find-cards) (`store-and-find-cards`)

- **Uses:** [Propose cards from files](../../intelligence/subconscious/SPECS.md#propose-cards-from-files)
- **Used by:** [State an account as it is now](../../../esoi/quest-holdings-declaration/SPECS.md#quest-account-truth), [Give each request the person's own Quest context](../SPECS.md#quest-context), [Prepare information for the Mind](../../intelligence/SPECS.md#prepare-information-for-the-mind), [Work from the person's quests](../../intelligence/SPECS.md#quest-intents)
- **Entry call:** `quest_ai_runner.run("store-and-find-cards", 'rust release')`
- **Selected implementation:** **[Quest Backend Card API from the Environment](card_store/SPECS.md#store-and-find-cardsquest-api-cards):** Keeps hub cards in the Quest backend card API named by QUEST_BASE_URL and QUEST_API_KEY, so a consumer with a Quest account passes no repository.
- **Metric:** **[Measure implementations on real cases](../../intelligence/subconscious/SPECS.md#metric-for-store-and-find-cards-detect-stale-cards):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.5), (labelled-answer-check, 0.5)]
  - **Measured by:**
    - **[measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[labelled-answer-check](../../self/measuring_methods/SPECS.md#labelled-answer-check)**
- **Metric:** **[Measure implementations on real cases](../../intelligence/subconscious/SPECS.md#metric-for-store-and-find-cards-repair-a-card-store):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]
  - **Measured by:**
    - **[measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)**

#### Top implementations of Store and find cards

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Content-Hash Fingerprint Check (`store_sha256`) | 83% (5 of 6 cases) | free |  |
| 2 | Timestamp-and-Size Baseline (`mtime_size`) | 67% (4 of 6 cases) | free |  |

The one in use is chosen at the deciding stage of the cascade (see the leaderboard), which can differ from the latest run ranked here.

**How it is scored:** **[Measure implementations on real cases](../../intelligence/subconscious/SPECS.md#metric-for-store-and-find-cards-detect-stale-cards)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### [Feed context sources](SPECS.md#feed-context-sources) (`feed-context-sources`)

**Purpose:** Help an assistant catch up on a work item where people left off, so it answers what is new and open and not what it has already seen.

**Approach:** Collect the items added to a work item since the assistant last looked and mark which of them ask for something.

**Application question:** Where do your updates come from (notes, goal updates, decisions, other channels), and what should always be checked?

**Out of scope:** Finding older background that is not new since the last look, and deciding when standing work starts (Proactivity does that) or what matters first (Prioritization does that).

- **Problems:**
  - **[Private Data Crossing Scope](SPECS.md#prob-private-data-crosses-scope):** Data from one user, team or quest reaches another one's prompt or store, through retrieval, caches, conversation recall, shared stores or the sources fed to the AI.
- **Ideals:**
  - **[Contained Scope](SPECS.md#ideal-contained-scope):** Data stays inside the user, team and quest it belongs to, on every read and write path.
- **Used by:** [Give each request the person's own Quest context](../SPECS.md#quest-context)
- **Entry call:** `quest_ai_runner.run("feed-context-sources", {'quest_id': 'quest-id'})`
- **Selected implementation:** **[The Update Engine over Its Built-in Channels](SPECS.md#feed-context-sourcesquest_channels):** Gathers what changed on a card since it was last looked at from the channels the card watches (quest notes, goal updates, decisions, reflections, insights, Drive, mail, Notion, Google Chat) into one bundle, with no Quest client until a caller builds one.
- **Metric:** **[Measure implementations on real cases](../../consciousness/request_intake/SPECS.md#metric-for-feed-context-sources):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.5), (build-a-world-for-a-request-to-act-on, 0.5)]
  - **Measured by:**
    - **[measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[build-a-world-for-a-request-to-act-on](../../self/measuring_methods/SPECS.md#build-a-world-for-a-request-to-act-on)**

#### Top implementations of Feed context sources

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | The Update Engine over Its Built-in Channels (`quest_channels`) | 100% (20 of 20 cases) | free | selected |
| 2 | Live Engine over Fake Quest Channels (`update_engine`) | 100% (20 of 20 cases) | free |  |

**How it is scored:** **[Measure implementations on real cases](../../consciousness/request_intake/SPECS.md#metric-for-feed-context-sources)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### [Cache cards](SPECS.md#cache-cards) (`cache-cards`)

**Purpose:** Keep an assistant working through a card backend outage by serving the last known listing and holding failed writes for replay.

**Approach:** Serve the last known card listing and hold every failed write for replay whenever the card backend is unreachable.

**Application question:** Where should your assistant keep a copy of your cards so it can keep working when Quest cannot be reached?

**Out of scope:** Storing cards durably or choosing which store holds them (persist-cards does that), and sharing one cache between hosts, since the file cache is single-host.

- **Problems:**
  - **[Contradictory Account State](../../../esoi/quest-holdings-declaration/SPECS.md#prob-account-state-contradicts):** What the AI says about the person's own account (which quests exist, what changed, whether a change ran) is re-derived each turn from whatever slice it read, and a change it made is not read back, so within one session it can report the same state two ways, repeat a change it already made, or propose again what it said was done.
- **Ideals:**
  - **[Consistent Account State](../SPECS.md#ideal-consistent-account-state):** What the AI says about the person's own account is true of the account when it says it, every time in a session.
- **Used by:** [Give each request the person's own Quest context](../SPECS.md#quest-context)
- **Entry call:** `quest_ai_runner.run("cache-cards")`
- **Selected implementation:** **[Durable File Cache](card_store/SPECS.md#cache-cardsfile):** Keeps a listing file and an outbox file in one directory, each written atomically through a temp file, with a lock for threads and swallowed I/O errors.
- **Metric:** **[Measure implementations on real cases](../../intelligence/subconscious/SPECS.md#metric-for-cache-cards):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]
  - **Measured by:**
    - **[measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)**

#### Top implementations of Cache cards

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Durable File Cache Under Outage Scenarios (`file_cache`) | 100% (12 of 12 cases) | free |  |
| 2 | In-Process Memory Cache (`memory_cache`) | 100% (12 of 12 cases) | free |  |
| 3 | No-Op Cache (Shipped Default of the Seam) (`null_cache`) | 50% (6 of 12 cases) | free |  |

The one in use is chosen at the deciding stage of the cascade (see the leaderboard), which can differ from the latest run ranked here.

**How it is scored:** **[Measure implementations on real cases](../../intelligence/subconscious/SPECS.md#metric-for-cache-cards)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### [Persist cards](SPECS.md#persist-cards) (`persist-cards`)

**Purpose:** Keeps context cards safe and retrievable wherever a person needs them to live, from a local folder to the Quest backend.

**Approach:** Writes, reads, lists and deletes context cards in the chosen store, with no card lost and none duplicated.

**Application question:** Where do you want your context cards kept, and who may see them?

**Out of scope:** Deciding which cards suit a turn (retrieve-context-within-a-token-budget does that), serving a listing while the backend is down and replaying failed writes (cache-cards does that), and backend-specific logic in card handling.

- **Problems:**
  - **[Private Data Crossing Scope](SPECS.md#prob-private-data-crosses-scope):** Data from one user, team or quest reaches another one's prompt or store, through retrieval, caches, conversation recall, shared stores or the sources fed to the AI.
- **Ideals:**
  - **[Contained Scope](SPECS.md#ideal-contained-scope):** Data stays inside the user, team and quest it belongs to, on every read and write path.
- **Used by:** [Give each request the person's own Quest context](../SPECS.md#quest-context)
- **Entry call:** `quest_ai_runner.run("persist-cards", 'card-1')`
- **Selected implementation:** **[Hosted Card API Repository](card_store/SPECS.md#persist-cardsquest_api):** Reads and writes cards through the host application's card API with a bearer key, choosing a private, team or organisation scope per call, resolving id collisions in favour of the write scope, and server-side embedding and search. Failures are logged loudly, counted and kept. Measured by the same conformance scenarios against an in-process fake of the documented card contract.
- **Metric:** **[Measure implementations on real cases](../../intelligence/subconscious/SPECS.md#metric-for-persist-cards):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]
  - **Measured by:**
    - **[measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)**

#### Top implementations of Persist cards

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Atomic JSON File Repository (`filesystem`) | 100% (14 of 14 cases) | free |  |
| 2 | Vector Database Repository (`qdrant`) | 100% (14 of 14 cases) | free |  |
| 3 | Hosted Card API Repository (`quest_api`) | 100% (14 of 14 cases) | free | selected |

The one in use is chosen at the deciding stage of the cascade (see the leaderboard), which can differ from the latest run ranked here.

**How it is scored:** **[Measure implementations on real cases](../../intelligence/subconscious/SPECS.md#metric-for-persist-cards)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

## One level below

This intent is implemented by the sub-intents and solutions below it; each shows whether it goes deeper. A link to SPECS.md goes to a solution with no page of its own: its full specification, with its implementations, is there.

- **[Store and find cards](SPECS.md#store-and-find-cards)**
- **[Feed context sources](SPECS.md#feed-context-sources)**: Help an assistant catch up on a work item where people left off, so it answers what is new and open and not what it has already seen.
- **[Cache cards](SPECS.md#cache-cards)**: Keep an assistant working through a card backend outage by serving the last known listing and holding failed writes for replay.
- **[Persist cards](SPECS.md#persist-cards)**: Keeps context cards safe and retrievable wherever a person needs them to live, from a local folder to the Quest backend.

## Solutions from a library

- [Store and find cards](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/body/README.md) (`store-and-find-cards`): A small store that keeps cards, the hub's own memory unit, and finds them again by words or a tag. Adopted from the library `hub`.
- [Give the AI a system's internal context](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/body/README.md) (`feed-context-sources`): Declares where the system's data lives and which World tool reads it. Specializes the library `hub`.
- [Store and find cards](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/body/README.md) (`cache-cards`): A small store that keeps cards, the hub's own memory unit, and finds them again by words or a tag. Specializes the library `hub`.
- [Store and find cards](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/body/README.md) (`persist-cards`): A small store that keeps cards, the hub's own memory unit, and finds them again by words or a tag. Specializes the library `hub`.

## Specification files

- Specifications beside the code: [quest_ai_runner/body/internal_context/card_store](card_store/README.md)
- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)
- Specifications: [intent.csv](intent.csv), [problems.csv](problems.csv), [ideals.csv](ideals.csv), [solutions.csv](solutions.csv), [implementations.csv](implementations.csv)
- This intent's solutions, problems and ideals are kept in the folders beside the code listed above; `esoi specs where ID` names the file of any specification

*Generated from the CSV files beside this page by `esoi readmes`. Edit the CSV files, not this page.*
