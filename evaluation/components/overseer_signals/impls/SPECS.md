# Specifications of impls

*Generated from the CSV files in this folder by `esoi check --write-docs` (or `esoi specs pages`). You may edit the fields below, here on GitHub or in an editor: write each field as `**Name**: text`, a list as bullets, a new specification as a `### new` heading with its fields under the kind it belongs to. A field written by a person carries `[human]` inside its bold name (generated; leave it as it is). Then run `esoi specs apply`, which writes your changes into the CSV files; `esoi check` reports a page with changes not yet applied. Lines that start with `>` are generated and are not read back.*

**Go to**: [Overview of this folder](README.md) · Part of intent: [Quest AI Runner](../../../../esoi/SPECS.md#quest-ai-runner)

## Implementations

### signal-risks-before-risky-steps:digest_probe

<!-- esoi-base: name=be71b132 description=6b0c3353 advantages=c46dff14 disadvantages=bcf40dee artifacts=e8f16c52 solution_id=e001f01b uses_solution_ids=61eb08a5 -->

**Name:** No-Judgement Digest Probe

**Description:** A floor arm that always returns no signal, so the scorer measures only whether the digest shows the evidence each label turns on.

**Advantages:** Free, offline and isolates the digest from model judgment.

**Disadvantages:** Says nothing about whether the model reads the evidence correctly.

**Artifacts:**
- [evaluation/components/overseer_signals/impls/digest_probe.py](digest_probe.py)

**Solution id:** [signal-risks-before-risky-steps](../../../../quest_ai_runner/intelligence/SPECS.md#signal-risks-before-risky-steps) (Signal risks before risky steps)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.

### signal-risks-before-risky-steps:live_model

<!-- esoi-base: name=954e55bb description=4b2f8c1e advantages=271660e5 disadvantages=b5708275 artifacts=0e0725f1 solution_id=e001f01b uses_solution_ids=61eb08a5 -->

**Name:** Live Overseer Model Arm

**Description:** Calls the production overseer function against the real provider, one small call per scenario, and fails if the overseer degraded.

**Advantages:** Measures actual signal correctness with the production prompt.

**Disadvantages:** Needs a model backend and spend, and has not been recorded.

**Artifacts:**
- [evaluation/components/overseer_signals/impls/live_model.py](live_model.py)

**Solution id:** [signal-risks-before-risky-steps](../../../../quest_ai_runner/intelligence/SPECS.md#signal-risks-before-risky-steps) (Signal risks before risky steps)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.
