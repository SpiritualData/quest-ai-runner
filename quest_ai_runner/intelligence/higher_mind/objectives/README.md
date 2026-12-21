# Quest Intents

**Vision statement:** The AI works from the person's quests.

Breadcrumb: [Top](../../../../esoi/README.md) > [Intelligence](../../README.md) > Quest Intents

This sub-intent is an implementation of the solution `quest-intents` of its parent intent [`intelligence`](../../README.md).

Opportunities: A representative works across many quests, so the standing view it needs is wider than any one request: past conversations, recent context, the guidance learned from corrections, the ledger of what was asked, the predictions made and the person's long-term goal. That opens questions the parent solution does not ask: how a correction is kept in the person's own words and tracked until it is followed, how a view is held per quest, per intent and per representative without crossing scopes, how a reply is aimed at the person's end without hijacking a simple question, and which representative a request runs as, the same way in chat, tasks and background work.

## How the solutions fit together

Place On A Quest says which of the person's quests a message, goal, note or task belongs to, or none, by what each quest holds and means and a model's pick among the best candidates, through the one function the host supplies, so every surface picks a quest the same way and a pinned quest is left alone. Quest Intents keeps the person's quests as the standing view every request is read against, and its view hands the person's goals to Prioritization as the milestones of their solutions so they come in the order that matters. Long-Term Memory keeps what was said across conversations and says what bears on a request. Recall Recent Context hands the next turn the cards its last turns already found. Guidance ties the work to its purpose by framing the intent a quest sits under. Guide Toward The Long-Term Goal points a reply at the quest's next milestone without nagging.

## Code view

Each solution as a function call: inputs by position, parameters by name, outputs on the left.

```python
remember_across_requests()
guide_toward_longer_term_outcomes()
recent_records = recall_recent_context(record_input, load_input, file_store=file_store, scope_keys=scope_keys)
reply = guide_toward_the_long_term_goal(quest_context, conversation, message, directive_text=directive_text, word_limit=word_limit, model_tier=model_tier)
matching_quests, ranked_quests = place_on_a_quest(message, previous_message, person_quests, current_quest, max_quests=max_quests)
```

## Problems and ideals

**Problems**

