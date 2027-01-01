# delegated_agent_sessions

Breadcrumb: [Top](../../../../esoi/README.md) > [World](../../README.md) > [Tools](../README.md) > delegated_agent_sessions

Part of [Tools](../README.md)

## Definitions

- **Hub** ([defined in Quest AI Runner](../../../../esoi/README.md)): The AI Hub of Hubs, the shared library that does the thinking any product could use: choosing what to read, planning, calling AI models, checking the work and learning from corrections.
- **Quest** ([defined in Quest AI Runner](../../../../esoi/README.md)): The app where a person keeps what they are working toward, with its goals, habits, notes and tasks.
- **A quest** ([defined in Quest AI Runner](../../../../esoi/README.md)): One thing a person is working toward in Quest, with everything recorded about it.
- **Representative** ([defined in Quest AI Runner](../../../../esoi/README.md)): The AI character that answers for a person or a team in Quest.

### Top implementations of Delegate work to agent sessions

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Agent-Protocol Runner Scenarios (`acp_runner`) | 100% (11 of 11 cases) | free |  |
| 2 | `real_process` | 100% (11 of 11 cases) | free |  |
| 3 | Subprocess Runner Scenarios (`subprocess_runner`) | 100% (11 of 11 cases) | free |  |

How sure: `acp_runner` and `real_process`, `subprocess_runner` are level.

**How it is scored:** **[Measure implementations on real cases](../../../body/SPECS.md#metric-for-delegate-work-to-agent-sessions-run-deep-work)**. The pass rate, passed cases out of cases run, of each implementation on the same cases, with the recorded cost as the tie-break; each run is one row of the results file pinned to the commit and the cases hash, and the leaderboard compares rows only when the hash matches.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

## Implementations

| Implementation | Handle | Purpose | Code | Selected | Depends on |
|---|---|---|---|---|---|
| **[Agent-Protocol Deep Runner](SPECS.md#delegate-work-to-agent-sessionsacp)** | `delegate-work-to-agent-sessions:acp` | An opt-in alternative worker that holds a two-way session with an agent over the Agent Client Protocol, so a message can be injected into the turn that is running through a steering poll or a direct call. It never raises and turns a missing package, old runtime or wedged turn into a clear unmet result. | [`acp_deep_runner.py`](acp_deep_runner.py) |  | `@esoi/evolve-python-code` |
| **[Hub's Own Tool Loop](SPECS.md#delegate-work-to-agent-sessionshub_loop)** | `delegate-work-to-agent-sessions:hub_loop` | Works a goal with the hub's own loop instead of an external coding agent: a pure completion replies with actions (read, edit, run, check, delegate, report) that hub code runs in a sandbox, starting from a folder map with the relevant files already in view. This is the hub's runner with this runner's settings, handed the lane's own operations (raising a decision, adding a note to a goal) as tools that run in process, and giving its commands the same environment as the Claude Code worker; a decision raised through a tool is the run's decision id. | [`hub_loop_runner.py`](hub_loop_runner.py) |  | `@esoi/evolve-python-code` |
| **[Hub's Frame on the Model's Own Tool Loop](SPECS.md#delegate-work-to-agent-sessionsnative_loop)** | `delegate-work-to-agent-sessions:native_loop` | Works a goal in one lean Claude Code session on its own trained tools, prepared by the hub (the files that matter in view, an outline of the folder, what is left out and why, a short plan, discover before asking, this lane's skills folder named) and checked by the hub's code check of written text after it reports; stop, steer and resume are the stream runner's. This is the hub's runner with this runner's settings, named native_loop. | [`native_loop_runner.py`](native_loop_runner.py) |  | `@esoi/evolve-python-code` |
| **[Hub's Framed Session with Sub-Agents of the Task's Quest Solutions](SPECS.md#delegate-work-to-agent-sessionssolution_agents_loop)** | `delegate-work-to-agent-sessions:solution_agents_loop` | Works a goal in one hub-framed Claude Code session on its own tools, like native_loop, and offers it one sub-agent for each solution of the task's own quest specification (read from Quest at run time, per task: purpose, approach, out of scope, next unmet milestone, children, role) and no other agent; every other agent is refused by a hook and the calls are budgeted. The frame carries the lane's skills folder as an index (name, what it is for, path). The brief already carries the lane's retrieved context, so no second recall is passed. A quest with no solutions, or a run whose brief names no quest, gets the hub's fallback solutions. This is the hub's runner with this runner's settings, named solution_agents_loop. | [`solution_agents_loop_runner.py`](solution_agents_loop_runner.py) |  | `@esoi/evolve-python-code` |

## Where to go next

- Up: [quest_ai_runner](../../../README.md)
- Intent: [Tools](../README.md)
- Repository: [top README](../../../../README.md)
- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)

*Generated from the CSV files in this folder by `esoi readmes`. Edit the CSV files, not this page.*
