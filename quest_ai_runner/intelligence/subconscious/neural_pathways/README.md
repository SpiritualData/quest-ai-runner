# neural_pathways

Breadcrumb: [Top](../../../../esoi/README.md) > [Intelligence](../../README.md) > [Subconscious](../README.md) > neural_pathways

Part of [Subconscious](../README.md)

## Definitions

- **Hub** ([defined in Quest AI Runner](../../../../esoi/README.md)): The AI Hub of Hubs, the shared library that does the thinking any product could use: choosing what to read, planning, calling AI models, checking the work and learning from corrections.
- **Quest** ([defined in Quest AI Runner](../../../../esoi/README.md)): The app where a person keeps what they are working toward, with its goals, habits, notes and tasks.
- **A quest** ([defined in Quest AI Runner](../../../../esoi/README.md)): One thing a person is working toward in Quest, with everything recorded about it.
- **Representative** ([defined in Quest AI Runner](../../../../esoi/README.md)): The AI character that answers for a person or a team in Quest.

### Top implementations of Offer steps that similar requests needed

| Implementation | Result | In use |
|---|---|---|
| Quest Turn Reads Ahead (`quest_turn`, retired) | not measured |  |

*No implementation has a recorded result yet, so the choice is not backed by a measurement.*

**How it is scored:** **[Measure implementations on real cases](SPECS.md#metric-for-offer-steps-that-similar-requests-needed)**. The share of scripted turns passed: the learned reads run before the first plan inside the time budget, a step that changes the account never runs ahead, and one person's log never reaches another's turn.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

## Implementations

| Implementation | Handle | Purpose | Code | Selected | Depends on |
|---|---|---|---|---|---|
| **[Quest Turn Reads Ahead](SPECS.md#offer-steps-that-similar-requests-neededquest_turn)** | `offer-steps-that-similar-requests-needed:quest_turn` | Runs the hub's read-ahead inside a Quest turn: the steps a person's similar requests took are read from the log the host supplies, the ones that change nothing run through the planner's own reads and tools before the first plan, and the turn's steps are recorded when it ends. | no code yet |  | `@esoi/evolve-python-code` |

## Metrics

- **[Measure implementations on real cases](SPECS.md#metric-for-offer-steps-that-similar-requests-needed):** The share of scripted turns passed: the learned reads run before the first plan inside the time budget, a step that changes the account never runs ahead, and one person's log never reaches another's turn. Cannot see: Whether the planner then needs fewer calls is seen only on a real turn.

## Where to go next

- Up: [quest_ai_runner](../../../README.md)
- Intent: [Subconscious](../README.md)
- Repository: [top README](../../../../README.md)
- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)

*Generated from the CSV files in this folder by `esoi readmes`. Edit the CSV files, not this page.*
