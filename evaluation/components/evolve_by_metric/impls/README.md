# impls

Breadcrumb: [Top](../../../../esoi/README.md) > impls

Part of [Quest AI Runner](../../../../esoi/README.md)

## Definitions

- **Hub**: The AI Hub of Hubs, the shared library that does the thinking any product could use: choosing what to read, planning, calling AI models, checking the work and learning from corrections.
- **Quest**: The app where a person keeps what they are working toward, with its goals, habits, notes and tasks.
- **A quest**: One thing a person is working toward in Quest, with everything recorded about it.
- **Representative**: The AI character that answers for a person or a team in Quest.

### Top implementations of Verify system integrity

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Evolvable-Structure Library Decides (Live) (`structure_library`) | 76% (13 of 17 cases) | free |  |
| 2 | Keep the Selection as Written (Floor) (`keep_current`) | 59% (10 of 17 cases) | free |  |

How sure: not yet. The lead of `structure_library` over `keep_current` could be chance, and more cases would settle it.

The one in use is chosen at the deciding stage of the cascade (see the leaderboard), which can differ from the latest run ranked here.

**How it is scored:** **[Measure implementations on real cases](../../../../esoi/SPECS.md#metric-for-verify-system-integrity-qme7)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

## Implementations

| Implementation | Handle | Purpose | Code | Selected | Depends on |
|---|---|---|---|---|---|
| **[Evolvable-Structure Library Decides (Live)](SPECS.md#verify-system-integritystructure_library)** | `verify-system-integrity:structure_library` | Lets the esoi library's own leaderboard decide: a rival on the same cases replaces the selected part only on a statistically significant gain, tested paired per case when per-case outcomes exist and by Fisher's exact test on the pass counts otherwise, and the repository's committed selection is read the way production reads it. | [`structure_library.py`](structure_library.py) |  | `@esoi/evolve-python-code` |
| **[Keep the Selection as Written (Floor)](SPECS.md#verify-system-integritykeep_current)** | `verify-system-integrity:keep_current` | Never switches to a rival and never reads the committed selection, so the selection stays whatever someone last wrote, however the metric reads. | [`keep_current.py`](keep_current.py) |  | `@esoi/evolve-python-code` |

## Where to go next

- Intent: [Quest AI Runner](../../../../esoi/README.md)
- Repository: [top README](../../../../README.md)
- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)

*Generated from the CSV files in this folder by `esoi readmes`. Edit the CSV files, not this page.*
