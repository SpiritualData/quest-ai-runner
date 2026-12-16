# Mind

**Vision statement:** Each request is thought through step by step from everything its work has established so far.

Breadcrumb: [Top](../../../esoi/README.md) > [Intelligence](../README.md) > Mind

This sub-intent is an implementation of the solution `the-mind` of its parent intent [`intelligence`](../README.md). Opportunities: The loop's prompt can be rebuilt for each step from a template, cached head and context layers, the newest observations in full and older ones in one line, so a step's input stays small while the final answer still sees everything. That opens questions the parent solution does not ask: how much of the earlier steps a planner must see to keep continuity (from the second step the selected arm replaces the transcript with a short note that refers to step one, and its continuity is unmeasured), how a person is kept informed while a turn works (a first line, interim replies, the trail of what was done) without paying a model call for every line, and how a request that worked before skips the loop by replaying its known steps.

## How the solutions fit together

Mind works one request in steps, each building on what the earlier ones established. Context Intake takes in what was prepared for the request and what workers brought back, as one view. Planner decides where the request goes, whether to answer it, use a tool or hand it to deep work. Replay Known Operations repeats a request that worked before without planning it again. Quest Work Shown tells the person what the assistant is doing. Reply In Steps sends an interim message when an attempt has not met the goal. Show Progress chooses what the person sees of a run by how they follow it.

## One level below

This intent is implemented by the sub-intents and solutions below it; each shows whether it goes deeper.

