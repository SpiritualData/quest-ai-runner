# Specifications of internal_context

**Quest Context**
*Generated from the CSV files in this folder by `esoi check --write-docs` (or `esoi specs pages`). You may edit the fields below, here on GitHub or in an editor: write each field as `**Name**: text`, a list as bullets, a new specification as a `### new` heading with its fields under the kind it belongs to. A field written by a person carries `[human]` inside its bold name (generated; leave it as it is). Then run `esoi specs apply`, which writes your changes into the CSV files; `esoi check` reports a page with changes not yet applied. Lines that start with `>` are generated and are not read back.*

**Go to**: [Overview of this folder](README.md) · Parent intent: [Quest Body](../SPECS.md#body)

## Intent

### internal_context

<!-- esoi-base: name=ae78bb0c vision_statement=d851e8c8 opportunities=b4d80129 solution_coherence=dfb384bb implements=6643fd32 artifacts=e42c951e disadvantages=4e960eb4 advantages=a6fdfe5c description=e46e56d4 -->

**Name:** Quest Context

**Vision statement:** The AI knows each person's own Quest, nobody else's.

**Opportunities:** A person's Quest holds more than any one request can read, and each piece belongs to one person, so how it is fed, stored and kept apart is a question the parent solution leaves open.

**Solution coherence:** Quest Context knows each person's own Quest and nobody else's. Card Store keeps the person's context cards where they must live. Persist Cards writes them to a folder, a vector database or Quest itself. Cache Cards serves the last listing and holds failed writes while a backend is down. Feed Context Sources tells the assistant what is new in a quest since it last looked.

**Implements:** [quest-context](../SPECS.md#quest-context) (Give each request the person's own Quest context)

**Artifacts:**
- [quest_ai_runner/body/internal_context/quest/quest_retrieval_adapter.py](quest/quest_retrieval_adapter.py)

**Disadvantages:** It is keyed by goal and quest identifiers rather than by a free-text question, so it cannot be ranked on question-driven retrieval and is pinned by decision tests instead. Keyed by goal and quest ids against the Quest API, not by a question, so it cannot be driven offline.

**Advantages:** Gives the planner the product's own structured context, including cross-environment discovery, in one source.

**Description:** Queries the Quest backend for goal metadata, notes, related goals, task history, decisions and reflections, and skips Quest queries when a task is local-only. It is designed to sit inside the composite beside file and database adapters.

> Not filled in (add a line such as `**Solution diagram:** text` to fill one): Solution diagram.

## Problems

### prob-private-data-crosses-scope

<!-- esoi-base: name=cdee5784 description=e5690a32 who_has_it=12835274 significance=408dc1a0 impediment=bc8f3a08 workarounds=f10fe7f0 solution_ids=49245a56 ideal_ids=4b0bb344 parent_problem_ids=4421a273 -->

**Name:** Private Data Crossing Scope

**Description:** Data from one user, team or quest reaches another one's prompt or store, through retrieval, caches, conversation recall, shared stores or the sources fed to the AI.

**Who has it:** People whose private notes and decisions could be shown to someone else, and the operators responsible for them.

**Significance:** A cross-scope leak breaks the promise a personal assistant makes first, and one incident can end a person's trust.

**Impediment:** Each read path, store and cache has its own scope key, new paths are added often, and a leak is silent: the answer simply contains the wrong person's fact.

**Workarounds:** Row-level filters in the database, per-request scope arguments, and review of each new path.

**Solution ids:**
- [quest-context](../SPECS.md#quest-context) (Give each request the person's own Quest context)
- [recall-recent-context](../../intelligence/higher_mind/objectives/SPECS.md#recall-recent-context) (Recall recent context)
- [feed-context-sources](#feed-context-sources) (Feed context sources)
- [persist-cards](#persist-cards) (Persist cards)

**Ideal ids:**
- [ideal-contained-scope](#ideal-contained-scope) (Contained Scope)

**Parent problem ids:**
- [QP2](../SPECS.md#qp2) (Help That Does Not Know The Person)

> Not filled in (add a line such as `**Constraints:** text` to fill one): Constraints.

## Ideals

### ideal-contained-scope

<!-- esoi-base: name=996c3165 principle=92f04156 state_description=0b1a58a5 hints_of_measurement=e8b078f9 problem_ids=94d76bfd solution_ids=c0c3b6f7 parent_ideal_ids=4b361c2b -->

**Name:** Contained Scope

**Principle:** Data stays inside the user, team and quest it belongs to, on every read and write path.

**State description:** No retrieval, cache, recall, store or feed returns another scope's content, and what is stored comes back exactly.

**Hints of measurement:** Cross-scope probes return nothing; stored items round-trip; fences hold on each backend.

**Problem ids:**
- [prob-private-data-crosses-scope](#prob-private-data-crosses-scope) (Private Data Crossing Scope)

**Solution ids:**
- [quest-context](../SPECS.md#quest-context) (Give each request the person's own Quest context)
- [feed-context-sources](#feed-context-sources) (Feed context sources)
- [persist-cards](#persist-cards) (Persist cards)
- [recall-recent-context](../../intelligence/higher_mind/objectives/SPECS.md#recall-recent-context) (Recall recent context)

**Parent ideal ids:**
- [QI2](../SPECS.md#qi2) (Personally Grounded Help)

## Solutions

> **Solutions of this intent at a glance** (generated)
>
> - [store-and-find-cards](#store-and-find-cards) Chosen now: [Quest Backend Card API from the Environment](card_store/SPECS.md#store-and-find-cardsquest-api-cards) (it is the one selected). [Content-Hash Fingerprint Check](#store-and-find-cardsstore_sha256) is a challenger at offline.
> - [feed-context-sources](#feed-context-sources): Collect the items added to a work item since the assistant last looked and mark which of them ask for something. Chosen now: [The Update Engine over Its Built-in Channels](#feed-context-sourcesquest_channels) (it is the one selected and the metric determines it best, 20 of 20 cases).
> - [cache-cards](#cache-cards): Serve the last known card listing and hold every failed write for replay whenever the card backend is unreachable. Chosen now: [Durable File Cache](card_store/SPECS.md#cache-cardsfile) (it is the one selected). [Durable File Cache Under Outage Scenarios](#cache-cardsfile_cache) is a challenger at offline.
> - [persist-cards](#persist-cards): Writes, reads, lists and deletes context cards in the chosen store, with no card lost and none duplicated. Chosen now: [Hosted Card API Repository](card_store/SPECS.md#persist-cardsquest_api) (it is the one selected). [Atomic JSON File Repository](#persist-cardsfilesystem) is a challenger at offline.

### store-and-find-cards

<!-- esoi-base: name=d20d760f metric_ids=059f53ca implementations=b9d536f2 interface_name=354b846b selected=e161a9de authoritative_metric_id=f474611b adopts=48b8e7ad -->

> Chosen now: [Quest Backend Card API from the Environment](card_store/SPECS.md#store-and-find-cardsquest-api-cards) (it is the one selected). [Content-Hash Fingerprint Check](#store-and-find-cardsstore_sha256) is a challenger at offline.

**Name:** Store and find cards

**Approach:**

**Purpose:**

**Description:**

**Measures of success:**

**Milestones:**

**Metric ids:**
- [metric-detect-stale-cards](../../intelligence/subconscious/SPECS.md#metric-for-store-and-find-cards-detect-stale-cards)
- [metric-repair-a-card-store](../../intelligence/subconscious/SPECS.md#metric-for-store-and-find-cards-repair-a-card-store)

**Implementations:**
- [store_sha256](#store-and-find-cardsstore_sha256) (Content-Hash Fingerprint Check)
- [mtime_size](#store-and-find-cardsmtime_size) (Timestamp-and-Size Baseline)
- [quarantine_tool](#store-and-find-cardsquarantine_tool) (Card Quarantine Tool)
- [repository_tidy](card_store/SPECS.md#store-and-find-cardsrepository_tidy) (Repository Tidy)
- [local_folder_tidy](card_store/SPECS.md#store-and-find-cardslocal_folder_tidy) (Tidy at Open of a Local Folder)
- [no_cleanup](#store-and-find-cardsno_cleanup) (Store as Copy Mode Leaves It)
- [qar-card-repository](card_store/SPECS.md#store-and-find-cardsqar-card-repository) (QAR Card Repository)
- [quest-api-cards](card_store/SPECS.md#store-and-find-cardsquest-api-cards) (Quest Backend Card API from the Environment)

**Interface name:** CardKeeping

**Selected:** [quest-api-cards](card_store/SPECS.md#store-and-find-cardsquest-api-cards) (Quest Backend Card API from the Environment)

**Authoritative metric id:** [metric-detect-stale-cards](../../intelligence/subconscious/SPECS.md#metric-for-store-and-find-cards-detect-stale-cards)

**Adopts:** @hub/store-and-find-cards

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Out of scope:** text` to fill one): Out of scope, Knowledge, Tags, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Problem ids, Ideal ids, Specializes.

### feed-context-sources

<!-- esoi-base: name=57653dda approach=8eae9800 purpose=fa87a1d9 description=dcc7bc61 out_of_scope=8be3ee72 measures_of_success=b22adf77 milestones=16a51e0a knowledge=61e52e07 parameters=c81f0860 inputs=15d2d432 outputs=68d3a48a effects=0ff2bbc2 usage_notes=5fcf1fa6 application_question=49705fc0 problem_ids=94d76bfd ideal_ids=4b0bb344 metric_ids=df7f5898 implementations=bcf6eeed interface_name=91655d0c selected=51e31a53 authoritative_metric_id=df7f5898 specializes=da9da8ad milestones_sentence=23760c2e -->

> Chosen now: [The Update Engine over Its Built-in Channels](#feed-context-sourcesquest_channels) (it is the one selected and the metric determines it best, 20 of 20 cases).

**Name:** Feed context sources

**Approach:** Collect the items added to a work item since the assistant last looked and mark which of them ask for something.

**Purpose:** Help an assistant catch up on a work item where people left off, so it answers what is new and open and not what it has already seen.

**Description:** The AI catches up on what is new in a quest since it last looked.

**Out of scope:** Finding older background that is not new since the last look, and deciding when standing work starts (Proactivity does that) or what matters first (Prioritization does that).

**Measures of success:** The exact set of offered items and open asks matches the stated rules on synthetic quests: own words in, assistant echoes and unattributed notes out, answered and seen items not repeated, bounds respected. Standing conditions: Keep age and count bounds holding.

**Milestones:**
- exact-set-offered [met=2026-10-22 | metric=metric-feed-context-sources@tier-2]
  - **Sentence:** The exact set of offered items and open asks matches the stated rules on the synthetic quests, with the age and count bounds holding.
- consumer-quest-autopilot [metric=metric-feed-context-sources@tier-2]
  - **Sentence:** Every consumer of a quest (an autopilot pass, an interactive session, a chat run) sees what is new since it last looked, from the quest's linked and category collections, goal updates, notes, context entries and human_context files, written in full to CONTEXT_UPDATES.md in the quest folder with only an index in the prompt, and a failed run does not consume the news.

**Knowledge:** A live run once treated a habit log and a daily reflection as asks and later reported them as still owed, so channels declare whether they carry asks. A reply written after a note is not proof the note was handled, and an assistant hearing its own words echoed back wastes budget. Card-scoped channels are relevant by where they were written, while user-scoped ones need a relevance judgment.;Owner feedback, said once (2026-09-18): an email that matters to a quest is kept as a note so the AI has the latest context;Owner feedback, said 3 times (2026-05-15, 2026-11-16, 2026-11-27): a file or document a person adds becomes context automatically, stored for later use, usable by prompts and by context assembly right after it is added (not only after a delay), tied to the quests of the conversation, and a person may add context that is global and searched whatever quest is selected

**Parameters:** sources (the sources to watch; each declares a name, a one-line description, and flags for whether its items need a relevance judgment, an admission judgment, tracking as asks, or relaying onto the work item), always_checked_channels (the channels always checked)

**Inputs:** work_item (the work item), last_look_time (the time of the last look, optional), delivered_history (the history of what was already delivered), channel_client_returns (whatever each channel's client returns: notes, goal updates, decisions, and similar)

**Outputs:** context_updates (a bundle of context updates, each with an item id, its text and author, and whether it needs a response), open_asks (the set of open asks)

**Effects:** advance_watermark (advances the consumer's watermark of what has been seen; for an autopilot run, only after the run is reported done), record_asks (may record asks for later tracking), write_context_updates_file (writes CONTEXT_UPDATES.md in the quest folder when one is known), sources_never_raise (sources never raise: a source that fails reports an empty result and says why)

**Usage notes:** Call at the start of a turn or task for a work item and render the bundle into the prompt. Add a channel by implementing the source interface and setting its flags honestly, since a wrong asks flag turns a person's diary into owed answers.

**Application question:** Where do your updates come from (notes, goal updates, decisions, other channels), and what should always be checked?

**Problem ids:**
- [prob-private-data-crosses-scope](#prob-private-data-crosses-scope) (Private Data Crossing Scope)

**Ideal ids:**
- [ideal-contained-scope](#ideal-contained-scope) (Contained Scope)

**Metric ids:**
- [metric-feed-context-sources](../../consciousness/request_intake/SPECS.md#metric-for-feed-context-sources)

**Implementations:**
- [base](#feed-context-sourcesbase) (Source Interface with Shared Channel Flags)
- [update_engine](#feed-context-sourcesupdate_engine) (Live Engine over Fake Quest Channels)
- [quest_channels](#feed-context-sourcesquest_channels) (The Update Engine over Its Built-in Channels)
- [quest_collections](#feed-context-sourcesquest_collections) (Collections That Belong to the Quest, Found Without a Spec)
- [folder_files](#feed-context-sourcesfolder_files) (Files Added to the Quest Folder's human_context)
- [context_file](#feed-context-sourcescontext_file) (One Rolling CONTEXT_UPDATES File per Quest Folder, Per-Consumer Watermarks)

**Interface name:** ContextFeeding;ContextSource

**Selected:** [quest_channels](#feed-context-sourcesquest_channels) (The Update Engine over Its Built-in Channels)

**Authoritative metric id:** [metric-feed-context-sources](../../consciousness/request_intake/SPECS.md#metric-for-feed-context-sources)

**Specializes:** @hub/give-the-ai-a-systems-internal-context

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Tags:** text` to fill one): Tags, Adopts.

### cache-cards

<!-- esoi-base: name=784fd388 approach=212a8572 purpose=b28ae7a2 description=ef2ca9d9 out_of_scope=08dc82d5 measures_of_success=4ee7ec32 milestones=bf7d5642 knowledge=8196116e parameters=e61d4399 inputs=3b82307c outputs=2c21f30a effects=ce7b6004 usage_notes=a50e6556 application_question=56366309 problem_ids=2ef331ed ideal_ids=7a8dcd91 metric_ids=bd16730c implementations=7191c4b6 interface_name=651b3c4d selected=3b9c358f authoritative_metric_id=bd16730c specializes=48b8e7ad milestones_sentence=85505bc6 -->

> Chosen now: [Durable File Cache](card_store/SPECS.md#cache-cardsfile) (it is the one selected). [Durable File Cache Under Outage Scenarios](#cache-cardsfile_cache) is a challenger at offline.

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
- [prob-account-state-contradicts](../../../esoi/quest-holdings-declaration/SPECS.md#prob-account-state-contradicts) (Contradictory Account State)

**Ideal ids:**
- [ideal-consistent-account-state](../SPECS.md#ideal-consistent-account-state) (Consistent Account State)

**Metric ids:**
- [metric-cache-cards](../../intelligence/subconscious/SPECS.md#metric-for-cache-cards)

**Implementations:**
- [null](card_store/SPECS.md#cache-cardsnull) (Card Repository with a Cache Seam and a Null Cache)
- [file](card_store/SPECS.md#cache-cardsfile) (Durable File Cache)
- [null_cache](#cache-cardsnull_cache) (No-Op Cache (Shipped Default of the Seam))
- [memory_cache](#cache-cardsmemory_cache) (In-Process Memory Cache)
- [file_cache](#cache-cardsfile_cache) (Durable File Cache Under Outage Scenarios)

**Interface name:** CardCache

**Selected:** [file](card_store/SPECS.md#cache-cardsfile) (Durable File Cache)

**Authoritative metric id:** [metric-cache-cards](../../intelligence/subconscious/SPECS.md#metric-for-cache-cards)

**Specializes:** @hub/store-and-find-cards

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Tags:** text` to fill one): Tags, Adopts.

### persist-cards

<!-- esoi-base: name=38738e68 approach=6bde005e purpose=53a4718b description=c0067f16 out_of_scope=e40acff8 measures_of_success=1c4a9ef0 milestones=1e534627 knowledge=38e5e4d9 parameters=22ee49ba inputs=fef9083a outputs=067c2baa effects=de8abcd9 usage_notes=421cfe61 application_question=cd74dccf problem_ids=94d76bfd ideal_ids=4b0bb344 metric_ids=f859e483 implementations=fb4ede94 interface_name=fa1a5b28 selected=ab21907b authoritative_metric_id=f859e483 specializes=48b8e7ad milestones_sentence=4b2b798a -->

> Chosen now: [Hosted Card API Repository](card_store/SPECS.md#persist-cardsquest_api) (it is the one selected). [Atomic JSON File Repository](#persist-cardsfilesystem) is a challenger at offline.

**Name:** Persist cards

**Approach:** Writes, reads, lists and deletes context cards in the chosen store, with no card lost and none duplicated.

**Purpose:** Keeps context cards safe and retrievable wherever a person needs them to live, from a local folder to the Quest backend.

**Description:** Context cards live wherever the person needs them to.

**Out of scope:** Deciding which cards suit a turn (retrieve-context-within-a-token-budget does that), serving a listing while the backend is down and replaying failed writes (cache-cards does that), and backend-specific logic in card handling.

**Measures of success:** Every conformance case passes on every backend: round trip, overwrite, no loss at volume and across pages, no duplicate, delete including after restart, concurrent writers, change stamp and tolerance of bad input. Standing conditions: Lose no card, create no duplicate, and behave the same on every backend, including after restart, under concurrent writers and across paged listings.

**Milestones:**
- same-conformance-cases [met=2026-10-22 | metric=metric-persist-cards@tier-3]
  - **Sentence:** The same 14 conformance cases pass on the filesystem, embedded Qdrant and Quest API backends.
- same-conformance-cases-2 [metric=metric-persist-cards@tier-3]
  - **Sentence:** The same conformance cases pass against a Qdrant server and the dev Quest API, not only the embedded and fake backends.

**Knowledge:** Persistence is a boundary: card logic lives in the store and a backend only stores and fetches. A listing that silently truncated at a page limit once made a backend fail the volume case. Backend errors must be loud and counted, not swallowed, and card identity is the pair of scope and id so the same id may exist privately and in a team.

**Parameters:** backend (backend choice and connection: folder path; vector collection, embedder and vector size or server url; Quest base url, key, timeout and scope), scope (the optional scope used for tenant isolation)

**Inputs:** write_input (card ids and card dictionaries for write; a card as defined in docs/explanation/context-assembly.md, What a context card is: id, name, keywords, summary and description, pinned files, typed content references, provenance, usage, scope tags and origin), id_input (ids for read, delete and exists)

**Outputs:** load_all (load-all returns a mapping of id to card), read_result (read returns a card or nothing), write_delete_result (write and delete return success flags), revision (revision returns a change stamp used to invalidate caches)

**Effects:** durable_writes (durable writes to the chosen store: atomic files, vector points embedded at write time, or API calls), api_errors (for the API backend, errors are logged and counted)

**Usage notes:** Pick the backend by where the cards must live and inject it into the card store; every backend must pass the same conformance cases, so none is better when it conforms. Add a backend by implementing the protocol and a harness. A card's fields, its id rules and what is not a card are defined once in docs/explanation/context-assembly.md, What a context card is; docs/how-to/context-card-stores.md covers stores, mounts and copies.

**Application question:** Where do you want your context cards kept, and who may see them?

**Problem ids:**
- [prob-private-data-crosses-scope](#prob-private-data-crosses-scope) (Private Data Crossing Scope)

**Ideal ids:**
- [ideal-contained-scope](#ideal-contained-scope) (Contained Scope)

**Metric ids:**
- [metric-persist-cards](../../intelligence/subconscious/SPECS.md#metric-for-persist-cards)

**Implementations:**
- [filesystem](#persist-cardsfilesystem) (Atomic JSON File Repository)
- [qdrant](card_store/SPECS.md#persist-cardsqdrant) (Vector Database Repository)
- [quest_api](card_store/SPECS.md#persist-cardsquest_api) (Hosted Card API Repository)

**Interface name:** CardPersisting

**Selected:** [quest_api](card_store/SPECS.md#persist-cardsquest_api) (Hosted Card API Repository)

**Authoritative metric id:** [metric-persist-cards](../../intelligence/subconscious/SPECS.md#metric-for-persist-cards)

**Specializes:** @hub/store-and-find-cards

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Tags:** text` to fill one): Tags, Adopts.

## Implementations

### feed-context-sources:base

<!-- esoi-base: name=a9f1258c description=b9614c59 advantages=e068b433 disadvantages=01991238 artifacts=33a680ed solution_id=a830ae59 -->

**Name:** Source Interface with Shared Channel Flags

**Description:** Defines the source contract (a name and a collect call that must never raise) and a base class whose class-level flags decide how the engine treats each channel: relevance judgment, admission judgment, ask tracking and relaying. The live engine and concrete channels build on it, so the rules are declared per channel rather than hard-coded in the engine.

**Advantages:** New channels slot in by declaring flags, with no engine change. The card-scoped versus user-scoped split is stated once, with the incident that motivated it. Selected because: fixed in code

**Disadvantages:** The flags are trust-based: a channel author who sets one wrong silently changes what is tracked or judged. It defines the contract only, so it cannot show on its own that the offered set is correct.

**Artifacts:**
- [quest_ai_runner/body/intake_sources/context_sources_base.py](../intake_sources/context_sources_base.py)

**Solution id:** [feed-context-sources](#feed-context-sources) (Feed context sources)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### feed-context-sources:update_engine

<!-- esoi-base: name=7fd24dce description=44842b07 advantages=12421f5a disadvantages=f04ea818 artifacts=4c9051ac solution_id=a830ae59 -->

**Name:** Live Engine over Fake Quest Channels

**Description:** Runs the real update engine with the real notes, goal-update and decision sources against a fake client, selecting which channels are watched per case and applying the engine's own first-look window and open-ask bounds. It reports the sorted offered ids and the ids needing a response, with no model calls.

**Advantages:** Exercises the shipped code path end to end, deterministically and free, so any change to the rules shows up as an exact-set mismatch.

**Disadvantages:** The cases restate rules the code already follows, so passing is a regression pin rather than proof the rules are right. External channels such as mail, documents and chat are not covered because they need real accounts.

**Artifacts:**
- [evaluation/components/feed_context_sources/impls/update_engine.py](../../../evaluation/components/feed_context_sources/impls/update_engine.py)

**Solution id:** [feed-context-sources](#feed-context-sources) (Feed context sources)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### feed-context-sources:quest_channels

<!-- esoi-base: name=fccfea1e description=f5ff8e36 advantages=545c8732 disadvantages=84812cb9 artifacts=737008e7 solution_id=a830ae59 -->

**Name:** The Update Engine over Its Built-in Channels

**Description:** Gathers what changed on a card since it was last looked at from the channels the card watches (quest notes, goal updates, decisions, reflections, insights, Drive, mail, Notion, Google Chat) into one bundle, with no Quest client until a caller builds one.

**Advantages:** One engine for every channel; a new channel is one more source, and one failing source never costs the others.

**Disadvantages:** Without an account the channels that need one read nothing.

**Artifacts:**
- [quest_ai_runner/body/intake_sources/context_updates.py](../intake_sources/context_updates.py)

**Solution id:** [feed-context-sources](#feed-context-sources) (Feed context sources)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### persist-cards:filesystem

<!-- esoi-base: name=1431d0d9 description=bd4e2cad advantages=1188957a disadvantages=6c82f33a artifacts=d5421121 solution_id=2d0cdb74 -->

**Name:** Atomic JSON File Repository

**Description:** Stores one JSON file per card in a directory, writing through a temporary file and an atomic replace, and exposes a cheap change stamp from the newest modification time and file count so other processes' writes invalidate caches. Measured by the shared conformance scenarios against a temporary folder with a restart harness.

**Advantages:** Simplest backend, no dependencies, easy to inspect and back up, crash-safe writes; fast and fully offline to measure, and the reference behaviour the other backends are compared with.

**Disadvantages:** Single host only, no native search, and listing reads every file, which is slow at large volume; the conformance run cannot show behaviour of remote backends such as network failure or server-side paging.

**Artifacts:**
- [quest_ai_runner/body/configuration/config_assembler.py](../configuration/config_assembler.py)

**Solution id:** [persist-cards](#persist-cards) (Persist cards)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### store-and-find-cards:store_sha256

<!-- esoi-base: name=dcd3bd2b description=4eea450a advantages=21c03dac disadvantages=f48c898e artifacts=0eafeb2b solution_id=7fdda0d1 -->

**Name:** Content-Hash Fingerprint Check

**Description:** Pins a content hash plus modification time to each file when its card is written and recomputes the hash on query to see whether the file changed, using a modification-time fast path. No runtime arm is declared in this repository for it: the arm is the measured design (compare a stored hash of each source), so the evaluation arm stays selected.

**Advantages:** Exact for real content changes and catches deletes, and is the production check. Selected because: FileContextStore staleness check (_current_sha)

**Disadvantages:** Trusts an edit that restores time and size, and hashing costs a read when it runs.

**Artifacts:**
- [evaluation/components/staleness/impls/store_sha256.py](../../../evaluation/components/staleness/impls/store_sha256.py)

**Solution id:** [store-and-find-cards](#store-and-find-cards) (Store and find cards)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### store-and-find-cards:mtime_size

<!-- esoi-base: name=6fdf40a1 description=97497547 advantages=c2225601 disadvantages=69c03547 artifacts=4252f234 solution_id=7fdda0d1 -->

**Name:** Timestamp-and-Size Baseline

**Description:** Compares modification time and size per file before and after, with no hashing.

**Advantages:** Nearly free and trivial, so it is a good floor.

**Disadvantages:** Misses same-size edits with restored time, and falsely flags files that were only touched.

**Artifacts:**
- [evaluation/components/staleness/impls/mtime_size.py](../../../evaluation/components/staleness/impls/mtime_size.py)

**Solution id:** [store-and-find-cards](#store-and-find-cards) (Store and find cards)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### cache-cards:null_cache

<!-- esoi-base: name=01a60eea description=1a927de0 advantages=46689e04 disadvantages=35cbf095 artifacts=cd98f548 solution_id=d84d78bf -->

**Name:** No-Op Cache (Shipped Default of the Seam)

**Description:** Stores nothing and queues nothing, so every backend failure stays loud and nothing survives an outage. Used as the baseline against the live repository.

**Advantages:** Zero state and zero risk of serving stale data, and the simplest behaviour to reason about.

**Disadvantages:** Loses the listing and every failed write during an outage and cannot serve a cold start. Loses the listing and the outbox.

**Artifacts:**
- [evaluation/components/cache_cards/impls/null_cache.py](../../../evaluation/components/cache_cards/impls/null_cache.py)

**Solution id:** [cache-cards](#cache-cards) (Cache cards)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### cache-cards:memory_cache

<!-- esoi-base: name=4fecea9f description=2123f745 advantages=d5012023 disadvantages=354fea0f artifacts=947159d1 solution_id=d84d78bf -->

**Name:** In-Process Memory Cache

**Description:** Keeps the last listing and a list of failed writes in process memory behind the same seam. It is an alternative that shows what a real cache buys.

**Advantages:** Keeps cards and writes through a warm outage with no disk and trivial code.

**Disadvantages:** Everything is lost on restart, so the cold-start case fails, and it is not shared across processes. Loses the listing and the outbox.

**Artifacts:**
- [evaluation/components/cache_cards/impls/memory_cache.py](../../../evaluation/components/cache_cards/impls/memory_cache.py)

**Solution id:** [cache-cards](#cache-cards) (Cache cards)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### cache-cards:file_cache

<!-- esoi-base: name=165c9938 description=325ef33a advantages=ea4d7b54 disadvantages=dfc32317 artifacts=84d93950 solution_id=d84d78bf -->

**Name:** Durable File Cache Under Outage Scenarios

**Description:** Plugs the file-backed cache into the same live repository in a temporary directory and runs the outage scenarios against an in-process card API, including a cold start while the backend is down.

**Advantages:** The only arm that survives a process restart, so it is the one that passes the cold-start and lost-write cases.

**Disadvantages:** Measures a single-host cache only, and a temporary directory hides real disk-full or permission problems. Single-host, so a card backend shared by several hosts has no shared cache.

**Artifacts:**
- [evaluation/components/cache_cards/impls/file_cache.py](../../../evaluation/components/cache_cards/impls/file_cache.py)

**Solution id:** [cache-cards](#cache-cards) (Cache cards)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### store-and-find-cards:quarantine_tool

<!-- esoi-base: name=24aa9ae3 description=498aaf63 advantages=1ad865cb disadvantages=c05d1356 artifacts=5621ce23 solution_id=7fdda0d1 -->

**Name:** Card Quarantine Tool

**Description:** scripts/quarantine_cards.py reads a store and moves cards out of its index into the quarantine folder by reason: compounded copies (two or more import namespaces in the id) when a surviving card with the same files stays, cards mostly under folders the folder review excludes, surplus cards pinning the same files as a kept card, and thin cards over one generated data file. The arm runs the script with --apply over each fixture store; tests/test_quarantine_cards.py pins what it must not do.

**Advantages:** Repairs a store that already inflated with no lane restart and no re-embedding; reversible; keeps taught and managed cards; a dry run and a manifest show every move first.

**Disadvantages:** Runs after the fact and by an operator with access to the store's machine; does not stop the next pass from re-importing; reads a local folder store only, not the Quest backend or Qdrant.

**Artifacts:**
- [evaluation/components/card_growth/impls/quarantine_tool.py](../../../evaluation/components/card_growth/impls/quarantine_tool.py)

**Solution id:** [store-and-find-cards](#store-and-find-cards) (Store and find cards)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### store-and-find-cards:no_cleanup

<!-- esoi-base: name=02836608 description=84328bf2 advantages=7b6e4724 disadvantages=56bf7e22 artifacts=dffddaac solution_id=7fdda0d1 -->

**Name:** Store as Copy Mode Leaves It

**Description:** Nothing is run over the store, so every namespaced copy a pass added stays in the index.

**Advantages:** Costs nothing and touches nothing: the floor a repair must beat.

**Disadvantages:** The store stays inflated; duplicates crowd the view, and every copy is fingerprinted and embedded again.

**Artifacts:**
- [evaluation/components/card_growth/impls/no_cleanup.py](../../../evaluation/components/card_growth/impls/no_cleanup.py)

**Solution id:** [store-and-find-cards](#store-and-find-cards) (Store and find cards)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### feed-context-sources:quest_collections

<!-- esoi-base: name=1d2fb1d2 description=d2c0b0ef advantages=f16fec75 disadvantages=eede45b8 artifacts=e55e8f32 solution_id=a830ae59 -->

**Name:** Collections That Belong to the Quest, Found Without a Spec

**Description:** Finds the habits, journals and trackers linked to a quest or filed under its category by itself, plus what a spec names (all enabled habits, or named collections with an optional entry category filter). A collection whose last entry is older than the watermark is never downloaded; the rest are paged newest first until older than the watermark, including edited entries, and every field is rendered by its own name in full.

**Advantages:** A quest sees its journal entry from an hour ago with no per-quest setup, and a quest that manages the whole schedule can watch all habits. Unchanged collections cost no download.

**Disadvantages:** Category sharing can pull in a broad category's collections, so the quest-level gate on lastEntryAt is what keeps it cheap. Edits to entries far below the newest page are missed.

**Artifacts:**
- [quest_ai_runner/body/intake_sources/context_sources_collections.py](../intake_sources/context_sources_collections.py)

**Solution id:** [feed-context-sources](#feed-context-sources) (Feed context sources)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### feed-context-sources:folder_files

<!-- esoi-base: name=de229213 description=9b845043 advantages=cbe5bf3f disadvantages=68ca2c39 artifacts=6ecfb348 solution_id=a830ae59 -->

**Name:** Files Added to the Quest Folder's human_context

**Description:** Lists files added or changed under the quest working folder's human_context folder since the watermark (not the from_quest folder the folder sync writes), with path, modified time, size and the first 600 characters, so a meeting router's transcript excerpts reach every consumer.

**Advantages:** Reaches material that never passes through Quest, with no per-quest setup beyond the folder mapping.

**Disadvantages:** Reads only text; binary files are skipped, and a long file is shown as an excerpt for the run to open.

**Artifacts:**
- [quest_ai_runner/body/intake_sources/context_sources_folder.py](../intake_sources/context_sources_folder.py)

**Solution id:** [feed-context-sources](#feed-context-sources) (Feed context sources)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### feed-context-sources:context_file

<!-- esoi-base: name=b20e9397 description=27950319 advantages=77a547a7 disadvantages=02413b6d artifacts=eee89521 solution_id=a830ae59 -->

**Name:** One Rolling CONTEXT_UPDATES File per Quest Folder, Per-Consumer Watermarks

**Description:** Writes everything new for one consumer in full to CONTEXT_UPDATES.md in the quest folder (newest section first, headed with the consumer, the window and counts per source, trimmed after 30 days) and hands the prompt only a short index. Each consumer (an autopilot, an interactive session, a chat) has its own watermark, seeded from the old per-quest stamp, and an autopilot run's watermark advances only after the executor reports the run done.

**Advantages:** The person's words reach the agent verbatim without filling the brief; a failed run no longer loses the news; one consumer reading the news no longer consumes it for the others.

**Disadvantages:** A run that fails leaves its section in the file, so the next pass writes the same items again under a new window; a task that never reports leaves its staged advance to expire after seven days.

**Artifacts:**
- [quest_ai_runner/body/intake_sources/context_updates_file.py](../intake_sources/context_updates_file.py)

**Solution id:** [feed-context-sources](#feed-context-sources) (Feed context sources)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.
