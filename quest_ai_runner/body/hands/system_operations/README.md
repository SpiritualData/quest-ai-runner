# Carry out a system's operations

**Purpose (inherited from @hub/carry-out-a-systems-operations):** Let the AI act in a system it did not build, with each promise and each report resting on what that system says.

Breadcrumb: [Top](../../../../esoi/README.md) > [Quest Body](../../README.md) > Carry out a system's operations

Part of [Quest Body](../../README.md)

## Definitions

- **Hub** ([defined in Quest AI Runner](../../../../esoi/README.md)): The AI Hub of Hubs, the shared library that does the thinking any product could use: choosing what to read, planning, calling AI models, checking the work and learning from corrections.
- **Quest** ([defined in Quest AI Runner](../../../../esoi/README.md)): The app where a person keeps what they are working toward, with its goals, habits, notes and tasks.
- **A quest** ([defined in Quest AI Runner](../../../../esoi/README.md)): One thing a person is working toward in Quest, with everything recorded about it.
- **Representative** ([defined in Quest AI Runner](../../../../esoi/README.md)): The AI character that answers for a person or a team in Quest.

## [Carry out a system's operations](README.md) ([`carry-out-a-systems-operations`](SPECS.md#carry-out-a-systems-operations))

**Approach (inherited from @hub/carry-out-a-systems-operations):** State everything a system lets the AI read or change in one list, and answer every call with an account of what it did.

**Application question (inherited from @hub/carry-out-a-systems-operations):** What may the AI do in your system, and what waits for a person's yes?

**Out of scope (inherited from @hub/carry-out-a-systems-operations):** Choosing which operation a request needs, deciding whether a person should be asked first, and wording the reply.

**Inherited:** application question, approach, description, effects, inputs, knowledge, measures of success, milestones, out of scope, outputs, parameters, purpose, usage notes from @hub/carry-out-a-systems-operations

- **Uses:** `@esoi/evolve-python-code`
- **Used by:** [Declare what Quest holds and can do](../../../README.md)
- **Entry call:** `offered`
- **Selected implementation:** **[Quest's Operations with Receipts](SPECS.md#carry-out-a-systems-operationsquest_operations):** Everything the chat can read, change or hand on in one list: the runner's tools and the reads and hand-offs made outside them. A call that names a quest in words is settled in one place, a read says who wrote what and whether all in the conversation may see it, and each change is answered in a sentence that names what is now so.
- **Metric:** **[Measure implementations on real cases](SPECS.md#metric-for-carry-out-a-systems-operations):** The pass rate, passed cases out of cases run, of Quest's operations on written calls with no model and no server: each receipt has the right state, names what is now so or the true reason, and no private record is marked open to a shared chat.
  - **Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]
  - **Measured by:**
    - **[measurement-harness](../../../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[scripted-check](../../../self/measuring_methods/SPECS.md#scripted-check)**
- Implemented by: [`quest_ai_runner/body/hands/system_operations/quest_operations.py`](quest_operations.py)

### Top implementations of Carry out a system's operations

| Implementation | Result | In use |
|---|---|---|
| Quest's Operations with Receipts (`quest_operations`) | not measured | selected |

*No implementation has a recorded result yet, so the choice is not backed by a measurement.*

**How it is scored:** **[Measure implementations on real cases](SPECS.md#metric-for-carry-out-a-systems-operations)**. The pass rate, passed cases out of cases run, of Quest's operations on written calls with no model and no server: each receipt has the right state, names what is now so or the true reason, and no private record is marked open to a shared chat.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

## Implementations

| Implementation | Handle | Purpose | Code | Selected | Depends on |
|---|---|---|---|---|---|
| **[Quest's Operations with Receipts](SPECS.md#carry-out-a-systems-operationsquest_operations)** | `carry-out-a-systems-operations:quest_operations` | Everything the chat can read, change or hand on in one list: the runner's tools and the reads and hand-offs made outside them. A call that names a quest in words is settled in one place, a read says who wrote what and whether all in the conversation may see it, and each change is answered in a sentence that names what is now so. | [`quest_operations.py`](quest_operations.py) | selected | `@esoi/evolve-python-code` |

## Metrics

- **[Measure implementations on real cases](SPECS.md#metric-for-carry-out-a-systems-operations):** The pass rate, passed cases out of cases run, of Quest's operations on written calls with no model and no server: each receipt has the right state, names what is now so or the true reason, and no private record is marked open to a shared chat.

## Where to go next

- Up: [quest_ai_runner](../../../README.md)
- Intent: [Quest Body](../../README.md)
- Repository: [top README](../../../../README.md)
- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)

*Generated from the CSV files in this folder by `esoi readmes`. Edit the CSV files, not this page.*
