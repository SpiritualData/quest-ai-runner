# planner

Breadcrumb: [Top](../../../../esoi/README.md) > [Intelligence](../../README.md) > [Mind](../README.md) > planner

Part of [Mind](../README.md)

## Definitions

- **Hub** ([defined in Quest AI Runner](../../../../esoi/README.md)): The AI Hub of Hubs, the shared library that does the thinking any product could use: choosing what to read, planning, calling AI models, checking the work and learning from corrections.
- **Quest** ([defined in Quest AI Runner](../../../../esoi/README.md)): The app where a person keeps what they are working toward, with its goals, habits, notes and tasks.
- **A quest** ([defined in Quest AI Runner](../../../../esoi/README.md)): One thing a person is working toward in Quest, with everything recorded about it.
- **Representative** ([defined in Quest AI Runner](../../../../esoi/README.md)): The AI character that answers for a person or a team in Quest.

### Top implementations of Plan a request into pieces

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | `single_prompt` | 96% (52 of 54 cases) | $0.0011 |  |
| 2 | Full Planner Decision (`qar_planner`) | 91% (49 of 54 cases) | $0.0051 |  |
| 3 | `pre_route_then_planner` | 89% (48 of 54 cases) | $0.0015 |  |

How sure: not yet. The lead of `single_prompt` over `pre_route_then_planner`, `qar_planner` isn't enough to expect the same on other cases, and more would settle it.

1 more compared; the full list is in the results log.

**How it is scored:** **[Measure implementations on real cases](../../../consciousness/request_intake/SPECS.md#metric-for-plan-a-request-into-pieces-route-a-message)**. The pass rate, passed cases out of cases run, of each implementation on the same cases, with the recorded cost as the tie-break; each run is one row of the results file pinned to the commit and the cases hash, and the leaderboard compares rows only when the hash matches.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

## Implementations

| Implementation | Handle | Purpose | Code | Selected | Depends on |
|---|---|---|---|---|---|
| **[The Loop Planner Decides the Route](SPECS.md#plan-a-request-into-piecesplanner_route)** | `plan-a-request-into-pieces:planner_route` | The loop makes one planning call over the model and its decision is the route, returned as data; no tool runs and no worker starts. | `quest_ai_runner/intelligence/mind/planner/message_routing.py` |  | [Call a vendor's model](../../../world/model_plumbing/SPECS.md#call-a-vendors-model), `@esoi/evolve-python-code` |

## Where to go next

- Up: [quest_ai_runner](../../../README.md)
- Intent: [Mind](../README.md)
- Repository: [top README](../../../../README.md)
- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)

*Generated from the CSV files in this folder by `esoi readmes`. Edit the CSV files, not this page.*
