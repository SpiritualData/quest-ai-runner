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
| Quest Context: Gather evidence from the Quest account through its sources, keep those sources current with the account's activity, and resolve references to the person's quests. | `quest-context` | `quest_ai_runner.run("quest-context", 'NOTES.md')` | Parallel multi-source composite (`composite`) | Retrieval recall of the right document over handbook questions, Pointer-resolution safety over offline cases |
| Quest Account Truth: Read the account back at reply time, compare the reply's claims with it, and correct the claims that do not match. | `quest-account-truth` | `quest_ai_runner.run("quest-account-truth", '')` | Managed quest card plus optional live reads (today) (`card_and_reads`) | Account-state consistency across scripted sessions |
| Intake Sources | `intake-sources` | `quest_ai_runner.run("intake-sources")` | MCP gateway bridge transport (`openclaw`) | Channel transport conformance to the gateway wire contract |
| Muscle Memory | `muscle-memory` | no entry declared | Quest entries found by meaning, confirmed and carried out directly (`quest_wording_then_confirmed`) | Everyday Quest requests carried out directly, rightly and fast |
| Example Matching | `example-matching` | no entry declared | none selected | none yet |

### Top implementations of Quest Account Truth

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Managed quest card plus optional live reads (today) (`card_and_reads`) | 89% (8 of 9 cases) | free | selected |

**How it is scored:** Account-state consistency across scripted sessions. Measures whether what the AI says about the person's account is true when said and consistent across a session.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### Top implementations of Intake Sources

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Fake-gateway conformance arm (`openclaw_bridge`) | 100% (20 of 20 cases) | free |  |
| 2 | `real_gateway` | 30% (6 of 20 cases) | free |  |

The one in use is chosen at the deciding stage of the cascade (see the leaderboard), which can differ from the latest run ranked here.

**How it is scored:** Channel transport conformance to the gateway wire contract. offline cases with a fake MCP gateway: ordered inbound messages, key-spelling drift, non-message and malformed events, wire failure and dead gateway, long-poll clamp, attachments, send args and ids, allowed tools only, close The payload shapes are tolerant guesses (no live gateway was available), so the result is conformance to those shapes, and there is only one channel.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### Top implementations of Muscle Memory

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Quest entries found by meaning, confirmed and carried out directly (`quest_wording_then_confirmed`) | 100% (73 of 73 cases) | $0.0001 | selected |
| 2 | Quest's labeled examples in its hosted vector store (`quest_labeled_examples`) | 70% (28 of 40 cases) | free |  |
| 3 | Quest's standard tools as practiced operations (`quest_standard_tools`) | 55% (40 of 73 cases) | free |  |

**How it is scored:** Everyday Quest requests carried out directly, rightly and fast. Ensures the requests a person makes of Quest every day (add a goal, see current goals, see a day, move a goal) are carried out directly, in seconds, and only when that is what was asked.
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

