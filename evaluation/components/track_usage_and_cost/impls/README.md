# impls

Breadcrumb: [Top](../../../../esoi/README.md) > impls

Part of [Quest AI Runner](../../../../esoi/README.md)

## Definitions

- **Hub**: The AI Hub of Hubs, the shared library that does the thinking any product could use: choosing what to read, planning, calling AI models, checking the work and learning from corrections.
- **Quest**: The app where a person keeps what they are working toward, with its goals, habits, notes and tasks.
- **A quest**: One thing a person is working toward in Quest, with everything recorded about it.
- **Representative**: The AI character that answers for a person or a team in Quest.

### Top implementations of Send model calls through one path

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Registered Prompt Specs with an Enforcement Test (Today) (`spec_registry`) | 100% (15 of 15 cases) | free |  |
| 2 | Registry Plus Per-Call Ablation against the Owner Metric (Proposed) (`spec_registry_ablation`) | 0% (0 of 15 cases) | n/a |  |

The one in use is chosen at the deciding stage of the cascade (see the leaderboard), which can differ from the latest run ranked here.

**How it is scored:** **[Measure implementations on real cases](../../../../quest_ai_runner/self/SPECS.md#metric-for-send-model-calls-through-one-path-justified-model-spend)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

## Implementations

| Implementation | Handle | Purpose | Code | Selected | Depends on |
|---|---|---|---|---|---|
| **[Live Usage Evaluation Arm](SPECS.md#send-model-calls-through-one-pathqar_usage)** | `send-model-calls-through-one-path:qar_usage` | Drives the live price, estimate, tracker and guard code, with a real usage file in a scratch folder and scripted host samples as the only fake. Backed at run time by the arms pricing, usage and resources; this arm measures them and stays selected as the measured one. | [`qar_usage.py`](qar_usage.py) |  | `@esoi/evolve-python-code` |

## Where to go next

- Intent: [Quest AI Runner](../../../../esoi/README.md)
- Repository: [top README](../../../../README.md)
- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)

*Generated from the CSV files in this folder by `esoi readmes`. Edit the CSV files, not this page.*
