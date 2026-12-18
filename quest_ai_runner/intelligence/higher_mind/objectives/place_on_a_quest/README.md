# Place a request on a quest

**Purpose:** Say which of the person's quests a message, goal, note or task belongs to, or none, the same way on every surface that picks one.

Breadcrumb: [Top](../../../../../esoi/README.md) > [Intelligence](../../../README.md) > [Quest Intents](../README.md) > Place a request on a quest

Part of [Quest Intents](../README.md)

## [Place a request on a quest](README.md) (`place-on-a-quest`)

**Approach:** Rank the person's quests for the text by what each quest holds (its words) and what it means (its embedding), both reading what the quest is for (its vision statement and purpose, one shared text) beside the owner's scope, which stays the binding routing rule, show the model the best candidates first by number, and let the model pick which are about the text, or none; the user's priority orders what is left. The host (the Quest backend) owns the quests and supplies the function; the runner calls it through this port and never guesses a quest by its own heuristics when it is present.

**Application question:** What is your message about, what quest are you working in, and may it belong to more than one quest?

**Out of scope:** Holding the quests and their intents as the standing view and framing work with them (Quest Intents). A quest the person chose explicitly, such as the Quest chat of one quest: an explicit choice is not classification, so the pin stays. Whether a write may bind to a quest unasked, which is the host's write guard over the placement.

