# Mind

**Vision statement:** Each request is thought through step by step from everything its work has established so far.

Breadcrumb: [Top](../../../esoi/README.md) > [Intelligence](../README.md) > Mind

This sub-intent is an implementation of the solution `plan-and-respond-to-a-request` of its parent intent [`intelligence`](../README.md).

**Opportunities:** The loop's prompt can be rebuilt for each step from a template, cached head and context layers, the newest observations in full and older ones in one line, so a step's input stays small while the final answer still sees everything. That opens questions the parent solution does not ask: how much of the earlier steps a planner must see to keep continuity (from the second step the selected arm replaces the transcript with a short note that refers to step one, and its continuity is unmeasured), how a person is kept informed while a turn works (a first line, interim replies, the trail of what was done) without paying a model call for every line, and how a request that worked before skips the loop by replaying its known steps.

**Description:** Each step is a fresh planner call built from the template, the cached head and context layers, the newest observations in full and older ones in one line; from the second step the transcript and the context block are replaced by a short note that refers to step one.

**Advantages:** Built and selected; the smallest planner input per step; the final answer still sees everything.

**Disadvantages:** From the second step the planner sees neither the transcript nor the context block, and is told it saw them; continuity across steps is unmeasured.

**Artifacts:** [quest_ai_runner/intelligence/mind/area_mind.py](area_mind.py)

## How the solutions fit together

Mind works one request in steps, each building on what the earlier ones established. Context Intake takes in what was prepared for the request and what workers brought back, as one view. Planner decides where the request goes, whether to answer it, use a tool or hand it to deep work. Replay Known Operations repeats a request that worked before without planning it again. Quest Work Shown tells the person what the assistant is doing. Reply In Steps sends an interim message when an attempt has not met the goal. Show Progress chooses what the person sees of a run by how they follow it.

## Code view

Each solution as a function call: inputs by position, parameters by name, outputs on the left.

```python
merge_context_into_one_view()
plan_a_request_into_pieces()
shown_work = quest_work_shown(turn_events, person_mode=person_mode, first_beat_length=first_beat_length)
run_result = replay_known_operations(user_request, tool_registry, recipe_store=recipe_store, min_match_score=min_match_score, scope_tags=scope_tags, planner_model_tier=planner_model_tier)
send_decision, interim_payload = reply_in_steps(attempt_state, max_interims_per_turn=max_interims_per_turn, min_seconds_between_interims=min_seconds_between_interims)
no_return = show_progress(progress_event, current_mode, mode=mode, host_supplied=host_supplied)
route_a_request()
resolve_a_reference()
answers = go_on_with_a_stopped_task(task, store)
```

## Problems and ideals

**Problems**

