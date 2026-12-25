# Specifications of impls

*Generated from the CSV files in this folder by `esoi check --write-docs` (or `esoi specs pages`). You may edit the fields below, here on GitHub or in an editor: write each field as `**Name**: text`, a list as bullets, a new specification as a `### new` heading with its fields under the kind it belongs to. A field written by a person carries `[human]` inside its bold name (generated; leave it as it is). Then run `esoi specs apply`, which writes your changes into the CSV files; `esoi check` reports a page with changes not yet applied. Lines that start with `>` are generated and are not read back.*

**Go to**: [Overview of this folder](README.md) · Part of intent: [Quest AI Runner](../../../../esoi/SPECS.md#quest-ai-runner)

## Implementations

### verify-system-integrity:registry_scan

<!-- esoi-base: name=544c2564 description=a2615076 advantages=9c328646 disadvantages=e4ba3dbf artifacts=81f1f7b9 solution_id=584f0427 uses_solution_ids=1507f4ee -->

**Name:** Registry Read Together with the Code (Today)

**Description:** Reads the hub registry and the code: declared implementations, solution records, a static scan of core for vendor branches, and a fake hub registered through each area configuration entry.

**Advantages:** Free, offline and deterministic; a new area is data; shows which areas still need code per integration.

**Disadvantages:** Findings come from web search by hand, so research freshness is only as honest as the dates recorded; six areas have no fake-hub probe yet.

**Artifacts:**
- [evaluation/components/hub_of_hubs/impls/registry_scan.py](registry_scan.py)

**Solution id:** [verify-system-integrity](../../../../quest_ai_runner/self/SPECS.md#verify-system-integrity) (Verify system integrity)

**Uses solution ids:**
- @hub-of-hubs/score-hub-connections
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.
