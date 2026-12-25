# Specifications of impls

*Generated from the CSV files in this folder by `esoi check --write-docs` (or `esoi specs pages`). You may edit the fields below, here on GitHub or in an editor: write each field as `**Name**: text`, a list as bullets, a new specification as a `### new` heading with its fields under the kind it belongs to. A field written by a person carries `[human]` inside its bold name (generated; leave it as it is). Then run `esoi specs apply`, which writes your changes into the CSV files; `esoi check` reports a page with changes not yet applied. Lines that start with `>` are generated and are not read back.*

**Go to**: [Overview of this folder](README.md) · Part of intent: [Quest AI Runner](../../../../esoi/SPECS.md#quest-ai-runner)

## Implementations

### delegate-work-to-agent-sessions:subprocess_runner

<!-- esoi-base: name=6c80a241 description=26812d6a advantages=5c8bdc6d disadvantages=52135ab3 artifacts=00191431 solution_id=c8049d22 uses_solution_ids=61eb08a5 -->

**Name:** Subprocess Runner Scenarios

**Description:** The selected reference worker driven through the common run entry with the process launch replaced by a scripted peer (exit code, output, stderr, missing binary, crash). Only the process edge is faked, and the way each outcome is reported is compared.

**Advantages:** Zero model cost, repeatable, and exercises the real reporting code path.

**Disadvantages:** Produces no tokens or dollars, so it cannot show cost per success, and it does not exercise real worker behaviour.

**Artifacts:**
- [evaluation/components/deep_runner/impls/subprocess_runner.py](subprocess_runner.py)

**Solution id:** [delegate-work-to-agent-sessions](../../../../quest_ai_runner/world/tools/SPECS.md#delegate-work-to-agent-sessions) (Delegate work to agent sessions)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.

### delegate-work-to-agent-sessions:acp_runner

<!-- esoi-base: name=5e261ca4 description=cf9d26f8 advantages=a5b14703 disadvantages=2ed25437 artifacts=5c44854f solution_id=c8049d22 uses_solution_ids=61eb08a5 -->

**Name:** Agent-Protocol Runner Scenarios

**Description:** The opt-in protocol worker driven through the same run entry, with its single connection seam replaced by a scripted session (message chunks, a stop reason, a missing agent, a crash). The same scenarios allow a like-for-like comparison with the subprocess runner.

**Advantages:** Shows that both workers report outcomes identically, at no model cost.

**Disadvantages:** A scripted session cannot reveal real steering behaviour, latency or cost, and the opt-in extra must be installed to run it.

**Artifacts:**
- [evaluation/components/deep_runner/impls/acp_runner.py](acp_runner.py)

**Solution id:** [delegate-work-to-agent-sessions](../../../../quest_ai_runner/world/tools/SPECS.md#delegate-work-to-agent-sessions) (Delegate work to agent sessions)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.
