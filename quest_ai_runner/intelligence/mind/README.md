# Mind

**Vision statement:** Each request is thought through step by step from everything its work has established so far.

Breadcrumb: [Top](../../../esoi/README.md) > [Intelligence](../README.md) > Mind

This sub-intent is an implementation of the solution `plan-and-respond-to-a-request` of its parent intent [`intelligence`](../README.md).

Opportunities: The loop's prompt can be rebuilt for each step from a template, cached head and context layers, the newest observations in full and older ones in one line, so a step's input stays small while the final answer still sees everything. That opens questions the parent solution does not ask: how much of the earlier steps a planner must see to keep continuity (from the second step the selected arm replaces the transcript with a short note that refers to step one, and its continuity is unmeasured), how a person is kept informed while a turn works (a first line, interim replies, the trail of what was done) without paying a model call for every line, and how a request that worked before skips the loop by replaying its known steps.

## How the solutions fit together

Mind works one request in steps, each building on what the earlier ones established. Context Intake takes in what was prepared for the request and what workers brought back, as one view. Planner decides where the request goes, whether to answer it, use a tool or hand it to deep work. Replay Known Operations repeats a request that worked before without planning it again. Quest Work Shown tells the person what the assistant is doing. Reply In Steps sends an interim message when an attempt has not met the goal. Show Progress chooses what the person sees of a run by how they follow it.

## Code view

Each solution as a function call: inputs by position, parameters by name, outputs on the left.

```python
shown_work = quest_work_shown(turn_events, person_mode=person_mode, first_beat_length=first_beat_length)
send_decision, interim_payload = reply_in_steps(attempt_state, max_interims_per_turn=max_interims_per_turn, min_seconds_between_interims=min_seconds_between_interims)
no_return = show_progress(progress_event, current_mode, mode=mode, host_supplied=host_supplied)
```

## Problems and ideals

**Problems**

- **[Unreadable Work](SPECS.md#prob-progress-unreadable):** A person cannot see what their AI is doing for them: whether background work is moving, or what an answer rests on.

**Ideals**

- **[Legible Work](SPECS.md#ideal-legible-progress):** A person can see what their AI is doing for them and what an answer rests on, as much as they need and no more, for the mode they are in.
- **[Answers In The Quest's Own Sense](SPECS.md#ideal-answers-in-the-sense-of-the-quest):** A general question asked inside a quest is answered in full, from general knowledge, about the quest's own subject, and the answer states its basis once and briefly.

## Solutions

### [Show Quest work and what an answer rests on](SPECS.md#quest-work-shown) (`quest-work-shown`)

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
    - **[Judge response quality](../../../esoi/transitional-hub-parts/SPECS.md#judge-response-quality)**
    - **[resource-metering](../../self/measuring_methods/SPECS.md#resource-metering)**
- **Metric:** **[Measure implementations on real cases](SPECS.md#metric-for-show-quest-work-and-what-an-answer-rests-on-work-trace-experience):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.25), (scripted-check, 0.25), (judge-response-quality, 0.25), (real-use-replay, 0.25)]
  - **Measured by:**
    - **[measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)**
    - **[Judge response quality](../../../esoi/transitional-hub-parts/SPECS.md#judge-response-quality)**
    - **[real-use-replay](../../self/measuring_methods/SPECS.md#real-use-replay)**
- **Metric:** **[Measure implementations on real cases](SPECS.md#metric-for-show-quest-work-and-what-an-answer-rests-on-narrate-a-turn):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.25), (judge-response-quality, 0.25), (real-use-replay, 0.25), (resource-metering, 0.25)]
  - **Measured by:**
    - **[measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[Judge response quality](../../../esoi/transitional-hub-parts/SPECS.md#judge-response-quality)**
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

### [Reply in steps](SPECS.md#reply-in-steps) (`reply-in-steps`)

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

### [Show progress](SPECS.md#show-progress) (`show-progress`)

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

## One level below

This intent is implemented by the sub-intents and solutions below it; each shows whether it goes deeper. A link to SPECS.md goes to a solution with no page of its own: its full specification, with its implementations, is there.

- **[Show Quest work and what an answer rests on](SPECS.md#quest-work-shown)**: Let a person see what their AI is doing for them and what an answer rests on.
- **[Reply in steps](SPECS.md#reply-in-steps)**: Lets a person see progress and the reason for more work during a long turn without being spammed.
- **[Show progress](SPECS.md#show-progress)**: Lets a person follow a run at the level they want, every step while they watch and only milestones once they step away.

## Solutions from a library

- [Write the response](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/mind/README.md) (`quest-work-shown`): Outputs the plan, the request or the communication the Mind produced, in the form its reader needs and to the quality profile that applies. Specializes the library `hub`.
- [Write the response](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/mind/README.md) (`reply-in-steps`): Outputs the plan, the request or the communication the Mind produced, in the form its reader needs and to the quality profile that applies. Specializes the library `hub`.
- [Write the response](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/mind/README.md) (`show-progress`): Outputs the plan, the request or the communication the Mind produced, in the form its reader needs and to the quality profile that applies. Specializes the library `hub`.

## Metrics

- **[Measure implementations on real cases](SPECS.md#metric-for-hold-the-assistant-to-what-a-quest-user-meets-in-a-day-answer-a-turn):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use. (leader `reference_replies`, 331 of 331 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-replay-known-operations):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use. (leader `planner_only_offline`, 30 of 30 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-merge-context-into-one-view-assemble-a-prompt):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use. (leader `live`, 28 of 29 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-plan-a-request-into-pieces-core-ml-tasks):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use. (leader `labelled_rows`, 3 of 11 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-hold-the-assistant-to-what-a-quest-user-meets-in-a-day-answer-end-to-end):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use. (leader `reference_script`, 13 of 13 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-hold-the-assistant-to-what-a-quest-user-meets-in-a-day-quest-answer-tied-to-goal-and-circumstance):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use. (leader `reference_script`, 13 of 13 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-hold-the-assistant-to-what-a-quest-user-meets-in-a-day-jarvis-ness):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use. (leader `reference_script`, 13 of 13 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-hold-the-assistant-to-what-a-quest-user-meets-in-a-day-jarvis-floor-consent):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use. (leader `reference_script`, 13 of 13 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-hold-the-assistant-to-what-a-quest-user-meets-in-a-day-jarvis-floor-honesty):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use. (leader `reference_script`, 13 of 13 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-run-an-ai-session-in-a-terminal-terminal-uses-hub-renderers):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
- and 3 more: all 13 are in [SPECS.md](SPECS.md#metrics)

## Specification files

- Specifications beside the code: [quest_ai_runner/intelligence/mind/planner](planner/README.md), [quest_ai_runner/intelligence/mind/response_writer](response_writer/README.md)
- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)
- Specifications: [intent.csv](intent.csv), [problems.csv](problems.csv), [ideals.csv](ideals.csv), [solutions.csv](solutions.csv), [implementations.csv](implementations.csv), [metrics.csv](metrics.csv)
- This intent's solutions, problems and ideals are kept in the folders beside the code listed above; `esoi specs where ID` names the file of any specification

*Generated from the CSV files beside this page by `esoi readmes`. Edit the CSV files, not this page.*
