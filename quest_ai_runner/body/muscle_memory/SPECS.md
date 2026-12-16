# Specifications of muscle_memory

*Generated from the CSV files in this folder by `esoi check --write-docs` (or `esoi specs pages`). You may edit the fields below, here on GitHub or in an editor: write each field as `**Name**: text`, a list as bullets, a new specification as a `### new` heading with its fields under the kind it belongs to. A field written by a person carries `[human]` inside its bold name (generated; leave it as it is). Then run `esoi specs apply`, which writes your changes into the CSV files; `esoi check` reports a page with changes not yet applied. Lines that start with `>` are generated and are not read back.*

**Go to**: [Overview of this folder](README.md) · Part of intent: [Quest Body](../SPECS.md#body)

## Implementations

### muscle-memory:quest_standard_tools

<!-- esoi-base: solution_id=c817b631 name=277830a3 description=4f7791c7 advantages=555a5bcf disadvantages=e3fbbcc5 artifacts=d4f83bd9 -->

**Solution id**: [muscle-memory](../SPECS.md#muscle-memory) (Muscle Memory)

**Name**: Quest's standard tools as practiced operations

**Description**: Every one of Quest's standard functions is a practiced-operation entry generated from the function's own definition, with example requests, steps, the reply and its kind: a read, a change whose details the person states, a change that needs another person or cannot be undone, or work whose content must be written. Composite entries cover adding a goal, placing a goal at a time, moving a goal and current goals across quests. Recalled by shared words alone, with no model call.

**Advantages**: A function cannot exist without an entry, and tests fail when an entry lacks examples, a reply or valid steps. Free, local and deterministic.

**Disadvantages**: Recalls by shared words only, so a request worded very differently is missed, and it cannot tell an unsupported request that shares words.

**Artifacts**:
- [quest_ai_runner/body/muscle_memory/standard_operations.py](standard_operations.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids, Baseline.

### muscle-memory:quest_wording_then_confirmed

<!-- esoi-base: solution_id=c817b631 name=d94fdf78 description=ea6755c7 advantages=ff4a9dd8 disadvantages=d238b2e3 artifacts=d4f83bd9 -->

**Solution id**: [muscle-memory](../SPECS.md#muscle-memory) (Muscle Memory)

**Name**: Quest entries found by meaning, confirmed and carried out directly

**Description**: The entries nearest the request in meaning (Quest's vector store) and by wording are the candidates; one fast model call confirms which the request asks for and fills its values; reads and stated changes are then carried out directly with the declared reply, held for approval when the conversation requires it, asked about when a value is missing, and correctable or undoable afterwards by a form or a follow-up message. Everything else goes to the planner.

**Advantages**: Everyday requests finish in seconds with one or two model calls, an unsupported request reaches no entry, and the person sees and can change what was run.

**Disadvantages**: One embedding and one fast model call on each request that has a candidate. The confirming model sometimes declines a request it should take, which then takes the planned path.

**Artifacts**:
- [quest_ai_runner/body/muscle_memory/standard_operations.py](standard_operations.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids, Baseline.

## Baselines

### muscle-memory:quest_labeled_examples

<!-- esoi-base: solution_id=c817b631 name=ed2177d7 description=447b938f advantages=54d895fc disadvantages=05226f7d artifacts=45e16ee7 baseline=75a6fd55 -->

**Solution id**: [muscle-memory](../SPECS.md#muscle-memory) (Muscle Memory)

**Name**: Quest's labeled examples in its hosted vector store

**Description**: The hub's nearest-labeled-examples arm over Quest's declared operations with no confirmation: whatever lies nearest is recalled.

**Advantages**: A Quest request worded unlike any declaration still reaches its operation, and a new wording is taught by adding one example to the declaration.

**Disadvantages**: One embedding for each request, and a store that must be reachable; when it is not, nothing is recalled and the planner plans as before.

**Artifacts**:
- [quest_ai_runner/body/muscle_memory/labeled_examples_store.py](labeled_examples_store.py)

**Baseline**: 2026-12-14: Nearest labeled example with no confirmation, which recalls an operation for unsupported requests too. Kept to measure against.

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

## Metrics

### metric-practiced-quest-operations

<!-- esoi-base: record=bf5152ac cascading_conditionals=db65248a cascading_conditionals_when=b5d1a51b solution_ids=c817b631 measuring_solution_ids=df7138e5 parameters=248050b3 command=df22126b -->

**Record**: On labelled Quest requests: the count of operations carried out that the request did not ask for (none is the bar), the share of supported requests carried out directly, and the seconds and model calls of each. Cannot see: Wordings nobody labelled are not represented. Seconds are measured on the dev backend and differ in production.

**Cascading conditionals**:
- idea [kind=idea | scale=default | tier=1]
  - **When**: a new way of recalling is described
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When**: the entry exists: labelled Quest wordings with no model call
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When**: the offline cases pass: one real turn against a dev account
- real [sample=full | real=yes | gate=competitive | tier=4]
  - **When**: an entry needs a real embedder or a real model to recall: the labelled Quest wordings are run with both, within the daily spending cap

**Solution ids**:
- [muscle-memory](../SPECS.md#muscle-memory) (Muscle Memory)

**Measuring solution ids**:
- [measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)
- [labelled-answer-check](../../self/measuring_methods/SPECS.md#labelled-answer-check)
- [resource-metering](../../self/measuring_methods/SPECS.md#resource-metering)

**Parameters**: {"measurement-harness": "Labelled Quest requests (add a goal, see current goals, see a day, move a goal), run offline in full, then one sampled real run, then a full real run (competitive gate). Three arms compare: the standard tools, labelled examples, and wording-then-confirmed (capped at 60 model calls per run). A request passes when it is carried out directly and only when that is what was asked. Recorded: the count of operations carried out that the request did not ask for (none is the bar), the share of supported requests carried out directly, and the seconds and model calls of each.", "labelled-answer-check": "The cases are everyday Quest requests labelled with the operation each one asks for, or none. Each arm's carried-out operations are scored against those labels: an operation the request did not ask for counts against it, and none is the bar.", "resource-metering": "Seconds and model calls are recorded for each request, because the requests must be carried out in seconds. Seconds are measured on the dev backend."}

**Command**: esoi run practiced_quest_operations --impl quest_standard_tools; esoi run practiced_quest_operations --impl quest_labeled_examples; esoi run practiced_quest_operations --impl quest_wording_then_confirmed --max-calls 60

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Name**: text` to fill one): Name, Purpose, Limitations, Expiration, Ideal ids, Parent metric ids.
