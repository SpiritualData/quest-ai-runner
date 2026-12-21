# representatives

Breadcrumb: [Top](../../../esoi/README.md) > [Quest Consciousness](../README.md) > representatives

Part of [Quest Consciousness](../README.md)

### Top implementations of Declare where requests and decisions go

*No implementation has a recorded result yet, so the choice is not backed by a measurement.*

**How it is scored:** **[Measure implementations on real cases](../../SPECS.md#metric-for-declare-where-requests-and-decisions-go)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### Top implementations of Declare what people answer and correct

*No implementation has a recorded result yet, so the choice is not backed by a measurement.*

**How it is scored:** **[Measure implementations on real cases](../../SPECS.md#metric-for-declare-what-people-answer-and-correct)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### Top implementations of Take in Quest requests

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Offline Lifecycle Harness (`qar_runner`) | 100% (43 of 43 cases) | free | selected |

**How it is scored:** **[Measure implementations on real cases](../../SPECS.md#metric-for-take-in-quest-requests-run-queued-tasks)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### Top implementations of Put each request with its fitting representative

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Persona Resolver Precedence for Queued Tasks (Today) (`persona_resolver_precedence`) | 88% (14 of 16 cases) | free | selected |
| 2 | `first_registered` | 25% (4 of 16 cases) | free |  |

**How it is scored:** **[Measure implementations on real cases](../../intelligence/higher_mind/objectives/SPECS.md#metric-for-put-each-request-with-its-fitting-representative)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

## Implementations

| Implementation | Handle | Purpose | Code | Selected | Depends on |
|---|---|---|---|---|---|
| **[Configured Persona Resolver](SPECS.md#quest-requestspersonas)** | `quest-requests:personas` | Chooses who runs a task from configuration, in order: a structured assignment field matching the registry, an optional model-judged explicit ask, then domain dominance, with optional auto-registration of unknown ids. | [`personas.py`](personas.py) |  | none |
| **[Persona Resolver Precedence for Queued Tasks (Today)](SPECS.md#quest-representativespersona_resolver_precedence)** | `quest-representatives:persona_resolver_precedence` | A structured assignment field first, then a model-judged explicit ask, then domain-card dominance with names excluded, then a structural fallback; a bare mention never selects. | [`personas.py`](personas.py) | selected | [Take in Quest requests](../SPECS.md#quest-requests) |
| **[From Answered Asks](SPECS.md#declare-what-people-answer-and-correctfrom_answered_asks)** | `declare-what-people-answer-and-correct:from_answered_asks` | Each applied answer of the person in the hub's answers store, with the scope and time of the book; the standing names of a quest scope are the answers given with no scope or in that scope. | [`declarations.py`](declarations.py) |  | none |
| **[From Open Asks](SPECS.md#declare-where-requests-and-decisions-gofrom_open_asks)** | `declare-where-requests-and-decisions-go:from_open_asks` | The waiting decisions as given, each marked answerable unless its assignee is an account nobody answers for (or it has none); the surfaces and their representatives as given. | [`declarations.py`](declarations.py) |  | none |

## Where to go next

- Up: [quest_ai_runner](../../README.md)
- Intent: [Quest Consciousness](../README.md)
- Repository: [top README](../../../README.md)
- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)

*Generated from the CSV files in this folder by `esoi readmes`. Edit the CSV files, not this page.*
