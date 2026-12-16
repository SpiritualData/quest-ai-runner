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
| Context Intake | `context-intake` | `quest_ai_runner.run("context-intake", 'What should I work on first this week?')` | The planner prompt written by the real loop (`planner_prompt`) | none yet |
| Planner | `planner` | `quest_ai_runner.run("planner", 'Save a note that the launch moves to Friday.')` | The loop planner decides the route (`planner_route`) | none yet |
| Quest Work Shown: Show events by the mode the person is in, from the structure of the turn, and keep private titles out of shared team threads. | `quest-work-shown` | `quest_ai_runner.run("quest-work-shown")` | The Trail (live line, one summary line, expandable groups) (`trail`) | none yet |
| Replay Known Operations: Recognises a repeated request by its match to a recorded successful operation and replays it, filling only the arguments. | `replay-known-operations` | `quest_ai_runner.run("replay-known-operations", 'Add a note that the launch moves to Friday')` | The recipe store of the loop (`stored_recipes`) | none yet |
| Reply In Steps: A pure decision over structural inputs (enum verdict, whether the loop runs again, an open ask, receipts and coverage, a clock and two counters); nothing reads the wording of model output. | `reply-in-steps` | `quest_ai_runner.run("reply-in-steps")` | The structural gate of core/interim_policy.py (`gated`) | none yet |
| Show Progress: Chooses which events of a run reach a person, according to whether they are watching live or in the background. | `show-progress` | `quest_ai_runner.run("show-progress", {'event': 'milestone', 'mode': 'background'})` | Stream, milestone and fan-out sinks (`stream`) | none yet |
| Route a Request | `route-a-request` | no entry declared | One call over the nearest labelled requests (`examples_classifier`) | none yet |
| Resolve a Reference | `resolve-a-reference` | no entry declared | none selected | none yet |

### Top implementations of Context Intake

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Live assembly-point driver (`live`) | 97% (28 of 29 cases) | free |  |
| 2 | Planner prompt with only the rules that apply to the turn (`situational`) | 97% (28 of 29 cases) | free |  |

The one in use is chosen at the deciding stage of the cascade (see the leaderboard), which can differ from the latest run ranked here.

**How it is scored:** Real measurement. Measure every implementation as it is truly used.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### Top implementations of Planner

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | `single_prompt` | 96% (52 of 54 cases) | $0.0011 |  |
| 2 | Full planner decision (`qar_planner`) | 91% (49 of 54 cases) | $0.0051 |  |
| 3 | `pre_route_then_planner` | 89% (48 of 54 cases) | $0.0015 |  |

The one in use is chosen at the deciding stage of the cascade (see the leaderboard), which can differ from the latest run ranked here.

1 more compared; the full list is in the results log.

**How it is scored:** Real measurement. Measure every implementation as it is truly used.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### Top implementations of Quest Work Shown

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | One model call writes the explanation from the trace (today) (`model_explanation`) | score 0.79 (9 of 10 cases) | $0.0095 |  |
| 2 | Template over the trace, no model call (floor, proposed) (`trace_template`) | score 0.72 (7 of 10 cases) | $0.0080 |  |

The one in use is chosen at the deciding stage of the cascade (see the leaderboard), which can differ from the latest run ranked here.

**How it is scored:** Real measurement. Measure every implementation as it is truly used.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### Top implementations of Replay Known Operations

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Offline planner-only baseline (`planner_only_offline`) | 100% (30 of 30 cases) | free |  |
| 2 | Offline recipe replay arm (`recipe_replay_offline`) | 100% (30 of 30 cases) | free |  |

The one in use is chosen at the deciding stage of the cascade (see the leaderboard), which can differ from the latest run ranked here.

**How it is scored:** Real measurement. Measure every implementation as it is truly used.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### Top implementations of Reply In Steps

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | The structural gate of core/interim_policy.py (`gated`) | 100% (24 of 24 cases) | free | selected |
| 2 | Behaviour before the build (no interim for an unmet attempt) (`today`) | 58% (14 of 24 cases) | free |  |
| 3 | An interim on every unmet attempt (spam baseline) (`every_attempt`) | 8% (2 of 24 cases) | free |  |

**How it is scored:** Real measurement. Measure every implementation as it is truly used.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### Top implementations of Show Progress

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Sink policy cases (`progress_sinks`) | 100% (14 of 14 cases) | free |  |

The one in use is chosen at the deciding stage of the cascade (see the leaderboard), which can differ from the latest run ranked here.

**How it is scored:** Real measurement. Measure every implementation as it is truly used.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### Top implementations of Route a Request

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Route read off the planner decision (`planner_derived`) | 90% (9 of 10 cases) | $0.0296 |  |
| 2 | One call over the nearest labelled requests (`examples_classifier`) | 83% (25 of 30 cases) | $0.0005 | selected |
| 3 | Vote of the nearest labelled requests (`nearest_vote`) | 60% (217 of 364 cases) | free |  |

The one in use is chosen at the deciding stage of the cascade (see the leaderboard), which can differ from the latest run ranked here.

1 more compared; the full list is in the results log.

**How it is scored:** Real measurement. Measure every implementation as it is truly used.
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

