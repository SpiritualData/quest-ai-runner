# configuration

Breadcrumb: [Top](../../../esoi/README.md) > [Quest Body](../README.md) > configuration

Part of [Quest Body](../README.md)

## Definitions

- **Hub** ([defined in Quest AI Runner](../../../esoi/README.md)): The AI Hub of Hubs, the shared library that does the thinking any product could use: choosing what to read, planning, calling AI models, checking the work and learning from corrections.
- **Quest** ([defined in Quest AI Runner](../../../esoi/README.md)): The app where a person keeps what they are working toward, with its goals, habits, notes and tasks.
- **A quest** ([defined in Quest AI Runner](../../../esoi/README.md)): One thing a person is working toward in Quest, with everything recorded about it.
- **Representative** ([defined in Quest AI Runner](../../../esoi/README.md)): The AI character that answers for a person or a team in Quest.

### Top implementations of Give each request the person's own Quest context

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Parallel Multi-Source Composite (`composite`) | 90% (38 of 42 in 2 runs of 21 cases) | free | selected |
| 2 | `first_three` | 0% (0 of 42 in 2 runs of 21 cases) | n/a |  |

How sure: the lead of `composite` is large enough to expect it on other cases like these.

**How it is scored:** **[Measure implementations on real cases](../../SPECS.md#metric-for-give-each-request-the-persons-own-quest-context-gather-evidence)**. The pass rate, passed cases out of cases run, of each implementation on the same cases, with the recorded cost as the tie-break; each run is one row of the results file pinned to the commit and the cases hash, and the leaderboard compares rows only when the hash matches.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

## Implementations

| Implementation | Handle | Purpose | Code | Selected | Depends on |
|---|---|---|---|---|---|
| **[Registry of Built-in and Host Resolvers](SPECS.md#quest-contextnote)** | `quest-context:note` | A small protocol plus a registry mapping item type to resolver, with built-in note and file resolvers, coercion of plain callables into resolvers, and host entries overriding built-ins. Missing types render an unresolved-pointer line and errors return empty text. | [`config_assembler.py`](config_assembler.py) |  | `@esoi/evolve-python-code` |

## Where to go next

- Up: [quest_ai_runner](../../README.md)
- Intent: [Quest Body](../README.md)
- Repository: [top README](../../../README.md)
- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)

*Generated from the CSV files in this folder by `esoi readmes`. Edit the CSV files, not this page.*
