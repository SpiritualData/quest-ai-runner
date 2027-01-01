# impls

Breadcrumb: [Top](../../../../esoi/README.md) > impls

Part of [Quest AI Runner](../../../../esoi/README.md)

## Definitions

- **Hub**: The AI Hub of Hubs, the shared library that does the thinking any product could use: choosing what to read, planning, calling AI models, checking the work and learning from corrections.
- **Quest**: The app where a person keeps what they are working toward, with its goals, habits, notes and tasks.
- **A quest**: One thing a person is working toward in Quest, with everything recorded about it.
- **Representative**: The AI character that answers for a person or a team in Quest.

### Top implementations of Write in names

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Id and Machine-Header Refusal (`readable_guard`) | 100% (9 of 9 cases) | free | selected |

**How it is scored:** **[Measure implementations on real cases](../../../../quest_ai_runner/world/tools/SPECS.md#metric-for-write-in-names)**. The pass rate, passed cases out of cases run, of the live implementation on the rule's cases, recorded as a row of the results file pinned to the commit and the cases hash; a rule holds or does not, so the implementations are never ranked.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

## Implementations

| Implementation | Handle | Purpose | Code | Selected | Depends on |
|---|---|---|---|---|---|
| **[Id and Machine-Header Refusal](SPECS.md#write-in-namesreadable_guard)** | `write-in-names:readable_guard` | Runs the production check that the outward write tools call on each text a write would send, and reports whether the write is refused and which ids or header labels it named. | [`readable_guard.py`](readable_guard.py) | selected | `@esoi/evolve-python-code` |

## Where to go next

- Intent: [Quest AI Runner](../../../../esoi/README.md)
- Repository: [top README](../../../../README.md)
- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)

*Generated from the CSV files in this folder by `esoi readmes`. Edit the CSV files, not this page.*
