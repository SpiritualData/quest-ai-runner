# Tools

**Vision statement:** The AI acts only through tools the person's authority allows.

Breadcrumb: [Top](../../../esoi/README.md) > [World](../README.md) > Tools

This sub-intent is an implementation of the solution `the-tools` of its parent intent [`world`](../README.md). Opportunities: Tools differ in what they can change and how it can be undone, so each category the person allows is reached through its own measured solution and the person's authority bounds it all.

## How the solutions fit together

Tools lets the assistant act only through what the person's authority allows. Delegated Agent Sessions runs a goal in a headless agent within a turn and cost bound. Detect A Stalled Run reads a run's live activity to tell a stuck run from a slow one. File Editing changes files inside one folder and keeps each change reversible. Quest Change Executor changes a quest exactly as the person asked. Write Through MCP writes to an outside tool server only when an allowlist permits it.

## One level below

This intent is implemented by the sub-intents and solutions below it; each shows whether it goes deeper.

- Delegated Agent Sessions (solution with no page of its own, its implementations are in this intent's specifications)
- File Editing (solution with no page of its own, its implementations are in this intent's specifications)
- Quest Change Executor (solution with no page of its own, its implementations are in this intent's specifications): Change a quest exactly as the person asked, once.
- Detect A Stalled Run (solution with no page of its own, its implementations are in this intent's specifications): Tells a stuck run from a slow one by reading its live activity, so stuck work stops and slow work finishes.
- Write In Names (solution with no page of its own, its implementations are in this intent's specifications): Keep machine keys out of every email, task, note, goal and ask a person reads.
- [Write Through MCP](connected_system_operations/README.md) (solution with implementations): Carry out one named change on an external tool server, and only when an explicit allowlist permits that operation.

## Solutions at a glance

| Solution | Handle | Entry call | Selected implementation | Metric |
|---|---|---|---|---|
| Delegated Agent Sessions | `delegated-agent-sessions` | `quest_ai_runner.run("delegated-agent-sessions", ...)` | Subprocess goal runner (`subprocess`) | Outcome reporting correctness across deep runners, Goal loop outcomes against the done-standard, Deep worker launch settings ranked by cost per goal met |
| File Editing | `file-editing` | `quest_ai_runner.run("file-editing", 'NOTES.md')` | Contained backed-up writer (`files`) | Write boundary and reversibility over the scratch-tree cases |
| Quest Change Executor: Plan the operation from the request, perform only the named operation through the writer, and read the final state back, including an experiment's trial period: a running experiment's held-fixed choices are not reopened before its reevaluation date (the tool refuses and the thought is set aside for the reevaluation), and a due reevaluation is asked for, never recorded unasked. | `quest-change-executor` | `quest_ai_runner.run("quest-change-executor", 'Add a goal to ship the launch note by Friday')` | Planner-only orchestration (`qar_orchestrator`) | Final quest state against the request over the quest operation cases |
| Detect A Stalled Run: Reads a run's live activity log and decides whether it should keep running or stop. | `detect-a-stalled-run` | `quest_ai_runner.run("detect-a-stalled-run", ...)` | Live model reviewer arm (`live_reviewer`) | Stop-or-continue verdict accuracy with false stops counted apart |
| Write In Names: The brief of every autopilot run states the rule (names, never ids). At the send boundary the tools that write for people (the quest mailer, the email draft filer, quest notes, tasks, asks and goals) check each text for record ids and machine header labels and, when one is found, refuse with the offending strings named so the writer replaces each with the record's own name. Ids inside a URL are links and pass. The text is never rewritten, since only the writer can name a record. | `write-in-names` | no entry declared | Id and machine-header refusal (`readable_guard`) | Machine text refused over the outward-text cases |
| Write Through MCP: Permit a write to an external tool server only when it is on the write allowlist, and run it once with the exact arguments given. | `write-through-mcp` | `quest_ai_runner.run("write-through-mcp", ...)` | MCP operation writer (`mcp`) | Allowlist enforcement and exactly-once execution |

### Top implementations of Delegated Agent Sessions

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Agent-protocol runner scenarios (`acp_runner`) | 100% (11 of 11 cases) | free |  |
| 2 | `real_process` | 100% (11 of 11 cases) | free |  |
| 3 | Subprocess runner scenarios (`subprocess_runner`) | 100% (11 of 11 cases) | free |  |

The one in use is chosen at the deciding stage of the cascade (see the leaderboard), which can differ from the latest run ranked here.

**How it is scored:** Outcome reporting correctness across deep runners. Per runner, the same scenarios through the subprocess runner and the ACP runner with the outside peer faked at its process edge: how each outcome is reported back (met, silent no-op, paused with a decision id, partial or crashed, missing binary), and no scenario raises (deep_runner).
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### Top implementations of File Editing

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Scratch-tree boundary check (`bounded_writer`) | 100% (20 of 20 cases) | free |  |

The one in use is chosen at the deciding stage of the cascade (see the leaderboard), which can differ from the latest run ranked here.

**How it is scored:** Write boundary and reversibility over the scratch-tree cases. offline cases on a scratch tree: ordinary create and overwrite, traversal, absolute and sibling-prefix paths, symlink escape, protected names, size and create limits, reversible overwrite (outside untouched, backup kept) The binary-extension and secret-name lists are fixed in code, and no case covers concurrent writers.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### Top implementations of Quest Change Executor

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | `orchestrator_pre_route` | 100% (22 of 22 cases) | $0.0500 |  |
| 2 | Direct tool-call ablation (`direct_tool_call`) | 95% (21 of 22 cases) | $0.0027 |  |
| 3 | Planner-only orchestration (`qar_orchestrator`) | 86% (19 of 22 cases) | $0.0679 | selected |

The one in use is chosen at the deciding stage of the cascade (see the leaderboard), which can differ from the latest run ranked here.

**How it is scored:** Final quest state against the request over the quest operation cases. In-memory quest state after the run over the quest_ops cases, a share held out: the right tool with the right arguments, every step of a multi-step request, no write on an ambiguous or sharing message, a delete that was not confirmed leaves the experiment in place, no unrequested write Read in this direction: maximise how exactly the final quest state matches the request; minimise unrequested writes, duplicate records, steps left undone in a multi-step request, and tokens and planner turns spent per change.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### Top implementations of Detect A Stalled Run

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Keyword and threshold rule floor (`rule_floor`) | 100% (3 of 3 cases) | free |  |
| 2 | Live model reviewer arm (`live_reviewer`) | 100% (3 of 3 cases) | 1.0 calls | selected |

The one in use is chosen at the deciding stage of the cascade (see the leaderboard), which can differ from the latest run ranked here.

**How it is scored:** Stop-or-continue verdict accuracy with false stops counted apart. The verdict (stop or keep running) against hand-labelled live session logs, with false stops counted apart from missed stops: the production reviewer prompt and parser through one-shot claude -p at the review model, against a keyword-and-threshold rule floor Read in this direction: minimise false stops (killing a run that was making slow progress) with greater weight than missed stops; maximise stopping of runs that are idle without cause, blocked on a person, at a usage limit or repeating the same action.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### Top implementations of Write In Names

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Id and machine-header refusal (`readable_guard`) | 100% (9 of 9 cases) | free | selected |

**How it is scored:** Machine text refused over the outward-text cases. offline cases of texts one outward write would send: the 2026-11-16 subject (a header label and an id), a header on its own line, ids in a body, one id repeated, a persona id, and readable texts including links that carry ids.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

## Solutions from a library

- [Delegated Agent Sessions](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/world/tools/README.md) (`delegated-agent-sessions`): Hands open-ended work to an agent that runs in its own session and reports back. Adopted from the library `hub`.
- [File Editing](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/world/tools/README.md) (`file-editing`): Changes a file by instruction and reports what changed. Adopted from the library `hub`.
- [Connected System Operations](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/world/tools/README.md) (`quest-change-executor`): Calls an operation of a connected system, such as a write through an MCP server. Specializes the library `hub`.
- [Delegated Agent Sessions](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/world/tools/README.md) (`detect-a-stalled-run`): Hands open-ended work to an agent that runs in its own session and reports back. Specializes the library `hub`.
- [Connected System Operations](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/world/tools/README.md) (`write-through-mcp`): Calls an operation of a connected system, such as a write through an MCP server. Specializes the library `hub`.

## Problems and ideals

**Problems**

- Unrequested Or Partial Changes (`prob-unrequested-or-partial-changes`): A request to change a quest leads to changes that were not asked for, to only part of what was asked, or to the same change made twice.
- Unreadable Outward Text (`prob-unreadable-outward-text`): What an AI writes for people carries machine keys: a record id or a machine-read header line copied from its own instructions into an email subject, a task, a note or an ask.

**Ideals**

- Exact Change (`ideal-exact-change`): The final state matches the request: everything asked, nothing else, once.
- Names, Not Keys (`ideal-names-not-keys`): Everything the AI writes for a person reads in that person's words: proper names of people, goals, quests, solutions and metrics, and links that open.

## Metrics and their leaders

- Machine text refused over the outward-text cases (`metric-write-in-names`): offline cases of texts one outward write would send: the 2026-11-16 subject (a header label and an id), a header on its own line, ids in a body, one id repeated, a persona id, and readable texts including links that carry ids. The id shapes and header labels are fixed in code, and no case checks that a name written in place of an id is the right one.: leader `readable_guard`, 9 of 9 cases

## Where to go next

- Parent intent: [World](../README.md)
- Repository: [top README](../../../README.md)
- Specifications beside the code: [quest_ai_runner/world/tools/connected_system_operations](connected_system_operations/README.md), [quest_ai_runner/world/tools/delegated_agent_sessions](delegated_agent_sessions/README.md), [quest_ai_runner/world/tools/file_editing](file_editing/README.md), [quest_ai_runner/world/tools/web_search](web_search/README.md)
- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)
- Specifications: [intent.csv](intent.csv), [problems.csv](problems.csv), [ideals.csv](ideals.csv), [solutions.csv](solutions.csv), [implementations.csv](implementations.csv), [metrics.csv](metrics.csv)
- This intent's solutions, problems and ideals are kept in the folders beside the code listed above; `esoi specs where ID` names the file of any specification

---

## The full specifications

### Problems

- Unrequested Or Partial Changes (`prob-unrequested-or-partial-changes`): A request to change a quest leads to changes that were not asked for, to only part of what was asked, or to the same change made twice.
- Unreadable Outward Text (`prob-unreadable-outward-text`): What an AI writes for people carries machine keys: a record id or a machine-read header line copied from its own instructions into an email subject, a task, a note or an ask.

### Ideals

- Exact Change (`ideal-exact-change`): The final state matches the request: everything asked, nothing else, once.
- Names, Not Keys (`ideal-names-not-keys`): Everything the AI writes for a person reads in that person's words: proper names of people, goals, quests, solutions and metrics, and links that open.

### Solutions

| Solution | Handle | Selected | Metric |
|---|---|---|---|
| Delegated Agent Sessions | `delegated-agent-sessions` | Subprocess goal runner (`subprocess`) | Outcome reporting correctness across deep runners, Goal loop outcomes against the done-standard, Deep worker launch settings ranked by cost per goal met |
| File Editing | `file-editing` | Contained backed-up writer (`files`) | Write boundary and reversibility over the scratch-tree cases |
| Quest Change Executor: Plan the operation from the request, perform only the named operation through the writer, and read the final state back, including an experiment's trial period: a running experiment's held-fixed choices are not reopened before its reevaluation date (the tool refuses and the thought is set aside for the reevaluation), and a due reevaluation is asked for, never recorded unasked. | `quest-change-executor` | Planner-only orchestration (`qar_orchestrator`) | Final quest state against the request over the quest operation cases |
| Detect A Stalled Run: Reads a run's live activity log and decides whether it should keep running or stop. | `detect-a-stalled-run` | Live model reviewer arm (`live_reviewer`) | Stop-or-continue verdict accuracy with false stops counted apart |
| Write In Names: The brief of every autopilot run states the rule (names, never ids). At the send boundary the tools that write for people (the quest mailer, the email draft filer, quest notes, tasks, asks and goals) check each text for record ids and machine header labels and, when one is found, refuse with the offending strings named so the writer replaces each with the record's own name. Ids inside a URL are links and pass. The text is never rewritten, since only the writer can name a record. | `write-in-names` | Id and machine-header refusal (`readable_guard`) | Machine text refused over the outward-text cases |
| Write Through MCP: Permit a write to an external tool server only when it is on the write allowlist, and run it once with the exact arguments given. | `write-through-mcp` | MCP operation writer (`mcp`) | Allowlist enforcement and exactly-once execution |

### Implementations

| Implementation | Handle | Where | Sub-intent |
|---|---|---|---|
| One-call fast file editor | `delegated-agent-sessions:fast_edit` | [quest_ai_runner/body/configuration/config_resolvers.py](../../body/configuration/config_resolvers.py) |  |
| One-call MCP operation runner | `delegated-agent-sessions:mcp_write` | [quest_ai_runner/body/configuration/config_resolvers.py](../../body/configuration/config_resolvers.py) |  |
| Lean guarded launch of the deep worker | `delegated-agent-sessions:lean_guarded` | [quest_ai_runner/body/configuration/deep_launch.py](../../body/configuration/deep_launch.py) |  |
| Subprocess goal runner | `delegated-agent-sessions:subprocess` | [quest_ai_runner/intelligence/mind/delegation/goal_runner.py](../../intelligence/mind/delegation/goal_runner.py) |  |
| Planner-only orchestration | `quest-change-executor:qar_orchestrator` | [quest_ai_runner/body/area_body.py](../../body/area_body.py) |  |
| Production liveness review in the goal runner | `detect-a-stalled-run:goal_runner` | [quest_ai_runner/intelligence/mind/delegation/goal_runner.py](../../intelligence/mind/delegation/goal_runner.py) |  |
| Live model reviewer arm | `detect-a-stalled-run:live_reviewer` | [quest_ai_runner/intelligence/critical_thinking/area.py](../../intelligence/critical_thinking/area.py) |  |
| Keyword and threshold rule floor | `detect-a-stalled-run:rule_floor` | [evaluation/components/deep_review/impls/rule_floor.py](../../../evaluation/components/deep_review/impls/rule_floor.py) |  |
| MCP operation writer | `write-through-mcp:mcp` | [quest_ai_runner/world/tools/connected_system_operations/mcp_write_adapter.py](connected_system_operations/mcp_write_adapter.py) |  |
| Agent-protocol deep runner | `delegated-agent-sessions:acp` | [quest_ai_runner/world/tools/delegated_agent_sessions/acp_deep_runner.py](delegated_agent_sessions/acp_deep_runner.py) |  |
| Persistent stream-json runner | `delegated-agent-sessions:stream_json` | [quest_ai_runner/world/tools/delegated_agent_sessions/goal_runner_stream.py](delegated_agent_sessions/goal_runner_stream.py) |  |
| Hub's own tool loop | `delegated-agent-sessions:hub_loop` | [quest_ai_runner/world/tools/delegated_agent_sessions/hub_loop_runner.py](delegated_agent_sessions/hub_loop_runner.py) |  |
| Hub's frame on the model's own tool loop | `delegated-agent-sessions:native_loop` | [quest_ai_runner/world/tools/delegated_agent_sessions/native_loop_runner.py](delegated_agent_sessions/native_loop_runner.py) |  |
| Hub's framed session with sub-agents of the task's quest solutions | `delegated-agent-sessions:solution_agents_loop` | [quest_ai_runner/world/tools/delegated_agent_sessions/solution_agents_loop_runner.py](delegated_agent_sessions/solution_agents_loop_runner.py) |  |
| Contained backed-up writer | `file-editing:files` | [quest_ai_runner/world/tools/file_editing/files_writer.py](file_editing/files_writer.py) |  |
| Claude Code login search | `web-search:claude_login` | [quest_ai_runner/world/tools/web_search/web_search_backends.py](web_search/web_search_backends.py) |  |

### Metrics

- Machine text refused over the outward-text cases (`metric-write-in-names`): offline cases of texts one outward write would send: the 2026-11-16 subject (a header label and an id), a header on its own line, ids in a body, one id repeated, a persona id, and readable texts including links that carry ids. The id shapes and header labels are fixed in code, and no case checks that a name written in place of an id is the right one.; `esoi run write_in_names --impl readable_guard`


*Generated from the CSV files beside this page by `esoi readmes`. Edit the CSV files, not this page.*
