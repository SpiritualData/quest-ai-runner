# Specifications of system_operations

*Generated from the CSV files in this folder by `esoi check --write-docs` (or `esoi specs pages`). You may edit the fields below, here on GitHub or in an editor: write each field as `**Name**: text`, a list as bullets, a new specification as a `### new` heading with its fields under the kind it belongs to. A field written by a person carries `[human]` inside its bold name (generated; leave it as it is). Then run `esoi specs apply`, which writes your changes into the CSV files; `esoi check` reports a page with changes not yet applied. Lines that start with `>` are generated and are not read back.*

**Go to**: [Overview of this folder](README.md) · Part of intent: [Quest Body](../../SPECS.md#body)

## Solutions

### carry-out-a-systems-operations

<!-- esoi-base: name=d48aa04d specializes=1b865013 metric_ids=4e4bcaab implementations=e428995a interface_name=6c447309 -->

> Chosen now: [Quest's Operations with Receipts](#carry-out-a-systems-operationsquest_operations) (it is the one selected).

> Inherited, and not written here: application question, approach, description, effects, inputs, knowledge, measures of success, milestones, out of scope, outputs, parameters, purpose, usage notes from @hub/carry-out-a-systems-operations.

**Name:** Carry out a system's operations

**Approach:**

**Purpose:**

**Description:**

**Measures of success:**

**Milestones:**

**Specializes:** @hub/carry-out-a-systems-operations

**Metric ids:**
- [metric-system-operations](#metric-for-carry-out-a-systems-operations)

**Implementations:**
- [quest_operations](#carry-out-a-systems-operationsquest_operations) (Quest's Operations with Receipts)

**Interface name:** SystemOperating

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Out of scope:** text` to fill one): Out of scope, Knowledge, Tags, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Problem ids, Ideal ids, Selected, Authoritative metric id, Adopts.

## Implementations

### carry-out-a-systems-operations:quest_operations

<!-- esoi-base: name=9962b3cf description=ac44baba advantages=83186363 disadvantages=49cae15f artifacts=3b93be67 solution_id=93bf19da uses_solution_ids=61eb08a5 -->

**Name:** Quest's Operations with Receipts

**Description:** Everything the chat can read, change or hand on in one list: the runner's tools and the reads and hand-offs made outside them. A call that names a quest in words is settled in one place, a read says who wrote what and whether all in the conversation may see it, and each change is answered in a sentence that names what is now so.

**Advantages:** One list and one account of each call, over the handlers that already do the work, with their guards kept.

**Disadvantages:** Not selected or wired into the chat. Most reads give a whole text with no writer or day, and a new writing tool needs its sentence added.

**Artifacts:**
- [quest_ai_runner/body/hands/system_operations/quest_operations.py](quest_operations.py)

**Solution id:** [carry-out-a-systems-operations](#carry-out-a-systems-operations) (Carry out a system's operations)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.

## Metrics

### Metric for Carry out a system's operations

<!-- esoi-base: purpose=a550c868 limitations=3cbedc5d cascading_conditionals=c9761e8d formula=99ce181c cascading_conditionals_instruction=459473c3 cascading_conditionals_pass=0b2e3a34 cascading_conditionals_when=f7820447 solution_ids=93bf19da measuring_solution_ids=ef3edf3e parent_metric_ids=ef4b8824 -->

**Metric id:** metric-system-operations · **Measures:** [carry-out-a-systems-operations](#carry-out-a-systems-operations)

**Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](../../../self/measuring_methods/SPECS.md#measurement-harness))
> - **scripted-check** ([scripted-check](../../../self/measuring_methods/SPECS.md#scripted-check))

**Purpose:** The pass rate, passed cases out of cases run, of Quest's operations on written calls with no model and no server: each receipt has the right state, names what is now so or the true reason, and no private record is marked open to a shared chat.

**Limitations:** Cannot see whether the right operation was chosen, nor what a real Quest server changes: the client is a fake. Real requests are not measured yet.

**Cascading conditionals:**
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When:** the written cases of tests/test_quest_operations.py and tests/test_quest_tool_operations.py run with no model call
- one [sample=sample:1 | real=yes | gate=all-pass]
  - **Instruction:** One real request against a development quest, the receipt compared with what changed and read by hand.
  - **Pass:** The receipt is right and nothing undeclared changed.
  - **When:** The operations are selected in the running chat.
- product [sample=sample:30 | real=yes | gate=competitive | tier=4]
  - **Instruction:** Thirty real requests in Quest, each receipt compared with what changed in its data.
  - **Pass:** More calls are right than with the chat's present way, on the same requests.
  - **When:** The one real case passes.

**Solution ids:**
- [carry-out-a-systems-operations](#carry-out-a-systems-operations) (Carry out a system's operations)

**Measuring solution ids:**
- [measurement-harness](../../../self/measuring_methods/SPECS.md#measurement-harness)
- [scripted-check](../../../self/measuring_methods/SPECS.md#scripted-check)

**Parent metric ids:**
- [metric-act-as-the-body](../../SPECS.md#metric-for-state-an-account-as-it-is-now)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Expiration, Parameters, Ideal ids, Command.