- **[Messages Not Placed On The Quest They Belong To](place_on_a_quest/SPECS.md#prob-message-lands-on-no-quest):** A message, a goal, a note or a task is attached to a quest by whichever surface received it, each with its own way of picking (the first quest by priority, a word match, an embedding search, a model asked about the quests it was shown), so the same sentence lands on different quests in different places, a quest past the model's window is never offered, and a message no quest fits is given one anyway or none is asked about.

**Ideals**

- **[Message Served By Its Quest](place_on_a_quest/SPECS.md#ideal-message-served-by-its-quest):** Every message, goal, note and task is served by the quest it is about, or by none when no quest fits.

## Solutions

### [Remember across requests](SPECS.md#remember-across-requests) (`remember-across-requests`)

- **Uses:** [Learn from feedback](../../../consciousness/feedback_learning/README.md), [Put each request with its fitting representative](../../../consciousness/SPECS.md#quest-representatives)
- **Used by:** [Work from the person's quests](../../SPECS.md#quest-intents)
- **Entry call:** `quest_ai_runner.run("remember-across-requests", ...)`
- **Selected implementation:** **[Local Session-File Conversation Store](SPECS.md#remember-across-requestssession_file):** Reads local Claude session files and answers related-conversation queries in two stages: a cached per-file digest ranks every file by term relevance with a small recency boost and a recency floor, then only a capped shortlist is fully parsed, scope-filtered and sampled into slices. Parsed conversations sit in a small least-recently-used cache validated by modification time and size.
- **Metric:** **[Measure implementations on real cases](SPECS.md#metric-for-remember-across-requests):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.3333), (reference-set-check, 0.3333), (resource-metering, 0.3333)]
  - **Measured by:**
    - **[measurement-harness](../../../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[reference-set-check](../../../self/measuring_methods/SPECS.md#reference-set-check)**
    - **[resource-metering](../../../self/measuring_methods/SPECS.md#resource-metering)**

#### Top implementations of Remember across requests

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | `session_files` | 90% (9 of 10 cases) | free |  |
| 2 | `most_recent` | 50% (5 of 10 cases) | free |  |

The one in use is chosen at the deciding stage of the cascade (see the leaderboard), which can differ from the latest run ranked here.

**How it is scored:** **[Measure implementations on real cases](SPECS.md#metric-for-remember-across-requests)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### [Guide toward longer-term outcomes](SPECS.md#guide-toward-longer-term-outcomes) (`guide-toward-longer-term-outcomes`)

- **Uses:** [Declare what Quest holds and can do](../../../README.md)
- **Used by:** [Think critically about a request](../../SPECS.md#think-critically-about-a-request), [Work from the person's quests](../../SPECS.md#quest-intents)
- **Entry call:** `quest_ai_runner.run("guide-toward-longer-term-outcomes", 'quest-id')`
- **Selected implementation:** **[Computed Frame in the Prompt](SPECS.md#guide-toward-longer-term-outcomesframe-line):** The server computes a short frame from stored ids and the autopilot brief, the chat quest facts and the quest card carry it; no model call.
- **Metric:** **[Measure implementations on real cases](../../critical_thinking/SPECS.md#metric-for-guide-toward-longer-term-outcomes):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.25), (judge-response-quality, 0.25), (resource-metering, 0.25), (when-metrics-are-run, 0.25)]
  - **Measured by:**
    - **[measurement-harness](../../../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[Judge response quality](../../critical_thinking/SPECS.md#judge-response-quality)**
    - **[resource-metering](../../../self/measuring_methods/SPECS.md#resource-metering)**
    - **[when-metrics-are-run](../../../self/measuring_methods/SPECS.md#when-metrics-are-run)**

#### Top implementations of Guide toward longer-term outcomes

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | `frame_line` | 100% (3 of 3 cases) | $0.0223 |  |
| 2 | Prompts Without the Intent Frame (`none`) | 50% (5 of 10 cases) | $0.0249 |  |

The one in use is chosen at the deciding stage of the cascade (see the leaderboard), which can differ from the latest run ranked here.

**How it is scored:** **[Measure implementations on real cases](../../critical_thinking/SPECS.md#metric-for-guide-toward-longer-term-outcomes)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### [Recall recent context](SPECS.md#recall-recent-context) (`recall-recent-context`)

**Purpose:** Hands the next turn of a conversation the cards its last turns already found, so a short follow-up needs no restating.

**Approach:** Stores each turn's selected cards under the work item's key and returns the relevant ones at the start of the next turn.

**Application question:** Where should recent turns be remembered, and how many turns and cards should carry into your next message?

**Out of scope:** Finding cards by meaning, and a follow-up that shares no words with the earlier turns it refers to.

- **Problems:**
  - **[Private Data Crossing Scope](../../../body/internal_context/SPECS.md#prob-private-data-crosses-scope):** Data from one user, team or quest reaches another one's prompt or store, through retrieval, caches, conversation recall, shared stores or the sources fed to the AI.
- **Ideals:**
  - **[Contained Scope](../../../body/internal_context/SPECS.md#ideal-contained-scope):** Data stays inside the user, team and quest it belongs to, on every read and write path.
- **Used by:** [Work from the person's quests](../../SPECS.md#quest-intents)
- **Entry call:** `quest_ai_runner.run("recall-recent-context", 'quest-id')`
- **Selected implementation:** **[Lexical-Gated Scoped File Store](SPECS.md#recall-recent-contextfile):** Keeps one small JSON file per scope (conversation, work item, global), merges them with the narrowest scope winning, drops records whose scope tags do not match the requested work item, and passes only cards that clear a no-model lexical overlap gate weighted by scope and recency. The immediately previous turn's conversation cards pass automatically on a follow-up.
- **Metric:** **[Measure implementations on real cases](SPECS.md#metric-for-recall-recent-context):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.3333), (reference-set-check, 0.3333), (resource-metering, 0.3333)]
  - **Measured by:**
    - **[measurement-harness](../../../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[reference-set-check](../../../self/measuring_methods/SPECS.md#reference-set-check)**
    - **[resource-metering](../../../self/measuring_methods/SPECS.md#resource-metering)**

#### Top implementations of Recall recent context

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | `file_store_filter` | 90% (9 of 10 cases) | free |  |
| 2 | `last_turn` | 60% (6 of 10 cases) | free |  |

The one in use is chosen at the deciding stage of the cascade (see the leaderboard), which can differ from the latest run ranked here.

**How it is scored:** **[Measure implementations on real cases](SPECS.md#metric-for-recall-recent-context)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### [Guide toward the long-term goal](SPECS.md#guide-toward-the-long-term-goal) (`guide-toward-the-long-term-goal`)

**Purpose:** Keeps the person moving toward the end they are working for, without hijacking a simple question or nagging.

**Approach:** The reply voice answers first. A directive about the long-term goal is added to it, saying when to add one short pointer, at which level, with the real milestone and reading, and when to leave it out; a grader checks both sides on labelled cases.

**Application question:** What long-term goal are you working toward, and how short should the reminder of it be?

**Out of scope:** Choosing the milestone or the metric (the quest and its intent hold them), creating or linking intents (only a person does), the representative's standing view (quest-intents holds it) and correcting a repeated mistake (guide-by-feedback does that).

- **Problems:**
  - **[Long-Term Goal Goes Quiet](../../../consciousness/SPECS.md#prob-long-term-goal-goes-quiet):** The AI answers the request in front of it and lets the person's long-term goal go quiet, so each small task is done without the end in sight; a pointer to the goal in every reply nags, hijacks a simple question or lands on a person who is in a hurry or upset.
- **Ideals:**
  - **[Moves Me Forward Without Nagging](../../../consciousness/SPECS.md#ideal-moves-me-forward):** From the call: every reply answers what was asked first and, at a natural moment, keeps the person's next milestone in view, at the intent level they are working at.
- **Used by:** [Work from the person's quests](../../SPECS.md#quest-intents)
- **Entry call:** `quest_ai_runner.run("guide-toward-the-long-term-goal", 'What should I work on first this week?')`
- **Selected implementation:** **[Long-Term Guidance Section in the Reply Voice](SPECS.md#guide-toward-the-long-term-goalguided_v2):** The shipped reply voice carries a LONG_TERM_GUIDANCE section: decide first when the answer stands alone (urgent, upset, narrow, unrelated, already raised), otherwise answer fully and end with exactly one sentence naming the next target and its current reading at the goal, quest or portfolio level the context holds.
- **Metric:** **[Measure implementations on real cases](SPECS.md#metric-for-guide-toward-the-long-term-goal):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.3333), (judge-response-quality, 0.3333), (resource-metering, 0.3333)]
  - **Measured by:**
    - **[measurement-harness](../../../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[Judge response quality](../../critical_thinking/SPECS.md#judge-response-quality)**
    - **[resource-metering](../../../self/measuring_methods/SPECS.md#resource-metering)**

#### Top implementations of Guide toward the long-term goal

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Long-Term Guidance Section in the Reply Voice (`guided_v2`) | 90% (9 of 10 cases) | $0.0087 | selected |
| 2 | Reply Voice Plus a Long-Term Guidance Directive (Proposed) (`guided`) | 67% (16 of 24 cases) | $0.0111 |  |
| 3 | Plain Answer Only (Floor) (`no_nudge`) | 50% (12 of 24 cases) | $0.0060 |  |

2 more compared; the full list is in the results log.

**How it is scored:** **[Measure implementations on real cases](SPECS.md#metric-for-guide-toward-the-long-term-goal)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### [Place a request on a quest](place_on_a_quest/README.md) (`place-on-a-quest`)

**Purpose:** Say which of the person's quests a message, goal, note or task belongs to, or none, the same way on every surface that picks one.

**Approach:** Rank the person's quests for the text by what each quest holds (its words) and what it means (its embedding), both reading what the quest is for (its vision statement and purpose, one shared text) beside the owner's scope, which stays the binding routing rule, show the model the best candidates first by number, and let the model pick which are about the text, or none; the user's priority orders what is left. The host (the Quest backend) owns the quests and supplies the function; the runner calls it through this port and never guesses a quest by its own heuristics when it is present.

**Application question:** What is your message about, what quest are you working in, and may it belong to more than one quest?

**Out of scope:** Holding the quests and their intents as the standing view and framing work with them (Quest Intents). A quest the person chose explicitly, such as the Quest chat of one quest: an explicit choice is not classification, so the pin stays. Whether a write may bind to a quest unasked, which is the host's write guard over the placement.

- **Problems:**
  - **[Messages Not Placed On The Quest They Belong To](place_on_a_quest/SPECS.md#prob-message-lands-on-no-quest):** A message, a goal, a note or a task is attached to a quest by whichever surface received it, each with its own way of picking (the first quest by priority, a word match, an embedding search, a model asked about the quests it was shown), so the same sentence lands on different quests in different places, a quest past the model's window is never offered, and a message no quest fits is given one anyway or none is asked about.
- **Ideals:**
  - **[Message Served By Its Quest](place_on_a_quest/SPECS.md#ideal-message-served-by-its-quest):** Every message, goal, note and task is served by the quest it is about, or by none when no quest fits.
- **Used by:** [Work from the person's quests](../../SPECS.md#quest-intents)
- **Entry call:** `quest_ai_runner.run("place-on-a-quest", ...)`
- **Selected implementation:** **[Words and Meaning Candidates, the Model Picks](place_on_a_quest/SPECS.md#place-on-a-questhybrid-candidate-ranker):** Candidates ranked by IDF-weighted word overlap over each quest's whole document (vision statement, purpose, category, scope, state, open outcomes, notes, goals, collection entries) plus an embedding bonus from the quest cards, with evidence snippets saying where each match came from; then the model picks which numbered quests the text is about, or none, shown each quest's vision statement and purpose as their own lines under the owner's binding scope. quest-backend app/business/quests/quest_candidates.py (rank_quests_for_message, lexical_rank, semantic_quest_candidates) leads the candidates of quest_selection.select_and_rank_quests_for_text; measured by evaluation/components/place_on_a_quest/impls/hybrid_candidate_ranker.py (no model) and hybrid_candidate_ranker_model.py.
- **Metric:** **[Measure implementations on real cases](place_on_a_quest/SPECS.md#metric-for-place-a-request-on-a-quest):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.2), (labelled-answer-check, 0.2), (real-use-replay, 0.2), (resource-metering, 0.2), (when-metrics-are-run, 0.2)]
  - **Measured by:**
    - **[measurement-harness](../../../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[labelled-answer-check](../../../self/measuring_methods/SPECS.md#labelled-answer-check)**
    - **[real-use-replay](../../../self/measuring_methods/SPECS.md#real-use-replay)**
    - **[resource-metering](../../../self/measuring_methods/SPECS.md#resource-metering)**
    - **[when-metrics-are-run](../../../self/measuring_methods/SPECS.md#when-metrics-are-run)**

## One level below

This intent is implemented by the sub-intents and solutions below it; each shows whether it goes deeper. A link to SPECS.md goes to a solution with no page of its own: its full specification, with its implementations, is there.

- **[Remember across requests](SPECS.md#remember-across-requests)**
- **[Guide toward longer-term outcomes](SPECS.md#guide-toward-longer-term-outcomes)**
- **[Recall recent context](SPECS.md#recall-recent-context)**: Hands the next turn of a conversation the cards its last turns already found, so a short follow-up needs no restating.
- **[Guide toward the long-term goal](SPECS.md#guide-toward-the-long-term-goal)**: Keeps the person moving toward the end they are working for, without hijacking a simple question or nagging.
- **[Place a request on a quest](place_on_a_quest/README.md)** (solution with implementations): Say which of the person's quests a message, goal, note or task belongs to, or none, the same way on every surface that picks one.

## Solutions from a library

- [Remember across requests](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/higher_mind/README.md) (`remember-across-requests`): The retention policy and the recall over the Body's store for one subject, a person or an AI representative: what is kept across requests, for how long, how it is found again and which askers may see it. Adopted from the library `hub`.
- [Guide toward longer-term outcomes](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/higher_mind/README.md) (`guide-toward-longer-term-outcomes`): An infrequent, longer-term nudge to the Planner, drawn from the objectives, and the context-specific criteria for what a good response is in this situation. Adopted from the library `hub`.
- [Remember across requests](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/higher_mind/README.md) (`recall-recent-context`): The retention policy and the recall over the Body's store for one subject, a person or an AI representative: what is kept across requests, for how long, how it is found again and which askers may see it. Specializes the library `hub`.
- [Guide toward longer-term outcomes](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/higher_mind/README.md) (`guide-toward-the-long-term-goal`): An infrequent, longer-term nudge to the Planner, drawn from the objectives, and the context-specific criteria for what a good response is in this situation. Specializes the library `hub`.
- [Track live objectives](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/higher_mind/README.md) (`place-on-a-quest`): The live hierarchy of intents and goals across requests. Specializes the library `hub`.

## Metrics

- **[Measure implementations on real cases](SPECS.md#metric-for-guide-by-feedback):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use. (leader `ledger_guidance`, 12 of 16 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-learn-from-feedback):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use. (leader `ledger_guidance`, 12 of 16 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-surface-useful-information-unasked):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use. (leader `file_store`, 12 of 12 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-put-each-request-with-its-fitting-representative):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use. (leader `persona_resolver_precedence`, 14 of 16 cases)

## Specification files

- Specifications beside the code: [quest_ai_runner/intelligence/higher_mind/objectives/place_on_a_quest](place_on_a_quest/README.md)
- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)
- Specifications: [intent.csv](intent.csv), [solutions.csv](solutions.csv), [implementations.csv](implementations.csv), [metrics.csv](metrics.csv)
- This intent's solutions, problems and ideals are kept in the folders beside the code listed above; `esoi specs where ID` names the file of any specification

*Generated from the CSV files beside this page by `esoi readmes`. Edit the CSV files, not this page.*
