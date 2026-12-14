# neural_pathways

Breadcrumb: [Top](../../../../esoi/README.md) > [Intelligence](../../README.md) > [Subconscious](../README.md) > neural_pathways

Part of [Subconscious](../README.md)

### Top implementations of Neural Pathways

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Quest turn reads ahead (`quest_turn`) | 100% (6 of 6 cases) | free | selected |

**How it is scored:** Reads a Quest request always needs are ready at the first plan. Ensures the reads a person's similar requests always needed are done before the first plan, and that nothing which changes the account runs ahead.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

## Implementations

| Implementation | Handle | Purpose | Code | Selected |
|---|---|---|---|---|
| Quest turn reads ahead | `neural-pathways:quest_turn` | Runs the hub's read-ahead inside a Quest turn: the steps a person's similar requests took are read from the log the host supplies, the ones that change nothing run through the planner's own reads and tools before the first plan, and the turn's steps are recorded when it ends. | [`turn_pathways.py`](turn_pathways.py) | selected |

## Metrics

- Reads a Quest request always needs are ready at the first plan (`metric-quest-reads-ready`): Ensures the reads a person's similar requests always needed are done before the first plan, and that nothing which changes the account runs ahead. (leader `quest_turn`, 6 of 6 cases)

## Where to go next

- Up: [quest_ai_runner](../../../README.md)
- Intent: [Subconscious](../README.md)
- Repository: [top README](../../../../README.md)
- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)

*Generated from the CSV files in this folder by `esoi readmes`. Edit the CSV files, not this page.*
