# Specifications of tools

**Tools**
*Generated from the CSV files in this folder by `esoi check --write-docs` (or `esoi specs pages`). You may edit the fields below, here on GitHub or in an editor: write each field as `**Name**: text`, a list as bullets, a new specification as a `### new` heading with its fields under the kind it belongs to. A field written by a person carries `[human]` inside its bold name (generated; leave it as it is). Then run `esoi specs apply`, which writes your changes into the CSV files; `esoi check` reports a page with changes not yet applied. Lines that start with `>` are generated and are not read back.*

**Go to**: [Overview of this folder](README.md) · Parent intent: [World](../SPECS.md#world)

## Intent

### tools

<!-- esoi-base: name=ea93d6a2 vision_statement=b1858648 implements=24b21775 opportunities=5894b737 uses_solution_ids=21aaa03f artifacts=6a01fab8 description=bc2a64d4 advantages=19233fce disadvantages=3279f9cb solution_coherence=4306889f -->

**Name**: Tools

**Vision statement**: The AI acts only through tools the person's authority allows.

**Implements**: [the-tools](../SPECS.md#the-tools) (Tools)

**Opportunities**: Tools differ in what they can change and how it can be undone, so each category the person allows is reached through its own measured solution and the person's authority bounds it all.

**Uses solution ids**:
- [planner](../../intelligence/mind/SPECS.md#planner) (Planner)
- [vendor-model-caller](../model_plumbing/SPECS.md#vendor-model-caller) (Vendor Model Caller)

**Artifacts**:
- [quest_ai_runner/intelligence/mind/planner/reach_judge.py](../../intelligence/mind/planner/reach_judge.py)

**Description**: The host supplies a reach summary built from the same source as its grounding, and one small question on a stronger tier before planning settles whether the request lives inside the readable sources, outside them or in the world now; the verdict goes into the planner prompt as a fact.

**Advantages**: Built; asks a fact instead of reviewing a decision; cached per turn; inert without a summary.

**Disadvantages**: Off by default; settles reach for reads, not capability questions or claimed acts; adds a serial call before planning; measured on routing only.

**Solution coherence**: Tools lets the assistant act only through what the person's authority allows. Delegated Agent Sessions runs a goal in a headless agent within a turn and cost bound. Detect A Stalled Run reads a run's live activity to tell a stuck run from a slow one. File Editing changes files inside one folder and keeps each change reversible. Quest Change Executor changes a quest exactly as the person asked. Write Through MCP writes to an outside tool server only when an allowlist permits it.

> Not filled in (add a line such as `**Solution diagram**: text` to fill one): Solution diagram.

## Problems

### prob-unrequested-or-partial-changes

<!-- esoi-base: name=95b3616a description=f9790828 who_has_it=3fbffa8a significance=d6e50d3c impediment=15de096a workarounds=d19c7b87 solution_ids=cc9c3ce0 ideal_ids=204e0a94 parent_problem_ids=7c37f46d -->

**Name**: Unrequested Or Partial Changes

**Description**: A request to change a quest leads to changes that were not asked for, to only part of what was asked, or to the same change made twice.

**Who has it**: People and teammates who let the AI edit goals, notes and experiments for them.

**Significance**: Quest data is the person's own plan. An unrequested write is hard to notice and undo, and a partial change leaves the plan inconsistent while the reply claims success.

**Impediment**: A change request is natural language mapped onto many tools with many arguments; a model tends to be helpful beyond the ask, multi-step requests need each step done once, and a retry after a timeout can repeat a write.

**Workarounds**: Tool schemas with explicit arguments, a confirmation step for destructive actions, a scoped writer that performs only the one named operation, and database-level checks of the final state.

**Solution ids**:
- [quest-change-executor](#quest-change-executor) (Quest Change Executor)
- [replay-known-operations](../../intelligence/mind/SPECS.md#replay-known-operations) (Replay Known Operations)
- [write-through-mcp](connected_system_operations/SPECS.md#write-through-mcp) (Write Through MCP)
- [quest-world](../../SPECS.md#quest-world) (Quest World)

**Ideal ids**:
- [ideal-exact-change](#ideal-exact-change) (Exact Change)

**Parent problem ids**:
- [QP3](../../consciousness/SPECS.md#qp3) (Decisions Not Reaching The Person)

> Not filled in (add a line such as `**Constraints**: text` to fill one): Constraints.

### prob-unreadable-outward-text

<!-- esoi-base: name=7512284a description=e87923eb who_has_it=0b61f402 significance=bcd40cbd impediment=f42bdf0b workarounds=2b6e28f6 solution_ids=7600e7ab ideal_ids=42d4a05b -->

**Name**: Unreadable Outward Text

**Description**: What an AI writes for people carries machine keys: a record id or a machine-read header line copied from its own instructions into an email subject, a task, a note or an ask.

**Who has it**: Readers of autopilot mail and notes (subscribers, teammates, the person who owns the quest) and the person whose name the message goes out under.

**Significance**: A subject such as 'Quest subscribers: SOLUTIONS YOU ITERATE: esr_b451d0cb3cec' went to real people on 2026-11-16. It says nothing to them, looks broken, and costs trust in everything else the autopilot sends.

**Impediment**: The machine line sits at the top of the instructions the model must follow, so echoing it looks like obeying; the model also has the ids in hand and not always the names, and a mechanical rewrite of the text cannot know which name belongs to which id.

**Workarounds**: A rule in the brief (names, never ids), a title cleaner for batch task titles, and this check at the send boundary, which refuses and names the offending strings so the writer rewrites them.

**Solution ids**:
- [write-in-names](#write-in-names) (Write In Names)
- [quest-world](../../SPECS.md#quest-world) (Quest World)

**Ideal ids**:
- [ideal-names-not-keys](#ideal-names-not-keys) (Names, Not Keys)

> Not filled in (add a line such as `**Constraints**: text` to fill one): Constraints, Parent problem ids.

## Ideals

### ideal-exact-change

<!-- esoi-base: name=e7297506 principle=6cbb6f20 state_description=aabcf671 hints_of_measurement=5a79dcef problem_ids=01210caf solution_ids=906abcc4 parent_ideal_ids=5d98769f -->

**Name**: Exact Change

**Principle**: The final state matches the request: everything asked, nothing else, once.

**State description**: After the AI acts, the quest differs from before in exactly the way the person described, and a retry or a repeat leaves it unchanged.

**Hints of measurement**: Compare the data before and after a scripted request with the expected diff; any extra write or missing step is a miss.

**Problem ids**:
- [prob-unrequested-or-partial-changes](#prob-unrequested-or-partial-changes) (Unrequested Or Partial Changes)

**Solution ids**:
- [replay-known-operations](../../intelligence/mind/SPECS.md#replay-known-operations) (Replay Known Operations)
- [quest-change-executor](#quest-change-executor) (Quest Change Executor)
- [write-through-mcp](connected_system_operations/SPECS.md#write-through-mcp) (Write Through MCP)
- [quest-world](../../SPECS.md#quest-world) (Quest World)

**Parent ideal ids**:
- [QI3](../../consciousness/SPECS.md#qi3) (Trusted Autonomy)

### ideal-names-not-keys

<!-- esoi-base: name=e8a8f3b5 principle=b3e70fdf state_description=ef209ca2 hints_of_measurement=d0c3ace2 problem_ids=4efe7481 solution_ids=7600e7ab -->

**Name**: Names, Not Keys

**Principle**: Everything the AI writes for a person reads in that person's words: proper names of people, goals, quests, solutions and metrics, and links that open.

**State description**: No email, task, note or ask a person receives holds a record id or a machine header line, and every link is a full URL with readable text where the medium allows.

**Hints of measurement**: Run the check over the texts of sent mail, tasks, notes and asks; any id or header label found is a miss.

**Problem ids**:
- [prob-unreadable-outward-text](#prob-unreadable-outward-text) (Unreadable Outward Text)

**Solution ids**:
- [write-in-names](#write-in-names) (Write In Names)
- [quest-world](../../SPECS.md#quest-world) (Quest World)

> Not filled in (add a line such as `**Parent ideal ids**: text` to fill one): Parent ideal ids.

## Solutions

> **Solutions of this intent at a glance** (generated)
>
> - [delegated-agent-sessions](#delegated-agent-sessions) Chosen now: [Subprocess goal runner](#delegated-agent-sessionssubprocess) (it is the one selected). [Agent-protocol runner scenarios](../../../evaluation/components/deep_runner/impls/SPECS.md#delegated-agent-sessionsacp_runner) is a challenger at offline.
> - [file-editing](#file-editing) Chosen now: [Contained backed-up writer](file_editing/SPECS.md#file-editingfiles) (it is the one selected). [Scratch-tree boundary check](../../../evaluation/components/write_files/impls/SPECS.md#file-editingbounded_writer) is a challenger at offline.
> - [quest-change-executor](#quest-change-executor): Plan the operation from the request, perform only the named operation through the writer, and read the final state back, including an experiment's trial period: a running experiment's held-fixed choices are not reopened before its reevaluation date (the tool refuses and the thought is set aside for the reevaluation), and a due reevaluation is asked for, never recorded unasked. Chosen now: [Planner-only orchestration](#quest-change-executorqar_orchestrator) (it is the one selected).
> - [detect-a-stalled-run](#detect-a-stalled-run): Reads a run's live activity log and decides whether it should keep running or stop. Chosen now: [Live model reviewer arm](#detect-a-stalled-runlive_reviewer) (it is the one selected). [Keyword and threshold rule floor](#detect-a-stalled-runrule_floor) is a challenger at live.
> - [write-in-names](#write-in-names): The brief of every autopilot run states the rule (names, never ids). At the send boundary the tools that write for people (the quest mailer, the email draft filer, quest notes, tasks, asks and goals) check each text for record ids and machine header labels and, when one is found, refuse with the offending strings named so the writer replaces each with the record's own name. Ids inside a URL are links and pass. The text is never rewritten, since only the writer can name a record. Chosen now: [Id and machine-header refusal](../../../evaluation/components/write_in_names/impls/SPECS.md#write-in-namesreadable_guard) (it is the one selected and the metric determines it best, 9 of 9 cases).
> - [write-through-mcp](connected_system_operations/SPECS.md#write-through-mcp): Permit a write to an external tool server only when it is on the write allowlist, and run it once with the exact arguments given. Chosen now: [MCP operation writer](connected_system_operations/SPECS.md#write-through-mcpmcp) (it is the one selected).

### delegated-agent-sessions

<!-- esoi-base: name=93c1fc9b tags=3619981d metric_ids=97dc23d4 implementations=44f1a4cf interface_name=fc11a6ef selected=f77b7310 authoritative_metric_id=5686cf23 adopts=f651dc4d -->

> Chosen now: [Subprocess goal runner](#delegated-agent-sessionssubprocess) (it is the one selected). [Agent-protocol runner scenarios](../../../evaluation/components/deep_runner/impls/SPECS.md#delegated-agent-sessionsacp_runner) is a challenger at offline.

**Name**: Delegated Agent Sessions

**Description**:

**Purpose**:

**Approach**:

**Measures of success**:

**Milestones**:

**Tags**: [{"tag": "unattended", "risk_ids": []}]

**Metric ids**:
- [metric-run-deep-work](../../body/SPECS.md#metric-run-deep-work) (Outcome reporting correctness across deep runners)
- [metric-goal-met-by-evidence-and-coverage](../../body/SPECS.md#metric-goal-met-by-evidence-and-coverage) (Goal loop outcomes against the done-standard)
- [metric-harness-context-subagents-recursion-ranked](../../body/SPECS.md#metric-harness-context-subagents-recursion-ranked) (Deep worker launch settings ranked by cost per goal met)

**Implementations**:
- [goal_contract](../../../evaluation/components/deep_run/impls/SPECS.md#delegated-agent-sessionsgoal_contract) (Goal contract rules check)
- [subprocess_runner](../../../evaluation/components/deep_runner/impls/SPECS.md#delegated-agent-sessionssubprocess_runner) (Subprocess runner scenarios)
- [acp_runner](../../../evaluation/components/deep_runner/impls/SPECS.md#delegated-agent-sessionsacp_runner) (Agent-protocol runner scenarios)
- [fast_edit](#delegated-agent-sessionsfast_edit) (One-call fast file editor)
- [mcp_write](#delegated-agent-sessionsmcp_write) (One-call MCP operation runner)
- [lean_guarded](#delegated-agent-sessionslean_guarded) (Lean guarded launch of the deep worker)
- [subprocess](#delegated-agent-sessionssubprocess) (Subprocess goal runner)
- [acp](delegated_agent_sessions/SPECS.md#delegated-agent-sessionsacp) (Agent-protocol deep runner)
- [stream_json](delegated_agent_sessions/SPECS.md#delegated-agent-sessionsstream_json) (Persistent stream-json runner)
- [hub_loop](delegated_agent_sessions/SPECS.md#delegated-agent-sessionshub_loop) (Hub's own tool loop)
- [native_loop](delegated_agent_sessions/SPECS.md#delegated-agent-sessionsnative_loop) (Hub's frame on the model's own tool loop)
- [solution_agents_loop](delegated_agent_sessions/SPECS.md#delegated-agent-sessionssolution_agents_loop) (Hub's framed session with sub-agents of the task's quest solutions)

**Interface name**: DeepSessions;GoalIteration;MetricLedger;MetricMeter;SliceSource;StagedPlanRunner

**Selected**: [subprocess](#delegated-agent-sessionssubprocess) (Subprocess goal runner)

**Authoritative metric id**: [metric-run-deep-work](../../body/SPECS.md#metric-run-deep-work) (Outcome reporting correctness across deep runners)

**Adopts**: @hub/delegated-agent-sessions

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations**: text`.

> Not filled in (add a line such as `**Out of scope**: text` to fill one): Out of scope, Research question, Knowledge, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Application answer, Problem ids, Ideal ids, Certainty, Change driver, Delegates to, Specializes.

### file-editing

<!-- esoi-base: name=c8cf16c6 tags=1b390617 metric_ids=00d3d531 implementations=0c722edd interface_name=69fe871a selected=3d7db37d adopts=e63b903d -->

> Chosen now: [Contained backed-up writer](file_editing/SPECS.md#file-editingfiles) (it is the one selected). [Scratch-tree boundary check](../../../evaluation/components/write_files/impls/SPECS.md#file-editingbounded_writer) is a challenger at offline.

**Name**: File Editing

**Description**:

**Purpose**:

**Approach**:

**Measures of success**:

**Milestones**:

**Tags**: [{"tag": "irreversible", "risk_ids": []}]

**Metric ids**:
- [metric-write-files](../../body/SPECS.md#metric-write-files) (Write boundary and reversibility over the scratch-tree cases)

**Implementations**:
- [bounded_writer](../../../evaluation/components/write_files/impls/SPECS.md#file-editingbounded_writer) (Scratch-tree boundary check)
- [files](file_editing/SPECS.md#file-editingfiles) (Contained backed-up writer)

**Interface name**: FileWriting

**Selected**: [files](file_editing/SPECS.md#file-editingfiles) (Contained backed-up writer)

**Adopts**: @hub/file-editing

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations**: text`.

> Not filled in (add a line such as `**Out of scope**: text` to fill one): Out of scope, Research question, Knowledge, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Application answer, Problem ids, Ideal ids, Certainty, Authoritative metric id, Change driver, Delegates to, Specializes.

### quest-change-executor

<!-- esoi-base: name=a21c2ba5 description=6d8f0036 purpose=59e45fa8 approach=472448a6 out_of_scope=72fe1a1b measures_of_success=e6222e15 milestones=89930fc1 tags=1b390617 parameters=040b7511 inputs=15cf287e outputs=b69a3ca5 effects=6b57d5d4 usage_notes=0036ccc0 application_question=ccf2332c problem_ids=9547fbbe ideal_ids=204e0a94 metric_ids=c6705e5d implementations=637fca2d interface_name=65e9b55b selected=911a61f2 authoritative_metric_id=c6705e5d delegates_to=16e56cd0 specializes=85c357d5 milestones_sentence=c1d9bb16 -->

> Chosen now: [Planner-only orchestration](#quest-change-executorqar_orchestrator) (it is the one selected).

**Name**: Quest Change Executor

**Description**: A quest changes exactly as the person asked.

**Purpose**: Change a quest exactly as the person asked, once.

**Approach**: Plan the operation from the request, perform only the named operation through the writer, and read the final state back, including an experiment's trial period: a running experiment's held-fixed choices are not reopened before its reevaluation date (the tool refuses and the thought is set aside for the reevaluation), and a due reevaluation is asked for, never recorded unasked.

**Out of scope**: Whether a change needs the person's decision (Quest Decision Requests); which data to read (Quest Context).

**Measures of success**: The final state of the quest matches the request on scripted cases: everything asked, nothing else, once.

**Milestones**:
- quest-records-ambiguous
  - **Sentence**: Quest records, ambiguous messages and unconfirmed deletes are scored on final-state cases.

**Tags**: [{"tag": "irreversible", "risk_ids": []}]

**Parameters**: The operations the writer allows.

**Inputs**: A request that asks for a change to a quest.

**Outputs**: The change made and the state read back.

**Effects**: Writes to the person's quest through the Quest client or an allowlisted tool server.

**Usage notes**: A change that needs the person goes to Quest Decision Requests first.

**Application question**: What change do you want to your quest, and what kinds of change may your assistant make?

**Problem ids**:
- [prob-unrequested-or-partial-changes](#prob-unrequested-or-partial-changes) (Unrequested Or Partial Changes)
- [prob-habit-weekdays-ignored](../../body/SPECS.md#prob-habit-weekdays-ignored) (Habit Weekdays Ignored By The Frequency Word)

**Ideal ids**:
- [ideal-exact-change](#ideal-exact-change) (Exact Change)

**Metric ids**:
- [metric-operate-a-quest](../../body/SPECS.md#metric-operate-a-quest) (Final quest state against the request over the quest operation cases)

**Implementations**:
- [direct_tool_call](../../../evaluation/components/quest_ops/impls/SPECS.md#quest-change-executordirect_tool_call) (Direct tool-call ablation)
- [allowlist_writer](../../../evaluation/components/write_through_mcp/impls/SPECS.md#quest-change-executorallowlist_writer) (Fake-client allowlist check)
- [qar_orchestrator](#quest-change-executorqar_orchestrator) (Planner-only orchestration)

**Interface name**: QuestOperating;OperationWriter

**Selected**: [qar_orchestrator](#quest-change-executorqar_orchestrator) (Planner-only orchestration)

**Authoritative metric id**: [metric-operate-a-quest](../../body/SPECS.md#metric-operate-a-quest) (Final quest state against the request over the quest operation cases)

**Delegates to**:
- [quest-body](../../SPECS.md#quest-body) (Quest Body)
- [quest-decision-requests](../../consciousness/SPECS.md#quest-decision-requests) (Quest Decision Requests)
- [write-through-mcp](connected_system_operations/SPECS.md#write-through-mcp) (Write Through MCP)

**Specializes**: @hub/connected-system-operations

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations**: text`.

> Not filled in (add a line such as `**Research question**: text` to fill one): Research question, Knowledge, Application answer, Certainty, Change driver, Adopts.

### detect-a-stalled-run

<!-- esoi-base: name=1f0f308c description=0fd149ab purpose=09d3a964 approach=298560b5 out_of_scope=08a4c13f measures_of_success=35e97b96 milestones=99f81ddd knowledge=fd480f9e parameters=10fb9153 inputs=7e668d48 outputs=0d5f2386 effects=645a4626 usage_notes=e0c20d60 application_question=8d74c1d5 problem_ids=2f53e786 ideal_ids=593d2407 metric_ids=d0f40b3f implementations=fd988ad9 interface_name=1ae859f2 selected=4b156c28 authoritative_metric_id=d0f40b3f delegates_to=2129ff3a specializes=f651dc4d milestones_sentence=1f01b504 -->

> Chosen now: [Live model reviewer arm](#detect-a-stalled-runlive_reviewer) (it is the one selected). [Keyword and threshold rule floor](#detect-a-stalled-runrule_floor) is a challenger at live.

**Name**: Detect A Stalled Run

**Description**: A run is stopped only when it is truly stuck.

**Purpose**: Tells a stuck run from a slow one by reading its live activity, so stuck work stops and slow work finishes.

**Approach**: Reads a run's live activity log and decides whether it should keep running or stop.

**Out of scope**: Stopping a run because it has taken a long time, and judging whether a run achieved its goal.

**Measures of success**: Verdicts match hand-labelled logs, with no false stops and few missed stops, and the unreadable-verdict case degrades to keep running.

**Milestones**:
- stop-continue-verdicts [metric=metric-detect-a-stalled-run@tier-4]
  - **Sentence**: Stop-or-continue verdicts match hand-labelled live logs with zero false stops at each re-score.

**Knowledge**: A wrong stop loses work that was about to land, so the reviewer fails open: any problem reaching or reading it means keep running. A quiet parent log while a subagent works is real work. Builds, tests and downloads look idle but are alive. A rule floor written with the cases in view is an optimistic ceiling for a rule, not a blind result.

**Parameters**: Review interval, review model, call timeout, and the prompt template with elapsed time, idle time and log tail.

**Inputs**: Elapsed run time, time since the log last changed, and a tail of the session activity.

**Outputs**: A verdict of stop or keep running with a one-sentence reason, and a usage-limit signal when relevant.

**Effects**: One small model call per review for a model-based reviewer; the verdict triggers a stop of the worker.

**Usage notes**: Review periodically, skip the model when a subagent is plainly working, and treat an unreadable verdict as keep running. Re-score with held-out logs whenever the prompt changes.

**Application question**: How often should a long-running job be checked for being stuck?

**Problem ids**:
- [prob-progress-unreadable](../../intelligence/mind/SPECS.md#prob-progress-unreadable) (Unreadable Work)

**Ideal ids**:
- [ideal-legible-progress](../../intelligence/mind/SPECS.md#ideal-legible-progress) (Legible Work)

**Metric ids**:
- [metric-detect-a-stalled-run](../../intelligence/critical_thinking/SPECS.md#metric-detect-a-stalled-run) (Stop-or-continue verdict accuracy with false stops counted apart)

**Implementations**:
- [goal_runner](#detect-a-stalled-rungoal_runner) (Production liveness review in the goal runner)
- [live_reviewer](#detect-a-stalled-runlive_reviewer) (Live model reviewer arm)
- [rule_floor](#detect-a-stalled-runrule_floor) (Keyword and threshold rule floor)

**Interface name**: StallDetecting

**Selected**: [live_reviewer](#detect-a-stalled-runlive_reviewer) (Live model reviewer arm)

**Authoritative metric id**: [metric-detect-a-stalled-run](../../intelligence/critical_thinking/SPECS.md#metric-detect-a-stalled-run) (Stop-or-continue verdict accuracy with false stops counted apart)

**Delegates to**:
- [delegated-agent-sessions](#delegated-agent-sessions) (Delegated Agent Sessions)

**Specializes**: @hub/delegated-agent-sessions

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations**: text`.

> Not filled in (add a line such as `**Research question**: text` to fill one): Research question, Tags, Application answer, Certainty, Change driver, Adopts.

### write-in-names

<!-- esoi-base: name=b574fa2a description=abd8023c purpose=7ee71457 approach=49327128 out_of_scope=ac780e97 measures_of_success=41e6236c milestones=3af4499e tags=4f53cda1 parameters=756b6ca2 inputs=97c34ecc outputs=cb04e137 effects=537e4196 usage_notes=85a6598a application_question=4fad5907 problem_ids=4efe7481 ideal_ids=42d4a05b metric_ids=755e0d7c implementations=482788f6 selected=482788f6 authoritative_metric_id=755e0d7c milestones_sentence=e3033192 -->

> Chosen now: [Id and machine-header refusal](../../../evaluation/components/write_in_names/impls/SPECS.md#write-in-namesreadable_guard) (it is the one selected and the metric determines it best, 9 of 9 cases).

**Name**: Write In Names

**Description**: What the AI writes for people carries names, never record ids or machine header lines.

**Purpose**: Keep machine keys out of every email, task, note, goal and ask a person reads.

**Approach**: The brief of every autopilot run states the rule (names, never ids). At the send boundary the tools that write for people (the quest mailer, the email draft filer, quest notes, tasks, asks and goals) check each text for record ids and machine header labels and, when one is found, refuse with the offending strings named so the writer replaces each with the record's own name. Ids inside a URL are links and pass. The text is never rewritten, since only the writer can name a record.

**Out of scope**: Whether the wording is good (Response Quality); which records a message should mention; links that do not open.

**Measures of success**: On the written-down texts, every one holding an id or machine header is refused with each offender named once, and every readable text, links with ids included, passes.

**Milestones**:
- subject-its-variants [metric=metric-write-in-names@tier-3]
  - **Sentence**: The 2026-11-16 subject and its variants are refused offline and a clean text passes.

**Tags**: []

**Parameters**: The id shapes and machine header labels to keep out of text a person reads (defaults built in).

**Inputs**: The texts one outward write would send.

**Outputs**: Whether the write may go and the machine strings found.

**Effects**: None; a write that fails the check is refused before anything is sent.

**Usage notes**: A new id prefix or header label needs a case in the component and a pattern in readable_guard.py.

**Application question**: What text is about to go to a person, and what codes or labels must never appear in it?

**Problem ids**:
- [prob-unreadable-outward-text](#prob-unreadable-outward-text) (Unreadable Outward Text)

**Ideal ids**:
- [ideal-names-not-keys](#ideal-names-not-keys) (Names, Not Keys)

**Metric ids**:
- [metric-write-in-names](#metric-write-in-names) (Machine text refused over the outward-text cases)

**Implementations**:
- [readable_guard](../../../evaluation/components/write_in_names/impls/SPECS.md#write-in-namesreadable_guard) (Id and machine-header refusal)

**Selected**: [readable_guard](../../../evaluation/components/write_in_names/impls/SPECS.md#write-in-namesreadable_guard) (Id and machine-header refusal)

**Authoritative metric id**: [metric-write-in-names](#metric-write-in-names) (Machine text refused over the outward-text cases)

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations**: text`.

> Not filled in (add a line such as `**Research question**: text` to fill one): Research question, Knowledge, Application answer, Certainty, Interface name, Change driver, Delegates to, Adopts, Specializes.

## Implementations

### delegated-agent-sessions:fast_edit

<!-- esoi-base: solution_id=2129ff3a name=5480d618 description=00027df2 advantages=71da43d8 disadvantages=87556d8f artifacts=b9f50470 -->

**Solution id**: [delegated-agent-sessions](#delegated-agent-sessions) (Delegated Agent Sessions)

**Name**: One-call fast file editor

**Description**: Hands the model the context already gathered plus the current content of candidate files, asks for the edit in one call, and applies it in process through the file writer. It can touch only files already in context, does nothing when no candidate is found, and retries once with a diagnostic if a search block fails to match.

**Advantages**: Roughly one round trip instead of an agent session, no startup, and a strict blast radius, with escalation as the safe default.

**Disadvantages**: Limited to bounded edits to known files, and a weak edit relies on the goal loop's verifier to notice and escalate.

**Artifacts**:
- [quest_ai_runner/body/configuration/config_resolvers.py](../../body/configuration/config_resolvers.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### delegated-agent-sessions:mcp_write

<!-- esoi-base: solution_id=2129ff3a name=863cea0c description=e925ae50 advantages=622db5d1 disadvantages=51a6c1c5 artifacts=b9f50470 -->

**Solution id**: [delegated-agent-sessions](#delegated-agent-sessions) (Delegated Agent Sessions)

**Name**: One-call MCP operation runner

**Description**: Mirrors the fast editor for named operations: with forced structured output the model picks at most one writable operation from the writer's own catalogue and its arguments, the writer executes it, and a decline falls through to the next rung. It is reachable only through the deep ladder.

**Advantages**: Cheap single call for a governed mutation, and an explicit decline value keeps it from guessing.

**Disadvantages**: Can do only one operation and only those allow-listed, so multi-step or unlisted work escalates.

**Artifacts**:
- [quest_ai_runner/body/configuration/config_resolvers.py](../../body/configuration/config_resolvers.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### delegated-agent-sessions:lean_guarded

<!-- esoi-base: solution_id=2129ff3a name=a2cf67e5 description=b89cec2f advantages=06b2678c disadvantages=640a6017 artifacts=39b7be88 -->

**Solution id**: [delegated-agent-sessions](#delegated-agent-sessions) (Delegated Agent Sessions)

**Name**: Lean guarded launch of the deep worker

**Description**: The deep worker launched with the lean flags the chat provider already uses: only the built-in tools a worker needs (shell, file read, write and edit, find, search, web), the user settings kept so its write and delete guard hooks and model overrides still load, no ambient MCP servers, and the per-machine prompt sections moved out of the cached prefix. Selected by naming the profile in the environment (QAR_DEEP_LAUNCH_PROFILE); with the name unset the launch is exactly today's.

**Advantages**: On one small file-and-command task, 57 to 60 percent less cost and about 60 percent fewer prompt tokens than today's launch with the same model, the same result and the same wall time, with the same hook guards. Same engine, same subscription, the prompt and environment byte for byte the same.

**Disadvantages**: Measured on one task, two runs per arm, in a directory with no project context files, so the saving on a real goal is unmeasured. Drops the subagent, skill and notebook tools and the listing of installed skills, so work that relies on them fails until the profile is off; ambient MCP servers are not loaded.

**Artifacts**:
- [quest_ai_runner/body/configuration/deep_launch.py](../../body/configuration/deep_launch.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### delegated-agent-sessions:subprocess

<!-- esoi-base: solution_id=2129ff3a name=a2bdd00a description=eb617f61 advantages=ad7962f7 disadvantages=c68d6f31 artifacts=0678f67b -->

**Solution id**: [delegated-agent-sessions](#delegated-agent-sessions) (Delegated Agent Sessions)

**Name**: Subprocess goal runner

**Description**: Wraps any worker with the goal contract (composing the goal and brief, enforcing the turn bound, reading met versus limit) and provides the reference worker that spawns headless Claude Code with a goal directive. Working directory, binary, model and preamble are configuration, and a periodic liveness review can stop a stalled run.

**Advantages**: Full autonomy for open-ended work, the simplest way to run, and the common contract keeps outcomes uniform. Selected because: config_resolvers.resolve_deep_runner_ladder

**Disadvantages**: A fresh process per attempt throws away gathered context and is slow and costly for small edits. Nothing can reach it mid-run, so new user input only lands on the next attempt (the stream_json runner is the alternative that can be steered).

**Artifacts**:
- [quest_ai_runner/intelligence/mind/delegation/goal_runner.py](../../intelligence/mind/delegation/goal_runner.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### quest-change-executor:qar_orchestrator

<!-- esoi-base: solution_id=f8318473 name=9c74f32b description=bf0e4aa1 advantages=d018ad8c disadvantages=545f892d artifacts=1a824bfd uses_solution_ids=be3fe913 -->

**Solution id**: [quest-change-executor](#quest-change-executor) (Quest Change Executor)

**Name**: Planner-only orchestration

**Description**: The whole brain handles the turn: the planner decides, the tool runs through the registry and a reply is composed, with the deep runner disabled so deep requests come back unexecuted. A fresh orchestrator and scratch corpus are built per case so no case sees another's turns.

**Advantages**: Every message gets the full planning treatment, including reads, confirms and clarifies, so it is the most capable path and the reference for quality.

**Disadvantages**: Pays for a planning call even on a plain create. Simple requests take more turns and tokens than they need.

**Artifacts**:
- [quest_ai_runner/body/area_body.py](../../body/area_body.py)

**Uses solution ids**:
- [vendor-model-caller](../model_plumbing/SPECS.md#vendor-model-caller) (Vendor Model Caller)
- [quest-body](../../SPECS.md#quest-body) (Quest Body)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent.

### detect-a-stalled-run:goal_runner

<!-- esoi-base: solution_id=167777f2 name=a97f11c4 description=cf8b7d05 advantages=016fc4a6 disadvantages=66212156 artifacts=0678f67b -->

**Solution id**: [detect-a-stalled-run](#detect-a-stalled-run) (Detect A Stalled Run)

**Name**: Production liveness review in the goal runner

**Description**: The runner's liveness check: it first detects a usage limit from the session file, skips the model when a subagent is in flight, then sends the review prompt with elapsed time, idle time and log tail to a one-shot command-line model call and parses the verdict. Any failure to reach or read the reviewer means keep running.

**Advantages**: Judges the situation rather than matching words, and fails open so work is protected.

**Disadvantages**: Each review costs a model call and depends on the command-line tool being present, and its judgement can vary between runs.

**Artifacts**:
- [quest_ai_runner/intelligence/mind/delegation/goal_runner.py](../../intelligence/mind/delegation/goal_runner.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### detect-a-stalled-run:live_reviewer

<!-- esoi-base: solution_id=167777f2 name=eb4d0562 description=6dde2fd0 advantages=9bba7c90 disadvantages=200610bf artifacts=840b4ae4 -->

**Solution id**: [detect-a-stalled-run](#detect-a-stalled-run) (Detect A Stalled Run)

**Name**: Live model reviewer arm

**Description**: Fills the production review prompt exactly as the runner does, sends it through the same one-shot call and reads it with the production parser, scored against hand-labelled logs. It needs the command-line tool and a small call per log.

**Advantages**: Measures the shipped reviewer itself, including its prompt and parser, with false stops counted separately. Selected because: core/goal_runner.py SubprocessGoalRunner._review_liveness (the review prompt and parser, run through claude -p at the review model)

**Disadvantages**: Costs model calls, cannot run where the tool is absent, and the labelled set is small without held-out real-run logs.

**Artifacts**:
- [quest_ai_runner/intelligence/critical_thinking/area.py](../../intelligence/critical_thinking/area.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### detect-a-stalled-run:rule_floor

<!-- esoi-base: solution_id=167777f2 name=ba198c0b description=09bb9694 advantages=b491d2a3 disadvantages=ccdc7f0c artifacts=6095bd48 -->

**Solution id**: [detect-a-stalled-run](#detect-a-stalled-run) (Detect A Stalled Run)

**Name**: Keyword and threshold rule floor

**Description**: A baseline decides from fixed signals: stop on a named usage or credit limit, on text saying the worker is blocked on a person, on the same command repeated, or on a long idle with no sign of a machine at work. Everything else keeps running.

**Advantages**: Free, instant and explainable, and a fair floor a model reviewer must match.

**Disadvantages**: Written with the cases in view, so its score is optimistic, and keyword lists miss new phrasings and cannot read an unfamiliar log. Idle thresholds are blunt.

**Artifacts**:
- [evaluation/components/deep_review/impls/rule_floor.py](../../../evaluation/components/deep_review/impls/rule_floor.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

## Metrics

### metric-write-in-names

<!-- esoi-base: name=d000ecf6 purpose=cd649859 record=01687ee4 cascading_conditionals=2b4e5f28 cascading_conditionals_when=ffa122d7 solution_ids=4e2c225d ideal_ids=42d4a05b command=81e0508b parent_metric_ids=95f0295e -->

**Name**: Machine text refused over the outward-text cases

**Purpose**: offline cases of texts one outward write would send: the 2026-11-16 subject (a header label and an id), a header on its own line, ids in a body, one id repeated, a persona id, and readable texts including links that carry ids. The id shapes and header labels are fixed in code, and no case checks that a name written in place of an id is the right one.

**Record**: The pass rate, passed cases out of cases run, of the live implementation on the rule's cases, recorded as a row of the results file pinned to the commit and the cases hash; a rule holds or does not, so the implementations are never ranked.

**Cascading conditionals**:
- idea [kind=idea | scale=default | tier=1]
  - **When**: a new alternative is described: rate its description on the five questions of the scale before it is built
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When**: the readable_guard offline arm of write_in_names runs the whole case set with no model call
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When**: a single real case runs end to end and is hand-read: esoi run write_in_names --impl readable_guard --only WN-001 --max-calls 0

**Solution ids**:
- [write-in-names](#write-in-names) (Write In Names)

**Ideal ids**:
- [ideal-names-not-keys](#ideal-names-not-keys) (Names, Not Keys)

**Command**: esoi run write_in_names --impl readable_guard

**Parent metric ids**:
- [metric-quest-world](../SPECS.md#metric-quest-world) (Quest changes within the person's authority)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Limitations**: text` to fill one): Limitations, Expiration.