- **Problems:**
  - **[Messages Not Placed On The Quest They Belong To](SPECS.md#prob-message-lands-on-no-quest):** A message, a goal, a note or a task is attached to a quest by whichever surface received it, each with its own way of picking (the first quest by priority, a word match, an embedding search, a model asked about the quests it was shown), so the same sentence lands on different quests in different places, a quest past the model's window is never offered, and a message no quest fits is given one anyway or none is asked about.
- **Ideals:**
  - **[Message Served By Its Quest](SPECS.md#ideal-message-served-by-its-quest):** Every message, goal, note and task is served by the quest it is about, or by none when no quest fits.
- **Used by:** [Work from the person's quests](../../../SPECS.md#quest-intents)
- **Entry call:** `quest_ai_runner.run("place-on-a-quest", ...)`
- **Selected implementation:** **[Words and Meaning Candidates, the Model Picks](SPECS.md#place-on-a-questhybrid-candidate-ranker):** Candidates ranked by IDF-weighted word overlap over each quest's whole document (vision statement, purpose, category, scope, state, open outcomes, notes, goals, collection entries) plus an embedding bonus from the quest cards, with evidence snippets saying where each match came from; then the model picks which numbered quests the text is about, or none, shown each quest's vision statement and purpose as their own lines under the owner's binding scope. quest-backend app/business/quests/quest_candidates.py (rank_quests_for_message, lexical_rank, semantic_quest_candidates) leads the candidates of quest_selection.select_and_rank_quests_for_text; measured by evaluation/components/place_on_a_quest/impls/hybrid_candidate_ranker.py (no model) and hybrid_candidate_ranker_model.py.
- **Metric:** **[Measure implementations on real cases](SPECS.md#metric-for-place-a-request-on-a-quest):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.2), (labelled-answer-check, 0.2), (real-use-replay, 0.2), (resource-metering, 0.2), (when-metrics-are-run, 0.2)]
  - **Measured by:**
    - **[measurement-harness](../../../../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[labelled-answer-check](../../../../self/measuring_methods/SPECS.md#labelled-answer-check)**
    - **[real-use-replay](../../../../self/measuring_methods/SPECS.md#real-use-replay)**
    - **[resource-metering](../../../../self/measuring_methods/SPECS.md#resource-metering)**
    - **[when-metrics-are-run](../../../../self/measuring_methods/SPECS.md#when-metrics-are-run)**
- Implemented by: [`evaluation/components/place_on_a_quest/impls/example_vote_ranker.py`](../../../../../evaluation/components/place_on_a_quest/impls/example_vote_ranker.py), [`evaluation/components/place_on_a_quest/impls/scope_verify_ranker_model.py`](../../../../../evaluation/components/place_on_a_quest/impls/scope_verify_ranker_model.py), [`evaluation/components/place_on_a_quest/impls/shared_quest_ranker.py`](../../../../../evaluation/components/place_on_a_quest/impls/shared_quest_ranker.py), [`quest_ai_runner/intelligence/higher_mind/objectives/place_on_a_quest/__init__.py`](__init__.py), [`quest_ai_runner/intelligence/higher_mind/objectives/place_on_a_quest/interface.py`](interface.py), [`quest_ai_runner/intelligence/higher_mind/objectives/place_on_a_quest/quest_placement.py`](quest_placement.py)

### Top implementations of Place a request on a quest

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | `example_vote_ranker_model` | score 0.94 (50 of 50 cases) | $0.0009 |  |
| 2 | `hybrid_candidate_ranker_model` | score 0.91 (48 of 50 cases) | $0.0006 |  |
| 3 | `shared_quest_ranker_model` | score 0.90 (47 of 50 cases) | $0.0007 |  |

The one in use is chosen at the deciding stage of the cascade (see the leaderboard), which can differ from the latest run ranked here.

3 more compared; the full list is in the results log.

**How it is scored:** **[Measure implementations on real cases](SPECS.md#metric-for-place-a-request-on-a-quest)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

## Implementations

| Implementation | Handle | Purpose | Code | Selected | Depends on |
|---|---|---|---|---|---|
| **[Embedding-Led Candidates, the Model Picks](SPECS.md#place-on-a-questshared-quest-ranker)** | `place-on-a-quest:shared-quest-ranker` | The quests' own embeddings (vision statement, purpose, category and scope) order the candidates, then the model picks which numbered quests a text is about, or none, and the user's priority orders what is left. quest-backend app/business/quests/quest_selection.py (rank_quest_batch, select_and_rank_quests_for_text before the candidates came from the hybrid ranking); measured by evaluation/components/place_on_a_quest/impls/shared_quest_ranker.py (embedding order, no model) and shared_quest_ranker_model.py (the shipped prompt answered by a model). | [`shared_quest_ranker.py`](../../../../../evaluation/components/place_on_a_quest/impls/shared_quest_ranker.py) |  | none |
| **[Words and Meaning Candidates, the Model Picks](SPECS.md#place-on-a-questhybrid-candidate-ranker)** | `place-on-a-quest:hybrid-candidate-ranker` | Candidates ranked by IDF-weighted word overlap over each quest's whole document (vision statement, purpose, category, scope, state, open outcomes, notes, goals, collection entries) plus an embedding bonus from the quest cards, with evidence snippets saying where each match came from; then the model picks which numbered quests the text is about, or none, shown each quest's vision statement and purpose as their own lines under the owner's binding scope. quest-backend app/business/quests/quest_candidates.py (rank_quests_for_message, lexical_rank, semantic_quest_candidates) leads the candidates of quest_selection.select_and_rank_quests_for_text; measured by evaluation/components/place_on_a_quest/impls/hybrid_candidate_ranker.py (no model) and hybrid_candidate_ranker_model.py. | [`quest_placement.py`](quest_placement.py) | selected | none |
| **[The Library Judge over the Quests It Is Given](SPECS.md#place-on-a-questlibrary-quest-judge)** | `place-on-a-quest:library-quest-judge` | The runner's own judge for a runner with no host: the model sees the quests it was handed in the order given and returns the one the message is about (or none) through a tool schema, with the home quest as the default on a failed call. quest_ai_runner/intelligence/higher_mind/objectives/quest_judge.py and quest_placement.py. | [`quest_placement.py`](quest_placement.py) |  | none |
| **[Learn from What Is Already Placed, the Model Picks](SPECS.md#place-on-a-questexample-vote-ranker)** | `place-on-a-quest:example-vote-ranker` | The hybrid ranking fused with the similarity-weighted vote of the items the person and their team already put on a quest: AI tasks, goals, goal notes, entries tagged with quests, quest chat turns and measurable outcomes, each a text -> quest example that exists on day one. The most similar are shown to the model after the quests by quest number, a person's correction of a suggestion counts double and an AI-written item half (only where stored), the vote is the answer when the model picks none, and every active quest up to a cap of 40 is shown instead of a window of 25. Items on a team quest are examples for every member who can open it. quest-backend app/business/quests/quest_examples.py, app/services/quest_example_vector_service.py and quest_selection.select_and_rank_quests_for_text; measured offline by evaluation/components/place_on_a_quest/impls/example_vote_ranker.py (no model) and example_vote_ranker_model.py, whose cases may carry optional examples, and on a real account by the quest-backend replay (scripts/checks/quest_placement_replay.py --arm overlay) with a temporal split: only items placed strictly before each case count. Measured on the public cases (model arm) and on one real account's hand-placed AI tasks with labels verified against scopes: the deployed placement, the same code without examples and with examples; the figures are in the results log and the private replay folder. | [`example_vote_ranker.py`](../../../../../evaluation/components/place_on_a_quest/impls/example_vote_ranker.py) |  | none |
| **[A Small Learned Prior over Generic Signals](SPECS.md#place-on-a-questlearned-quest-prior)** | `place-on-a-quest:learned-quest-prior` | A conditional logistic regression over generic per-quest signals the placement already computes (example vote share and best similarity, embedding and hybrid rank, whether the judge picked the quest, home, team quest, priority place), shipped as a small versioned artifact (quest-backend app/data/quest_prior.json, trained by scripts/training/train_quest_prior.py from replay rows; no text, no ids), reordering the candidates and abstaining below a threshold. Opt in with QUEST_PLACEMENT_PRIOR=on. Training rows come from the replay of recorded placements (kept and corrected) and stay in a private folder. Measured on one real account with a time split (train on the earlier cases, test on the later ones) against the same placement without the prior: it matched the judge with examples and did not beat it. A global prior pooled over many users' recorded kept and corrected placements is the way to make it pay: train offline on the pooled rows, evaluate on held-out users and on the public cases, ship the weights as a versioned artifact. | [`example_vote_ranker.py`](../../../../../evaluation/components/place_on_a_quest/impls/example_vote_ranker.py) |  | none |
| **[Check the Pick against the Picked Quest's Own Scope](SPECS.md#place-on-a-questscope-verify)** | `place-on-a-quest:scope-verify` | After the model's pick, one more cheap model call is shown ONLY the message, the picked quest in full (scope, vision, purpose) and up to twelve other quests in the fused order, and asked whether the picked quest's own scope excludes the message: it must quote the excluding words, which are checked against the scope in code, and name which listed quest holds the message; a switch is accepted only to a listed quest, and any failure keeps the pick. It targets sibling quests, where the model picks a quest whose own scope says the work is out of scope (a general feature for a quest only for one platform). quest-backend app/business/quests/quest_verify.py and app/prompts/quest_verify_prompts.py, called by quest_selection.select_and_rank_quests_for_text; the QUEST_VERIFY setting picks when it runs: off (the default), disagree (only when the pick is not the example vote's leader) or always. Measured offline by evaluation/components/place_on_a_quest/impls/scope_verify_ranker_model.py and on one real account's hand-placed AI tasks (labels verified against scopes) by the quest-backend replay (scripts/checks/quest_placement_replay.py --arm overlay --verify MODE), each mode against the pick alone on the same cases. | [`scope_verify_ranker_model.py`](../../../../../evaluation/components/place_on_a_quest/impls/scope_verify_ranker_model.py) |  | none |

## Metrics

- **[Measure implementations on real cases](SPECS.md#metric-for-place-a-request-on-a-quest):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use. (leader `example_vote_ranker_model`, 50 of 50 cases)

## Problems

- **[Messages Not Placed On The Quest They Belong To](SPECS.md#prob-message-lands-on-no-quest):** A message, a goal, a note or a task is attached to a quest by whichever surface received it, each with its own way of picking (the first quest by priority, a word match, an embedding search, a model asked about the quests it was shown), so the same sentence lands on different quests in different places, a quest past the model's window is never offered, and a message no quest fits is given one anyway or none is asked about.

## Ideals

- **[Message Served By Its Quest](SPECS.md#ideal-message-served-by-its-quest):** Every message, goal, note and task is served by the quest it is about, or by none when no quest fits.

## Where to go next

- Up: [quest_ai_runner](../../../../README.md)
- Intent: [Quest Intents](../README.md)
- Repository: [top README](../../../../../README.md)
- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)

*Generated from the CSV files in this folder by `esoi readmes`. Edit the CSV files, not this page.*
