# Quest Body

**Vision statement:** Quest is the AI's body.

Breadcrumb: [Top](../../esoi/README.md) > Quest Body

This sub-intent is an implementation of the solution `quest-body` of its parent intent [`quest-ai-runner`](../../esoi/README.md). Opportunities: A person's Quest data and the tools around it change for reasons of their own, so the one declared place where that data lives lets every other part stay unaware of how Quest stores it.

## How the solutions fit together

Quest Body is the form of the assistant and the Quest data that belongs to the person. Quest Body checks every claim about an account through Quest Account Truth, and takes requests in from where people work through Intake Sources. Quest Account Truth reads the account as it stands when the AI speaks, through Quest Context, which keeps each person's own notes, goals and decisions apart from everyone else's.

## Diagram

An arrow runs from the solution that provides to the solution that builds on it; its label is what the provider outputs.

```mermaid
flowchart LR
    s0["Quest Context<br/><i>quest-context</i>"]
    s1["Quest Account Truth<br/><i>quest-account-truth</i>"]
    s0 -->|"Evidence from the person's own sources, with where each item came from"| s1
```

## One level below

This intent is implemented by the sub-intents and solutions below it; each shows whether it goes deeper.

- [Quest Context](internal_context/README.md) (sub-intent): The AI knows each person's own Quest, nobody else's.
- Quest Account Truth (solution with no page of its own, its implementations are in this intent's specifications): Make what the AI says about an account the account as it is now.
- Intake Sources (solution with no page of its own, its implementations are in this intent's specifications)
- Muscle Memory (solution with no page of its own, its implementations are in this intent's specifications)
- Example Matching (solution with no page of its own, its implementations are in this intent's specifications)

## Solutions at a glance

| Solution | Handle | Entry call | Selected implementation | Metric |
|---|---|---|---|---|
| Quest Context: Gather evidence from the Quest account through its sources, keep those sources current with the account's activity, and resolve references to the person's quests. | `quest-context` | `quest_ai_runner.run("quest-context", 'NOTES.md')` | Parallel multi-source composite (`composite`) | none yet |
| Quest Account Truth: Read the account back at reply time, compare the reply's claims with it, and correct the claims that do not match. | `quest-account-truth` | `quest_ai_runner.run("quest-account-truth", '')` | Managed quest card plus optional live reads (today) (`card_and_reads`) | none yet |
| Intake Sources | `intake-sources` | `quest_ai_runner.run("intake-sources")` | MCP gateway bridge transport (`openclaw`) | none yet |
| Muscle Memory | `muscle-memory` | no entry declared | Quest entries found by meaning, confirmed and carried out directly (`quest_wording_then_confirmed`) | none yet |
| Example Matching | `example-matching` | no entry declared | none selected | none yet |

### Top implementations of Quest Account Truth

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Managed quest card plus optional live reads (today) (`card_and_reads`) | 89% (8 of 9 cases) | free | selected |

**How it is scored:** Real measurement. Measure every implementation as it is truly used.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### Top implementations of Intake Sources

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Fake-gateway conformance arm (`openclaw_bridge`) | 100% (20 of 20 cases) | free |  |
| 2 | `real_gateway` | 30% (6 of 20 cases) | free |  |

The one in use is chosen at the deciding stage of the cascade (see the leaderboard), which can differ from the latest run ranked here.

**How it is scored:** Real measurement. Measure every implementation as it is truly used.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### Top implementations of Muscle Memory

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Quest entries found by meaning, confirmed and carried out directly (`quest_wording_then_confirmed`) | 100% (73 of 73 cases) | $0.0001 | selected |
| 2 | Quest's labeled examples in its hosted vector store (`quest_labeled_examples`) | 70% (28 of 40 cases) | free |  |
| 3 | Quest's standard tools as practiced operations (`quest_standard_tools`) | 55% (40 of 73 cases) | free |  |

**How it is scored:** Real measurement. Measure every implementation as it is truly used.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

## Solutions from a library

- [Internal Context](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/body/README.md) (`quest-context`): Declares where the system's data lives and which World tool reads it. Specializes the library `hub`.
- [Response Quality](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/critical_thinking/README.md) (`quest-account-truth`): Whatever is to be judged is judged by the asker's own criteria, never by a standard built into the judge: a person's own standard for a reply, or a metric's own questions and scale for a rating. Specializes the library `hub`.
- [Intake Sources](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/body/README.md) (`intake-sources`): Declares where this system's requests come from (a chat, a task queue, a place where meeting action items are written) and reads the requests waiting at each, handing each over once. Adopted from the library `hub`.
- [Muscle Memory](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/body/README.md) (`muscle-memory`): A request a system handles every day is carried out by the operation the system already practices for it, in seconds and with one or two small model calls, without the planning, reading and checking a new request needs. Adopted from the library `hub`.
- [Example Matching](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/body/README.md) (`example-matching`): A person's request finds the few labels it most likely asks for by nearness in meaning to labeled example requests. Adopted from the library `hub`.

## Problems and ideals

**Problems**

- Contradictory Account State (`prob-account-state-contradicts`): What the AI says about the person's own account (which quests exist, what changed, whether a change ran) is re-derived each turn from whatever slice it read, and a change it made is not read back, so within one session it can report the same state two ways, repeat a change it already made, or propose again what it said was done.
- Help That Does Not Know The Person (`QP2`): A general assistant answers from general knowledge. It does not know the person's quests, notes, decisions, past conversations, team or preferences, so its help is plausible but not theirs, and it can state things about their account that are not true.
- Habit Weekdays Ignored By The Frequency Word (`prob-habit-weekdays-ignored`): An AI that sent frequency daily with weekdays set a schedule Quest ignored: the habit showed every day, so what the AI set was not what the person saw.

**Ideals**

- Consistent Account State (`ideal-consistent-account-state`): What the AI says about the person's own account is true of the account when it says it, every time in a session.
- Personally Grounded Help (`QI2`): Every answer and action rests on the person's own goals, material and preferences, and never on another person's.
- What You Set Is What You See (`ideal-what-you-set-is-what-you-see`): Whatever the AI sets on a habit shows up as set for the person.

## Metrics and their leaders

- Real measurement (`metric-operate-a-quest`): Measure every implementation as it is truly used.: leader `orchestrator_pre_route`, 22 of 22 cases
- Real measurement (`metric-run-deep-work`): Measure every implementation as it is truly used.: leader `acp_runner`, 11 of 11 cases
- Real measurement (`metric-write-files`): Measure every implementation as it is truly used.: leader `bounded_writer`, 20 of 20 cases
- Real measurement (`metric-write-through-mcp`): Measure every implementation as it is truly used.: leader `allowlist_writer`, 15 of 15 cases
- Real measurement (`metric-hand-off-a-goal`): Measure every implementation as it is truly used.: leader `model_judge`, 17 of 18 cases
- Real measurement (`metric-goal-met-by-evidence-and-coverage`): Measure every implementation as it is truly used.: leader `goal_contract`, 53 of 53 cases
- Real measurement (`metric-harness-context-subagents-recursion-ranked`): Measure every implementation as it is truly used.: leader `acp_runner`, 11 of 11 cases
- Real measurement (`metric-act-as-the-body`): Measure every implementation as it is truly used.: leader `card_and_reads`, 8 of 9 cases
- Real measurement (`metric-practiced-quest-operations`): Measure every implementation as it is truly used.: leader `quest_wording_then_confirmed`, 73 of 73 cases

## Where to go next

- Sub-intent: [Quest Context](internal_context/README.md): The AI knows each person's own Quest, nobody else's.
- Parent intent: [Quest AI Runner](../../esoi/README.md)
- Repository: [top README](../../README.md)
- Specifications beside the code: [quest_ai_runner/body/configuration](configuration/README.md), [quest_ai_runner/body/muscle_memory](muscle_memory/README.md)
- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)
- Specifications: [intent.csv](intent.csv), [problems.csv](problems.csv), [ideals.csv](ideals.csv), [solutions.csv](solutions.csv), [implementations.csv](implementations.csv), [metrics.csv](metrics.csv)
- This intent's solutions, problems and ideals are kept in the folders beside the code listed above; `esoi specs where ID` names the file of any specification
- Diagram page: [diagram.md](diagram.md)

---

## The full specifications

### Problems

- Contradictory Account State (`prob-account-state-contradicts`): What the AI says about the person's own account (which quests exist, what changed, whether a change ran) is re-derived each turn from whatever slice it read, and a change it made is not read back, so within one session it can report the same state two ways, repeat a change it already made, or propose again what it said was done.
- Help That Does Not Know The Person (`QP2`): A general assistant answers from general knowledge. It does not know the person's quests, notes, decisions, past conversations, team or preferences, so its help is plausible but not theirs, and it can state things about their account that are not true.
- Habit Weekdays Ignored By The Frequency Word (`prob-habit-weekdays-ignored`): An AI that sent frequency daily with weekdays set a schedule Quest ignored: the habit showed every day, so what the AI set was not what the person saw.

### Ideals

- Consistent Account State (`ideal-consistent-account-state`): What the AI says about the person's own account is true of the account when it says it, every time in a session.
- Personally Grounded Help (`QI2`): Every answer and action rests on the person's own goals, material and preferences, and never on another person's.
- What You Set Is What You See (`ideal-what-you-set-is-what-you-see`): Whatever the AI sets on a habit shows up as set for the person.

### Solutions

| Solution | Handle | Selected | Metric |
|---|---|---|---|
| Quest Context: Gather evidence from the Quest account through its sources, keep those sources current with the account's activity, and resolve references to the person's quests. | `quest-context` | Parallel multi-source composite (`composite`) | none yet |
| Quest Account Truth: Read the account back at reply time, compare the reply's claims with it, and correct the claims that do not match. | `quest-account-truth` | Managed quest card plus optional live reads (today) (`card_and_reads`) | none yet |
| Intake Sources | `intake-sources` | MCP gateway bridge transport (`openclaw`) | none yet |
| Muscle Memory | `muscle-memory` | Quest entries found by meaning, confirmed and carried out directly (`quest_wording_then_confirmed`) | none yet |
| Example Matching | `example-matching` | none selected | none yet |

### Implementations

| Implementation | Handle | Where | Sub-intent |
|---|---|---|---|
| Read back what a change touched (proposed) | `quest-account-truth:read_after_write` |  |  |
| A live read behind every state claim (proposed) | `quest-account-truth:live_read_only` |  |  |
| Managed quest card plus optional live reads (today) | `quest-account-truth:card_and_reads` | [quest_ai_runner/body/area_body.py](area_body.py) |  |
| Cached live-database reader | `quest-context:cached_db` | [quest_ai_runner/body/internal_context/quest/cached_db_adapter.py](internal_context/quest/cached_db_adapter.py) |  |
| Production registry under scripted host resolvers | `quest-context:card_resolvers` | [evaluation/components/resolve_references/impls/card_resolvers.py](../../evaluation/components/resolve_references/impls/card_resolvers.py) |  |
| MCP gateway bridge transport | `intake-sources:openclaw` | [quest_ai_runner/world/tools/connected_system_operations/openclaw_channel.py](../world/tools/connected_system_operations/openclaw_channel.py) |  |
| Parallel multi-source composite | `quest-context:composite` | [quest_ai_runner/world/tools/connected_system_operations/composite_retrieval_adapter.py](../world/tools/connected_system_operations/composite_retrieval_adapter.py) |  |
| MCP server reader | `quest-context:mcp` | [quest_ai_runner/world/tools/connected_system_operations/mcp_retrieval_adapter.py](../world/tools/connected_system_operations/mcp_retrieval_adapter.py) |  |
| Notion database reader | `quest-context:notion` | [quest_ai_runner/world/tools/connected_system_operations/notion_adapter.py](../world/tools/connected_system_operations/notion_adapter.py) |  |
| Drive document reader | `quest-context:google_drive` | [quest_ai_runner/world/tools/connected_system_operations/google_drive_adapter.py](../world/tools/connected_system_operations/google_drive_adapter.py) |  |
| Chat conversation reader | `quest-context:google_chat` | [quest_ai_runner/world/tools/connected_system_operations/google_chat_adapter.py](../world/tools/connected_system_operations/google_chat_adapter.py) |  |
| Local file tree reader | `quest-context:files` | [quest_ai_runner/world/tools/file_reading/files_adapter.py](../world/tools/file_reading/files_adapter.py) |  |
| Remote file server reader | `quest-context:remote_files_adapter` | [quest_ai_runner/world/tools/file_reading/remote_files_adapter.py](../world/tools/file_reading/remote_files_adapter.py) |  |
| Quest events | `intake-sources:quest_events` | [quest_ai_runner/body/intake_sources/quest_events.py](intake_sources/quest_events.py) |  |
| Quest activity | `intake-sources:quest_activity` | [quest_ai_runner/body/intake_sources/quest_events.py](intake_sources/quest_events.py) |  |
| QuestClient refuses a path with an empty id before sending | `quest-context:quest_client_empty_id` | [quest_ai_runner/body/internal_context/quest/client/quest_client_transport.py](internal_context/quest/client/quest_client_transport.py) |  |
| Registry of built-in and host resolvers | `quest-context:note` | [quest_ai_runner/body/configuration/config_assembler.py](configuration/config_assembler.py) |  |
| Quest's standard tools as practiced operations | `muscle-memory:quest_standard_tools` | [quest_ai_runner/body/muscle_memory/standard_operations.py](muscle_memory/standard_operations.py) |  |
| Quest's labeled examples in its hosted vector store | `muscle-memory:quest_labeled_examples` | [quest_ai_runner/body/muscle_memory/labeled_examples_store.py](muscle_memory/labeled_examples_store.py) |  |
| Quest entries found by meaning, confirmed and carried out directly | `muscle-memory:quest_wording_then_confirmed` | [quest_ai_runner/body/muscle_memory/standard_operations.py](muscle_memory/standard_operations.py) |  |
| Quest Context | `quest-context:internal_context` | [quest_ai_runner/body/internal_context/quest/quest_retrieval_adapter.py](internal_context/quest/quest_retrieval_adapter.py) | [internal_context](internal_context/README.md) |

### Metrics

- Real measurement (`metric-operate-a-quest`): Measure every implementation as it is truly used.; `esoi run quest_ops --impl qar_orchestrator`
- Real measurement (`metric-run-deep-work`): Measure every implementation as it is truly used.; `esoi run deep_runner --impl subprocess_runner; esoi run deep_run --impl goal_contract`
- Real measurement (`metric-write-files`): Measure every implementation as it is truly used.; `esoi run write_files --impl bounded_writer`
- Real measurement (`metric-write-through-mcp`): Measure every implementation as it is truly used.; `esoi run write_through_mcp --impl allowlist_writer`
- Real measurement (`metric-hand-off-a-goal`): Measure every implementation as it is truly used.; `esoi run hand_off_a_goal --impl model_judge`
- Real measurement (`metric-goal-met-by-evidence-and-coverage`): Measure every implementation as it is truly used.; `esoi run deep_run --impl goal_contract`
- Real measurement (`metric-harness-context-subagents-recursion-ranked`): Measure every implementation as it is truly used.; `esoi run deep_runner --impl subprocess_runner`
- Real measurement (`metric-act-as-the-body`): Measure every implementation as it is truly used.; `esoi run act_as_the_body --impl card_and_reads`
- Real measurement (`metric-practiced-quest-operations`): Measure every implementation as it is truly used.; `esoi run practiced_quest_operations --impl quest_standard_tools; esoi run practiced_quest_operations --impl quest_labeled_examples; esoi run practiced_quest_operations --impl quest_wording_then_confirmed --max-calls 60`


*Generated from the CSV files beside this page by `esoi readmes`. Edit the CSV files, not this page.*
