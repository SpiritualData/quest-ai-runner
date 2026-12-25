# Specifications of impls

*Generated from the CSV files in this folder by `esoi check --write-docs` (or `esoi specs pages`). You may edit the fields below, here on GitHub or in an editor: write each field as `**Name**: text`, a list as bullets, a new specification as a `### new` heading with its fields under the kind it belongs to. A field written by a person carries `[human]` inside its bold name (generated; leave it as it is). Then run `esoi specs apply`, which writes your changes into the CSV files; `esoi check` reports a page with changes not yet applied. Lines that start with `>` are generated and are not read back.*

**Go to**: [Overview of this folder](README.md) · Part of intent: [Quest AI Runner](../../../../esoi/SPECS.md#quest-ai-runner)

## Implementations

### choose-a-model-for-each-tier:qar_selection

<!-- esoi-base: name=2fed92f2 description=04805d1b advantages=0e96dad0 disadvantages=0d69961a artifacts=c18a6344 solution_id=258a2881 uses_solution_ids=61eb08a5 -->

**Name:** Live Selection Evaluation Arm

**Description:** Calls the live selection, family, registry, fallback, outage and limit functions with a provider fake that only lists models. It is the measured arm for the rules above.

**Advantages:** Checks every rule against real code offline, with zero model calls. Selected because: core/selection_table.py via ModelRegistry and orchestrator_deep_models

**Disadvantages:** Proves the chosen model follows the rules, not that it was the cheapest that still succeeded.

**Artifacts:**
- [evaluation/components/choose_a_model_tier/impls/qar_selection.py](qar_selection.py)

**Solution id:** [choose-a-model-for-each-tier](../../../../quest_ai_runner/world/model_plumbing/SPECS.md#choose-a-model-for-each-tier) (Choose a model for each tier)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.
