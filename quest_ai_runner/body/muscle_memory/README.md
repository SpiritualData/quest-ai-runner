# muscle_memory

Breadcrumb: [Top](../../../esoi/README.md) > [Quest Body](../README.md) > muscle_memory

Part of [Quest Body](../README.md)

### Top implementations of Muscle Memory

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Quest entries found by meaning, confirmed and carried out directly (`quest_wording_then_confirmed`) | 100% (73 of 73 cases) | $0.0001 | selected |
| 2 | Quest's labeled examples in its hosted vector store (`quest_labeled_examples`) | 70% (28 of 40 cases) | free |  |
| 3 | Quest's standard tools as practiced operations (`quest_standard_tools`) | 55% (40 of 73 cases) | free |  |

**How it is scored:** Everyday Quest requests carried out directly, rightly and fast. Ensures the requests a person makes of Quest every day (add a goal, see current goals, see a day, move a goal) are carried out directly, in seconds, and only when that is what was asked.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

## Implementations

| Implementation | Handle | Purpose | Code | Selected |
|---|---|---|---|---|
| Quest's standard tools as practiced operations | `muscle-memory:quest_standard_tools` | Every one of Quest's standard functions is a practiced-operation entry generated from the function's own definition, with example requests, steps, the reply and its kind: a read, a change whose details the person states, a change that needs another person or cannot be undone, or work whose content must be written. Composite entries cover adding a goal, placing a goal at a time, moving a goal and current goals across quests. Recalled by shared words alone, with no model call. | [`standard_operations.py`](standard_operations.py) |  |
| Quest's labeled examples in its hosted vector store | `muscle-memory:quest_labeled_examples` | The hub's nearest-labeled-examples arm over Quest's declared operations with no confirmation: whatever lies nearest is recalled. | [`labeled_examples_store.py`](labeled_examples_store.py) |  |
| Quest entries found by meaning, confirmed and carried out directly | `muscle-memory:quest_wording_then_confirmed` | The entries nearest the request in meaning (Quest's vector store) and by wording are the candidates; one fast model call confirms which the request asks for and fills its values; reads and stated changes are then carried out directly with the declared reply, held for approval when the conversation requires it, asked about when a value is missing, and correctable or undoable afterwards by a form or a follow-up message. Everything else goes to the planner. | [`standard_operations.py`](standard_operations.py) | selected |

## Metrics

- Everyday Quest requests carried out directly, rightly and fast (`metric-practiced-quest-operations`): Ensures the requests a person makes of Quest every day (add a goal, see current goals, see a day, move a goal) are carried out directly, in seconds, and only when that is what was asked. (leader `quest_wording_then_confirmed`, 73 of 73 cases)

## Where to go next

- Up: [quest_ai_runner](../../README.md)
- Intent: [Quest Body](../README.md)
- Repository: [top README](../../../README.md)
- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)

*Generated from the CSV files in this folder by `esoi readmes`. Edit the CSV files, not this page.*
