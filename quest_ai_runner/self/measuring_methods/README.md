# Naming the ways of measuring that Quest's metrics use

**Vision statement:** Each metric of the runner says how it is measured by naming the shared ways of measuring that carry it out and answering their questions, so no way of measuring is written again for each metric.

Breadcrumb: [Top](../../../esoi/README.md) > [Quest Self](../README.md) > Naming the ways of measuring that Quest's metrics use

This sub-intent is an implementation of the solution `system-integrity` of its parent intent [`self`](../README.md). Opportunities: A metric that scores cases, runs scripted checks, reads a set of returned items or replays real requests reuses the way of measuring that ESOI or the hub already defines for it, and a change to that way of measuring reaches every metric that names it.

## How the solutions fit together

Measuring Methods adopts, by reference, the ways of measuring that the runner's metrics name: Real measurement runs a metric's cases, Scripted check, Labelled-answer check and Reference-set check decide each case, Built World builds the accounts and records a request acts on, Resource metering counts what a case costs, Real-use replay, Outcome observation and Second reading read what people really asked and did, Parent confirmation holds a part to the whole it serves, Measurement policy bounds what a run may spend and Measurement quality rates a measure on a scale. Integrity keeps them true to the metrics that name them.

## One level below

This intent is implemented by the sub-intents and solutions below it; each shows whether it goes deeper.

