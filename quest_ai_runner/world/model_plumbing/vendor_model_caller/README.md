# vendor_model_caller

Breadcrumb: [Top](../../../../esoi/README.md) > [World](../../README.md) > [Model Plumbing](../README.md) > vendor_model_caller

Part of [Model Plumbing](../README.md)

## Definitions

- **Hub** ([defined in Quest AI Runner](../../../../esoi/README.md)): The AI Hub of Hubs, the shared library that does the thinking any product could use: choosing what to read, planning, calling AI models, checking the work and learning from corrections.
- **Quest** ([defined in Quest AI Runner](../../../../esoi/README.md)): The app where a person keeps what they are working toward, with its goals, habits, notes and tasks.
- **A quest** ([defined in Quest AI Runner](../../../../esoi/README.md)): One thing a person is working toward in Quest, with everything recorded about it.
- **Representative** ([defined in Quest AI Runner](../../../../esoi/README.md)): The AI character that answers for a person or a team in Quest.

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
| **[Prefix-Routing Multi-Provider](SPECS.md#call-a-vendors-modelmulti_provider)** | `call-a-vendors-model:multi_provider` | Wraps a primary provider and a set of vendor providers, routes each call by model-name prefix, steps down a tier when a quota error occurs, and applies shared retry for transient errors. Callers see one provider. | [`providers.py`](providers.py) | selected | [Send model calls through one path](../../SPECS.md#send-model-calls-through-one-path), `@esoi/evolve-python-code` |
| **[Keyless Command-Line Provider](SPECS.md#call-a-vendors-modelclaude_cli)** | `call-a-vendors-model:claude_cli` | Drives the local Claude command-line tool in print mode so planning and answering run on the operator's subscription login. Planning asks for only the decision JSON and parses leniently, and the spawned process has API credentials stripped from its environment. | [`claude_cli_provider.py`](claude_cli_provider.py) |  | `@esoi/evolve-python-code` |

## Where to go next

- Up: [quest_ai_runner](../../../README.md)
- Intent: [Model Plumbing](../README.md)
- Repository: [top README](../../../../README.md)
- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)

*Generated from the CSV files in this folder by `esoi readmes`. Edit the CSV files, not this page.*
