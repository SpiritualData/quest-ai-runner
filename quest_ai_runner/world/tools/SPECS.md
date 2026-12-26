# Specifications of tools

**Tools**
*Generated from the CSV files in this folder by `esoi check --write-docs` (or `esoi specs pages`). You may edit the fields below, here on GitHub or in an editor: write each field as `**Name**: text`, a list as bullets, a new specification as a `### new` heading with its fields under the kind it belongs to. A field written by a person carries `[human]` inside its bold name (generated; leave it as it is). Then run `esoi specs apply`, which writes your changes into the CSV files; `esoi check` reports a page with changes not yet applied. Lines that start with `>` are generated and are not read back.*

**Go to**: [Overview of this folder](README.md) · Parent intent: [World](../SPECS.md#world)

## Intent

### tools

<!-- esoi-base: name=ea93d6a2 vision_statement=b1858648 opportunities=5894b737 solution_coherence=4306889f uses_solution_ids=b1c4a17a description=bc2a64d4 advantages=19233fce disadvantages=3279f9cb -->

**Name:** Tools

**Vision statement:** The AI acts only through tools the person's authority allows.

**Opportunities:** Tools differ in what they can change and how it can be undone, so each category the person allows is reached through its own measured solution and the person's authority bounds it all.

**Solution coherence:** Tools lets the assistant act only through what the person's authority allows. Delegated Agent Sessions runs a goal in a headless agent within a turn and cost bound. Detect A Stalled Run reads a run's live activity to tell a stuck run from a slow one. File Editing changes files inside one folder and keeps each change reversible. Quest Change Executor changes a quest exactly as the person asked. Write Through MCP writes to an outside tool server only when an allowlist permits it.

**Uses solution ids:**
- [plan-a-request-into-pieces](../../intelligence/mind/SPECS.md#plan-a-request-into-pieces) (Plan a request into pieces)
- [call-a-vendors-model](../model_plumbing/SPECS.md#call-a-vendors-model) (Call a vendor's model)
- @esoi/evolve-python-code

**Description:** The host supplies a reach summary built from the same source as its grounding, and one small question on a stronger tier before planning settles whether the request lives inside the readable sources, outside them or in the world now; the verdict goes into the planner prompt as a fact.

**Advantages:** Built; asks a fact instead of reviewing a decision; cached per turn; inert without a summary.

**Disadvantages:** Off by default; settles reach for reads, not capability questions or claimed acts; adds a serial call before planning; measured on routing only.

> Not filled in (add a line such as `**Solution diagram:** text` to fill one): Solution diagram, Definitions, Implements, Artifacts.

> **Definitions inherited from the intents above** (generated)
>
> - **Hub** ([defined in Quest AI Runner](../../../esoi/SPECS.md#quest-ai-runner)): The AI Hub of Hubs, the shared library that does the thinking any product could use: choosing what to read, planning, calling AI models, checking the work and learning from corrections.
> - **Quest** ([defined in Quest AI Runner](../../../esoi/SPECS.md#quest-ai-runner)): The app where a person keeps what they are working toward, with its goals, habits, notes and tasks.
> - **A quest** ([defined in Quest AI Runner](../../../esoi/SPECS.md#quest-ai-runner)): One thing a person is working toward in Quest, with everything recorded about it.
> - **Representative** ([defined in Quest AI Runner](../../../esoi/SPECS.md#quest-ai-runner)): The AI character that answers for a person or a team in Quest.

## Problems

### prob-unreadable-outward-text

<!-- esoi-base: name=7512284a description=e87923eb who_has_it=0b61f402 significance=bcd40cbd impediment=f42bdf0b workarounds=2b6e28f6 solution_ids=7600e7ab ideal_ids=42d4a05b -->

**Name:** Unreadable Outward Text

**Description:** What an AI writes for people carries machine keys: a record id or a machine-read header line copied from its own instructions into an email subject, a task, a note or an ask.

**Who has it:** Readers of autopilot mail and notes (subscribers, teammates, the person who owns the quest) and the person whose name the message goes out under.

**Significance:** A subject such as 'Quest subscribers: SOLUTIONS YOU ITERATE: esr_b451d0cb3cec' went to real people on 2026-11-16. It says nothing to them, looks broken, and costs trust in everything else the autopilot sends.

**Impediment:** The machine line sits at the top of the instructions the model must follow, so echoing it looks like obeying; the model also has the ids in hand and not always the names, and a mechanical rewrite of the text cannot know which name belongs to which id.

**Workarounds:** A rule in the brief (names, never ids), a title cleaner for batch task titles, and this check at the send boundary, which refuses and names the offending strings so the writer rewrites them.

**Solution ids:**
- [write-in-names](#write-in-names) (Write in names)
- [quest-world](../../SPECS.md#quest-world) (Fence what the assistant reaches and changes)

**Ideal ids:**
- [ideal-names-not-keys](#ideal-names-not-keys) (Names, Not Keys)

> Not filled in (add a line such as `**Context:** text` to fill one): Context, Constraints, Parent problem ids.

### prob-unrequested-or-partial-changes

<!-- esoi-base: name=95b3616a description=f9790828 who_has_it=3fbffa8a significance=d6e50d3c impediment=15de096a workarounds=d19c7b87 solution_ids=8bb0a9c2 ideal_ids=204e0a94 parent_problem_ids=7c37f46d -->

**Name:** Unrequested Or Partial Changes

**Description:** A request to change a quest leads to changes that were not asked for, to only part of what was asked, or to the same change made twice.

**Who has it:** People and teammates who let the AI edit goals, notes and experiments for them.

**Significance:** Quest data is the person's own plan. An unrequested write is hard to notice and undo, and a partial change leaves the plan inconsistent while the reply claims success.

**Impediment:** A change request is natural language mapped onto many tools with many arguments; a model tends to be helpful beyond the ask, multi-step requests need each step done once, and a retry after a timeout can repeat a write.

**Workarounds:** Tool schemas with explicit arguments, a confirmation step for destructive actions, a scoped writer that performs only the one named operation, and database-level checks of the final state.

**Solution ids:**
- [quest-change-executor](#quest-change-executor) (Change a quest as asked, once)
- [replay-known-operations](../../intelligence/mind/SPECS.md#replay-known-operations) (Replay known operations)
- [quest-world](../../SPECS.md#quest-world) (Fence what the assistant reaches and changes)

**Ideal ids:**
- [ideal-exact-change](#ideal-exact-change) (Exact Change)

**Parent problem ids:**
- [QP3](../../../esoi/request-and-decision-routing/SPECS.md#qp3) (Decisions Not Reaching The Person)

> Not filled in (add a line such as `**Context:** text` to fill one): Context, Constraints.

## Ideals

### ideal-exact-change

<!-- esoi-base: name=e7297506 principle=6cbb6f20 state_description=aabcf671 hints_of_measurement=5a79dcef problem_ids=01210caf solution_ids=caf4b116 parent_ideal_ids=5d98769f -->

**Name:** Exact Change

**Principle:** The final state matches the request: everything asked, nothing else, once.

**State description:** After the AI acts, the quest differs from before in exactly the way the person described, and a retry or a repeat leaves it unchanged.

**Hints of measurement:** Compare the data before and after a scripted request with the expected diff; any extra write or missing step is a miss.

**Problem ids:**
- [prob-unrequested-or-partial-changes](#prob-unrequested-or-partial-changes) (Unrequested Or Partial Changes)

**Solution ids:**
- [replay-known-operations](../../intelligence/mind/SPECS.md#replay-known-operations) (Replay known operations)
- [quest-change-executor](#quest-change-executor) (Change a quest as asked, once)
- [quest-world](../../SPECS.md#quest-world) (Fence what the assistant reaches and changes)

**Parent ideal ids:**
- [QI3](../../consciousness/SPECS.md#qi3) (Trusted Autonomy)

### ideal-names-not-keys

<!-- esoi-base: name=e8a8f3b5 principle=b3e70fdf state_description=ef209ca2 hints_of_measurement=d0c3ace2 problem_ids=4efe7481 solution_ids=7600e7ab -->

**Name:** Names, Not Keys

**Principle:** Everything the AI writes for a person reads in that person's words: proper names of people, goals, quests, solutions and metrics, and links that open.

**State description:** No email, task, note or ask a person receives holds a record id or a machine header line, and every link is a full URL with readable text where the medium allows.

**Hints of measurement:** Run the check over the texts of sent mail, tasks, notes and asks; any id or header label found is a miss.

**Problem ids:**
- [prob-unreadable-outward-text](#prob-unreadable-outward-text) (Unreadable Outward Text)

**Solution ids:**
- [write-in-names](#write-in-names) (Write in names)
- [quest-world](../../SPECS.md#quest-world) (Fence what the assistant reaches and changes)

> Not filled in (add a line such as `**Parent ideal ids:** text` to fill one): Parent ideal ids.

## Solutions

> **Solutions of this intent at a glance** (generated)
>
> - [delegate-work-to-agent-sessions](#delegate-work-to-agent-sessions) Chosen now: [Subprocess Goal Runner](#delegate-work-to-agent-sessionssubprocess_goal_runner) (it is the one selected). [Agent-Protocol Runner Scenarios](../../../evaluation/components/deep_runner/impls/SPECS.md#delegate-work-to-agent-sessionsacp_runner) is a challenger at offline.
> - [edit-files-as-asked](#edit-files-as-asked) Chosen now: [Contained Backed-Up Writer](file_editing/SPECS.md#edit-files-as-askedfiles) (it is the one selected). [Scratch-Tree Boundary Check](../../../evaluation/components/write_files/impls/SPECS.md#edit-files-as-askedbounded_writer) is a challenger at offline.
> - [detect-a-stalled-run](#detect-a-stalled-run): Reads a run's live activity log and decides whether it should keep running or stop. Chosen now: [Live Model Reviewer Arm](#detect-a-stalled-runlive_reviewer) (it is the one selected). [Keyword and Threshold Rule Floor](#detect-a-stalled-runrule_floor) is a challenger at live.
> - [write-in-names](#write-in-names): The brief of every autopilot run states the rule (names, never ids). At the send boundary the tools that write for people (the quest mailer, the email draft filer, quest notes, tasks, asks and goals) check each text for record ids and machine header labels and, when one is found, refuse with the offending strings named so the writer replaces each with the record's own name. Ids inside a URL are links and pass. The text is never rewritten, since only the writer can name a record. Chosen now: [Id and Machine-Header Refusal](../../../evaluation/components/write_in_names/impls/SPECS.md#write-in-namesreadable_guard) (it is the one selected and the metric determines it best, 9 of 9 cases).
> - [quest-change-executor](#quest-change-executor): Plan the operation from the request, perform only the named operation through the writer, and read the final state back, including an experiment's trial period: a running experiment's held-fixed choices are not reopened before its reevaluation date (the tool refuses and the thought is set aside for the reevaluation), and a due reevaluation is asked for, never recorded unasked. Chosen now: [Operations of the Request Flow](#quest-change-executorrequest_flow) (it is the one selected).

### delegate-work-to-agent-sessions

<!-- esoi-base: name=8b8aaa0a tags=3619981d metric_ids=97dc23d4 implementations=999c43d9 interface_name=fc11a6ef selected=52bce275 authoritative_metric_id=5686cf23 adopts=400bfc69 -->

> Chosen now: [Subprocess Goal Runner](#delegate-work-to-agent-sessionssubprocess_goal_runner) (it is the one selected). [Agent-Protocol Runner Scenarios](../../../evaluation/components/deep_runner/impls/SPECS.md#delegate-work-to-agent-sessionsacp_runner) is a challenger at offline.
> - Ruled out: Goal Contract Rules Check, because: The old request loop is removed and the hub's request flow answers every turn and task. Last commit holding this code: fadee15a21e828bd4f9692a5184be5aca2207b3a

**Name:** Delegate work to agent sessions

**Approach:**

**Purpose:**

**Description:**

**Measures of success:**

**Milestones:**

**Tags:** [{"tag": "unattended", "risk_ids": []}]

**Metric ids:**
- [metric-run-deep-work](../../body/SPECS.md#metric-for-delegate-work-to-agent-sessions-run-deep-work)
- [metric-goal-met-by-evidence-and-coverage](../../body/SPECS.md#metric-for-delegate-work-to-agent-sessions-goal-met-by-evidence-and-coverage)
- [metric-harness-context-subagents-recursion-ranked](../../body/SPECS.md#metric-for-delegate-work-to-agent-sessions-harness-context-subagents-recursion-ranked)

**Implementations:**
- [goal_contract](#delegate-work-to-agent-sessionsgoal_contract) (Goal Contract Rules Check)
- [subprocess_runner](../../../evaluation/components/deep_runner/impls/SPECS.md#delegate-work-to-agent-sessionssubprocess_runner) (Subprocess Runner Scenarios)
- [acp_runner](../../../evaluation/components/deep_runner/impls/SPECS.md#delegate-work-to-agent-sessionsacp_runner) (Agent-Protocol Runner Scenarios)
- [fast_edit](#delegate-work-to-agent-sessionsfast_edit) (One-Call Fast File Editor)
- [mcp_write](#delegate-work-to-agent-sessionsmcp_write) (One-Call MCP Operation Runner)
- [lean_guarded](#delegate-work-to-agent-sessionslean_guarded) (Lean Guarded Launch of the Deep Worker)
- [subprocess_goal_runner](#delegate-work-to-agent-sessionssubprocess_goal_runner) (Subprocess Goal Runner)
- [acp](delegated_agent_sessions/SPECS.md#delegate-work-to-agent-sessionsacp) (Agent-Protocol Deep Runner)
- [hub_loop](delegated_agent_sessions/SPECS.md#delegate-work-to-agent-sessionshub_loop) (Hub's Own Tool Loop)
- [native_loop](delegated_agent_sessions/SPECS.md#delegate-work-to-agent-sessionsnative_loop) (Hub's Frame on the Model's Own Tool Loop)
- [solution_agents_loop](delegated_agent_sessions/SPECS.md#delegate-work-to-agent-sessionssolution_agents_loop) (Hub's Framed Session with Sub-Agents of the Task's Quest Solutions)

**Interface name:** DeepSessions;GoalIteration;MetricLedger;MetricMeter;SliceSource;StagedPlanRunner

**Selected:** [subprocess_goal_runner](#delegate-work-to-agent-sessionssubprocess_goal_runner) (Subprocess Goal Runner)

**Authoritative metric id:** [metric-run-deep-work](../../body/SPECS.md#metric-for-delegate-work-to-agent-sessions-run-deep-work)

**Adopts:** @hub/delegate-work-to-agent-sessions

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Out of scope:** text` to fill one): Out of scope, Limitations, Knowledge, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Operator, Specializes, Problem ids, Ideal ids, Selected by.

### edit-files-as-asked

<!-- esoi-base: name=23eec762 tags=1b390617 metric_ids=00d3d531 implementations=0c722edd interface_name=69fe871a selected=3d7db37d adopts=95fd1ba6 -->

> Chosen now: [Contained Backed-Up Writer](file_editing/SPECS.md#edit-files-as-askedfiles) (it is the one selected). [Scratch-Tree Boundary Check](../../../evaluation/components/write_files/impls/SPECS.md#edit-files-as-askedbounded_writer) is a challenger at offline.

**Name:** Edit files as asked

**Approach:**

**Purpose:**

**Description:**

**Measures of success:**

**Milestones:**

**Tags:** [{"tag": "irreversible", "risk_ids": []}]

**Metric ids:**
- [metric-write-files](../../body/SPECS.md#metric-for-edit-files-as-asked)

**Implementations:**
- [bounded_writer](../../../evaluation/components/write_files/impls/SPECS.md#edit-files-as-askedbounded_writer) (Scratch-Tree Boundary Check)
- [files](file_editing/SPECS.md#edit-files-as-askedfiles) (Contained Backed-Up Writer)

**Interface name:** FileWriting

**Selected:** [files](file_editing/SPECS.md#edit-files-as-askedfiles) (Contained Backed-Up Writer)

**Adopts:** @hub/edit-files-as-asked

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Out of scope:** text` to fill one): Out of scope, Limitations, Knowledge, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Operator, Specializes, Problem ids, Ideal ids, Authoritative metric id, Selected by.

### detect-a-stalled-run

<!-- esoi-base: name=7f6b4b91 approach=298560b5 purpose=09d3a964 description=0fd149ab out_of_scope=08a4c13f measures_of_success=35e97b96 milestones=99f81ddd knowledge=fd480f9e tags=3619981d parameters=96093fff inputs=9b2e4faa outputs=ba264efe effects=3d4bc140 usage_notes=e0c20d60 operator=7a97eddb problem_ids=2f53e786 ideal_ids=593d2407 metric_ids=d0f40b3f implementations=fd988ad9 interface_name=1ae859f2 selected=4b156c28 authoritative_metric_id=d0f40b3f milestones_sentence=1f01b504 -->

> Chosen now: [Live Model Reviewer Arm](#detect-a-stalled-runlive_reviewer) (it is the one selected). [Keyword and Threshold Rule Floor](#detect-a-stalled-runrule_floor) is a challenger at live.

**Name:** Detect a stalled run

**Approach:** Reads a run's live activity log and decides whether it should keep running or stop.

**Purpose:** Tells a stuck run from a slow one by reading its live activity, so stuck work stops and slow work finishes.

**Description:** A run is stopped only when it is truly stuck.

**Out of scope:** Stopping a run because it has taken a long time, and judging whether a run achieved its goal.

**Measures of success:** Verdicts match hand-labelled logs, with no false stops and few missed stops, and the unreadable-verdict case degrades to keep running.

**Milestones:**
- stop-continue-verdicts [metric=metric-detect-a-stalled-run@tier-4]
  - **Sentence:** Stop-or-continue verdicts match hand-labelled live logs with zero false stops at each re-score.

**Knowledge:** A wrong stop loses work that was about to land, so the reviewer fails open: any problem reaching or reading it means keep running. A quiet parent log while a subagent works is real work. Builds, tests and downloads look idle but are alive. A rule floor written with the cases in view is an optimistic ceiling for a rule, not a blind result.

**Tags:** [{"tag": "unattended", "risk_ids": []}]

**Parameters:** review_interval (review interval), review_model (review model), call_timeout (call timeout), prompt_template (the prompt template with elapsed time, idle time and log tail)

**Inputs:** run_signals (elapsed run time, time since the log last changed, and a tail of the session activity)

**Outputs:** verdict (a verdict of stop or keep running with a one-sentence reason), usage_limit_signal (a usage-limit signal when relevant)

**Effects:** review_call (one small model call per review for a model-based reviewer), worker_stop (the verdict triggers a stop of the worker)

**Usage notes:** Review periodically, skip the model when a subagent is plainly working, and treat an unreadable verdict as keep running. Re-score with held-out logs whenever the prompt changes.

**Operator:** the run reviewer (AI)

**Problem ids:**
- [prob-progress-unreadable](../../intelligence/mind/SPECS.md#prob-progress-unreadable) (Unreadable Work)

**Ideal ids:**
- [ideal-legible-progress](../../intelligence/mind/SPECS.md#ideal-legible-progress) (Legible Work)

**Metric ids:**
- [metric-detect-a-stalled-run](../../intelligence/critical_thinking/SPECS.md#metric-for-detect-a-stalled-run)

**Implementations:**
- [goal_runner](#detect-a-stalled-rungoal_runner) (Production Liveness Review in the Goal Runner)
- [live_reviewer](#detect-a-stalled-runlive_reviewer) (Live Model Reviewer Arm)
- [rule_floor](#detect-a-stalled-runrule_floor) (Keyword and Threshold Rule Floor)

**Interface name:** StallDetecting

**Selected:** [live_reviewer](#detect-a-stalled-runlive_reviewer) (Live Model Reviewer Arm)

**Authoritative metric id:** [metric-detect-a-stalled-run](../../intelligence/critical_thinking/SPECS.md#metric-for-detect-a-stalled-run)

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Limitations:** text` to fill one): Limitations, Application question, Specializes, Adopts, Selected by.

### write-in-names

<!-- esoi-base: name=122646bd approach=49327128 purpose=7ee71457 description=abd8023c out_of_scope=ac780e97 measures_of_success=41e6236c milestones=3af4499e tags=4f53cda1 parameters=a97137b2 inputs=78f019fb outputs=1f78d35a effects=52f98d1b usage_notes=85a6598a application_question=280ed370 problem_ids=4efe7481 ideal_ids=42d4a05b metric_ids=755e0d7c implementations=482788f6 selected=482788f6 authoritative_metric_id=755e0d7c milestones_sentence=e3033192 -->

> Chosen now: [Id and Machine-Header Refusal](../../../evaluation/components/write_in_names/impls/SPECS.md#write-in-namesreadable_guard) (it is the one selected and the metric determines it best, 9 of 9 cases).

**Name:** Write in names

**Approach:** The brief of every autopilot run states the rule (names, never ids). At the send boundary the tools that write for people (the quest mailer, the email draft filer, quest notes, tasks, asks and goals) check each text for record ids and machine header labels and, when one is found, refuse with the offending strings named so the writer replaces each with the record's own name. Ids inside a URL are links and pass. The text is never rewritten, since only the writer can name a record.

**Purpose:** Keep machine keys out of every email, task, note, goal and ask a person reads.

**Description:** What the AI writes for people carries names, never record ids or machine header lines.

**Out of scope:** Whether the wording is good (Response Quality); which records a message should mention; links that do not open.

**Measures of success:** On the written-down texts, every one holding an id or machine header is refused with each offender named once, and every readable text, links with ids included, passes.

**Milestones:**
- subject-its-variants [metric=metric-write-in-names@tier-3]
  - **Sentence:** The 2026-11-16 subject and its variants are refused offline and a clean text passes.

**Tags:** []

**Parameters:** hidden_machine_strings (the id shapes and machine header labels to keep out of text a person reads, defaults built in)

**Inputs:** write_texts (the texts one outward write would send)

**Outputs:** write_verdict (whether the write may go), machine_strings_found (the machine strings found)

**Effects:** refusal_before_send (none; a write that fails the check is refused before anything is sent)

**Usage notes:** A new id prefix or header label needs a case in the component and a pattern in readable_guard.py.

**Application question:** What codes or labels must never appear in what is sent to people?

**Problem ids:**
- [prob-unreadable-outward-text](#prob-unreadable-outward-text) (Unreadable Outward Text)

**Ideal ids:**
- [ideal-names-not-keys](#ideal-names-not-keys) (Names, Not Keys)

**Metric ids:**
- [metric-write-in-names](#metric-for-write-in-names)

**Implementations:**
- [readable_guard](../../../evaluation/components/write_in_names/impls/SPECS.md#write-in-namesreadable_guard) (Id and Machine-Header Refusal)

**Selected:** [readable_guard](../../../evaluation/components/write_in_names/impls/SPECS.md#write-in-namesreadable_guard) (Id and Machine-Header Refusal)

**Authoritative metric id:** [metric-write-in-names](#metric-for-write-in-names)

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Limitations:** text` to fill one): Limitations, Knowledge, Operator, Specializes, Interface name, Adopts, Selected by.

### quest-change-executor

<!-- esoi-base: name=102b9779 approach=472448a6 purpose=59e45fa8 description=6d8f0036 out_of_scope=72fe1a1b measures_of_success=e6222e15 milestones=89930fc1 knowledge=909e6852 tags=1b390617 parameters=373fe71c inputs=9fd32d3b outputs=c8f0a9a1 effects=f896e2d0 usage_notes=0036ccc0 application_question=f98358d4 problem_ids=9547fbbe ideal_ids=204e0a94 metric_ids=f170e568 implementations=d7c83a25 interface_name=65e9b55b selected=3f9b15bb authoritative_metric_id=c6705e5d milestones_sentence=c1d9bb16 selected_by=3a717e50 -->

> Chosen now: [Operations of the Request Flow](#quest-change-executorrequest_flow) (it is the one selected).
> - Ruled out: Planner-Only Orchestration, because: The old request loop is removed and the hub's request flow answers every turn and task. Last commit holding this code: fadee15a21e828bd4f9692a5184be5aca2207b3a

**Name:** Change a quest as asked, once

**Approach:** Plan the operation from the request, perform only the named operation through the writer, and read the final state back, including an experiment's trial period: a running experiment's held-fixed choices are not reopened before its reevaluation date (the tool refuses and the thought is set aside for the reevaluation), and a due reevaluation is asked for, never recorded unasked.

**Purpose:** Change a quest exactly as the person asked, once.

**Description:** A quest changes exactly as the person asked.

**Out of scope:** Whether a change needs the person's decision (Quest Decision Requests); which data to read (Quest Context).

**Measures of success:** The final state of the quest matches the request on scripted cases: everything asked, nothing else, once.

**Milestones:**
- quest-records-ambiguous
  - **Sentence:** Quest records, ambiguous messages and unconfirmed deletes are scored on final-state cases.

**Knowledge:** Owner feedback, said 2 times (2026-10-01, 2026-10-09): a quest field is changed only through a specific tool for that field, which gives the AI the instructions for that field, and never through generated code;Owner feedback, said once (2026-10-05): a task the AI creates runs the same model call that fills in the other details as a task created directly

**Tags:** [{"tag": "irreversible", "risk_ids": []}]

**Parameters:** allowed_operations (the operations the writer allows)

**Inputs:** change_request (a request that asks for a change to a quest)

**Outputs:** change_and_state (the change made and the state read back)

**Effects:** quest_writes (writes to the person's quest through the Quest client or an allowlisted tool server)

**Usage notes:** A change that needs the person goes to Quest Decision Requests first.

**Application question:** What kinds of change may your assistant make to your quest?

**Problem ids:**
- [prob-unrequested-or-partial-changes](#prob-unrequested-or-partial-changes) (Unrequested Or Partial Changes)
- [prob-habit-weekdays-ignored](../../body/SPECS.md#prob-habit-weekdays-ignored) (Habit Weekdays Ignored By The Frequency Word)

**Ideal ids:**
- [ideal-exact-change](#ideal-exact-change) (Exact Change)

**Metric ids:**
- [metric-operate-a-quest](../../body/SPECS.md#metric-for-change-a-quest-as-asked-once-operate-a-quest)
- [metric-write-through-mcp](../../body/SPECS.md#metric-for-change-a-quest-as-asked-once-write-through-mcp)

**Implementations:**
- [direct_tool_call](../../../evaluation/components/quest_ops/impls/SPECS.md#quest-change-executordirect_tool_call) (Direct Tool-Call Ablation)
- [allowlist_writer](../../../evaluation/components/write_through_mcp/impls/SPECS.md#quest-change-executorallowlist_writer) (Fake-Client Allowlist Check)
- [request_flow](#quest-change-executorrequest_flow) (Operations of the Request Flow)
- [qar_orchestrator](#quest-change-executorqar_orchestrator) (Planner-Only Orchestration)

**Interface name:** QuestOperating;OperationWriter

**Selected:** [request_flow](#quest-change-executorrequest_flow) (Operations of the Request Flow)

**Authoritative metric id:** [metric-operate-a-quest](../../body/SPECS.md#metric-for-change-a-quest-as-asked-once-operate-a-quest)

**Selected by:** set 2026-12-25 by ai (esoi specs set)

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Limitations:** text` to fill one): Limitations, Operator, Specializes, Adopts.

## Implementations

### delegate-work-to-agent-sessions:fast_edit

<!-- esoi-base: name=3f58a98d description=00027df2 advantages=71da43d8 disadvantages=87556d8f artifacts=b9f50470 solution_id=c8049d22 uses_solution_ids=61eb08a5 -->

**Name:** One-Call Fast File Editor

**Description:** Hands the model the context already gathered plus the current content of candidate files, asks for the edit in one call, and applies it in process through the file writer. It can touch only files already in context, does nothing when no candidate is found, and retries once with a diagnostic if a search block fails to match.

**Advantages:** Roughly one round trip instead of an agent session, no startup, and a strict blast radius, with escalation as the safe default.

**Disadvantages:** Limited to bounded edits to known files, and a weak edit relies on the goal loop's verifier to notice and escalate.

**Artifacts:**
- [quest_ai_runner/body/configuration/config_resolvers.py](../../body/configuration/config_resolvers.py)

**Solution id:** [delegate-work-to-agent-sessions](#delegate-work-to-agent-sessions) (Delegate work to agent sessions)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Archived.

### delegate-work-to-agent-sessions:mcp_write

<!-- esoi-base: name=f51c1f7a description=e925ae50 advantages=622db5d1 disadvantages=51a6c1c5 artifacts=b9f50470 solution_id=c8049d22 uses_solution_ids=61eb08a5 -->

**Name:** One-Call MCP Operation Runner

**Description:** Mirrors the fast editor for named operations: with forced structured output the model picks at most one writable operation from the writer's own catalogue and its arguments, the writer executes it, and a decline falls through to the next rung. It is reachable only through the deep ladder.

**Advantages:** Cheap single call for a governed mutation, and an explicit decline value keeps it from guessing.

**Disadvantages:** Can do only one operation and only those allow-listed, so multi-step or unlisted work escalates.

**Artifacts:**
- [quest_ai_runner/body/configuration/config_resolvers.py](../../body/configuration/config_resolvers.py)

**Solution id:** [delegate-work-to-agent-sessions](#delegate-work-to-agent-sessions) (Delegate work to agent sessions)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Archived.

### delegate-work-to-agent-sessions:lean_guarded

<!-- esoi-base: name=c1d740b9 description=b89cec2f advantages=06b2678c disadvantages=640a6017 artifacts=39b7be88 solution_id=c8049d22 uses_solution_ids=61eb08a5 -->

**Name:** Lean Guarded Launch of the Deep Worker

**Description:** The deep worker launched with the lean flags the chat provider already uses: only the built-in tools a worker needs (shell, file read, write and edit, find, search, web), the user settings kept so its write and delete guard hooks and model overrides still load, no ambient MCP servers, and the per-machine prompt sections moved out of the cached prefix. Selected by naming the profile in the environment (QAR_DEEP_LAUNCH_PROFILE); with the name unset the launch is exactly today's.

**Advantages:** On one small file-and-command task, 57 to 60 percent less cost and about 60 percent fewer prompt tokens than today's launch with the same model, the same result and the same wall time, with the same hook guards. Same engine, same subscription, the prompt and environment byte for byte the same.

**Disadvantages:** Measured on one task, two runs per arm, in a directory with no project context files, so the saving on a real goal is unmeasured. Drops the subagent, skill and notebook tools and the listing of installed skills, so work that relies on them fails until the profile is off; ambient MCP servers are not loaded.

**Artifacts:**
- [quest_ai_runner/body/configuration/deep_launch.py](../../body/configuration/deep_launch.py)

**Solution id:** [delegate-work-to-agent-sessions](#delegate-work-to-agent-sessions) (Delegate work to agent sessions)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Archived.

### delegate-work-to-agent-sessions:subprocess_goal_runner

<!-- esoi-base: name=b7a69a7a description=ab897589 advantages=ad7962f7 disadvantages=c68d6f31 artifacts=e868f08f solution_id=c8049d22 uses_solution_ids=61eb08a5 -->

**Name:** Subprocess Goal Runner

**Description:** Wraps any worker with the goal contract (composing the goal and brief, enforcing the turn bound, reading met versus limit) and is the hub's reference worker that spawns headless Claude Code with a goal directive. Working directory, binary, model and preamble are configuration, and a periodic liveness review can stop a stalled run.

**Advantages:** Full autonomy for open-ended work, the simplest way to run, and the common contract keeps outcomes uniform. Selected because: config_resolvers.resolve_deep_runner_ladder

**Disadvantages:** A fresh process per attempt throws away gathered context and is slow and costly for small edits. Nothing can reach it mid-run, so new user input only lands on the next attempt (the stream_json runner is the alternative that can be steered).

**Artifacts:**
- [quest_ai_runner/world/tools/delegated_agent_sessions/deep_runners.py](delegated_agent_sessions/deep_runners.py)

**Solution id:** [delegate-work-to-agent-sessions](#delegate-work-to-agent-sessions) (Delegate work to agent sessions)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Archived.

### quest-change-executor:qar_orchestrator

<!-- esoi-base: name=d9249b87 description=bf0e4aa1 advantages=d018ad8c disadvantages=545f892d artifacts=1a824bfd solution_id=f8318473 uses_solution_ids=9bff2697 archived=52c5216b -->

**Name:** Planner-Only Orchestration

**Description:** The whole brain handles the turn: the planner decides, the tool runs through the registry and a reply is composed, with the deep runner disabled so deep requests come back unexecuted. A fresh orchestrator and scratch corpus are built per case so no case sees another's turns.

**Advantages:** Every message gets the full planning treatment, including reads, confirms and clarifies, so it is the most capable path and the reference for quality.

**Disadvantages:** Pays for a planning call even on a plain create. Simple requests take more turns and tokens than they need.

**Artifacts:**
- [quest_ai_runner/body/area_body.py](../../body/area_body.py)

**Solution id:** [quest-change-executor](#quest-change-executor) (Change a quest as asked, once)

**Uses solution ids:**
- [call-a-vendors-model](../model_plumbing/SPECS.md#call-a-vendors-model) (Call a vendor's model)
- [quest-body](../../SPECS.md#quest-body) (Declare what Quest holds and can do)
- @esoi/evolve-python-code

**Archived:** 2026-12-25: retired; The old request loop is removed and the hub's request flow answers every turn and task. Last commit holding this code: fadee15a21e828bd4f9692a5184be5aca2207b3a

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.

### detect-a-stalled-run:goal_runner

<!-- esoi-base: name=e795d78d description=cf8b7d05 advantages=016fc4a6 disadvantages=66212156 artifacts=e868f08f solution_id=167777f2 uses_solution_ids=61eb08a5 -->

**Name:** Production Liveness Review in the Goal Runner

**Description:** The runner's liveness check: it first detects a usage limit from the session file, skips the model when a subagent is in flight, then sends the review prompt with elapsed time, idle time and log tail to a one-shot command-line model call and parses the verdict. Any failure to reach or read the reviewer means keep running.

**Advantages:** Judges the situation rather than matching words, and fails open so work is protected.

**Disadvantages:** Each review costs a model call and depends on the command-line tool being present, and its judgement can vary between runs.

**Artifacts:**
- [quest_ai_runner/world/tools/delegated_agent_sessions/deep_runners.py](delegated_agent_sessions/deep_runners.py)

**Solution id:** [detect-a-stalled-run](#detect-a-stalled-run) (Detect a stalled run)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Archived.

### detect-a-stalled-run:live_reviewer

<!-- esoi-base: name=d9e36394 description=6dde2fd0 advantages=9bba7c90 disadvantages=200610bf artifacts=840b4ae4 solution_id=167777f2 uses_solution_ids=61eb08a5 -->

**Name:** Live Model Reviewer Arm

**Description:** Fills the production review prompt exactly as the runner does, sends it through the same one-shot call and reads it with the production parser, scored against hand-labelled logs. It needs the command-line tool and a small call per log.

**Advantages:** Measures the shipped reviewer itself, including its prompt and parser, with false stops counted separately. Selected because: core/goal_runner.py SubprocessGoalRunner._review_liveness (the review prompt and parser, run through claude -p at the review model)

**Disadvantages:** Costs model calls, cannot run where the tool is absent, and the labelled set is small without held-out real-run logs.

**Artifacts:**
- [quest_ai_runner/intelligence/critical_thinking/area.py](../../intelligence/critical_thinking/area.py)

**Solution id:** [detect-a-stalled-run](#detect-a-stalled-run) (Detect a stalled run)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Archived.

### detect-a-stalled-run:rule_floor

<!-- esoi-base: name=853a7442 description=09bb9694 advantages=b491d2a3 disadvantages=ccdc7f0c artifacts=6095bd48 solution_id=167777f2 uses_solution_ids=61eb08a5 -->

**Name:** Keyword and Threshold Rule Floor

**Description:** A baseline decides from fixed signals: stop on a named usage or credit limit, on text saying the worker is blocked on a person, on the same command repeated, or on a long idle with no sign of a machine at work. Everything else keeps running.

**Advantages:** Free, instant and explainable, and a fair floor a model reviewer must match.

**Disadvantages:** Written with the cases in view, so its score is optimistic, and keyword lists miss new phrasings and cannot read an unfamiliar log. Idle thresholds are blunt.

**Artifacts:**
- [evaluation/components/deep_review/impls/rule_floor.py](../../../evaluation/components/deep_review/impls/rule_floor.py)

**Solution id:** [detect-a-stalled-run](#detect-a-stalled-run) (Detect a stalled run)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Archived.

### quest-change-executor:request_flow

<!-- esoi-base: name=12b9756a description=e9395f25 advantages=2f7e35f8 disadvantages=d8f8cab8 artifacts=1a824bfd solution_id=f8318473 -->

**Name:** Operations of the Request Flow

**Description:** A change asked for is one of the operations the request flow's one worker may call: it carries the person's own words, is judged when it needs to be, and is answered by its receipt.

**Advantages:** A plain change costs one model call; reads and the change share one conversation.

**Disadvantages:** Not measured on the metric of operate-a-quest yet.

**Artifacts:**
- [quest_ai_runner/body/area_body.py](../../body/area_body.py)

**Solution id:** [quest-change-executor](#quest-change-executor) (Change a quest as asked, once)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids, Archived.

### delegate-work-to-agent-sessions:goal_contract

<!-- esoi-base: name=126455bc description=3287aef6 advantages=1aa9429b disadvantages=c6c221fc solution_id=c8049d22 uses_solution_ids=61eb08a5 archived=52c5216b -->

**Name:** Goal Contract Rules Check

**Description:** Calls the deterministic rules of the done-standard directly: review parsing, liveness helpers, escalation, resume and envelope markers, prompt composition, met-versus-limit normalisation, and the orchestrator goal loop with a scripted runner and verifier, with the environment pinned.

**Advantages:** Covers the logic every runner shares, with no model calls and no worker started.

**Disadvantages:** Tests the contract, not any worker's ability to do the job, and relies on scripted runners that follow the cases.

**Solution id:** [delegate-work-to-agent-sessions](#delegate-work-to-agent-sessions) (Delegate work to agent sessions)

**Uses solution ids:**
- @esoi/evolve-python-code

**Archived:** 2026-12-25: retired; The old request loop is removed and the hub's request flow answers every turn and task. Last commit holding this code: fadee15a21e828bd4f9692a5184be5aca2207b3a

> Not filled in (add a line such as `**Artifacts:** text` to fill one): Artifacts, Sub intent.

## Metrics

### Metric for Write in names

<!-- esoi-base: purpose=25182a17 cascading_conditionals=2b4e5f28 formula=99ce181c cascading_conditionals_when=ffa122d7 solution_ids=4e2c225d measuring_solution_ids=ef3edf3e ideal_ids=42d4a05b command=81e0508b parent_metric_ids=95f0295e -->

**Metric id:** metric-write-in-names · **Measures:** [write-in-names](#write-in-names)

**Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness))
> - **scripted-check** ([scripted-check](../../self/measuring_methods/SPECS.md#scripted-check))

**Purpose:** The pass rate, passed cases out of cases run, of the live implementation on the rule's cases, recorded as a row of the results file pinned to the commit and the cases hash; a rule holds or does not, so the implementations are never ranked. Cannot see: No case checks that a name written in place of an id is the right one.

**Cascading conditionals:**
- idea [kind=idea | scale=default | tier=1]
  - **When:** a new alternative is described: rate its description on the five questions of the scale before it is built
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When:** the readable_guard offline arm of write_in_names runs the whole case set with no model call
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When:** a single real case runs end to end and is hand-read: esoi run write_in_names --impl readable_guard --only WN-001 --max-calls 0

**Solution ids:**
- [write-in-names](#write-in-names) (Write in names)

**Measuring solution ids:**
- [measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)
- [scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)

**Ideal ids:**
- [ideal-names-not-keys](#ideal-names-not-keys) (Names, Not Keys)

**Command:** esoi run write_in_names --impl readable_guard

**Parent metric ids:**
- [metric-quest-world](../SPECS.md#metric-for-fence-what-the-assistant-reaches-and-changes)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Expiration, Parameters.
