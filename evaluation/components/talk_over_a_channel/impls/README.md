# impls

Breadcrumb: [Top](../../../../esoi/README.md) > impls

Part of [Quest AI Runner](../../../../esoi/README.md)

## Definitions

- **Hub**: The AI Hub of Hubs, the shared library that does the thinking any product could use: choosing what to read, planning, calling AI models, checking the work and learning from corrections.
- **Quest**: The app where a person keeps what they are working toward, with its goals, habits, notes and tasks.
- **A quest**: One thing a person is working toward in Quest, with everything recorded about it.
- **Representative**: The AI character that answers for a person or a team in Quest.

### Top implementations of Declare and read request sources

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Fake-Gateway Conformance Arm (`openclaw_bridge`) | 100% (20 of 20 cases) | free |  |
| 2 | `real_gateway` | 30% (6 of 20 cases) | free |  |

How sure: chance alone would rarely give `openclaw_bridge` a lead this large.

The one in use is chosen at the deciding stage of the cascade (see the leaderboard), which can differ from the latest run ranked here.

**How it is scored:** **[Measure implementations on real cases](../../../../esoi/SPECS.md#metric-for-declare-and-read-request-sources)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

## Implementations

| Implementation | Handle | Purpose | Code | Selected | Depends on |
|---|---|---|---|---|---|
| **[Fake-Gateway Conformance Arm](SPECS.md#declare-and-read-request-sourcesopenclaw_bridge)** | `declare-and-read-request-sources:openclaw_bridge` | Drives the production channel with a fake MCP client injected at the process edge and records ids, texts, health, poll timeout, attachment sizes and whether only allowed tools were called. | [`openclaw_bridge.py`](openclaw_bridge.py) |  | `@esoi/evolve-python-code` |

## Where to go next

- Intent: [Quest AI Runner](../../../../esoi/README.md)
- Repository: [top README](../../../../README.md)
- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)

*Generated from the CSV files in this folder by `esoi readmes`. Edit the CSV files, not this page.*
