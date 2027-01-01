# impls

Breadcrumb: [Top](../../../../esoi/README.md) > impls

Part of [Quest AI Runner](../../../../esoi/README.md)

## Definitions

- **Hub**: The AI Hub of Hubs, the shared library that does the thinking any product could use: choosing what to read, planning, calling AI models, checking the work and learning from corrections.
- **Quest**: The app where a person keeps what they are working toward, with its goals, habits, notes and tasks.
- **A quest**: One thing a person is working toward in Quest, with everything recorded about it.
- **Representative**: The AI character that answers for a person or a team in Quest.

### Top implementations of Call a vendor's model

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Prefix-Routing Multi-Provider (`multi_provider`) | 100% (112 of 112 in 2 runs of 56 cases) | free | selected |
| 2 | Single Flat Provider Floor (`single_provider`) | 29% (32 of 112 in 2 runs of 56 cases) | free |  |

How sure: the lead of `multi_provider` is large enough to expect it on other cases like these.

**How it is scored:** **[Measure implementations on real cases](../../../../esoi/SPECS.md#metric-for-call-a-vendors-model)**. The pass rate, passed cases out of cases run, of each implementation on the same cases, with the recorded cost as the tie-break; each run is one row of the results file pinned to the commit and the cases hash, and the leaderboard compares rows only when the hash matches.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

## Implementations

| Implementation | Handle | Purpose | Code | Selected | Depends on |
|---|---|---|---|---|---|
| **[Single Flat Provider Floor](SPECS.md#call-a-vendors-modelsingle_provider)** | `call-a-vendors-model:single_provider` | A baseline in which every model name goes to one provider, a quota error is final, transient errors are not retried, the dry run counts input only and every model has the same price. It is the floor the multi-provider stack must beat. | [`single_provider.py`](single_provider.py) |  | `@esoi/evolve-python-code` |

## Where to go next

- Intent: [Quest AI Runner](../../../../esoi/README.md)
- Repository: [top README](../../../../README.md)
- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)

*Generated from the CSV files in this folder by `esoi readmes`. Edit the CSV files, not this page.*
