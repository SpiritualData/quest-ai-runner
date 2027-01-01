# ask_declarations

Breadcrumb: [Top](../../../esoi/README.md) > [Quest Consciousness](../README.md) > ask_declarations

Part of [Quest Consciousness](../README.md)

## Definitions

- **Hub** ([defined in Quest AI Runner](../../../esoi/README.md)): The AI Hub of Hubs, the shared library that does the thinking any product could use: choosing what to read, planning, calling AI models, checking the work and learning from corrections.
- **Quest** ([defined in Quest AI Runner](../../../esoi/README.md)): The app where a person keeps what they are working toward, with its goals, habits, notes and tasks.
- **A quest** ([defined in Quest AI Runner](../../../esoi/README.md)): One thing a person is working toward in Quest, with everything recorded about it.
- **Representative** ([defined in Quest AI Runner](../../../esoi/README.md)): The AI character that answers for a person or a team in Quest.

### Top implementations of Declare where requests and decisions go

| Implementation | Result | In use |
|---|---|---|
| From Open Asks (`from_open_asks`) | not measured | selected |
| Request and Decision Routing (`request-and-decision-routing`) | not measured |  |

*No implementation has a recorded result yet, so the choice is not backed by a measurement.*

**How it is scored:** **[Measure implementations on real cases](../../SPECS.md#metric-for-declare-where-requests-and-decisions-go)**. The share of paired requests, one per surface, whose answers agree, and the share of decisions that reach their owner and close, with the age of the oldest open one.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### Top implementations of Declare what people answer and correct

| Implementation | Result | In use |
|---|---|---|
| From Answered Asks (`from_answered_asks`) | not measured | selected |
| Answer and Correction Ledger (`answer-and-correction-ledger`) | not measured |  |

*No implementation has a recorded result yet, so the choice is not backed by a measurement.*

**How it is scored:** **[Measure implementations on real cases](../../SPECS.md#metric-for-declare-what-people-answer-and-correct)**. The share of answers a person is asked for again, falling toward none, and how many corrections reach the hub.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

## Implementations

| Implementation | Handle | Purpose | Code | Selected | Depends on |
|---|---|---|---|---|---|
| **[From Answered Asks](SPECS.md#declare-what-people-answer-and-correctfrom_answered_asks)** | `declare-what-people-answer-and-correct:from_answered_asks` | Each applied answer of the person in the hub's answers store, with the scope and time of the book; the standing names of a quest scope are the answers given with no scope or in that scope. | [`declarations.py`](declarations.py) | selected | `@esoi/evolve-python-code` |
| **[From Open Asks](SPECS.md#declare-where-requests-and-decisions-gofrom_open_asks)** | `declare-where-requests-and-decisions-go:from_open_asks` | The waiting decisions as given, each marked answerable unless its assignee is an account nobody answers for (or it has none); the surfaces and their representatives as given. | [`declarations.py`](declarations.py) | selected | `@esoi/evolve-python-code` |

## Where to go next

- Up: [quest_ai_runner](../../README.md)
- Intent: [Quest Consciousness](../README.md)
- Repository: [top README](../../../README.md)
- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)

*Generated from the CSV files in this folder by `esoi readmes`. Edit the CSV files, not this page.*
