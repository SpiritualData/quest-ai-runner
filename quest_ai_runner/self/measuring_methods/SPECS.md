# Specifications of measuring_methods

**Measuring Solutions**
*Generated from the CSV files in this folder by `esoi check --write-docs` (or `esoi specs pages`). You may edit the fields below, here on GitHub or in an editor: write each field as `**Name**: text`, a list as bullets, a new specification as a `### new` heading with its fields under the kind it belongs to. A field written by a person carries `[human]` inside its bold name (generated; leave it as it is). Then run `esoi specs apply`, which writes your changes into the CSV files; `esoi check` reports a page with changes not yet applied. Lines that start with `>` are generated and are not read back.*

**Go to**: [Overview of this folder](README.md) · Parent intent: [Quest Self](../SPECS.md#self)

## Intent

### measuring_methods

<!-- esoi-base: name=410f0617 vision_statement=62a2d5e9 opportunities=1e2268f3 solution_coherence=eb78ec52 implements=584f0427 disadvantages=8f056259 advantages=47868d99 description=953da313 -->

**Name:** Measuring Solutions

**Vision statement:** Every metric of the runner applies a measuring solution with Quest's own parameters, and no measure is written twice.

**Opportunities:** A metric that scores cases, runs scripted checks, reads a set of returned items or replays real requests reuses the way of measuring that ESOI or the hub already defines for it, and a change to that way of measuring reaches every metric that names it.

**Solution coherence:** Measuring Solutions adopts, by reference, the ways of measuring that the runner's metrics name: Measure implementations on real cases runs a metric's cases, Check promises with scripts, Check answers against labels and Check returned sets against references decide each case, Build a world for a request to act on builds the accounts and records a request acts on, Meter case resources counts what a case costs, Replay real use, Observe outcomes of results and Compare second readings read what people really asked and did, Confirm against the parent metric holds a part to the whole it serves, Run metrics when they can change a decision bounds what a run may spend and Measure measurement quality rates a measure on a scale. Verify system integrity keeps them true to the metrics that name them.

**Implements:** [verify-system-integrity](../SPECS.md#verify-system-integrity) (Verify system integrity)

**Disadvantages:** The model judge (response quality) stays with the solution that adopts it in critical thinking, and the decision check is not named by any metric here, so this folder holds only the ways of measuring adopted from ESOI and the hub's built world.

**Advantages:** One definition per way of measuring, with each metric's own answers beside it in the metric's parameters.

**Description:** The runner's measuring hierarchy, mirroring ESOI's Measuring Solutions: it adopts, by reference, each measuring solution that a metric of the runner applies, from the library or the hub that defines it and keeping that id as the local id, and holds no measuring solution of its own. Each metric names the measuring solutions it applies in measuring_solution_ids and answers their questions in its parameters.

> Not filled in (add a line such as `**Solution diagram:** text` to fill one): Solution diagram, Definitions, Artifacts.

> **Definitions inherited from the intents above** (generated)
>
> - **Hub** ([defined in Quest AI Runner](../../../esoi/SPECS.md#quest-ai-runner)): The AI Hub of Hubs, the shared library that does the thinking any product could use: choosing what to read, planning, calling AI models, checking the work and learning from corrections.
> - **Quest** ([defined in Quest AI Runner](../../../esoi/SPECS.md#quest-ai-runner)): The app where a person keeps what they are working toward, with its goals, habits, notes and tasks.
> - **A quest** ([defined in Quest AI Runner](../../../esoi/SPECS.md#quest-ai-runner)): One thing a person is working toward in Quest, with everything recorded about it.
> - **Representative** ([defined in Quest AI Runner](../../../esoi/SPECS.md#quest-ai-runner)): The AI character that answers for a person or a team in Quest.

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
> - [build-a-world-for-a-request-to-act-on](#build-a-world-for-a-request-to-act-on) No implementation is selected yet.

### measurement-harness

<!-- esoi-base: adopts=b341de7f -->

> No implementation is selected yet.

**Name:**

**Approach:**

**Purpose:**

**Description:**

**Measures of success:**

**Milestones:**

**Adopts:** @esoi/measurement-harness

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Out of scope:** text` to fill one): Out of scope, Knowledge, Tags, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Problem ids, Ideal ids, Metric ids, Implementations, Interface name, Selected, Authoritative metric id.

### when-metrics-are-run

<!-- esoi-base: adopts=1f8aa74e -->

> No implementation is selected yet.

**Name:**

**Approach:**

**Purpose:**

**Description:**

**Measures of success:**

**Milestones:**

**Adopts:** @esoi/when-metrics-are-run

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Out of scope:** text` to fill one): Out of scope, Knowledge, Tags, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Problem ids, Ideal ids, Metric ids, Implementations, Interface name, Selected, Authoritative metric id.

### scripted-check

<!-- esoi-base: adopts=10bb458d -->

> No implementation is selected yet.

**Name:**

**Approach:**

**Purpose:**

**Description:**

**Measures of success:**

**Milestones:**

**Adopts:** @esoi/scripted-check

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Out of scope:** text` to fill one): Out of scope, Knowledge, Tags, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Problem ids, Ideal ids, Metric ids, Implementations, Interface name, Selected, Authoritative metric id.

### labelled-answer-check

<!-- esoi-base: adopts=05d7f3a2 -->

> No implementation is selected yet.

**Name:**

**Approach:**

**Purpose:**

**Description:**

**Measures of success:**

**Milestones:**

**Adopts:** @esoi/labelled-answer-check

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Out of scope:** text` to fill one): Out of scope, Knowledge, Tags, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Problem ids, Ideal ids, Metric ids, Implementations, Interface name, Selected, Authoritative metric id.

### reference-set-check

<!-- esoi-base: adopts=4692fbd0 -->

> No implementation is selected yet.

**Name:**

**Approach:**

**Purpose:**

**Description:**

**Measures of success:**

**Milestones:**

**Adopts:** @esoi/reference-set-check

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Out of scope:** text` to fill one): Out of scope, Knowledge, Tags, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Problem ids, Ideal ids, Metric ids, Implementations, Interface name, Selected, Authoritative metric id.

### resource-metering

<!-- esoi-base: adopts=6d409093 -->

> No implementation is selected yet.

**Name:**

**Approach:**

**Purpose:**

**Description:**

**Measures of success:**

**Milestones:**

**Adopts:** @esoi/resource-metering

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Out of scope:** text` to fill one): Out of scope, Knowledge, Tags, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Problem ids, Ideal ids, Metric ids, Implementations, Interface name, Selected, Authoritative metric id.

### real-use-replay

<!-- esoi-base: adopts=62796335 -->

> No implementation is selected yet.

**Name:**

**Approach:**

**Purpose:**

**Description:**

**Measures of success:**

**Milestones:**

**Adopts:** @esoi/real-use-replay

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Out of scope:** text` to fill one): Out of scope, Knowledge, Tags, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Problem ids, Ideal ids, Metric ids, Implementations, Interface name, Selected, Authoritative metric id.

### second-reading

<!-- esoi-base: adopts=e838f2a0 -->

> No implementation is selected yet.

**Name:**

**Approach:**

**Purpose:**

**Description:**

**Measures of success:**

**Milestones:**

**Adopts:** @esoi/second-reading

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Out of scope:** text` to fill one): Out of scope, Knowledge, Tags, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Problem ids, Ideal ids, Metric ids, Implementations, Interface name, Selected, Authoritative metric id.

### outcome-observation

<!-- esoi-base: adopts=8900c08b -->

> No implementation is selected yet.

**Name:**

**Approach:**

**Purpose:**

**Description:**

**Measures of success:**

**Milestones:**

**Adopts:** @esoi/outcome-observation

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Out of scope:** text` to fill one): Out of scope, Knowledge, Tags, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Problem ids, Ideal ids, Metric ids, Implementations, Interface name, Selected, Authoritative metric id.

### parent-confirmation

<!-- esoi-base: adopts=5d498247 -->

> No implementation is selected yet.

**Name:**

**Approach:**

**Purpose:**

**Description:**

**Measures of success:**

**Milestones:**

**Adopts:** @esoi/parent-confirmation

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Out of scope:** text` to fill one): Out of scope, Knowledge, Tags, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Problem ids, Ideal ids, Metric ids, Implementations, Interface name, Selected, Authoritative metric id.

### measure-measurement-quality

<!-- esoi-base: adopts=d93f0d19 -->

> No implementation is selected yet.

**Name:**

**Approach:**

**Purpose:**

**Description:**

**Measures of success:**

**Milestones:**

**Adopts:** @esoi/measure-measurement-quality

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Out of scope:** text` to fill one): Out of scope, Knowledge, Tags, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Problem ids, Ideal ids, Metric ids, Implementations, Interface name, Selected, Authoritative metric id.

### build-a-world-for-a-request-to-act-on

<!-- esoi-base: adopts=96fdda5f -->

> No implementation is selected yet.

**Name:**

**Approach:**

**Purpose:**

**Description:**

**Measures of success:**

**Milestones:**

**Adopts:** @hub/build-a-world-for-a-request-to-act-on

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Out of scope:** text` to fill one): Out of scope, Knowledge, Tags, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Problem ids, Ideal ids, Metric ids, Implementations, Interface name, Selected, Authoritative metric id.
