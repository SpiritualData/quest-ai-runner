# Specifications of measuring_methods

**Naming the ways of measuring that Quest's metrics use**
*Generated from the CSV files in this folder by `esoi check --write-docs` (or `esoi specs pages`). You may edit the fields below, here on GitHub or in an editor: write each field as `**Name**: text`, a list as bullets, a new specification as a `### new` heading with its fields under the kind it belongs to. A field written by a person carries `[human]` inside its bold name (generated; leave it as it is). Then run `esoi specs apply`, which writes your changes into the CSV files; `esoi check` reports a page with changes not yet applied. Lines that start with `>` are generated and are not read back.*

**Go to**: [Overview of this folder](README.md) · Parent intent: [Quest Self](../SPECS.md#self)

## Intent

### measuring_methods

<!-- esoi-base: name=ddd2cacc vision_statement=06f2157b implements=8509050a opportunities=1e2268f3 disadvantages=8f056259 advantages=47868d99 description=93303baf solution_coherence=8743a401 -->

**Name**: Naming the ways of measuring that Quest's metrics use

**Vision statement**: Each metric of the runner says how it is measured by naming the shared ways of measuring that carry it out and answering their questions, so no way of measuring is written again for each metric.

**Implements**: [system-integrity](../SPECS.md#system-integrity) (Integrity)

**Opportunities**: A metric that scores cases, runs scripted checks, reads a set of returned items or replays real requests reuses the way of measuring that ESOI or the hub already defines for it, and a change to that way of measuring reaches every metric that names it.

**Disadvantages**: The model judge (response quality) stays with the solution that adopts it in critical thinking, and the decision check is not named by any metric here, so this folder holds only the ways of measuring adopted from ESOI and the hub's built world.

**Advantages**: One definition per way of measuring, with each metric's own answers beside it in the metric's parameters.

**Description**: Adopts, by reference, each way of measuring that a metric of the runner names in measuring_solution_ids, from the library that defines it and keeping that library's id as the local id: ESOI for the measurement harness, measurement policy, scripted check, labelled-answer check, reference-set check, resource metering, real-use replay, second reading, outcome observation, parent confirmation and measurement quality, and the hub for the built world.

**Solution coherence**: Measuring Methods adopts, by reference, the ways of measuring that the runner's metrics name: Real measurement runs a metric's cases, Scripted check, Labelled-answer check and Reference-set check decide each case, Built World builds the accounts and records a request acts on, Resource metering counts what a case costs, Real-use replay, Outcome observation and Second reading read what people really asked and did, Parent confirmation holds a part to the whole it serves, Measurement policy bounds what a run may spend and Measurement quality rates a measure on a scale. Integrity keeps them true to the metrics that name them.

> Not filled in (add a line such as `**Artifacts**: text` to fill one): Artifacts, Solution diagram.

## Solutions

> **Solutions of this intent at a glance** (generated)
>
> - [measurement-harness](#measurement-harness) No implementation is selected yet.
> - [when-metrics-are-run](#when-metrics-are-run) No implementation is selected yet.
> - [scripted-check](#scripted-check) No implementation is selected yet.
> - [labelled-answer-check](#labelled-answer-check) No implementation is selected yet.
> - [reference-set-check](#reference-set-check) No implementation is selected yet.
> - [resource-metering](#resource-metering) No implementation is selected yet.
> - [real-use-replay](#real-use-replay) No implementation is selected yet.
> - [second-reading](#second-reading) No implementation is selected yet.
> - [outcome-observation](#outcome-observation) No implementation is selected yet.
> - [parent-confirmation](#parent-confirmation) No implementation is selected yet.
> - [measure-measurement-quality](#measure-measurement-quality) No implementation is selected yet.
> - [built-world](#built-world) No implementation is selected yet.

### measurement-harness

<!-- esoi-base: adopts=b341de7f -->

> No implementation is selected yet.

**Name**:

**Description**:

**Purpose**:

**Approach**:

**Measures of success**:

**Milestones**:

**Adopts**: @esoi/measurement-harness

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations**: text`.

> Not filled in (add a line such as `**Out of scope**: text` to fill one): Out of scope, Knowledge, Tags, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Problem ids, Ideal ids, Metric ids, Implementations, Interface name, Selected, Authoritative metric id, Change driver, Delegates to.

### when-metrics-are-run

<!-- esoi-base: adopts=1f8aa74e -->

> No implementation is selected yet.

**Name**:

**Description**:

**Purpose**:

**Approach**:

**Measures of success**:

**Milestones**:

**Adopts**: @esoi/when-metrics-are-run

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations**: text`.

> Not filled in (add a line such as `**Out of scope**: text` to fill one): Out of scope, Knowledge, Tags, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Problem ids, Ideal ids, Metric ids, Implementations, Interface name, Selected, Authoritative metric id, Change driver, Delegates to.

### scripted-check

<!-- esoi-base: adopts=10bb458d -->

> No implementation is selected yet.

**Name**:

**Description**:

**Purpose**:

**Approach**:

**Measures of success**:

**Milestones**:

**Adopts**: @esoi/scripted-check

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations**: text`.

> Not filled in (add a line such as `**Out of scope**: text` to fill one): Out of scope, Knowledge, Tags, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Problem ids, Ideal ids, Metric ids, Implementations, Interface name, Selected, Authoritative metric id, Change driver, Delegates to.

### labelled-answer-check

<!-- esoi-base: adopts=05d7f3a2 -->

> No implementation is selected yet.

**Name**:

**Description**:

**Purpose**:

**Approach**:

**Measures of success**:

**Milestones**:

**Adopts**: @esoi/labelled-answer-check

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations**: text`.

> Not filled in (add a line such as `**Out of scope**: text` to fill one): Out of scope, Knowledge, Tags, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Problem ids, Ideal ids, Metric ids, Implementations, Interface name, Selected, Authoritative metric id, Change driver, Delegates to.

### reference-set-check

<!-- esoi-base: adopts=4692fbd0 -->

> No implementation is selected yet.

**Name**:

**Description**:

**Purpose**:

**Approach**:

**Measures of success**:

**Milestones**:

**Adopts**: @esoi/reference-set-check

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations**: text`.

> Not filled in (add a line such as `**Out of scope**: text` to fill one): Out of scope, Knowledge, Tags, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Problem ids, Ideal ids, Metric ids, Implementations, Interface name, Selected, Authoritative metric id, Change driver, Delegates to.

### resource-metering

<!-- esoi-base: adopts=6d409093 -->

> No implementation is selected yet.

**Name**:

**Description**:

**Purpose**:

**Approach**:

**Measures of success**:

**Milestones**:

**Adopts**: @esoi/resource-metering

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations**: text`.

> Not filled in (add a line such as `**Out of scope**: text` to fill one): Out of scope, Knowledge, Tags, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Problem ids, Ideal ids, Metric ids, Implementations, Interface name, Selected, Authoritative metric id, Change driver, Delegates to.

### real-use-replay

<!-- esoi-base: adopts=62796335 -->

> No implementation is selected yet.

**Name**:

**Description**:

**Purpose**:

**Approach**:

**Measures of success**:

**Milestones**:

**Adopts**: @esoi/real-use-replay

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations**: text`.

> Not filled in (add a line such as `**Out of scope**: text` to fill one): Out of scope, Knowledge, Tags, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Problem ids, Ideal ids, Metric ids, Implementations, Interface name, Selected, Authoritative metric id, Change driver, Delegates to.

### second-reading

<!-- esoi-base: adopts=e838f2a0 -->

> No implementation is selected yet.

**Name**:

**Description**:

**Purpose**:

**Approach**:

**Measures of success**:

**Milestones**:

**Adopts**: @esoi/second-reading

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations**: text`.

> Not filled in (add a line such as `**Out of scope**: text` to fill one): Out of scope, Knowledge, Tags, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Problem ids, Ideal ids, Metric ids, Implementations, Interface name, Selected, Authoritative metric id, Change driver, Delegates to.

### outcome-observation

<!-- esoi-base: adopts=8900c08b -->

> No implementation is selected yet.

**Name**:

**Description**:

**Purpose**:

**Approach**:

**Measures of success**:

**Milestones**:

**Adopts**: @esoi/outcome-observation

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations**: text`.

> Not filled in (add a line such as `**Out of scope**: text` to fill one): Out of scope, Knowledge, Tags, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Problem ids, Ideal ids, Metric ids, Implementations, Interface name, Selected, Authoritative metric id, Change driver, Delegates to.

### parent-confirmation

<!-- esoi-base: adopts=5d498247 -->

> No implementation is selected yet.

**Name**:

**Description**:

**Purpose**:

**Approach**:

**Measures of success**:

**Milestones**:

**Adopts**: @esoi/parent-confirmation

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations**: text`.

> Not filled in (add a line such as `**Out of scope**: text` to fill one): Out of scope, Knowledge, Tags, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Problem ids, Ideal ids, Metric ids, Implementations, Interface name, Selected, Authoritative metric id, Change driver, Delegates to.

### measure-measurement-quality

<!-- esoi-base: adopts=d93f0d19 -->

> No implementation is selected yet.

**Name**:

**Description**:

**Purpose**:

**Approach**:

**Measures of success**:

**Milestones**:

**Adopts**: @esoi/measure-measurement-quality

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations**: text`.

> Not filled in (add a line such as `**Out of scope**: text` to fill one): Out of scope, Knowledge, Tags, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Problem ids, Ideal ids, Metric ids, Implementations, Interface name, Selected, Authoritative metric id, Change driver, Delegates to.

### built-world

<!-- esoi-base: adopts=9920679f -->

> No implementation is selected yet.

**Name**:

**Description**:

**Purpose**:

**Approach**:

**Measures of success**:

**Milestones**:

**Adopts**: @hub/built-world

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations**: text`.

> Not filled in (add a line such as `**Out of scope**: text` to fill one): Out of scope, Knowledge, Tags, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Problem ids, Ideal ids, Metric ids, Implementations, Interface name, Selected, Authoritative metric id, Change driver, Delegates to.
