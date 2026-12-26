# place_on_a_quest

Breadcrumb: [Top](../../../../../esoi/README.md) > [Intelligence](../../../README.md) > [Quest Intents](../README.md) > place_on_a_quest

Part of [Quest Intents](../README.md)

## Definitions

- **Hub** ([defined in Quest AI Runner](../../../../../esoi/README.md)): The AI Hub of Hubs, the shared library that does the thinking any product could use: choosing what to read, planning, calling AI models, checking the work and learning from corrections.
- **Quest** ([defined in Quest AI Runner](../../../../../esoi/README.md)): The app where a person keeps what they are working toward, with its goals, habits, notes and tasks.
- **A quest** ([defined in Quest AI Runner](../../../../../esoi/README.md)): One thing a person is working toward in Quest, with everything recorded about it.
- **Representative** ([defined in Quest AI Runner](../../../../../esoi/README.md)): The AI character that answers for a person or a team in Quest.

### Top implementations of Place a request on a quest

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | `example_vote_ranker_model` | score 0.94 (50 of 50 cases) | $0.0009 |  |
| 2 | `hybrid_candidate_ranker_model` | score 0.91 (48 of 50 cases) | $0.0006 |  |
| 3 | `shared_quest_ranker_model` | score 0.90 (47 of 50 cases) | $0.0007 |  |

How sure: not yet. The lead of `example_vote_ranker_model` over `hybrid_candidate_ranker`, `hybrid_candidate_ranker_model`, `shared_quest_ranker`, `shared_quest_ranker_model` could be chance, and more cases would settle it.

The one in use is chosen at the deciding stage of the cascade (see the leaderboard), which can differ from the latest run ranked here.

3 more compared; the full list is in the results log.

