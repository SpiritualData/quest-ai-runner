# Quest Holdings Declaration

**Vision statement:** Quest tells the hub what a person holds, placed in its quest and scope.

Breadcrumb: [Top](../README.md) > Quest Holdings Declaration

This sub-intent is an implementation of the solution `declare-what-quest-holds` of its parent intent [`quest-ai-runner`](../README.md).

**Description [human]:** Spec-only intent: the declarations of what a person's Quest holds (intents, quests, records and their scope) that Quest AI Runner hands the hub, with the code folders that hold them listed in its artifacts.

**Advantages [human]:** The hub reads each request's records from the quest it belongs to without Quest AI Runner knowing how Quest stores them.

**Disadvantages [human]:** A spec-only intent: its code stays in the folders its artifacts name until the declarations move into one folder.

**Artifacts:** [quest_ai_runner/body/internal_context](../../quest_ai_runner/body/internal_context); [quest_ai_runner/intelligence/higher_mind/objectives](../../quest_ai_runner/intelligence/higher_mind/objectives)

## Definitions

- **Hub** ([defined in Quest AI Runner](../README.md)): The AI Hub of Hubs, the shared library that does the thinking any product could use: choosing what to read, planning, calling AI models, checking the work and learning from corrections.
- **Quest** ([defined in Quest AI Runner](../README.md)): The app where a person keeps what they are working toward, with its goals, habits, notes and tasks.
- **A quest** ([defined in Quest AI Runner](../README.md)): One thing a person is working toward in Quest, with everything recorded about it.
- **Representative** ([defined in Quest AI Runner](../README.md)): The AI character that answers for a person or a team in Quest.

## Code view

Each solution as a function call: inputs by position, parameters by name, outputs on the left.

```python
checked_reply = quest_account_truth(account_and_reply, account_state_reads=account_state_reads)
matching_quests, ranked_quests = place_on_a_quest(message, previous_message, person_quests, current_quest, max_quests=max_quests)
```

## Problems and ideals

**Problems**

