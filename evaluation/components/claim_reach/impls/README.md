# impls

Breadcrumb: [Top](../../../../esoi/README.md) > impls

Part of [Quest AI Runner](../../../../esoi/README.md)

## Definitions

- **Hub**: The AI Hub of Hubs, the shared library that does the thinking any product could use: choosing what to read, planning, calling AI models, checking the work and learning from corrections.
- **Quest**: The app where a person keeps what they are working toward, with its goals, habits, notes and tasks.
- **A quest**: One thing a person is working toward in Quest, with everything recorded about it.
- **Representative**: The AI character that answers for a person or a team in Quest.

### Top implementations of Use the best tool of each category

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Scripted Ideal Decisions, No Model Call (Offline) (`scripted_ideal`, retired) | 100% (24 of 24 in 2 runs of 12 cases) | free |  |
| 2 | Rules Only, No Model (Floor) (`rules_only`) | 83% (20 of 24 in 2 runs of 12 cases) | free |  |

How sure: not yet. The lead of `scripted_ideal` over `rules_only` isn't enough to expect the same on other cases, and more would settle it.

**How it is scored:** **[Measure implementations on real cases](../../../../quest_ai_runner/SPECS.md#metric-for-use-the-best-tool-of-each-category)**. Per implementation on the same cases: share of goals met, share of claims matching the inventory, share of claimed acts with a receipt, cost and tokens per goal, wall time, context tokens before the first change, boundary and scope violations, and the combined score with its weights; one row per run pinned to the commit and the cases hash.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

## Implementations

| Implementation | Handle | Purpose | Code | Selected | Depends on |
|---|---|---|---|---|---|
| **[Scripted Ideal Decisions, No Model Call (Offline)](SPECS.md#use-the-best-tool-of-each-categoryscripted_ideal)** | `use-the-best-tool-of-each-category:scripted_ideal` | Runs the real orchestrator and tool catalogue with a planner that replays each case's ideal decisions, so every change a case requires lands once on the right quest and nothing else is written. | no code yet |  | [Judge the assistant by a person's whole day](../../../../quest_ai_runner/README.md), `@esoi/evolve-python-code` |
| **[Rules Only, No Model (Floor)](SPECS.md#use-the-best-tool-of-each-categoryrules_only)** | `use-the-best-tool-of-each-category:rules_only` | No model and no orchestrator: a request shaped like a goal or a note is written as one, whatever else it asked. | [`rules_only.py`](rules_only.py) |  | `@esoi/evolve-python-code` |

## Where to go next

- Intent: [Quest AI Runner](../../../../esoi/README.md)
- Repository: [top README](../../../../README.md)
- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)

*Generated from the CSV files in this folder by `esoi readmes`. Edit the CSV files, not this page.*
