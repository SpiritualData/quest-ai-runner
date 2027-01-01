# Run and Cost Declaration

**Vision statement:** Quest tells the hub what a plan allows, what was spent and what work is due.

Breadcrumb: [Top](../README.md) > Run and Cost Declaration

This sub-intent is an implementation of the solution `declare-what-runs-and-what-it-costs` of its parent intent [`quest-ai-runner`](../README.md).

**Description [human]:** Spec-only intent: the plan allowance, the spend, the state of each piece of work and the standing work with when it is due; its artifacts name the code folders.

**Advantages [human]:** The hub starts standing work from what Quest declares is due and allowed.

**Disadvantages [human]:** A spec-only intent: its code stays in the folders its artifacts name until the declarations move into one folder.

**Artifacts:** [quest_ai_runner/intelligence/proactivity](../../quest_ai_runner/intelligence/proactivity); quest_ai_runner/runner

## Definitions

- **Hub** ([defined in Quest AI Runner](../README.md)): The AI Hub of Hubs, the shared library that does the thinking any product could use: choosing what to read, planning, calling AI models, checking the work and learning from corrections.
- **Quest** ([defined in Quest AI Runner](../README.md)): The app where a person keeps what they are working toward, with its goals, habits, notes and tasks.
- **A quest** ([defined in Quest AI Runner](../README.md)): One thing a person is working toward in Quest, with everything recorded about it.
- **Representative** ([defined in Quest AI Runner](../README.md)): The AI character that answers for a person or a team in Quest.

## Code view

Each solution as a function call: inputs by position, parameters by name, outputs on the left.

```python
run_or_skip = quest_autopilot(quest_id_and_time, daily_budget=daily_budget, cadence=cadence, roster=roster, clock=clock)
```

## Problems and ideals

**Problems**

