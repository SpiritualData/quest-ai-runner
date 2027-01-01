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

- **[Judge response quality](SPECS.md#metric-for-apply-esoi-in-a-run-behave-by-esoi):** The pass rate, passed cases out of cases run, of each implementation on the same cases, with the recorded cost as the tie-break; each run is one row of the results file pinned to the commit and the cases hash, and the leaderboard compares rows only when the hash matches. Cannot see: This is a tie, not a win: the recorded rows are stratified samples at the cheapest tier and the same arms moved by several cases between two same-day recordings, so a lead of a few cases is inside the noise. The judge and the replies are the same small model, the in-situ arm has no tools (it scores the stated plan, not a diff from a real task), and calibration against the owner's verdicts is pending the owner's review of the cases. (leader `standing_instructions`, 30 of 60 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-judge-response-quality-judge-esoi-behavior):** The pass rate, passed cases out of cases run, of each implementation on the same cases, with the recorded cost as the tie-break; each run is one row of the results file pinned to the commit and the cases hash, and the leaderboard compares rows only when the hash matches. Cannot see: The labels come from the case author, who also wrote the regex checks, so agreement shows the judge is not broken, not that it matches the owner's reading. (leader `model_judge`, 29 of 30 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-verify-system-integrity-verify-offline):** Whether every test file collects offline, from the latest row of the results log. Cannot see: Collection proves tests import and parametrise, not that they pass or stay offline; a missing fixture only fails at setup. (leader `collect_by_file`, 29 of 29 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-verify-system-integrity-keep-secrets-out):** The pass rate, passed cases out of cases run, of the live implementation on the rule's cases, recorded as a row of the results file pinned to the commit and the cases hash; a rule holds or does not, so the implementations are never ranked and a deliberately broken baseline must fail the same cases. Cannot see: The scan reads working files unless `esoi hygiene --history` is asked for, and knows only the secret shapes in the esoi hygiene scanner, so a vendor token with a new shape passes until the scanner gains a pattern and a planted case is added. (leader `live_scanner`, 32 of 35 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-verify-system-integrity-tag-solutions):** Offline part: per case, the rule's problem lines and notes against the faults the case names, or the solutions the lookup returns; one row per run pinned to the commit and the cases hash, with no model call, and the deliberately broken baseline (esoi run tag_solutions --impl tag_solutions.broken.membership_only:build, run by hand because a metric command names arms under impls/ only) must fail. Planned part: per tag, the share of labelled requests where the right solution is missed without it, against the share with all tags. Cannot see: Planned and unmeasured until search-cards-and-specs and its labelled requests exist: whether each tag mitigates the problems it links, as the share of labelled requests where a solution that covers or constrains the change is missed with the tags and with each tag removed in turn; a tag whose removal misses nothing more is retired. (leader `tag_list_with_check`, 13 of 13 cases)

## Specification files

- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)
- Specifications: [intent.csv](intent.csv), [metrics.csv](metrics.csv)

*Generated from the CSV files beside this page by `esoi readmes`. Edit the CSV files, not this page.*
