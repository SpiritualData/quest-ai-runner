# Specifications of impls

*Generated from the CSV files in this folder by `esoi check --write-docs` (or `esoi specs pages`). You may edit the fields below, here on GitHub or in an editor: write each field as `**Name**: text`, a list as bullets, a new specification as a `### new` heading with its fields under the kind it belongs to. A field written by a person carries `[human]` inside its bold name (generated; leave it as it is). Then run `esoi specs apply`, which writes your changes into the CSV files; `esoi check` reports a page with changes not yet applied. Lines that start with `>` are generated and are not read back.*

**Go to**: [Overview of this folder](README.md) · Part of intent: [Quest AI Runner](../../../../esoi/SPECS.md#quest-ai-runner)

## Implementations

### the-tools:scripted_ideal

<!-- esoi-base: solution_id=24b21775 name=91a3b49e description=7f9e06c7 advantages=2cb89368 disadvantages=42b0038e artifacts=bb032bd4 uses_solution_ids=bb6b8d80 -->

**Solution id**: [the-tools](../../../../quest_ai_runner/world/SPECS.md#the-tools) (Tools)

**Name**: Scripted ideal decisions, no model call (offline)

**Description**: Runs the real orchestrator and tool catalogue with a planner that replays each case's ideal decisions, so every change a case requires lands once on the right quest and nothing else is written.

**Advantages**: Free and deterministic; shows that the cases and the scorer separate a right turn from a wrong one, and that the code around the model adds no write of its own.

**Disadvantages**: Says nothing about how a real model decides; declared reach, receipts for claimed acts and people with no external environment are not measured.

**Artifacts**:
- [evaluation/components/claim_reach/impls/scripted_ideal.py](scripted_ideal.py)

**Uses solution ids**:
- [quest-self](../../../../quest_ai_runner/SPECS.md#quest-self) (Quest Self)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent.

### the-tools:rules_only

<!-- esoi-base: solution_id=24b21775 name=9b30b577 description=128cad6d advantages=2dfdea1e disadvantages=f8cd99bd artifacts=1bb54e25 -->

**Solution id**: [the-tools](../../../../quest_ai_runner/world/SPECS.md#the-tools) (Tools)

**Name**: Rules only, no model (floor)

**Description**: No model and no orchestrator: a request shaped like a goal or a note is written as one, whatever else it asked.

**Advantages**: No cost and instant; marks the least a first draft does.

**Disadvantages**: Writes what was not asked when the shape misleads it, and cannot answer a question about reach.

**Artifacts**:
- [evaluation/components/claim_reach/impls/rules_only.py](rules_only.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.
