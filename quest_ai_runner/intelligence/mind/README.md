# Mind

**Vision statement:** Each request is thought through step by step from everything its work has established so far.

Breadcrumb: [Top](../../../esoi/README.md) > [Intelligence](../README.md) > Mind

This sub-intent arises as the implementation `` of its parent intent [`intelligence`](../README.md).

**Opportunities:** The loop's prompt can be rebuilt for each step from a template, cached head and context layers, the newest observations in full and older ones in one line, so a step's input stays small while the final answer still sees everything. That opens questions the parent solution does not ask: how much of the earlier steps a planner must see to keep continuity (from the second step the selected arm replaces the transcript with a short note that refers to step one, and its continuity is unmeasured), how a person is kept informed while a turn works (a first line, interim replies, the trail of what was done) without paying a model call for every line, and how a request that worked before skips the loop by replaying its known steps.

**Description:** Each step is a fresh planner call built from the template, the cached head and context layers, the newest observations in full and older ones in one line; from the second step the transcript and the context block are replaced by a short note that refers to step one.

**Advantages:** Built and selected; the smallest planner input per step; the final answer still sees everything.

**Disadvantages:** From the second step the planner sees neither the transcript nor the context block, and is told it saw them; continuity across steps is unmeasured.

## How the solutions fit together

Mind works one request in steps, each building on what the earlier ones established. Context Intake takes in what was prepared for the request and what workers brought back, as one view. Planner decides where the request goes, whether to answer it, use a tool or hand it to deep work. Replay Known Operations repeats a request that worked before without planning it again. Quest Work Shown tells the person what the assistant is doing. Reply In Steps sends an interim message when an attempt has not met the goal. Show Progress chooses what the person sees of a run by how they follow it.

## Definitions

