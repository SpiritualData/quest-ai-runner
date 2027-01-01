# impls

Breadcrumb: [Top](../../../../esoi/README.md) > impls

Part of [Quest AI Runner](../../../../esoi/README.md)

## Definitions

- **Hub**: The AI Hub of Hubs, the shared library that does the thinking any product could use: choosing what to read, planning, calling AI models, checking the work and learning from corrections.
- **Quest**: The app where a person keeps what they are working toward, with its goals, habits, notes and tasks.
- **A quest**: One thing a person is working toward in Quest, with everything recorded about it.
- **Representative**: The AI character that answers for a person or a team in Quest.

### Top implementations of Put each request with its fitting representative

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Persona Resolver Precedence for Queued Tasks (Today) (`persona_resolver_precedence`) | 88% (28 of 32 in 2 runs of 16 cases) | free | selected |
| 2 | `first_registered` | 25% (8 of 32 in 2 runs of 16 cases) | free |  |

How sure: the lead of `persona_resolver_precedence` is large enough to expect it on other cases like these.

**How it is scored:** **[Measure implementations on real cases](../../../../quest_ai_runner/intelligence/higher_mind/objectives/SPECS.md#metric-for-put-each-request-with-its-fitting-representative)**. Per implementation on the same labelled requests: the share matching the label, the share of spawned work keeping its thread's representative, selections by bare mention or of a hidden representative, questions asked, and model calls per choice; one row per run pinned to the commit and the cases hash.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

## Implementations

| Implementation | Handle | Purpose | Code | Selected | Depends on |
|---|---|---|---|---|---|
| **[Creator Keeps the Goal, No Model Call (Floor, Proposed)](SPECS.md#quest-representativescreator_keeps_it)** | `quest-representatives:creator_keeps_it` | Proposed. A new goal stays with its creator unless the person assigns it. | [`creator_keeps_it.py`](creator_keeps_it.py) |  | `@esoi/evolve-python-code` |

## Where to go next

- Intent: [Quest AI Runner](../../../../esoi/README.md)
- Repository: [top README](../../../../README.md)
- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)

*Generated from the CSV files in this folder by `esoi readmes`. Edit the CSV files, not this page.*