- measurement-harness (solution with no page of its own, its implementations are in this intent's specifications)
- when-metrics-are-run (solution with no page of its own, its implementations are in this intent's specifications)
- scripted-check (solution with no page of its own, its implementations are in this intent's specifications)
- labelled-answer-check (solution with no page of its own, its implementations are in this intent's specifications)
- reference-set-check (solution with no page of its own, its implementations are in this intent's specifications)
- resource-metering (solution with no page of its own, its implementations are in this intent's specifications)
- real-use-replay (solution with no page of its own, its implementations are in this intent's specifications)
- second-reading (solution with no page of its own, its implementations are in this intent's specifications)
- outcome-observation (solution with no page of its own, its implementations are in this intent's specifications)
- parent-confirmation (solution with no page of its own, its implementations are in this intent's specifications)
- measure-measurement-quality (solution with no page of its own, its implementations are in this intent's specifications)
- built-world (solution with no page of its own, its implementations are in this intent's specifications)

## Solutions at a glance

| Solution | Handle | Entry call | Selected implementation | Metric |
|---|---|---|---|---|
| measurement-harness | `measurement-harness` | no entry declared | none selected | none yet |
| when-metrics-are-run | `when-metrics-are-run` | no entry declared | none selected | none yet |
| scripted-check | `scripted-check` | no entry declared | none selected | none yet |
| labelled-answer-check | `labelled-answer-check` | no entry declared | none selected | none yet |
| reference-set-check | `reference-set-check` | no entry declared | none selected | none yet |
| resource-metering | `resource-metering` | no entry declared | none selected | none yet |
| real-use-replay | `real-use-replay` | no entry declared | none selected | none yet |
| second-reading | `second-reading` | no entry declared | none selected | none yet |
| outcome-observation | `outcome-observation` | no entry declared | none selected | none yet |
| parent-confirmation | `parent-confirmation` | no entry declared | none selected | none yet |
| measure-measurement-quality | `measure-measurement-quality` | no entry declared | none selected | none yet |
| built-world | `built-world` | no entry declared | none selected | none yet |

## Solutions from a library

- [Real measurement](../../../../evolvable-structure/implementations/python/esoi/optimization/README.md) (`measurement-harness`): A metric informs a choice only when its value comes from the implementation as it is truly used. Adopted from the library `esoi`.
- [Measurement policy](../../../../evolvable-structure/implementations/python/esoi/optimization/README.md) (`when-metrics-are-run`): Measurement is made only where what may be learned is worth more than it costs, so a measurement that cannot change a decision is declined: one whose outcome is already known, one of an implementation that cannot surpass a result already kept, or one that others have measured well enough. Adopted from the library `esoi`.
- [Scripted check](../../../../evolvable-structure/implementations/python/esoi/optimization/README.md) (`scripted-check`): Gives a cheap verdict, the same each time it is run, on whether what is run keeps its promise, with no model's judgement involved. Adopted from the library `esoi`.
- [Labelled-answer check](../../../../evolvable-structure/implementations/python/esoi/optimization/README.md) (`labelled-answer-check`): Scores an implementation's answers against labelled cases and the answers the labellers accept, and, for one that learns from labelled cases, only on cases it did not learn from, so the result predicts new cases. Adopted from the library `esoi`.
- [Reference-set check](../../../../evolvable-structure/implementations/python/esoi/optimization/README.md) (`reference-set-check`): Decides whether a returned set holds every item that was needed, nothing that is forbidden, and no more than can be used. Adopted from the library `esoi`.
- [Resource metering](../../../../evolvable-structure/implementations/python/esoi/optimization/README.md) (`resource-metering`): Counts what each case costs in time, model calls and money, and fails a case that exceeds the bounds a person will wait and pay for. Adopted from the library `esoi`.
- [Real-use replay](../../../../evolvable-structure/implementations/python/esoi/optimization/README.md) (`real-use-replay`): Turns real requests into test cases without their words leaving the deployment that holds them. Adopted from the library `esoi`.
- [Second reading](../../../../evolvable-structure/implementations/python/esoi/optimization/metric_refinement/measurement-quality/README.md) (`second-reading`): Shows how far a reading (a label, a grade, a verdict) repeats, by how often a second, independent reader gives the same one. Adopted from the library `esoi`.
- [Outcome observation](../../../../evolvable-structure/implementations/python/esoi/optimization/metric_refinement/measurement-quality/likelihood_calibration/README.md) (`outcome-observation`): Gives every measure a ground truth from real use: what people kept, changed or undid of its results. Adopted from the library `esoi`.
- [Parent confirmation](../../../../evolvable-structure/implementations/python/esoi/optimization/README.md) (`parent-confirmation`): Holds a part to the whole it serves, so a part's gain that costs the whole is never selected. Adopted from the library `esoi`.
- [Measurement quality](../../../../evolvable-structure/implementations/python/esoi/optimization/metric_refinement/measurement-quality/README.md) (`measure-measurement-quality`): Carries out metric-measurement-quality for measure-rating. Adopted from the library `esoi`.
- [Built World](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/world/README.md) (`built-world`): The accounts and records a request acts on, and the outside services it calls, are built for each case and the request is run end to end in them, so what changed can be checked against what must and must not change. Adopted from the library `hub`.

## Where to go next

- Parent intent: [Quest Self](../README.md)
- Repository: [top README](../../../README.md)
- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)
- Specifications: [intent.csv](intent.csv), [solutions.csv](solutions.csv)

---

## The full specifications

### Solutions

| Solution | Handle | Selected | Metric |
|---|---|---|---|
| measurement-harness | `measurement-harness` | none selected | none yet |
| when-metrics-are-run | `when-metrics-are-run` | none selected | none yet |
| scripted-check | `scripted-check` | none selected | none yet |
| labelled-answer-check | `labelled-answer-check` | none selected | none yet |
| reference-set-check | `reference-set-check` | none selected | none yet |
| resource-metering | `resource-metering` | none selected | none yet |
| real-use-replay | `real-use-replay` | none selected | none yet |
| second-reading | `second-reading` | none selected | none yet |
| outcome-observation | `outcome-observation` | none selected | none yet |
| parent-confirmation | `parent-confirmation` | none selected | none yet |
| measure-measurement-quality | `measure-measurement-quality` | none selected | none yet |
| built-world | `built-world` | none selected | none yet |


*Generated from the CSV files beside this page by `esoi readmes`. Edit the CSV files, not this page.*
