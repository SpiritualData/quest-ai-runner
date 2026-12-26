# Specifications of cross-environment-context

**Cross-Environment Context**
*Generated from the CSV files in this folder by `esoi check --write-docs` (or `esoi specs pages`). You may edit the fields below, here on GitHub or in an editor: write each field as `**Name**: text`, a list as bullets, a new specification as a `### new` heading with its fields under the kind it belongs to. A field written by a person carries `[human]` inside its bold name (generated; leave it as it is). Then run `esoi specs apply`, which writes your changes into the CSV files; `esoi check` reports a page with changes not yet applied. Lines that start with `>` are generated and are not read back.*

**Go to**: [Overview of this folder](README.md) · Parent intent: [Quest AI Runner](../SPECS.md#quest-ai-runner)

## Intent

### cross-environment-context

<!-- esoi-base: name=150829f7 vision_statement=b89eb008 implements=f32c073a artifacts=c13d99b1 description=7939259b advantages=bcf643ae disadvantages=eb1c8f28 -->

**Name:** Cross-Environment Context

**Vision statement:** A person's Quest context is built once for each environment an AI works in.

**Implements:** [centralize-context-across-environments](../../quest_ai_runner/SPECS.md#centralize-context-across-environments) (Centralize context across environments)

**Artifacts:**
- [quest_ai_runner/body/internal_context](../../quest_ai_runner/body/internal_context)
- [quest_ai_runner/body/intake_sources](../../quest_ai_runner/body/intake_sources)

**Description [human]:** Spec-only intent: one copy of a person's Quest context in the form each environment reads, within their scope; its artifacts name the code folders.

**Advantages [human]:** Every environment reads the same context, built once.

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
