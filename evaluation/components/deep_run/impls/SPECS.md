# Specifications of impls

*Generated from the CSV files in this folder by `esoi check --write-docs` (or `esoi specs pages`). You may edit the fields below, here on GitHub or in an editor: write each field as `**Name**: text`, a list as bullets, a new specification as a `### new` heading with its fields under the kind it belongs to. A field written by a person carries `[human]` inside its bold name (generated; leave it as it is). Then run `esoi specs apply`, which writes your changes into the CSV files; `esoi check` reports a page with changes not yet applied. Lines that start with `>` are generated and are not read back.*

**Go to**: [Overview of this folder](README.md) · Part of intent: [Quest AI Runner](../../../../esoi/SPECS.md#quest-ai-runner)

## Implementations

### delegate-work-to-agent-sessions:goal_contract

<!-- esoi-base: name=126455bc description=3287aef6 advantages=1aa9429b disadvantages=c6c221fc artifacts=a23ab04c solution_id=c8049d22 uses_solution_ids=61eb08a5 -->

**Name:** Goal Contract Rules Check

**Description:** Calls the deterministic rules of the done-standard directly: review parsing, liveness helpers, escalation, resume and envelope markers, prompt composition, met-versus-limit normalisation, and the orchestrator goal loop with a scripted runner and verifier, with the environment pinned.

**Advantages:** Covers the logic every runner shares, with no model calls and no worker started.

**Disadvantages:** Tests the contract, not any worker's ability to do the job, and relies on scripted runners that follow the cases.

**Artifacts:**
- [evaluation/components/deep_run/impls/goal_contract.py](goal_contract.py)

**Solution id:** [delegate-work-to-agent-sessions](../../../../quest_ai_runner/world/tools/SPECS.md#delegate-work-to-agent-sessions) (Delegate work to agent sessions)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.
