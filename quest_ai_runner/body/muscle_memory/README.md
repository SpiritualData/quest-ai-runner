# muscle_memory

Breadcrumb: [Top](../../../esoi/README.md) > [Quest Body](../README.md) > muscle_memory

Part of [Quest Body](../README.md)

### Top implementations of Muscle Memory

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Quest wording first, then labeled examples confirmed by a model (`quest_wording_then_confirmed`) | 100% (73 of 73 cases) | $0.0001 | selected |
| 2 | Quest's labeled examples in its hosted vector store (`quest_labeled_examples`) | 70% (28 of 40 cases) | free |  |
| 3 | Quest's standard tools as practiced operations (`quest_standard_tools`) | 55% (40 of 73 cases) | free |  |

**How it is scored:** Quest requests reach their practiced operation. Ensures a request Quest supports reaches the operation Quest practices for it, however the person words it, so the first step is the right call.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

## Implementations

| Implementation | Handle | Purpose | Code | Selected |
|---|---|---|---|---|
| Quest's standard tools as practiced operations | `muscle-memory:quest_standard_tools` | The hub's declared-operations arm over Quest's standard tools: get_schedule, placing a goal at a time, list_quest_goals and find_quest, each with the exact planner call and the reply it supports. An operation is offered only when its tools are in the turn's registry, and a consumer may declare its own instead. | [`standard_operations.py`](standard_operations.py) |  |
| Quest's labeled examples in its hosted vector store | `muscle-memory:quest_labeled_examples` | The hub's nearest-labeled-examples arm over Quest's declared operations with no confirmation: whatever lies nearest is recalled. | [`labeled_examples_store.py`](labeled_examples_store.py) |  |
| Quest wording first, then labeled examples confirmed by a model | `muscle-memory:quest_wording_then_confirmed` | The wording entry answers first at no cost. Only when it recalls nothing, the nearest labeled examples in the vector store Quest hosts propose candidates, and one fast model call confirms which operation the request asks for, or none. | [`standard_operations.py`](standard_operations.py) | selected |

## Metrics

- Quest requests reach their practiced operation (`metric-practiced-quest-operations`): Ensures a request Quest supports reaches the operation Quest practices for it, however the person words it, so the first step is the right call. (leader `quest_wording_then_confirmed`, 73 of 73 cases)

## Where to go next

- Up: [quest_ai_runner](../../README.md)
- Intent: [Quest Body](../README.md)
- Repository: [top README](../../../README.md)
- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)

*Generated from the CSV files in this folder by `esoi readmes`. Edit the CSV files, not this page.*
