# Specifications of answer-and-correction-ledger

**Answer and Correction Ledger**
*Generated from the CSV files in this folder by `esoi check --write-docs` (or `esoi specs pages`). You may edit the fields below, here on GitHub or in an editor: write each field as `**Name**: text`, a list as bullets, a new specification as a `### new` heading with its fields under the kind it belongs to. A field written by a person carries `[human]` inside its bold name (generated; leave it as it is). Then run `esoi specs apply`, which writes your changes into the CSV files; `esoi check` reports a page with changes not yet applied. Lines that start with `>` are generated and are not read back.*

**Go to**: [Overview of this folder](README.md) · Parent intent: [Quest AI Runner](../SPECS.md#quest-ai-runner)

## Intent

### answer-and-correction-ledger

<!-- esoi-base: name=8d7a4bb7 vision_statement=7be9c0c3 implements=febedd5a artifacts=15373050 description=53b7ec19 advantages=8b3b78ff disadvantages=eb1c8f28 -->

**Name:** Answer and Correction Ledger

**Vision statement:** Quest tells the hub what each person answered or corrected, so it is learned from.

**Implements:** [declare-what-people-answer-and-correct](../../quest_ai_runner/SPECS.md#declare-what-people-answer-and-correct) (Declare what people answer and correct)

**Artifacts:**
- [quest_ai_runner/consciousness/feedback_learning](../../quest_ai_runner/consciousness/feedback_learning)
- [quest_ai_runner/body/intake_sources](../../quest_ai_runner/body/intake_sources)

**Description [human]:** Spec-only intent: each answer and correction with its person, quest scope, work and time, returned to the hub as corrections; its artifacts name the code folders.

**Advantages [human]:** A correction said once is remembered in every later run.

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
