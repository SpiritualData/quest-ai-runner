# Quest Intents

**Vision statement:** The AI works from the person's quests.

Breadcrumb: [Top](../../../../esoi/README.md) > [Intelligence](../../README.md) > Quest Intents

This sub-intent is an implementation of the solution `quest-intents` of its parent intent [`intelligence`](../../README.md).

**Opportunities:** A representative works across many quests, so the standing view it needs is wider than any one request: past conversations, recent context, the guidance learned from corrections, the ledger of what was asked, the predictions made and the person's long-term goal. That opens questions the parent solution does not ask: how a correction is kept in the person's own words and tracked until it is followed, how a view is held per quest, per intent and per representative without crossing scopes, how a reply is aimed at the person's end without hijacking a simple question, and which representative a request runs as, the same way in chat, tasks and background work.

**Description:** Conversation recall, recent context, feedback guidance, predictions, reflections and quest cards are each read separately at the start of a request and prepended to the context block, fenced per quest or global; a representative's learned notes and context preferences are read with no scope; declined proposals arrive from the host's escalation history.

**Advantages:** Built; each store is measured on its own; a failure in one does not stop the others.

**Disadvantages:** No view of what an intent or the quest settled; several budgets and paths, each of which must apply the fence; the representative's notes cross quests; chat and background work read different subsets.

**Artifacts:** [quest_ai_runner/intelligence/higher_mind/objectives/area.py](area.py)

## How the solutions fit together

Place On A Quest says which of the person's quests a message, goal, note or task belongs to, or none, by what each quest holds and means and a model's pick among the best candidates, through the one function the host supplies, so every surface picks a quest the same way and a pinned quest is left alone. Quest Intents keeps the person's quests as the standing view every request is read against, and its view hands the person's goals to Prioritization as the milestones of their solutions so they come in the order that matters. Long-Term Memory keeps what was said across conversations and says what bears on a request. Recall Recent Context hands the next turn the cards its last turns already found. Guidance ties the work to its purpose by framing the intent a quest sits under. Guide Toward The Long-Term Goal points a reply at the quest's next milestone without nagging.

## Definitions

- **Hub** ([defined in Quest AI Runner](../../../../esoi/README.md)): The AI Hub of Hubs, the shared library that does the thinking any product could use: choosing what to read, planning, calling AI models, checking the work and learning from corrections.
- **Quest** ([defined in Quest AI Runner](../../../../esoi/README.md)): The app where a person keeps what they are working toward, with its goals, habits, notes and tasks.
- **A quest** ([defined in Quest AI Runner](../../../../esoi/README.md)): One thing a person is working toward in Quest, with everything recorded about it.
- **Representative** ([defined in Quest AI Runner](../../../../esoi/README.md)): The AI character that answers for a person or a team in Quest.

## Code view

Each solution as a function call: inputs by position, parameters by name, outputs on the left.

```python
remember_across_requests()
guide_toward_longer_term_outcomes()
reply = guide_toward_the_long_term_goal(quest_context, conversation, message, directive_text=directive_text, word_limit=word_limit, model_tier=model_tier)
priority, applications, next, quiet = know_what_is_next_on_quests(holdings, history)
```

## Problems and ideals

**Problems**

