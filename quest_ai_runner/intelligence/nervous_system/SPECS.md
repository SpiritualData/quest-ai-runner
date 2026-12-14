# Specifications of nervous_system

*Generated from the CSV files in this folder by `esoi check --write-docs` (or `esoi specs pages`). You may edit the fields below, here on GitHub or in an editor: write each field as `**Name**: text`, a list as bullets, a new specification as a `### new` heading with its fields under the kind it belongs to. A field written by a person carries `[human]` inside its bold name (generated; leave it as it is). Then run `esoi specs apply`, which writes your changes into the CSV files; `esoi check` reports a page with changes not yet applied. Lines that start with `>` are generated and are not read back.*

**Go to**: [Overview of this folder](README.md) · Part of intent: [Intelligence](../SPECS.md#intelligence)

## Implementations

### nervous-system:overseer

<!-- esoi-base: solution_id=8c247693 name=229fc1fc description=5adac62c advantages=abbac505 disadvantages=7d69fbac artifacts=288804b2 uses_solution_ids=33ed2159 -->

**Solution id**: [nervous-system](../SPECS.md#nervous-system) (Nervous System)

**Name**: Digest-driven overseer

**Description**: Builds a capped compact digest of the run, makes one structured model call with a fixed prompt and tool schema, validates the answer against the five signals, and returns proceed on any error, non-object response or unknown signal.

**Advantages**: Very low token cost, safe by default, and cannot distort a run without an explicit signal. Selected because: RunnerConfig.overseer

**Disadvantages**: Quality rests on the digest keeping the right evidence and on a model deciding well, and the live signal match is unmeasured.

**Artifacts**:
- [quest_ai_runner/intelligence/nervous_system/area.py](area.py)

**Uses solution ids**:
- [vendor-model-caller](../../world/model_plumbing/SPECS.md#vendor-model-caller) (Vendor Model Caller)
- [quest-decision-requests](../../consciousness/SPECS.md#quest-decision-requests) (Quest Decision Requests)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent.

## Metrics

### metric-escalate-to-a-human

<!-- esoi-base: name=82ac77d1 purpose=883945ed record=3188f911 cascading_conditionals=4a64665a cascading_conditionals_when=03400aac solution_ids=f01c5d3e command=ef373807 parent_metric_ids=fc148c94 -->

**Name**: Escalation delivery and detail completeness

**Purpose**: offline cases with a fake Quest client: assignee fallback chain and never an unaddressed ask, kind, hold or proceed default, deadline, review link, team routing, duplicate open asks, backend failure Read in this direction: maximise the share of escalations that reach a named person with the detail needed to decide; minimise unaddressed and duplicate asks, and default safely to hold when no one answers. Measures delivery and detail, not whether the brain chose to confirm instead of act (that is route-a-message).

**Record**: The pass rate, passed cases out of cases run, of the live implementation on the rule's cases, recorded as a row of the results file pinned to the commit and the cases hash; a rule holds or does not, so the implementations are never ranked and a deliberately broken baseline must fail the same cases.

**Cascading conditionals**:
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When**: the quest_decision_sink offline arm of escalate_to_a_human runs the whole case set with no model call

**Solution ids**:
- [quest-decision-requests](../../consciousness/SPECS.md#quest-decision-requests) (Quest Decision Requests)

**Command**: esoi run escalate_to_a_human --impl quest_decision_sink

**Parent metric ids**:
- [metric-watch-a-run](../../../esoi/SPECS.md#metric-watch-a-run) (Overseer digest evidence and signal correctness on labelled scenarios)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Limitations**: text` to fill one): Limitations, Expiration, Ideal ids.