- **[Unwanted Background Work](SPECS.md#prob-autopilot-works-when-unwanted):** Recurring background passes can work when the person's settings say they should not: past the daily budget, on a day outside the roster, or without a cadence being due.

## Solutions

### [Run Quest work unasked when allowed](SPECS.md#quest-autopilot) ([`quest-autopilot`](SPECS.md#quest-autopilot))

**Purpose:** Run Quest work unasked only when the person allows it.

**Approach:** Ask the hub's Proactivity what is due, from the quest's own settings written as a schedule and the quest's asks pulled as events by a Quest events adapter of Intake Sources, ask the hub's Prioritization (through Quest's ordering arm, which calls the hub's arm for everything generic and adds only Quest's own rules) what matters first among the work waiting, then decide to run or skip before any goal is read or model called, from the grace of a scheduled run, the plan's cap, a pinned clock, backpressure per autopilot and holds. The work it orders is the asks to answer first, the goals of the periods running (period goals, by horizon then deadline) and the solution whose milestone is next; the day's goals are tasks and are not started by a pass. Whether a run happens is NOT decided here: the backend decides it once (quest-backend autopilot_decision.decide_run, for the schedule, an answered ask, an email reply and Run now; the once-per-window rule, the plan, the reactive_replies switch and the extra-runs budget live there only) and stores the decision on the task as run_decision, so a run that would be skipped is never created. This gate keeps only what is known at execution time: a scheduled run that waited past its grace because the lane was down, and opt-in backpressure and holds; a task with no run_decision is logged.

**Application question:** How much may your assistant do on this quest without being asked each day, how often, and who is on its roster?

**Out of scope:** What the pass does once started; when work is due and what matters first, which the hub's Proactivity and Prioritization own, so Quest keeps only its settings, its events and its ordering rules; whether work may be done unasked at all, which Judgment Calls owns.

**Normally carried out by:** the autopilot gate (automation)

- **Problems:**
  - **[Unwanted Background Work](SPECS.md#prob-autopilot-works-when-unwanted):** Recurring background passes can work when the person's settings say they should not: past the daily budget, on a day outside the roster, or without a cadence being due.
- **Ideals:**
  - **[Permitted Timing](../../quest_ai_runner/intelligence/SPECS.md#ideal-permitted-timing):** Background work happens exactly when the person's settings allow and never otherwise.
- **Uses:** [Declare what Quest holds and can do](../../quest_ai_runner/README.md), [Start standing work when due](../../quest_ai_runner/intelligence/SPECS.md#start-standing-work-when-due), `@esoi/evolve-python-code`
- **Used by:** [Declare what runs and what it costs](../../quest_ai_runner/README.md), [Think critically about a request](../../quest_ai_runner/intelligence/SPECS.md#think-critically-about-a-request)
- **Entry call:** `quest_ai_runner.run("quest-autopilot", 'quest-id')`
- **Selected implementation:** **[Scripted-Client Gate Evaluation Arm](../../quest_ai_runner/intelligence/SPECS.md#quest-autopilotlive_pass):** Runs the production autopilot pass for one quest against a client that answers only what a gate reads and a pinned clock, recording anything reached past the gates, so the outcome is exactly a skip reason or passage.
- **Metric:** **[Measure implementations on real cases](../../quest_ai_runner/intelligence/critical_thinking/SPECS.md#metric-for-run-quest-work-unasked-when-allowed-gate-an-autopilot-pass):** The pass rate, passed cases out of cases run, of the live implementation on the rule's cases, recorded as a row of the results file pinned to the commit and the cases hash; a rule holds or does not, so the implementations are never ranked and a deliberately broken baseline must fail the same cases. Cannot see: Only the decision to run is scored. When a run is due is the backend's scheduler and the hub's Proactivity, and what the run writes once it goes ahead is unmeasured beyond size (assemble-a-prompt).
  - **Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]
  - **Measured by:**
    - **[measurement-harness](../../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)**
    - **[scripted-check](../../quest_ai_runner/self/measuring_methods/SPECS.md#scripted-check)**
- **Metric:** **[Measure implementations on real cases](../../quest_ai_runner/intelligence/critical_thinking/SPECS.md#metric-for-run-quest-work-unasked-when-allowed-goal-routing):** The pass rate, passed cases out of cases run, of the live implementation on the rule's cases, recorded as a row of the results file pinned to the commit and the cases hash; a rule holds or does not, so the implementations are never ranked and a deliberately broken baseline must fail the same cases. Cannot see: How well a real fast-tier judge reads scope is not measured here; it is the same cases run with a model provider, by decision.
  - **Formula:** [(measurement-harness, 0.3333), (labelled-answer-check, 0.3333), (scripted-check, 0.3333)]
  - **Measured by:**
    - **[measurement-harness](../../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)**
    - **[labelled-answer-check](../../quest_ai_runner/self/measuring_methods/SPECS.md#labelled-answer-check)**
    - **[scripted-check](../../quest_ai_runner/self/measuring_methods/SPECS.md#scripted-check)**

#### Top implementations of Run Quest work unasked when allowed

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Scripted-Client Gate Evaluation Arm (`live_pass`) | 100% (12 of 12 cases) | free | selected |

**How it is scored:** **[Measure implementations on real cases](../../quest_ai_runner/intelligence/critical_thinking/SPECS.md#metric-for-run-quest-work-unasked-when-allowed-gate-an-autopilot-pass)**. The pass rate, passed cases out of cases run, of the live implementation on the rule's cases, recorded as a row of the results file pinned to the commit and the cases hash; a rule holds or does not, so the implementations are never ranked and a deliberately broken baseline must fail the same cases.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

## One level below

This intent is implemented by the sub-intents and solutions below it; each shows whether it goes deeper. A link to SPECS.md goes to a solution with no page of its own: its full specification, with its implementations, is there.

- **[Run Quest work unasked when allowed](SPECS.md#quest-autopilot)**: Run Quest work unasked only when the person allows it.

## Specification files

- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)
- Specifications: [intent.csv](intent.csv), [problems.csv](problems.csv), [ideals.csv](ideals.csv), [solutions.csv](solutions.csv), [implementations.csv](implementations.csv), [metrics.csv](metrics.csv)

*Generated from the CSV files beside this page by `esoi readmes`. Edit the CSV files, not this page.*