- **[Next Step Not Visible](SPECS.md#prob-next-step-not-known-across-quests):** A person with several quests has to read through them to find what needs doing next, and what one place offers them next can differ from what another offers.

**Ideals**

- **[Message Served By Its Quest](place_on_a_quest/SPECS.md#ideal-message-served-by-its-quest):** Every message, goal, note and task is served by the quest it is about, or by none when no quest fits.

## Solutions

### [Remember across requests](SPECS.md#remember-across-requests) ([`remember-across-requests`](SPECS.md#remember-across-requests))

- **Uses:** `@esoi/evolve-python-code`, [Learn from feedback](../../../consciousness/feedback_learning/README.md), [Put each request with its fitting representative](../../../../esoi/request-and-decision-routing/SPECS.md#quest-representatives)
- **Used by:** [Work from the person's quests](../../SPECS.md#quest-intents)
- **Entry call:** `quest_ai_runner.run("remember-across-requests", ...)`
- **Selected implementation:** **[Local Session-File Conversation Store](SPECS.md#remember-across-requestssession_file):** Reads local Claude session files and answers related-conversation queries in two stages: a cached per-file digest ranks every file by term relevance with a small recency boost and a recency floor, then only a capped shortlist is fully parsed, scope-filtered and sampled into slices. Parsed conversations sit in a small least-recently-used cache validated by modification time and size.
- **Metric:** **[Measure implementations on real cases](SPECS.md#metric-for-remember-across-requests):** The pass rate, passed cases out of cases run, of each implementation on the same cases, with the recorded cost as the tie-break; each run is one row of the results file pinned to the commit and the cases hash, and the leaderboard compares rows only when the hash matches. Cannot see: Only related_slices is driven (current_slice, filters, any database-backed ConversationStore and ClaudeConversationsAdapter are not), and case CNV-010 pins a paraphrase gap.
  - **Formula:** [(measurement-harness, 0.3333), (reference-set-check, 0.3333), (resource-metering, 0.3333)]
  - **Measured by:**
    - **[measurement-harness](../../../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[reference-set-check](../../../self/measuring_methods/SPECS.md#reference-set-check)**
    - **[resource-metering](../../../self/measuring_methods/SPECS.md#resource-metering)**

#### Top implementations of Remember across requests

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | `session_files` | 90% (9 of 10 cases) | free |  |
| 2 | `most_recent` | 50% (10 of 20 in 2 runs of 10 cases) | free |  |

How sure: not yet. The lead of `session_files` over `most_recent` isn't enough to expect the same on other cases, and more would settle it.

**How it is scored:** **[Measure implementations on real cases](SPECS.md#metric-for-remember-across-requests)**. The pass rate, passed cases out of cases run, of each implementation on the same cases, with the recorded cost as the tie-break; each run is one row of the results file pinned to the commit and the cases hash, and the leaderboard compares rows only when the hash matches.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### [Guide toward longer-term outcomes](SPECS.md#guide-toward-longer-term-outcomes) ([`guide-toward-longer-term-outcomes`](SPECS.md#guide-toward-longer-term-outcomes))

- **Uses:** `@esoi/evolve-python-code`, [Declare what Quest holds and can do](../../../README.md)
- **Used by:** [Think critically about a request](../../SPECS.md#think-critically-about-a-request), [Work from the person's quests](../../SPECS.md#quest-intents)
- **Entry call:** `quest_ai_runner.run("guide-toward-longer-term-outcomes", 'quest-id')`
- **Selected implementation:** **[Computed Frame in the Prompt](SPECS.md#guide-toward-longer-term-outcomesframe-line):** The server computes a short frame from stored ids and the autopilot brief, the chat quest facts and the quest card carry it; no model call.
- **Metric:** **[Judge response quality](../../critical_thinking/SPECS.md#metric-for-guide-toward-longer-term-outcomes):** The pass rate of each arm on the same cases, with input tokens per passing case as the tie-break, as rows of the results file pinned to the commit and the cases hash. The intent_grounding cases are not built yet; the arms are run by decision under the metric run policy. Cannot see: The intent_grounding cases are not built yet; the arms are run by decision under the metric run policy. Both intent_grounding arms generate through a model. Build needed: a scripted-ideal-reply arm that scores the framed prompt without a model.
  - **Formula:** [(measurement-harness, 0.25), (judge-response-quality, 0.25), (resource-metering, 0.25), (when-metrics-are-run, 0.25)]
  - **Measured by:**
    - **[measurement-harness](../../../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[Judge response quality](../../critical_thinking/SPECS.md#judge-response-quality)**
    - **[resource-metering](../../../self/measuring_methods/SPECS.md#resource-metering)**
    - **[when-metrics-are-run](../../../self/measuring_methods/SPECS.md#when-metrics-are-run)**

#### Top implementations of Guide toward longer-term outcomes

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | `frame_line` | 100% (6 of 6 in 2 runs of 3 cases) | $0.0223 |  |
| 2 | Prompts Without the Intent Frame (`none`) | 50% (10 of 20 in 2 runs of 10 cases) | $0.0249 |  |

How sure: not yet. The lead of `frame_line` over `none` isn't enough to expect the same on other cases, and more would settle it.

**How it is scored:** **[Judge response quality](../../critical_thinking/SPECS.md#metric-for-guide-toward-longer-term-outcomes)**. The pass rate of each arm on the same cases, with input tokens per passing case as the tie-break, as rows of the results file pinned to the commit and the cases hash.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### [Guide toward the long-term goal](SPECS.md#guide-toward-the-long-term-goal) ([`guide-toward-the-long-term-goal`](SPECS.md#guide-toward-the-long-term-goal))

**Purpose:** Keeps the person moving toward the end they are working for, without hijacking a simple question or nagging.

**Approach:** The reply voice answers first. A directive about the long-term goal is added to it, saying when to add one short pointer, at which level, with the real milestone and reading, and when to leave it out; a grader checks both sides on labelled cases.

**Out of scope:** Choosing the milestone or the metric (the quest and its intent hold them), creating or linking intents (only a person does), the representative's standing view (quest-intents holds it) and correcting a repeated mistake (guide-by-feedback does that).

- **Problems:**
  - **[Long-Term Goal Goes Quiet](../../../consciousness/SPECS.md#prob-long-term-goal-goes-quiet):** The AI answers the request in front of it and lets the person's long-term goal go quiet, so each small task is done without the end in sight; a pointer to the goal in every reply nags, hijacks a simple question or lands on a person who is in a hurry or upset.
- **Ideals:**
  - **[Moves Me Forward Without Nagging](../../../consciousness/SPECS.md#ideal-moves-me-forward):** From the call: every reply answers what was asked first and, at a natural moment, keeps the person's next milestone in view, at the intent level they are working at.
- **Uses:** `@esoi/evolve-python-code`
- **Used by:** [Work from the person's quests](../../SPECS.md#quest-intents)
- **Entry call:** `quest_ai_runner.run("guide-toward-the-long-term-goal", 'What should I work on first this week?')`
- **Selected implementation:** **[Long-Term Guidance Section in the Reply Voice](SPECS.md#guide-toward-the-long-term-goalguided_v2):** The shipped reply voice carries a LONG_TERM_GUIDANCE section: decide first when the answer stands alone (urgent, upset, narrow, unrelated, already raised), otherwise answer fully and end with exactly one sentence naming the next target and its current reading at the goal, quest or portfolio level the context holds.
- **Metric:** **[Judge response quality](SPECS.md#metric-for-guide-toward-the-long-term-goal):** Per implementation on the same labelled cases: nudge cases right, restraint cases right, awkwardness on restraint cases, each per intent level (quest, goal, rep), and model calls per case, the grader's included; one row per run pinned to the commit and the cases hash. Cannot see: Twenty-four invented scenarios, so a first reading, not a population; the right level and the right moment are the case author's judgment; the grader is a model (sonnet through claude -p) and the reply model is the cheap tier, so the figures move with both.
  - **Formula:** [(measurement-harness, 0.3333), (judge-response-quality, 0.3333), (resource-metering, 0.3333)]
  - **Measured by:**
    - **[measurement-harness](../../../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[Judge response quality](../../critical_thinking/SPECS.md#judge-response-quality)**
    - **[resource-metering](../../../self/measuring_methods/SPECS.md#resource-metering)**

#### Top implementations of Guide toward the long-term goal

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Long-Term Guidance Section in the Reply Voice (`guided_v2`) | 90% (18 of 20 in 2 runs of 10 cases) | $0.0087 | selected |
| 2 | Reply Voice Plus a Long-Term Guidance Directive (Proposed) (`guided`) | 67% (32 of 48 in 2 runs of 24 cases) | $0.0111 |  |
| 3 | Plain Answer Only (Floor) (`no_nudge`) | 50% (24 of 48 in 2 runs of 24 cases) | $0.0060 |  |

How sure: not yet. The lead of `guided_v2` over `guided`, `no_nudge`, `reply_voice` isn't enough to expect the same on other cases, and more would settle it.

2 more compared; the full list is in the results log.

**How it is scored:** **[Judge response quality](SPECS.md#metric-for-guide-toward-the-long-term-goal)**. Per implementation on the same labelled cases: nudge cases right, restraint cases right, awkwardness on restraint cases, each per intent level (quest, goal, rep), and model calls per case, the grader's included; one row per run pinned to the commit and the cases hash.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### [Know what is next on a person's quests](next_on_quests/README.md) ([`know-what-is-next-on-quests`](next_on_quests/SPECS.md#know-what-is-next-on-quests))

**Purpose:** Give a person on Quest the same answer to what is next that anyone applying ESOI gets, from everything their quests already hold.

**Approach:** State what Quest holds in the plain terms of Understand next focus, and say its answer in Quest's words.

**Out of scope:** What could come next and its order (ESOI), whether it is worth interrupting for (the hub), reading and writing the database (the host).

- **Problems:**
  - **[Next Step Not Visible](SPECS.md#prob-next-step-not-known-across-quests):** A person with several quests has to read through them to find what needs doing next, and what one place offers them next can differ from what another offers.
  - **[Shared intelligence kept in the product](../../../SPECS.md#prob-shared-intelligence-kept-in-the-product):** Intelligence any product could use (how a common request is recognised, how context is chosen, how a reply is judged) is built inside one product, so improvements made elsewhere do not reach its users and its own reach nobody else.
- **Ideals:**
  - **[Focused product](../../../SPECS.md#ideal-thin-product-layer):** A product built on shared intelligence is strongest when it holds only what is its own, because everything else then improves without it.
- **Uses:** `@hub/understand-next-focus`, `@hub/ask-the-question-that-matters-most`, `@esoi/evolve-python-code`
- **Used by:** [Work from the person's quests](../../SPECS.md#quest-intents)
- **Entry call:** `quest_ai_runner.run("know-what-is-next-on-quests", ...)`
- **Selected implementation:** **[Quest Records to the Hub](next_on_quests/SPECS.md#know-what-is-next-on-questsquest-records-to-the-hub):** Pure functions rename and reshape: records to a situation, candidates to applications, kept ids to ESOI's. ESOI orders each quest's open steps, the hub's Ask the question that matters most weighs the interruption, and its Understand next focus compares each quest's first step.
- **Latest result:** not measured yet
- **Metric:** **[Check answers against labels](next_on_quests/SPECS.md#metric-for-know-what-is-next-on-a-persons-quests):** The share of written holdings whose situation and applications are what their writer expects; then, over everyone who uses Quest, applications finished over finished and passed over.
  - **Formula:** [(labelled-answer-check, 1)]
  - **Measured by:**
    - **[labelled-answer-check](../../../self/measuring_methods/SPECS.md#labelled-answer-check)**

## One level below

This intent is implemented by the sub-intents and solutions below it; each shows whether it goes deeper. A link to SPECS.md goes to a solution with no page of its own: its full specification, with its implementations, is there.

- **[Remember across requests](SPECS.md#remember-across-requests)**
- **[Guide toward longer-term outcomes](SPECS.md#guide-toward-longer-term-outcomes)**
- **[Guide toward the long-term goal](SPECS.md#guide-toward-the-long-term-goal)**: Keeps the person moving toward the end they are working for, without hijacking a simple question or nagging.
- **[Know what is next on a person's quests](next_on_quests/README.md)** (solution with implementations): Give a person on Quest the same answer to what is next that anyone applying ESOI gets, from everything their quests already hold.

## Solutions from a library

- [Remember across requests](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/higher_mind/README.md) (`remember-across-requests`): The retention policy and the recall over the Body's store for one subject, a person or an AI representative: what is kept across requests, for how long, how it is found again and which askers may see it. Adopted from the library `hub`.
- [Guide toward longer-term outcomes](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/higher_mind/README.md) (`guide-toward-longer-term-outcomes`): An infrequent, longer-term nudge to the Planner, drawn from the objectives, and the context-specific criteria for what a good response is in this situation. Adopted from the library `hub`.

## Metrics

- **[Measure implementations on real cases](SPECS.md#metric-for-guide-by-feedback):** The pass rate, passed cases out of cases run, of each implementation on the same cases, with the recorded cost as the tie-break; each run is one row of the results file pinned to the commit and the cases hash, and the leaderboard compares rows only when the hash matches. Cannot see: The guidance provider has no relevance cut below the card limit, so a stored rule that does not bear on a turn is shown while the limit has room (FL-06, FL-09, FL-10, FL-16). (leader `ledger_guidance`, 12 of 16 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-learn-from-feedback):** The pass rate, passed cases out of cases run, of each implementation on the same cases, with the recorded cost as the tie-break; each run is one row of the results file pinned to the commit and the cases hash, and the leaderboard compares rows only when the hash matches. Cannot see: Its misses are guidance-selection precision, not storage; fidelity of the stored words is pinned by tests/test_feedback_ledger*.py. (leader `ledger_guidance`, 12 of 16 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-recall-recent-context):** The pass rate, passed cases out of cases run, of each implementation on the same cases, with the recorded cost as the tie-break; each run is one row of the results file pinned to the commit and the cases hash, and the leaderboard compares rows only when the hash matches. Cannot see: Only the lexical gate is scored, and RCT-010 pins that a paraphrase sharing no word is missed. Item-level ranking (render_recent_cards, build_item_usage_hint) is covered only by tests/test_recent_context.py. (leader `file_store_filter`, 9 of 10 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-surface-useful-information-unasked):** The pass rate, passed cases out of cases run, of the live implementation on the rule's cases, recorded as a row of the results file pinned to the commit and the cases hash; a rule holds or does not, so the implementations are never ranked and a deliberately broken baseline must fail the same cases. Cannot see: Prediction quality is not measured at all: no case set replays recorded ask sequences through the anticipation engine, so nothing says how often a served prediction is right or what a wrong one costs. (leader `file_store`, 12 of 12 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-put-each-request-with-its-fitting-representative):** Per implementation on the same labelled requests: the share matching the label, the share of spawned work keeping its thread's representative, selections by bare mention or of a hidden representative, questions asked, and model calls per choice; one row per run pinned to the commit and the cases hash. Cannot see: Not built: no case set, arm or command exists yet. The label of the right representative is the case author's judgment of fit; it cannot see whether the person would have preferred another; the host's chat classifier runs in the host, so its arm needs the host. (leader `persona_resolver_precedence`, 14 of 16 cases)
- **[Measure implementations on real cases](place_on_a_quest/SPECS.md#metric-for-place-a-request-on-a-quest):** Per implementation on the same cases: the exact-match rate, the right quest within the first three candidates, model calls, dollars and seconds per case, and the balanced number; one row per run pinned to the commit and the cases hash. Idea ratings of the descriptions (0 to 4 on the five questions of esoi/idea-rating-scale.md): shared-quest-ranker 3,3,3,4,4 (an embedding of the title alone cannot see milestones); hybrid-candidate-ranker 4,4,3,2,4 (costs an index read); library-quest-judge 2,2,3,4,4 (sees only the first quests it is given). The results are in evaluation/components/results.csv and the leaderboard of the cascade. The account-replay stage is the production function on real data: quest-backend scripts/checks/quest_placement_replay.py runs select_and_rank_quests_for_text over one person's hand-created tasks of the last N days (the label is the quest each task sits on), with every database and vector write blocked, and prints per case and in a summary the exact match of the pick, the judge's own exact pick, the label within the first three, the judge's abstentions and the wrong picks that cross a team or an organization; its --arm overlay runs the repository's own placement code in-process on a deployed image before a release (the quest embeddings, and the earlier placed items a case may learn from, computed in memory; for each case only items placed strictly before it count, a temporal split) and --task-ids restricts the cases to a labelled set. Public cases may carry optional examples (earlier placed items); the example-vote arms read them. Its rows and case text are kept in a private folder outside every repository, never in evaluation/components/results.csv. Cannot see: The first stage uses a local embedding model (bge-small) in place of the production embedding service, so its absolute numbers describe the ranking's shape, not production's. The public account is small and invented and the two model arms tie within noise, so the selection is a best guess, not significant; more cases with near-duplicate quests are the next thing to add. The index read the hybrid ranking needs per placement is not in the fixtures' time. The public quests carry no vision statement or purpose, so the fields that say what a quest is for are measured only on real cases and the account replay. The fixtures stand in for the database, so what the real data adds (notes, goals, entries) is only measured on the real source. (leader `example_vote_ranker_model`, 50 of 50 cases)

## Specification files

- Specifications beside the code: [quest_ai_runner/intelligence/higher_mind/objectives/next_on_quests](next_on_quests/README.md), [quest_ai_runner/intelligence/higher_mind/objectives/place_on_a_quest](place_on_a_quest/README.md)
- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)
- Specifications: [intent.csv](intent.csv), [problems.csv](problems.csv), [solutions.csv](solutions.csv), [implementations.csv](implementations.csv), [metrics.csv](metrics.csv)
- This intent's solutions, problems and ideals are kept in the folders beside the code listed above; `esoi specs where ID` names the file of any specification

*Generated from the CSV files beside this page by `esoi readmes`. Edit the CSV files, not this page.*
