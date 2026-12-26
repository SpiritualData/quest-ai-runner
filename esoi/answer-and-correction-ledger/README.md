# Answer and Correction Ledger

**Vision statement:** Quest tells the hub what each person answered or corrected, so it is learned from.

Breadcrumb: [Top](../README.md) > Answer and Correction Ledger

This sub-intent is an implementation of the solution `declare-what-people-answer-and-correct` of its parent intent [`quest-ai-runner`](../README.md).

**Description [human]:** Spec-only intent: each answer and correction with its person, quest scope, work and time, returned to the hub as corrections; its artifacts name the code folders.

**Advantages [human]:** A correction said once is remembered in every later run.

**Disadvantages [human]:** A spec-only intent: its code stays in the folders its artifacts name until the declarations move into one folder.

**Artifacts:** [quest_ai_runner/consciousness/feedback_learning](../../quest_ai_runner/consciousness/feedback_learning); [quest_ai_runner/body/intake_sources](../../quest_ai_runner/body/intake_sources)

## Definitions

- **Hub** ([defined in Quest AI Runner](../README.md)): The AI Hub of Hubs, the shared library that does the thinking any product could use: choosing what to read, planning, calling AI models, checking the work and learning from corrections.
- **Quest** ([defined in Quest AI Runner](../README.md)): The app where a person keeps what they are working toward, with its goals, habits, notes and tasks.
- **A quest** ([defined in Quest AI Runner](../README.md)): One thing a person is working toward in Quest, with everything recorded about it.
- **Representative** ([defined in Quest AI Runner](../README.md)): The AI character that answers for a person or a team in Quest.

## Specification files

- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)
- Specifications: [intent.csv](intent.csv), [problems.csv](problems.csv), [ideals.csv](ideals.csv), [solutions.csv](solutions.csv), [implementations.csv](implementations.csv), [metrics.csv](metrics.csv)

*Generated from the CSV files beside this page by `esoi readmes`. Edit the CSV files, not this page.*