- **[Contradictory Account State](SPECS.md#prob-account-state-contradicts):** What the AI says about the person's own account (which quests exist, what changed, whether a change ran) is re-derived each turn from whatever slice it read, and a change it made is not read back, so within one session it can report the same state two ways, repeat a change it already made, or propose again what it said was done.
- **[Messages Not Placed On The Quest They Belong To](SPECS.md#prob-message-lands-on-no-quest):** A message, a goal, a note or a task is attached to a quest by whichever surface received it, each with its own way of picking (the first quest by priority, a word match, an embedding search, a model asked about the quests it was shown), so the same sentence lands on different quests in different places, a quest past the model's window is never offered, and a message no quest fits is given one anyway or none is asked about.

## Solutions

### [State an account as it is now](SPECS.md#quest-account-truth) ([`quest-account-truth`](SPECS.md#quest-account-truth))

**Purpose:** Make what the AI says about an account the account as it is now.

**Approach:** Read the account back at reply time, compare the reply's claims with it, and correct the claims that do not match.

**Out of scope:** How a reply is shown (Quest Work Shown); general reply quality, which the hub's Response Quality owns.

- **Problems:**
  - **[Contradictory Account State](SPECS.md#prob-account-state-contradicts):** What the AI says about the person's own account (which quests exist, what changed, whether a change ran) is re-derived each turn from whatever slice it read, and a change it made is not read back, so within one session it can report the same state two ways, repeat a change it already made, or propose again what it said was done.
- **Ideals:**
  - **[Consistent Account State](../../quest_ai_runner/body/SPECS.md#ideal-consistent-account-state):** What the AI says about the person's own account is true of the account when it says it, every time in a session.
- **Uses:** [Change a quest as asked, once](../../quest_ai_runner/world/tools/SPECS.md#quest-change-executor), [Give each request the person's own Quest context](../../quest_ai_runner/body/SPECS.md#quest-context), [Plan and respond to a request](../../quest_ai_runner/intelligence/SPECS.md#plan-and-respond-to-a-request), [Store and find cards](../../quest_ai_runner/body/internal_context/SPECS.md#store-and-find-cards), [Use the best tool of each category](../../quest_ai_runner/world/SPECS.md#use-the-best-tool-of-each-category), [Edit files as asked](../../quest_ai_runner/world/tools/SPECS.md#edit-files-as-asked), [Declare what Quest holds and can do](../../quest_ai_runner/README.md), [Take in Quest requests](../../quest_ai_runner/consciousness/SPECS.md#quest-requests), [Put each request with its fitting representative](../request-and-decision-routing/SPECS.md#quest-representatives), [Delegate work to agent sessions](../../quest_ai_runner/world/tools/SPECS.md#delegate-work-to-agent-sessions), `@esoi/evolve-python-code`
- **Used by:** [Declare what Quest holds](../../quest_ai_runner/README.md)
- **Entry call:** `quest_ai_runner.run("quest-account-truth", '')`
- **Selected implementation:** **[Managed Quest Card Plus Optional Live Reads (Today)](../../quest_ai_runner/body/SPECS.md#quest-account-truthcard_and_reads):** A managed card per quest, rebuilt when the quest syncs, grounds each turn, and the planner issues live reads through the host's retrieval adapter when it wants more.
- **Metric:** **[Measure implementations on real cases](../../quest_ai_runner/body/SPECS.md#metric-for-state-an-account-as-it-is-now):** Per implementation on the same scripted sessions: the share of state claims matching the store at reply time, contradictions per session, repeated or re-proposed changes, and reads per turn; and the share of app-usage questions answered correctly and in-app capability claims that are true; one row per run pinned to the commit and the cases hash. Cannot see: Not built: no case set, arm or command exists yet. It needs a disposable host account and the host's real operations, so it cannot run wholly offline; it sees only changes the script makes, not concurrent ones; a claim extractor decides what counts as a state claim.
  - **Formula:** [(measurement-harness, 0.5), (build-a-world-for-a-request-to-act-on, 0.5)]
  - **Measured by:**
    - **[measurement-harness](../../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)**
    - **[build-a-world-for-a-request-to-act-on](../../quest_ai_runner/self/measuring_methods/SPECS.md#build-a-world-for-a-request-to-act-on)**

#### Top implementations of State an account as it is now

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Managed Quest Card Plus Optional Live Reads (Today) (`card_and_reads`) | 89% (8 of 9 cases) | free | selected |

**How it is scored:** **[Measure implementations on real cases](../../quest_ai_runner/body/SPECS.md#metric-for-state-an-account-as-it-is-now)**. Per implementation on the same scripted sessions: the share of state claims matching the store at reply time, contradictions per session, repeated or re-proposed changes, and reads per turn; and the share of app-usage questions answered correctly and in-app capability claims that are true; one row per run pinned to the commit and the cases hash.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### [Place a request on a quest](SPECS.md#place-on-a-quest) ([`place-on-a-quest`](SPECS.md#place-on-a-quest))

**Purpose:** Say which of the person's quests a message, goal, note or task belongs to, or none, the same way on every surface that picks one.

**Approach:** Rank the person's quests for the text by what each quest holds (its words) and what it means (its embedding), both reading what the quest is for (its vision statement and purpose, one shared text) beside the owner's scope, which stays the binding routing rule, show the model the best candidates first by number, and let the model pick which are about the text, or none; the user's priority orders what is left. The host (the Quest backend) owns the quests and supplies the function; the runner calls it through this port and never guesses a quest by its own heuristics when it is present.

**Application question:** Can one message belong to several of your quests, or only to one?

**Out of scope:** Holding the quests and their intents as the standing view and framing work with them (Quest Intents). A quest the person chose explicitly, such as the Quest chat of one quest: an explicit choice is not classification, so the pin stays. Whether a write may bind to a quest unasked, which is the host's write guard over the placement.

- **Problems:**
  - **[Messages Not Placed On The Quest They Belong To](SPECS.md#prob-message-lands-on-no-quest):** A message, a goal, a note or a task is attached to a quest by whichever surface received it, each with its own way of picking (the first quest by priority, a word match, an embedding search, a model asked about the quests it was shown), so the same sentence lands on different quests in different places, a quest past the model's window is never offered, and a message no quest fits is given one anyway or none is asked about.
- **Ideals:**
  - **[Message Served By Its Quest](../../quest_ai_runner/intelligence/higher_mind/objectives/place_on_a_quest/SPECS.md#ideal-message-served-by-its-quest):** Every message, goal, note and task is served by the quest it is about, or by none when no quest fits.
- **Uses:** `@esoi/evolve-python-code`
- **Used by:** [Declare what Quest holds](../../quest_ai_runner/README.md)
- **Entry call:** `quest_ai_runner.run("place-on-a-quest", ...)`
- **Selected implementation:** **[Words and Meaning Candidates, the Model Picks](../../quest_ai_runner/intelligence/higher_mind/objectives/place_on_a_quest/SPECS.md#place-on-a-questhybrid-candidate-ranker):** Candidates ranked by IDF-weighted word overlap over each quest's whole document (vision statement, purpose, category, scope, state, open outcomes, notes, goals, collection entries) plus an embedding bonus from the quest cards, with evidence snippets saying where each match came from; then the model picks which numbered quests the text is about, or none, shown each quest's vision statement and purpose as their own lines under the owner's binding scope. quest-backend app/business/quests/quest_candidates.py (rank_quests_for_message, lexical_rank, semantic_quest_candidates) leads the candidates of quest_selection.select_and_rank_quests_for_text; measured by evaluation/components/place_on_a_quest/impls/hybrid_candidate_ranker.py (no model) and hybrid_candidate_ranker_model.py.
- **Metric:** **[Measure implementations on real cases](../../quest_ai_runner/intelligence/higher_mind/objectives/place_on_a_quest/SPECS.md#metric-for-place-a-request-on-a-quest):** Per implementation on the same cases: the exact-match rate, the right quest within the first three candidates, model calls, dollars and seconds per case, and the balanced number; one row per run pinned to the commit and the cases hash. Idea ratings of the descriptions (0 to 4 on the five questions of esoi/idea-rating-scale.md): shared-quest-ranker 3,3,3,4,4 (an embedding of the title alone cannot see milestones); hybrid-candidate-ranker 4,4,3,2,4 (costs an index read); library-quest-judge 2,2,3,4,4 (sees only the first quests it is given). The results are in evaluation/components/results.csv and the leaderboard of the cascade. The account-replay stage is the production function on real data: quest-backend scripts/checks/quest_placement_replay.py runs select_and_rank_quests_for_text over one person's hand-created tasks of the last N days (the label is the quest each task sits on), with every database and vector write blocked, and prints per case and in a summary the exact match of the pick, the judge's own exact pick, the label within the first three, the judge's abstentions and the wrong picks that cross a team or an organization; its --arm overlay runs the repository's own placement code in-process on a deployed image before a release (the quest embeddings, and the earlier placed items a case may learn from, computed in memory; for each case only items placed strictly before it count, a temporal split) and --task-ids restricts the cases to a labelled set. Public cases may carry optional examples (earlier placed items); the example-vote arms read them. Its rows and case text are kept in a private folder outside every repository, never in evaluation/components/results.csv. Cannot see: The first stage uses a local embedding model (bge-small) in place of the production embedding service, so its absolute numbers describe the ranking's shape, not production's. The public account is small and invented and the two model arms tie within noise, so the selection is a best guess, not significant; more cases with near-duplicate quests are the next thing to add. The index read the hybrid ranking needs per placement is not in the fixtures' time. The public quests carry no vision statement or purpose, so the fields that say what a quest is for are measured only on real cases and the account replay. The fixtures stand in for the database, so what the real data adds (notes, goals, entries) is only measured on the real source.
  - **Formula:** [(measurement-harness, 0.2), (labelled-answer-check, 0.2), (real-use-replay, 0.2), (resource-metering, 0.2), (when-metrics-are-run, 0.2)]
  - **Measured by:**
    - **[measurement-harness](../../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)**
    - **[labelled-answer-check](../../quest_ai_runner/self/measuring_methods/SPECS.md#labelled-answer-check)**
    - **[real-use-replay](../../quest_ai_runner/self/measuring_methods/SPECS.md#real-use-replay)**
    - **[resource-metering](../../quest_ai_runner/self/measuring_methods/SPECS.md#resource-metering)**
    - **[when-metrics-are-run](../../quest_ai_runner/self/measuring_methods/SPECS.md#when-metrics-are-run)**

#### Top implementations of Place a request on a quest

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | `example_vote_ranker_model` | score 0.94 (50 of 50 cases) | $0.0009 |  |
| 2 | `hybrid_candidate_ranker_model` | score 0.91 (48 of 50 cases) | $0.0006 |  |
| 3 | `shared_quest_ranker_model` | score 0.90 (47 of 50 cases) | $0.0007 |  |

How sure: not yet. The lead of `example_vote_ranker_model` over `hybrid_candidate_ranker_model`, `shared_quest_ranker_model` isn't enough to expect the same on other cases, and more would settle it.

3 more compared; the full list is in the results log.

**How it is scored:** **[Measure implementations on real cases](../../quest_ai_runner/intelligence/higher_mind/objectives/place_on_a_quest/SPECS.md#metric-for-place-a-request-on-a-quest)**. Per implementation on the same cases: the exact-match rate, the right quest within the first three candidates, model calls, dollars and seconds per case, and the balanced number; one row per run pinned to the commit and the cases hash.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

## One level below

This intent is implemented by the sub-intents and solutions below it; each shows whether it goes deeper. A link to SPECS.md goes to a solution with no page of its own: its full specification, with its implementations, is there.

- **[State an account as it is now](SPECS.md#quest-account-truth)**: Make what the AI says about an account the account as it is now.
- **[Place a request on a quest](SPECS.md#place-on-a-quest)**: Say which of the person's quests a message, goal, note or task belongs to, or none, the same way on every surface that picks one.

## Specification files

- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)
- Specifications: [intent.csv](intent.csv), [problems.csv](problems.csv), [ideals.csv](ideals.csv), [solutions.csv](solutions.csv), [implementations.csv](implementations.csv), [metrics.csv](metrics.csv)

*Generated from the CSV files beside this page by `esoi readmes`. Edit the CSV files, not this page.*
