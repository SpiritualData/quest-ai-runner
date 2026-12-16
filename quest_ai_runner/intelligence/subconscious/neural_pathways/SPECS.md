# Specifications of neural_pathways

*Generated from the CSV files in this folder by `esoi check --write-docs` (or `esoi specs pages`). You may edit the fields below, here on GitHub or in an editor: write each field as `**Name**: text`, a list as bullets, a new specification as a `### new` heading with its fields under the kind it belongs to. A field written by a person carries `[human]` inside its bold name (generated; leave it as it is). Then run `esoi specs apply`, which writes your changes into the CSV files; `esoi check` reports a page with changes not yet applied. Lines that start with `>` are generated and are not read back.*

**Go to**: [Overview of this folder](README.md) · Part of intent: [Subconscious](../SPECS.md#subconscious)

## Implementations

### neural-pathways:quest_turn

<!-- esoi-base: solution_id=507c4b23 name=98a1c7e1 description=7cb94e08 advantages=f30613f3 disadvantages=c96ac901 artifacts=eb4f0790 -->

**Solution id**: [neural-pathways](../SPECS.md#neural-pathways) (Neural Pathways)

**Name**: Quest turn reads ahead

**Description**: Runs the hub's read-ahead inside a Quest turn: the steps a person's similar requests took are read from the log the host supplies, the ones that change nothing run through the planner's own reads and tools before the first plan, and the turn's steps are recorded when it ends.

**Advantages**: The planner can answer at its first step, and each person's log stays their own.

**Disadvantages**: A turn with no log wired reads nothing ahead.

**Artifacts**:
- [quest_ai_runner/intelligence/subconscious/neural_pathways/turn_pathways.py](turn_pathways.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

## Metrics

### metric-quest-reads-ready

<!-- esoi-base: record=930c10ec cascading_conditionals=2b4e5f28 cascading_conditionals_when=316e4b9b solution_ids=507c4b23 measuring_solution_ids=ef3edf3e parameters=77f8f7ca command=b4327622 -->

**Record**: The share of scripted turns passed: the learned reads run before the first plan inside the time budget, a step that changes the account never runs ahead, and one person's log never reaches another's turn. Cannot see: Whether the planner then needs fewer calls is seen only on a real turn.

**Cascading conditionals**:
- idea [kind=idea | scale=default | tier=1]
  - **When**: a new way of reading ahead is described
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When**: the entry exists: scripted turns with no model call
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When**: the offline cases pass: one real turn against a dev account

**Solution ids**:
- [neural-pathways](../SPECS.md#neural-pathways) (Neural Pathways)

**Measuring solution ids**:
- [measurement-harness](../../../self/measuring_methods/SPECS.md#measurement-harness)
- [scripted-check](../../../self/measuring_methods/SPECS.md#scripted-check)

**Parameters**: {"measurement-harness": "One kind of case: scripted turns, offline then one real run. A turn passes when the learned reads run before the first plan inside the time budget, a step that changes the account never runs ahead, and one person's log never reaches another's turn. Better means: the share of scripted turns passed rises (gate: all pass). The purpose: the reads a person's similar requests always needed are done before the first plan, and nothing which changes the account runs ahead. Cascade: idea, offline, one.", "scripted-check": "The promises: the learned reads run before the first plan inside the time budget; a step that changes the account never runs ahead; one person's log never reaches another's turn. The situations that would break a person: a write step run early, or another person's reads leaking into their turn."}

**Command**: esoi run quest_reads_ready --impl quest_turn

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Name**: text` to fill one): Name, Purpose, Limitations, Expiration, Ideal ids, Parent metric ids.
