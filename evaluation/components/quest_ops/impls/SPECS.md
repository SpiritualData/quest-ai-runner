# Specifications of impls

*Generated from the CSV files in this folder by `esoi check --write-docs` (or `esoi specs pages`). You may edit the fields below, here on GitHub or in an editor: write each field as `**Name**: text`, a list as bullets, a new specification as a `### new` heading with its fields under the kind it belongs to. A field written by a person carries `[human]` inside its bold name (generated; leave it as it is). Then run `esoi specs apply`, which writes your changes into the CSV files; `esoi check` reports a page with changes not yet applied. Lines that start with `>` are generated and are not read back.*

**Go to**: [Overview of this folder](README.md) · Part of intent: [Quest AI Runner](../../../../esoi/SPECS.md#quest-ai-runner)

## Implementations

### quest-change-executor:direct_tool_call

<!-- esoi-base: name=52b93023 description=f3f246f4 advantages=3ad61306 disadvantages=a3b9fca0 artifacts=5988e411 solution_id=f8318473 uses_solution_ids=61eb08a5 -->

**Name:** Direct Tool-Call Ablation

**Description:** One model call is given the quest record and the tool schemas and returns the tool calls as JSON, which the registry then executes. There is no planner and no answer step, so it is the upper bound on what the direct path alone can do for a plain edit.

**Advantages:** The cheapest model path: a single call, no scaffolding. It shows how far plain edits can go without a planner.

**Disadvantages:** It cannot read, answer, confirm or start a deep run, and it struggles with multi-step or ambiguous requests. It trusts one unchecked call to write, so it is not a replacement for the brain. Cheaper but cannot carry out multi-step or ambiguous requests.

**Artifacts:**
- [evaluation/components/quest_ops/impls/direct_tool_call.py](direct_tool_call.py)

**Solution id:** [quest-change-executor](../../../../quest_ai_runner/world/tools/SPECS.md#quest-change-executor) (Change a quest as asked, once)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.
