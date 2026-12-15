# Specifications of internal_context

**Quest Context**
*Generated from the CSV files in this folder by `esoi check --write-docs` (or `esoi specs pages`). You may edit the fields below, here on GitHub or in an editor: write each field as `**Name**: text`, a list as bullets, a new specification as a `### new` heading with its fields under the kind it belongs to. A field written by a person carries `[human]` inside its bold name (generated; leave it as it is). Then run `esoi specs apply`, which writes your changes into the CSV files; `esoi check` reports a page with changes not yet applied. Lines that start with `>` are generated and are not read back.*

**Go to**: [Overview of this folder](README.md) · Parent intent: [Quest Body](../SPECS.md#body)

## Intent

### internal_context

<!-- esoi-base: name=ae78bb0c vision_statement=d851e8c8 implements=6643fd32 opportunities=b4d80129 artifacts=e42c951e disadvantages=4e960eb4 advantages=a6fdfe5c description=e46e56d4 solution_coherence=dfb384bb -->

**Name**: Quest Context

**Vision statement**: The AI knows each person's own Quest, nobody else's.

**Implements**: [quest-context](../SPECS.md#quest-context) (Quest Context)

**Opportunities**: A person's Quest holds more than any one request can read, and each piece belongs to one person, so how it is fed, stored and kept apart is a question the parent solution leaves open.

**Artifacts**:
- [quest_ai_runner/body/internal_context/quest/quest_retrieval_adapter.py](quest/quest_retrieval_adapter.py)

**Disadvantages**: It is keyed by goal and quest identifiers rather than by a free-text question, so it cannot be ranked on question-driven retrieval and is pinned by decision tests instead. Keyed by goal and quest ids against the Quest API, not by a question, so it cannot be driven offline.

**Advantages**: Gives the planner the product's own structured context, including cross-environment discovery, in one source.

**Description**: Queries the Quest backend for goal metadata, notes, related goals, task history, decisions and reflections, and skips Quest queries when a task is local-only. It is designed to sit inside the composite beside file and database adapters.

**Solution coherence**: Quest Context knows each person's own Quest and nobody else's. Card Store keeps the person's context cards where they must live. Persist Cards writes them to a folder, a vector database or Quest itself. Cache Cards serves the last listing and holds failed writes while a backend is down. Feed Context Sources tells the assistant what is new in a quest since it last looked.

> Not filled in (add a line such as `**Solution diagram**: text` to fill one): Solution diagram.

## Problems

### prob-private-data-crosses-scope

<!-- esoi-base: name=cdee5784 description=e5690a32 who_has_it=12835274 significance=408dc1a0 impediment=bc8f3a08 workarounds=f10fe7f0 solution_ids=49245a56 ideal_ids=4b0bb344 parent_problem_ids=4421a273 -->

**Name**: Private Data Crossing Scope

**Description**: Data from one user, team or quest reaches another one's prompt or store, through retrieval, caches, conversation recall, shared stores or the sources fed to the AI.

**Who has it**: People whose private notes and decisions could be shown to someone else, and the operators responsible for them.

**Significance**: A cross-scope leak breaks the promise a personal assistant makes first, and one incident can end a person's trust.

**Impediment**: Each read path, store and cache has its own scope key, new paths are added often, and a leak is silent: the answer simply contains the wrong person's fact.

**Workarounds**: Row-level filters in the database, per-request scope arguments, and review of each new path.

**Solution ids**:
- [quest-context](../SPECS.md#quest-context) (Quest Context)
- [recall-recent-context](../../intelligence/higher_mind/objectives/SPECS.md#recall-recent-context) (Recall Recent Context)
- [feed-context-sources](#feed-context-sources) (Feed Context Sources)
- [persist-cards](#persist-cards) (Persist Cards)

**Ideal ids**:
- [ideal-contained-scope](#ideal-contained-scope) (Contained Scope)

**Parent problem ids**:
- [QP2](../SPECS.md#qp2) (Help That Does Not Know The Person)

> Not filled in (add a line such as `**Constraints**: text` to fill one): Constraints.

## Ideals

### ideal-contained-scope

<!-- esoi-base: name=996c3165 principle=92f04156 state_description=0b1a58a5 hints_of_measurement=e8b078f9 problem_ids=94d76bfd solution_ids=c0c3b6f7 parent_ideal_ids=4b361c2b -->

**Name**: Contained Scope

**Principle**: Data stays inside the user, team and quest it belongs to, on every read and write path.

**State description**: No retrieval, cache, recall, store or feed returns another scope's content, and what is stored comes back exactly.

**Hints of measurement**: Cross-scope probes return nothing; stored items round-trip; fences hold on each backend.

**Problem ids**:
- [prob-private-data-crosses-scope](#prob-private-data-crosses-scope) (Private Data Crossing Scope)

**Solution ids**:
- [quest-context](../SPECS.md#quest-context) (Quest Context)
- [feed-context-sources](#feed-context-sources) (Feed Context Sources)
- [persist-cards](#persist-cards) (Persist Cards)
- [recall-recent-context](../../intelligence/higher_mind/objectives/SPECS.md#recall-recent-context) (Recall Recent Context)

**Parent ideal ids**:
- [QI2](../SPECS.md#qi2) (Personally Grounded Help)

## Solutions

> **Solutions of this intent at a glance** (generated)
>
> - [card-store](#card-store) Chosen now: [Quest backend card API from the environment](card_store/SPECS.md#card-storequest-api-cards) (it is the one selected). [Content-hash fingerprint check](#card-storestore_sha256) is a challenger at offline.
> - [feed-context-sources](#feed-context-sources): Collect the items added to a work item since the assistant last looked and mark which of them ask for something. Chosen now: [The update engine over its built-in channels](#feed-context-sourcesquest_channels) (it is the one selected and the metric determines it best, 20 of 20 cases).
> - [cache-cards](#cache-cards): Serve the last known card listing and hold every failed write for replay whenever the card backend is unreachable. Chosen now: [Durable file cache](card_store/SPECS.md#cache-cardsfile) (it is the one selected). [Durable file cache under outage scenarios](#cache-cardsfile_cache) is a challenger at offline.
> - [persist-cards](#persist-cards): Writes, reads, lists and deletes context cards in the chosen store, with no card lost and none duplicated. Chosen now: [Hosted card API repository](card_store/SPECS.md#persist-cardsquest_api) (it is the one selected). [Atomic JSON file repository](#persist-cardsfilesystem) is a challenger at offline.

### card-store

<!-- esoi-base: name=3706b57f metric_ids=059f53ca implementations=b9d536f2 interface_name=354b846b selected=e161a9de authoritative_metric_id=f474611b adopts=5fd31fef -->

> Chosen now: [Quest backend card API from the environment](card_store/SPECS.md#card-storequest-api-cards) (it is the one selected). [Content-hash fingerprint check](#card-storestore_sha256) is a challenger at offline.

**Name**: Card Store

**Description**:

**Purpose**:

**Approach**:

**Measures of success**:

**Milestones**:

**Metric ids**:
- [metric-detect-stale-cards](../../intelligence/subconscious/SPECS.md#metric-detect-stale-cards) (Staleness detection precision and recall over mutation cases)
- [metric-repair-a-card-store](../../intelligence/subconscious/SPECS.md#metric-repair-a-card-store) (Cards per source-file group and duplicate share after a repair of an inflated...)

**Implementations**:
- [store_sha256](#card-storestore_sha256) (Content-hash fingerprint check)
- [mtime_size](#card-storemtime_size) (Timestamp-and-size baseline)
- [quarantine_tool](#card-storequarantine_tool) (Card quarantine tool)
- [repository_tidy](card_store/SPECS.md#card-storerepository_tidy) (Repository tidy)
- [local_folder_tidy](card_store/SPECS.md#card-storelocal_folder_tidy) (Tidy at open of a local folder)
- [no_cleanup](#card-storeno_cleanup) (Store as copy mode leaves it)
- [qar-card-repository](card_store/SPECS.md#card-storeqar-card-repository) (QAR card repository)
- [quest-api-cards](card_store/SPECS.md#card-storequest-api-cards) (Quest backend card API from the environment)

**Interface name**: CardKeeping

**Selected**: [quest-api-cards](card_store/SPECS.md#card-storequest-api-cards) (Quest backend card API from the environment)

**Authoritative metric id**: [metric-detect-stale-cards](../../intelligence/subconscious/SPECS.md#metric-detect-stale-cards) (Staleness detection precision and recall over mutation cases)

**Adopts**: @hub/card-store

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations**: text`.

> Not filled in (add a line such as `**Out of scope**: text` to fill one): Out of scope, Research question, Knowledge, Tags, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Application answer, Problem ids, Ideal ids, Certainty, Change driver, Delegates to, Specializes.

### feed-context-sources

<!-- esoi-base: name=215cb2da description=dcc7bc61 purpose=fa87a1d9 approach=8eae9800 out_of_scope=8be3ee72 measures_of_success=b22adf77 milestones=16a51e0a knowledge=169a78c4 parameters=89c76700 inputs=e53b4dc9 outputs=939ccfed effects=117343e7 usage_notes=5fcf1fa6 application_question=49705fc0 problem_ids=94d76bfd ideal_ids=4b0bb344 metric_ids=df7f5898 implementations=bcf6eeed interface_name=91655d0c selected=51e31a53 authoritative_metric_id=df7f5898 delegates_to=4e098af0 specializes=9564e16e milestones_sentence=23760c2e -->

> Chosen now: [The update engine over its built-in channels](#feed-context-sourcesquest_channels) (it is the one selected and the metric determines it best, 20 of 20 cases).

**Name**: Feed Context Sources

**Description**: The AI catches up on what is new in a quest since it last looked.

**Purpose**: Help an assistant catch up on a work item where people left off, so it answers what is new and open and not what it has already seen.

**Approach**: Collect the items added to a work item since the assistant last looked and mark which of them ask for something.

**Out of scope**: Finding older background that is not new since the last look, and deciding when standing work starts (Proactivity does that) or what matters first (Prioritization does that).

**Measures of success**: The exact set of offered items and open asks matches the stated rules on synthetic quests: own words in, assistant echoes and unattributed notes out, answered and seen items not repeated, bounds respected. Standing conditions: Keep age and count bounds holding.

**Milestones**:
- exact-set-offered [met=2026-10-22 | metric=metric-feed-context-sources@tier-2]
  - **Sentence**: The exact set of offered items and open asks matches the stated rules on the synthetic quests, with the age and count bounds holding.
- consumer-quest-autopilot [metric=metric-feed-context-sources@tier-2]
  - **Sentence**: Every consumer of a quest (an autopilot pass, an interactive session, a chat run) sees what is new since it last looked, from the quest's linked and category collections, goal updates, notes, context entries and human_context files, written in full to CONTEXT_UPDATES.md in the quest folder with only an index in the prompt, and a failed run does not consume the news.

**Knowledge**: A live run once treated a habit log and a daily reflection as asks and later reported them as still owed, so channels declare whether they carry asks. A reply written after a note is not proof the note was handled, and an assistant hearing its own words echoed back wastes budget. Card-scoped channels are relevant by where they were written, while user-scoped ones need a relevance judgment.

**Parameters**: The sources to watch and the channels always checked; each source declares a name, a one-line description, and flags for whether its items need a relevance judgment, an admission judgment, tracking as asks, or relaying onto the work item.

**Inputs**: The work item, the time of the last look (optional) and the history of what was already delivered, plus whatever each channel's client returns (notes, goal updates, decisions, and similar).

**Outputs**: A bundle of context updates, each with an item id, its text and author, and whether it needs a response, plus the set of open asks.

**Effects**: Advances the consumer's watermark of what has been seen (for an autopilot run, only after the run is reported done) and may record asks for later tracking; writes CONTEXT_UPDATES.md in the quest folder when one is known. Sources never raise: a source that fails reports an empty result and says why.

**Usage notes**: Call at the start of a turn or task for a work item and render the bundle into the prompt. Add a channel by implementing the source interface and setting its flags honestly, since a wrong asks flag turns a person's diary into owed answers.

**Application question**: Where do your updates come from (notes, goal updates, decisions, other channels), and what should always be checked?

**Problem ids**:
- [prob-private-data-crosses-scope](#prob-private-data-crosses-scope) (Private Data Crossing Scope)

**Ideal ids**:
- [ideal-contained-scope](#ideal-contained-scope) (Contained Scope)

**Metric ids**:
- [metric-feed-context-sources](../../consciousness/request_intake/SPECS.md#metric-feed-context-sources) (Update-offering correctness over synthetic quest channels)

**Implementations**:
- [base](#feed-context-sourcesbase) (Source interface with shared channel flags)
- [update_engine](#feed-context-sourcesupdate_engine) (Live engine over fake quest channels)
- [quest_channels](#feed-context-sourcesquest_channels) (The update engine over its built-in channels)
- [quest_collections](#feed-context-sourcesquest_collections) (Collections that belong to the quest, found without a spec)
- [folder_files](#feed-context-sourcesfolder_files) (Files added to the quest folder's human_context)
- [context_file](#feed-context-sourcescontext_file) (One rolling CONTEXT_UPDATES file per quest folder, per-consumer watermarks)

**Interface name**: ContextFeeding;ContextSource

**Selected**: [quest_channels](#feed-context-sourcesquest_channels) (The update engine over its built-in channels)

**Authoritative metric id**: [metric-feed-context-sources](../../consciousness/request_intake/SPECS.md#metric-feed-context-sources) (Update-offering correctness over synthetic quest channels)

**Delegates to**:
- [proactivity](../../intelligence/SPECS.md#proactivity) (Proactivity)
- [prioritization](../../consciousness/SPECS.md#prioritization) (Prioritization)

**Specializes**: @hub/internal-context

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations**: text`.

> Not filled in (add a line such as `**Research question**: text` to fill one): Research question, Tags, Application answer, Certainty, Change driver, Adopts.

### cache-cards

<!-- esoi-base: name=ab313111 description=ef2ca9d9 purpose=b28ae7a2 approach=212a8572 out_of_scope=08dc82d5 measures_of_success=4ee7ec32 milestones=bf7d5642 knowledge=8196116e parameters=025de030 inputs=987238c3 outputs=904ef098 effects=bc4ed905 usage_notes=a50e6556 application_question=56366309 problem_ids=2ef331ed ideal_ids=7a8dcd91 metric_ids=bd16730c implementations=7191c4b6 interface_name=651b3c4d selected=3b9c358f authoritative_metric_id=bd16730c delegates_to=2d0cdb74 specializes=5fd31fef milestones_sentence=85505bc6 -->

> Chosen now: [Durable file cache](card_store/SPECS.md#cache-cardsfile) (it is the one selected). [Durable file cache under outage scenarios](#cache-cardsfile_cache) is a challenger at offline.

**Name**: Cache Cards

**Description**: A card backend outage costs the person no write.

**Purpose**: Keep an assistant working through a card backend outage by serving the last known listing and holding failed writes for replay.

**Approach**: Serve the last known card listing and hold every failed write for replay whenever the card backend is unreachable.

**Out of scope**: Storing cards durably or choosing which store holds them (persist-cards does that), and sharing one cache between hosts, since the file cache is single-host.

**Measures of success**: On a card API that can go down, callers see identical behaviour, the stored listing is served on a cold start, and every failed write is replayed. Standing conditions: Keep caller-visible behaviour the same with or without a cache. Keep the outage loud. Keep the listing across restarts. Lose no failed write.

**Milestones**:
- outage-cases-passed [met=2026-10-22 | metric=metric-cache-cards@tier-2]
  - **Sentence**: Outage cases passed by the file cache: 12 of 12, including a cold start during an outage and every failed write replayed.
- outage-cases-passed-2 [metric=metric-cache-cards@tier-2]
  - **Sentence**: Outage cases passed by a cache shared across hosts, so every host serves the same listing.

**Knowledge**: The repository never depends on a cache for correctness, and every backend failure is logged, counted and surfaced as a degraded status. A cold start during an outage is the case that separates a durable cache from a memory one. A file cache is single-host.

**Parameters**: The folder where the cache is kept (memory only when none is given). The seam has no tuning parameters.

**Inputs**: A full or delta listing with its latest update time, and failed writes as card id, card and team id.

**Outputs**: The stored listing with its update time, or none, and the queued writes oldest first.

**Effects**: Stores the listing and an outbox on each call; the durable cache writes files atomically and swallows its own I/O errors.

**Usage notes**: Choose the durable cache for any lane that must survive an outage across restarts; keep the null cache where failing loudly is wanted. Check the repository's health status to see degradation.

**Application question**: Where should your assistant keep a copy of your cards so it can keep working when Quest cannot be reached?

**Problem ids**:
- [prob-account-state-contradicts](../SPECS.md#prob-account-state-contradicts) (Contradictory Account State)

**Ideal ids**:
- [ideal-consistent-account-state](../SPECS.md#ideal-consistent-account-state) (Consistent Account State)

**Metric ids**:
- [metric-cache-cards](../../intelligence/subconscious/SPECS.md#metric-cache-cards) (Outage resilience of the card repository)

**Implementations**:
- [null](card_store/SPECS.md#cache-cardsnull) (Card repository with a cache seam and a null cache)
- [file](card_store/SPECS.md#cache-cardsfile) (Durable file cache)
- [null_cache](#cache-cardsnull_cache) (No-op cache (shipped default of the seam))
- [memory_cache](#cache-cardsmemory_cache) (In-process memory cache)
- [file_cache](#cache-cardsfile_cache) (Durable file cache under outage scenarios)

**Interface name**: CardCache

**Selected**: [file](card_store/SPECS.md#cache-cardsfile) (Durable file cache)

**Authoritative metric id**: [metric-cache-cards](../../intelligence/subconscious/SPECS.md#metric-cache-cards) (Outage resilience of the card repository)

**Delegates to**:
- [persist-cards](#persist-cards) (Persist Cards)

**Specializes**: @hub/card-store

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations**: text`.

> Not filled in (add a line such as `**Research question**: text` to fill one): Research question, Tags, Application answer, Certainty, Change driver, Adopts.

### persist-cards

<!-- esoi-base: name=9e647c51 description=c0067f16 purpose=53a4718b approach=6bde005e out_of_scope=49cf2130 measures_of_success=1c4a9ef0 milestones=1e534627 knowledge=38e5e4d9 parameters=9b3ef4ee inputs=2ce862e2 outputs=5fa8080e effects=1e25f56a usage_notes=421cfe61 application_question=cd74dccf problem_ids=94d76bfd ideal_ids=4b0bb344 metric_ids=f859e483 implementations=fb4ede94 interface_name=fa1a5b28 selected=ab21907b authoritative_metric_id=f859e483 delegates_to=07851360 specializes=5fd31fef milestones_sentence=4b2b798a -->

> Chosen now: [Hosted card API repository](card_store/SPECS.md#persist-cardsquest_api) (it is the one selected). [Atomic JSON file repository](#persist-cardsfilesystem) is a challenger at offline.

**Name**: Persist Cards

**Description**: Context cards live wherever the person needs them to.

**Purpose**: Keeps context cards safe and retrievable wherever a person needs them to live, from a local folder to the Quest backend.

**Approach**: Writes, reads, lists and deletes context cards in the chosen store, with no card lost and none duplicated.

**Out of scope**: Deciding which cards suit a turn (context-retriever does that), serving a listing while the backend is down and replaying failed writes (cache-cards does that), and backend-specific logic in card handling.

**Measures of success**: Every conformance case passes on every backend: round trip, overwrite, no loss at volume and across pages, no duplicate, delete including after restart, concurrent writers, change stamp and tolerance of bad input. Standing conditions: Lose no card, create no duplicate, and behave the same on every backend, including after restart, under concurrent writers and across paged listings.

**Milestones**:
- same-conformance-cases [met=2026-10-22 | metric=metric-persist-cards@tier-3]
  - **Sentence**: The same 14 conformance cases pass on the filesystem, embedded Qdrant and Quest API backends.
- same-conformance-cases-2 [metric=metric-persist-cards@tier-3]
  - **Sentence**: The same conformance cases pass against a Qdrant server and the dev Quest API, not only the embedded and fake backends.

**Knowledge**: Persistence is a boundary: card logic lives in the store and a backend only stores and fetches. A listing that silently truncated at a page limit once made a backend fail the volume case. Backend errors must be loud and counted, not swallowed, and card identity is the pair of scope and id so the same id may exist privately and in a team.

**Parameters**: Backend choice and connection (folder path; vector collection, embedder and vector size or server url; Quest base url, key, timeout and scope), plus the optional scope used for tenant isolation.

**Inputs**: Card ids and card dictionaries for write (a card as defined in docs/explanation/context-assembly.md, What a context card is: id, name, keywords, summary and description, pinned files, typed content references, provenance, usage, scope tags and origin); ids for read, delete and exists.

**Outputs**: Load-all returns a mapping of id to card, read returns a card or nothing, write and delete return success flags, and revision returns a change stamp used to invalidate caches.

**Effects**: Durable writes to the chosen store (atomic files, vector points embedded at write time, or API calls), and for the API backend logged and counted errors.

**Usage notes**: Pick the backend by where the cards must live and inject it into the card store; every backend must pass the same conformance cases, so none is better when it conforms. Add a backend by implementing the protocol and a harness. A card's fields, its id rules and what is not a card are defined once in docs/explanation/context-assembly.md, What a context card is; docs/how-to/context-card-stores.md covers stores, mounts and copies.

**Application question**: Where do you want your context cards kept, and who may see them?

**Problem ids**:
- [prob-private-data-crosses-scope](#prob-private-data-crosses-scope) (Private Data Crossing Scope)

**Ideal ids**:
- [ideal-contained-scope](#ideal-contained-scope) (Contained Scope)

**Metric ids**:
- [metric-persist-cards](../../intelligence/subconscious/SPECS.md#metric-persist-cards) (Card repository conformance across backends)

**Implementations**:
- [filesystem](#persist-cardsfilesystem) (Atomic JSON file repository)
- [qdrant](card_store/SPECS.md#persist-cardsqdrant) (Vector database repository)
- [quest_api](card_store/SPECS.md#persist-cardsquest_api) (Hosted card API repository)

**Interface name**: CardPersisting

**Selected**: [quest_api](card_store/SPECS.md#persist-cardsquest_api) (Hosted card API repository)

**Authoritative metric id**: [metric-persist-cards](../../intelligence/subconscious/SPECS.md#metric-persist-cards) (Card repository conformance across backends)

**Delegates to**:
- [cache-cards](#cache-cards) (Cache Cards)
- [context-retriever](../../intelligence/subconscious/context_retriever/SPECS.md#context-retriever) (Context Retriever)

**Specializes**: @hub/card-store

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations**: text`.

> Not filled in (add a line such as `**Research question**: text` to fill one): Research question, Tags, Application answer, Certainty, Change driver, Adopts.

## Implementations

### feed-context-sources:base

<!-- esoi-base: solution_id=a830ae59 name=cdec6b76 description=b9614c59 advantages=e068b433 disadvantages=01991238 artifacts=33a680ed -->

**Solution id**: [feed-context-sources](#feed-context-sources) (Feed Context Sources)

**Name**: Source interface with shared channel flags

**Description**: Defines the source contract (a name and a collect call that must never raise) and a base class whose class-level flags decide how the engine treats each channel: relevance judgment, admission judgment, ask tracking and relaying. The live engine and concrete channels build on it, so the rules are declared per channel rather than hard-coded in the engine.

**Advantages**: New channels slot in by declaring flags, with no engine change. The card-scoped versus user-scoped split is stated once, with the incident that motivated it. Selected because: fixed in code

**Disadvantages**: The flags are trust-based: a channel author who sets one wrong silently changes what is tracked or judged. It defines the contract only, so it cannot show on its own that the offered set is correct.

**Artifacts**:
- [quest_ai_runner/body/intake_sources/context_sources_base.py](../intake_sources/context_sources_base.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### feed-context-sources:update_engine

<!-- esoi-base: solution_id=a830ae59 name=75d913ec description=44842b07 advantages=12421f5a disadvantages=f04ea818 artifacts=4c9051ac -->

**Solution id**: [feed-context-sources](#feed-context-sources) (Feed Context Sources)

**Name**: Live engine over fake quest channels

**Description**: Runs the real update engine with the real notes, goal-update and decision sources against a fake client, selecting which channels are watched per case and applying the engine's own first-look window and open-ask bounds. It reports the sorted offered ids and the ids needing a response, with no model calls.

**Advantages**: Exercises the shipped code path end to end, deterministically and free, so any change to the rules shows up as an exact-set mismatch.

**Disadvantages**: The cases restate rules the code already follows, so passing is a regression pin rather than proof the rules are right. External channels such as mail, documents and chat are not covered because they need real accounts.

**Artifacts**:
- [evaluation/components/feed_context_sources/impls/update_engine.py](../../../evaluation/components/feed_context_sources/impls/update_engine.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### feed-context-sources:quest_channels

<!-- esoi-base: solution_id=a830ae59 name=ac75c706 description=f5ff8e36 advantages=545c8732 disadvantages=84812cb9 artifacts=737008e7 -->

**Solution id**: [feed-context-sources](#feed-context-sources) (Feed Context Sources)

**Name**: The update engine over its built-in channels

**Description**: Gathers what changed on a card since it was last looked at from the channels the card watches (quest notes, goal updates, decisions, reflections, insights, Drive, mail, Notion, Google Chat) into one bundle, with no Quest client until a caller builds one.

**Advantages**: One engine for every channel; a new channel is one more source, and one failing source never costs the others.

**Disadvantages**: Without an account the channels that need one read nothing.

**Artifacts**:
- [quest_ai_runner/body/intake_sources/context_updates.py](../intake_sources/context_updates.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### persist-cards:filesystem

<!-- esoi-base: solution_id=2d0cdb74 name=5cacf6c4 description=bd4e2cad advantages=1188957a disadvantages=6c82f33a artifacts=d5421121 -->

**Solution id**: [persist-cards](#persist-cards) (Persist Cards)

**Name**: Atomic JSON file repository

**Description**: Stores one JSON file per card in a directory, writing through a temporary file and an atomic replace, and exposes a cheap change stamp from the newest modification time and file count so other processes' writes invalidate caches. Measured by the shared conformance scenarios against a temporary folder with a restart harness.

**Advantages**: Simplest backend, no dependencies, easy to inspect and back up, crash-safe writes; fast and fully offline to measure, and the reference behaviour the other backends are compared with.

**Disadvantages**: Single host only, no native search, and listing reads every file, which is slow at large volume; the conformance run cannot show behaviour of remote backends such as network failure or server-side paging.

**Artifacts**:
- [quest_ai_runner/body/configuration/config_assembler.py](../configuration/config_assembler.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### card-store:store_sha256

<!-- esoi-base: solution_id=eb487a67 name=25e6b2f3 description=4eea450a advantages=21c03dac disadvantages=f48c898e artifacts=0eafeb2b -->

**Solution id**: [card-store](#card-store) (Card Store)

**Name**: Content-hash fingerprint check

**Description**: Pins a content hash plus modification time to each file when its card is written and recomputes the hash on query to see whether the file changed, using a modification-time fast path. No runtime arm is declared in this repository for it: the arm is the measured design (compare a stored hash of each source), so the evaluation arm stays selected.

**Advantages**: Exact for real content changes and catches deletes, and is the production check. Selected because: FileContextStore staleness check (_current_sha)

**Disadvantages**: Trusts an edit that restores time and size, and hashing costs a read when it runs.

**Artifacts**:
- [evaluation/components/staleness/impls/store_sha256.py](../../../evaluation/components/staleness/impls/store_sha256.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### card-store:mtime_size

<!-- esoi-base: solution_id=eb487a67 name=9de709bd description=97497547 advantages=c2225601 disadvantages=69c03547 artifacts=4252f234 -->

**Solution id**: [card-store](#card-store) (Card Store)

**Name**: Timestamp-and-size baseline

**Description**: Compares modification time and size per file before and after, with no hashing.

**Advantages**: Nearly free and trivial, so it is a good floor.

**Disadvantages**: Misses same-size edits with restored time, and falsely flags files that were only touched.

**Artifacts**:
- [evaluation/components/staleness/impls/mtime_size.py](../../../evaluation/components/staleness/impls/mtime_size.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### cache-cards:null_cache

<!-- esoi-base: solution_id=d84d78bf name=8ddbaeaf description=1a927de0 advantages=46689e04 disadvantages=35cbf095 artifacts=cd98f548 -->

**Solution id**: [cache-cards](#cache-cards) (Cache Cards)

**Name**: No-op cache (shipped default of the seam)

**Description**: Stores nothing and queues nothing, so every backend failure stays loud and nothing survives an outage. Used as the baseline against the live repository.

**Advantages**: Zero state and zero risk of serving stale data, and the simplest behaviour to reason about.

**Disadvantages**: Loses the listing and every failed write during an outage and cannot serve a cold start. Loses the listing and the outbox.

**Artifacts**:
- [evaluation/components/cache_cards/impls/null_cache.py](../../../evaluation/components/cache_cards/impls/null_cache.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### cache-cards:memory_cache

<!-- esoi-base: solution_id=d84d78bf name=75488e4e description=2123f745 advantages=d5012023 disadvantages=354fea0f artifacts=947159d1 -->

**Solution id**: [cache-cards](#cache-cards) (Cache Cards)

**Name**: In-process memory cache

**Description**: Keeps the last listing and a list of failed writes in process memory behind the same seam. It is an alternative that shows what a real cache buys.

**Advantages**: Keeps cards and writes through a warm outage with no disk and trivial code.

**Disadvantages**: Everything is lost on restart, so the cold-start case fails, and it is not shared across processes. Loses the listing and the outbox.

**Artifacts**:
- [evaluation/components/cache_cards/impls/memory_cache.py](../../../evaluation/components/cache_cards/impls/memory_cache.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### cache-cards:file_cache

<!-- esoi-base: solution_id=d84d78bf name=e2ea6db5 description=325ef33a advantages=ea4d7b54 disadvantages=dfc32317 artifacts=84d93950 -->

**Solution id**: [cache-cards](#cache-cards) (Cache Cards)

**Name**: Durable file cache under outage scenarios

**Description**: Plugs the file-backed cache into the same live repository in a temporary directory and runs the outage scenarios against an in-process card API, including a cold start while the backend is down.

**Advantages**: The only arm that survives a process restart, so it is the one that passes the cold-start and lost-write cases.

**Disadvantages**: Measures a single-host cache only, and a temporary directory hides real disk-full or permission problems. Single-host, so a card backend shared by several hosts has no shared cache.

**Artifacts**:
- [evaluation/components/cache_cards/impls/file_cache.py](../../../evaluation/components/cache_cards/impls/file_cache.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### card-store:quarantine_tool

<!-- esoi-base: solution_id=eb487a67 name=3de0b519 description=498aaf63 advantages=1ad865cb disadvantages=c05d1356 artifacts=5621ce23 -->

**Solution id**: [card-store](#card-store) (Card Store)

**Name**: Card quarantine tool

**Description**: scripts/quarantine_cards.py reads a store and moves cards out of its index into the quarantine folder by reason: compounded copies (two or more import namespaces in the id) when a surviving card with the same files stays, cards mostly under folders the folder review excludes, surplus cards pinning the same files as a kept card, and thin cards over one generated data file. The arm runs the script with --apply over each fixture store; tests/test_quarantine_cards.py pins what it must not do.

**Advantages**: Repairs a store that already inflated with no lane restart and no re-embedding; reversible; keeps taught and managed cards; a dry run and a manifest show every move first.

**Disadvantages**: Runs after the fact and by an operator with access to the store's machine; does not stop the next pass from re-importing; reads a local folder store only, not the Quest backend or Qdrant.

**Artifacts**:
- [evaluation/components/card_growth/impls/quarantine_tool.py](../../../evaluation/components/card_growth/impls/quarantine_tool.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### card-store:no_cleanup

<!-- esoi-base: solution_id=eb487a67 name=773b74a7 description=84328bf2 advantages=7b6e4724 disadvantages=56bf7e22 artifacts=dffddaac -->

**Solution id**: [card-store](#card-store) (Card Store)

**Name**: Store as copy mode leaves it

**Description**: Nothing is run over the store, so every namespaced copy a pass added stays in the index.

**Advantages**: Costs nothing and touches nothing: the floor a repair must beat.

**Disadvantages**: The store stays inflated; duplicates crowd the view, and every copy is fingerprinted and embedded again.

**Artifacts**:
- [evaluation/components/card_growth/impls/no_cleanup.py](../../../evaluation/components/card_growth/impls/no_cleanup.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### feed-context-sources:quest_collections

<!-- esoi-base: solution_id=a830ae59 name=49438a3d description=d2c0b0ef advantages=f16fec75 disadvantages=eede45b8 artifacts=e55e8f32 -->

**Solution id**: [feed-context-sources](#feed-context-sources) (Feed Context Sources)

**Name**: Collections that belong to the quest, found without a spec

**Description**: Finds the habits, journals and trackers linked to a quest or filed under its category by itself, plus what a spec names (all enabled habits, or named collections with an optional entry category filter). A collection whose last entry is older than the watermark is never downloaded; the rest are paged newest first until older than the watermark, including edited entries, and every field is rendered by its own name in full.

**Advantages**: A quest sees its journal entry from an hour ago with no per-quest setup, and a quest that manages the whole schedule can watch all habits. Unchanged collections cost no download.

**Disadvantages**: Category sharing can pull in a broad category's collections, so the quest-level gate on lastEntryAt is what keeps it cheap. Edits to entries far below the newest page are missed.

**Artifacts**:
- [quest_ai_runner/body/intake_sources/context_sources_collections.py](../intake_sources/context_sources_collections.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### feed-context-sources:folder_files

<!-- esoi-base: solution_id=a830ae59 name=4a519969 description=9b845043 advantages=cbe5bf3f disadvantages=68ca2c39 artifacts=6ecfb348 -->

**Solution id**: [feed-context-sources](#feed-context-sources) (Feed Context Sources)

**Name**: Files added to the quest folder's human_context

**Description**: Lists files added or changed under the quest working folder's human_context folder since the watermark (not the from_quest folder the folder sync writes), with path, modified time, size and the first 600 characters, so a meeting router's transcript excerpts reach every consumer.

**Advantages**: Reaches material that never passes through Quest, with no per-quest setup beyond the folder mapping.

**Disadvantages**: Reads only text; binary files are skipped, and a long file is shown as an excerpt for the run to open.

**Artifacts**:
- [quest_ai_runner/body/intake_sources/context_sources_folder.py](../intake_sources/context_sources_folder.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### feed-context-sources:context_file

<!-- esoi-base: solution_id=a830ae59 name=3eb80615 description=27950319 advantages=77a547a7 disadvantages=02413b6d artifacts=eee89521 -->

**Solution id**: [feed-context-sources](#feed-context-sources) (Feed Context Sources)

**Name**: One rolling CONTEXT_UPDATES file per quest folder, per-consumer watermarks

**Description**: Writes everything new for one consumer in full to CONTEXT_UPDATES.md in the quest folder (newest section first, headed with the consumer, the window and counts per source, trimmed after 30 days) and hands the prompt only a short index. Each consumer (an autopilot, an interactive session, a chat) has its own watermark, seeded from the old per-quest stamp, and an autopilot run's watermark advances only after the executor reports the run done.

**Advantages**: The person's words reach the agent verbatim without filling the brief; a failed run no longer loses the news; one consumer reading the news no longer consumes it for the others.

**Disadvantages**: A run that fails leaves its section in the file, so the next pass writes the same items again under a new window; a task that never reports leaves its staged advance to expire after seven days.

**Artifacts**:
- [quest_ai_runner/body/intake_sources/context_updates_file.py](../intake_sources/context_updates_file.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.
