# Critical Thinking

**Vision statement:** The AI checks its work against what success means for the person.

Breadcrumb: [Top](../../../esoi/README.md) > [Intelligence](../README.md) > Critical Thinking

This sub-intent is an implementation of the solution `think-critically-about-a-request` of its parent intent [`intelligence`](../README.md).

Opportunities: A deep run can be held to the metric that serves its goal, and so can every other request, which is wider than the parent solution asks. That opens questions of its own: slicing the specification a task concerns before the run and writing back what the run learned, choosing the records an input concerns by lexical, vector and gated search, settling a narrow question with one guarded model call and a safe default, stopping unverified links and recognising repeated requests, telling a stuck run from a slow one, drafting a metric for a task that has none, and keeping background work to the days, hours and budget a person set.

## How the solutions fit together

Critical Thinking holds a request to a measure. Metric Translation turns the request into a metric with a target. A Run Applies ESOI finds the specifications the request concerns and works to them. ESOI Application edits the ESOI records when a change to them is proposed. Goal Completion judges whether the goal was met and not merely claimed. Response Quality guards what a reply says against what is known.

## Code view

Each solution as a function call: inputs by position, parameters by name, outputs on the left.

```python
spec_slice, readings = run_applies_esoi(goal_text, working_folder, arm=arm, metric_meters=metric_meters, reading_bound=reading_bound)
```

## Solutions

### [Apply ESOI in a run](SPECS.md#run-applies-esoi) (`run-applies-esoi`)

**Purpose:** A deep run applies ESOI behaviour: it carries the method in its standing instructions, is shown the slice of the specification its goal serves before the task, and has its metric read before and after and written to the run's record.

**Approach:** Carry the ESOI method in the deep run's standing instructions, put the slice of the specification the goal serves (its next milestone and the metric that measures it) into the brief, and have the runner read that metric before and after the work and write both readings to the run's record. The solution and metric a task's result names are those of the specification of the task's own quest (its solutions are listed in the brief): the AI system's own records (Quest AI Runner's and the hub library's) are refused for a task unless that quest's specification holds them, by the tool and again when the run's payload is built (task_metric_scope), and a task whose quest has no fitting solution adds one to that specification or reports no metric with a reason.

**Application question:** What goal should the run work on, in what folder, and what measure should it read before and after?

**Out of scope:** Editing ESOI records (adding or changing a record or field), and the mechanics of reading a metric's value or drafting a metric for a task that has none.

- **Used by:** [Think critically about a request](../SPECS.md#think-critically-about-a-request)
- **Entry call:** `quest_ai_runner.run("run-applies-esoi", {'request': 'Ship the launch note'})`
- **Selected implementation:** **[Slice Before and Write-Back After](SPECS.md#run-applies-esoislice-and-writeback):** The slice before the task, and the runner reads the metric before and after the work and writes the readings to the run's metric ledger, beside any result the worker records. The readings go to a per-run file of readings in a temporary folder (the metric ledger of docs/explanation/metric-results.md, core/metric_results.py) and onto the task report; a card's usage_count and last_outcome are set by FileContextStore.record from the kind of turn.
- **Metric:** **[Measure implementations on real cases](SPECS.md#metric-for-apply-esoi-in-a-run-iterate-by-spec):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.3333), (resource-metering, 0.3333), (when-metrics-are-run, 0.3333)]
  - **Measured by:**
    - **[measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[resource-metering](../../self/measuring_methods/SPECS.md#resource-metering)**
    - **[when-metrics-are-run](../../self/measuring_methods/SPECS.md#when-metrics-are-run)**
- **Metric:** **[Measure implementations on real cases](SPECS.md#metric-for-apply-esoi-in-a-run-track-runs-on-records):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 1)]
  - **Measured by:**
    - **[measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)**
- **Metric:** **[Measure implementations on real cases](../../self/integrity/SPECS.md#metric-for-apply-esoi-in-a-run-behave-by-esoi):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.3333), (judge-response-quality, 0.3333), (second-reading, 0.3333)]
  - **Measured by:**
    - **[measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[Judge response quality](../../../esoi/transitional-hub-parts/SPECS.md#judge-response-quality)**
    - **[second-reading](../../self/measuring_methods/SPECS.md#second-reading)**

#### Top implementations of Apply ESOI in a run

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | `single_attempt` | score 0.91 (8 of 9 cases) | free |  |
| 2 | `slice_and_writeback` | score 0.82 (7 of 9 cases) | free |  |

The one in use is chosen at the deciding stage of the cascade (see the leaderboard), which can differ from the latest run ranked here.

**How it is scored:** **[Measure implementations on real cases](SPECS.md#metric-for-apply-esoi-in-a-run-iterate-by-spec)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

## One level below

This intent is implemented by the sub-intents and solutions below it; each shows whether it goes deeper. A link to SPECS.md goes to a solution with no page of its own: its full specification, with its implementations, is there.

- **[Apply ESOI in a run](SPECS.md#run-applies-esoi)**: A deep run applies ESOI behaviour: it carries the method in its standing instructions, is shown the slice of the specification its goal serves before the task, and has its metric read before and after and written to the run's record.

## Metrics

- **[Measure implementations on real cases](SPECS.md#metric-for-detect-a-stalled-run):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use. (leader `rule_floor`, 3 of 3 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-check-goal-completion):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use. (leader `qar_judges`, 61 of 61 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-judge-response-quality-guard-a-reply):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use. (leader `qar_guards`, 54 of 54 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-run-quest-work-unasked-when-allowed-gate-an-autopilot-pass):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use. (leader `live_pass`, 12 of 12 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-guide-toward-longer-term-outcomes):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use. (leader `frame_line`, 3 of 3 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-translate-success-into-metrics):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use. (leader `capped_model_draft`, 10 of 10 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-run-quest-work-unasked-when-allowed-goal-routing):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use. (leader `offline_routing`, 10 of 10 cases)
- **[Measure implementations on real cases](esoi_application/SPECS.md#metric-for-select-specifications-for-a-request):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use. (leader `lexical_vector_gated`, 70 of 76 cases)
- **[Measure implementations on real cases](esoi_application/SPECS.md#metric-for-apply-changes-to-esoi-specifications-work-classification):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
- **[Measure implementations on real cases](esoi_application/SPECS.md#metric-for-apply-changes-to-esoi-specifications-work-esoi-application):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
- and 1 more: all 11 are in [esoi_application/SPECS.md](esoi_application/SPECS.md#metrics)

## Specification files

- Specifications beside the code: [quest_ai_runner/intelligence/critical_thinking/esoi_application](esoi_application/README.md)
- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)
- Specifications: [intent.csv](intent.csv), [solutions.csv](solutions.csv), [implementations.csv](implementations.csv), [metrics.csv](metrics.csv)
- This intent's solutions, problems and ideals are kept in the folders beside the code listed above; `esoi specs where ID` names the file of any specification

*Generated from the CSV files beside this page by `esoi readmes`. Edit the CSV files, not this page.*