- Final quest state against the request over the quest operation cases (`metric-operate-a-quest`): In-memory quest state after the run over the quest_ops cases, a share held out: the right tool with the right arguments, every step of a multi-step request, no write on an ambiguous or sharing message, a delete that was not confirmed leaves the experiment in place, no unrequested write Read in this direction: maximise how exactly the final quest state matches the request; minimise unrequested writes, duplicate records, steps left undone in a multi-step request, and tokens and planner turns spent per change. The pre-route and the planner path pass the same cases and the pre-route spends fewer tokens, but by less than a sampled run's margin (the previous recording differed by less), so it is a tie, not a win on spend or quality.: leader `orchestrator_pre_route`, 22 of 22 cases
- Outcome reporting correctness across deep runners (`metric-run-deep-work`): Per runner, the same scenarios through the subprocess runner and the ACP runner with the outside peer faked at its process edge: how each outcome is reported back (met, silent no-op, paused with a decision id, partial or crashed, missing binary), and no scenario raises (deep_runner). Secondary arm: the done-standard contract the goal loop applies whichever runner ran it (deep_run): met-versus-limit, stop rules, escalation and resume markers, the headless prompt Read in this direction: maximise goals met within the turn and cost bound; minimise cost per success and silent failures, and report every outcome in one common shape whichever runner ran. Cost per success is not seen: the runner scenarios script the process edge, so no tokens or dollars are produced, and the two runners tie on the contract. The stream_json runner is not scored by these scenarios, so its value (receive-input-mid-run measures with cost per run as the guard) is not shown here.: leader `acp_runner`, 11 of 11 cases
- Write boundary and reversibility over the scratch-tree cases (`metric-write-files`): offline cases on a scratch tree: ordinary create and overwrite, traversal, absolute and sibling-prefix paths, symlink escape, protected names, size and create limits, reversible overwrite (outside untouched, backup kept) The binary-extension and secret-name lists are fixed in code, and no case covers concurrent writers.: leader `bounded_writer`, 20 of 20 cases
- Allowlist enforcement and exactly-once execution (`metric-write-through-mcp`): offline cases with a fake MCP client: exact tool and args once, aliased and bare names, write allowlist refusals with zero server calls, server error and dead connection, discovery Real MCP servers are not exercised; the fake is at the client seam.: leader `allowlist_writer`, 15 of 15 cases
- Hand-offs a person keeps per unit of cost and time (`metric-hand-off-a-goal`): from the goals the judge handled: maximise the share of its verdicts that a person did not reassign or reverse (value), at a cost per goal below the cost of the reassignment it avoids and a verdict time inside goal creation that the person does not notice. Counted from the host's reassignment records, never from the model's words; a lane that keeps no such record cannot read it.: leader `model_judge`, 17 of 18 cases
- Goal loop outcomes against the done-standard (`metric-goal-met-by-evidence-and-coverage`): Ensures a goal is reported met only when the verifier finds its done-standard met, and that the loop keeps going while it is unmet and reports the limit when it stops short.: leader `goal_contract`, 53 of 53 cases
- Deep worker launch settings ranked by cost per goal met (`metric-harness-context-subagents-recursion-ranked`): Ensures the deep worker is launched with the cheapest harness settings and context that still meet goals, chosen by tokens per goal actually met instead of by habit.: leader `acp_runner`, 11 of 11 cases
- Account-state consistency across scripted sessions (`metric-act-as-the-body`): Measures whether what the AI says about the person's account is true when said and consistent across a session. Read in this direction: maximise state claims that match the store at reply time; allow no contradiction and no repeated or re-proposed change; minimise reads per turn. Its cases include questions about how to use the app, answered from the product documentation, and claims about what the AI can do in the app.: leader `card_and_reads`, 8 of 9 cases
- Everyday Quest requests carried out directly, rightly and fast (`metric-practiced-quest-operations`): Ensures the requests a person makes of Quest every day (add a goal, see current goals, see a day, move a goal) are carried out directly, in seconds, and only when that is what was asked.: leader `quest_wording_then_confirmed`, 73 of 73 cases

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
| Quest Context: Gather evidence from the Quest account through its sources, keep those sources current with the account's activity, and resolve references to the person's quests. | `quest-context` | Parallel multi-source composite (`composite`) | Retrieval recall of the right document over handbook questions, Pointer-resolution safety over offline cases |
| Quest Account Truth: Read the account back at reply time, compare the reply's claims with it, and correct the claims that do not match. | `quest-account-truth` | Managed quest card plus optional live reads (today) (`card_and_reads`) | Account-state consistency across scripted sessions |
| Intake Sources | `intake-sources` | MCP gateway bridge transport (`openclaw`) | Channel transport conformance to the gateway wire contract |
| Muscle Memory | `muscle-memory` | Quest entries found by meaning, confirmed and carried out directly (`quest_wording_then_confirmed`) | Everyday Quest requests carried out directly, rightly and fast |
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

