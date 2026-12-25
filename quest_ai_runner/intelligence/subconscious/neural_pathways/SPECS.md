# Specifications of neural_pathways

*Generated from the CSV files in this folder by `esoi check --write-docs` (or `esoi specs pages`). You may edit the fields below, here on GitHub or in an editor: write each field as `**Name**: text`, a list as bullets, a new specification as a `### new` heading with its fields under the kind it belongs to. A field written by a person carries `[human]` inside its bold name (generated; leave it as it is). Then run `esoi specs apply`, which writes your changes into the CSV files; `esoi check` reports a page with changes not yet applied. Lines that start with `>` are generated and are not read back.*

**Go to**: [Overview of this folder](README.md) · Part of intent: [Subconscious](../SPECS.md#subconscious)

## Implementations

### offer-steps-that-similar-requests-needed:quest_turn

<!-- esoi-base: name=e4543f5e description=7cb94e08 advantages=f30613f3 disadvantages=c96ac901 solution_id=3ba21ac1 uses_solution_ids=61eb08a5 archived=32b21f5f -->

**Name:** Quest Turn Reads Ahead

**Description:** Runs the hub's read-ahead inside a Quest turn: the steps a person's similar requests took are read from the log the host supplies, the ones that change nothing run through the planner's own reads and tools before the first plan, and the turn's steps are recorded when it ends.

**Advantages:** The planner can answer at its first step, and each person's log stays their own.

**Disadvantages:** A turn with no log wired reads nothing ahead.

**Solution id:** [offer-steps-that-similar-requests-needed](../SPECS.md#offer-steps-that-similar-requests-needed) (Offer steps that similar requests needed)

**Uses solution ids:**
- @esoi/evolve-python-code

**Archived:** 2026-12-25: retired; The old request loop is removed and the request flow reads no practiced steps ahead. Last commit holding this code: fadee15a21e828bd4f9692a5184be5aca2207b3a

> Not filled in (add a line such as `**Artifacts:** text` to fill one): Artifacts, Sub intent.

## Metrics

### Metric for Offer steps that similar requests needed

<!-- esoi-base: purpose=930c10ec cascading_conditionals=2b4e5f28 formula=99ce181c cascading_conditionals_when=316e4b9b solution_ids=3ba21ac1 measuring_solution_ids=ef3edf3e command=47caa200 -->

**Metric id:** metric-quest-reads-ready · **Measures:** [offer-steps-that-similar-requests-needed](../SPECS.md#offer-steps-that-similar-requests-needed)

**Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](../../../self/measuring_methods/SPECS.md#measurement-harness))
> - **scripted-check** ([scripted-check](../../../self/measuring_methods/SPECS.md#scripted-check))

**Purpose:** The share of scripted turns passed: the learned reads run before the first plan inside the time budget, a step that changes the account never runs ahead, and one person's log never reaches another's turn. Cannot see: Whether the planner then needs fewer calls is seen only on a real turn.

**Cascading conditionals:**
- idea [kind=idea | scale=default | tier=1]
  - **When:** a new way of reading ahead is described
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When:** the entry exists: scripted turns with no model call
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When:** the offline cases pass: one real turn against a dev account

**Solution ids:**
- [offer-steps-that-similar-requests-needed](../SPECS.md#offer-steps-that-similar-requests-needed) (Offer steps that similar requests needed)

**Measuring solution ids:**
- [measurement-harness](../../../self/measuring_methods/SPECS.md#measurement-harness)
- [scripted-check](../../../self/measuring_methods/SPECS.md#scripted-check)

**Command:** none (its component measured only the old request loop)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Expiration, Parameters, Ideal ids, Parent metric ids.
