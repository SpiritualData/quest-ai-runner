# impls

Breadcrumb: [Top](../../../../esoi/README.md) > impls

Part of [Quest AI Runner](../../../../esoi/README.md)

## Definitions

- **Hub**: The AI Hub of Hubs, the shared library that does the thinking any product could use: choosing what to read, planning, calling AI models, checking the work and learning from corrections.
- **Quest**: The app where a person keeps what they are working toward, with its goals, habits, notes and tasks.
- **A quest**: One thing a person is working toward in Quest, with everything recorded about it.
- **Representative**: The AI character that answers for a person or a team in Quest.

### Top implementations of Change a quest as asked, once

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | `orchestrator_pre_route` | 100% (44 of 44 in 2 runs of 22 cases) | $0.0500 |  |
| 2 | Direct Tool-Call Ablation (`direct_tool_call`) | 95% (42 of 44 in 2 runs of 22 cases) | $0.0027 |  |
| 3 | Planner-Only Orchestration (`qar_orchestrator`, retired) | 91% (20 of 22 cases) | $0.21 |  |

How sure: not yet. The lead of `orchestrator_pre_route` over `direct_tool_call`, `qar_orchestrator` isn't enough to expect the same on other cases, and more would settle it.

**How it is scored:** **[Measure implementations on real cases](../../../../quest_ai_runner/body/SPECS.md#metric-for-change-a-quest-as-asked-once-operate-a-quest)**. The pass rate, passed cases out of cases run, of each implementation on the same cases, with the recorded cost as the tie-break; each run is one row of the results file pinned to the commit and the cases hash, and the leaderboard compares rows only when the hash matches.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

## Implementations

| Implementation | Handle | Purpose | Code | Selected | Depends on |
|---|---|---|---|---|---|
| **[Direct Tool-Call Ablation](SPECS.md#quest-change-executordirect_tool_call)** | `quest-change-executor:direct_tool_call` | One model call is given the quest record and the tool schemas and returns the tool calls as JSON, which the registry then executes. There is no planner and no answer step, so it is the upper bound on what the direct path alone can do for a plain edit. | [`direct_tool_call.py`](direct_tool_call.py) |  | `@esoi/evolve-python-code` |

## Where to go next

- Intent: [Quest AI Runner](../../../../esoi/README.md)
- Repository: [top README](../../../../README.md)
- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)

*Generated from the CSV files in this folder by `esoi readmes`. Edit the CSV files, not this page.*
