# neural_pathways

Breadcrumb: [Top](../../../../esoi/README.md) > [Intelligence](../../README.md) > [Subconscious](../README.md) > neural_pathways

Part of [Subconscious](../README.md)

### Top implementations of Offer steps that similar requests needed

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Quest Turn Reads Ahead (`quest_turn`) | 100% (6 of 6 cases) | free | selected |

**How it is scored:** **[Measure implementations on real cases](SPECS.md#metric-for-offer-steps-that-similar-requests-needed)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

## Implementations

| Implementation | Handle | Purpose | Code | Selected | Depends on |
|---|---|---|---|---|---|
| **[Quest Turn Reads Ahead](SPECS.md#offer-steps-that-similar-requests-neededquest_turn)** | `offer-steps-that-similar-requests-needed:quest_turn` | Runs the hub's read-ahead inside a Quest turn: the steps a person's similar requests took are read from the log the host supplies, the ones that change nothing run through the planner's own reads and tools before the first plan, and the turn's steps are recorded when it ends. | [`turn_pathways.py`](turn_pathways.py) | selected | `@esoi/evolve-python-code` |

## Metrics

- **[Measure implementations on real cases](SPECS.md#metric-for-offer-steps-that-similar-requests-needed):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use. (leader `quest_turn`, 6 of 6 cases)

## Where to go next

- Up: [quest_ai_runner](../../../README.md)
- Intent: [Subconscious](../README.md)
- Repository: [top README](../../../../README.md)
- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)

*Generated from the CSV files in this folder by `esoi readmes`. Edit the CSV files, not this page.*
