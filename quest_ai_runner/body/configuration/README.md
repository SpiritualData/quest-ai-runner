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
| 1 | Parallel Multi-Source Composite (`composite`) | 90% (19 of 21 cases) | free | selected |
| 2 | `first_three` | 0% (0 of 21 cases) | n/a |  |

How sure: chance alone would rarely give `composite` a lead this large.

**How it is scored:** **[Measure implementations on real cases](../../SPECS.md#metric-for-give-each-request-the-persons-own-quest-context-gather-evidence)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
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