**How it is scored:** **[Measure implementations on real cases](SPECS.md#metric-for-place-a-request-on-a-quest)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

## Implementations

| Implementation | Handle | Purpose | Code | Selected | Depends on |
|---|---|---|---|---|---|
| **[Embedding-Led Candidates, the Model Picks](SPECS.md#place-on-a-questshared-quest-ranker)** | `place-on-a-quest:shared-quest-ranker` | The quests' own embeddings (vision statement, purpose, category and scope) order the candidates, then the model picks which numbered quests a text is about, or none, and the user's priority orders what is left. quest-backend app/business/quests/quest_selection.py (rank_quest_batch, select_and_rank_quests_for_text before the candidates came from the hybrid ranking); measured by evaluation/components/place_on_a_quest/impls/shared_quest_ranker.py (embedding order, no model) and shared_quest_ranker_model.py (the shipped prompt answered by a model). | [`shared_quest_ranker.py`](../../../../../evaluation/components/place_on_a_quest/impls/shared_quest_ranker.py) |  | `@esoi/evolve-python-code` |
| **[Words and Meaning Candidates, the Model Picks](SPECS.md#place-on-a-questhybrid-candidate-ranker)** | `place-on-a-quest:hybrid-candidate-ranker` | Candidates ranked by IDF-weighted word overlap over each quest's whole document (vision statement, purpose, category, scope, state, open outcomes, notes, goals, collection entries) plus an embedding bonus from the quest cards, with evidence snippets saying where each match came from; then the model picks which numbered quests the text is about, or none, shown each quest's vision statement and purpose as their own lines under the owner's binding scope. quest-backend app/business/quests/quest_candidates.py (rank_quests_for_message, lexical_rank, semantic_quest_candidates) leads the candidates of quest_selection.select_and_rank_quests_for_text; measured by evaluation/components/place_on_a_quest/impls/hybrid_candidate_ranker.py (no model) and hybrid_candidate_ranker_model.py. | [`quest_placement.py`](quest_placement.py) | selected | `@esoi/evolve-python-code` |
| **[The Library Judge over the Quests It Is Given](SPECS.md#place-on-a-questlibrary-quest-judge)** | `place-on-a-quest:library-quest-judge` | The runner's own judge for a runner with no host: the model sees the quests it was handed in the order given and returns the one the message is about (or none) through a tool schema, with the home quest as the default on a failed call. quest_ai_runner/intelligence/higher_mind/objectives/quest_judge.py and quest_placement.py. | [`quest_placement.py`](quest_placement.py) |  | `@esoi/evolve-python-code` |
| **[Learn from What Is Already Placed, the Model Picks](SPECS.md#place-on-a-questexample-vote-ranker)** | `place-on-a-quest:example-vote-ranker` | The hybrid ranking fused with the similarity-weighted vote of the items the person and their team already put on a quest: AI tasks, goals, goal notes, entries tagged with quests, quest chat turns and measurable outcomes, each a text -> quest example that exists on day one. The most similar are shown to the model after the quests by quest number, a person's correction of a suggestion counts double and an AI-written item half (only where stored), the vote is the answer when the model picks none, and every active quest up to a cap of 40 is shown instead of a window of 25. Items on a team quest are examples for every member who can open it. quest-backend app/business/quests/quest_examples.py, app/services/quest_example_vector_service.py and quest_selection.select_and_rank_quests_for_text; measured offline by evaluation/components/place_on_a_quest/impls/example_vote_ranker.py (no model) and example_vote_ranker_model.py, whose cases may carry optional examples, and on a real account by the quest-backend replay (scripts/checks/quest_placement_replay.py --arm overlay) with a temporal split: only items placed strictly before each case count. Measured on the public cases (model arm) and on one real account's hand-placed AI tasks with labels verified against scopes: the deployed placement, the same code without examples and with examples; the figures are in the results log and the private replay folder. | [`example_vote_ranker.py`](../../../../../evaluation/components/place_on_a_quest/impls/example_vote_ranker.py) |  | `@esoi/evolve-python-code` |
| **[A Small Learned Prior over Generic Signals](SPECS.md#place-on-a-questlearned-quest-prior)** | `place-on-a-quest:learned-quest-prior` | A conditional logistic regression over generic per-quest signals the placement already computes (example vote share and best similarity, embedding and hybrid rank, whether the judge picked the quest, home, team quest, priority place), shipped as a small versioned artifact (quest-backend app/data/quest_prior.json, trained by scripts/training/train_quest_prior.py from replay rows; no text, no ids), reordering the candidates and abstaining below a threshold. Opt in with QUEST_PLACEMENT_PRIOR=on. Training rows come from the replay of recorded placements (kept and corrected) and stay in a private folder. Measured on one real account with a time split (train on the earlier cases, test on the later ones) against the same placement without the prior: it matched the judge with examples and did not beat it. A global prior pooled over many users' recorded kept and corrected placements is the way to make it pay: train offline on the pooled rows, evaluate on held-out users and on the public cases, ship the weights as a versioned artifact. | [`example_vote_ranker.py`](../../../../../evaluation/components/place_on_a_quest/impls/example_vote_ranker.py) |  | `@esoi/evolve-python-code` |
| **[Check the Pick against the Picked Quest's Own Scope](SPECS.md#place-on-a-questscope-verify)** | `place-on-a-quest:scope-verify` | After the model's pick, one more cheap model call is shown ONLY the message, the picked quest in full (scope, vision, purpose) and up to twelve other quests in the fused order, and asked whether the picked quest's own scope excludes the message: it must quote the excluding words, which are checked against the scope in code, and name which listed quest holds the message; a switch is accepted only to a listed quest, and any failure keeps the pick. It targets sibling quests, where the model picks a quest whose own scope says the work is out of scope (a general feature for a quest only for one platform). quest-backend app/business/quests/quest_verify.py and app/prompts/quest_verify_prompts.py, called by quest_selection.select_and_rank_quests_for_text; the QUEST_VERIFY setting picks when it runs: off (the default), disagree (only when the pick is not the example vote's leader) or always. Measured offline by evaluation/components/place_on_a_quest/impls/scope_verify_ranker_model.py and on one real account's hand-placed AI tasks (labels verified against scopes) by the quest-backend replay (scripts/checks/quest_placement_replay.py --arm overlay --verify MODE), each mode against the pick alone on the same cases. | [`scope_verify_ranker_model.py`](../../../../../evaluation/components/place_on_a_quest/impls/scope_verify_ranker_model.py) |  | `@esoi/evolve-python-code` |

## Metrics

- **[Measure implementations on real cases](SPECS.md#metric-for-place-a-request-on-a-quest):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use. (leader `example_vote_ranker_model`, 50 of 50 cases)

## Ideals

- **[Message Served By Its Quest](SPECS.md#ideal-message-served-by-its-quest):** Every message, goal, note and task is served by the quest it is about, or by none when no quest fits.

## Where to go next

- Up: [quest_ai_runner](../../../../README.md)
- Intent: [Quest Intents](../README.md)
- Repository: [top README](../../../../../README.md)
- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)

*Generated from the CSV files in this folder by `esoi readmes`. Edit the CSV files, not this page.*
