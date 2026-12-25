# Specifications of impls

*Generated from the CSV files in this folder by `esoi check --write-docs` (or `esoi specs pages`). You may edit the fields below, here on GitHub or in an editor: write each field as `**Name**: text`, a list as bullets, a new specification as a `### new` heading with its fields under the kind it belongs to. A field written by a person carries `[human]` inside its bold name (generated; leave it as it is). Then run `esoi specs apply`, which writes your changes into the CSV files; `esoi check` reports a page with changes not yet applied. Lines that start with `>` are generated and are not read back.*

**Go to**: [Overview of this folder](README.md) · Part of intent: [Quest AI Runner](../../../../esoi/SPECS.md#quest-ai-runner)

## Implementations

### call-a-vendors-model:single_provider

<!-- esoi-base: name=2fb8bed5 description=ea803834 advantages=f04c887a disadvantages=6b95782e artifacts=d559d4a6 solution_id=204542ee uses_solution_ids=61eb08a5 -->

**Name:** Single Flat Provider Floor

**Description:** A baseline in which every model name goes to one provider, a quota error is final, transient errors are not retried, the dry run counts input only and every model has the same price. It is the floor the multi-provider stack must beat.

**Advantages:** Trivially simple and predictable, and it shows the value of each added capability by removal.

**Disadvantages:** No resilience, no tier-aware cost, and one vendor outage stops everything.

**Artifacts:**
- [evaluation/components/model_providers/impls/single_provider.py](single_provider.py)

**Solution id:** [call-a-vendors-model](../../../../quest_ai_runner/world/model_plumbing/SPECS.md#call-a-vendors-model) (Call a vendor's model)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.
