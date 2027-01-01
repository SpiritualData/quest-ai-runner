# representatives

Breadcrumb: [Top](../../../esoi/README.md) > [Quest Consciousness](../README.md) > representatives

Part of [Quest Consciousness](../README.md)

## Definitions

- **Hub** ([defined in Quest AI Runner](../../../esoi/README.md)): The AI Hub of Hubs, the shared library that does the thinking any product could use: choosing what to read, planning, calling AI models, checking the work and learning from corrections.
- **Quest** ([defined in Quest AI Runner](../../../esoi/README.md)): The app where a person keeps what they are working toward, with its goals, habits, notes and tasks.
- **A quest** ([defined in Quest AI Runner](../../../esoi/README.md)): One thing a person is working toward in Quest, with everything recorded about it.
- **Representative** ([defined in Quest AI Runner](../../../esoi/README.md)): The AI character that answers for a person or a team in Quest.

### Top implementations of Put each request with its fitting representative

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Persona Resolver Precedence for Queued Tasks (Today) (`persona_resolver_precedence`) | 88% (28 of 32 in 2 runs of 16 cases) | free | selected |
| 2 | `first_registered` | 25% (8 of 32 in 2 runs of 16 cases) | free |  |

How sure: the lead of `persona_resolver_precedence` is large enough to expect it on other cases like these.

**How it is scored:** **[Measure implementations on real cases](../../intelligence/higher_mind/objectives/SPECS.md#metric-for-put-each-request-with-its-fitting-representative)**. Per implementation on the same labelled requests: the share matching the label, the share of spawned work keeping its thread's representative, selections by bare mention or of a hidden representative, questions asked, and model calls per choice; one row per run pinned to the commit and the cases hash.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### Top implementations of Take in Quest requests

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Offline Lifecycle Harness (`qar_runner`) | 98% (46 of 47 cases) | free | selected |

**How it is scored:** **[Measure implementations on real cases](../../SPECS.md#metric-for-take-in-quest-requests-run-queued-tasks)**. The pass rate, passed cases out of cases run, of the live implementation on the rule's cases, recorded as a row of the results file pinned to the commit and the cases hash; a rule holds or does not, so the implementations are never ranked and a deliberately broken baseline must fail the same cases.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

## Implementations

| Implementation | Handle | Purpose | Code | Selected | Depends on |
|---|---|---|---|---|---|
| **[Configured Persona Resolver](SPECS.md#quest-requestspersonas)** | `quest-requests:personas` | Chooses who runs a task from configuration, in order: a structured assignment field matching the registry, an optional model-judged explicit ask, then domain dominance, with optional auto-registration of unknown ids. | [`personas.py`](personas.py) |  | `@esoi/evolve-python-code` |
| **[Persona Resolver Precedence for Queued Tasks (Today)](SPECS.md#quest-representativespersona_resolver_precedence)** | `quest-representatives:persona_resolver_precedence` | A structured assignment field first, then a model-judged explicit ask, then domain-card dominance with names excluded, then a structural fallback; a bare mention never selects. | [`personas.py`](personas.py) | selected | [Take in Quest requests](../SPECS.md#quest-requests), `@esoi/evolve-python-code` |

## Where to go next

- Up: [quest_ai_runner](../../README.md)
- Intent: [Quest Consciousness](../README.md)
- Repository: [top README](../../../README.md)
- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)

*Generated from the CSV files in this folder by `esoi readmes`. Edit the CSV files, not this page.*
