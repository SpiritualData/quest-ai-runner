# Specifications of muscle_memory

*Generated from the CSV files in this folder by `esoi check --write-docs` (or `esoi specs pages`). You may edit the fields below, here on GitHub or in an editor: write each field as `**Name**: text`, a list as bullets, a new specification as a `### new` heading with its fields under the kind it belongs to. A field written by a person carries `[human]` inside its bold name (generated; leave it as it is). Then run `esoi specs apply`, which writes your changes into the CSV files; `esoi check` reports a page with changes not yet applied. Lines that start with `>` are generated and are not read back.*

**Go to**: [Overview of this folder](README.md) · Part of intent: [Quest Body](../SPECS.md#body)

## Implementations

### muscle-memory:quest_standard_tools

<!-- esoi-base: solution_id=c817b631 name=277830a3 description=33548c88 advantages=079869bd disadvantages=76f65e10 artifacts=d4f83bd9 -->

**Solution id**: [muscle-memory](../SPECS.md#muscle-memory) (Muscle Memory)

**Name**: Quest's standard tools as practiced operations

**Description**: The hub's declared-operations arm over Quest's standard tools: get_schedule, placing a goal at a time, list_quest_goals and find_quest, each with the exact planner call and the reply it supports. An operation is offered only when its tools are in the turn's registry, and a consumer may declare its own instead.

**Advantages**: Free, local and deterministic (no model call); the planner is told the call before its first step, so it does not discover the tool; an offer, never a forced step.

**Disadvantages**: Recalls by shared words only, so a request worded very differently is missed until its phrasing is added to the declaration.

**Artifacts**:
- [quest_ai_runner/body/muscle_memory/standard_operations.py](standard_operations.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### muscle-memory:quest_labeled_examples

<!-- esoi-base: solution_id=c817b631 name=ed2177d7 description=0ab9b750 advantages=54d895fc disadvantages=05226f7d artifacts=45e16ee7 -->

**Solution id**: [muscle-memory](../SPECS.md#muscle-memory) (Muscle Memory)

**Name**: Quest's labeled examples in its hosted vector store

**Description**: The hub's nearest-labeled-examples arm over Quest's declared operations, with the examples kept in the vector store Quest hosts and searched by meaning.

**Advantages**: A Quest request worded unlike any declaration still reaches its operation, and a new wording is taught by adding one example to the declaration.

**Disadvantages**: One embedding for each request, and a store that must be reachable; when it is not, nothing is recalled and the planner plans as before.

**Artifacts**:
- [quest_ai_runner/body/muscle_memory/labeled_examples_store.py](labeled_examples_store.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

## Metrics

### metric-practiced-quest-operations

<!-- esoi-base: name=fc295ea2 purpose=ea683da7 record=00a40db3 limitations=af44baf6 cascading_conditionals=2b4e5f28 cascading_conditionals_when=6f93546e solution_ids=c817b631 command=7480e7b4 -->

**Name**: Quest requests reach their practiced operation

**Purpose**: Ensures a request Quest supports reaches the operation Quest practices for it, however the person words it, so the first step is the right call.

**Record**: The share of labelled Quest requests whose practiced operation is recalled first, and of unsupported requests that recall nothing.

**Limitations**: Recall is not use: whether the planner then makes the call is seen only on a real turn. Wordings nobody labelled are not represented.

**Cascading conditionals**:
- idea [kind=idea | scale=default | tier=1]
  - **When**: a new way of recalling is described
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When**: the entry exists: labelled Quest wordings with no model call
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When**: the offline cases pass: one real turn against a dev account

**Solution ids**:
- [muscle-memory](../SPECS.md#muscle-memory) (Muscle Memory)

**Command**: esoi run practiced_quest_operations --impl quest_standard_tools; esoi run practiced_quest_operations --impl quest_labeled_examples

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Expiration**: text` to fill one): Expiration, Ideal ids, Parent metric ids.
