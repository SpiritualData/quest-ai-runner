# Quest Operations Declaration

**Vision statement:** Quest tells the hub every operation it supports, what each changes and who may use it now.

Breadcrumb: [Top](../README.md) > Quest Operations Declaration

This sub-intent is an implementation of the solution `declare-what-quest-can-do` of its parent intent [`quest-ai-runner`](../README.md).

**Description [human]:** Spec-only intent: the operations Quest supports as the hub is told them, with the requests each serves, what each changes and who may use it now; its artifacts name the code folders.

**Advantages [human]:** The hub plans from the operations Quest declares instead of operations Quest AI Runner guesses.

**Disadvantages [human]:** A spec-only intent: its code stays in the folders its artifacts name until the declarations move into one folder.

**Artifacts:** [quest_ai_runner/body/hands/quest_operations](../../quest_ai_runner/body/hands/quest_operations); [quest_ai_runner/body/muscle_memory](../../quest_ai_runner/body/muscle_memory)

## Definitions

- **Hub** ([defined in Quest AI Runner](../README.md)): The AI Hub of Hubs, the shared library that does the thinking any product could use: choosing what to read, planning, calling AI models, checking the work and learning from corrections.
- **Quest** ([defined in Quest AI Runner](../README.md)): The app where a person keeps what they are working toward, with its goals, habits, notes and tasks.
- **A quest** ([defined in Quest AI Runner](../README.md)): One thing a person is working toward in Quest, with everything recorded about it.
- **Representative** ([defined in Quest AI Runner](../README.md)): The AI character that answers for a person or a team in Quest.

## Code view

Each solution as a function call: inputs by position, parameters by name, outputs on the left.

```python
answer_requests_with_practiced_operations()
match_requests_to_labeled_examples()
```

## Solutions

### [Answer requests with practiced operations](SPECS.md#answer-requests-with-practiced-operations) ([`answer-requests-with-practiced-operations`](SPECS.md#answer-requests-with-practiced-operations))

- **Uses:** `@esoi/evolve-python-code`
- **Used by:** [Declare what Quest can do](../../quest_ai_runner/README.md)
- **Entry call:** No entry declared
- **Selected implementation:** **[Quest Entries Found by Meaning, Confirmed and Carried Out Directly](../../quest_ai_runner/body/muscle_memory/SPECS.md#answer-requests-with-practiced-operationsquest_wording_then_confirmed):** The entries nearest the request in meaning (Quest's vector store) and by wording are the candidates; one fast model call confirms which the request asks for and fills its values; reads and stated changes are then carried out directly with the declared reply, held for approval when the conversation requires it, asked about when a value is missing, and correctable or undoable afterwards by a form or a follow-up message. Everything else goes to the planner.
- **Metric:** **[Measure implementations on real cases](../../quest_ai_runner/body/muscle_memory/SPECS.md#metric-for-answer-requests-with-practiced-operations):** On labelled Quest requests: the count of operations carried out that the request did not ask for (none is the bar), the share of supported requests carried out directly, and the seconds and model calls of each. Cannot see: Wordings nobody labelled are not represented. Seconds are measured on the dev backend and differ in production.
  - **Formula:** [(measurement-harness, 0.3333), (labelled-answer-check, 0.3333), (resource-metering, 0.3333)]
  - **Measured by:**
    - **[measurement-harness](../../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)**
    - **[labelled-answer-check](../../quest_ai_runner/self/measuring_methods/SPECS.md#labelled-answer-check)**
    - **[resource-metering](../../quest_ai_runner/self/measuring_methods/SPECS.md#resource-metering)**

#### Top implementations of Answer requests with practiced operations

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Quest Entries Found by Meaning, Confirmed and Carried Out Directly (`quest_wording_then_confirmed`) | 100% (73 of 73 cases) | $0.0001 | selected |
| 2 | Quest's Labeled Examples in Its Hosted Vector Store (`quest_labeled_examples`) | 70% (28 of 40 cases) | free |  |
| 3 | Quest's Standard Tools as Practiced Operations (`quest_standard_tools`) | 55% (40 of 73 cases) | free |  |

How sure: the lead of `quest_wording_then_confirmed` is large enough to expect it on other cases like these.

**How it is scored:** **[Measure implementations on real cases](../../quest_ai_runner/body/muscle_memory/SPECS.md#metric-for-answer-requests-with-practiced-operations)**. On labelled Quest requests: the count of operations carried out that the request did not ask for (none is the bar), the share of supported requests carried out directly, and the seconds and model calls of each.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### [Match requests to labeled examples](SPECS.md#match-requests-to-labeled-examples) ([`match-requests-to-labeled-examples`](SPECS.md#match-requests-to-labeled-examples))

- **Used by:** [Declare what Quest can do](../../quest_ai_runner/README.md)
- **Entry call:** No entry declared
- **Selected implementation:** None selected

## One level below

This intent is implemented by the sub-intents and solutions below it; each shows whether it goes deeper. A link to SPECS.md goes to a solution with no page of its own: its full specification, with its implementations, is there.

- **[Answer requests with practiced operations](SPECS.md#answer-requests-with-practiced-operations)**
- **[Match requests to labeled examples](SPECS.md#match-requests-to-labeled-examples)**

## Solutions from a library

- [Answer requests with practiced operations](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/body/README.md) (`answer-requests-with-practiced-operations`): A request a system handles every day is carried out by the operation the system already practices for it, in seconds and with one or two small model calls, without the planning, reading and checking a new request needs. Adopted from the library `hub`.
- [Match requests to labeled examples](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/body/README.md) (`match-requests-to-labeled-examples`): A person's request finds the few labels it most likely asks for by nearness in meaning to labeled example requests. Adopted from the library `hub`.

## Specification files

- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)
- Specifications: [intent.csv](intent.csv), [problems.csv](problems.csv), [ideals.csv](ideals.csv), [solutions.csv](solutions.csv), [implementations.csv](implementations.csv), [metrics.csv](metrics.csv)

*Generated from the CSV files beside this page by `esoi readmes`. Edit the CSV files, not this page.*
