# Specifications of run-and-cost-declaration

**Run and Cost Declaration**
*Generated from the CSV files in this folder by `esoi check --write-docs` (or `esoi specs pages`). You may edit the fields below, here on GitHub or in an editor: write each field as `**Name**: text`, a list as bullets, a new specification as a `### new` heading with its fields under the kind it belongs to. A field written by a person carries `[human]` inside its bold name (generated; leave it as it is). Then run `esoi specs apply`, which writes your changes into the CSV files; `esoi check` reports a page with changes not yet applied. Lines that start with `>` are generated and are not read back.*

**Go to**: [Overview of this folder](README.md) · Parent intent: [Quest AI Runner](../SPECS.md#quest-ai-runner)

## Intent

### run-and-cost-declaration

<!-- esoi-base: name=25a33167 vision_statement=ff0ec057 implements=82916a45 artifacts=cd4a4cb1 description=17d699cc advantages=f41268a0 disadvantages=eb1c8f28 -->

**Name:** Run and Cost Declaration

**Vision statement:** Quest tells the hub what a plan allows, what was spent and what work is due.

**Implements:** [declare-what-runs-and-what-it-costs](../../quest_ai_runner/SPECS.md#declare-what-runs-and-what-it-costs) (Declare what runs and what it costs)

**Artifacts:**
- [quest_ai_runner/intelligence/proactivity](../../quest_ai_runner/intelligence/proactivity)
- [quest_ai_runner/runner](../../quest_ai_runner/runner)

**Description [human]:** Spec-only intent: the plan allowance, the spend, the state of each piece of work and the standing work with when it is due; its artifacts name the code folders.

**Advantages [human]:** The hub starts standing work from what Quest declares is due and allowed.

**Disadvantages [human]:** A spec-only intent: its code stays in the folders its artifacts name until the declarations move into one folder.

> Not filled in (add a line such as `**Opportunities:** text` to fill one): Opportunities, Solution coherence, Solution diagram, Uses solution ids.

## Problems

None yet.

## Ideals

None yet.

## Solutions

None yet.
