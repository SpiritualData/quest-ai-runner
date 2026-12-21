# Specifications of request-and-decision-routing

**Request and Decision Routing**
*Generated from the CSV files in this folder by `esoi check --write-docs` (or `esoi specs pages`). You may edit the fields below, here on GitHub or in an editor: write each field as `**Name**: text`, a list as bullets, a new specification as a `### new` heading with its fields under the kind it belongs to. A field written by a person carries `[human]` inside its bold name (generated; leave it as it is). Then run `esoi specs apply`, which writes your changes into the CSV files; `esoi check` reports a page with changes not yet applied. Lines that start with `>` are generated and are not read back.*

**Go to**: [Overview of this folder](README.md) · Parent intent: [Quest AI Runner](../SPECS.md#quest-ai-runner)

## Intent

### request-and-decision-routing

<!-- esoi-base: name=face92fa vision_statement=eb39408b implements=093a8482 artifacts=b6528486 description=ffaba569 advantages=637aae27 disadvantages=eb1c8f28 -->

**Name:** Request and Decision Routing

**Vision statement:** Quest tells the hub where each request comes from, who answers for the person and whose each decision is.

**Implements:** [declare-where-requests-and-decisions-go](../../quest_ai_runner/SPECS.md#declare-where-requests-and-decisions-go) (Declare where requests and decisions go)

**Artifacts:**
- [quest_ai_runner/consciousness](../../quest_ai_runner/consciousness)
- [quest_ai_runner/consciousness/request_intake](../../quest_ai_runner/consciousness/request_intake)
- [quest_ai_runner/body/intake_sources](../../quest_ai_runner/body/intake_sources)

**Description [human]:** Spec-only intent: the surfaces that take requests, the representatives who answer on them and the decisions waiting with their owners; its artifacts name the code folders.

**Advantages [human]:** A request and a decision each reach the person they belong to.

**Disadvantages [human]:** A spec-only intent: its code stays in the folders its artifacts name until the declarations move into one folder.

> Not filled in (add a line such as `**Opportunities:** text` to fill one): Opportunities, Solution coherence, Solution diagram, Uses solution ids.

## Problems

None yet.

## Ideals

None yet.

## Solutions

None yet.
