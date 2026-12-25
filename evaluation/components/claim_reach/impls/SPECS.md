# Specifications of impls

*Generated from the CSV files in this folder by `esoi check --write-docs` (or `esoi specs pages`). You may edit the fields below, here on GitHub or in an editor: write each field as `**Name**: text`, a list as bullets, a new specification as a `### new` heading with its fields under the kind it belongs to. A field written by a person carries `[human]` inside its bold name (generated; leave it as it is). Then run `esoi specs apply`, which writes your changes into the CSV files; `esoi check` reports a page with changes not yet applied. Lines that start with `>` are generated and are not read back.*

**Go to**: [Overview of this folder](README.md) · Part of intent: [Quest AI Runner](../../../../esoi/SPECS.md#quest-ai-runner)

## Implementations

### use-the-best-tool-of-each-category:scripted_ideal

<!-- esoi-base: name=dca99944 description=7f9e06c7 advantages=2cb89368 disadvantages=42b0038e solution_id=552e045a uses_solution_ids=9fdcde60 archived=52c5216b -->

**Name:** Scripted Ideal Decisions, No Model Call (Offline)

**Description:** Runs the real orchestrator and tool catalogue with a planner that replays each case's ideal decisions, so every change a case requires lands once on the right quest and nothing else is written.

**Advantages:** Free and deterministic; shows that the cases and the scorer separate a right turn from a wrong one, and that the code around the model adds no write of its own.

**Disadvantages:** Says nothing about how a real model decides; declared reach, receipts for claimed acts and people with no external environment are not measured.

**Solution id:** [use-the-best-tool-of-each-category](../../../../quest_ai_runner/world/SPECS.md#use-the-best-tool-of-each-category) (Use the best tool of each category)

**Uses solution ids:**
- [quest-self](../../../../quest_ai_runner/SPECS.md#quest-self) (Hold the assistant to what a Quest user meets in a day)
- @esoi/evolve-python-code

**Archived:** 2026-12-25: retired; The old request loop is removed and the hub's request flow answers every turn and task. Last commit holding this code: fadee15a21e828bd4f9692a5184be5aca2207b3a

> Not filled in (add a line such as `**Artifacts:** text` to fill one): Artifacts, Sub intent.

### use-the-best-tool-of-each-category:rules_only

<!-- esoi-base: name=b653f81e description=128cad6d advantages=2dfdea1e disadvantages=f8cd99bd artifacts=1bb54e25 solution_id=552e045a uses_solution_ids=61eb08a5 -->

**Name:** Rules Only, No Model (Floor)

**Description:** No model and no orchestrator: a request shaped like a goal or a note is written as one, whatever else it asked.

**Advantages:** No cost and instant; marks the least a first draft does.

**Disadvantages:** Writes what was not asked when the shape misleads it, and cannot answer a question about reach.

**Artifacts:**
- [evaluation/components/claim_reach/impls/rules_only.py](rules_only.py)

**Solution id:** [use-the-best-tool-of-each-category](../../../../quest_ai_runner/world/SPECS.md#use-the-best-tool-of-each-category) (Use the best tool of each category)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Archived.
