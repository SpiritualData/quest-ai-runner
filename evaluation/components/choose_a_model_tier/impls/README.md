# impls

Breadcrumb: [Top](../../../../esoi/README.md) > impls

Part of [Quest AI Runner](../../../../esoi/README.md)

## Definitions

- **Hub**: The AI Hub of Hubs, the shared library that does the thinking any product could use: choosing what to read, planning, calling AI models, checking the work and learning from corrections.
- **Quest**: The app where a person keeps what they are working toward, with its goals, habits, notes and tasks.
- **A quest**: One thing a person is working toward in Quest, with everything recorded about it.
- **Representative**: The AI character that answers for a person or a team in Quest.

### Top implementations of Choose a model for each tier

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Live Selection Evaluation Arm (`qar_selection`) | 100% (42 of 42 cases) | free |  |

The one in use is chosen at the deciding stage of the cascade (see the leaderboard), which can differ from the latest run ranked here.

**How it is scored:** **[Measure implementations on real cases](../../../../quest_ai_runner/world/model_plumbing/SPECS.md#metric-for-choose-a-model-for-each-tier)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

## Implementations

| Implementation | Handle | Purpose | Code | Selected | Depends on |
|---|---|---|---|---|---|
| **[Live Selection Evaluation Arm](SPECS.md#choose-a-model-for-each-tierqar_selection)** | `choose-a-model-for-each-tier:qar_selection` | Calls the live selection, family, registry, fallback, outage and limit functions with a provider fake that only lists models. It is the measured arm for the rules above. | [`qar_selection.py`](qar_selection.py) |  | `@esoi/evolve-python-code` |

## Where to go next

- Intent: [Quest AI Runner](../../../../esoi/README.md)
- Repository: [top README](../../../../README.md)
- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)

*Generated from the CSV files in this folder by `esoi readmes`. Edit the CSV files, not this page.*
