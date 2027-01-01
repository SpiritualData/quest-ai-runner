# Critical Thinking

**Vision statement:** The AI checks its work against what success means for the person.

Breadcrumb: [Top](../../../esoi/README.md) > [Intelligence](../README.md) > Critical Thinking

This sub-intent is an implementation of the solution `think-critically-about-a-request` of its parent intent [`intelligence`](../README.md).

**Opportunities:** A deep run can be held to the metric that serves its goal, and so can every other request, which is wider than the parent solution asks. That opens questions of its own: slicing the specification a task concerns before the run and writing back what the run learned, choosing the records an input concerns by lexical, vector and gated search, settling a narrow question with one guarded model call and a safe default, stopping unverified links and recognising repeated requests, telling a stuck run from a slow one, drafting a metric for a task that has none, and keeping background work to the days, hours and budget a person set.

**Description:** Around every deep goal the slice is found, the metric is read before and after by the runner's meters, rows go to the ledger, and a changed run with nothing on record is asked once and otherwise marked missing; chat turns and in-process work are not covered.

**Advantages:** Built and shown in the terminal and the host's chat; decided from the ledger, never from words.

**Disadvantages:** Covers only deep runs; nothing acts on a regression or a missing metric; no metric is proposed when none applies.

**Artifacts:** [quest_ai_runner/intelligence/critical_thinking/area.py](area.py)

## Already decided

These hold until whoever decided changes them (`esoi override`). Don't start on what was ruled out: ask them first.

