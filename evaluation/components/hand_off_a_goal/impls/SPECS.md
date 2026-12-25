# Specifications of impls

*Generated from the CSV files in this folder by `esoi check --write-docs` (or `esoi specs pages`). You may edit the fields below, here on GitHub or in an editor: write each field as `**Name**: text`, a list as bullets, a new specification as a `### new` heading with its fields under the kind it belongs to. A field written by a person carries `[human]` inside its bold name (generated; leave it as it is). Then run `esoi specs apply`, which writes your changes into the CSV files; `esoi check` reports a page with changes not yet applied. Lines that start with `>` are generated and are not read back.*

**Go to**: [Overview of this folder](README.md) · Part of intent: [Quest AI Runner](../../../../esoi/SPECS.md#quest-ai-runner)

## Implementations

### quest-representatives:creator_keeps_it

<!-- esoi-base: name=f75f5c26 description=31189f23 advantages=7fcb90a5 disadvantages=f7796951 artifacts=79549844 solution_id=6f1a4603 uses_solution_ids=61eb08a5 -->

**Name:** Creator Keeps the Goal, No Model Call (Floor, Proposed)

**Description:** Proposed. A new goal stays with its creator unless the person assigns it.

**Advantages:** No cost, no surprise assignment.

**Disadvantages:** Goals an AI could have taken wait for a person; not built.

**Artifacts:**
- [evaluation/components/hand_off_a_goal/impls/creator_keeps_it.py](creator_keeps_it.py)

**Solution id:** [quest-representatives](../../../../esoi/request-and-decision-routing/SPECS.md#quest-representatives) (Put each request with its fitting representative)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.
