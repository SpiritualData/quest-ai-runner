# muscle_memory

Breadcrumb: [Top](../../../esoi/README.md) > [Quest Body](../README.md) > muscle_memory

Part of [Quest Body](../README.md)

## Definitions

- **Hub** ([defined in Quest AI Runner](../../../esoi/README.md)): The AI Hub of Hubs, the shared library that does the thinking any product could use: choosing what to read, planning, calling AI models, checking the work and learning from corrections.
- **Quest** ([defined in Quest AI Runner](../../../esoi/README.md)): The app where a person keeps what they are working toward, with its goals, habits, notes and tasks.
- **A quest** ([defined in Quest AI Runner](../../../esoi/README.md)): One thing a person is working toward in Quest, with everything recorded about it.
- **Representative** ([defined in Quest AI Runner](../../../esoi/README.md)): The AI character that answers for a person or a team in Quest.

### Top implementations of Answer requests with practiced operations

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Quest Entries Found by Meaning, Confirmed and Carried Out Directly (`quest_wording_then_confirmed`) | 100% (73 of 73 cases) | $0.0001 | selected |
| 2 | Quest's Labeled Examples in Its Hosted Vector Store (`quest_labeled_examples`) | 70% (28 of 40 cases) | free |  |
| 3 | Quest's Standard Tools as Practiced Operations (`quest_standard_tools`) | 55% (40 of 73 cases) | free |  |

How sure: the lead of `quest_wording_then_confirmed` is large enough to expect it on other cases like these.

**How it is scored:** **[Measure implementations on real cases](SPECS.md#metric-for-answer-requests-with-practiced-operations)**. On labelled Quest requests: the count of operations carried out that the request did not ask for (none is the bar), the share of supported requests carried out directly, and the seconds and model calls of each.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

## Implementations

| Implementation | Handle | Purpose | Code | Selected | Depends on |
|---|---|---|---|---|---|
| **[Quest's Standard Tools as Practiced Operations](SPECS.md#answer-requests-with-practiced-operationsquest_standard_tools)** | `answer-requests-with-practiced-operations:quest_standard_tools` | Every one of Quest's standard functions is a practiced-operation entry generated from the function's own definition, with example requests, steps, the reply and its kind: a read, a change whose details the person states, a change that needs another person or cannot be undone, or work whose content must be written. Composite entries cover adding a goal, placing a goal at a time, moving a goal and current goals across quests. Recalled by shared words alone, with no model call. | [`standard_operations.py`](standard_operations.py) |  | `@esoi/evolve-python-code` |
| **[Quest's Labeled Examples in Its Hosted Vector Store](SPECS.md#answer-requests-with-practiced-operationsquest_labeled_examples)** | `answer-requests-with-practiced-operations:quest_labeled_examples` | The hub's nearest-labeled-examples arm over Quest's declared operations with no confirmation: whatever lies nearest is recalled. | [`labeled_examples_store.py`](labeled_examples_store.py) |  | `@esoi/evolve-python-code` |
| **[Quest Entries Found by Meaning, Confirmed and Carried Out Directly](SPECS.md#answer-requests-with-practiced-operationsquest_wording_then_confirmed)** | `answer-requests-with-practiced-operations:quest_wording_then_confirmed` | The entries nearest the request in meaning (Quest's vector store) and by wording are the candidates; one fast model call confirms which the request asks for and fills its values; reads and stated changes are then carried out directly with the declared reply, held for approval when the conversation requires it, asked about when a value is missing, and correctable or undoable afterwards by a form or a follow-up message. Everything else goes to the planner. | [`standard_operations.py`](standard_operations.py) | selected | `@esoi/evolve-python-code` |

## Metrics

- **[Measure implementations on real cases](SPECS.md#metric-for-answer-requests-with-practiced-operations):** On labelled Quest requests: the count of operations carried out that the request did not ask for (none is the bar), the share of supported requests carried out directly, and the seconds and model calls of each. Cannot see: Wordings nobody labelled are not represented. Seconds are measured on the dev backend and differ in production. (leader `quest_wording_then_confirmed`, 73 of 73 cases)

## Where to go next

- Up: [quest_ai_runner](../../README.md)
- Intent: [Quest Body](../README.md)
- Repository: [top README](../../../README.md)
- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)

*Generated from the CSV files in this folder by `esoi readmes`. Edit the CSV files, not this page.*
