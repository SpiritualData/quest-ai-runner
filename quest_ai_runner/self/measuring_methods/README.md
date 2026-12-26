# Measuring Solutions

**Vision statement:** Every metric of the runner applies a measuring solution with Quest's own parameters, and no measure is written twice.

Breadcrumb: [Top](../../../esoi/README.md) > [Quest Self](../README.md) > Measuring Solutions

This sub-intent is an implementation of the solution `verify-system-integrity` of its parent intent [`self`](../README.md).

**Opportunities:** A metric that scores cases, runs scripted checks, reads a set of returned items or replays real requests reuses the way of measuring that ESOI or the hub already defines for it, and a change to that way of measuring reaches every metric that names it.

**Description:** The runner's measuring hierarchy, mirroring ESOI's Measuring Solutions: it adopts, by reference, each measuring solution that a metric of the runner applies, from the library or the hub that defines it and keeping that id as the local id, and holds no measuring solution of its own. Each metric names the measuring solutions it applies in measuring_solution_ids and answers their questions in its parameters.

**Advantages:** One definition per way of measuring, with each metric's own answers beside it in the metric's parameters.

**Disadvantages:** The model judge (response quality) stays with the solution that adopts it in critical thinking, and the decision check is not named by any metric here, so this folder holds only the ways of measuring adopted from ESOI and the hub's built world.

## How the solutions fit together

Measuring Solutions adopts, by reference, the ways of measuring that the runner's metrics name: Measure implementations on real cases runs a metric's cases, Check promises with scripts, Check answers against labels and Check returned sets against references decide each case, Build a world for a request to act on builds the accounts and records a request acts on, Meter case resources counts what a case costs, Replay real use, Observe outcomes of results and Compare second readings read what people really asked and did, Confirm against the parent metric holds a part to the whole it serves, Run metrics when they can change a decision bounds what a run may spend and Measure measurement quality rates a measure on a scale. Verify system integrity keeps them true to the metrics that name them.

## Definitions

- **Hub** ([defined in Quest AI Runner](../../../esoi/README.md)): The AI Hub of Hubs, the shared library that does the thinking any product could use: choosing what to read, planning, calling AI models, checking the work and learning from corrections.
- **Quest** ([defined in Quest AI Runner](../../../esoi/README.md)): The app where a person keeps what they are working toward, with its goals, habits, notes and tasks.
- **A quest** ([defined in Quest AI Runner](../../../esoi/README.md)): One thing a person is working toward in Quest, with everything recorded about it.
- **Representative** ([defined in Quest AI Runner](../../../esoi/README.md)): The AI character that answers for a person or a team in Quest.

## Code view

Each solution as a function call: inputs by position, parameters by name, outputs on the left.

```python
measurement_harness()
when_metrics_are_run()
scripted_check()
labelled_answer_check()
reference_set_check()
resource_metering()
real_use_replay()
second_reading()
outcome_observation()
parent_confirmation()
measure_measurement_quality()
build_a_world_for_a_request_to_act_on()
```

## Solutions

### [measurement-harness](SPECS.md#measurement-harness) ([`measurement-harness`](SPECS.md#measurement-harness))