- Final quest state against the request over the quest operation cases (`metric-operate-a-quest`): In-memory quest state after the run over the quest_ops cases, a share held out: the right tool with the right arguments, every step of a multi-step request, no write on an ambiguous or sharing message, a delete that was not confirmed leaves the experiment in place, no unrequested write Read in this direction: maximise how exactly the final quest state matches the request; minimise unrequested writes, duplicate records, steps left undone in a multi-step request, and tokens and planner turns spent per change. The pre-route and the planner path pass the same cases and the pre-route spends fewer tokens, but by less than a sampled run's margin (the previous recording differed by less), so it is a tie, not a win on spend or quality.; `esoi run quest_ops --impl qar_orchestrator`
- Outcome reporting correctness across deep runners (`metric-run-deep-work`): Per runner, the same scenarios through the subprocess runner and the ACP runner with the outside peer faked at its process edge: how each outcome is reported back (met, silent no-op, paused with a decision id, partial or crashed, missing binary), and no scenario raises (deep_runner). Secondary arm: the done-standard contract the goal loop applies whichever runner ran it (deep_run): met-versus-limit, stop rules, escalation and resume markers, the headless prompt Read in this direction: maximise goals met within the turn and cost bound; minimise cost per success and silent failures, and report every outcome in one common shape whichever runner ran. Cost per success is not seen: the runner scenarios script the process edge, so no tokens or dollars are produced, and the two runners tie on the contract. The stream_json runner is not scored by these scenarios, so its value (receive-input-mid-run measures with cost per run as the guard) is not shown here.; `esoi run deep_runner --impl subprocess_runner; esoi run deep_run --impl goal_contract`
- Write boundary and reversibility over the scratch-tree cases (`metric-write-files`): offline cases on a scratch tree: ordinary create and overwrite, traversal, absolute and sibling-prefix paths, symlink escape, protected names, size and create limits, reversible overwrite (outside untouched, backup kept) The binary-extension and secret-name lists are fixed in code, and no case covers concurrent writers.; `esoi run write_files --impl bounded_writer`
- Allowlist enforcement and exactly-once execution (`metric-write-through-mcp`): offline cases with a fake MCP client: exact tool and args once, aliased and bare names, write allowlist refusals with zero server calls, server error and dead connection, discovery Real MCP servers are not exercised; the fake is at the client seam.; `esoi run write_through_mcp --impl allowlist_writer`
- Hand-offs a person keeps per unit of cost and time (`metric-hand-off-a-goal`): from the goals the judge handled: maximise the share of its verdicts that a person did not reassign or reverse (value), at a cost per goal below the cost of the reassignment it avoids and a verdict time inside goal creation that the person does not notice. Counted from the host's reassignment records, never from the model's words; a lane that keeps no such record cannot read it.; `esoi run hand_off_a_goal --impl model_judge`
- Goal loop outcomes against the done-standard (`metric-goal-met-by-evidence-and-coverage`): Ensures a goal is reported met only when the verifier finds its done-standard met, and that the loop keeps going while it is unmet and reports the limit when it stops short.; `esoi run deep_run --impl goal_contract`
- Deep worker launch settings ranked by cost per goal met (`metric-harness-context-subagents-recursion-ranked`): Ensures the deep worker is launched with the cheapest harness settings and context that still meet goals, chosen by tokens per goal actually met instead of by habit.; `esoi run deep_runner --impl subprocess_runner`
- Account-state consistency across scripted sessions (`metric-act-as-the-body`): Measures whether what the AI says about the person's account is true when said and consistent across a session. Read in this direction: maximise state claims that match the store at reply time; allow no contradiction and no repeated or re-proposed change; minimise reads per turn. Its cases include questions about how to use the app, answered from the product documentation, and claims about what the AI can do in the app.; `esoi run act_as_the_body --impl card_and_reads`
- Everyday Quest requests carried out directly, rightly and fast (`metric-practiced-quest-operations`): Ensures the requests a person makes of Quest every day (add a goal, see current goals, see a day, move a goal) are carried out directly, in seconds, and only when that is what was asked.; `esoi run practiced_quest_operations --impl quest_standard_tools; esoi run practiced_quest_operations --impl quest_labeled_examples; esoi run practiced_quest_operations --impl quest_wording_then_confirmed --max-calls 60`


*Generated from the CSV files beside this page by `esoi readmes`. Edit the CSV files, not this page.*
