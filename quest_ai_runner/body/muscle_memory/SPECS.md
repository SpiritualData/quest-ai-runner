# Specifications of muscle_memory

*Generated from the CSV files in this folder by `esoi check --write-docs` (or `esoi specs pages`). You may edit the fields below, here on GitHub or in an editor: write each field as `**Name**: text`, a list as bullets, a new specification as a `### new` heading with its fields under the kind it belongs to. A field written by a person carries `[human]` inside its bold name (generated; leave it as it is). Then run `esoi specs apply`, which writes your changes into the CSV files; `esoi check` reports a page with changes not yet applied. Lines that start with `>` are generated and are not read back.*

**Go to**: [Overview of this folder](README.md) · Part of intent: [Quest Body](../SPECS.md#body)

## Implementations

### answer-requests-with-practiced-operations:quest_standard_tools

<!-- esoi-base: name=7dc78cbf description=4f7791c7 advantages=555a5bcf disadvantages=e3fbbcc5 artifacts=d4f83bd9 solution_id=2313808d uses_solution_ids=61eb08a5 -->

**Name:** Quest's Standard Tools as Practiced Operations

**Description:** Every one of Quest's standard functions is a practiced-operation entry generated from the function's own definition, with example requests, steps, the reply and its kind: a read, a change whose details the person states, a change that needs another person or cannot be undone, or work whose content must be written. Composite entries cover adding a goal, placing a goal at a time, moving a goal and current goals across quests. Recalled by shared words alone, with no model call.

**Advantages:** A function cannot exist without an entry, and tests fail when an entry lacks examples, a reply or valid steps. Free, local and deterministic.

**Disadvantages:** Recalls by shared words only, so a request worded very differently is missed, and it cannot tell an unsupported request that shares words.

**Artifacts:**
- [quest_ai_runner/body/muscle_memory/standard_operations.py](standard_operations.py)

**Solution id:** [answer-requests-with-practiced-operations](../../../esoi/quest-operations-declaration/SPECS.md#answer-requests-with-practiced-operations) (Answer requests with practiced operations)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Baseline.

### answer-requests-with-practiced-operations:quest_wording_then_confirmed

<!-- esoi-base: name=37253f81 description=ea6755c7 advantages=ff4a9dd8 disadvantages=d238b2e3 artifacts=d4f83bd9 solution_id=2313808d uses_solution_ids=61eb08a5 -->

**Name:** Quest Entries Found by Meaning, Confirmed and Carried Out Directly

**Description:** The entries nearest the request in meaning (Quest's vector store) and by wording are the candidates; one fast model call confirms which the request asks for and fills its values; reads and stated changes are then carried out directly with the declared reply, held for approval when the conversation requires it, asked about when a value is missing, and correctable or undoable afterwards by a form or a follow-up message. Everything else goes to the planner.

**Advantages:** Everyday requests finish in seconds with one or two model calls, an unsupported request reaches no entry, and the person sees and can change what was run.

**Disadvantages:** One embedding and one fast model call on each request that has a candidate. The confirming model sometimes declines a request it should take, which then takes the planned path.

**Artifacts:**
- [quest_ai_runner/body/muscle_memory/standard_operations.py](standard_operations.py)

**Solution id:** [answer-requests-with-practiced-operations](../../../esoi/quest-operations-declaration/SPECS.md#answer-requests-with-practiced-operations) (Answer requests with practiced operations)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Baseline.

## Baselines

### answer-requests-with-practiced-operations:quest_labeled_examples

<!-- esoi-base: name=71a01f50 description=447b938f advantages=54d895fc disadvantages=05226f7d artifacts=45e16ee7 solution_id=2313808d uses_solution_ids=61eb08a5 baseline=75a6fd55 -->

**Name:** Quest's Labeled Examples in Its Hosted Vector Store

**Description:** The hub's nearest-labeled-examples arm over Quest's declared operations with no confirmation: whatever lies nearest is recalled.

**Advantages:** A Quest request worded unlike any declaration still reaches its operation, and a new wording is taught by adding one example to the declaration.

**Disadvantages:** One embedding for each request, and a store that must be reachable; when it is not, nothing is recalled and the planner plans as before.

**Artifacts:**
- [quest_ai_runner/body/muscle_memory/labeled_examples_store.py](labeled_examples_store.py)

**Solution id:** [answer-requests-with-practiced-operations](../../../esoi/quest-operations-declaration/SPECS.md#answer-requests-with-practiced-operations) (Answer requests with practiced operations)

**Uses solution ids:**
- @esoi/evolve-python-code

**Baseline:** 2026-12-14: Nearest labeled example with no confirmation, which recalls an operation for unsupported requests too. Kept to measure against.

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.

## Metrics

### Metric for Answer requests with practiced operations

<!-- esoi-base: purpose=bf5152ac cascading_conditionals=db65248a formula=b802b04e cascading_conditionals_when=b5d1a51b solution_ids=2313808d measuring_solution_ids=df7138e5 command=df22126b -->

**Metric id:** metric-practiced-quest-operations · **Measures:** [answer-requests-with-practiced-operations](../../../esoi/quest-operations-declaration/SPECS.md#answer-requests-with-practiced-operations)

**Formula:** [(measurement-harness, 0.3333), (labelled-answer-check, 0.3333), (resource-metering, 0.3333)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness))
> - **labelled-answer-check** ([labelled-answer-check](../../self/measuring_methods/SPECS.md#labelled-answer-check))
> - **resource-metering** ([resource-metering](../../self/measuring_methods/SPECS.md#resource-metering))

**Purpose:** On labelled Quest requests: the count of operations carried out that the request did not ask for (none is the bar), the share of supported requests carried out directly, and the seconds and model calls of each. Cannot see: Wordings nobody labelled are not represented. Seconds are measured on the dev backend and differ in production.

**Cascading conditionals:**
- idea [kind=idea | scale=default | tier=1]
  - **When:** a new way of recalling is described
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When:** the entry exists: labelled Quest wordings with no model call
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When:** the offline cases pass: one real turn against a dev account
- real [sample=full | real=yes | gate=competitive | tier=4]
  - **When:** an entry needs a real embedder or a real model to recall: the labelled Quest wordings are run with both, within the daily spending cap

**Solution ids:**
- [answer-requests-with-practiced-operations](../../../esoi/quest-operations-declaration/SPECS.md#answer-requests-with-practiced-operations) (Answer requests with practiced operations)

**Measuring solution ids:**
- [measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)
- [labelled-answer-check](../../self/measuring_methods/SPECS.md#labelled-answer-check)
- [resource-metering](../../self/measuring_methods/SPECS.md#resource-metering)

**Command:** esoi run practiced_quest_operations --impl quest_standard_tools; esoi run practiced_quest_operations --impl quest_labeled_examples; esoi run practiced_quest_operations --impl quest_wording_then_confirmed --max-calls 60

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Expiration, Parameters, Ideal ids, Parent metric ids.