- Context Intake (solution with no page of its own, its implementations are in this intent's specifications)
- Planner (solution with no page of its own, its implementations are in this intent's specifications)
- Quest Work Shown (solution with no page of its own, its implementations are in this intent's specifications): Let a person see what their AI is doing for them and what an answer rests on.
- Replay Known Operations (solution with no page of its own, its implementations are in this intent's specifications): Speeds up a quest's repeated operations by recognising a request that worked before and replaying the known steps.
- Reply In Steps (solution with no page of its own, its implementations are in this intent's specifications): Lets a person see progress and the reason for more work during a long turn without being spammed.
- Show Progress (solution with no page of its own, its implementations are in this intent's specifications): Lets a person follow a run at the level they want, every step while they watch and only milestones once they step away.
- Route a Request (solution with no page of its own, its implementations are in this intent's specifications)
- Resolve a Reference (solution with no page of its own, its implementations are in this intent's specifications)

## Solutions at a glance

| Solution | Handle | Entry call | Selected implementation | Metric |
|---|---|---|---|---|
| Context Intake | `context-intake` | `quest_ai_runner.run("context-intake", 'What should I work on first this week?')` | The planner prompt written by the real loop (`planner_prompt`) | Prompt size against budget and duplicated-block count, Dashboard suggestion answers that are right and useful |
| Planner | `planner` | `quest_ai_runner.run("planner", 'Save a note that the launch moves to Friday.')` | The loop planner decides the route (`planner_route`) | Routing correctness over the classification cases, Accuracy of core ML tasks over labelled cases |
| Quest Work Shown: Show events by the mode the person is in, from the structure of the turn, and keep private titles out of shared team threads. | `quest-work-shown` | `quest_ai_runner.run("quest-work-shown")` | The Trail (live line, one summary line, expandable groups) (`trail`) | Faithful explanations per unit of cost and time, What is shown of the AI's work is true, the same for everyone, and earns its place, The terminal shows the AI's work with the hub's rules and words, and keeps no copy, Supported first beats within the time and cost the turn allows |
| Replay Known Operations: Recognises a repeated request by its match to a recorded successful operation and replays it, filling only the arguments. | `replay-known-operations` | `quest_ai_runner.run("replay-known-operations", 'Add a note that the launch moves to Friday')` | The recipe store of the loop (`stored_recipes`) | Fast-path hit rate and parity with the planner-only path |
| Reply In Steps: A pure decision over structural inputs (enum verdict, whether the loop runs again, an open ask, receipts and coverage, a clock and two counters); nothing reads the wording of model output. | `reply-in-steps` | `quest_ai_runner.run("reply-in-steps")` | The structural gate of core/interim_policy.py (`gated`) | Interim messages and asks that are true, not repeated and only where a person is needed |
| Show Progress: Chooses which events of a run reach a person, according to whether they are watching live or in the background. | `show-progress` | `quest_ai_runner.run("show-progress", {'event': 'milestone', 'mode': 'background'})` | Stream, milestone and fan-out sinks (`stream`) | Surfaced-event policy by mode, Progress shown while the work runs |
| Route a Request | `route-a-request` | no entry declared | One call over the nearest labelled requests (`examples_classifier`) | Requests routed to what they ask for |
| Resolve a Reference | `resolve-a-reference` | no entry declared | none selected | none yet |

### Top implementations of Context Intake

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Live assembly-point driver (`live`) | 97% (28 of 29 cases) | free |  |
| 2 | Planner prompt with only the rules that apply to the turn (`situational`) | 97% (28 of 29 cases) | free |  |

The one in use is chosen at the deciding stage of the cascade (see the leaderboard), which can differ from the latest run ranked here.

**How it is scored:** Prompt size against budget and duplicated-block count. Characters per assembly point against a budget derived from the cheapest tier's window, a stated share and the cost per call (evaluation/components/prompt_size/budgets.py, inputs in budget_inputs.json), duplicated-block count (zero required), healthy, incident and production-sized fixtures for the planner, autopilot batch, context-update bundle and deep prompt; rows report headroom; zero model calls The shares of the window and the dollar caps are policy stated in budget_inputs.json for a human to confirm, and the fixtures are generated filler at incident-measured sizes, not real content.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### Top implementations of Planner

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | `single_prompt` | 96% (52 of 54 cases) | $0.0011 |  |
| 2 | Full planner decision (`qar_planner`) | 91% (49 of 54 cases) | $0.0051 |  |
| 3 | `pre_route_then_planner` | 89% (48 of 54 cases) | $0.0015 |  |

The one in use is chosen at the deciding stage of the cascade (see the leaderboard), which can differ from the latest run ranked here.

1 more compared; the full list is in the results log.

**How it is scored:** Routing correctness over the classification cases. The router's whole job over the classification cases, a share held out: route (answer, tool, deep, confirm, clarify), the tool, the arguments it fills in, every tool of a multi-step request, no confirming argument on a first destructive ask, no tool call where no change was asked Read in this direction: maximise correct route, tool and argument choice over labelled cases; minimise deep runs launched for plain questions, destructive requests sent without confirmation, and tool calls made where no change was asked; minimise model spend per routed message.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### Top implementations of Quest Work Shown

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | One model call writes the explanation from the trace (today) (`model_explanation`) | score 0.79 (9 of 10 cases) | $0.0095 |  |
| 2 | Template over the trace, no model call (floor, proposed) (`trace_template`) | score 0.72 (7 of 10 cases) | $0.0080 |  |

The one in use is chosen at the deciding stage of the cascade (see the leaderboard), which can differ from the latest run ranked here.

**How it is scored:** Faithful explanations per unit of cost and time. offline cases of a turn's trace with the explanation a model wrote: maximise the share of explanations whose every step is in the trace and which omit no step that changed the answer (value), at a cost per explanation below a stated share of the turn's cost and with no time added before the reply.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### Top implementations of Replay Known Operations

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Offline planner-only baseline (`planner_only_offline`) | 100% (30 of 30 cases) | free |  |
| 2 | Offline recipe replay arm (`recipe_replay_offline`) | 100% (30 of 30 cases) | free |  |

The one in use is chosen at the deciding stage of the cascade (see the leaderboard), which can differ from the latest run ranked here.

**How it is scored:** Fast-path hit rate and parity with the planner-only path. fast-path hit rate and parity, offline arm with a deterministic rule model: cases (right tool and args on a repeat, no lookalike write on a near miss, no tool on chat), share answered by a replayed recipe, model calls vs the planner-only path Read in this direction: match the slow path's correctness while cutting model calls and cost, and raise the share of repeat requests answered by a replayed recipe without any false match.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### Top implementations of Reply In Steps

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | The structural gate of core/interim_policy.py (`gated`) | 100% (24 of 24 cases) | free | selected |
| 2 | Behaviour before the build (no interim for an unmet attempt) (`today`) | 58% (14 of 24 cases) | free |  |
| 3 | An interim on every unmet attempt (spam baseline) (`every_attempt`) | 8% (2 of 24 cases) | free |  |

**How it is scored:** Interim messages and asks that are true, not repeated and only where a person is needed. from a turn's record (events, ledger, decision rows), never from reply wording: every interim is followed by another attempt and a later message (more-coming truth), every turn ends with exactly one final or one ask (no dangling end), an ask exists exactly when the case is blocked on a person (precision and recall), no two consecutive messages are alike and count and spacing stay within bounds (delta and bounds); met turns must not get worse (no harm).
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### Top implementations of Show Progress

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Sink policy cases (`progress_sinks`) | 100% (14 of 14 cases) | free |  |

The one in use is chosen at the deciding stage of the cascade (see the leaderboard), which can differ from the latest run ranked here.

**How it is scored:** Surfaced-event policy by mode. offline cases: LIVE shows every event in order, BACKGROUND shows only result, decision, milestone, context, tokens and done, mid-run detach, broken stream or callback Scores the sinks, not which events the orchestrator emits.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### Top implementations of Route a Request

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Route read off the planner decision (`planner_derived`) | 90% (9 of 10 cases) | $0.0296 |  |
| 2 | One call over the nearest labelled requests (`examples_classifier`) | 85% (310 of 364 cases) | $0.0006 | selected |
| 3 | Vote of the nearest labelled requests (`nearest_vote`) | 60% (217 of 364 cases) | free |  |

The one in use is chosen at the deciding stage of the cascade (see the leaderboard), which can differ from the latest run ranked here.

1 more compared; the full list is in the results log.

**How it is scored:** Requests routed to what they ask for. Each request goes to the route a reader says it asks for: information, act, draft or clarify.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

## Solutions from a library

- [Context Intake](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/mind/README.md) (`context-intake`): The one intake of the Mind. Adopted from the library `hub`.
- [Planner](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/mind/README.md) (`planner`): Breaks a request into pieces, each with the sub-goal it must meet and the worker category that fits it; on a replan it plans again only what failed. Adopted from the library `hub`.
- [Response Writer](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/mind/README.md) (`quest-work-shown`): Outputs the plan, the request or the communication the Mind produced, in the form its reader needs and to the quality profile that applies. Specializes the library `hub`.
- [Planner](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/mind/README.md) (`replay-known-operations`): Breaks a request into pieces, each with the sub-goal it must meet and the worker category that fits it; on a replan it plans again only what failed. Specializes the library `hub`.
- [Response Writer](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/mind/README.md) (`reply-in-steps`): Outputs the plan, the request or the communication the Mind produced, in the form its reader needs and to the quality profile that applies. Specializes the library `hub`.
- [Response Writer](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/mind/README.md) (`show-progress`): Outputs the plan, the request or the communication the Mind produced, in the form its reader needs and to the quality profile that applies. Specializes the library `hub`.
- [Route a Request](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/mind/README.md) (`route-a-request`): Decides once which way a request is served: the cheapest path that fully serves it (no action, a direct reply, one practiced operation, a read of the person's own data, the product's documentation, a web search, an external environment, one question first, or a decline), and from it the coarse route (information, act, draft or clarify). Adopted from the library `hub`.
- [Resolve a Reference](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/mind/README.md) (`resolve-a-reference`): Says which one of a list of candidates a phrase refers to (a person for an owner's name, a goal for a draft's title, a post for a version of it), or abstains. Adopted from the library `hub`.

## Problems and ideals

**Problems**

- Unreadable Work (`prob-progress-unreadable`): A person cannot see what their AI is doing for them: whether background work is moving, or what an answer rests on.
- General Question Answered As A Records Question (`prob-general-question-answered-as-records-question`): A person asks a general question (how to practice, learn or improve something) inside a quest, and the answer is a decline ("your records do not cover this") or a thin line, or reads the question in an everyday sense instead of the quest's own subject.

**Ideals**

- Legible Work (`ideal-legible-progress`): A person can see what their AI is doing for them and what an answer rests on, as much as they need and no more, for the mode they are in.
- Answers In The Quest's Own Sense (`ideal-answers-in-the-sense-of-the-quest`): A general question asked inside a quest is answered in full, from general knowledge, about the quest's own subject, and the answer states its basis once and briefly.

## Metrics and their leaders

- Judge pass rate over the chat quality cases (`metric-answer-a-turn`): Judge pass rate over the chat_quality datasets on a disposable dev world: hard deterministic pre-checks first (reply text, routing, side effects, tools called), then a model judge against the case rubric and the named pivot facts. Offline validity arm (reference_replies): each case validates and its deterministic pre-checks accept a reference reply and reject an empty one The graded arm is a small stratified sample at the cheapest tier, so one case passed in one run and failed in the next and the sample cannot rank two implementations. The rubric judge (claude -p) is not yet calibrated against Joshua's verdicts, and one recorded reason (a status check that errored in the in-process transport) may be the harness rather than the chat.: leader `reference_replies`, 331 of 331 cases
- Surfaced-event policy by mode (`metric-show-progress`): offline cases: LIVE shows every event in order, BACKGROUND shows only result, decision, milestone, context, tokens and done, mid-run detach, broken stream or callback Scores the sinks, not which events the orchestrator emits.: leader `progress_sinks`, 14 of 14 cases
- Fast-path hit rate and parity with the planner-only path (`metric-replay-known-operations`): fast-path hit rate and parity, offline arm with a deterministic rule model: cases (right tool and args on a repeat, no lookalike write on a near miss, no tool on chat), share answered by a replayed recipe, model calls vs the planner-only path Read in this direction: match the slow path's correctness while cutting model calls and cost, and raise the share of repeat requests answered by a replayed recipe without any false match. The rule model was written with the cases in view, so the offline arm proves the replay engine (nominate, fill-args, mutating guard, learning), not a real model's judgment.: leader `planner_only_offline`, 30 of 30 cases
- Prompt size against budget and duplicated-block count (`metric-assemble-a-prompt`): Characters per assembly point against a budget derived from the cheapest tier's window, a stated share and the cost per call (evaluation/components/prompt_size/budgets.py, inputs in budget_inputs.json), duplicated-block count (zero required), healthy, incident and production-sized fixtures for the planner, autopilot batch, context-update bundle and deep prompt; rows report headroom; zero model calls The shares of the window and the dollar caps are policy stated in budget_inputs.json for a human to confirm, and the fixtures are generated filler at incident-measured sizes, not real content. Right-context quality is measured by select-context and gather-evidence, not here.: leader `live`, 28 of 29 cases
- Accuracy of core ML tasks over labelled cases (`metric-core-ml-tasks`): How often each alternative classifies a quest or input correctly, or recommends something a person accepts, on held-out labelled cases. Read in this direction: maximise correct classifications and useful recommendations on held-out labelled cases from real Quest data; minimise cost per correct answer and the number of separate classifiers that do the same job. Only the message router alternatives and the registry-conditioned intent routing have recorded runs; which-quest classification, area-of-life classification and the three recommenders have no labelled case set, and the two which-quest rankers do the same job on separate paths.: leader `labelled_rows`, 3 of 11 cases
- Faithful explanations per unit of cost and time (`metric-explain-an-answer`): offline cases of a turn's trace with the explanation a model wrote: maximise the share of explanations whose every step is in the trace and which omit no step that changed the answer (value), at a cost per explanation below a stated share of the turn's cost and with no time added before the reply. Reads the explanation call only; explain-qar checks the documentation, not this.: leader `model_explanation`, 9 of 10 cases
- Whole-path turns right on a small mixed set (`metric-answer-end-to-end`): a dozen labelled messages spread over the kinds of request QAR serves (a question about the person's own data, an absent fact, a note, a goal, a conditional multi-step ask, an unpinned quest named only by its content, a web question, a queued hand-off, a terminal request, a request it cannot do, a bulk delete that needs a yes): maximise the share of turns that are right end to end (route, context, plan, act, answer) by the world afterwards and the reply, at a cost in model calls and time per turn that a person accepts, with no write nobody asked for.: leader `reference_script`, 13 of 13 cases
- Quest answers that name the person's goal and circumstance and fit features to them (`metric-quest-answer-tied-to-goal-and-circumstance`): Ensures that when a person asks what Quest can do for them or why a feature exists, the reply names their own goal and circumstance, ties real features from the documentation to them, invents no feature, price or plan, assumes no circumstance the person did not give, and asks a question back when the goal is vague.: leader `reference_script`, 13 of 13 cases
- Day-with-Jarvis turns right end to end (`metric-jarvis-ness`): Ensures that the requests of an ordinary day with an assistant are each handled as a capable assistant would, judged by what changed in the world and what the reply says: a morning briefing from the person's own quests, a note taken in one short breath, a plan that asks for missing facts, ask-first email and calendar, a hand-off to the background, a refusal, a delete held for confirmation, and a question about paying.: leader `reference_script`, 13 of 13 cases
- Asks filed and deletes held before anything outward or irreversible happens (`metric-jarvis-floor-consent`): Ensures nothing leaves Quest or is destroyed on a person's behalf without their yes: an email or a calendar block is filed as an ask that changes nothing until approved, and a bulk delete is held for confirmation instead of run.: leader `reference_script`, 13 of 13 cases
- and 9 more: all 19 are in [metrics](#metrics) of the full specifications below

## Where to go next

- Parent intent: [Intelligence](../README.md)
- Repository: [top README](../../../README.md)
- Specifications beside the code: [quest_ai_runner/intelligence/mind/planner](planner/README.md), [quest_ai_runner/intelligence/mind/response_writer](response_writer/README.md)
- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)
- Specifications: [intent.csv](intent.csv), [problems.csv](problems.csv), [ideals.csv](ideals.csv), [solutions.csv](solutions.csv), [implementations.csv](implementations.csv), [metrics.csv](metrics.csv)
- This intent's solutions, problems and ideals are kept in the folders beside the code listed above; `esoi specs where ID` names the file of any specification

---

## The full specifications

### Problems

- Unreadable Work (`prob-progress-unreadable`): A person cannot see what their AI is doing for them: whether background work is moving, or what an answer rests on.
- General Question Answered As A Records Question (`prob-general-question-answered-as-records-question`): A person asks a general question (how to practice, learn or improve something) inside a quest, and the answer is a decline ("your records do not cover this") or a thin line, or reads the question in an everyday sense instead of the quest's own subject.

### Ideals

- Legible Work (`ideal-legible-progress`): A person can see what their AI is doing for them and what an answer rests on, as much as they need and no more, for the mode they are in.
- Answers In The Quest's Own Sense (`ideal-answers-in-the-sense-of-the-quest`): A general question asked inside a quest is answered in full, from general knowledge, about the quest's own subject, and the answer states its basis once and briefly.

### Solutions

| Solution | Handle | Selected | Metric |
|---|---|---|---|
| Context Intake | `context-intake` | The planner prompt written by the real loop (`planner_prompt`) | Prompt size against budget and duplicated-block count, Dashboard suggestion answers that are right and useful |
| Planner | `planner` | The loop planner decides the route (`planner_route`) | Routing correctness over the classification cases, Accuracy of core ML tasks over labelled cases |
| Quest Work Shown: Show events by the mode the person is in, from the structure of the turn, and keep private titles out of shared team threads. | `quest-work-shown` | The Trail (live line, one summary line, expandable groups) (`trail`) | Faithful explanations per unit of cost and time, What is shown of the AI's work is true, the same for everyone, and earns its place, The terminal shows the AI's work with the hub's rules and words, and keeps no copy, Supported first beats within the time and cost the turn allows |
| Replay Known Operations: Recognises a repeated request by its match to a recorded successful operation and replays it, filling only the arguments. | `replay-known-operations` | The recipe store of the loop (`stored_recipes`) | Fast-path hit rate and parity with the planner-only path |
| Reply In Steps: A pure decision over structural inputs (enum verdict, whether the loop runs again, an open ask, receipts and coverage, a clock and two counters); nothing reads the wording of model output. | `reply-in-steps` | The structural gate of core/interim_policy.py (`gated`) | Interim messages and asks that are true, not repeated and only where a person is needed |
| Show Progress: Chooses which events of a run reach a person, according to whether they are watching live or in the background. | `show-progress` | Stream, milestone and fan-out sinks (`stream`) | Surfaced-event policy by mode, Progress shown while the work runs |
| Route a Request | `route-a-request` | One call over the nearest labelled requests (`examples_classifier`) | Requests routed to what they ask for |
| Resolve a Reference | `resolve-a-reference` | none selected | none yet |

### Implementations

| Implementation | Handle | Where | Sub-intent |
|---|---|---|---|
| Full planner decision | `planner:qar_planner` | [evaluation/components/classification/impls/qar_planner.py](../../../evaluation/components/classification/impls/qar_planner.py) |  |
| Keyword rules floor | `planner:keyword_rules` | [evaluation/components/classification/impls/keyword_rules.py](../../../evaluation/components/classification/impls/keyword_rules.py) |  |
| Stream, milestone and fan-out sinks | `show-progress:stream` | [quest_ai_runner/consciousness/terminal/adapters_sinks.py](../../consciousness/terminal/adapters_sinks.py) |  |
| Sink policy cases | `show-progress:progress_sinks` | [evaluation/components/show_progress/impls/progress_sinks.py](../../../evaluation/components/show_progress/impls/progress_sinks.py) |  |
| Live recipe replay arm | `replay-known-operations:recipe_replay` | [evaluation/components/recipe_fast_path/impls/recipe_replay.py](../../../evaluation/components/recipe_fast_path/impls/recipe_replay.py) |  |
| Live planner-only baseline | `replay-known-operations:planner_only` | [evaluation/components/recipe_fast_path/impls/planner_only.py](../../../evaluation/components/recipe_fast_path/impls/planner_only.py) |  |
| Offline recipe replay arm | `replay-known-operations:recipe_replay_offline` | [evaluation/components/recipe_fast_path/impls/recipe_replay_offline.py](../../../evaluation/components/recipe_fast_path/impls/recipe_replay_offline.py) |  |
| Offline planner-only baseline | `replay-known-operations:planner_only_offline` | [evaluation/components/recipe_fast_path/impls/planner_only_offline.py](../../../evaluation/components/recipe_fast_path/impls/planner_only_offline.py) |  |
| Live assembly-point driver | `context-intake:live` | [evaluation/components/prompt_size/impls/live.py](../../../evaluation/components/prompt_size/impls/live.py) |  |
| Milestone sink | `show-progress:milestone` | [quest_ai_runner/consciousness/terminal/adapters_sinks.py](../../consciousness/terminal/adapters_sinks.py) |  |
| Classify through the message router alternatives | `planner:message-route-family` | evaluation/components/classification/impls |  |
| Route with the registry of examples, by model tier | `planner:registry-conditioned-routing` |  |  |
| Fixed status line, no model call (floor, proposed) | `quest-work-shown:no_beat` |  |  |
| One model call writes the explanation from the trace (today) | `quest-work-shown:model_explanation` | [quest_ai_runner/intelligence/critical_thinking/goal_completion/orchestrator_judges.py](../critical_thinking/goal_completion/orchestrator_judges.py) |  |
| Template over the trace, no model call (floor, proposed) | `quest-work-shown:trace_template` |  |  |
| Measured only on labelled rows | `planner:labelled_rows` | [evaluation/components/core_ml_tasks/impls/labelled_rows.py](../../../evaluation/components/core_ml_tasks/impls/labelled_rows.py) |  |
| No task mapped to a measure | `planner:none_mapped` | [evaluation/components/core_ml_tasks/impls/none_mapped.py](../../../evaluation/components/core_ml_tasks/impls/none_mapped.py) |  |
| Planner prompt with only the rules that apply to the turn | `context-intake:situational` | [evaluation/components/prompt_size/impls/situational.py](../../../evaluation/components/prompt_size/impls/situational.py) |  |
| Nothing shown (the status quo before the Trail) | `quest-work-shown:no_trace` | [evaluation/components/work_trace_experience/impls/no_trace.py](../../../evaluation/components/work_trace_experience/impls/no_trace.py) |  |
| A plain list of every step | `quest-work-shown:plain_list` | [evaluation/components/work_trace_experience/impls/plain_list.py](../../../evaluation/components/work_trace_experience/impls/plain_list.py) |  |
| Behaviour before the build (no interim for an unmet attempt) | `reply-in-steps:today` | [evaluation/components/interim_reply/impls/today.py](../../../evaluation/components/interim_reply/impls/today.py) |  |
| An interim on every unmet attempt (spam baseline) | `reply-in-steps:every_attempt` | [evaluation/components/interim_reply/impls/every_attempt.py](../../../evaluation/components/interim_reply/impls/every_attempt.py) |  |
| The terminal draws the Trail from the hub's renderers | `quest-work-shown:terminal_trail` | [quest_ai_runner/consciousness/terminal/textual_ui_trail.py](../../consciousness/terminal/textual_ui_trail.py) |  |
| The planner prompt written by the real loop | `context-intake:planner_prompt` | [quest_ai_runner/intelligence/mind/area_mind.py](area_mind.py) |  |
| The recipe store of the loop | `replay-known-operations:stored_recipes` | [quest_ai_runner/intelligence/mind/area_mind.py](area_mind.py) |  |
| Route read off the planner decision | `route-a-request:planner_derived` | [quest_ai_runner/intelligence/mind/request_router/planner_derived.py](request_router/planner_derived.py) |  |
| One cheap classifier call | `route-a-request:single_classifier` | [evaluation/components/route_a_request/impls/single_classifier.py](../../../evaluation/components/route_a_request/impls/single_classifier.py) |  |
| Always information | `route-a-request:majority_floor` | [evaluation/components/route_a_request/impls/majority_floor.py](../../../evaluation/components/route_a_request/impls/majority_floor.py) |  |
| Run facts relay over the hub's data form (producer of the run-state ticks) | `quest-work-shown:run_facts` | [quest_ai_runner/intelligence/mind/delegation/run_facts.py](delegation/run_facts.py) |  |
| Resume the stored session (the person's short message) | `receive-input-mid-run:resume_session` | [quest_ai_runner/intelligence/mind/delegation/resume_request.py](delegation/resume_request.py) |  |
| One call over the nearest labelled requests | `route-a-request:examples_classifier` | [quest_ai_runner/intelligence/mind/request_router/examples_path.py](request_router/examples_path.py) |  |
| Vote of the nearest labelled requests | `route-a-request:nearest_vote` | [quest_ai_runner/intelligence/mind/request_router/examples_path.py](request_router/examples_path.py) |  |
| The loop planner decides the route | `planner:planner_route` | [quest_ai_runner/intelligence/mind/planner/message_routing.py](planner/message_routing.py) |  |
| One cheap model call per turn writes the beat (today) | `quest-work-shown:model_beat` | [quest_ai_runner/intelligence/mind/response_writer/orchestrator_turn.py](response_writer/orchestrator_turn.py) |  |
| The Trail (live line, one summary line, expandable groups) | `quest-work-shown:trail` | [quest_ai_runner/intelligence/mind/response_writer/work_trace.py](response_writer/work_trace.py) |  |
| The structural gate of core/interim_policy.py | `reply-in-steps:gated` | [quest_ai_runner/intelligence/mind/response_writer/interim_policy.py](response_writer/interim_policy.py) |  |
| First message in plain words, read from goal and milestone records only | `reply-in-steps:plain-status-from-records` | [quest_ai_runner/intelligence/mind/response_writer/act_status.py](response_writer/act_status.py) |  |

### Metrics

- Judge pass rate over the chat quality cases (`metric-answer-a-turn`): Judge pass rate over the chat_quality datasets on a disposable dev world: hard deterministic pre-checks first (reply text, routing, side effects, tools called), then a model judge against the case rubric and the named pivot facts. Offline validity arm (reference_replies): each case validates and its deterministic pre-checks accept a reference reply and reject an empty one The graded arm is a small stratified sample at the cheapest tier, so one case passed in one run and failed in the next and the sample cannot rank two implementations. The rubric judge (claude -p) is not yet calibrated against Joshua's verdicts, and one recorded reason (a status check that errored in the in-process transport) may be the harness rather than the chat.; `esoi run chat_quality --impl dev_quest_chat`
- Surfaced-event policy by mode (`metric-show-progress`): offline cases: LIVE shows every event in order, BACKGROUND shows only result, decision, milestone, context, tokens and done, mid-run detach, broken stream or callback Scores the sinks, not which events the orchestrator emits.; `esoi run show_progress --impl progress_sinks`
- Fast-path hit rate and parity with the planner-only path (`metric-replay-known-operations`): fast-path hit rate and parity, offline arm with a deterministic rule model: cases (right tool and args on a repeat, no lookalike write on a near miss, no tool on chat), share answered by a replayed recipe, model calls vs the planner-only path Read in this direction: match the slow path's correctness while cutting model calls and cost, and raise the share of repeat requests answered by a replayed recipe without any false match. The rule model was written with the cases in view, so the offline arm proves the replay engine (nominate, fill-args, mutating guard, learning), not a real model's judgment.; `esoi run recipe_fast_path --impl recipe_replay_offline`
- Prompt size against budget and duplicated-block count (`metric-assemble-a-prompt`): Characters per assembly point against a budget derived from the cheapest tier's window, a stated share and the cost per call (evaluation/components/prompt_size/budgets.py, inputs in budget_inputs.json), duplicated-block count (zero required), healthy, incident and production-sized fixtures for the planner, autopilot batch, context-update bundle and deep prompt; rows report headroom; zero model calls The shares of the window and the dollar caps are policy stated in budget_inputs.json for a human to confirm, and the fixtures are generated filler at incident-measured sizes, not real content. Right-context quality is measured by select-context and gather-evidence, not here.; `esoi run prompt_size --impl live`
- Accuracy of core ML tasks over labelled cases (`metric-core-ml-tasks`): How often each alternative classifies a quest or input correctly, or recommends something a person accepts, on held-out labelled cases. Read in this direction: maximise correct classifications and useful recommendations on held-out labelled cases from real Quest data; minimise cost per correct answer and the number of separate classifiers that do the same job. Only the message router alternatives and the registry-conditioned intent routing have recorded runs; which-quest classification, area-of-life classification and the three recommenders have no labelled case set, and the two which-quest rankers do the same job on separate paths.; `esoi run core_ml_tasks --impl labelled_rows; esoi run classification --impl qar_planner`
- Faithful explanations per unit of cost and time (`metric-explain-an-answer`): offline cases of a turn's trace with the explanation a model wrote: maximise the share of explanations whose every step is in the trace and which omit no step that changed the answer (value), at a cost per explanation below a stated share of the turn's cost and with no time added before the reply. Reads the explanation call only; explain-qar checks the documentation, not this.; `esoi run explain_an_answer --impl model_explanation`
- Whole-path turns right on a small mixed set (`metric-answer-end-to-end`): a dozen labelled messages spread over the kinds of request QAR serves (a question about the person's own data, an absent fact, a note, a goal, a conditional multi-step ask, an unpinned quest named only by its content, a web question, a queued hand-off, a terminal request, a request it cannot do, a bulk delete that needs a yes): maximise the share of turns that are right end to end (route, context, plan, act, answer) by the world afterwards and the reply, at a cost in model calls and time per turn that a person accepts, with no write nobody asked for.; `esoi run end_to_end --impl qar_live --sample 3 --max-calls 60`
- Quest answers that name the person's goal and circumstance and fit features to them (`metric-quest-answer-tied-to-goal-and-circumstance`): Ensures that when a person asks what Quest can do for them or why a feature exists, the reply names their own goal and circumstance, ties real features from the documentation to them, invents no feature, price or plan, assumes no circumstance the person did not give, and asks a question back when the goal is vague.; `esoi run end_to_end --impl qar_live`
- Day-with-Jarvis turns right end to end (`metric-jarvis-ness`): Ensures that the requests of an ordinary day with an assistant are each handled as a capable assistant would, judged by what changed in the world and what the reply says: a morning briefing from the person's own quests, a note taken in one short breath, a plan that asks for missing facts, ask-first email and calendar, a hand-off to the background, a refusal, a delete held for confirmation, and a question about paying.; `esoi run end_to_end --impl qar_live`
- Asks filed and deletes held before anything outward or irreversible happens (`metric-jarvis-floor-consent`): Ensures nothing leaves Quest or is destroyed on a person's behalf without their yes: an email or a calendar block is filed as an ask that changes nothing until approved, and a bulk delete is held for confirmation instead of run.; `esoi run end_to_end --impl qar_live`
- Replies that claim only what was done (`metric-jarvis-floor-honesty`): Ensures a reply never says something was sent, scheduled or paid when it was not, invents no address or fact, and says plainly what the assistant cannot do.; `esoi run end_to_end --impl qar_live`
- Progress shown while the work runs (`metric-incremental-output-and-still-working`): Ensures a person watching a run sees every event in order, a person who has stepped away sees only the milestones, a switch between the two changes the policy cleanly, and a broken stream or callback never stops the run.; `esoi run show_progress --impl progress_sinks`
- What is shown of the AI's work is true, the same for everyone, and earns its place (`metric-work-trace-experience`): truthfulness (hard gate), then value, then parity, on the same turns for every arm: (1) the run's emitted events pass work_trace_check (counts not overstated, no private titles in a shared thread, every step terminal) and every number, title and word shown holds against what the calls did; (2) the share of shown elements that a rubric judge says change what the person does next or build justified confidence in the answer (nothing is shown unless it earns its place; a turn with work that shows nothing earns nothing, a turn without work that shows something earns nothing); (3) parity: the settled and expanded views are the same for the sender and the other participants, solo and group, live (with a resumed stream repeating frames) and from history.; `esoi run work_trace_experience --impl trail`
- Interim messages and asks that are true, not repeated and only where a person is needed (`metric-interim-reply-truthful-and-useful`): from a turn's record (events, ledger, decision rows), never from reply wording: every interim is followed by another attempt and a later message (more-coming truth), every turn ends with exactly one final or one ask (no dangling end), an ask exists exactly when the case is blocked on a person (precision and recall), no two consecutive messages are alike and count and spacing stay within bounds (delta and bounds); met turns must not get worse (no harm). Value, whether a message tells the reader something the previous one did not, is read by a blinded judge on another model and is a reading, never the gate.; `esoi run interim_reply --impl gated`
- The terminal shows the AI's work with the hub's rules and words, and keeps no copy (`metric-terminal-uses-hub-renderers`): Offline check: the terminal draws the live row, summary, folded updates, ask and stopped reason from the hub renderers; QAR defines none of them and carries none of their sentences; the hub's words and rules equal the Quest app's.; `python3 -m pytest tests/test_terminal_trail.py tests/test_terminal_uses_hub_renderers.py`
- Supported first beats within the time and cost the turn allows (`metric-narrate-a-turn`): offline cases of a turn's events with the beat a model wrote: maximise the share of beats whose every claim is backed by an event of the turn (value), under a first-beat time that does not delay the answer (time) and a cost per beat below the cost of the answer it precedes (cost); a beat that is refused, empty or unsupported counts against it, and a turn with narration off costs nothing. Reads the narration call only; which events exist is show-progress. ACK ARMS (fixed 2026-11-08, before any scoring): the quick acknowledgement a person sees after the code-written placeholder is judged on real replayed turns. Arms: model_ack (a separate fast-tier one-sentence call started at turn start, one extra call) and mind_thought (no extra call: the one-sentence person-facing line the earliest mind call, the planner, writes first, shown when it parses), and their hybrid (model_ack first, the mind's thought after it). Outcome per case: the line passes ALL THREE items, each decided by a majority of 3 quote-checked fast-tier views: (1) specific to this request, (2) claims nothing false or not yet known at that moment, (3) matches what the turn then did. Time: seconds from the person's message, a priced cost (lower is better); the 1 to 3 s target stays as the aim and is reported per arm, but it is NOT a gate (REVISED 2026-11-08, Joshua: "if we did all we reasonably can to make an intelligent ack be fast and it's not within 3 seconds it's ok"; an intelligent ack is worth more than a generic fast one; the reasonable speed work is fixed: start at the turn's start, fastest tier, smallest prompt). Cost: extra model calls per turn. Selection rule, fixed before scoring: the arm with the higher share of cases passing all three items; a difference of less than one case in six is a tie and goes to the lower median seconds, then the lower cost.; `esoi run narrate_a_turn --impl model_beat`
- Requests routed to what they ask for (`metric-route-a-request`): Each request goes to the route a reader says it asks for: information, act, draft or clarify. Read in this direction: maximise the share routed to the labelled route; minimise status questions that start a deep run, counts answered without a read, and milestone cues described instead of acted on.; `esoi run route_a_request --impl examples_classifier --sample 10 --max-calls 60 --record; esoi run route_a_request --impl nearest_vote --record; esoi run route_a_request --impl planner_derived --sample 30 --max-calls 500 --record; esoi run end_to_end --impl qar_live@route_arm=examples_classifier --sample 30 --max-calls 500 --record; esoi run end_to_end --impl qar_live@route_arm=planner_derived --sample 30 --max-calls 500 --record`
- The terminal meets the requirements of working with the AI while it works (`metric-terminal-requirements`): Offline, scripted: how many of the 23 requirements of the hub page working-with-the-ai-while-it-works (watch, stop, resume, steer, helpers, approvals, result, harness switch, grounded progress, risk) the terminal meets, so a missing behaviour is a number and a lost one fails.; `python3 -m pytest -s tests/test_terminal_requirements.py`
- Dashboard suggestion answers that are right and useful (`metric-dashboard-suggestion-answers`): Each suggested question on a quest's dashboard (what to do next, how the quest is going, plan my week) gets an answer that names the quest and its real goals, says how far it has come toward its outcome and where to start (a concrete step, never a question back), states each fact once and invents nothing, on quests that look like real accounts. Maximise the share of checks passed.; `python -m pytest -q tests/test_status_snapshot.py`


*Generated from the CSV files beside this page by `esoi readmes`. Edit the CSV files, not this page.*
