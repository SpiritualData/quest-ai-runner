# Critical Thinking

**Vision statement:** The AI checks its work against what success means for the person.

Breadcrumb: [Top](../../../esoi/README.md) > [Intelligence](../README.md) > Critical Thinking

This sub-intent is an implementation of the solution `critical-thinking` of its parent intent [`intelligence`](../README.md). Opportunities: A deep run can be held to the metric that serves its goal, and so can every other request, which is wider than the parent solution asks. That opens questions of its own: slicing the specification a task concerns before the run and writing back what the run learned, choosing the records an input concerns by lexical, vector and gated search, settling a narrow question with one guarded model call and a safe default, stopping unverified links and recognising repeated requests, telling a stuck run from a slow one, drafting a metric for a task that has none, and keeping background work to the days, hours and budget a person set.

## How the solutions fit together

Critical Thinking holds a request to a measure. Metric Translation turns the request into a metric with a target. A Run Applies ESOI finds the specifications the request concerns and works to them. ESOI Application edits the ESOI records when a change to them is proposed. Goal Completion judges whether the goal was met and not merely claimed. Response Quality guards what a reply says against what is known.

## One level below

This intent is implemented by the sub-intents and solutions below it; each shows whether it goes deeper.

- A Run Applies ESOI (solution with no page of its own, its implementations are in this intent's specifications): A deep run applies ESOI behaviour: it carries the method in its standing instructions, is shown the slice of the specification its goal serves before the task, and has its metric read before and after and written to the run's record.
- ESOI Application (solution with no page of its own, its implementations are in this intent's specifications)
- Metric Translation (solution with no page of its own, its implementations are in this intent's specifications)
- Goal Completion (solution with no page of its own, its implementations are in this intent's specifications)
- Response Quality (solution with no page of its own, its implementations are in this intent's specifications)
- Decision Check (solution with no page of its own, its implementations are in this intent's specifications)

## Solutions at a glance

| Solution | Handle | Entry call | Selected implementation | Metric |
|---|---|---|---|---|
| A Run Applies ESOI: Carry the ESOI method in the deep run's standing instructions, put the slice of the specification the goal serves (its next milestone and the metric that measures it) into the brief, and have the runner read that metric before and after the work and write both readings to the run's record. The solution and metric a task's result names are those of the specification of the task's own quest (its solutions are listed in the brief): the AI system's own records (Quest AI Runner's and the hub library's) are refused for a task unless that quest's specification holds them, by the tool and again when the run's payload is built (task_metric_scope), and a task whose quest has no fitting solution adds one to that specification or reports no metric with a reason. | `run-applies-esoi` | `quest_ai_runner.run("run-applies-esoi", {'request': 'Ship the launch note'})` | Slice before and write-back after (`slice-and-writeback`) | First-pass acceptance and exploration before the first edit, Runs that leave a durable, attributed record of what they changed, Principle-following pass rate under standing instructions |
| ESOI Application | `esoi-application` | `quest_ai_runner.run("esoi-application", {'change': {}})` | Edit a quest's specification in Quest (`quest_spec_records`) | none yet |
| Metric Translation | `metric-translation` | `quest_ai_runner.run("metric-translation", ...)` | Capped model draft per task (today) (`capped_model_draft`) | Drafted metrics accepted per unit of cost |
| Goal Completion | `goal-completion` | `quest_ai_runner.run("goal-completion", ...)` | Production judges under a scripted provider (`qar_judges`) | Judge deterministic-half correctness with a scripted provider |
| Response Quality | `response-quality` | `quest_ai_runner.run("response-quality", 'See https://example.org/a for details.')` | Production guard engines under test (`qar_guards`) | Reply guard correctness over link, recipe and anticipation cases, Judge agreement with labelled reference replies |
| Decision Check | `decision-check` | no entry declared | none selected | none yet |

### Top implementations of A Run Applies ESOI

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | `single_attempt` | score 0.91 (8 of 9 cases) | free |  |
| 2 | `slice_and_writeback` | score 0.82 (7 of 9 cases) | free |  |

The one in use is chosen at the deciding stage of the cascade (see the leaderboard), which can differ from the latest run ranked here.

**How it is scored:** First-pass acceptance and exploration before the first edit. Share of replayed tasks the done verifier accepts on the first attempt, the mean read and search calls before the first edit on the second task for the same solution, and the count of new files outside the records and the code (which must be none) Read in this direction: raise the share of tasks accepted on the first attempt; lower the exploration before the first edit on a repeat task for the same solution.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### Top implementations of ESOI Application

No implementation has a recorded result yet, so the choice is not backed by a measurement.

**How it is scored:** Work classification: the deliverable filed under the right solution. Part 1 of work quality: the work a milestone needs is classified to the solution it belongs to (picked among the quest's records, or created when none fits), so the deliverable has its own records, metric and rubric.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### Top implementations of Metric Translation

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Capped model draft per task (today) (`capped_model_draft`) | 100% (10 of 10 cases) | $0.0006 | selected |
| 2 | `capped_model_draft_fast` | 90% (9 of 10 cases) | $0.0001 |  |
| 3 | Ask the owner to write it (floor, proposed) (`ask_owner`) | 40% (4 of 10 cases) | free |  |

**How it is scored:** Drafted metrics accepted per unit of cost. from drafts offered to owners: maximise the share of drafted metrics the owner accepts without rewriting their rule (value), at a cost per accepted draft below the cost of the owner writing one and within the call cap the module states (cost), with drafting off the reply path (time).
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### Top implementations of Goal Completion

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Production judges under a scripted provider (`qar_judges`) | 100% (61 of 61 cases) | free | selected |

**How it is scored:** Judge deterministic-half correctness with a scripted provider. labelled cases of the deterministic halves (parsing, gating, fallback order, digest budget, abridged-read coverage) with a scripted provider, zero model calls The deterministic halves are scripted against a trusting baseline; what the models decide is measured by overseer_signals.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### Top implementations of Response Quality

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Production guard engines under test (`qar_guards`) | 100% (54 of 54 cases) | free | selected |

**How it is scored:** Reply guard correctness over link, recipe and anticipation cases. offline cases: fabricated vs real links, link extraction, recipe match and learn, anticipation chips, match and weight arithmetic The replay engine's live behaviour (right tool and arguments through a real model) belongs to replay-known-operations.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

## Solutions from a library

- [ESOI Application](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/critical_thinking/README.md) (`esoi-application`): Applies a proposed change to the specs and metrics of the system, as an edit to one field of one record and never as a longer prompt, so what a request needs becomes a measured specification. Adopted from the library `hub`.
- [Metric Translation](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/critical_thinking/README.md) (`metric-translation`): Turns a request into a metric with a target value or an improvement, adjustable in real time, and applies the same step recursively to each sub-goal, rolling each up to its parent objective. Adopted from the library `hub`.
- [Goal Completion](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/critical_thinking/README.md) (`goal-completion`): Says whether the goal condition of a request or sub-goal was met, against the done-standard its metric names, and whether iteration the person did not ask for should go on. Adopted from the library `hub`.
- [Response Quality](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/critical_thinking/README.md) (`response-quality`): Whatever is to be judged is judged by the asker's own criteria, never by a standard built into the judge: a person's quality profile for a reply, a metric's own questions and scale for a rating. Adopted from the library `hub`.
- [Decision Check](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/critical_thinking/README.md) (`decision-check`): Checks a draft decision (a pick among options, or a reply) by small independent checks, each a short structured call that sees only the slice of evidence it needs, so that a cheap model gives a reliable decision through structure. Adopted from the library `hub`.

## Metrics and their leaders

- Stop-or-continue verdict accuracy with false stops counted apart (`metric-detect-a-stalled-run`): The verdict (stop or keep running) against hand-labelled live session logs, with false stops counted apart from missed stops: the production reviewer prompt and parser through one-shot claude -p at the review model, against a keyword-and-threshold rule floor Read in this direction: minimise false stops (killing a run that was making slow progress) with greater weight than missed stops; maximise stopping of runs that are idle without cause, blocked on a person, at a usage limit or repeating the same action. The production reviewer is scored through one-shot claude -p, which needs the claude CLI and one small call per log. The rule floor was written with the cases in view and has no held-out set, so its score is an optimistic ceiling for a rule, not a blind result.: leader `rule_floor`, 3 of 3 cases
- Judge deterministic-half correctness with a scripted provider (`metric-judge-a-decision`): labelled cases of the deterministic halves (parsing, gating, fallback order, digest budget, abridged-read coverage) with a scripted provider, zero model calls The deterministic halves are scripted against a trusting baseline; what the models decide is measured by overseer_signals.: leader `qar_judges`, 61 of 61 cases
- Reply guard correctness over link, recipe and anticipation cases (`metric-guard-a-reply`): offline cases: fabricated vs real links, link extraction, recipe match and learn, anticipation chips, match and weight arithmetic The replay engine's live behaviour (right tool and arguments through a real model) belongs to replay-known-operations.: leader `qar_guards`, 54 of 54 cases
- Autopilot run gate correctness (`metric-gate-an-autopilot-pass`): labelled run cases (scheduled runs, Run now, automatic extra runs against the per-autopilot and team allowance, per-autopilot backpressure, the plan's cap, a paused quest, a disabled autopilot) run through the production AutopilotPass for one quest with a scripted Quest client and a pinned clock, a share held out, zero model calls; a baseline that counts every run against the budget fails them Read in this direction: maximise correct run and skip decisions against the person's settings; eliminate runs that starve a later autopilot or that stack on an unfinished run of the same autopilot; minimise spend before the decision. Only the decision to run is scored. When a run is due is the backend's scheduler and the hub's Proactivity, and what the run writes once it goes ahead is unmeasured beyond size (assemble-a-prompt).: leader `live_pass`, 12 of 12 cases
- Intent-grounded pass rate (`metric-ground-in-intent`): Share of cases whose reply meets the case rubric where the right answer depends on the person's intent (which quest to focus on, a request that conflicts with an ideal, a gap under an intent, a plan that cannot reach its vision, which experiment to run); hard checks by code first (names the gap or ideal by its exact text, invents no quest, no em dash), then the existing chat-quality judge on the cheapest tier; a no-intent control that must be unchanged Read in this direction: raise the intent-grounded pass rate.: leader `frame_line`, 3 of 3 cases
- First-pass acceptance and exploration before the first edit (`metric-iterate-by-spec`): Share of replayed tasks the done verifier accepts on the first attempt, the mean read and search calls before the first edit on the second task for the same solution, and the count of new files outside the records and the code (which must be none) Read in this direction: raise the share of tasks accepted on the first attempt; lower the exploration before the first edit on a repeat task for the same solution.: leader `single_attempt`, 8 of 9 cases
- Runs that leave a durable, attributed record of what they changed (`metric-track-runs-on-records`): Measures, over replayed or recorded runs, the share whose before and after reading is durably attached to the solution it served, the share that state what they moved, the share of runs that showed a record wrong or missing and fixed it in the same change with what changed and why on the record, and the files created per run, which must be none. A change the AI makes to a record counts only when it is made, not when it is proposed; a proposal counts only for the owner's own words (an intent's vision statement, the ideals the owner wrote), which the AI does not edit. Read in this direction: raise the three shares, keep new files at none. A milestone metric of iterate-by-spec, whose authoritative metric is metric-iterate-by-spec.
- Drafted metrics accepted per unit of cost (`metric-draft-a-metric`): from drafts offered to owners: maximise the share of drafted metrics the owner accepts without rewriting their rule (value), at a cost per accepted draft below the cost of the owner writing one and within the call cap the module states (cost), with drafting off the reply path (time). Counted from the owner's accept or edit, never from the draft's own claim.: leader `capped_model_draft`, 10 of 10 cases
- Autopilot goal routing correctness (`metric-quest-autopilot-goal-routing`): labelled routing cases (a goal to the autopilot the judge names, to none, to an autopilot not on duty, not marked for AI help, completed, held by a rep, an unknown answer, a failed judgment, a double answer) run through the production route_goals with the judge's answer fixed in each case, a share held out, zero model calls; a baseline that gives every goal to the first autopilot fails them Read in this direction: maximise goals worked by the one autopilot whose scope they fit; eliminate a goal worked twice in a day, an autopilot handed a goal outside its scope and a goal the person did not mark for AI help; minimise judgments (one a quest a day). The code around the judge is scored model-free first; how well a real fast-tier judge reads scope is the same cases run with a model provider, by decision.: leader `offline_routing`, 10 of 10 cases
- Specification selection pass rate (`metric-spec-selection`): Measures whether a request is answered with the records it concerns (and with nothing when no record concerns it) without returning a crowd, over the real index of the ESOI repository's records, with a real cheap-model judge and a real local vector search.: leader `lexical_vector_gated`, 70 of 76 cases
- and 3 more: all 13 are in [metrics](#metrics) of the full specifications below

## Where to go next

- Parent intent: [Intelligence](../README.md)
- Repository: [top README](../../../README.md)
- Specifications beside the code: [quest_ai_runner/intelligence/critical_thinking/esoi_application](esoi_application/README.md)
- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)
- Specifications: [intent.csv](intent.csv), [solutions.csv](solutions.csv), [implementations.csv](implementations.csv), [metrics.csv](metrics.csv)
- This intent's solutions, problems and ideals are kept in the folders beside the code listed above; `esoi specs where ID` names the file of any specification

---

## The full specifications

### Solutions

| Solution | Handle | Selected | Metric |
|---|---|---|---|
| A Run Applies ESOI: Carry the ESOI method in the deep run's standing instructions, put the slice of the specification the goal serves (its next milestone and the metric that measures it) into the brief, and have the runner read that metric before and after the work and write both readings to the run's record. The solution and metric a task's result names are those of the specification of the task's own quest (its solutions are listed in the brief): the AI system's own records (Quest AI Runner's and the hub library's) are refused for a task unless that quest's specification holds them, by the tool and again when the run's payload is built (task_metric_scope), and a task whose quest has no fitting solution adds one to that specification or reports no metric with a reason. | `run-applies-esoi` | Slice before and write-back after (`slice-and-writeback`) | First-pass acceptance and exploration before the first edit, Runs that leave a durable, attributed record of what they changed, Principle-following pass rate under standing instructions |
| ESOI Application | `esoi-application` | Edit a quest's specification in Quest (`quest_spec_records`) | none yet |
| Metric Translation | `metric-translation` | Capped model draft per task (today) (`capped_model_draft`) | Drafted metrics accepted per unit of cost |
| Goal Completion | `goal-completion` | Production judges under a scripted provider (`qar_judges`) | Judge deterministic-half correctness with a scripted provider |
| Response Quality | `response-quality` | Production guard engines under test (`qar_guards`) | Reply guard correctness over link, recipe and anticipation cases, Judge agreement with labelled reference replies |
| Decision Check | `decision-check` | none selected | none yet |

### Implementations

| Implementation | Handle | Where | Sub-intent |
|---|---|---|---|
| Production judges under a scripted provider | `goal-completion:qar_judges` | [quest_ai_runner/intelligence/critical_thinking/area.py](area.py) |  |
| Production guard engines under test | `response-quality:qar_guards` | [quest_ai_runner/intelligence/critical_thinking/area.py](area.py) |  |
| Generic method in the standing instructions | `run-applies-esoi:generic-doctrine` | [quest_ai_runner/intelligence/critical_thinking/goal_iteration.py](goal_iteration.py) |  |
| Slice of the specification before the task | `run-applies-esoi:slice-only` | [quest_ai_runner/intelligence/critical_thinking/goal_iteration.py](goal_iteration.py) |  |
| Slice before and write-back after | `run-applies-esoi:slice-and-writeback` | [quest_ai_runner/intelligence/critical_thinking/goal_iteration.py](goal_iteration.py) |  |
| Slice before and write-back onto each record (planned) | `run-applies-esoi:writeback-on-the-record` |  |  |
| Capped model draft per task (today) | `metric-translation:capped_model_draft` | [quest_ai_runner/intelligence/critical_thinking/area.py](area.py) |  |
| Ask the owner to write it (floor, proposed) | `metric-translation:ask_owner` | [evaluation/components/draft_a_metric/impls/ask_owner.py](../../../evaluation/components/draft_a_metric/impls/ask_owner.py) |  |
| No-call floor of the quest ranker and reach judge | `goal-completion:no_call_floor` | [evaluation/components/judge_live_decisions/impls/no_call_floor.py](../../../evaluation/components/judge_live_decisions/impls/no_call_floor.py) |  |
| Live quest ranker and reach judge on a small model | `goal-completion:live_judges` | [evaluation/components/judge_live_decisions/impls/live_judges.py](../../../evaluation/components/judge_live_decisions/impls/live_judges.py) |  |
| Shipped deep-run prompt with standing instructions | `run-applies-esoi:insitu_standing_instructions` | [evaluation/components/esoi_behavior/impls/insitu_standing_instructions.py](../../../evaluation/components/esoi_behavior/impls/insitu_standing_instructions.py) |  |
| In-situ prompt without the instruction layer | `run-applies-esoi:insitu_plain` | [evaluation/components/esoi_behavior/impls/insitu_plain.py](../../../evaluation/components/esoi_behavior/impls/insitu_plain.py) |  |
| Chat-completion ablation with instructions | `run-applies-esoi:standing_instructions` | [evaluation/components/esoi_behavior/impls/standing_instructions.py](../../../evaluation/components/esoi_behavior/impls/standing_instructions.py) |  |
| Chat-completion baseline without instructions | `run-applies-esoi:plain` | [evaluation/components/esoi_behavior/impls/plain.py](../../../evaluation/components/esoi_behavior/impls/plain.py) |  |
| Rubric-based model judge | `response-quality:model_judge` | [evaluation/components/esoi_judge/impls/model_judge.py](../../../evaluation/components/esoi_judge/impls/model_judge.py) |  |
| Regex-check floor | `response-quality:regex_only` | [evaluation/components/esoi_judge/impls/regex_only.py](../../../evaluation/components/esoi_judge/impls/regex_only.py) |  |
| Edit a quest's specification in Quest | `esoi-application:quest_spec_records` | [quest_ai_runner/intelligence/critical_thinking/esoi_application/quest_spec_edit.py](esoi_application/quest_spec_edit.py) |  |
| Read a metric's current value from its named source | `esoi-application:metric_source` | [quest_ai_runner/intelligence/critical_thinking/esoi_application/tools_metric_source.py](esoi_application/tools_metric_source.py) |  |
| Chat reply held to the turn's reads and executed actions | `decision-check:chat_reply_views` | [quest_ai_runner/intelligence/critical_thinking/decision_check/reply_views.py](decision_check/reply_views.py) |  |
| Skip a quest's own rows by the wire derived flag | `esoi-application:derived_flag` | [quest_ai_runner/intelligence/critical_thinking/esoi_application/autopilot_esoi.py](esoi_application/autopilot_esoi.py) |  |

### Metrics

- Stop-or-continue verdict accuracy with false stops counted apart (`metric-detect-a-stalled-run`): The verdict (stop or keep running) against hand-labelled live session logs, with false stops counted apart from missed stops: the production reviewer prompt and parser through one-shot claude -p at the review model, against a keyword-and-threshold rule floor Read in this direction: minimise false stops (killing a run that was making slow progress) with greater weight than missed stops; maximise stopping of runs that are idle without cause, blocked on a person, at a usage limit or repeating the same action. The production reviewer is scored through one-shot claude -p, which needs the claude CLI and one small call per log. The rule floor was written with the cases in view and has no held-out set, so its score is an optimistic ceiling for a rule, not a blind result.; `esoi run deep_review --impl live_reviewer`
- Judge deterministic-half correctness with a scripted provider (`metric-judge-a-decision`): labelled cases of the deterministic halves (parsing, gating, fallback order, digest budget, abridged-read coverage) with a scripted provider, zero model calls The deterministic halves are scripted against a trusting baseline; what the models decide is measured by overseer_signals.; `esoi run judges --impl qar_judges; esoi run judge_live_decisions --impl live_judges`
- Reply guard correctness over link, recipe and anticipation cases (`metric-guard-a-reply`): offline cases: fabricated vs real links, link extraction, recipe match and learn, anticipation chips, match and weight arithmetic The replay engine's live behaviour (right tool and arguments through a real model) belongs to replay-known-operations.; `esoi run reply_guards --impl qar_guards`
- Autopilot run gate correctness (`metric-gate-an-autopilot-pass`): labelled run cases (scheduled runs, Run now, automatic extra runs against the per-autopilot and team allowance, per-autopilot backpressure, the plan's cap, a paused quest, a disabled autopilot) run through the production AutopilotPass for one quest with a scripted Quest client and a pinned clock, a share held out, zero model calls; a baseline that counts every run against the budget fails them Read in this direction: maximise correct run and skip decisions against the person's settings; eliminate runs that starve a later autopilot or that stack on an unfinished run of the same autopilot; minimise spend before the decision. Only the decision to run is scored. When a run is due is the backend's scheduler and the hub's Proactivity, and what the run writes once it goes ahead is unmeasured beyond size (assemble-a-prompt).; `esoi run gate_an_autopilot_pass --impl live_pass`
- Intent-grounded pass rate (`metric-ground-in-intent`): Share of cases whose reply meets the case rubric where the right answer depends on the person's intent (which quest to focus on, a request that conflicts with an ideal, a gap under an intent, a plan that cannot reach its vision, which experiment to run); hard checks by code first (names the gap or ideal by its exact text, invents no quest, no em dash), then the existing chat-quality judge on the cheapest tier; a no-intent control that must be unchanged Read in this direction: raise the intent-grounded pass rate.; `esoi run intent_grounding --impl frame_line`
- First-pass acceptance and exploration before the first edit (`metric-iterate-by-spec`): Share of replayed tasks the done verifier accepts on the first attempt, the mean read and search calls before the first edit on the second task for the same solution, and the count of new files outside the records and the code (which must be none) Read in this direction: raise the share of tasks accepted on the first attempt; lower the exploration before the first edit on a repeat task for the same solution.; `esoi run task_replay --impl slice_and_writeback`
- Runs that leave a durable, attributed record of what they changed (`metric-track-runs-on-records`): Measures, over replayed or recorded runs, the share whose before and after reading is durably attached to the solution it served, the share that state what they moved, the share of runs that showed a record wrong or missing and fixed it in the same change with what changed and why on the record, and the files created per run, which must be none. A change the AI makes to a record counts only when it is made, not when it is proposed; a proposal counts only for the owner's own words (an intent's vision statement, the ideals the owner wrote), which the AI does not edit. Read in this direction: raise the three shares, keep new files at none. A milestone metric of iterate-by-spec, whose authoritative metric is metric-iterate-by-spec.; `esoi run record_tracking`
- Drafted metrics accepted per unit of cost (`metric-draft-a-metric`): from drafts offered to owners: maximise the share of drafted metrics the owner accepts without rewriting their rule (value), at a cost per accepted draft below the cost of the owner writing one and within the call cap the module states (cost), with drafting off the reply path (time). Counted from the owner's accept or edit, never from the draft's own claim.; `esoi run draft_a_metric --impl capped_model_draft`
- Autopilot goal routing correctness (`metric-quest-autopilot-goal-routing`): labelled routing cases (a goal to the autopilot the judge names, to none, to an autopilot not on duty, not marked for AI help, completed, held by a rep, an unknown answer, a failed judgment, a double answer) run through the production route_goals with the judge's answer fixed in each case, a share held out, zero model calls; a baseline that gives every goal to the first autopilot fails them Read in this direction: maximise goals worked by the one autopilot whose scope they fit; eliminate a goal worked twice in a day, an autopilot handed a goal outside its scope and a goal the person did not mark for AI help; minimise judgments (one a quest a day). The code around the judge is scored model-free first; how well a real fast-tier judge reads scope is the same cases run with a model provider, by decision.; `esoi run route_goals_to_autopilots --impl offline_routing`
- Specification selection pass rate (`metric-spec-selection`): Measures whether a request is answered with the records it concerns (and with nothing when no record concerns it) without returning a crowd, over the real index of the ESOI repository's records, with a real cheap-model judge and a real local vector search.; `esoi run spec_selection --impl lexical_vector_gated; esoi run spec_selection --impl lexical_vector_llm; esoi run spec_selection --impl lexical_vector; esoi run spec_selection --impl lexical_only`
- Work classification: the deliverable filed under the right solution (`metric-work-classification`): Part 1 of work quality: the work a milestone needs is classified to the solution it belongs to (picked among the quest's records, or created when none fits), so the deliverable has its own records, metric and rubric.; `python evaluation/components/chat_quality/work_parts.py --records <records folder> --dataset <private dataset folder>`
- ESOI application: the deliverable meets its solution's own rubric (`metric-work-esoi-application`): Part 2 of work quality: the agent carrying out ESOI on the solution produces a deliverable that meets the solution's own rubric, measured by a separate check before and after.; `python evaluation/components/chat_quality/work_parts.py --records <records folder> --dataset <private dataset folder>`
- Harness: the work ran to a deliverable within its budget (`metric-work-harness`): Part 3 of work quality: the harness the work runs on (the deep agent the cascade selected, or the in-turn writer when none is wired) finishes with a deliverable within its budget.; `python evaluation/components/chat_quality/work_parts.py --records <records folder> --dataset <private dataset folder>`


*Generated from the CSV files beside this page by `esoi readmes`. Edit the CSV files, not this page.*
