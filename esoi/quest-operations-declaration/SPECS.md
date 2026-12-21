# Specifications of quest-operations-declaration

**Quest Operations Declaration**
*Generated from the CSV files in this folder by `esoi check --write-docs` (or `esoi specs pages`). You may edit the fields below, here on GitHub or in an editor: write each field as `**Name**: text`, a list as bullets, a new specification as a `### new` heading with its fields under the kind it belongs to. A field written by a person carries `[human]` inside its bold name (generated; leave it as it is). Then run `esoi specs apply`, which writes your changes into the CSV files; `esoi check` reports a page with changes not yet applied. Lines that start with `>` are generated and are not read back.*

**Go to**: [Overview of this folder](README.md) · Parent intent: [Quest AI Runner](../SPECS.md#quest-ai-runner)

## Intent

### quest-operations-declaration

<!-- esoi-base: name=ed37995e vision_statement=199b1e07 implements=ffb1c185 artifacts=6cc90df0 description=1520e135 advantages=5091c6fd disadvantages=eb1c8f28 -->

**Name:** Quest Operations Declaration

**Vision statement:** Quest tells the hub every operation it supports, what each changes and who may use it now.

**Implements:** [declare-what-quest-can-do](../../quest_ai_runner/SPECS.md#declare-what-quest-can-do) (Declare what Quest can do)

**Artifacts:**
- [quest_ai_runner/body/hands/quest_operations](../../quest_ai_runner/body/hands/quest_operations)
- [quest_ai_runner/body/muscle_memory](../../quest_ai_runner/body/muscle_memory)

**Description [human]:** Spec-only intent: the operations Quest supports as the hub is told them, with the requests each serves, what each changes and who may use it now; its artifacts name the code folders.

**Advantages [human]:** The hub plans from the operations Quest declares instead of operations Quest AI Runner guesses.

**Disadvantages [human]:** A spec-only intent: its code stays in the folders its artifacts name until the declarations move into one folder.

> Not filled in (add a line such as `**Opportunities:** text` to fill one): Opportunities, Solution coherence, Solution diagram, Uses solution ids.

## Problems

None yet.

## Ideals

None yet.

## Solutions

None yet.