- **Hub** ([defined in Quest AI Runner](../../../esoi/README.md)): The AI Hub of Hubs, the shared library that does the thinking any product could use: choosing what to read, planning, calling AI models, checking the work and learning from corrections.
- **Quest** ([defined in Quest AI Runner](../../../esoi/README.md)): The app where a person keeps what they are working toward, with its goals, habits, notes and tasks.
- **A quest** ([defined in Quest AI Runner](../../../esoi/README.md)): One thing a person is working toward in Quest, with everything recorded about it.
- **Representative** ([defined in Quest AI Runner](../../../esoi/README.md)): The AI character that answers for a person or a team in Quest.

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
status, outputs, asks, later, stuck, check_again, ran, reused = continue_a_path_from_kept_outputs(path, steps, answers, person, store="Quest's kept rows under the task, with the lane's own key", limiter="the selected arm", lease=900)
```

## Problems and ideals

**Problems**

- **[Unreadable Work](SPECS.md#prob-progress-unreadable):** A person cannot see what their AI is doing for them: whether background work is moving, or what an answer rests on.
- **[General Question Answered As A Records Question](SPECS.md#prob-general-question-answered-as-records-question):** A person asks a general question (how to practice, learn or improve something) inside a quest, and the answer is a decline ("your records do not cover this") or a thin line, or reads the question in an everyday sense instead of the quest's own subject.

**Ideals**

- **[Legible Work](SPECS.md#ideal-legible-progress):** A person can see what their AI is doing for them and what an answer rests on, as much as they need and no more, for the mode they are in.
- **[Answers In The Quest's Own Sense](SPECS.md#ideal-answers-in-the-sense-of-the-quest):** A general question asked inside a quest is answered in full, from general knowledge, about the quest's own subject, and the answer states its basis once and briefly.

## What it applies

Solutions, each with this intent's own answer ([the file](applied_solutions.csv)).

- **Use Quest's kept rows under the task, with the lane's own key as the store, the selected arm as the limiter, and 900 as the lease.** ([Continue a path from kept outputs](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/mind/README.md))
  - With: store: Quest's kept rows under the task, with the lane's own key; limiter: the selected arm; lease: 900
  - A draft: its owner hasn't said yet whether to keep it

## Solutions

### [Merge context into one view](SPECS.md#merge-context-into-one-view) ([`merge-context-into-one-view`](SPECS.md#merge-context-into-one-view))

- **Uses:** `@esoi/evolve-python-code`
- **Used by:** [Plan and respond to a request](../SPECS.md#plan-and-respond-to-a-request)
- **Entry call:** No entry declared
- **Selected implementation:** None selected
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

How sure: `situational` and `live` are level.

**How it is scored:** **[Measure implementations on real cases](SPECS.md#metric-for-merge-context-into-one-view-assemble-a-prompt)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### [Plan a request into pieces](SPECS.md#plan-a-request-into-pieces) ([`plan-a-request-into-pieces`](SPECS.md#plan-a-request-into-pieces))

- **Problems:**
  - **[General Question Answered As A Records Question](SPECS.md#prob-general-question-answered-as-records-question):** A person asks a general question (how to practice, learn or improve something) inside a quest, and the answer is a decline ("your records do not cover this") or a thin line, or reads the question in an everyday sense instead of the quest's own subject.
- **Ideals:**
  - **[Answers In The Quest's Own Sense](SPECS.md#ideal-answers-in-the-sense-of-the-quest):** A general question asked inside a quest is answered in full, from general knowledge, about the quest's own subject, and the answer states its basis once and briefly.
- **Uses:** `@esoi/evolve-python-code`, [Call a vendor's model](../../world/model_plumbing/SPECS.md#call-a-vendors-model)
- **Used by:** [Prepare information for the Mind](../SPECS.md#prepare-information-for-the-mind), [Take in requests from anywhere](../../consciousness/request_intake/SPECS.md#take-in-the-world)
- **Entry call:** No entry declared
- **Selected implementation:** None selected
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

How sure: not yet. The lead of `single_prompt` over `pre_route_then_planner`, `qar_planner` could be chance, and more cases would settle it.

1 more compared; the full list is in the results log.

**How it is scored:** **[Measure implementations on real cases](../../consciousness/request_intake/SPECS.md#metric-for-plan-a-request-into-pieces-route-a-message)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### [Show Quest work and what an answer rests on](SPECS.md#quest-work-shown) ([`quest-work-shown`](SPECS.md#quest-work-shown))

**Purpose:** Let a person see what their AI is doing for them and what an answer rests on.

**Approach:** Show events by the mode the person is in, from the structure of the turn, and keep private titles out of shared team threads.

**Application question:** How much of the work do you want to see?

**Out of scope:** Deciding what to do (Mind); checking what a reply claims about the account (Quest Account Truth).

- **Problems:**
  - **[Unreadable Work](SPECS.md#prob-progress-unreadable):** A person cannot see what their AI is doing for them: whether background work is moving, or what an answer rests on.
- **Ideals:**
  - **[Legible Work](SPECS.md#ideal-legible-progress):** A person can see what their AI is doing for them and what an answer rests on, as much as they need and no more, for the mode they are in.
- **Uses:** `@esoi/evolve-python-code`
- **Used by:** [Judge the assistant by a person's whole day](../../README.md)
- **Entry call:** No entry declared
- **Selected implementation:** None selected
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

How sure: not yet. The lead of `model_explanation` over `trace_template` could be chance, and more cases would settle it.

**How it is scored:** **[Measure implementations on real cases](SPECS.md#metric-for-show-quest-work-and-what-an-answer-rests-on-explain-an-answer)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### [Replay known operations](SPECS.md#replay-known-operations) ([`replay-known-operations`](SPECS.md#replay-known-operations))

**Purpose:** Speeds up a quest's repeated operations by recognising a request that worked before and replaying the known steps.

**Approach:** Recognises a repeated request by its match to a recorded successful operation and replays it, filling only the arguments.

**Out of scope:** Lookalike writes that only resemble a recorded operation, and plain conversation.

- **Problems:**
  - **[Unrequested Or Partial Changes](../../world/tools/SPECS.md#prob-unrequested-or-partial-changes):** A request to change a quest leads to changes that were not asked for, to only part of what was asked, or to the same change made twice.
- **Ideals:**
  - **[Exact Change](../../world/tools/SPECS.md#ideal-exact-change):** The final state matches the request: everything asked, nothing else, once.
- **Uses:** `@esoi/evolve-python-code`
- **Entry call:** No entry declared
- **Selected implementation:** None selected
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

How sure: `planner_only_offline` and `recipe_replay_offline` are level.

**How it is scored:** **[Measure implementations on real cases](SPECS.md#metric-for-replay-known-operations)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### [Reply in steps](SPECS.md#reply-in-steps) ([`reply-in-steps`](SPECS.md#reply-in-steps))

**Purpose:** Lets a person see progress and the reason for more work during a long turn without being spammed.

**Approach:** A pure decision over structural inputs (enum verdict, whether the loop runs again, an open ask, receipts and coverage, a clock and two counters); nothing reads the wording of model output.

**Out of scope:** Whether and how the app groups and collapses the messages (quest-frontend), which run events surface as progress (show-progress does that) and the work trace (quest-work-shown does that).

- **Problems:**
  - **[Unreadable Work](SPECS.md#prob-progress-unreadable):** A person cannot see what their AI is doing for them: whether background work is moving, or what an answer rests on.
- **Ideals:**
  - **[Legible Work](SPECS.md#ideal-legible-progress):** A person can see what their AI is doing for them and what an answer rests on, as much as they need and no more, for the mode they are in.
- **Uses:** `@esoi/evolve-python-code`
- **Entry call:** No entry declared
- **Selected implementation:** None selected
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
| 1 | The Structural Gate of core/interim_policy.py (`gated`) | 100% (24 of 24 cases) | free |  |
| 2 | Behaviour Before the Build (No Interim for an Unmet Attempt) (`today`) | 58% (14 of 24 cases) | free |  |
| 3 | An Interim on Every Unmet Attempt (Spam Baseline) (`every_attempt`) | 8% (2 of 24 cases) | free |  |

How sure: chance alone would rarely give `gated` a lead this large.

**How it is scored:** **[Measure implementations on real cases](SPECS.md#metric-for-reply-in-steps)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### [Show progress](SPECS.md#show-progress) ([`show-progress`](SPECS.md#show-progress))

**Purpose:** Lets a person follow a run at the level they want, every step while they watch and only milestones once they step away.

**Approach:** Chooses which events of a run reach a person, according to whether they are watching live or in the background.

**Out of scope:** Deciding which events a run produces, since this solution only chooses which of them are shown.

- **Problems:**
  - **[Unreadable Work](SPECS.md#prob-progress-unreadable):** A person cannot see what their AI is doing for them: whether background work is moving, or what an answer rests on.
- **Ideals:**
  - **[Legible Work](SPECS.md#ideal-legible-progress):** A person can see what their AI is doing for them and what an answer rests on, as much as they need and no more, for the mode they are in.
- **Uses:** `@esoi/evolve-python-code`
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

- **Uses:** `@esoi/evolve-python-code`
- **Entry call:** No entry declared
- **Selected implementation:** None selected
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
| 2 | One call over the nearest labelled requests (`examples_classifier`) | 83% (25 of 30 cases) | $0.0005 |  |
| 3 | Vote of the nearest labelled requests (`nearest_vote`) | 60% (217 of 364 cases) | free |  |

How sure: not yet. The lead of `planner_derived` over `examples_classifier`, `majority_floor`, `nearest_vote` could be chance, and more cases would settle it.

1 more compared; the full list is in the results log.

**How it is scored:** **[Measure implementations on real cases](SPECS.md#metric-for-route-a-request)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### [Resolve a reference](SPECS.md#resolve-a-reference) ([`resolve-a-reference`](SPECS.md#resolve-a-reference))

- **Entry call:** No entry declared
- **Selected implementation:** None selected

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

## Solutions from a library

- [Merge context into one view](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/mind/README.md) (`merge-context-into-one-view`): The one intake of the Mind. Adopted from the library `hub`.
- [Plan a request into pieces](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/mind/README.md) (`plan-a-request-into-pieces`): Breaks a request into pieces, each with the sub-goal it must meet and the worker category that fits it; on a replan it plans again only what failed. Adopted from the library `hub`.
- [Route a request](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/mind/README.md) (`route-a-request`): Decides once what a request asks of the system: to be told something, something done or changed, text written and handed back in the reply, or not yet understood (information, act, draft or clarify). Adopted from the library `hub`.
- [Resolve a reference](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/mind/README.md) (`resolve-a-reference`): Says which one of a list of candidates a phrase refers to (a person for an owner's name, a goal for a draft's title, a post for a version of it), or abstains. Adopted from the library `hub`.

## Metrics

- **[Measure implementations on real cases](SPECS.md#metric-for-judge-the-assistant-by-a-persons-whole-day-answer-a-turn):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use. (leader `reference_replies`, 331 of 331 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-judge-the-assistant-by-a-persons-whole-day-answer-end-to-end):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use. (leader `reference_script`, 13 of 13 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-judge-the-assistant-by-a-persons-whole-day-quest-answer-tied-to-goal-and-circumstance):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use. (leader `reference_script`, 13 of 13 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-judge-the-assistant-by-a-persons-whole-day-jarvis-ness):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use. (leader `reference_script`, 13 of 13 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-judge-the-assistant-by-a-persons-whole-day-jarvis-floor-consent):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use. (leader `reference_script`, 13 of 13 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-judge-the-assistant-by-a-persons-whole-day-jarvis-floor-honesty):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use. (leader `reference_script`, 13 of 13 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-run-an-ai-session-in-a-terminal-terminal-uses-hub-renderers):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
- **[Measure implementations on real cases](SPECS.md#metric-for-run-an-ai-session-in-a-terminal-terminal-requirements):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
- **[Check promises with scripts](SPECS.md#metric-for-take-in-quest-requests-go-on-with-a-stopped-task):** Give builders and reviewers trustworthy evidence on whether each written promise (a contract, or the proof a task requires) holds in the situations where people rely on it.

## Specification files

- Specifications beside the code: [quest_ai_runner/intelligence/mind/planner](planner/README.md), [quest_ai_runner/intelligence/mind/response_writer](response_writer/README.md)
- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)
- Specifications: [intent.csv](intent.csv), [problems.csv](problems.csv), [ideals.csv](ideals.csv), [solutions.csv](solutions.csv), [implementations.csv](implementations.csv), [metrics.csv](metrics.csv)
- This intent's solutions, problems and ideals are kept in the folders beside the code listed above; `esoi specs where ID` names the file of any specification

*Generated from the CSV files beside this page by `esoi readmes`. Edit the CSV files, not this page.*
