# impls

Breadcrumb: [Top](../../../../esoi/README.md) > impls

Part of [Quest AI Runner](../../../../esoi/README.md)

## Definitions

- **Hub**: The AI Hub of Hubs, the shared library that does the thinking any product could use: choosing what to read, planning, calling AI models, checking the work and learning from corrections.
- **Quest**: The app where a person keeps what they are working toward, with its goals, habits, notes and tasks.
- **A quest**: One thing a person is working toward in Quest, with everything recorded about it.
- **Representative**: The AI character that answers for a person or a team in Quest.

### Top implementations of Delegate work to agent sessions

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Agent-Protocol Runner Scenarios (`acp_runner`) | 100% (11 of 11 cases) | free |  |
| 2 | `real_process` | 100% (11 of 11 cases) | free |  |
| 3 | Subprocess Runner Scenarios (`subprocess_runner`) | 100% (11 of 11 cases) | free |  |

How sure: `acp_runner` and `real_process`, `subprocess_runner` are level.

**How it is scored:** **[Measure implementations on real cases](../../../../quest_ai_runner/body/SPECS.md#metric-for-delegate-work-to-agent-sessions-run-deep-work)**. The pass rate, passed cases out of cases run, of each implementation on the same cases, with the recorded cost as the tie-break; each run is one row of the results file pinned to the commit and the cases hash, and the leaderboard compares rows only when the hash matches.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

## Implementations

| Implementation | Handle | Purpose | Code | Selected | Depends on |
|---|---|---|---|---|---|
| **[Subprocess Runner Scenarios](SPECS.md#delegate-work-to-agent-sessionssubprocess_runner)** | `delegate-work-to-agent-sessions:subprocess_runner` | The selected reference worker driven through the common run entry with the process launch replaced by a scripted peer (exit code, output, stderr, missing binary, crash). Only the process edge is faked, and the way each outcome is reported is compared. | [`subprocess_runner.py`](subprocess_runner.py) |  | `@esoi/evolve-python-code` |
| **[Agent-Protocol Runner Scenarios](SPECS.md#delegate-work-to-agent-sessionsacp_runner)** | `delegate-work-to-agent-sessions:acp_runner` | The opt-in protocol worker driven through the same run entry, with its single connection seam replaced by a scripted session (message chunks, a stop reason, a missing agent, a crash). The same scenarios allow a like-for-like comparison with the subprocess runner. | [`acp_runner.py`](acp_runner.py) |  | `@esoi/evolve-python-code` |

## Where to go next

- Intent: [Quest AI Runner](../../../../esoi/README.md)
- Repository: [top README](../../../../README.md)
- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)

*Generated from the CSV files in this folder by `esoi readmes`. Edit the CSV files, not this page.*
