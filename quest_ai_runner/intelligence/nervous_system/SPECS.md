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

<!-- esoi-base: record=5a9d7181 cascading_conditionals=4a64665a cascading_conditionals_when=03400aac solution_ids=f01c5d3e measuring_solution_ids=ef3edf3e parameters=b071af08 command=ef373807 parent_metric_ids=fc148c94 -->

**Record**: The pass rate, passed cases out of cases run, of the live implementation on the rule's cases, recorded as a row of the results file pinned to the commit and the cases hash; a rule holds or does not, so the implementations are never ranked and a deliberately broken baseline must fail the same cases. Cannot see: Measures delivery and detail, not whether the brain chose to confirm instead of act (that is route-a-message).

**Cascading conditionals**:
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When**: the quest_decision_sink offline arm of escalate_to_a_human runs the whole case set with no model call

**Solution ids**:
- [quest-decision-requests](../../consciousness/SPECS.md#quest-decision-requests) (Quest Decision Requests)

**Measuring solution ids**:
- [measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)
- [scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)

**Parameters**: {"measurement-harness": "One kind of case: offline cases with a fake Quest client, no model called; pass rate (passed cases out of cases run) of the live implementation, gate: all pass. A rule holds or does not, so implementations are never ranked and a deliberately broken baseline must fail the same cases. Better means: maximise the share of escalations that reach a named person with the detail needed to decide; minimise unaddressed and duplicate asks, and default safely to hold when no one answers.", "scripted-check": "The promises: assignee fallback chain and never an unaddressed ask, kind, hold or proceed default, deadline, review link, team routing, no duplicate open asks, backend failure handled. The situation that would break a person relying on them: an ask that reaches no one, or reaches them without what they need to decide."}

**Command**: esoi run escalate_to_a_human --impl quest_decision_sink

**Parent metric ids**:
- [metric-watch-a-run](../../../esoi/SPECS.md#metric-watch-a-run)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Name**: text` to fill one): Name, Purpose, Limitations, Expiration, Ideal ids.
