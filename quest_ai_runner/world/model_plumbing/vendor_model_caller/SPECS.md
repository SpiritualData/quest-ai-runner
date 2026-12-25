# Specifications of vendor_model_caller

*Generated from the CSV files in this folder by `esoi check --write-docs` (or `esoi specs pages`). You may edit the fields below, here on GitHub or in an editor: write each field as `**Name**: text`, a list as bullets, a new specification as a `### new` heading with its fields under the kind it belongs to. A field written by a person carries `[human]` inside its bold name (generated; leave it as it is). Then run `esoi specs apply`, which writes your changes into the CSV files; `esoi check` reports a page with changes not yet applied. Lines that start with `>` are generated and are not read back.*

**Go to**: [Overview of this folder](README.md) · Part of intent: [Model Plumbing](../SPECS.md#model_plumbing)

## Implementations

### call-a-vendors-model:multi_provider

<!-- esoi-base: name=d451f1ac description=8c6622d8 advantages=e71820de disadvantages=1e2ee71d artifacts=5b58484d solution_id=204542ee uses_solution_ids=64c41bbf -->

**Name:** Prefix-Routing Multi-Provider

**Description:** Wraps a primary provider and a set of vendor providers, routes each call by model-name prefix, steps down a tier when a quota error occurs, and applies shared retry for transient errors. Callers see one provider.

**Advantages:** Vendor and tier changes are configuration, and quota exhaustion degrades service instead of failing. It beats a single flat provider on the offline cases. Selected because: QAR_MODEL_BACKEND and ModelRegistry tiers

**Disadvantages:** More moving parts and a per-call routing decision. Fallback hides a degraded tier unless logged, and price knowledge is input-only.

**Artifacts:**
- [quest_ai_runner/world/model_plumbing/vendor_model_caller/providers.py](providers.py)

**Solution id:** [call-a-vendors-model](../SPECS.md#call-a-vendors-model) (Call a vendor's model)

**Uses solution ids:**
- [send-model-calls-through-one-path](../../SPECS.md#send-model-calls-through-one-path) (Send model calls through one path)
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.

### call-a-vendors-model:claude_cli

<!-- esoi-base: name=c89f7a90 description=b6c2066a advantages=a125b63c disadvantages=ca784884 artifacts=f750bc09 solution_id=204542ee uses_solution_ids=61eb08a5 -->

**Name:** Keyless Command-Line Provider

**Description:** Drives the local Claude command-line tool in print mode so planning and answering run on the operator's subscription login. Planning asks for only the decision JSON and parses leniently, and the spawned process has API credentials stripped from its environment.

**Advantages:** No API key and no per-token billing, so a whole runner can operate on a subscription alone.

**Disadvantages:** Spawning a process adds latency, the tool cannot force a tool choice, and tiers are limited to the model families the tool can run.

**Artifacts:**
- [quest_ai_runner/world/model_plumbing/vendor_model_caller/claude_cli_provider.py](claude_cli_provider.py)

**Solution id:** [call-a-vendors-model](../SPECS.md#call-a-vendors-model) (Call a vendor's model)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.
