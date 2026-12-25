# Specifications of impls

*Generated from the CSV files in this folder by `esoi check --write-docs` (or `esoi specs pages`). You may edit the fields below, here on GitHub or in an editor: write each field as `**Name**: text`, a list as bullets, a new specification as a `### new` heading with its fields under the kind it belongs to. A field written by a person carries `[human]` inside its bold name (generated; leave it as it is). Then run `esoi specs apply`, which writes your changes into the CSV files; `esoi check` reports a page with changes not yet applied. Lines that start with `>` are generated and are not read back.*

**Go to**: [Overview of this folder](README.md) · Part of intent: [Quest AI Runner](../../../../esoi/SPECS.md#quest-ai-runner)

## Implementations

### send-model-calls-through-one-path:qar_usage

<!-- esoi-base: name=7cc9d79c description=c6eceb29 advantages=70bfb9e1 disadvantages=cf201e53 artifacts=b34c316e solution_id=b6c95c58 uses_solution_ids=61eb08a5 -->

**Name:** Live Usage Evaluation Arm

**Description:** Drives the live price, estimate, tracker and guard code, with a real usage file in a scratch folder and scripted host samples as the only fake. Backed at run time by the arms pricing, usage and resources; this arm measures them and stays selected as the measured one.

**Advantages:** Verifies arithmetic and persistence against real code with no model calls. Selected because: runner/poller.py (ResourceGuard, DailyUsageTracker) and cli_context bootstrap estimate

**Disadvantages:** Cannot notice that real prices have changed, only that the table is internally right.

**Artifacts:**
- [evaluation/components/track_usage_and_cost/impls/qar_usage.py](qar_usage.py)

**Solution id:** [send-model-calls-through-one-path](../../../../quest_ai_runner/world/SPECS.md#send-model-calls-through-one-path) (Send model calls through one path)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.
