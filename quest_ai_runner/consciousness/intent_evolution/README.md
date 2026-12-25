# intent_evolution

Breadcrumb: [Top](../../../esoi/README.md) > [Quest Consciousness](../README.md) > intent_evolution

Part of [Quest Consciousness](../README.md)

### Top implementations of Help users discover what works for their intents

| Implementation | Result | In use |
|---|---|---|
| History Floor (`history_floor`) | not measured | selected |

*No implementation has a recorded result yet, so the choice is not backed by a measurement.*

**How it is scored:** **[Measure implementations on real cases](../SPECS.md#metric-for-help-users-discover-what-works-for-their-intents)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

## Implementations

| Implementation | Handle | Purpose | Code | Selected | Depends on |
|---|---|---|---|---|---|
| **[History Floor](SPECS.md#intent-evolutionhistory_floor)** | `intent-evolution:history_floor` | Reads only the quest it is handed and asks no model: no intents or an experiment already running means no suggestion; otherwise a past history entry that worked is offered again with the metric it was checked by; otherwise one small experiment on the first intent, checked by the quest's first metric. | [`history_floor.py`](history_floor.py) | selected | `@esoi/evolve-python-code` |

## Where to go next

- Up: [quest_ai_runner](../../README.md)
- Intent: [Quest Consciousness](../README.md)
- Repository: [top README](../../../README.md)
- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)

*Generated from the CSV files in this folder by `esoi readmes`. Edit the CSV files, not this page.*
