# Person Allowance Declaration

**Vision statement:** Quest tells the hub what the person allows read, changed and run unasked.

Breadcrumb: [Top](../README.md) > Person Allowance Declaration

This sub-intent is an implementation of the solution `declare-what-the-person-allows` of its parent intent [`quest-ai-runner`](../README.md).

**Description [human]:** Spec-only intent: what a person allows read, changed and run unasked, by app and by quest, as the hub applies it; its artifacts name the code folders.

**Advantages [human]:** The hub applies the person's own choices, never a default Quest AI Runner invents.

**Disadvantages [human]:** A spec-only intent: its code stays in the folders its artifacts name until the declarations move into one folder.

**Artifacts:** [quest_ai_runner/intelligence/proactivity](../../quest_ai_runner/intelligence/proactivity); [quest_ai_runner/body/intake_sources](../../quest_ai_runner/body/intake_sources)

## Definitions

- **Hub** ([defined in Quest AI Runner](../README.md)): The AI Hub of Hubs, the shared library that does the thinking any product could use: choosing what to read, planning, calling AI models, checking the work and learning from corrections.
- **Quest** ([defined in Quest AI Runner](../README.md)): The app where a person keeps what they are working toward, with its goals, habits, notes and tasks.
- **A quest** ([defined in Quest AI Runner](../README.md)): One thing a person is working toward in Quest, with everything recorded about it.
- **Representative** ([defined in Quest AI Runner](../README.md)): The AI character that answers for a person or a team in Quest.

## Specification files

- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)
- Specifications: [intent.csv](intent.csv), [problems.csv](problems.csv), [ideals.csv](ideals.csv), [solutions.csv](solutions.csv), [implementations.csv](implementations.csv), [metrics.csv](metrics.csv)

*Generated from the CSV files beside this page by `esoi readmes`. Edit the CSV files, not this page.*
