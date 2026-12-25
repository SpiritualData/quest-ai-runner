# Specifications of impls

*Generated from the CSV files in this folder by `esoi check --write-docs` (or `esoi specs pages`). You may edit the fields below, here on GitHub or in an editor: write each field as `**Name**: text`, a list as bullets, a new specification as a `### new` heading with its fields under the kind it belongs to. A field written by a person carries `[human]` inside its bold name (generated; leave it as it is). Then run `esoi specs apply`, which writes your changes into the CSV files; `esoi check` reports a page with changes not yet applied. Lines that start with `>` are generated and are not read back.*

**Go to**: [Overview of this folder](README.md) · Part of intent: [Quest AI Runner](../../../../esoi/SPECS.md#quest-ai-runner)

## Implementations

### declare-and-read-request-sources:openclaw_bridge

<!-- esoi-base: name=05b5714b description=78f813ea advantages=38a22817 disadvantages=1b397273 artifacts=ccfdba7d solution_id=5f2dab88 uses_solution_ids=61eb08a5 -->

**Name:** Fake-Gateway Conformance Arm

**Description:** Drives the production channel with a fake MCP client injected at the process edge and records ids, texts, health, poll timeout, attachment sizes and whether only allowed tools were called.

**Advantages:** Offline, fast and deterministic, with the real production class under test.

**Disadvantages:** Proves agreement with the assumed wire shapes, not with a real gateway, until a recorded fixture exists.

**Artifacts:**
- [evaluation/components/talk_over_a_channel/impls/openclaw_bridge.py](openclaw_bridge.py)

**Solution id:** [declare-and-read-request-sources](../../../../quest_ai_runner/body/SPECS.md#declare-and-read-request-sources) (Declare and read request sources)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.
