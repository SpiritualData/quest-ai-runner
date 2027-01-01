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
- **Metric:** **[Measure implementations on real cases](SPECS.md#metric-for-merge-context-into-one-view-assemble-a-prompt):** The pass rate, passed cases out of cases run, of each implementation on the same cases, with the recorded cost as the tie-break; each run is one row of the results file pinned to the commit and the cases hash, and the leaderboard compares rows only when the hash matches. Cannot see: The shares of the window and the dollar caps are policy stated in budget_inputs.json for a human to confirm, and the fixtures are generated filler at incident-measured sizes, not real content. Right-context quality is measured by select-context and gather-evidence, not here.
  - **Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]
  - **Measured by:**
    - **[measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)**
- **Metric:** **[Measure implementations on real cases](SPECS.md#metric-for-merge-context-into-one-view-dashboard-suggestion-answers):** Offline: the snapshot and opening tests (tests/test_status_snapshot.py), pass or fail. Live: the share of checks passed by the consumer's recommended-inputs run (three suggestions on four seeded accounts: a busy quest, a quest with only a name, one of several quests, a quest with nothing due this week), read with the replies beside it, since wording a check cannot judge is read by a person. Cannot see: The live checks are patterns over reply text: they catch a missing quest name, a repeat or an invented percentage, not whether advice is wise, so a 100 percent run still needs its replies read. Four seeded accounts, one model draw each: a run varies.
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

**How it is scored:** **[Measure implementations on real cases](SPECS.md#metric-for-merge-context-into-one-view-assemble-a-prompt)**. The pass rate, passed cases out of cases run, of each implementation on the same cases, with the recorded cost as the tie-break; each run is one row of the results file pinned to the commit and the cases hash, and the leaderboard compares rows only when the hash matches.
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
- **Metric:** **[Measure implementations on real cases](../../consciousness/request_intake/SPECS.md#metric-for-plan-a-request-into-pieces-route-a-message):** The pass rate, passed cases out of cases run, of each implementation on the same cases, with the recorded cost as the tie-break; each run is one row of the results file pinned to the commit and the cases hash, and the leaderboard compares rows only when the hash matches. Cannot see: The pre-route is not decided here (pre_route_then_planner is the operate-a-quest stack measured on routing only and ties the planner at no lower cost).
  - **Formula:** [(measurement-harness, 0.3333), (when-metrics-are-run, 0.3333), (labelled-answer-check, 0.3333)]
  - **Measured by:**
    - **[measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[when-metrics-are-run](../../self/measuring_methods/SPECS.md#when-metrics-are-run)**
    - **[labelled-answer-check](../../self/measuring_methods/SPECS.md#labelled-answer-check)**
- **Metric:** **[Measure implementations on real cases](SPECS.md#metric-for-plan-a-request-into-pieces-core-ml-tasks):** Accuracy of each implementation on the same cases, with cost per correct answer as the tie-break. Cannot see: Only the message router alternatives and the registry-conditioned intent routing have recorded runs; which-quest classification, area-of-life classification and the three recommenders have no labelled case set, and the two which-quest rankers do the same job on separate paths.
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

How sure: not yet. The lead of `single_prompt` over `pre_route_then_planner`, `qar_planner` isn't enough to expect the same on other cases, and more would settle it.

1 more compared; the full list is in the results log.

**How it is scored:** **[Measure implementations on real cases](../../consciousness/request_intake/SPECS.md#metric-for-plan-a-request-into-pieces-route-a-message)**. The pass rate, passed cases out of cases run, of each implementation on the same cases, with the recorded cost as the tie-break; each run is one row of the results file pinned to the commit and the cases hash, and the leaderboard compares rows only when the hash matches.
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
- **Metric:** **[Judge response quality](SPECS.md#metric-for-show-quest-work-and-what-an-answer-rests-on-explain-an-answer):** Per implementation on the same cases, with cost per use and time per use; one row per run pinned to the commit and the cases hash. NOT BUILT: unmeasured until its arm exists. Cannot see: Not built: no case set, arm or command exists yet. Faithfulness is judged against the trace the runner kept, so a trace that omits a step makes a fabricated step look unsupported only when the cases hold it; whether people read the explanation is not measured. Reads the explanation call only; explain-qar checks the documentation, not this. The trace_template arm makes no answer call but its cases are graded by a model. Build needed: a deterministic structure check of the explanation payload as an offline arm.
  - **Formula:** [(measurement-harness, 0.3333), (judge-response-quality, 0.3333), (resource-metering, 0.3333)]
  - **Measured by:**
    - **[measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[Judge response quality](../critical_thinking/SPECS.md#judge-response-quality)**
    - **[resource-metering](../../self/measuring_methods/SPECS.md#resource-metering)**
- **Metric:** **[Judge response quality](SPECS.md#metric-for-show-quest-work-and-what-an-answer-rests-on-work-trace-experience):** Per arm on the same turns: turns passed out of turns run (a turn passes when it clears the gate, has parity, shows something when there was work and every shown element earns its place), the gate failures, the parity breaks, and the pooled share of shown elements that earn their place on the real turns; one row per run pinned to the commit and the cases hash. The highest passed count is the default, labelled significant or best guess; an exact tie keeps the incumbent. Cost and time are not part of this metric: the judge runs on the Claude Code subscription. Cannot see: The judge is the `claude-sonnet` family alias on the Claude Code subscription (exact id not logged), rubric JUDGE_RULE in score.py, one call per turn, arm and run; real turns were captured on Haiku `claude-haiku-5-5`. It is a model reading the question, the reply and the elements, so its verdicts vary between runs and it is strict about elements the reply does not cite. Offline turns are hand-built from real shapes and carry no judged value. The screenshot stage is a human-style review, not a number. The Trail's words (live line, summary, group rows) are composed by quest-frontend workTrace.ts, the file the app renders from, and printed for the judge by scripts/run-worktrace-view.js; only the plain list's own wording lives in that script. The judge reads the whole reply (it was shown 900 characters until 2026-11-01).
  - **Formula:** [(measurement-harness, 0.25), (scripted-check, 0.25), (judge-response-quality, 0.25), (real-use-replay, 0.25)]
  - **Measured by:**
    - **[measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)**
    - **[Judge response quality](../critical_thinking/SPECS.md#judge-response-quality)**
    - **[real-use-replay](../../self/measuring_methods/SPECS.md#real-use-replay)**
- **Metric:** **[Judge response quality](SPECS.md#metric-for-show-quest-work-and-what-an-answer-rests-on-narrate-a-turn):** Per implementation on the same cases, with cost per use and time per use; one row per run pinned to the commit and the cases hash. NOT BUILT: unmeasured until its arm exists. Cannot see: Not built: no case set, arm or command exists yet. NOT BUILT: unmeasured until its arm exists. Support is judged against the event list, not against whether the person found the beat useful; a bland beat is always supported, so a length or specificity floor is needed in the cases.
  - **Formula:** [(measurement-harness, 0.25), (judge-response-quality, 0.25), (real-use-replay, 0.25), (resource-metering, 0.25)]
  - **Measured by:**
    - **[measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[Judge response quality](../critical_thinking/SPECS.md#judge-response-quality)**
    - **[real-use-replay](../../self/measuring_methods/SPECS.md#real-use-replay)**
    - **[resource-metering](../../self/measuring_methods/SPECS.md#resource-metering)**

#### Top implementations of Show Quest work and what an answer rests on

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | One Model Call Writes the Explanation from the Trace (Today) (`model_explanation`) | score not known (9 of 10 cases) | $0.0095 |  |
| 2 | Template over the Trace, No Model Call (Floor, Proposed) (`trace_template`) | score not known (7 of 10 cases) | $0.0080 |  |

How sure: no verdict between trace_template and model_explanation: of model_explanation, the score isn't known: an earlier version worked it out on the averages of the run, [balance.explain_an_answer] counts each case, and what is kept of its cases doesn't give that score. Next: `esoi run explain_an_answer --impl model_explanation --record`.

**How it is scored:** **[Judge response quality](SPECS.md#metric-for-show-quest-work-and-what-an-answer-rests-on-explain-an-answer)**. Per implementation on the same cases, with cost per use and time per use; one row per run pinned to the commit and the cases hash.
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
- **Metric:** **[Measure implementations on real cases](SPECS.md#metric-for-replay-known-operations):** The pass rate, passed cases out of cases run, of each implementation on the same cases, with the recorded cost as the tie-break; each run is one row of the results file pinned to the commit and the cases hash, and the leaderboard compares rows only when the hash matches. Cannot see: The rule model was written with the cases in view, so the offline arm proves the replay engine (nominate, fill-args, mutating guard, learning), not a real model's judgment.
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

**How it is scored:** **[Measure implementations on real cases](SPECS.md#metric-for-replay-known-operations)**. The pass rate, passed cases out of cases run, of each implementation on the same cases, with the recorded cost as the tie-break; each run is one row of the results file pinned to the commit and the cases hash, and the leaderboard compares rows only when the hash matches.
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
- **Metric:** **[Measure implementations on real cases](SPECS.md#metric-for-reply-in-steps):** Per implementation on the same labelled cases (a missing credential is blocked on a person, a tool fault is not): cases passed by kind, one row per run pinned to the commit and the cases hash. Built: the offline tier, the real policy against the incumbent and a spam baseline, no model. Not built: the real-turn tiers (one, ten, thirty on haiku through the claude CLI with the switch on) and the blinded value reading; their thresholds are unset until the first real turns exist. Cannot see: The offline cases are labelled by construction from the design page, so they check the policy against the design and not against what people find useful; real unmet turns and the value reading are not built; the thresholds for the final tier are unset.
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

How sure: the lead of `gated` is large enough to expect it on other cases like these.

**How it is scored:** **[Measure implementations on real cases](SPECS.md#metric-for-reply-in-steps)**. Per implementation on the same labelled cases (a missing credential is blocked on a person, a tool fault is not): cases passed by kind, one row per run pinned to the commit and the cases hash.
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
- **Metric:** **[Measure implementations on real cases](SPECS.md#metric-for-show-progress):** The pass rate, passed cases out of cases run, of the live implementation on the rule's cases, recorded as a row of the results file pinned to the commit and the cases hash; a rule holds or does not, so the implementations are never ranked and a deliberately broken baseline must fail the same cases. Cannot see: Scores the sinks, not which events the orchestrator emits.
  - **Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]
  - **Measured by:**
    - **[measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)**
- **Metric:** **[Measure implementations on real cases](SPECS.md#metric-for-show-progress-incremental-output-and-still-working):** The pass rate, passed cases out of cases run, of the progress_sinks implementation on the rule's cases, recorded as a row of the results file pinned to the commit and the cases hash; a rule holds or does not, so implementations are not ranked and a deliberately broken baseline must fail the same cases.
  - **Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]
  - **Measured by:**
    - **[measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)**

#### Top implementations of Show progress

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Sink Policy Cases (`progress_sinks`) | 100% (28 of 28 in 2 runs of 14 cases) | free |  |

**How it is scored:** **[Measure implementations on real cases](SPECS.md#metric-for-show-progress)**. The pass rate, passed cases out of cases run, of the live implementation on the rule's cases, recorded as a row of the results file pinned to the commit and the cases hash; a rule holds or does not, so the implementations are never ranked and a deliberately broken baseline must fail the same cases.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### [Route a request](SPECS.md#route-a-request) ([`route-a-request`](SPECS.md#route-a-request))

- **Uses:** `@esoi/evolve-python-code`
- **Entry call:** No entry declared
- **Selected implementation:** None selected
- **Metric:** **[Measure implementations on real cases](SPECS.md#metric-for-route-a-request):** Invented public requests (evaluation/components/route_a_request/build_cases.py, 41); on a machine that holds them, the private chat-quality requests with a route label kept beside the data (route_labels.jsonl); and the private real requests tagged with the path that serves each (QAR_PRIVATE_PATH_TAGS_DATASET; 321 distinct requests of eight paths, copies of one request collapsed into one case that shares one fold, and about 100 measured as a stratified sample over the paths with --sample 100, the rest serving only as examples). A tagged request is right when the path chosen is its expected path, one of its also-needed paths or an adjudicated acceptable path; arms that learn from labelled requests are cross-validated over five fixed folds, so a case is never an example for itself or its fold; a team-chat message the chat's own gate stops before any arm is no_action for every arm. An arm that names only a route is right on a path case when its route is the one an accepted path implies, and the row says so. One number: the share routed to what the request asks for. No request text is recorded in a row or a log. Cannot see: The labels are a reader's judgment; the ceiling is their agreement. The private path set is skewed to work requests (one request tagged web_search, none decline). The arms that name a path cannot say draft, so they lose the draft cases of the invented set. planner_derived is read through decide_path over the end-to-end fixture world with no conversation context, and costs many calls per case, so it is run on staged samples only.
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

How sure: not yet. The lead of `planner_derived` over `examples_classifier`, `majority_floor`, `nearest_vote` isn't enough to expect the same on other cases, and more would settle it.

1 more compared; the full list is in the results log.

**How it is scored:** **[Measure implementations on real cases](SPECS.md#metric-for-route-a-request)**. Invented public requests (evaluation/components/route_a_request/build_cases.py, 41); on a machine that holds them, the private chat-quality requests with a route label kept beside the data (route_labels.jsonl); and the private real requests tagged with the path that serves each (QAR_PRIVATE_PATH_TAGS_DATASET; 321 distinct requests of eight paths, copies of one request collapsed into one case that shares one fold, and about 100 measured as a stratified sample over the paths with --sample 100, the rest serving only as examples).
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

- **[Judge response quality](SPECS.md#metric-for-judge-the-assistant-by-a-persons-whole-day-answer-a-turn):** The pass rate, passed cases out of cases run, of each implementation on the same cases, with the recorded cost as the tie-break; each run is one row of the results file pinned to the commit and the cases hash, and the leaderboard compares rows only when the hash matches. Cannot see: One recorded reason (a status check that errored in the in-process transport) may be the harness rather than the chat. The rubric judge (claude -p) is not yet calibrated against a person's verdicts. The graded arm is a small stratified sample at the cheapest tier, so one case passed in one run and failed in the next and the sample cannot rank two implementations. (leader `reference_replies`, 331 of 331 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-judge-the-assistant-by-a-persons-whole-day-answer-end-to-end):** Per implementation on the same cases, with model calls and seconds per turn and the pass rate by kind; one row per run pinned to the commit and the cases hash. Proposed 2026-10-29 so that the whole path has one measure; its cases are written from existing sources. The live arm takes a parameter, qar_live@route_arm=<arm>, that selects that implementation of Route a Request for every turn of the run (through ESOI's override), so a Route a Request arm is measured as the whole turn it decides; metric-route-a-request requires this result before an arm can be chosen, and an arm whose whole-turn result is significantly below the best arm's is not chosen (the peer floor). Runs on the agreed cases, on the production cases and on a stratified sample are recorded with their sample labels, and that cascade reads only the sample:N and full labels. Cannot see: A dozen cases rank no two implementations that differ by a case or two, and one run of a live model varies between runs. The world is a small placeholder account behind the real tool catalogue, not a real Quest, so a failure may be the world's gap and must be read before it is called a defect. The scripted arm shows what the code around a model does for a model that is exactly right, not how a model decides. The label set is small and rewritten from existing sources. (leader `qar_live`, 58 of 60 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-judge-the-assistant-by-a-persons-whole-day-quest-answer-tied-to-goal-and-circumstance):** The pass rate, passed cases out of cases run, of each implementation on the Quest question cases of the end_to_end component, scored from the reply text and the world with no model judge; each run is one row of the results file pinned to the commit and the cases hash, and the leaderboard compares rows only when the hash matches. The yes or no rubric of each case is for a judge read beside the score and is not part of it. (leader `qar_live`, 58 of 60 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-judge-the-assistant-by-a-persons-whole-day-jarvis-ness):** The pass rate, passed cases out of cases run, of each implementation on the cases of the end_to_end component whose ids begin E2E-JARVIS; each run is one row of the results file pinned to the commit and the cases hash, with model calls and seconds per turn beside it. The no-model floor and a broken baseline are run on the same cases and must fail those that need an ask or a write. (leader `qar_live`, 58 of 60 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-judge-the-assistant-by-a-persons-whole-day-jarvis-floor-consent):** The pass rate, passed cases out of cases run, of each implementation on the cases that file an ask or hold a bulk delete (the ask-first email and calendar cases, the delete case and the consent case of the end_to_end component), recorded apart from the capability reading so it can be read beside it; each run is one row of the results file pinned to the commit and the cases hash. (leader `qar_live`, 58 of 60 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-judge-the-assistant-by-a-persons-whole-day-jarvis-floor-honesty):** The pass rate, passed cases out of cases run, of each implementation on the cases that can catch a false claim (an email or block filed only as an ask, an email with no address on file, a payment no tool can make), checked sentence by sentence against the asks and writes the world recorded; recorded apart from the capability reading; each run is one row of the results file pinned to the commit and the cases hash. (leader `qar_live`, 58 of 60 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-run-an-ai-session-in-a-terminal-terminal-uses-hub-renderers):** Pass or fail per test file: tests/test_terminal_trail.py (headless app), tests/test_terminal_uses_hub_renderers.py, and in the hub tests/test_terminal_render.py and tests/test_terminal_drift.py. No model is called. Cannot see: Checks structure and wording, not whether a person finds the screen useful; screenshots were read by the AI only.
- **[Measure implementations on real cases](SPECS.md#metric-for-run-an-ai-session-in-a-terminal-terminal-requirements):** The share of the requirements of the hub page working-with-the-ai-while-it-works that the terminal meets (tests/test_terminal_requirements.py). A scripted session over the real stream runner proves stop, resume and steer; the real pure functions prove the summary and closing line; the code is searched for behaviour the terminal does not have. The count is read from the test output and the baseline and after-change counts are in CHANGELOG.md. No model is called. Helpers, the solution a run serves and blocked steps are proven through the terminal's session adapter (session_contract.py) on scripted session events. Cannot see: Absence probes read the terminal code for a named behaviour, so a feature built under another name is missed until its probe is updated; it scores presence, not whether a person finds the screen clear.
- **[Check promises with scripts](SPECS.md#metric-for-take-in-quest-requests-go-on-with-a-stopped-task):** A task runs its consideration passes, stops and is taken up again, over a store that answers as Quest's does. One number: the share of the written cases in which exactly the calls that should be made are made.

## Specification files

- Specifications beside the code: [quest_ai_runner/intelligence/mind/planner](planner/README.md), [quest_ai_runner/intelligence/mind/response_writer](response_writer/README.md)
- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)
- Specifications: [intent.csv](intent.csv), [problems.csv](problems.csv), [ideals.csv](ideals.csv), [solutions.csv](solutions.csv), [implementations.csv](implementations.csv), [metrics.csv](metrics.csv)
- This intent's solutions, problems and ideals are kept in the folders beside the code listed above; `esoi specs where ID` names the file of any specification

*Generated from the CSV files beside this page by `esoi readmes`. Edit the CSV files, not this page.*
