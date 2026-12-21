# Tools

**Vision statement:** The AI acts only through tools the person's authority allows.

Breadcrumb: [Top](../../../esoi/README.md) > [World](../README.md) > Tools

This sub-intent is an implementation of the solution `use-the-best-tool-of-each-category` of its parent intent [`world`](../README.md).

Opportunities: Tools differ in what they can change and how it can be undone, so each category the person allows is reached through its own measured solution and the person's authority bounds it all.

## How the solutions fit together

Tools lets the assistant act only through what the person's authority allows. Delegated Agent Sessions runs a goal in a headless agent within a turn and cost bound. Detect A Stalled Run reads a run's live activity to tell a stuck run from a slow one. File Editing changes files inside one folder and keeps each change reversible. Quest Change Executor changes a quest exactly as the person asked. Write Through MCP writes to an outside tool server only when an allowlist permits it.

## Code view

Each solution as a function call: inputs by position, parameters by name, outputs on the left.

```python
write_verdict, machine_strings_found = write_in_names(write_texts, hidden_machine_strings=hidden_machine_strings)
change_and_state = quest_change_executor(change_request, allowed_operations=allowed_operations)
write_result, writable_operations = write_through_mcp(operation, discovery_call, server=server, write_allowlist=write_allowlist, timeout=timeout)
```

## Problems and ideals

**Problems**

