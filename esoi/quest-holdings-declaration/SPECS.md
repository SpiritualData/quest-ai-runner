# Specifications of quest-holdings-declaration

**Quest Holdings Declaration**
*Generated from the CSV files in this folder by `esoi check --write-docs` (or `esoi specs pages`). You may edit the fields below, here on GitHub or in an editor: write each field as `**Name**: text`, a list as bullets, a new specification as a `### new` heading with its fields under the kind it belongs to. A field written by a person carries `[human]` inside its bold name (generated; leave it as it is). Then run `esoi specs apply`, which writes your changes into the CSV files; `esoi check` reports a page with changes not yet applied. Lines that start with `>` are generated and are not read back.*

**Go to**: [Overview of this folder](README.md) · Parent intent: [Quest AI Runner](../SPECS.md#quest-ai-runner)

## Intent

### quest-holdings-declaration

<!-- esoi-base: name=7333cb30 vision_statement=23703953 implements=0736ab4b artifacts=823296fb description=b0dffb30 advantages=0ee8409e disadvantages=eb1c8f28 -->

**Name:** Quest Holdings Declaration

**Vision statement:** Quest tells the hub what a person holds, placed in its quest and scope.

**Implements:** [declare-what-quest-holds](../../quest_ai_runner/SPECS.md#declare-what-quest-holds) (Declare what Quest holds)

**Artifacts:**
- [quest_ai_runner/body/internal_context](../../quest_ai_runner/body/internal_context)
- [quest_ai_runner/intelligence/higher_mind/objectives](../../quest_ai_runner/intelligence/higher_mind/objectives)

**Description [human]:** Spec-only intent: the declarations of what a person's Quest holds (intents, quests, records and their scope) that Quest AI Runner hands the hub, with the code folders that hold them listed in its artifacts.

**Advantages [human]:** The hub reads each request's records from the quest it belongs to without Quest AI Runner knowing how Quest stores them.

**Disadvantages [human]:** A spec-only intent: its code stays in the folders its artifacts name until the declarations move into one folder.

> Not filled in (add a line such as `**Opportunities:** text` to fill one): Opportunities, Solution coherence, Solution diagram, Uses solution ids.

## Problems

None yet.

## Ideals

None yet.

## Solutions

None yet.