- **[Unreadable Work](SPECS.md#prob-progress-unreadable):** A person cannot see what their AI is doing for them: whether background work is moving, or what an answer rests on.
- **[General Question Answered As A Records Question](SPECS.md#prob-general-question-answered-as-records-question):** A person asks a general question (how to practice, learn or improve something) inside a quest, and the answer is a decline ("your records do not cover this") or a thin line, or reads the question in an everyday sense instead of the quest's own subject.

**Ideals**

- **[Legible Work](SPECS.md#ideal-legible-progress):** A person can see what their AI is doing for them and what an answer rests on, as much as they need and no more, for the mode they are in.
- **[Answers In The Quest's Own Sense](SPECS.md#ideal-answers-in-the-sense-of-the-quest):** A general question asked inside a quest is answered in full, from general knowledge, about the quest's own subject, and the answer states its basis once and briefly.

## Solutions

### [Merge context into one view](SPECS.md#merge-context-into-one-view) ([`merge-context-into-one-view`](SPECS.md#merge-context-into-one-view))

- **Used by:** [Plan and respond to a request](../SPECS.md#plan-and-respond-to-a-request)
- **Entry call:** `quest_ai_runner.run("merge-context-into-one-view", 'What should I work on first this week?')`
- **Selected implementation:** **[The Planner Prompt Written by the Real Loop](SPECS.md#merge-context-into-one-viewplanner_prompt):** The real planner builds the prompt for a message over a model that only records what it is asked, so the prompt is what the loop would send, with no model call.
- **Metric:** **[Measure implementations on real cases](SPECS.md#metric-for-merge-context-into-one-view-assemble-a-prompt):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]
  - **Measured by:**
    - **[measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)**
- **Metric:** **[Measure implementations on real cases](SPECS.md#metric-for-merge-context-into-one-view-dashboard-suggestion-answers):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.25), (scripted-check, 0.25), (build-a-world-for-a-request-to-act-on, 0.25), (second-reading, 0.25)]
  - **Measured by:**
    - **[measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)**
    - **[build-a-world-for-a-request-to-act-on](../../self/measuring_methods/SPECS.md#build-a-world-for-a-request-to-act-on)**
    - **[second-reading](../../self/measuring_methods/SPECS.md#second-reading)**

#### Top implementations of Merge context into one view

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Planner Prompt with Only the Rules That Apply to the Turn (`situational`) | 97% (28 of 29 cases) | free |  |
| 2 | Live Assembly-Point Driver (`live`) | 72% (21 of 29 cases) | free |  |

The one in use is chosen at the deciding stage of the cascade (see the leaderboard), which can differ from the latest run ranked here.

**How it is scored:** **[Measure implementations on real cases](SPECS.md#metric-for-merge-context-into-one-view-assemble-a-prompt)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### [Plan a request into pieces](SPECS.md#plan-a-request-into-pieces) ([`plan-a-request-into-pieces`](SPECS.md#plan-a-request-into-pieces))

- **Problems:**
  - **[General Question Answered As A Records Question](SPECS.md#prob-general-question-answered-as-records-question):** A person asks a general question (how to practice, learn or improve something) inside a quest, and the answer is a decline ("your records do not cover this") or a thin line, or reads the question in an everyday sense instead of the quest's own subject.
- **Ideals:**
  - **[Answers In The Quest's Own Sense](SPECS.md#ideal-answers-in-the-sense-of-the-quest):** A general question asked inside a quest is answered in full, from general knowledge, about the quest's own subject, and the answer states its basis once and briefly.
- **Uses:** [Call a vendor's model](../../world/model_plumbing/SPECS.md#call-a-vendors-model)
- **Used by:** [Prepare information for the Mind](../SPECS.md#prepare-information-for-the-mind), [Take in requests from anywhere](../../consciousness/request_intake/SPECS.md#take-in-the-world), [Plan and respond to a request](../SPECS.md#plan-and-respond-to-a-request), [Use the best tool of each category](../../world/SPECS.md#use-the-best-tool-of-each-category)
- **Entry call:** `quest_ai_runner.run("plan-a-request-into-pieces", 'Save a note that the launch moves to Friday.')`
- **Selected implementation:** **[The Loop Planner Decides the Route](planner/SPECS.md#plan-a-request-into-piecesplanner_route):** The loop makes one planning call over the model and its decision is the route, returned as data; no tool runs and no worker starts.
- **Metric:** **[Measure implementations on real cases](../../consciousness/request_intake/SPECS.md#metric-for-plan-a-request-into-pieces-route-a-message):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.3333), (when-metrics-are-run, 0.3333), (labelled-answer-check, 0.3333)]
  - **Measured by:**
    - **[measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[when-metrics-are-run](../../self/measuring_methods/SPECS.md#when-metrics-are-run)**
    - **[labelled-answer-check](../../self/measuring_methods/SPECS.md#labelled-answer-check)**
- **Metric:** **[Measure implementations on real cases](SPECS.md#metric-for-plan-a-request-into-pieces-core-ml-tasks):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.3333), (labelled-answer-check, 0.3333), (resource-metering, 0.3333)]
  - **Measured by:**
    - **[measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[labelled-answer-check](../../self/measuring_methods/SPECS.md#labelled-answer-check)**
    - **[resource-metering](../../self/measuring_methods/SPECS.md#resource-metering)**

#### Top implementations of Plan a request into pieces

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | `single_prompt` | 96% (52 of 54 cases) | $0.0011 |  |
| 2 | Full Planner Decision (`qar_planner`) | 91% (49 of 54 cases) | $0.0051 |  |
| 3 | `pre_route_then_planner` | 89% (48 of 54 cases) | $0.0015 |  |

The one in use is chosen at the deciding stage of the cascade (see the leaderboard), which can differ from the latest run ranked here.

1 more compared; the full list is in the results log.

**How it is scored:** **[Measure implementations on real cases](../../consciousness/request_intake/SPECS.md#metric-for-plan-a-request-into-pieces-route-a-message)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### [Show Quest work and what an answer rests on](SPECS.md#quest-work-shown) ([`quest-work-shown`](SPECS.md#quest-work-shown))

**Purpose:** Let a person see what their AI is doing for them and what an answer rests on.

**Approach:** Show events by the mode the person is in, from the structure of the turn, and keep private titles out of shared team threads.

**Application question:** How much of your assistant's work do you want to see, and how soon should the first sign of progress appear?

**Out of scope:** Deciding what to do (Mind); checking what a reply claims about the account (Quest Account Truth).

- **Problems:**
  - **[Unreadable Work](SPECS.md#prob-progress-unreadable):** A person cannot see what their AI is doing for them: whether background work is moving, or what an answer rests on.
- **Ideals:**
  - **[Legible Work](SPECS.md#ideal-legible-progress):** A person can see what their AI is doing for them and what an answer rests on, as much as they need and no more, for the mode they are in.
- **Used by:** [Hold the assistant to what a Quest user meets in a day](../../README.md), [Plan and respond to a request](../SPECS.md#plan-and-respond-to-a-request)
- **Entry call:** `quest_ai_runner.run("quest-work-shown")`
- **Selected implementation:** **[The Trail (Live Line, One Summary Line, Expandable Groups)](response_writer/SPECS.md#quest-work-showntrail):** A live line (the newest active kind) while working, one summary line after (records first, then sites, then papers, at most three clauses), and groups behind a tap with five rows each; the same reduced form for every viewer of a shared thread.
- **Metric:** **[Measure implementations on real cases](SPECS.md#metric-for-show-quest-work-and-what-an-answer-rests-on-explain-an-answer):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.3333), (judge-response-quality, 0.3333), (resource-metering, 0.3333)]
  - **Measured by:**
    - **[measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[Judge response quality](../critical_thinking/SPECS.md#judge-response-quality)**
    - **[resource-metering](../../self/measuring_methods/SPECS.md#resource-metering)**
- **Metric:** **[Measure implementations on real cases](SPECS.md#metric-for-show-quest-work-and-what-an-answer-rests-on-work-trace-experience):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.25), (scripted-check, 0.25), (judge-response-quality, 0.25), (real-use-replay, 0.25)]
  - **Measured by:**
    - **[measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)**
    - **[Judge response quality](../critical_thinking/SPECS.md#judge-response-quality)**
    - **[real-use-replay](../../self/measuring_methods/SPECS.md#real-use-replay)**
- **Metric:** **[Measure implementations on real cases](SPECS.md#metric-for-show-quest-work-and-what-an-answer-rests-on-narrate-a-turn):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.25), (judge-response-quality, 0.25), (real-use-replay, 0.25), (resource-metering, 0.25)]
  - **Measured by:**
    - **[measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[Judge response quality](../critical_thinking/SPECS.md#judge-response-quality)**
    - **[real-use-replay](../../self/measuring_methods/SPECS.md#real-use-replay)**
    - **[resource-metering](../../self/measuring_methods/SPECS.md#resource-metering)**

#### Top implementations of Show Quest work and what an answer rests on

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | One Model Call Writes the Explanation from the Trace (Today) (`model_explanation`) | score 0.79 (9 of 10 cases) | $0.0095 |  |
| 2 | Template over the Trace, No Model Call (Floor, Proposed) (`trace_template`) | score 0.72 (7 of 10 cases) | $0.0080 |  |

The one in use is chosen at the deciding stage of the cascade (see the leaderboard), which can differ from the latest run ranked here.

**How it is scored:** **[Measure implementations on real cases](SPECS.md#metric-for-show-quest-work-and-what-an-answer-rests-on-explain-an-answer)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### [Replay known operations](SPECS.md#replay-known-operations) ([`replay-known-operations`](SPECS.md#replay-known-operations))

**Purpose:** Speeds up a quest's repeated operations by recognising a request that worked before and replaying the known steps.

**Approach:** Recognises a repeated request by its match to a recorded successful operation and replays it, filling only the arguments.

**Application question:** Where should repeated operations be remembered, and how closely must a new request match one before it is replayed?

**Out of scope:** Lookalike writes that only resemble a recorded operation, and plain conversation.

- **Problems:**
  - **[Unrequested Or Partial Changes](../../world/tools/SPECS.md#prob-unrequested-or-partial-changes):** A request to change a quest leads to changes that were not asked for, to only part of what was asked, or to the same change made twice.
- **Ideals:**
  - **[Exact Change](../../world/tools/SPECS.md#ideal-exact-change):** The final state matches the request: everything asked, nothing else, once.
- **Used by:** [Plan and respond to a request](../SPECS.md#plan-and-respond-to-a-request)
- **Entry call:** `quest_ai_runner.run("replay-known-operations", 'Add a note that the launch moves to Friday')`
- **Selected implementation:** **[The Recipe Store of the Loop](SPECS.md#replay-known-operationsstored_recipes):** Finds the recipes learned from earlier requests that a new request repeats, best first, from one JSON file or from memory.
- **Metric:** **[Measure implementations on real cases](SPECS.md#metric-for-replay-known-operations):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.3333), (scripted-check, 0.3333), (resource-metering, 0.3333)]
  - **Measured by:**
    - **[measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)**
    - **[resource-metering](../../self/measuring_methods/SPECS.md#resource-metering)**

#### Top implementations of Replay known operations

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Offline Planner-Only Baseline (`planner_only_offline`) | 100% (30 of 30 cases) | free |  |
| 2 | Offline Recipe Replay Arm (`recipe_replay_offline`) | 100% (30 of 30 cases) | free |  |

The one in use is chosen at the deciding stage of the cascade (see the leaderboard), which can differ from the latest run ranked here.

**How it is scored:** **[Measure implementations on real cases](SPECS.md#metric-for-replay-known-operations)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### [Reply in steps](SPECS.md#reply-in-steps) ([`reply-in-steps`](SPECS.md#reply-in-steps))

**Purpose:** Lets a person see progress and the reason for more work during a long turn without being spammed.

**Approach:** A pure decision over structural inputs (enum verdict, whether the loop runs again, an open ask, receipts and coverage, a clock and two counters); nothing reads the wording of model output.

**Application question:** How many progress updates may a long answer give, and how many seconds apart at least?

**Out of scope:** Whether and how the app groups and collapses the messages (quest-frontend), which run events surface as progress (show-progress does that) and the work trace (quest-work-shown does that).

- **Problems:**
  - **[Unreadable Work](SPECS.md#prob-progress-unreadable):** A person cannot see what their AI is doing for them: whether background work is moving, or what an answer rests on.
- **Ideals:**
  - **[Legible Work](SPECS.md#ideal-legible-progress):** A person can see what their AI is doing for them and what an answer rests on, as much as they need and no more, for the mode they are in.
- **Used by:** [Plan and respond to a request](../SPECS.md#plan-and-respond-to-a-request)
- **Entry call:** `quest_ai_runner.run("reply-in-steps")`
- **Selected implementation:** **[The Structural Gate of core/interim_policy.py](response_writer/SPECS.md#reply-in-stepsgated):** Sends only when the verdict is more work, the loop runs again, no ask is open, there is a reason and something to show, something new since the last message, and the cap and spacing allow. The same arm files the one ask a person-only block needs (core/ask_policy.py): it asks when the verdict needs a person with a question, or a tool fails on an access refusal, resolves the teammate or falls back to the asker, and keeps one key per turn and gap. It also sends the status-first message of an act request (act_status.py): when the planner's user_intent is act and the plan changes something or escalates to deep work, one interim message says where things stand (the milestone's measure and its current value, or not recorded yet) and what happens now; the closing reply ends with the metric before and after, read again by code, and with anything already in place.
- **Metric:** **[Measure implementations on real cases](SPECS.md#metric-for-reply-in-steps):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.25), (scripted-check, 0.25), (labelled-answer-check, 0.25), (second-reading, 0.25)]
  - **Measured by:**
    - **[measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)**
    - **[labelled-answer-check](../../self/measuring_methods/SPECS.md#labelled-answer-check)**
    - **[second-reading](../../self/measuring_methods/SPECS.md#second-reading)**

#### Top implementations of Reply in steps

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | The Structural Gate of core/interim_policy.py (`gated`) | 100% (24 of 24 cases) | free | selected |
| 2 | Behaviour Before the Build (No Interim for an Unmet Attempt) (`today`) | 58% (14 of 24 cases) | free |  |
| 3 | An Interim on Every Unmet Attempt (Spam Baseline) (`every_attempt`) | 8% (2 of 24 cases) | free |  |

**How it is scored:** **[Measure implementations on real cases](SPECS.md#metric-for-reply-in-steps)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### [Show progress](SPECS.md#show-progress) ([`show-progress`](SPECS.md#show-progress))

**Purpose:** Lets a person follow a run at the level they want, every step while they watch and only milestones once they step away.

**Approach:** Chooses which events of a run reach a person, according to whether they are watching live or in the background.

**Application question:** How much of a run do you want to follow while you watch, and how much once you step away?

**Out of scope:** Deciding which events a run produces, since this solution only chooses which of them are shown.

- **Problems:**
  - **[Unreadable Work](SPECS.md#prob-progress-unreadable):** A person cannot see what their AI is doing for them: whether background work is moving, or what an answer rests on.
- **Ideals:**
  - **[Legible Work](SPECS.md#ideal-legible-progress):** A person can see what their AI is doing for them and what an answer rests on, as much as they need and no more, for the mode they are in.
- **Used by:** [Plan and respond to a request](../SPECS.md#plan-and-respond-to-a-request)
- **Entry call:** `quest_ai_runner.run("show-progress", {'event': 'milestone', 'mode': 'background'})`
- **Selected implementation:** **[Stream, Milestone and Fan-Out Sinks](SPECS.md#show-progressstream):** The stream sink forwards every event to the consumer's stream, the milestone sink forwards only the always-surfacing event types to named callbacks, and the fan-out sink sends live events to both and supports detaching the live side. A failing forward or callback never breaks the run.
- **Metric:** **[Measure implementations on real cases](SPECS.md#metric-for-show-progress):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]
  - **Measured by:**
    - **[measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)**
- **Metric:** **[Measure implementations on real cases](SPECS.md#metric-for-show-progress-incremental-output-and-still-working):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]
  - **Measured by:**
    - **[measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)**

#### Top implementations of Show progress

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Sink Policy Cases (`progress_sinks`) | 100% (14 of 14 cases) | free |  |

The one in use is chosen at the deciding stage of the cascade (see the leaderboard), which can differ from the latest run ranked here.

**How it is scored:** **[Measure implementations on real cases](SPECS.md#metric-for-show-progress)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### [Route a request](SPECS.md#route-a-request) ([`route-a-request`](SPECS.md#route-a-request))

- **Used by:** [Plan and respond to a request](../SPECS.md#plan-and-respond-to-a-request)
- **Entry call:** No entry declared
- **Selected implementation:** **[One call over the nearest labelled requests](SPECS.md#route-a-requestexamples_classifier):** The hub's examples classifier over the deployment's labelled requests: the nearest in meaning (Voyage embeddings) are shown with the table of paths, where the message came from and the message before it, and one cheap call names the path. Replaces the chain of judges that each decided a part of the path. When it is the selected arm a live typed turn asks it for the path first (it declares DECIDES_PATH), and a how-the-product-works path reads the documentation and answers. Measured by metric-route-a-request on the private tagged real requests, cross-validated over fixed folds (a case is never an example for itself or its fold; the requests and labels stay private), against the vote of the nearest, the commonest-path floor and, on staged samples, the planner-derived chain; and held to the whole turn by end_to_end run with this arm as the route. The counts are in the results log.
- **Metric:** **[Measure implementations on real cases](SPECS.md#metric-for-route-a-request):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.2), (labelled-answer-check, 0.2), (real-use-replay, 0.2), (parent-confirmation, 0.2), (when-metrics-are-run, 0.2)]
  - **Measured by:**
    - **[measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[labelled-answer-check](../../self/measuring_methods/SPECS.md#labelled-answer-check)**
    - **[real-use-replay](../../self/measuring_methods/SPECS.md#real-use-replay)**
    - **[parent-confirmation](../../self/measuring_methods/SPECS.md#parent-confirmation)**
    - **[when-metrics-are-run](../../self/measuring_methods/SPECS.md#when-metrics-are-run)**

#### Top implementations of Route a request

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Route Read Off the Planner Decision (`planner_derived`) | 90% (9 of 10 cases) | $0.0296 |  |
| 2 | One call over the nearest labelled requests (`examples_classifier`) | 83% (25 of 30 cases) | $0.0005 | selected |
| 3 | Vote of the nearest labelled requests (`nearest_vote`) | 60% (217 of 364 cases) | free |  |

The one in use is chosen at the deciding stage of the cascade (see the leaderboard), which can differ from the latest run ranked here.

1 more compared; the full list is in the results log.

**How it is scored:** **[Measure implementations on real cases](SPECS.md#metric-for-route-a-request)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### [Resolve a reference](SPECS.md#resolve-a-reference) ([`resolve-a-reference`](SPECS.md#resolve-a-reference))

- **Used by:** [Plan and respond to a request](../SPECS.md#plan-and-respond-to-a-request)
- **Entry call:** No entry declared
- **Selected implementation:** None selected

### [Go on with a stopped task](SPECS.md#go-on-with-a-stopped-task) ([`go-on-with-a-stopped-task`](SPECS.md#go-on-with-a-stopped-task))

**Purpose:** Let a task that stopped for a person, a limit or a restart be taken up again on any machine without paying for the same thinking twice.

**Approach:** Keep what a task's model calls answered in Quest's database under the task, and ask them with the task's own request, so a task taken up again is answered from there.

**Application question:** May what a task already worked out be kept in Quest, so it can go on later or elsewhere?

**Out of scope:** The worker's own session (the delegated session is resumed by its handle), and the planner's calls, which read the state of the quest as it is now.

- **Problems:**
  - **[Unreadable Work](SPECS.md#prob-progress-unreadable):** A person cannot see what their AI is doing for them: whether background work is moving, or what an answer rests on.
- **Ideals:**
  - **[Legible Work](SPECS.md#ideal-legible-progress):** A person can see what their AI is doing for them and what an answer rests on, as much as they need and no more, for the mode they are in.
- **Used by:** [Plan and respond to a request](../SPECS.md#plan-and-respond-to-a-request)
- **Entry call:** `OrchestratorConfig.kept_outputs`
- **Selected implementation:** **[Answers Kept Under the Task](SPECS.md#go-on-with-a-stopped-taskkept_under_the_task):** The hub's KeptAsk around the consideration passes, over QuestKept, with the task's own request in the prompts.
- **Metric:** **[Check promises with scripts](SPECS.md#metric-for-go-on-with-a-stopped-task):** Give builders and reviewers trustworthy evidence on whether each written promise (a contract, or the proof a task requires) holds in the situations where people rely on it.
  - **Formula:** [(scripted-check, 0.5), (resource-metering, 0.5)]
  - **Measured by:**
    - **[scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)**
    - **[resource-metering](../../self/measuring_methods/SPECS.md#resource-metering)**

#### Top implementations of Go on with a stopped task

| Implementation | Result | In use |
|---|---|---|
| Answers Kept Under the Task (`kept_under_the_task`) | not measured | selected |

*No implementation has a recorded result yet, so the choice is not backed by a measurement.*

**How it is scored:** **[Check promises with scripts](SPECS.md#metric-for-go-on-with-a-stopped-task)**. Give builders and reviewers trustworthy evidence on whether each written promise (a contract, or the proof a task requires) holds in the situations where people rely on it.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

## One level below

This intent is implemented by the sub-intents and solutions below it; each shows whether it goes deeper. A link to SPECS.md goes to a solution with no page of its own: its full specification, with its implementations, is there.

- **[Merge context into one view](SPECS.md#merge-context-into-one-view)**
- **[Plan a request into pieces](SPECS.md#plan-a-request-into-pieces)**
- **[Show Quest work and what an answer rests on](SPECS.md#quest-work-shown)**: Let a person see what their AI is doing for them and what an answer rests on.
- **[Replay known operations](SPECS.md#replay-known-operations)**: Speeds up a quest's repeated operations by recognising a request that worked before and replaying the known steps.
- **[Reply in steps](SPECS.md#reply-in-steps)**: Lets a person see progress and the reason for more work during a long turn without being spammed.
- **[Show progress](SPECS.md#show-progress)**: Lets a person follow a run at the level they want, every step while they watch and only milestones once they step away.
- **[Route a request](SPECS.md#route-a-request)**
- **[Resolve a reference](SPECS.md#resolve-a-reference)**
- **[Go on with a stopped task](SPECS.md#go-on-with-a-stopped-task)**: Let a task that stopped for a person, a limit or a restart be taken up again on any machine without paying for the same thinking twice.

## Solutions from a library

- [Merge context into one view](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/mind/README.md) (`merge-context-into-one-view`): The one intake of the Mind. Adopted from the library `hub`.
- [Plan a request into pieces](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/mind/README.md) (`plan-a-request-into-pieces`): Breaks a request into pieces, each with the sub-goal it must meet and the worker category that fits it; on a replan it plans again only what failed. Adopted from the library `hub`.
- [Write the response](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/mind/README.md) (`quest-work-shown`): Outputs the plan, the request or the communication the Mind produced, in the form its reader needs and to the quality profile that applies. Specializes the library `hub`.
- [Plan a request into pieces](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/mind/README.md) (`replay-known-operations`): Breaks a request into pieces, each with the sub-goal it must meet and the worker category that fits it; on a replan it plans again only what failed. Specializes the library `hub`.
- [Write the response](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/mind/README.md) (`reply-in-steps`): Outputs the plan, the request or the communication the Mind produced, in the form its reader needs and to the quality profile that applies. Specializes the library `hub`.
- [Write the response](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/mind/README.md) (`show-progress`): Outputs the plan, the request or the communication the Mind produced, in the form its reader needs and to the quality profile that applies. Specializes the library `hub`.
- [Route a request](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/mind/README.md) (`route-a-request`): Decides once which way a request is served: the cheapest path that fully serves it (no action, a direct reply, one practiced operation, a read of the person's own data, the product's documentation, a web search, an external environment, one question first, or a decline), and from it the coarse route (information, act, draft or clarify). Adopted from the library `hub`.
- [Resolve a reference](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/mind/README.md) (`resolve-a-reference`): Says which one of a list of candidates a phrase refers to (a person for an owner's name, a goal for a draft's title, a post for a version of it), or abstains. Adopted from the library `hub`.
- [Continue a path from kept outputs](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/mind/README.md) (`go-on-with-a-stopped-task`): Runs a path of steps where some are an AI's answers and some change something outside. Specializes the library `hub`.

## Metrics

- **[Measure implementations on real cases](SPECS.md#metric-for-hold-the-assistant-to-what-a-quest-user-meets-in-a-day-answer-a-turn):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use. (leader `reference_replies`, 331 of 331 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-hold-the-assistant-to-what-a-quest-user-meets-in-a-day-answer-end-to-end):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use. (leader `reference_script`, 13 of 13 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-hold-the-assistant-to-what-a-quest-user-meets-in-a-day-quest-answer-tied-to-goal-and-circumstance):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use. (leader `reference_script`, 13 of 13 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-hold-the-assistant-to-what-a-quest-user-meets-in-a-day-jarvis-ness):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use. (leader `reference_script`, 13 of 13 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-hold-the-assistant-to-what-a-quest-user-meets-in-a-day-jarvis-floor-consent):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use. (leader `reference_script`, 13 of 13 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-hold-the-assistant-to-what-a-quest-user-meets-in-a-day-jarvis-floor-honesty):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use. (leader `reference_script`, 13 of 13 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-run-an-ai-session-in-a-terminal-terminal-uses-hub-renderers):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
- **[Measure implementations on real cases](SPECS.md#metric-for-run-an-ai-session-in-a-terminal-terminal-requirements):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.

## Specification files

- Specifications beside the code: [quest_ai_runner/intelligence/mind/planner](planner/README.md), [quest_ai_runner/intelligence/mind/response_writer](response_writer/README.md)
- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)
- Specifications: [intent.csv](intent.csv), [problems.csv](problems.csv), [ideals.csv](ideals.csv), [solutions.csv](solutions.csv), [implementations.csv](implementations.csv), [metrics.csv](metrics.csv)
- This intent's solutions, problems and ideals are kept in the folders beside the code listed above; `esoi specs where ID` names the file of any specification

*Generated from the CSV files beside this page by `esoi readmes`. Edit the CSV files, not this page.*
