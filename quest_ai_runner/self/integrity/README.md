# Integrity

**Vision statement:** Every part of the runner is a specified solution whose best implementation runs as the state of the art moves.

Breadcrumb: [Top](../../../esoi/README.md) > [Quest Self](../README.md) > Integrity

This sub-intent is an implementation of the solution `system-integrity` of its parent intent [`self`](../README.md). Opportunities: A repository that specifies every part as a solution with alternatives and a metric lets the best implementation run as models and tools change. That is a space beyond the engine the top intent describes: the structure check and the selector belong to the esoi library, but QAR measures whether its assistant behaves by the structure, scores how much of its wiring is configuration and not code, keeps its tests runnable offline and its public code free of secrets, and loads one configuration per lane.

## How the solutions fit together

Integrity keeps every part of the runner a specified solution whose best implementation runs, so the package, its front door, its configuration and its offline checks stay one measured whole.

## Metrics and their leaders

- Real measurement (`metric-behave-by-esoi`): Measure every implementation as it is truly used.: leader `standing_instructions`, 30 of 60 cases
- Real measurement (`metric-judge-esoi-behavior`): Measure every implementation as it is truly used.: leader `model_judge`, 29 of 30 cases
- Real measurement (`metric-verify-offline`): Measure every implementation as it is truly used.: leader `collect_by_file`, 29 of 29 cases
- Real measurement (`metric-keep-secrets-out`): Measure every implementation as it is truly used.: leader `live_scanner`, 34 of 35 cases
- Real measurement (`metric-tag-solutions`): Measure every implementation as it is truly used.: leader `tag_list_with_check`, 13 of 13 cases

## Where to go next

- Parent intent: [Quest Self](../README.md)
- Repository: [top README](../../../README.md)
- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)
- Specifications: [intent.csv](intent.csv), [metrics.csv](metrics.csv)

---

## The full specifications

### Metrics

- Real measurement (`metric-behave-by-esoi`): Measure every implementation as it is truly used.; `esoi run esoi_behavior --impl insitu_standing_instructions`
- Real measurement (`metric-judge-esoi-behavior`): Measure every implementation as it is truly used.; `esoi run esoi_judge --impl model_judge`
- Real measurement (`metric-verify-offline`): Measure every implementation as it is truly used.; `esoi run verify_offline --impl collect_by_file`
- Real measurement (`metric-keep-secrets-out`): Measure every implementation as it is truly used.; `esoi run keep_secrets_out --impl live_scanner`
- Real measurement (`metric-tag-solutions`): Measure every implementation as it is truly used.; `esoi run tag_solutions --impl tag_list_with_check`


*Generated from the CSV files beside this page by `esoi readmes`. Edit the CSV files, not this page.*
