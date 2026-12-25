# Specifications of place_on_a_quest

*Generated from the CSV files in this folder by `esoi check --write-docs` (or `esoi specs pages`). You may edit the fields below, here on GitHub or in an editor: write each field as `**Name**: text`, a list as bullets, a new specification as a `### new` heading with its fields under the kind it belongs to. A field written by a person carries `[human]` inside its bold name (generated; leave it as it is). Then run `esoi specs apply`, which writes your changes into the CSV files; `esoi check` reports a page with changes not yet applied. Lines that start with `>` are generated and are not read back.*

**Go to**: [Overview of this folder](README.md) · Part of intent: [Quest Intents](../SPECS.md#objectives)

## Ideals

### ideal-message-served-by-its-quest

<!-- esoi-base: name=69fe5451 principle=5e1d1c4d state_description=49320086 hints_of_measurement=174817e3 problem_ids=1c6fe568 solution_ids=b03ffba5 parent_ideal_ids=ac4a9e9e -->

**Name:** Message Served By Its Quest

**Principle:** Every message, goal, note and task is served by the quest it is about, or by none when no quest fits.

**State description:** A vague cue such as 'lets get the apple store release moving' reaches the quest whose milestones hold it, a sentence that shares words with a different quest still reaches the right one, a message that names two quests reaches both, a follow-up that names nothing stays on its quest, and 'what is the weather' reaches none, the same way on every surface and for someone with a hundred quests as for someone with ten.

**Hints of measurement:** Labelled placements over an invented account of many quests: the share placed on exactly the labelled quests, none included, balanced with cost and time, and the same on real labelled messages where a machine holds them.

**Problem ids:**
- [prob-message-lands-on-no-quest](../../../../../esoi/quest-holdings-declaration/SPECS.md#prob-message-lands-on-no-quest) (Messages Not Placed On The Quest They Belong To)

**Solution ids:**
- [place-on-a-quest](../../../../../esoi/quest-holdings-declaration/SPECS.md#place-on-a-quest) (Place a request on a quest)
- [quest-intelligence](../../../../SPECS.md#quest-intelligence) (Answer for what the person is working toward)

**Parent ideal ids:**
- [ideal-purposeful-work](../../../SPECS.md#ideal-purposeful-work) (Purposeful Work)

## Implementations

### place-on-a-quest:shared-quest-ranker

<!-- esoi-base: name=611667f6 description=ce8065e8 advantages=89036506 disadvantages=5a1031ca artifacts=cfa9f7c4 solution_id=158af92e uses_solution_ids=61eb08a5 -->

**Name:** Embedding-Led Candidates, the Model Picks

**Description:** The quests' own embeddings (vision statement, purpose, category and scope) order the candidates, then the model picks which numbered quests a text is about, or none, and the user's priority orders what is left. quest-backend app/business/quests/quest_selection.py (rank_quest_batch, select_and_rank_quests_for_text before the candidates came from the hybrid ranking); measured by evaluation/components/place_on_a_quest/impls/shared_quest_ranker.py (embedding order, no model) and shared_quest_ranker_model.py (the shipped prompt answered by a model).

**Advantages:** One short prompt and a few output tokens; the model, not a score threshold, says none.

**Disadvantages:** An embedding of the vision statement, purpose, category and scope alone does not see the milestones, state or notes, so a cue that only a milestone phrase resolves is ranked low and falls outside the model's window of 25 quests when an account is large (right quest within the first three: 0.76 on 40 quests, against 0.94 for the hybrid ranking); with no model its pick is always the closest quest, so the first stage can never answer none.

**Artifacts:**
- [evaluation/components/place_on_a_quest/impls/shared_quest_ranker.py](../../../../../evaluation/components/place_on_a_quest/impls/shared_quest_ranker.py)

**Solution id:** [place-on-a-quest](../../../../../esoi/quest-holdings-declaration/SPECS.md#place-on-a-quest) (Place a request on a quest)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.

### place-on-a-quest:hybrid-candidate-ranker

<!-- esoi-base: name=d4302c84 description=d9e63013 advantages=0211ce76 disadvantages=f85666c3 artifacts=610cf093 solution_id=158af92e uses_solution_ids=61eb08a5 -->

**Name:** Words and Meaning Candidates, the Model Picks

**Description:** Candidates ranked by IDF-weighted word overlap over each quest's whole document (vision statement, purpose, category, scope, state, open outcomes, notes, goals, collection entries) plus an embedding bonus from the quest cards, with evidence snippets saying where each match came from; then the model picks which numbered quests the text is about, or none, shown each quest's vision statement and purpose as their own lines under the owner's binding scope. quest-backend app/business/quests/quest_candidates.py (rank_quests_for_message, lexical_rank, semantic_quest_candidates) leads the candidates of quest_selection.select_and_rank_quests_for_text; measured by evaluation/components/place_on_a_quest/impls/hybrid_candidate_ranker.py (no model) and hybrid_candidate_ranker_model.py.

**Advantages:** Sees the words of a quest's milestones and state, so a vague cue reaches the quest that holds it; shows its evidence; the words catch a named quest that embeddings blur.

**Disadvantages:** Reads about six database collections to build the index (cached for a minute per person); without the model its pick is a score floor and a margin, which gives an answer to a message no quest fits when the words happen to overlap.

**Artifacts:**
- [quest_ai_runner/intelligence/higher_mind/objectives/place_on_a_quest/quest_placement.py](quest_placement.py)

**Solution id:** [place-on-a-quest](../../../../../esoi/quest-holdings-declaration/SPECS.md#place-on-a-quest) (Place a request on a quest)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.

### place-on-a-quest:library-quest-judge

<!-- esoi-base: name=dabfd60c description=1eeb9456 advantages=431f1d82 disadvantages=7f630ac4 artifacts=610cf093 solution_id=158af92e uses_solution_ids=61eb08a5 -->

**Name:** The Library Judge over the Quests It Is Given

**Description:** The runner's own judge for a runner with no host: the model sees the quests it was handed in the order given and returns the one the message is about (or none) through a tool schema, with the home quest as the default on a failed call. quest_ai_runner/intelligence/higher_mind/objectives/quest_judge.py and quest_placement.py.

**Advantages:** Needs no database, embedding or host: the terminal on a folder of quests places a message with it.

**Disadvantages:** No candidate generation, so it sees only the first 25 quests in the order given; the weakest recorded accuracy and the slowest per case.

**Artifacts:**
- [quest_ai_runner/intelligence/higher_mind/objectives/place_on_a_quest/quest_placement.py](quest_placement.py)

**Solution id:** [place-on-a-quest](../../../../../esoi/quest-holdings-declaration/SPECS.md#place-on-a-quest) (Place a request on a quest)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.

### place-on-a-quest:example-vote-ranker

<!-- esoi-base: name=c239d77f description=b4d0c9e5 advantages=a9f91ab3 disadvantages=de10350e artifacts=bb6476b2 solution_id=158af92e uses_solution_ids=61eb08a5 -->

**Name:** Learn from What Is Already Placed, the Model Picks

**Description:** The hybrid ranking fused with the similarity-weighted vote of the items the person and their team already put on a quest: AI tasks, goals, goal notes, entries tagged with quests, quest chat turns and measurable outcomes, each a text -> quest example that exists on day one. The most similar are shown to the model after the quests by quest number, a person's correction of a suggestion counts double and an AI-written item half (only where stored), the vote is the answer when the model picks none, and every active quest up to a cap of 40 is shown instead of a window of 25. Items on a team quest are examples for every member who can open it. quest-backend app/business/quests/quest_examples.py, app/services/quest_example_vector_service.py and quest_selection.select_and_rank_quests_for_text; measured offline by evaluation/components/place_on_a_quest/impls/example_vote_ranker.py (no model) and example_vote_ranker_model.py, whose cases may carry optional examples, and on a real account by the quest-backend replay (scripts/checks/quest_placement_replay.py --arm overlay) with a temporal split: only items placed strictly before each case count. Measured on the public cases (model arm) and on one real account's hand-placed AI tasks with labels verified against scopes: the deployed placement, the same code without examples and with examples; the figures are in the results log and the private replay folder.

**Advantages:** A new user is not cold: the examples are the goals, notes and outcomes already on their quests, and a team member inherits the team's history; it corrects siblings whose scopes are close, learns the person's own conventions, and needs no stronger model.

**Disadvantages:** Needs a vector store of placed items (an embedding per item, filled by the daily sync and on task create or move); examples can repeat an earlier wrong placement, so the owner's scope is stated to outrank them; showing ten examples instead of four lowered accuracy, so the prompt shows few.

**Artifacts:**
- [evaluation/components/place_on_a_quest/impls/example_vote_ranker.py](../../../../../evaluation/components/place_on_a_quest/impls/example_vote_ranker.py)

**Solution id:** [place-on-a-quest](../../../../../esoi/quest-holdings-declaration/SPECS.md#place-on-a-quest) (Place a request on a quest)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.

### place-on-a-quest:learned-quest-prior

<!-- esoi-base: name=5b90065a description=0e3b281b advantages=a3f304c4 disadvantages=c1df3d15 artifacts=bb6476b2 solution_id=158af92e uses_solution_ids=61eb08a5 -->

**Name:** A Small Learned Prior over Generic Signals

**Description:** A conditional logistic regression over generic per-quest signals the placement already computes (example vote share and best similarity, embedding and hybrid rank, whether the judge picked the quest, home, team quest, priority place), shipped as a small versioned artifact (quest-backend app/data/quest_prior.json, trained by scripts/training/train_quest_prior.py from replay rows; no text, no ids), reordering the candidates and abstaining below a threshold. Opt in with QUEST_PLACEMENT_PRIOR=on. Training rows come from the replay of recorded placements (kept and corrected) and stay in a private folder. Measured on one real account with a time split (train on the earlier cases, test on the later ones) against the same placement without the prior: it matched the judge with examples and did not beat it. A global prior pooled over many users' recorded kept and corrected placements is the way to make it pay: train offline on the pooled rows, evaluate on held-out users and on the public cases, ship the weights as a versioned artifact.

**Advantages:** Cheap (no model call), explicit and inspectable weights, calibrates when to abstain, and can be retrained as placements are recorded.

**Disadvantages:** Trained so far on one account's habits, where the judge and the example vote already carry the signal, so it adds nothing yet; it needs the recorded suggested-versus-final placements of many users to learn what is common.

**Artifacts:**
- [evaluation/components/place_on_a_quest/impls/example_vote_ranker.py](../../../../../evaluation/components/place_on_a_quest/impls/example_vote_ranker.py)

**Solution id:** [place-on-a-quest](../../../../../esoi/quest-holdings-declaration/SPECS.md#place-on-a-quest) (Place a request on a quest)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.

### place-on-a-quest:scope-verify

<!-- esoi-base: name=a5875b67 description=b0cd78fa advantages=d8a35f56 disadvantages=a8228ebe artifacts=d560eda8 solution_id=158af92e uses_solution_ids=61eb08a5 -->

**Name:** Check the Pick against the Picked Quest's Own Scope

**Description:** After the model's pick, one more cheap model call is shown ONLY the message, the picked quest in full (scope, vision, purpose) and up to twelve other quests in the fused order, and asked whether the picked quest's own scope excludes the message: it must quote the excluding words, which are checked against the scope in code, and name which listed quest holds the message; a switch is accepted only to a listed quest, and any failure keeps the pick. It targets sibling quests, where the model picks a quest whose own scope says the work is out of scope (a general feature for a quest only for one platform). quest-backend app/business/quests/quest_verify.py and app/prompts/quest_verify_prompts.py, called by quest_selection.select_and_rank_quests_for_text; the QUEST_VERIFY setting picks when it runs: off (the default), disagree (only when the pick is not the example vote's leader) or always. Measured offline by evaluation/components/place_on_a_quest/impls/scope_verify_ranker_model.py and on one real account's hand-placed AI tasks (labels verified against scopes) by the quest-backend replay (scripts/checks/quest_placement_replay.py --arm overlay --verify MODE), each mode against the pick alone on the same cases.

**Advantages:** Cheap when run only on disagreement; it never moves a pick unless the picked quest's written scope excludes the message and another listed quest is named; no per-quest or text rule. Cost: one more call only on the cases where the pick differs from the example vote's leader (about one case in four on the real account); one more on every case in always.

**Disadvantages:** Did not beat the pick alone on one real account's hand-placed AI tasks: a few sibling-quest picks were fixed and about as many correct picks were moved away, within the run to run spread, so a gain is not shown and the accuracy target set for it was not reached (figures: CHANGELOG and the private replay folder). The first wordings of the check moved correct picks to topical neighbours; the required quote and the limit on the quests offered cured most of that. A fast tier model flags catch-all quests as excluded, cannot always find the quest an exclusion line points to by its alias, and ignored a message that names its own destination quest. Selection stays with the pick alone.

**Artifacts:**
- [evaluation/components/place_on_a_quest/impls/scope_verify_ranker_model.py](../../../../../evaluation/components/place_on_a_quest/impls/scope_verify_ranker_model.py)

**Solution id:** [place-on-a-quest](../../../../../esoi/quest-holdings-declaration/SPECS.md#place-on-a-quest) (Place a request on a quest)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.

## Metrics

### Metric for Place a request on a quest

<!-- esoi-base: purpose=1b57877b cascading_conditionals=7b13e743 formula=2a8eb4d9 cascading_conditionals_when=279267fc solution_ids=158af92e measuring_solution_ids=f32dd09d ideal_ids=010bccfe command=5ea48e1c parent_metric_ids=580ab68f -->

**Metric id:** metric-place-on-a-quest · **Measures:** [place-on-a-quest](../../../../../esoi/quest-holdings-declaration/SPECS.md#place-on-a-quest)

**Formula:** [(measurement-harness, 0.2), (labelled-answer-check, 0.2), (real-use-replay, 0.2), (resource-metering, 0.2), (when-metrics-are-run, 0.2)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](../../../../self/measuring_methods/SPECS.md#measurement-harness))
> - **labelled-answer-check** ([labelled-answer-check](../../../../self/measuring_methods/SPECS.md#labelled-answer-check))
> - **real-use-replay** ([real-use-replay](../../../../self/measuring_methods/SPECS.md#real-use-replay))
> - **resource-metering** ([resource-metering](../../../../self/measuring_methods/SPECS.md#resource-metering))
> - **when-metrics-are-run** ([when-metrics-are-run](../../../../self/measuring_methods/SPECS.md#when-metrics-are-run))

**Purpose:** Per implementation on the same cases: the exact-match rate, the right quest within the first three candidates, model calls, dollars and seconds per case, and the balanced number; one row per run pinned to the commit and the cases hash. Idea ratings of the descriptions (0 to 4 on the five questions of esoi/idea-rating-scale.md): shared-quest-ranker 3,3,3,4,4 (an embedding of the title alone cannot see milestones); hybrid-candidate-ranker 4,4,3,2,4 (costs an index read); library-quest-judge 2,2,3,4,4 (sees only the first quests it is given). The results are in evaluation/components/results.csv and the leaderboard of the cascade. The account-replay stage is the production function on real data: quest-backend scripts/checks/quest_placement_replay.py runs select_and_rank_quests_for_text over one person's hand-created tasks of the last N days (the label is the quest each task sits on), with every database and vector write blocked, and prints per case and in a summary the exact match of the pick, the judge's own exact pick, the label within the first three, the judge's abstentions and the wrong picks that cross a team or an organization; its --arm overlay runs the repository's own placement code in-process on a deployed image before a release (the quest embeddings, and the earlier placed items a case may learn from, computed in memory; for each case only items placed strictly before it count, a temporal split) and --task-ids restricts the cases to a labelled set. Public cases may carry optional examples (earlier placed items); the example-vote arms read them. Its rows and case text are kept in a private folder outside every repository, never in evaluation/components/results.csv. Cannot see: The first stage uses a local embedding model (bge-small) in place of the production embedding service, so its absolute numbers describe the ranking's shape, not production's. The public account is small and invented and the two model arms tie within noise, so the selection is a best guess, not significant; more cases with near-duplicate quests are the next thing to add. The index read the hybrid ranking needs per placement is not in the fixtures' time. The public quests carry no vision statement or purpose, so the fields that say what a quest is for are measured only on real cases and the account replay. The fixtures stand in for the database, so what the real data adds (notes, goals, entries) is only measured on the real source.

**Cascading conditionals:**
- idea [kind=idea | scale=default | tier=1]
  - **When:** a new alternative is described: rate its description on the five questions of the scale before it is built
- free [sample=full | real=no | gate=competitive | tier=2]
  - **When:** the hybrid_candidate_ranker and shared_quest_ranker first-stage arms of place_on_a_quest run the whole case set with no model call, proving the cases and the scorer before any model is paid for
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When:** a single real case runs end to end through a model arm on the Claude Code subscription and is hand-read
- three [sample=sample:3 | real=yes | gate=all-pass | tier=4]
  - **When:** three cases of different sources run through the model arms on the Claude Code subscription and are hand-read
- ten [sample=sample:10 | real=yes | gate=competitive | tier=5]
  - **When:** the model arms agree with the labels on ten cases, always with --max-calls
- whole [sample=full | real=yes | gate=competitive | max-age-days=90 | tier=6]
  - **When:** a person approved the spend under the metric run policy; the subscription route costs no API dollars
- account-replay [sample=full | real=yes | max-age-days=30 | tier=7]
  - **When:** a change to the placement's inputs or prompt is about to ship: the production function itself (quest-backend select_and_rank_quests_for_text) replays one consenting person's own hand-created tasks on the server, read-only, the deployed arm against the candidate arm patched in-process, and its rows stay in a private folder outside every repository

**Solution ids:**
- [place-on-a-quest](../../../../../esoi/quest-holdings-declaration/SPECS.md#place-on-a-quest) (Place a request on a quest)

**Measuring solution ids:**
- [measurement-harness](../../../../self/measuring_methods/SPECS.md#measurement-harness)
- [labelled-answer-check](../../../../self/measuring_methods/SPECS.md#labelled-answer-check)
- [real-use-replay](../../../../self/measuring_methods/SPECS.md#real-use-replay)
- [resource-metering](../../../../self/measuring_methods/SPECS.md#resource-metering)
- [when-metrics-are-run](../../../../self/measuring_methods/SPECS.md#when-metrics-are-run)

**Ideal ids:**
- [ideal-message-served-by-its-quest](#ideal-message-served-by-its-quest) (Message Served By Its Quest)

**Command:** esoi run place_on_a_quest --impl hybrid_candidate_ranker_model

**Parent metric ids:**
- [metric-hold-the-long-view](../../../SPECS.md#metric-for-work-from-the-persons-quests)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Expiration, Parameters.