- Real measurement (`metric-answer-a-turn`): Measure every implementation as it is truly used.: leader `reference_replies`, 331 of 331 cases
- Real measurement (`metric-show-progress`): Measure every implementation as it is truly used.: leader `progress_sinks`, 14 of 14 cases
- Real measurement (`metric-replay-known-operations`): Measure every implementation as it is truly used.: leader `planner_only_offline`, 30 of 30 cases
- Real measurement (`metric-assemble-a-prompt`): Measure every implementation as it is truly used.: leader `live`, 28 of 29 cases
- Real measurement (`metric-core-ml-tasks`): Measure every implementation as it is truly used.: leader `labelled_rows`, 3 of 11 cases
- Real measurement (`metric-explain-an-answer`): Measure every implementation as it is truly used.: leader `model_explanation`, 9 of 10 cases
- Real measurement (`metric-answer-end-to-end`): Measure every implementation as it is truly used.: leader `reference_script`, 13 of 13 cases
- Real measurement (`metric-quest-answer-tied-to-goal-and-circumstance`): Measure every implementation as it is truly used.: leader `reference_script`, 13 of 13 cases
- Real measurement (`metric-jarvis-ness`): Measure every implementation as it is truly used.: leader `reference_script`, 13 of 13 cases
- Real measurement (`metric-jarvis-floor-consent`): Measure every implementation as it is truly used.: leader `reference_script`, 13 of 13 cases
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
| Context Intake | `context-intake` | The planner prompt written by the real loop (`planner_prompt`) | none yet |
| Planner | `planner` | The loop planner decides the route (`planner_route`) | none yet |
| Quest Work Shown: Show events by the mode the person is in, from the structure of the turn, and keep private titles out of shared team threads. | `quest-work-shown` | The Trail (live line, one summary line, expandable groups) (`trail`) | none yet |
| Replay Known Operations: Recognises a repeated request by its match to a recorded successful operation and replays it, filling only the arguments. | `replay-known-operations` | The recipe store of the loop (`stored_recipes`) | none yet |
| Reply In Steps: A pure decision over structural inputs (enum verdict, whether the loop runs again, an open ask, receipts and coverage, a clock and two counters); nothing reads the wording of model output. | `reply-in-steps` | The structural gate of core/interim_policy.py (`gated`) | none yet |
| Show Progress: Chooses which events of a run reach a person, according to whether they are watching live or in the background. | `show-progress` | Stream, milestone and fan-out sinks (`stream`) | none yet |
| Route a Request | `route-a-request` | One call over the nearest labelled requests (`examples_classifier`) | none yet |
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

- Real measurement (`metric-answer-a-turn`): Measure every implementation as it is truly used.; `esoi run chat_quality --impl dev_quest_chat`
- Real measurement (`metric-show-progress`): Measure every implementation as it is truly used.; `esoi run show_progress --impl progress_sinks`
- Real measurement (`metric-replay-known-operations`): Measure every implementation as it is truly used.; `esoi run recipe_fast_path --impl recipe_replay_offline`
- Real measurement (`metric-assemble-a-prompt`): Measure every implementation as it is truly used.; `esoi run prompt_size --impl live`
- Real measurement (`metric-core-ml-tasks`): Measure every implementation as it is truly used.; `esoi run core_ml_tasks --impl labelled_rows; esoi run classification --impl qar_planner`
- Real measurement (`metric-explain-an-answer`): Measure every implementation as it is truly used.; `esoi run explain_an_answer --impl model_explanation`
- Real measurement (`metric-answer-end-to-end`): Measure every implementation as it is truly used.; `esoi run end_to_end --impl qar_live --sample 3 --max-calls 60`
- Real measurement (`metric-quest-answer-tied-to-goal-and-circumstance`): Measure every implementation as it is truly used.; `esoi run end_to_end --impl qar_live`
- Real measurement (`metric-jarvis-ness`): Measure every implementation as it is truly used.; `esoi run end_to_end --impl qar_live`
- Real measurement (`metric-jarvis-floor-consent`): Measure every implementation as it is truly used.; `esoi run end_to_end --impl qar_live`
- Real measurement (`metric-jarvis-floor-honesty`): Measure every implementation as it is truly used.; `esoi run end_to_end --impl qar_live`
- Real measurement (`metric-incremental-output-and-still-working`): Measure every implementation as it is truly used.; `esoi run show_progress --impl progress_sinks`
- Real measurement (`metric-work-trace-experience`): Measure every implementation as it is truly used.; `esoi run work_trace_experience --impl trail`
- Real measurement (`metric-interim-reply-truthful-and-useful`): Measure every implementation as it is truly used.; `esoi run interim_reply --impl gated`
- Real measurement (`metric-terminal-uses-hub-renderers`): Measure every implementation as it is truly used.; `python3 -m pytest tests/test_terminal_trail.py tests/test_terminal_uses_hub_renderers.py`
- Real measurement (`metric-narrate-a-turn`): Measure every implementation as it is truly used.; `esoi run narrate_a_turn --impl model_beat`
- Real measurement (`metric-route-a-request`): Measure every implementation as it is truly used.; `esoi run route_a_request --impl examples_classifier --sample 10 --max-calls 60 --record; esoi run route_a_request --impl nearest_vote --record; esoi run route_a_request --impl planner_derived --sample 30 --max-calls 500 --record; esoi run end_to_end --impl qar_live@route_arm=examples_classifier --sample 30 --max-calls 500 --record; esoi run end_to_end --impl qar_live@route_arm=planner_derived --sample 30 --max-calls 500 --record`
- Real measurement (`metric-terminal-requirements`): Measure every implementation as it is truly used.; `python3 -m pytest -s tests/test_terminal_requirements.py`
- Real measurement (`metric-dashboard-suggestion-answers`): Measure every implementation as it is truly used.; `python -m pytest -q tests/test_status_snapshot.py`


*Generated from the CSV files beside this page by `esoi readmes`. Edit the CSV files, not this page.*
