# Specifications of nervous_system

*Generated from the CSV files in this folder by `esoi check --write-docs` (or `esoi specs pages`). You may edit the fields below, here on GitHub or in an editor: write each field as `**Name**: text`, a list as bullets, a new specification as a `### new` heading with its fields under the kind it belongs to. A field written by a person carries `[human]` inside its bold name (generated; leave it as it is). Then run `esoi specs apply`, which writes your changes into the CSV files; `esoi check` reports a page with changes not yet applied. Lines that start with `>` are generated and are not read back.*

**Go to**: [Overview of this folder](README.md) · Part of intent: [Intelligence](../SPECS.md#intelligence)

## Implementations

### signal-risks-before-risky-steps:overseer

<!-- esoi-base: name=91e291f4 description=5adac62c advantages=abbac505 disadvantages=7d69fbac solution_id=e001f01b uses_solution_ids=345a2011 archived=52c5216b -->

**Name:** Digest-Driven Overseer

**Description:** Builds a capped compact digest of the run, makes one structured model call with a fixed prompt and tool schema, validates the answer against the five signals, and returns proceed on any error, non-object response or unknown signal.

**Advantages:** Very low token cost, safe by default, and cannot distort a run without an explicit signal. Selected because: RunnerConfig.overseer

**Disadvantages:** Quality rests on the digest keeping the right evidence and on a model deciding well, and the live signal match is unmeasured.

**Solution id:** [signal-risks-before-risky-steps](../SPECS.md#signal-risks-before-risky-steps) (Signal risks before risky steps)

**Uses solution ids:**
- [call-a-vendors-model](../../world/model_plumbing/SPECS.md#call-a-vendors-model) (Call a vendor's model)
- [quest-decision-requests](../../../esoi/request-and-decision-routing/SPECS.md#quest-decision-requests) (Send a decision to the person it belongs to)
- @esoi/evolve-python-code

**Archived:** 2026-12-25: retired; The old request loop is removed and the hub's request flow answers every turn and task. Last commit holding this code: fadee15a21e828bd4f9692a5184be5aca2207b3a

> Not filled in (add a line such as `**Artifacts:** text` to fill one): Artifacts, Sub intent.

## Metrics

### Metric for Send a decision to the person it belongs to

<!-- esoi-base: purpose=5a9d7181 cascading_conditionals=4a64665a formula=99ce181c cascading_conditionals_when=03400aac solution_ids=f01c5d3e measuring_solution_ids=ef3edf3e command=ef373807 parent_metric_ids=fc148c94 -->

**Metric id:** metric-escalate-to-a-human · **Measures:** [quest-decision-requests](../../../esoi/request-and-decision-routing/SPECS.md#quest-decision-requests)

**Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness))
> - **scripted-check** ([scripted-check](../../self/measuring_methods/SPECS.md#scripted-check))

**Purpose:** The pass rate, passed cases out of cases run, of the live implementation on the rule's cases, recorded as a row of the results file pinned to the commit and the cases hash; a rule holds or does not, so the implementations are never ranked and a deliberately broken baseline must fail the same cases. Cannot see: Measures delivery and detail, not whether the brain chose to confirm instead of act (that is route-a-message).

**Cascading conditionals:**
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When:** the quest_decision_sink offline arm of escalate_to_a_human runs the whole case set with no model call

**Solution ids:**
- [quest-decision-requests](../../../esoi/request-and-decision-routing/SPECS.md#quest-decision-requests) (Send a decision to the person it belongs to)

**Measuring solution ids:**
- [measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)
- [scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)

**Command:** esoi run escalate_to_a_human --impl quest_decision_sink

**Parent metric ids:**
- [metric-watch-a-run](../../../esoi/SPECS.md#metric-for-signal-risks-before-risky-steps)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Expiration, Parameters, Ideal ids.