- **[Unreadable Outward Text](SPECS.md#prob-unreadable-outward-text):** What an AI writes for people carries machine keys: a record id or a machine-read header line copied from its own instructions into an email subject, a task, a note or an ask.
- **[Unrequested Or Partial Changes](SPECS.md#prob-unrequested-or-partial-changes):** A request to change a quest leads to changes that were not asked for, to only part of what was asked, or to the same change made twice.

**Ideals**

- **[Exact Change](SPECS.md#ideal-exact-change):** The final state matches the request: everything asked, nothing else, once.
- **[Names, Not Keys](SPECS.md#ideal-names-not-keys):** Everything the AI writes for a person reads in that person's words: proper names of people, goals, quests, solutions and metrics, and links that open.

## Solutions

### [Write in names](SPECS.md#write-in-names) (`write-in-names`)

**Purpose:** Keep machine keys out of every email, task, note, goal and ask a person reads.

**Approach:** The brief of every autopilot run states the rule (names, never ids). At the send boundary the tools that write for people (the quest mailer, the email draft filer, quest notes, tasks, asks and goals) check each text for record ids and machine header labels and, when one is found, refuse with the offending strings named so the writer replaces each with the record's own name. Ids inside a URL are links and pass. The text is never rewritten, since only the writer can name a record.

**Application question:** What text is about to go to a person, and what codes or labels must never appear in it?

**Out of scope:** Whether the wording is good (Response Quality); which records a message should mention; links that do not open.

- **Problems:**
  - **[Unreadable Outward Text](SPECS.md#prob-unreadable-outward-text):** What an AI writes for people carries machine keys: a record id or a machine-read header line copied from its own instructions into an email subject, a task, a note or an ask.
- **Ideals:**
  - **[Names, Not Keys](SPECS.md#ideal-names-not-keys):** Everything the AI writes for a person reads in that person's words: proper names of people, goals, quests, solutions and metrics, and links that open.
- **Used by:** [Use the best tool of each category](../SPECS.md#use-the-best-tool-of-each-category)
- **Entry call:** No entry declared
- **Selected implementation:** **[Id and Machine-Header Refusal](../../../evaluation/components/write_in_names/impls/SPECS.md#write-in-namesreadable_guard):** Runs the production check that the outward write tools call on each text a write would send, and reports whether the write is refused and which ids or header labels it named.
- **Metric:** **[Measure implementations on real cases](SPECS.md#metric-for-write-in-names):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]
  - **Measured by:**
    - **[measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)**

#### Top implementations of Write in names

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Id and Machine-Header Refusal (`readable_guard`) | 100% (9 of 9 cases) | free | selected |

**How it is scored:** **[Measure implementations on real cases](SPECS.md#metric-for-write-in-names)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### [Change a quest as asked, once](SPECS.md#quest-change-executor) (`quest-change-executor`)

**Purpose:** Change a quest exactly as the person asked, once.

**Approach:** Plan the operation from the request, perform only the named operation through the writer, and read the final state back, including an experiment's trial period: a running experiment's held-fixed choices are not reopened before its reevaluation date (the tool refuses and the thought is set aside for the reevaluation), and a due reevaluation is asked for, never recorded unasked.

**Application question:** What change do you want to your quest, and what kinds of change may your assistant make?

**Out of scope:** Whether a change needs the person's decision (Quest Decision Requests); which data to read (Quest Context).

- **Problems:**
  - **[Unrequested Or Partial Changes](SPECS.md#prob-unrequested-or-partial-changes):** A request to change a quest leads to changes that were not asked for, to only part of what was asked, or to the same change made twice.
  - **[Habit Weekdays Ignored By The Frequency Word](../../body/SPECS.md#prob-habit-weekdays-ignored):** An AI that sent frequency daily with weekdays set a schedule Quest ignored: the habit showed every day, so what the AI set was not what the person saw.
- **Ideals:**
  - **[Exact Change](SPECS.md#ideal-exact-change):** The final state matches the request: everything asked, nothing else, once.
- **Uses:** [Call a vendor's model](../../../esoi/transitional-hub-parts/SPECS.md#call-a-vendors-model), [Declare what Quest holds and can do](../../README.md)
- **Used by:** [State an account as it is now](../../../esoi/quest-holdings-declaration/SPECS.md#quest-account-truth), [Think critically about a request](../../intelligence/SPECS.md#think-critically-about-a-request), [Use the best tool of each category](../SPECS.md#use-the-best-tool-of-each-category)
- **Entry call:** `quest_ai_runner.run("quest-change-executor", 'Add a goal to ship the launch note by Friday')`
- **Selected implementation:** **[Planner-Only Orchestration](SPECS.md#quest-change-executorqar_orchestrator):** The whole brain handles the turn: the planner decides, the tool runs through the registry and a reply is composed, with the deep runner disabled so deep requests come back unexecuted. A fresh orchestrator and scratch corpus are built per case so no case sees another's turns.
- **Metric:** **[Measure implementations on real cases](../../body/SPECS.md#metric-for-change-a-quest-as-asked-once):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.5), (build-a-world-for-a-request-to-act-on, 0.5)]
  - **Measured by:**
    - **[measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[build-a-world-for-a-request-to-act-on](../../../esoi/transitional-hub-parts/SPECS.md#build-a-world-for-a-request-to-act-on)**

#### Top implementations of Change a quest as asked, once

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | `orchestrator_pre_route` | 100% (22 of 22 cases) | $0.0500 |  |
| 2 | Direct Tool-Call Ablation (`direct_tool_call`) | 95% (21 of 22 cases) | $0.0027 |  |
| 3 | Planner-Only Orchestration (`qar_orchestrator`) | 86% (19 of 22 cases) | $0.0679 | selected |

The one in use is chosen at the deciding stage of the cascade (see the leaderboard), which can differ from the latest run ranked here.

**How it is scored:** **[Measure implementations on real cases](../../body/SPECS.md#metric-for-change-a-quest-as-asked-once)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### [Write through MCP](SPECS.md#write-through-mcp) (`write-through-mcp`)

**Purpose:** Carry out one named change on an external tool server, and only when an explicit allowlist permits that operation.

**Approach:** Permit a write to an external tool server only when it is on the write allowlist, and run it once with the exact arguments given.

**Application question:** What change do you want made on your connected tool, and what changes may it make at all?

**Out of scope:** Reads from a tool server (quest-context does that), any operation that is not on the write allowlist, and deciding which quest change a request asks for (quest-change-executor does that).

- **Problems:**
  - **[Unrequested Or Partial Changes](SPECS.md#prob-unrequested-or-partial-changes):** A request to change a quest leads to changes that were not asked for, to only part of what was asked, or to the same change made twice.
- **Ideals:**
  - **[Exact Change](SPECS.md#ideal-exact-change):** The final state matches the request: everything asked, nothing else, once.
- **Used by:** [Use the best tool of each category](../SPECS.md#use-the-best-tool-of-each-category)
- **Entry call:** `quest_ai_runner.run("write-through-mcp", ...)`
- **Selected implementation:** **[MCP Operation Writer](connected_system_operations/SPECS.md#write-through-mcpmcp):** Lists the allow-listed subset of a server's tools as writable operations and executes one by name through the client, refusing anything off the allowlist before the network, with alias namespacing and an audit detail on every result.
- **Metric:** **[Measure implementations on real cases](../../body/SPECS.md#metric-for-write-through-mcp):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]
  - **Measured by:**
    - **[measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)**

#### Top implementations of Write through MCP

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | `allowlist_writer` | 100% (15 of 15 cases) | free |  |
| 2 | `real_stdio_server` | 47% (7 of 15 cases) | free |  |

The one in use is chosen at the deciding stage of the cascade (see the leaderboard), which can differ from the latest run ranked here.

**How it is scored:** **[Measure implementations on real cases](../../body/SPECS.md#metric-for-write-through-mcp)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

## One level below

This intent is implemented by the sub-intents and solutions below it; each shows whether it goes deeper. A link to SPECS.md goes to a solution with no page of its own: its full specification, with its implementations, is there.

- **[Write in names](SPECS.md#write-in-names)**: Keep machine keys out of every email, task, note, goal and ask a person reads.
- **[Change a quest as asked, once](SPECS.md#quest-change-executor)**: Change a quest exactly as the person asked, once.
- **[Write through MCP](SPECS.md#write-through-mcp)**: Carry out one named change on an external tool server, and only when an explicit allowlist permits that operation.

## Solutions from a library

- [Operate connected systems](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/world/tools/README.md) (`quest-change-executor`): Calls an operation of a connected system, such as a write through an MCP server. Specializes the library `hub`.
- [Operate connected systems](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/world/tools/README.md) (`write-through-mcp`): Calls an operation of a connected system, such as a write through an MCP server. Specializes the library `hub`.

## Specification files

- Specifications beside the code: [quest_ai_runner/world/tools/connected_system_operations](connected_system_operations/README.md), [quest_ai_runner/world/tools/delegated_agent_sessions](delegated_agent_sessions/README.md), [quest_ai_runner/world/tools/file_editing](file_editing/README.md), [quest_ai_runner/world/tools/web_search](web_search/README.md)
- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)
- Specifications: [intent.csv](intent.csv), [problems.csv](problems.csv), [ideals.csv](ideals.csv), [solutions.csv](solutions.csv), [implementations.csv](implementations.csv), [metrics.csv](metrics.csv)
- This intent's solutions, problems and ideals are kept in the folders beside the code listed above; `esoi specs where ID` names the file of any specification

*Generated from the CSV files beside this page by `esoi readmes`. Edit the CSV files, not this page.*
