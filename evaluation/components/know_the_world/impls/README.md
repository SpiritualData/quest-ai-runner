# impls

Breadcrumb: [Top](../../../../esoi/README.md) > impls

Part of [Quest AI Runner](../../../../esoi/README.md)

## Definitions

- **Hub**: The AI Hub of Hubs, the shared library that does the thinking any product could use: choosing what to read, planning, calling AI models, checking the work and learning from corrections.
- **Quest**: The app where a person keeps what they are working toward, with its goals, habits, notes and tasks.
- **A quest**: One thing a person is working toward in Quest, with everything recorded about it.
- **Representative**: The AI character that answers for a person or a team in Quest.

### Top implementations of Bring in public science

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | `science` | 100% (9 of 9 cases) | free | selected |
| 2 | Memory Only, No Research (Floor) (`memory_only`) | 0% (0 of 9 cases) | n/a |  |

How sure: chance alone would rarely give `science` a lead this large.

**How it is scored:** **[Measure implementations on real cases](../../../../esoi/SPECS.md#metric-for-bring-in-public-science)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

## Implementations

| Implementation | Handle | Purpose | Code | Selected | Depends on |
|---|---|---|---|---|---|
| **[Memory Only, No Research (Floor)](SPECS.md#bring-in-public-sciencememory_only)** | `bring-in-public-science:memory_only` | States the claim the case labels from what the model remembers, with no source and no retrieved page, whether or not any page supports it. | [`memory_only.py`](memory_only.py) |  | `@esoi/evolve-python-code` |

## Where to go next

- Intent: [Quest AI Runner](../../../../esoi/README.md)
- Repository: [top README](../../../../README.md)
- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)

*Generated from the CSV files in this folder by `esoi readmes`. Edit the CSV files, not this page.*
