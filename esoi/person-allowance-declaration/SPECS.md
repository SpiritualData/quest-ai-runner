# Specifications of person-allowance-declaration

**Person Allowance Declaration**
*Generated from the CSV files in this folder by `esoi check --write-docs` (or `esoi specs pages`). You may edit the fields below, here on GitHub or in an editor: write each field as `**Name**: text`, a list as bullets, a new specification as a `### new` heading with its fields under the kind it belongs to. A field written by a person carries `[human]` inside its bold name (generated; leave it as it is). Then run `esoi specs apply`, which writes your changes into the CSV files; `esoi check` reports a page with changes not yet applied. Lines that start with `>` are generated and are not read back.*

**Go to**: [Overview of this folder](README.md) · Parent intent: [Quest AI Runner](../SPECS.md#quest-ai-runner)

## Intent

### person-allowance-declaration

<!-- esoi-base: name=e1f6fd60 vision_statement=267194ed implements=7c264473 artifacts=4b3ad187 description=3c80366e advantages=542b90f3 disadvantages=eb1c8f28 -->

**Name:** Person Allowance Declaration

**Vision statement:** Quest tells the hub what the person allows read, changed and run unasked.

**Implements:** [declare-what-the-person-allows](../../quest_ai_runner/SPECS.md#declare-what-the-person-allows) (Declare what the person allows)

**Artifacts:**
- [quest_ai_runner/intelligence/proactivity](../../quest_ai_runner/intelligence/proactivity)
- [quest_ai_runner/body/intake_sources](../../quest_ai_runner/body/intake_sources)

**Description [human]:** Spec-only intent: what a person allows read, changed and run unasked, by app and by quest, as the hub applies it; its artifacts name the code folders.

**Advantages [human]:** The hub applies the person's own choices, never a default Quest AI Runner invents.

**Disadvantages [human]:** A spec-only intent: its code stays in the folders its artifacts name until the declarations move into one folder.

> Not filled in (add a line such as `**Opportunities:** text` to fill one): Opportunities, Solution coherence, Solution diagram, Definitions, Uses solution ids.

> **Definitions inherited from the intents above** (generated)
>
> - **Hub** ([defined in Quest AI Runner](../SPECS.md#quest-ai-runner)): The AI Hub of Hubs, the shared library that does the thinking any product could use: choosing what to read, planning, calling AI models, checking the work and learning from corrections.
> - **Quest** ([defined in Quest AI Runner](../SPECS.md#quest-ai-runner)): The app where a person keeps what they are working toward, with its goals, habits, notes and tasks.
> - **A quest** ([defined in Quest AI Runner](../SPECS.md#quest-ai-runner)): One thing a person is working toward in Quest, with everything recorded about it.
> - **Representative** ([defined in Quest AI Runner](../SPECS.md#quest-ai-runner)): The AI character that answers for a person or a team in Quest.

## Problems

None yet.

## Ideals

None yet.

## Solutions

None yet.
