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

> Not filled in (add a line such as `**Opportunities:** text` to fill one): Opportunities, Solution coherence, Solution diagram, Definitions, Uses solution ids.

> **Definitions inherited from the intents above** (generated)
>
> - **Hub** ([defined in Quest AI Runner](../SPECS.md#quest-ai-runner)): The AI Hub of Hubs, the shared library that does the thinking any product could use: choosing what to read, planning, calling AI models, checking the work and learning from corrections.
> - **Quest** ([defined in Quest AI Runner](../SPECS.md#quest-ai-runner)): The app where a person keeps what they are working toward, with its goals, habits, notes and tasks.
> - **A quest** ([defined in Quest AI Runner](../SPECS.md#quest-ai-runner)): One thing a person is working toward in Quest, with everything recorded about it.
> - **Representative** ([defined in Quest AI Runner](../SPECS.md#quest-ai-runner)): The AI character that answers for a person or a team in Quest.

## Problems

### prob-app-help-unreliable

<!-- esoi-base: name=bf372933 description=0ee58188 who_has_it=b38b36f3 significance=f31251a3 impediment=819d619b workarounds=0fe1baa5 solution_ids=6643fd32 ideal_ids=11a2e27c parent_problem_ids=4421a273 -->

**Name:** Unreliable Help With The App

**Description:** Questions about how to use Quest, or what its AI can do for the person, are answered from guesses instead of the product's documentation and actual reach: the AI describes a capability it does not have, or says it cannot do something it can.

**Who has it:** New users finding their way around the app, and team members who use only a fraction of its features.

**Significance:** Guiding a person through the app is one of the AI's largest opportunities: a person who cannot find a feature does not use it, and a person told the AI cannot do something often stops asking. In production one person was told about a submission script that does not exist and two others were told AI work was switched off in their settings when the request could have been done.

**Impediment:** A usage question has to be told apart from a request to act; the documentation changes with every release; what the AI can reach differs per person, team and deployment, and a model fills a gap in its prompt with a plausible capability.

**Workarounds:** The product documentation kept current and included in the chat's context; the message router; tool descriptions with when-to-use text; an answer check that flags claims of unexecuted work.

**Solution ids:**
- [quest-context](../../quest_ai_runner/body/SPECS.md#quest-context) (Give each request the person's own Quest context)

**Ideal ids:**
- [ideal-self-explaining-app](../../quest_ai_runner/intelligence/subconscious/context_retriever/SPECS.md#ideal-self-explaining-app) (Self-Explaining App)

**Parent problem ids:**
- [QP2](../../quest_ai_runner/body/SPECS.md#qp2) (Help That Does Not Know The Person)

> Not filled in (add a line such as `**Context:** text` to fill one): Context, Constraints.

## Solutions

> **Solutions of this intent at a glance** (generated)
>
> - [cache-cards](#cache-cards): Serve the last known card listing and hold every failed write for replay whenever the card backend is unreachable. Chosen now: [Durable File Cache](../../quest_ai_runner/body/internal_context/card_store/SPECS.md#cache-cardsfile) (it is the one selected). [Durable File Cache Under Outage Scenarios](../../quest_ai_runner/body/internal_context/SPECS.md#cache-cardsfile_cache) is a challenger at offline.
> - [recall-recent-context](#recall-recent-context): Stores each turn's selected cards under the work item's key and returns the relevant ones at the start of the next turn. Chosen now: [Lexical-Gated Scoped File Store](../../quest_ai_runner/intelligence/higher_mind/objectives/SPECS.md#recall-recent-contextfile) (it is the one selected).

### cache-cards

<!-- esoi-base: name=784fd388 approach=212a8572 purpose=b28ae7a2 description=ef2ca9d9 out_of_scope=08dc82d5 measures_of_success=4ee7ec32 milestones=bf7d5642 knowledge=8196116e parameters=e61d4399 inputs=3b82307c outputs=2c21f30a effects=ce7b6004 usage_notes=a50e6556 operator=10e83148 problem_ids=2ef331ed ideal_ids=7a8dcd91 metric_ids=bd16730c implementations=7191c4b6 selected=3b9c358f interface_name=651b3c4d authoritative_metric_id=bd16730c milestones_sentence=85505bc6 -->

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

**Operator:** the card store (automation)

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

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Limitations:** text` to fill one): Limitations, Tags, Application question, Specializes, Adopts.

### recall-recent-context

<!-- esoi-base: name=bcb563e5 approach=70d778f3 purpose=730c1d80 description=42fe8a91 out_of_scope=e81de08a measures_of_success=80151db3 milestones=30e6cee5 knowledge=22bce78d parameters=e51af71f inputs=e306873b outputs=bc3309ca effects=e51f2a90 usage_notes=5d7d03ba operator=10e83148 problem_ids=94d76bfd ideal_ids=4b0bb344 metric_ids=f0eae231 implementations=3b9c358f selected=3b9c358f interface_name=420a243c authoritative_metric_id=f0eae231 milestones_sentence=af2f0952 -->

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

**Operator:** the card store (automation)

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

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Limitations:** text` to fill one): Limitations, Tags, Application question, Specializes, Adopts.