- **Used by:** [Verify system integrity](../SPECS.md#verify-system-integrity)
- **Entry call:** No entry declared
- **Selected implementation:** None selected

### [when-metrics-are-run](SPECS.md#when-metrics-are-run) ([`when-metrics-are-run`](SPECS.md#when-metrics-are-run))

- **Used by:** [Verify system integrity](../SPECS.md#verify-system-integrity)
- **Entry call:** No entry declared
- **Selected implementation:** None selected

### [scripted-check](SPECS.md#scripted-check) ([`scripted-check`](SPECS.md#scripted-check))

- **Used by:** [Verify system integrity](../SPECS.md#verify-system-integrity)
- **Entry call:** No entry declared
- **Selected implementation:** None selected

### [labelled-answer-check](SPECS.md#labelled-answer-check) ([`labelled-answer-check`](SPECS.md#labelled-answer-check))

- **Used by:** [Verify system integrity](../SPECS.md#verify-system-integrity)
- **Entry call:** No entry declared
- **Selected implementation:** None selected

### [reference-set-check](SPECS.md#reference-set-check) ([`reference-set-check`](SPECS.md#reference-set-check))

- **Used by:** [Verify system integrity](../SPECS.md#verify-system-integrity)
- **Entry call:** No entry declared
- **Selected implementation:** None selected

### [resource-metering](SPECS.md#resource-metering) ([`resource-metering`](SPECS.md#resource-metering))

- **Used by:** [Verify system integrity](../SPECS.md#verify-system-integrity)
- **Entry call:** No entry declared
- **Selected implementation:** None selected

### [real-use-replay](SPECS.md#real-use-replay) ([`real-use-replay`](SPECS.md#real-use-replay))

- **Used by:** [Verify system integrity](../SPECS.md#verify-system-integrity)
- **Entry call:** No entry declared
- **Selected implementation:** None selected

### [second-reading](SPECS.md#second-reading) ([`second-reading`](SPECS.md#second-reading))

- **Used by:** [Verify system integrity](../SPECS.md#verify-system-integrity)
- **Entry call:** No entry declared
- **Selected implementation:** None selected

### [outcome-observation](SPECS.md#outcome-observation) ([`outcome-observation`](SPECS.md#outcome-observation))

- **Used by:** [Verify system integrity](../SPECS.md#verify-system-integrity)
- **Entry call:** No entry declared
- **Selected implementation:** None selected

### [parent-confirmation](SPECS.md#parent-confirmation) ([`parent-confirmation`](SPECS.md#parent-confirmation))

- **Used by:** [Verify system integrity](../SPECS.md#verify-system-integrity)
- **Entry call:** No entry declared
- **Selected implementation:** None selected

### [measure-measurement-quality](SPECS.md#measure-measurement-quality) ([`measure-measurement-quality`](SPECS.md#measure-measurement-quality))

- **Used by:** [Verify system integrity](../SPECS.md#verify-system-integrity)
- **Entry call:** No entry declared
- **Selected implementation:** None selected

### [build-a-world-for-a-request-to-act-on](SPECS.md#build-a-world-for-a-request-to-act-on) ([`build-a-world-for-a-request-to-act-on`](SPECS.md#build-a-world-for-a-request-to-act-on))

- **Used by:** [Verify system integrity](../SPECS.md#verify-system-integrity)
- **Entry call:** No entry declared
- **Selected implementation:** None selected

## One level below

This intent is implemented by the sub-intents and solutions below it; each shows whether it goes deeper. A link to SPECS.md goes to a solution with no page of its own: its full specification, with its implementations, is there.

- **[measurement-harness](SPECS.md#measurement-harness)**
- **[when-metrics-are-run](SPECS.md#when-metrics-are-run)**
- **[scripted-check](SPECS.md#scripted-check)**
- **[labelled-answer-check](SPECS.md#labelled-answer-check)**
- **[reference-set-check](SPECS.md#reference-set-check)**
- **[resource-metering](SPECS.md#resource-metering)**
- **[real-use-replay](SPECS.md#real-use-replay)**
- **[second-reading](SPECS.md#second-reading)**
- **[outcome-observation](SPECS.md#outcome-observation)**
- **[parent-confirmation](SPECS.md#parent-confirmation)**
- **[measure-measurement-quality](SPECS.md#measure-measurement-quality)**
- **[build-a-world-for-a-request-to-act-on](SPECS.md#build-a-world-for-a-request-to-act-on)**

## Solutions from a library

- [Measure implementations on real cases](../../../../evolvable-structure/implementations/python/esoi/optimization/README.md) (`measurement-harness`): A metric informs a choice only when its value comes from the implementation as it is truly used. Adopted from the library `esoi`.
- [Run metrics when they can change a decision](../../../../evolvable-structure/implementations/python/esoi/optimization/README.md) (`when-metrics-are-run`): Measures only where what may be learned is worth more than the cost, so a measurement that cannot change a decision is declined: one whose outcome is already known, one of an implementation that cannot surpass a result already kept, or one that others have measured well enough. Adopted from the library `esoi`.
- [Check promises with scripts](../../../../evolvable-structure/implementations/python/esoi/optimization/README.md) (`scripted-check`): Gives a fast, free and repeatable pass or fail on whether a built thing keeps a written promise, with no AI model's judgement involved. Adopted from the library `esoi`.
- [Check answers against labels](../../../../evolvable-structure/implementations/python/esoi/optimization/README.md) (`labelled-answer-check`): Gives an honest, repeatable accuracy figure for an implementation that answers questions with known correct answers. Adopted from the library `esoi`.
- [Check returned sets against references](../../../../evolvable-structure/implementations/python/esoi/optimization/README.md) (`reference-set-check`): Gives a pass or fail for each case, so a step that returns a set is judged on what it returned instead of on a general impression. Adopted from the library `esoi`.
- [Meter case resources](../../../../evolvable-structure/implementations/python/esoi/optimization/README.md) (`resource-metering`): Keeps every case within the time and money the owner accepts, and shows which results were cheap only by chance. Adopted from the library `esoi`.
- [Replay real use](../../../../evolvable-structure/implementations/python/esoi/optimization/README.md) (`real-use-replay`): Judges a system on requests people really made, taken from a deployment's own record. Adopted from the library `esoi`.
- [Compare second readings](../../../../evolvable-structure/implementations/python/esoi/optimization/provide_measuring_solutions/measuring/metric_refinement/measurement-quality/README.md) (`second-reading`): Shows whether a reading is reproducible, not whether it is right, so no known correct answer is needed. Adopted from the library `esoi`.
- [Observe outcomes of results](../../../../evolvable-structure/implementations/python/esoi/optimization/provide_measuring_solutions/measuring/metric_refinement/measurement-quality/likelihood_calibration/README.md) (`outcome-observation`): Gives every measure a ground truth from real use by linking each result to what the person did next: kept it, edited it, undid it or asked again. Adopted from the library `esoi`.
- [Confirm against the parent metric](../../../../evolvable-structure/implementations/python/esoi/optimization/README.md) (`parent-confirmation`): Checks the leading implementations of a part against the whole it serves, because the part's own measure can rank them differently from the whole. Adopted from the library `esoi`.
- [Measure measurement quality](../../../../evolvable-structure/implementations/python/esoi/optimization/provide_measuring_solutions/measuring/metric_refinement/measurement-quality/README.md) (`measure-measurement-quality`): A measure is relied on only as far as its result shows whether the solution it measures fulfils its role, and that can be judged from the measure's written specification before anyone runs it. Adopted from the library `esoi`.
- [Build a world for a request to act on](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/self/integrity/measuring_methods/README.md) (`build-a-world-for-a-request-to-act-on`): The accounts and records a request acts on, and the outside services it calls, are built for each case and the request is run end to end in them, so what changed can be checked against what must and must not change. Adopted from the library `hub`.

## Specification files

- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)
- Specifications: [intent.csv](intent.csv), [solutions.csv](solutions.csv)

*Generated from the CSV files beside this page by `esoi readmes`. Edit the CSV files, not this page.*
