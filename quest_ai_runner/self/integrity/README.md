# Integrity

**Vision statement:** Every part of the runner is a specified solution whose best implementation runs as the state of the art moves.

Breadcrumb: [Top](../../../esoi/README.md) > [Quest Self](../README.md) > Integrity

This sub-intent is an implementation of the solution `verify-system-integrity` of its parent intent [`self`](../README.md).

**Opportunities:** A repository that specifies every part as a solution with alternatives and a metric lets the best implementation run as models and tools change. That is a space beyond the engine the top intent describes: the structure check and the selector belong to the esoi library, but QAR measures whether its assistant behaves by the structure, scores how much of its wiring is configuration and not code, keeps its tests runnable offline and its public code free of secrets, and loads one configuration per lane.

**Description:** QAR keeps its specifications as records under esoi and builds on the library's solutions to apply a project's structure: the application procedure, the structure check, the measurement harness and the implementation selector.

**Advantages:** No checker of QAR's own to maintain; every part is compared on the same cases and selected by its metric. Selected because: the evolvable-structure library already carries the machinery; QAR keeps only its records and configuration

**Disadvantages:** A dependency pinned by commit, and a runtime one because implementations are declared with its decorators; a rule or format change in the library needs a migration here; offline arms only unless a paid arm is run by decision.

**Artifacts:** [quest_ai_runner/self/area_integrity.py](../area_integrity.py)

## How the solutions fit together

Integrity keeps every part of the runner a specified solution whose best implementation runs, so the package, its front door, its configuration and its offline checks stay one measured whole.

## Definitions

- **Hub** ([defined in Quest AI Runner](../../../esoi/README.md)): The AI Hub of Hubs, the shared library that does the thinking any product could use: choosing what to read, planning, calling AI models, checking the work and learning from corrections.
- **Quest** ([defined in Quest AI Runner](../../../esoi/README.md)): The app where a person keeps what they are working toward, with its goals, habits, notes and tasks.
- **A quest** ([defined in Quest AI Runner](../../../esoi/README.md)): One thing a person is working toward in Quest, with everything recorded about it.
- **Representative** ([defined in Quest AI Runner](../../../esoi/README.md)): The AI character that answers for a person or a team in Quest.

## Metrics

- **[Measure implementations on real cases](SPECS.md#metric-for-apply-esoi-in-a-run-behave-by-esoi):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use. (leader `standing_instructions`, 30 of 60 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-judge-response-quality-judge-esoi-behavior):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use. (leader `model_judge`, 29 of 30 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-verify-system-integrity-verify-offline):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use. (leader `collect_by_file`, 29 of 29 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-verify-system-integrity-keep-secrets-out):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use. (leader `live_scanner`, 35 of 35 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-verify-system-integrity-tag-solutions):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use. (leader `tag_list_with_check`, 13 of 13 cases)

## Specification files

- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)
- Specifications: [intent.csv](intent.csv), [metrics.csv](metrics.csv)

*Generated from the CSV files beside this page by `esoi readmes`. Edit the CSV files, not this page.*