- **[Check a decision with independent views](SPECS.md#check-a-decision-with-independent-views):** In use: agreement_check
  - Ruled out: Chat Reply Held to the Turn's Reads and Executed Actions, because: The old request loop is removed and the hub's request flow checks its own reply. Last commit holding this code: fadee15a21e828bd4f9692a5184be5aca2207b3a

## How the solutions fit together

Critical Thinking holds a request to a measure. Metric Translation turns the request into a metric with a target. A Run Applies ESOI finds the specifications the request concerns and works to them. ESOI Application edits the ESOI records when a change to them is proposed. Goal Completion judges whether the goal was met and not merely claimed. Response Quality guards what a reply says against what is known.

## Definitions

- **Hub** ([defined in Quest AI Runner](../../../esoi/README.md)): The AI Hub of Hubs, the shared library that does the thinking any product could use: choosing what to read, planning, calling AI models, checking the work and learning from corrections.
- **Quest** ([defined in Quest AI Runner](../../../esoi/README.md)): The app where a person keeps what they are working toward, with its goals, habits, notes and tasks.
- **A quest** ([defined in Quest AI Runner](../../../esoi/README.md)): One thing a person is working toward in Quest, with everything recorded about it.
- **Representative** ([defined in Quest AI Runner](../../../esoi/README.md)): The AI character that answers for a person or a team in Quest.

## Code view

Each solution as a function call: inputs by position, parameters by name, outputs on the left.

```python
spec_slice, readings = run_applies_esoi(goal_text, working_folder, arm=arm, metric_meters=metric_meters, reading_bound=reading_bound)
apply_changes_to_esoi_specifications()
translate_success_into_metrics()
check_goal_completion()
judge_response_quality()
check_a_decision_with_independent_views()
specify_what_work_settles()
```

## Solutions

### [Apply ESOI in a run](SPECS.md#run-applies-esoi) ([`run-applies-esoi`](SPECS.md#run-applies-esoi))

**Purpose:** A deep run applies ESOI behaviour: it carries the method in its standing instructions, is shown the slice of the specification its goal serves before the task, and has its metric read before and after and written to the run's record.

**Approach:** Carry the ESOI method in the deep run's standing instructions, put the slice of the specification the goal serves (its next milestone and the metric that measures it) into the brief, and have the runner read that metric before and after the work and write both readings to the run's record. The solution and metric a task's result names are those of the specification of the task's own quest (its solutions are listed in the brief): the AI system's own records (Quest AI Runner's and the hub library's) are refused for a task unless that quest's specification holds them, by the tool and again when the run's payload is built (task_metric_scope), and a task whose quest has no fitting solution adds one to that specification or reports no metric with a reason.

**Out of scope:** Editing ESOI records (adding or changing a record or field), and the mechanics of reading a metric's value or drafting a metric for a task that has none.

- **Uses:** `@esoi/evolve-python-code`
- **Used by:** [Think critically about a request](../SPECS.md#think-critically-about-a-request)
- **Entry call:** `quest_ai_runner.run("run-applies-esoi", {'request': 'Ship the launch note'})`
- **Selected implementation:** **[Slice Before and Write-Back After](SPECS.md#run-applies-esoislice-and-writeback):** The slice before the task, and the runner reads the metric before and after the work and writes the readings to the run's metric ledger, beside any result the worker records. The readings go to a per-run file of readings in a temporary folder (the metric ledger of docs/explanation/metric-results.md, core/metric_results.py) and onto the task report; a card's usage_count and last_outcome are set by FileContextStore.record from the kind of turn.
- **Metric:** **[Measure implementations on real cases](SPECS.md#metric-for-apply-esoi-in-a-run-iterate-by-spec):** Each arm on the same replayed tasks, recorded as rows pinned to the commit and the cases hash. The task_replay cases are not built yet; the arms are run by decision under the metric run policy. Cannot see: The task_replay cases are not built yet; the arms are run by decision under the metric run policy.
  - **Formula:** [(measurement-harness, 0.3333), (resource-metering, 0.3333), (when-metrics-are-run, 0.3333)]
  - **Measured by:**
    - **[measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[resource-metering](../../self/measuring_methods/SPECS.md#resource-metering)**
    - **[when-metrics-are-run](../../self/measuring_methods/SPECS.md#when-metrics-are-run)**
- **Metric:** **[Measure implementations on real cases](SPECS.md#metric-for-apply-esoi-in-a-run-track-runs-on-records):** Each arm on the same runs, one row per run in the results log pinned to the commit and the cases hash.
  - **Formula:** [(measurement-harness, 1)]
  - **Measured by:**
    - **[measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)**
- **Metric:** **[Judge response quality](../../self/integrity/SPECS.md#metric-for-apply-esoi-in-a-run-behave-by-esoi):** The pass rate, passed cases out of cases run, of each implementation on the same cases, with the recorded cost as the tie-break; each run is one row of the results file pinned to the commit and the cases hash, and the leaderboard compares rows only when the hash matches. Cannot see: This is a tie, not a win: the recorded rows are stratified samples at the cheapest tier and the same arms moved by several cases between two same-day recordings, so a lead of a few cases is inside the noise. The judge and the replies are the same small model, the in-situ arm has no tools (it scores the stated plan, not a diff from a real task), and calibration against the owner's verdicts is pending the owner's review of the cases.
  - **Formula:** [(measurement-harness, 0.3333), (judge-response-quality, 0.3333), (second-reading, 0.3333)]
  - **Measured by:**
    - **[measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[Judge response quality](SPECS.md#judge-response-quality)**
    - **[second-reading](../../self/measuring_methods/SPECS.md#second-reading)**

#### Top implementations of Apply ESOI in a run

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | `slice_and_writeback` | score 0.91 (8 of 9 cases) | free |  |
| 2 | `single_attempt` | score not known (8 of 9 cases) | free |  |

How sure: no verdict between single_attempt and slice_and_writeback: of single_attempt, the score isn't known: an earlier version worked it out on the averages of the run, [balance.task_replay] counts each case, and what is kept of its cases doesn't give that score. Next: `esoi run task_replay --impl single_attempt --record`.

**How it is scored:** **[Measure implementations on real cases](SPECS.md#metric-for-apply-esoi-in-a-run-iterate-by-spec)**. Each arm on the same replayed tasks, recorded as rows pinned to the commit and the cases hash.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### [Apply changes to ESOI specifications](SPECS.md#apply-changes-to-esoi-specifications) ([`apply-changes-to-esoi-specifications`](SPECS.md#apply-changes-to-esoi-specifications))

- **Uses:** `@esoi/evolve-python-code`
- **Used by:** [Think critically about a request](../SPECS.md#think-critically-about-a-request), [Verify system integrity](../../self/SPECS.md#verify-system-integrity)
- **Entry call:** `quest_ai_runner.run("apply-changes-to-esoi-specifications", {'change': {}})`
- **Selected implementation:** **[Edit a Quest's Specification in Quest](SPECS.md#apply-changes-to-esoi-specificationsquest_spec_records):** The hub's field edit and ensure-one additions with Quest as the records location: the quest's problems, ideals, solutions, implementations, metrics and milestones are read and written through Quest's specification endpoints, under Quest's own access, autopilot, edited-by-a-person and approval rules. An edit Quest holds for the owner is reported as proposed, never as done. The tool and the prompts that propose or create solutions say to keep an intent's solutions in priority order (what it needs first, and what others depend on, comes first), to place a new one by priority rather than append it (a created solution is sent to Quest with the id of the solution it comes before, and last when none is named; the rule text is the hub's prompt standard), and to elaborate a solution only through a sub-intent.
- **Metric:** **[Measure implementations on real cases](esoi_application/SPECS.md#metric-for-apply-changes-to-esoi-specifications-work-classification):** Share of progress-case replay runs whose deliverable was filed under a solution whose name holds one of the case's expected_solution_terms (a created solution read from the run's recorded insert, else the solution the queued brief names). Every run weighs the same; fixed before scoring. Cannot see: A picked existing solution is seen only through the brief's 'The solution:' line, which older briefs lack; the expected terms are a keyword set per case.
  - **Formula:** [(measurement-harness, 0.5), (labelled-answer-check, 0.5)]
  - **Measured by:**
    - **[measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[labelled-answer-check](../../self/measuring_methods/SPECS.md#labelled-answer-check)**
- **Metric:** **[Judge response quality](esoi_application/SPECS.md#metric-for-apply-changes-to-esoi-specifications-work-esoi-application):** Share of runs with a measured increment whose after is above its before (in the turn, or on the queued task's completion) and no failed DELIVERABLE RUBRIC item in the judge's verdict. Every run weighs the same; fixed before scoring. Each failing judged item is attributed to one part by work_parts.ITEM_PARTS. Cannot see: Uses the judge's item verdicts as recorded; a run whose keep was refused in the replay is measured on its attempted keep.
  - **Formula:** [(measurement-harness, 0.5), (judge-response-quality, 0.5)]
  - **Measured by:**
    - **[measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[Judge response quality](SPECS.md#judge-response-quality)**
- **Metric:** **[Measure implementations on real cases](esoi_application/SPECS.md#metric-for-apply-changes-to-esoi-specifications-work-harness):** Share of runs whose queued task produced a deliverable (a measured body or an attempted keep, no run error), or, with nothing queued, whose in-turn depth loop did not stop on its budget. Every run weighs the same; fixed before scoring. Cannot see: Does not yet weigh the run's time or cost; a deliverable that exists but is thin counts here and fails part 2.
  - **Formula:** [(measurement-harness, 1)]
  - **Measured by:**
    - **[measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)**

#### Top implementations of Apply changes to ESOI specifications

| Implementation | Result | In use |
|---|---|---|
| Edit a Quest's Specification in Quest (`quest_spec_records`) | not measured | selected |
| Read a Metric's Current Value from Its Named Source (`metric_source`) | not measured |  |
| Skip a Quest's Own Rows by the Wire Derived Flag (`derived_flag`) | not measured |  |

*No implementation has a recorded result yet, so the choice is not backed by a measurement.*

**How it is scored:** **[Measure implementations on real cases](esoi_application/SPECS.md#metric-for-apply-changes-to-esoi-specifications-work-classification)**. Share of progress-case replay runs whose deliverable was filed under a solution whose name holds one of the case's expected_solution_terms (a created solution read from the run's recorded insert, else the solution the queued brief names).
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### [Translate success into metrics](SPECS.md#translate-success-into-metrics) ([`translate-success-into-metrics`](SPECS.md#translate-success-into-metrics))

- **Uses:** [Call a vendor's model](../../world/model_plumbing/SPECS.md#call-a-vendors-model), [Declare what Quest holds and can do](../../README.md), `@esoi/evolve-python-code`
- **Used by:** [Think critically about a request](../SPECS.md#think-critically-about-a-request)
- **Entry call:** `quest_ai_runner.run("translate-success-into-metrics", ...)`
- **Selected implementation:** **[Capped Model Draft per Task (Today)](SPECS.md#translate-success-into-metricscapped_model_draft):** A model drafts a metric from the task, bounded by a maximum number of calls per task.
- **Metric:** **[Measure implementations on real cases](SPECS.md#metric-for-translate-success-into-metrics):** Per implementation on the same cases, with cost per use and time per use; one row per run pinned to the commit and the cases hash. NOT BUILT: unmeasured until its arm exists. Cannot see: Not built: no case set or arm exists yet. Acceptance can reflect fatigue as much as quality, and an accepted metric may still be a poor one; whether the metric later moved is outside it.
  - **Formula:** [(measurement-harness, 0.25), (outcome-observation, 0.25), (resource-metering, 0.25), (when-metrics-are-run, 0.25)]
  - **Measured by:**
    - **[measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[outcome-observation](../../self/measuring_methods/SPECS.md#outcome-observation)**
    - **[resource-metering](../../self/measuring_methods/SPECS.md#resource-metering)**
    - **[when-metrics-are-run](../../self/measuring_methods/SPECS.md#when-metrics-are-run)**

#### Top implementations of Translate success into metrics

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Capped Model Draft per Task (Today) (`capped_model_draft`) | 100% (20 of 20 in 2 runs of 10 cases) | $0.0006 | selected |
| 2 | `capped_model_draft_fast` | 90% (18 of 20 in 2 runs of 10 cases) | $0.0001 |  |
| 3 | Ask the Owner to Write It (Floor, Proposed) (`ask_owner`) | 40% (8 of 20 in 2 runs of 10 cases) | free |  |

How sure: not yet. The lead of `capped_model_draft` over `ask_owner`, `capped_model_draft_fast` isn't enough to expect the same on other cases, and more would settle it.

**How it is scored:** **[Measure implementations on real cases](SPECS.md#metric-for-translate-success-into-metrics)**. Per implementation on the same cases, with cost per use and time per use; one row per run pinned to the commit and the cases hash.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### [Check goal completion](SPECS.md#check-goal-completion) ([`check-goal-completion`](SPECS.md#check-goal-completion))

- **Uses:** `@esoi/evolve-python-code`
- **Used by:** [Put each request with its fitting representative](../../../esoi/request-and-decision-routing/SPECS.md#quest-representatives), [Prepare information for the Mind](../SPECS.md#prepare-information-for-the-mind), [Signal risks before risky steps](../SPECS.md#signal-risks-before-risky-steps), [Think critically about a request](../SPECS.md#think-critically-about-a-request)
- **Entry call:** `quest_ai_runner.run("check-goal-completion", [])`
- **Selected implementation:** **[Production Judges Under a Scripted Provider](SPECS.md#check-goal-completionqar_judges):** Calls the real overseer, reach-judge parser and block builder, quest ranker and sufficiency helpers with a scripted provider that returns fixed output or raises, so only the deterministic halves are exercised.
- **Metric:** **[Measure implementations on real cases](SPECS.md#metric-for-check-goal-completion):** The pass rate, passed cases out of cases run, of the live implementation on the rule's cases, recorded as a row of the results file pinned to the commit and the cases hash; a rule holds or does not, so the implementations are never ranked and a deliberately broken baseline must fail the same cases. Cannot see: The deterministic halves are scripted against a trusting baseline; what the models decide is measured by overseer_signals.
  - **Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]
  - **Measured by:**
    - **[measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)**

#### Top implementations of Check goal completion

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Production Judges Under a Scripted Provider (`qar_judges`) | 100% (61 of 61 cases) | free | selected |

**How it is scored:** **[Measure implementations on real cases](SPECS.md#metric-for-check-goal-completion)**. The pass rate, passed cases out of cases run, of the live implementation on the rule's cases, recorded as a row of the results file pinned to the commit and the cases hash; a rule holds or does not, so the implementations are never ranked and a deliberately broken baseline must fail the same cases.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### [Judge response quality](SPECS.md#judge-response-quality) ([`judge-response-quality`](SPECS.md#judge-response-quality))

- **Uses:** `@esoi/evolve-python-code`
- **Used by:** [Think critically about a request](../SPECS.md#think-critically-about-a-request), [Verify system integrity](../../self/SPECS.md#verify-system-integrity)
- **Entry call:** `quest_ai_runner.run("judge-response-quality", 'See https://example.org/a for details.')`
- **Selected implementation:** **[Production Guard Engines Under Test](SPECS.md#judge-response-qualityqar_guards):** Calls the real link guard with a fake fetch table, link extraction, an in-memory recipe store and the pure anticipation functions directly, with no model or network.
- **Metric:** **[Measure implementations on real cases](SPECS.md#metric-for-judge-response-quality-guard-a-reply):** The pass rate, passed cases out of cases run, of the live implementation on the rule's cases, recorded as a row of the results file pinned to the commit and the cases hash; a rule holds or does not, so the implementations are never ranked and a deliberately broken baseline must fail the same cases. Cannot see: The replay engine's live behaviour (right tool and arguments through a real model) belongs to replay-known-operations.
  - **Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]
  - **Measured by:**
    - **[measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)**
- **Metric:** **[Measure implementations on real cases](../../self/integrity/SPECS.md#metric-for-judge-response-quality-judge-esoi-behavior):** The pass rate, passed cases out of cases run, of each implementation on the same cases, with the recorded cost as the tie-break; each run is one row of the results file pinned to the commit and the cases hash, and the leaderboard compares rows only when the hash matches. Cannot see: The labels come from the case author, who also wrote the regex checks, so agreement shows the judge is not broken, not that it matches the owner's reading.
  - **Formula:** [(measurement-harness, 0.3333), (labelled-answer-check, 0.3333), (second-reading, 0.3333)]
  - **Measured by:**
    - **[measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[labelled-answer-check](../../self/measuring_methods/SPECS.md#labelled-answer-check)**
    - **[second-reading](../../self/measuring_methods/SPECS.md#second-reading)**

#### Top implementations of Judge response quality

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Production Guard Engines Under Test (`qar_guards`) | 100% (54 of 54 cases) | free | selected |

**How it is scored:** **[Measure implementations on real cases](SPECS.md#metric-for-judge-response-quality-guard-a-reply)**. The pass rate, passed cases out of cases run, of the live implementation on the rule's cases, recorded as a row of the results file pinned to the commit and the cases hash; a rule holds or does not, so the implementations are never ranked and a deliberately broken baseline must fail the same cases.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### [Check a decision with independent views](SPECS.md#check-a-decision-with-independent-views) ([`check-a-decision-with-independent-views`](SPECS.md#check-a-decision-with-independent-views))

- **Uses:** `@esoi/evolve-python-code`
- **Used by:** [Think critically about a request](../SPECS.md#think-critically-about-a-request)
- **Entry call:** No entry declared
- **Selected implementation:** `agreement_check`
  - **Who chose it:** set 2026-12-25 by ai (esoi specs set)

### [Specify what work settles](SPECS.md#specify-what-work-settles) ([`specify-what-work-settles`](SPECS.md#specify-what-work-settles))

- **Uses:** `@esoi/evolve-python-code`
- **Used by:** [Think critically about a request](../SPECS.md#think-critically-about-a-request)
- **Entry call:** No entry declared
- **Selected implementation:** **[A Chat's Quest as the Place](SPECS.md#specify-what-work-settleschat_on_a_quest):** The hub's solution bound to the quest a chat is on. A chat starts from what the quest has specified, and what it settles goes into that quest, where everybody on it can read and change it: a rule or a reason into the knowledge of the solution it bears on, a milestone they say is reached is marked. Where changes wait for the person's yes, it is worked out on a copy in memory and put up as one ask, which their yes carries out. The name and the vision of a quest are never written.
- **Metric:** **[Measure implementations on real cases](SPECS.md#metric-for-specify-what-work-settles):** Ensures that a quest holds what its people settled in a chat, that the next chat of anyone on it follows that, and that nothing is changed without the yes a person asked to give.
  - **Formula:** [(measurement-harness, 1)]
  - **Measured by:**
    - **[measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)**

#### Top implementations of Specify what work settles

| Implementation | Result | In use |
|---|---|---|
| A Chat's Quest as the Place (`chat_on_a_quest`) | not measured | selected |

*No implementation has a recorded result yet, so the choice is not backed by a measurement.*

**How it is scored:** **[Measure implementations on real cases](SPECS.md#metric-for-specify-what-work-settles)**. Ensures that a quest holds what its people settled in a chat, that the next chat of anyone on it follows that, and that nothing is changed without the yes a person asked to give.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

## One level below

This intent is implemented by the sub-intents and solutions below it; each shows whether it goes deeper. A link to SPECS.md goes to a solution with no page of its own: its full specification, with its implementations, is there.

- **[Apply ESOI in a run](SPECS.md#run-applies-esoi)**: A deep run applies ESOI behaviour: it carries the method in its standing instructions, is shown the slice of the specification its goal serves before the task, and has its metric read before and after and written to the run's record.
- **[Apply changes to ESOI specifications](SPECS.md#apply-changes-to-esoi-specifications)**
- **[Translate success into metrics](SPECS.md#translate-success-into-metrics)**
- **[Check goal completion](SPECS.md#check-goal-completion)**
- **[Judge response quality](SPECS.md#judge-response-quality)**
- **[Check a decision with independent views](SPECS.md#check-a-decision-with-independent-views)**
- **[Specify what work settles](SPECS.md#specify-what-work-settles)**

## Solutions from a library

- [Apply changes to ESOI specifications](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/critical_thinking/README.md) (`apply-changes-to-esoi-specifications`): Applies a proposed change to the specs and metrics of the system, as an edit to one field of one record and never as a longer prompt, so what a request needs becomes a measured specification. Adopted from the library `hub`.
- [Translate success into metrics](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/critical_thinking/README.md) (`translate-success-into-metrics`): Turns a request into a metric with a target value or an improvement, adjustable in real time, and applies the same step recursively to each sub-goal, rolling each up to its parent objective. Adopted from the library `hub`.
- [Check goal completion](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/critical_thinking/README.md) (`check-goal-completion`): Says whether the goal condition of a request or sub-goal was met, against the done-standard its metric names, and whether iteration the person did not ask for should go on. Adopted from the library `hub`.
- [Judge response quality](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/critical_thinking/README.md) (`judge-response-quality`): Whatever is to be judged is judged by the asker's own criteria, never by a standard built into the judge: a person's own standard for a reply, or a metric's own questions and scale for a rating. Adopted from the library `hub`.
- [Check a decision with independent views](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/critical_thinking/README.md) (`check-a-decision-with-independent-views`): Checks a draft decision (a pick among options, or a reply) by small independent checks, each a short structured call that sees only the slice of evidence it needs, so that a cheap model gives a reliable decision through structure. Adopted from the library `hub`.
- [Specify what work settles](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/critical_thinking/README.md) (`specify-what-work-settles`): Keeps a rule that was mentioned in passing as surely as one that was written down on purpose: "Which subject line is best? Adopted from the library `hub`.

## Metrics

- **[Measure implementations on real cases](SPECS.md#metric-for-detect-a-stalled-run):** The pass rate, passed cases out of cases run, of each implementation on the same cases, with the recorded cost as the tie-break; each run is one row of the results file pinned to the commit and the cases hash, and the leaderboard compares rows only when the hash matches. Cannot see: The production reviewer is scored through one-shot claude -p, which needs the claude CLI and one small call per log. The rule floor was written with the cases in view and has no held-out set, so its score is an optimistic ceiling for a rule, not a blind result. (leader `rule_floor`, 3 of 3 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-run-quest-work-unasked-when-allowed-gate-an-autopilot-pass):** The pass rate, passed cases out of cases run, of the live implementation on the rule's cases, recorded as a row of the results file pinned to the commit and the cases hash; a rule holds or does not, so the implementations are never ranked and a deliberately broken baseline must fail the same cases. Cannot see: Only the decision to run is scored. When a run is due is the backend's scheduler and the hub's Proactivity, and what the run writes once it goes ahead is unmeasured beyond size (assemble-a-prompt). (leader `live_pass`, 12 of 12 cases)
- **[Judge response quality](SPECS.md#metric-for-guide-toward-longer-term-outcomes):** The pass rate of each arm on the same cases, with input tokens per passing case as the tie-break, as rows of the results file pinned to the commit and the cases hash. The intent_grounding cases are not built yet; the arms are run by decision under the metric run policy. Cannot see: The intent_grounding cases are not built yet; the arms are run by decision under the metric run policy. Both intent_grounding arms generate through a model. Build needed: a scripted-ideal-reply arm that scores the framed prompt without a model. (leader `frame_line`, 3 of 3 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-run-quest-work-unasked-when-allowed-goal-routing):** The pass rate, passed cases out of cases run, of the live implementation on the rule's cases, recorded as a row of the results file pinned to the commit and the cases hash; a rule holds or does not, so the implementations are never ranked and a deliberately broken baseline must fail the same cases. Cannot see: How well a real fast-tier judge reads scope is not measured here; it is the same cases run with a model provider, by decision. (leader `offline_routing`, 10 of 10 cases)
- **[Measure implementations on real cases](esoi_application/SPECS.md#metric-for-choose-the-context-spec-selection):** Cases passed out of cases run for each implementation on the same labelled requests (every expected id present, no more than a ceiling returned), per kind, one row per run in the results log pinned to the commit and the case hash. Every model call is a real one, so a run costs real tokens and the pass rate moves a little between runs. The scripted-judge plumbing checks (batching, invented ids, failed calls) are unit tests, not this metric. The leaderboard ranks the arms by a balanced score of accuracy, cost and time, weighted in esoi.toml [balance.spec_selection]. Cannot see: The scripted-judge plumbing checks (batching, invented ids, failed calls) are unit tests, not this metric. (leader `lexical_vector_gated`, 70 of 76 cases)

## Specification files

- Specifications beside the code: [quest_ai_runner/intelligence/critical_thinking/esoi_application](esoi_application/README.md)
- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)
- Specifications: [intent.csv](intent.csv), [solutions.csv](solutions.csv), [implementations.csv](implementations.csv), [metrics.csv](metrics.csv)
- This intent's solutions, problems and ideals are kept in the folders beside the code listed above; `esoi specs where ID` names the file of any specification

*Generated from the CSV files beside this page by `esoi readmes`. Edit the CSV files, not this page.*
