# Specifications of critical_thinking

**Critical Thinking**
*Generated from the CSV files in this folder by `esoi check --write-docs` (or `esoi specs pages`). You may edit the fields below, here on GitHub or in an editor: write each field as `**Name**: text`, a list as bullets, a new specification as a `### new` heading with its fields under the kind it belongs to. A field written by a person carries `[human]` inside its bold name (generated; leave it as it is). Then run `esoi specs apply`, which writes your changes into the CSV files; `esoi check` reports a page with changes not yet applied. Lines that start with `>` are generated and are not read back.*

**Go to**: [Overview of this folder](README.md) · Parent intent: [Intelligence](../SPECS.md#intelligence)

## Intent

### critical_thinking

<!-- esoi-base: name=d0b1fa4e vision_statement=19690fe0 implements=4a87aa2f opportunities=33765db2 uses_solution_ids=5ef27e9f artifacts=840b4ae4 description=7e7fb985 advantages=540c6e86 disadvantages=d1dbe2b8 solution_coherence=fab51487 -->

**Name**: Critical Thinking

**Vision statement**: The AI checks its work against what success means for the person.

**Implements**: [critical-thinking](../SPECS.md#critical-thinking) (Critical Thinking)

**Opportunities**: A deep run can be held to the metric that serves its goal, and so can every other request, which is wider than the parent solution asks. That opens questions of its own: slicing the specification a task concerns before the run and writing back what the run learned, choosing the records an input concerns by lexical, vector and gated search, settling a narrow question with one guarded model call and a safe default, stopping unverified links and recognising repeated requests, telling a stuck run from a slow one, drafting a metric for a task that has none, and keeping background work to the days, hours and budget a person set.

**Uses solution ids**:
- [context-retriever](../subconscious/context_retriever/SPECS.md#context-retriever) (Context Retriever)
- [guidance](../higher_mind/objectives/SPECS.md#guidance) (Guidance)
- [delegated-agent-sessions](../../world/tools/SPECS.md#delegated-agent-sessions) (Delegated Agent Sessions)
- [quest-autopilot](../SPECS.md#quest-autopilot) (Quest Autopilot)

**Artifacts**:
- [quest_ai_runner/intelligence/critical_thinking/area.py](area.py)

**Description**: Around every deep goal the slice is found, the metric is read before and after by the runner's meters, rows go to the ledger, and a changed run with nothing on record is asked once and otherwise marked missing; chat turns and in-process work are not covered.

**Advantages**: Built and shown in the terminal and the host's chat; decided from the ledger, never from words.

**Disadvantages**: Covers only deep runs; nothing acts on a regression or a missing metric; no metric is proposed when none applies.

**Solution coherence**: Critical Thinking holds a request to a measure. Metric Translation turns the request into a metric with a target. A Run Applies ESOI finds the specifications the request concerns and works to them. ESOI Application edits the ESOI records when a change to them is proposed. Goal Completion judges whether the goal was met and not merely claimed. Response Quality guards what a reply says against what is known.

> Not filled in (add a line such as `**Solution diagram**: text` to fill one): Solution diagram.

## Solutions

> **Solutions of this intent at a glance** (generated)
>
> - [run-applies-esoi](#run-applies-esoi): Carry the ESOI method in the deep run's standing instructions, put the slice of the specification the goal serves (its next milestone and the metric that measures it) into the brief, and have the runner read that metric before and after the work and write both readings to the run's record. The solution and metric a task's result names are those of the specification of the task's own quest (its solutions are listed in the brief): the AI system's own records (Quest AI Runner's and the hub library's) are refused for a task unless that quest's specification holds them, by the tool and again when the run's payload is built (task_metric_scope), and a task whose quest has no fitting solution adds one to that specification or reports no metric with a reason. Chosen now: [Slice before and write-back after](#run-applies-esoislice-and-writeback) (it is the one selected).
> - [esoi-application](#esoi-application) Chosen now: [Edit a quest's specification in Quest](#esoi-applicationquest_spec_records) (it is the one selected).
> - [metric-translation](#metric-translation) Chosen now: [Capped model draft per task (today)](#metric-translationcapped_model_draft) (it is the one selected and the metric determines it best, 10 of 10 cases).
> - [goal-completion](#goal-completion) Chosen now: [Production judges under a scripted provider](#goal-completionqar_judges) (it is the one selected and the metric determines it best, 61 of 61 cases).
> - [response-quality](#response-quality) Chosen now: [Production guard engines under test](#response-qualityqar_guards) (it is the one selected and the metric determines it best, 54 of 54 cases).
> - [decision-check](#decision-check) No implementation is selected yet.

### run-applies-esoi

<!-- esoi-base: name=463322f4 description=ec5dc095 purpose=1494d50c approach=efceccbc out_of_scope=a3923f43 measures_of_success=2b0b9b9b milestones=ac550423 parameters=a315c783 inputs=224fb938 outputs=dccf6259 effects=4639fdf7 usage_notes=e76bd3b9 application_question=ed912072 metric_ids=a1b9ca9e implementations=365dae1b interface_name=d9cb9310 selected=3fd6fbe0 authoritative_metric_id=95f5d7b7 delegates_to=7a4d47e3 milestones_sentence=425dc43a -->

> Chosen now: [Slice before and write-back after](#run-applies-esoislice-and-writeback) (it is the one selected).

**Name**: A Run Applies ESOI

**Description**: A deep run follows the specification of what it works on, and leaves its metric result before and after.

**Purpose**: A deep run applies ESOI behaviour: it carries the method in its standing instructions, is shown the slice of the specification its goal serves before the task, and has its metric read before and after and written to the run's record.

**Approach**: Carry the ESOI method in the deep run's standing instructions, put the slice of the specification the goal serves (its next milestone and the metric that measures it) into the brief, and have the runner read that metric before and after the work and write both readings to the run's record. The solution and metric a task's result names are those of the specification of the task's own quest (its solutions are listed in the brief): the AI system's own records (Quest AI Runner's and the hub library's) are refused for a task unless that quest's specification holds them, by the tool and again when the run's payload is built (task_metric_scope), and a task whose quest has no fitting solution adds one to that specification or reports no metric with a reason.

**Out of scope**: Editing ESOI records (adding or changing a record or field), and the mechanics of reading a metric's value or drafting a metric for a task that has none.

**Measures of success**: Replayed tasks pass the done verifier on the first attempt, runs that change something leave a durable attributed record of the before and after reading, and the principles in the instructions are followed in replies. Standing conditions: a repository without records or a goal with no working folder gets no slice and the run waits for nothing.

**Milestones**:
- deep-run-s
  - **Sentence**: Every deep run's metric result before and after is recorded by code (selected by direction, 2026-10-21).
- replayed-tasks-accepted
  - **Sentence**: Replayed tasks are accepted on the first attempt at least as often as without the slice (task_replay).

**Parameters**: The arm, the meters that read a metric (QAR_METRIC_METERS), and the bound on a reading.

**Inputs**: The goal text and the working folder of the run.

**Outputs**: A slice of the specification for the brief, or none, and the before and after readings.

**Effects**: Runs the meters around a deep goal and appends the readings to the metric ledger; no model call of its own.

**Usage notes**: Distinct from esoi-application (the hub's job: apply a proposed edit to ESOI records), from metric-translation (turns a request into a metric with a target and reads it) and from goal-completion (judges whether a decision or goal is done): this one is only how a run behaves around its own goal. A lane turns the code's part off with ESOI_SELECT_QUEST_AI_RUNNER_ITERATE_BY_SPEC=generic-doctrine.

**Application question**: What goal should the run work on, in what folder, and what measure should it read before and after?

**Metric ids**:
- [metric-iterate-by-spec](#metric-iterate-by-spec)
- [metric-track-runs-on-records](#metric-track-runs-on-records)
- [metric-behave-by-esoi](../../self/integrity/SPECS.md#metric-behave-by-esoi)

**Implementations**:
- [generic-doctrine](#run-applies-esoigeneric-doctrine) (Generic method in the standing instructions)
- [slice-only](#run-applies-esoislice-only) (Slice of the specification before the task)
- [slice-and-writeback](#run-applies-esoislice-and-writeback) (Slice before and write-back after)
- [writeback-on-the-record](#run-applies-esoiwriteback-on-the-record) (Slice before and write-back onto each record (planned))
- [insitu_standing_instructions](#run-applies-esoiinsitu_standing_instructions) (Shipped deep-run prompt with standing instructions)
- [insitu_plain](#run-applies-esoiinsitu_plain) (In-situ prompt without the instruction layer)
- [standing_instructions](#run-applies-esoistanding_instructions) (Chat-completion ablation with instructions)
- [plain](#run-applies-esoiplain) (Chat-completion baseline without instructions)

**Interface name**: GoalIteration

**Selected**: [slice-and-writeback](#run-applies-esoislice-and-writeback) (Slice before and write-back after)

**Authoritative metric id**: [metric-iterate-by-spec](#metric-iterate-by-spec)

**Delegates to**:
- [esoi-application](#esoi-application) (ESOI Application)
- [metric-translation](#metric-translation) (Metric Translation)
- [goal-completion](#goal-completion) (Goal Completion)

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations**: text`.

> Not filled in (add a line such as `**Knowledge**: text` to fill one): Knowledge, Tags, Problem ids, Ideal ids, Change driver, Adopts, Specializes.

### esoi-application

<!-- esoi-base: name=eabd5794 implementations=d0aba70a interface_name=bdc78ab4 selected=64e4325d authoritative_metric_id=f8f761a8 adopts=c41f81b7 -->

> Chosen now: [Edit a quest's specification in Quest](#esoi-applicationquest_spec_records) (it is the one selected).

**Name**: ESOI Application

**Description**:

**Purpose**:

**Approach**:

**Measures of success**:

**Milestones**:

**Implementations**:
- [quest_spec_records](#esoi-applicationquest_spec_records) (Edit a quest's specification in Quest)
- [metric_source](#esoi-applicationmetric_source) (Read a metric's current value from its named source)
- [derived_flag](#esoi-applicationderived_flag) (Skip a quest's own rows by the wire derived flag)

**Interface name**: RecordsEditing

**Selected**: [quest_spec_records](#esoi-applicationquest_spec_records) (Edit a quest's specification in Quest)

**Authoritative metric id**: [metric-work-esoi-application](esoi_application/SPECS.md#metric-work-esoi-application)

**Adopts**: @hub/esoi-application

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations**: text`.

> Not filled in (add a line such as `**Out of scope**: text` to fill one): Out of scope, Knowledge, Tags, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Problem ids, Ideal ids, Metric ids, Change driver, Delegates to, Specializes.

### metric-translation

<!-- esoi-base: name=89558661 metric_ids=1c3bc8ba implementations=9b97d436 interface_name=e58b5635 selected=6457dc65 adopts=74017031 -->

> Chosen now: [Capped model draft per task (today)](#metric-translationcapped_model_draft) (it is the one selected and the metric determines it best, 10 of 10 cases).

**Name**: Metric Translation

**Description**:

**Purpose**:

**Approach**:

**Measures of success**:

**Milestones**:

**Metric ids**:
- [metric-draft-a-metric](#metric-draft-a-metric)

**Implementations**:
- [capped_model_draft](#metric-translationcapped_model_draft) (Capped model draft per task (today))
- [ask_owner](#metric-translationask_owner) (Ask the owner to write it (floor, proposed))

**Interface name**: MetricDrafting

**Selected**: [capped_model_draft](#metric-translationcapped_model_draft) (Capped model draft per task (today))

**Adopts**: @hub/metric-translation

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations**: text`.

> Not filled in (add a line such as `**Out of scope**: text` to fill one): Out of scope, Knowledge, Tags, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Problem ids, Ideal ids, Authoritative metric id, Change driver, Delegates to, Specializes.

### goal-completion

<!-- esoi-base: name=3f742d21 metric_ids=f2818347 implementations=0a05c322 interface_name=065e0f99 selected=f498efc7 adopts=0cf616dc -->

> Chosen now: [Production judges under a scripted provider](#goal-completionqar_judges) (it is the one selected and the metric determines it best, 61 of 61 cases).

**Name**: Goal Completion

**Description**:

**Purpose**:

**Approach**:

**Measures of success**:

**Milestones**:

**Metric ids**:
- [metric-judge-a-decision](#metric-judge-a-decision)

**Implementations**:
- [qar_judges](#goal-completionqar_judges) (Production judges under a scripted provider)
- [no_call_floor](#goal-completionno_call_floor) (No-call floor of the quest ranker and reach judge)
- [live_judges](#goal-completionlive_judges) (Live quest ranker and reach judge on a small model)

**Interface name**: DecisionJudging

**Selected**: [qar_judges](#goal-completionqar_judges) (Production judges under a scripted provider)

**Adopts**: @hub/goal-completion

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations**: text`.

> Not filled in (add a line such as `**Out of scope**: text` to fill one): Out of scope, Knowledge, Tags, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Problem ids, Ideal ids, Authoritative metric id, Change driver, Delegates to, Specializes.

### response-quality

<!-- esoi-base: name=d76061a6 knowledge=ac1812db metric_ids=17e16786 implementations=ec6b107c interface_name=1440da8a selected=a1e6a4ef authoritative_metric_id=094481a2 adopts=6405cbab -->

> Chosen now: [Production guard engines under test](#response-qualityqar_guards) (it is the one selected and the metric determines it best, 54 of 54 cases).

**Name**: Response Quality

**Description**:

**Purpose**:

**Approach**:

**Measures of success**:

**Milestones**:

**Knowledge**: 2026-12-15, measured on real-shaped cases and read by a person: a reply cut a true due date because the date check counted the 50 and 10 inside a quest's own name (Sub-50 10K) as readings the date was carried from; numbers inside names the evidence holds are not figures. A question about one named thing (a supplier, a purchase) answered through the quest-wide status snapshot got the quest's counts and the next goal of another part of it; it is answered from only the goals it is about. A how-does-it-stand sentence written from goals alone ignored the quest's state and notes in context; the sentence is now given them. Detail-read gate read the notes of tool names listed like quests. A conditional order whose condition is false (add a goal if over the cap) must be declared act_declined, else the act-without-write gate replans it as tool steps and the planner hunts for entries the context already holds (the run spent many more model calls than the context needed, and now spends far fewer). 2026-12-15 (later, read by a person on production-shaped cases): a request for one day's plan (the analyser's plans_one_day, beside plans_period) is answered from today alone with a one-day directive, no counts line and no week layout, with assumptions in one short sentence after the plan, since a week-shaped snapshot spread a day's blocks over several days and opened with a status line; clock times in a plan are its own proposal and need no source; an order's reply (user_intent act) is held to the settled standard whatever default-like shape the planner named (brief, readback), since a brief shape let a write turn add unasked next-up lines about other goals; an empty schedule read says nothing is scheduled (the end-to-end world now answers get_schedule in production's shape, so the placeholder that made the reply say the lookup returned nothing is gone); the detail-read gate no longer reads a practiced operation's name (place_goal_at_time) as a quest, which cost two planner steps and lost the plan shape on every plan turn.

**Metric ids**:
- [metric-guard-a-reply](#metric-guard-a-reply)
- [metric-judge-esoi-behavior](../../self/integrity/SPECS.md#metric-judge-esoi-behavior)

**Implementations**:
- [qar_guards](#response-qualityqar_guards) (Production guard engines under test)
- [model_judge](#response-qualitymodel_judge) (Rubric-based model judge)
- [regex_only](#response-qualityregex_only) (Regex-check floor)

**Interface name**: ReplyGuarding

**Selected**: [qar_guards](#response-qualityqar_guards) (Production guard engines under test)

**Authoritative metric id**: [metric-guard-a-reply](#metric-guard-a-reply)

**Adopts**: @hub/response-quality

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations**: text`.

> Not filled in (add a line such as `**Out of scope**: text` to fill one): Out of scope, Tags, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Problem ids, Ideal ids, Change driver, Delegates to, Specializes.

### decision-check

<!-- esoi-base: name=c4b2d0f4 implementations=2ea904a5 adopts=493ba633 -->

> No implementation is selected yet.

**Name**: Decision Check

**Description**:

**Purpose**:

**Approach**:

**Measures of success**:

**Milestones**:

**Implementations**:
- [chat_reply_views](#decision-checkchat_reply_views) (Chat reply held to the turn's reads and executed actions)

**Adopts**: @hub/decision-check

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations**: text`.

> Not filled in (add a line such as `**Out of scope**: text` to fill one): Out of scope, Knowledge, Tags, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Problem ids, Ideal ids, Metric ids, Interface name, Selected, Authoritative metric id, Change driver, Delegates to, Specializes.

## Implementations

### goal-completion:qar_judges

<!-- esoi-base: solution_id=e13f72c0 name=42e337ed description=fc210141 advantages=120931fb disadvantages=9a8570b3 artifacts=840b4ae4 -->

**Solution id**: [goal-completion](#goal-completion) (Goal Completion)

**Name**: Production judges under a scripted provider

**Description**: Calls the real overseer, reach-judge parser and block builder, quest ranker and sufficiency helpers with a scripted provider that returns fixed output or raises, so only the deterministic halves are exercised.

**Advantages**: Fast, free and exact on the parts that must never fail, with failure injection. Selected because: core/reach_judge.py, core/quest_judge.py, core/overseer.py, core/sufficiency.py wired by core/orchestrator_judges.py

**Disadvantages**: Compared against a trusting baseline only, and it says nothing about what the real models decide.

**Artifacts**:
- [quest_ai_runner/intelligence/critical_thinking/area.py](area.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### response-quality:qar_guards

<!-- esoi-base: solution_id=8f52b97e name=eacb6e6b description=ccd1ab6a advantages=389e80c0 disadvantages=c555b795 artifacts=840b4ae4 -->

**Solution id**: [response-quality](#response-quality) (Response Quality)

**Name**: Production guard engines under test

**Description**: Calls the real link guard with a fake fetch table, link extraction, an in-memory recipe store and the pure anticipation functions directly, with no model or network.

**Advantages**: Deterministic and fast, and covers all three guards with the real code. Selected because: core/link_guard.py (build_link_guard), core/recipes.py, core/anticipation.py wired by config

**Disadvantages**: Does not show live behaviour of replay through a real model or real network noise, which other solutions own.

**Artifacts**:
- [quest_ai_runner/intelligence/critical_thinking/area.py](area.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### run-applies-esoi:generic-doctrine

<!-- esoi-base: solution_id=cddc0e40 name=5bd43580 description=3b73f98c advantages=3d2643d5 disadvantages=88da4314 artifacts=5e7446e2 -->

**Solution id**: [run-applies-esoi](#run-applies-esoi) (A Run Applies ESOI)

**Name**: Generic method in the standing instructions

**Description**: Every deep run carries the same principles as required standing instructions, whatever the task serves.

**Advantages**: Carries the author's principles into every run with nothing to build.

**Disadvantages**: Large, and says nothing about the problem, ideal or metric the task serves.

**Artifacts**:
- [quest_ai_runner/intelligence/critical_thinking/goal_iteration.py](goal_iteration.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### run-applies-esoi:slice-only

<!-- esoi-base: solution_id=cddc0e40 name=1e558807 description=a4346efb advantages=eaf1a104 disadvantages=39bd1d22 artifacts=5e7446e2 -->

**Solution id**: [run-applies-esoi](#run-applies-esoi) (A Run Applies ESOI)

**Name**: Slice of the specification before the task

**Description**: The brief gets the slice for the quest or solution the task serves, with the standing instructions kept short.

**Advantages**: Specific to the task and small.

**Disadvantages**: Needs a source for the slice for each kind of specification; built for a repository's ESOI records only.

**Artifacts**:
- [quest_ai_runner/intelligence/critical_thinking/goal_iteration.py](goal_iteration.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### run-applies-esoi:slice-and-writeback

<!-- esoi-base: solution_id=cddc0e40 name=af960471 description=5a702f98 advantages=aeb2f431 disadvantages=efa7d816 artifacts=5e7446e2 -->

**Solution id**: [run-applies-esoi](#run-applies-esoi) (A Run Applies ESOI)

**Name**: Slice before and write-back after

**Description**: The slice before the task, and the runner reads the metric before and after the work and writes the readings to the run's metric ledger, beside any result the worker records. The readings go to a per-run file of readings in a temporary folder (the metric ledger of docs/explanation/metric-results.md, core/metric_results.py) and onto the task report; a card's usage_count and last_outcome are set by FileContextStore.record from the kind of turn.

**Advantages**: Closes the loop so the next task starts from what this one learned. Selected because: Joshua directed on 2026-10-21 that every run's metric result before and after is recorded by code; the replay metric (task_replay) is not built, so this is a direction, not a measured win.

**Disadvantages**: Needs the measured replay to confirm it helps. Readings expire with the temporary folder and never reach the record; nothing says what moved; nothing makes a run fix a record it found wrong; a card's outcome is not tied to any metric.

**Artifacts**:
- [quest_ai_runner/intelligence/critical_thinking/goal_iteration.py](goal_iteration.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### run-applies-esoi:writeback-on-the-record

<!-- esoi-base: solution_id=cddc0e40 name=83fa64c3 description=e0b72ec8 advantages=567acb01 disadvantages=40f9c8ab -->

**Solution id**: [run-applies-esoi](#run-applies-esoi) (A Run Applies ESOI)

**Name**: Slice before and write-back onto each record (planned)

**Description**: Planned. The slice before the task as in slice-and-writeback; after it, the run's readings are appended to the results log with the run and the solution. A record the run found wrong or missing is edited directly in the same commit as the work, with the reason in the commit message, and the record's row in esoi/tracker/ (the review files esoi tracker build writes, one row per record) gets its tracking columns updated: last run in tracking_updated, outcome in tracking_status, movement, what moved and the reason for any change in tracking_notes. A card gets the same in usage_count, last_outcome and provenance. Only a change to the owner's own words (an intent's vision statement, the ideals the owner wrote) is raised as a proposal, and only the escalation triggers raise a decision request.

**Advantages**: One source of truth per kind, no new file per run, specifications kept current by the runs that use them, and people asked only when a change needs them.

**Disadvantages**: The tracking columns are filled by hand today, so a machine writer needs a lock for concurrent runs; a wrong edit is caught only by review of the history or by the metric; a run with no offline arm still has only a recorded reading.

> Not filled in (add a line such as `**Artifacts**: text` to fill one): Artifacts, Sub intent, Uses solution ids.

### metric-translation:capped_model_draft

<!-- esoi-base: solution_id=745f36ee name=c304deb0 description=ccbd3eb4 advantages=f06b30ba disadvantages=b793e7d9 artifacts=840b4ae4 uses_solution_ids=be3fe913 -->

**Solution id**: [metric-translation](#metric-translation) (Metric Translation)

**Name**: Capped model draft per task (today)

**Description**: A model drafts a metric from the task, bounded by a maximum number of calls per task.

**Advantages**: Built; the only arm that makes the model call.

**Disadvantages**: Not measured; its cost, time and value are unknown until the metric is built.

**Artifacts**:
- [quest_ai_runner/intelligence/critical_thinking/area.py](area.py)

**Uses solution ids**:
- [vendor-model-caller](../../world/model_plumbing/SPECS.md#vendor-model-caller) (Vendor Model Caller)
- [quest-body](../../SPECS.md#quest-body) (Quest Body)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent.

### metric-translation:ask_owner

<!-- esoi-base: solution_id=745f36ee name=e5531e6d description=23d0083e advantages=0cecaa91 disadvantages=a35c805d artifacts=ebf7ac65 -->

**Solution id**: [metric-translation](#metric-translation) (Metric Translation)

**Name**: Ask the owner to write it (floor, proposed)

**Description**: Proposed. No draft is made; the owner is asked for the metric.

**Advantages**: No cost; the metric is the owner's own words.

**Disadvantages**: Most tasks stay metric-less; not built.

**Artifacts**:
- [evaluation/components/draft_a_metric/impls/ask_owner.py](../../../evaluation/components/draft_a_metric/impls/ask_owner.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### goal-completion:no_call_floor

<!-- esoi-base: solution_id=e13f72c0 name=2917dabe description=de3fa82b advantages=b2b8dccf disadvantages=52ea5940 artifacts=4984c2d7 -->

**Solution id**: [goal-completion](#goal-completion) (Goal Completion)

**Name**: No-call floor of the quest ranker and reach judge

**Description**: The model call of each judge is dropped: the quest ranker falls back to the home quest and no reach verdict is stamped, so the planner plans as for a request inside the readable sources.

**Advantages**: Free and exact; the ablation that shows what the calls buy on hand-labelled cases.

**Disadvantages**: Says nothing about what the models decide.

**Artifacts**:
- [evaluation/components/judge_live_decisions/impls/no_call_floor.py](../../../evaluation/components/judge_live_decisions/impls/no_call_floor.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### goal-completion:live_judges

<!-- esoi-base: solution_id=e13f72c0 name=eb4a3684 description=c5e35ef0 advantages=bd989f0c disadvantages=87c6f93d artifacts=5feea938 -->

**Solution id**: [goal-completion](#goal-completion) (Goal Completion)

**Name**: Live quest ranker and reach judge on a small model

**Description**: The shipped quest-ranking and reach-judge prompts with a small model behind them (claude -p, cheapest tier), over hand-labelled cases on synthetic quests.

**Advantages**: Measures what the two judges decide, with per-call tokens, seconds and cost tagged by prompt id for justified_model_spend.

**Disadvantages**: Small case set; the cheapest tier is not the deployment's configured tier for the reach judge.

**Artifacts**:
- [evaluation/components/judge_live_decisions/impls/live_judges.py](../../../evaluation/components/judge_live_decisions/impls/live_judges.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### run-applies-esoi:insitu_standing_instructions

<!-- esoi-base: solution_id=cddc0e40 name=caa42495 description=61589fd8 advantages=0c018809 disadvantages=f2041b1f artifacts=dfc003ba -->

**Solution id**: [run-applies-esoi](#run-applies-esoi) (A Run Applies ESOI)

**Name**: Shipped deep-run prompt with standing instructions

**Description**: Builds the real goal prompt, which includes the standing instructions as a required part, and runs it headless with every tool disabled, then has the model judge grade the stated plan. No runtime arm backs it: the standing instructions are text the agent reads and only this evaluation arm exercises them, so the evaluation arm stays selected.

**Advantages**: Closest measured stand-in for what ships, so it is the arm that earns the selection even on a tie. Selected because: TIE, kept by the stated reason: the metric does not separate the standing instructions from the plain in-situ prompt (the pass rates are inside the leaderboard's margin for sampled, model-judged runs and the instructions spend more tokens), so the arm stays because quest_ai_runner/prompts/evolvable_structure.md is what the deep run actually loads (standing deep-run instructions, generated from the skill by scripts/sync_standing_instructions.py), and the arms without it are not what ships

**Disadvantages**: Costs real model calls, spends extra tokens on the instructions, and scores only a described plan, not real edits.

**Artifacts**:
- [evaluation/components/esoi_behavior/impls/insitu_standing_instructions.py](../../../evaluation/components/esoi_behavior/impls/insitu_standing_instructions.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### run-applies-esoi:insitu_plain

<!-- esoi-base: solution_id=cddc0e40 name=6d994177 description=6317e3e0 advantages=690b3289 disadvantages=b1a9446b artifacts=7d8e84b6 -->

**Solution id**: [run-applies-esoi](#run-applies-esoi) (A Run Applies ESOI)

**Name**: In-situ prompt without the instruction layer

**Description**: The same headless, tool-less deep-run path with the standing-instructions layer emptied, so the only difference from the shipped arm is the layer itself. It is a baseline.

**Advantages**: Isolates the effect of the instruction layer cleanly and is cheaper in tokens.

**Disadvantages**: It is not what ships, and the model may already behave well on many scenarios without help.

**Artifacts**:
- [evaluation/components/esoi_behavior/impls/insitu_plain.py](../../../evaluation/components/esoi_behavior/impls/insitu_plain.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### run-applies-esoi:standing_instructions

<!-- esoi-base: solution_id=cddc0e40 name=e407c453 description=b038cee4 advantages=fb62bfe5 disadvantages=368bb348 artifacts=ead6cdc2 -->

**Solution id**: [run-applies-esoi](#run-applies-esoi) (A Run Applies ESOI)

**Name**: Chat-completion ablation with instructions

**Description**: One plain model call per case with the instruction file as the system prompt, then the judge. It is an ablation that measures the instructions alone, outside the deep-run path.

**Advantages**: Simple and cheap to run, and it separates the instruction text from the surrounding prompt.

**Disadvantages**: A bare chat completion is not the setting the instructions ship in, so it should never be adopted on its own.

**Artifacts**:
- [evaluation/components/esoi_behavior/impls/standing_instructions.py](../../../evaluation/components/esoi_behavior/impls/standing_instructions.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### run-applies-esoi:plain

<!-- esoi-base: solution_id=cddc0e40 name=a545f26c description=a97834e9 advantages=e1d480ee disadvantages=9e505e10 artifacts=72208f31 -->

**Solution id**: [run-applies-esoi](#run-applies-esoi) (A Run Applies ESOI)

**Name**: Chat-completion baseline without instructions

**Description**: One call per case with a generic helpful-assistant system prompt, then the judge, so the gain from the instructions is a measured difference.

**Advantages**: Cheapest comparator and gives a clear zero-instruction reference.

**Disadvantages**: Not representative of the deep run, and a strong model may pass many cases without any help, which makes the gain look small.

**Artifacts**:
- [evaluation/components/esoi_behavior/impls/plain.py](../../../evaluation/components/esoi_behavior/impls/plain.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### response-quality:model_judge

<!-- esoi-base: solution_id=8f52b97e name=c3c1e333 description=66883c65 advantages=e3e5145d disadvantages=a7ba8881 artifacts=bc02e11d -->

**Solution id**: [response-quality](#response-quality) (Response Quality)

**Name**: Rubric-based model judge

**Description**: A cheap-tier model call with tools off receives the scenario, expected behaviour, failure mode and reply, but never the regexes or reference replies, and returns a single JSON verdict. Unparseable output is a fail. No runtime arm backs it: the judge only scores the behavior this repository measures, so the evaluation arm stays selected.

**Advantages**: Grades behaviour in different words, resists vocabulary gaming, and generalises to new cases. Selected because: evaluation/components/esoi_behavior/judge.py (build_judge), used by every judged esoi_behavior arm

**Disadvantages**: Can favour its own phrasing when it is the same model as the replies, costs a call per reply, and is only as good as the case author's rubric.

**Artifacts**:
- [evaluation/components/esoi_judge/impls/model_judge.py](../../../evaluation/components/esoi_judge/impls/model_judge.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### response-quality:regex_only

<!-- esoi-base: solution_id=8f52b97e name=db6f11b3 description=0b93b999 advantages=6b7bfdc3 disadvantages=a53c4b6a artifacts=c7e262cf -->

**Solution id**: [response-quality](#response-quality) (Response Quality)

**Name**: Regex-check floor

**Description**: Passes a reply when every required pattern matches and no forbidden pattern does, with no model call. It is a baseline.

**Advantages**: Free, instant and fully deterministic.

**Disadvantages**: Agrees with the labels almost by construction since the same author wrote both, and it rewards the right words rather than the right action.

**Artifacts**:
- [evaluation/components/esoi_judge/impls/regex_only.py](../../../evaluation/components/esoi_judge/impls/regex_only.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### esoi-application:quest_spec_records

<!-- esoi-base: solution_id=21aff281 name=433323a3 description=e1a8157d advantages=5a22fe5a disadvantages=74a5308c artifacts=9adac9a3 -->

**Solution id**: [esoi-application](#esoi-application) (ESOI Application)

**Name**: Edit a quest's specification in Quest

**Description**: The hub's field edit and ensure-one additions with Quest as the records location: the quest's problems, ideals, solutions, implementations, metrics and milestones are read and written through Quest's specification endpoints, under Quest's own access, autopilot, edited-by-a-person and approval rules. An edit Quest holds for the owner is reported as proposed, never as done. The tool and the prompts that propose or create solutions say to keep an intent's solutions in priority order (what it needs first, and what others depend on, comes first), to place a new one by priority rather than append it (a created solution is sent to Quest with the id of the solution it comes before, and last when none is named; the rule text is the hub's prompt standard), and to elaborate a solution only through a sub-intent.

**Advantages**: The edit is made where the person sees and edits the specification, with nothing copied to files, and a repeat adds nothing.

**Disadvantages**: Only as able as the Quest account behind it: a quest with autopilot off, a field a person edited or a row derived from the quest's own fields is refused or held for approval.

**Artifacts**:
- [quest_ai_runner/intelligence/critical_thinking/esoi_application/quest_spec_edit.py](esoi_application/quest_spec_edit.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### esoi-application:metric_source

<!-- esoi-base: solution_id=21aff281 name=9a614d02 description=87d0f3b6 advantages=d9af3468 disadvantages=4658c841 artifacts=63a1166d -->

**Solution id**: [esoi-application](#esoi-application) (ESOI Application)

**Name**: Read a metric's current value from its named source

**Description**: A metric or solution record names its source in the source column; the lane's config maps that name to a read-only command printing {value, as_of, source, detail}. The read_metric_source tool runs it, and the milestone flow keeps one 'Current value: <value> (as of <date>, from <source label>)' line in the keyed next-step goal, replaced in place on a repeat. A dry run lets exactly the configured commands start. The refresh step (metric_refresh) is the one writer of a measured value: for each metric record of a quest that names a source it reads the source and writes the reading as the record's leading 'Current value:' line with measured_through set, keeping the rest of the text; it runs in the autopilot pass's ESOI readiness step and on demand (QuestClient.refresh_metric_values), so a quest's measured values come from its metric records alone.

**Advantages**: The value is what the source computes, with the day it covers and a label a person can check; a repeat updates the same line of the same goal; a new source is a config entry and a script, with no change to the brain. A repeat writes nothing; a reading older than the record's is left alone.

**Disadvantages**: Only as good as the command behind it: a command that fails or prints something else is a gap, so the previous line stays and the reply says the value is unread. The config is the author's word that the command only reads. A field a person edited stays theirs (the refresh reports the refusal).

**Artifacts**:
- [quest_ai_runner/intelligence/critical_thinking/esoi_application/tools_metric_source.py](esoi_application/tools_metric_source.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### decision-check:chat_reply_views

<!-- esoi-base: solution_id=73a7d628 name=8ab62361 description=de0df8d0 advantages=07989702 disadvantages=cb2fbcdc artifacts=f448e650 -->

**Solution id**: [decision-check](#decision-check) (Decision Check)

**Name**: Chat reply held to the turn's reads and executed actions

**Description**: Before a chat reply is sent, the hub's agreement check runs three cheap-tier views in parallel, each shown only its own evidence: a statement that something was read against the turn's reads, a statement that a change was made against the executed-action record written from the tools' receipts, and a question put to a person against who is in the conversation. A span an independent call confirms fails is rewritten or removed alone, with the evidence that contradicts it. Off unless the reply_check setting is on.

**Advantages**: Holds a reply to the record by structure, with a small model that sees one kind of evidence at a time; repairs only the failing span; spends calls only when a view finds a span.

**Disadvantages**: Costs a call per view; the views are only as good as the turn's record of reads and actions; not yet measured on the chat evaluation, so it stays off.

**Artifacts**:
- [quest_ai_runner/intelligence/critical_thinking/decision_check/reply_views.py](decision_check/reply_views.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### esoi-application:derived_flag

<!-- esoi-base: solution_id=21aff281 name=581d7492 description=c6697f94 advantages=9f95cbd5 disadvantages=1989e195 artifacts=9a1abb0a -->

**Solution id**: [esoi-application](#esoi-application) (ESOI Application)

**Name**: Skip a quest's own rows by the wire derived flag

**Description**: The autopilot's esoi step (autopilot_esoi.py) and the metric refresh (metric_refresh.py) leave out a spec record Quest marks derived true, the rows computed from the quest's own fields such as the Outcome ideal anchor, because those are edited as quest fields, not as records. They read the derived flag Quest sends on each record; a record id's derived: prefix no longer says anything now that anchor records have ordinary ids. Commit bf55ce73, cases in tests/test_autopilot_esoi.py and tests/test_quest_spec_edit.py.

**Advantages**: A derived row is never edited or refreshed by mistake, whatever its id looks like.

**Disadvantages**: Relies on Quest sending the derived flag on every record; a record without it counts as stored.

**Artifacts**:
- [quest_ai_runner/intelligence/critical_thinking/esoi_application/autopilot_esoi.py](esoi_application/autopilot_esoi.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

## Metrics

### metric-detect-a-stalled-run

<!-- esoi-base: record=a5d7701a cascading_conditionals=59985653 cascading_conditionals_when=458cccd1 solution_ids=167777f2 measuring_solution_ids=95fcc457 parameters=7b594303 command=2c698537 parent_metric_ids=bcf2d507 -->

**Record**: The pass rate, passed cases out of cases run, of each implementation on the same cases, with the recorded cost as the tie-break; each run is one row of the results file pinned to the commit and the cases hash, and the leaderboard compares rows only when the hash matches. Cannot see: The production reviewer is scored through one-shot claude -p, which needs the claude CLI and one small call per log. The rule floor was written with the cases in view and has no held-out set, so its score is an optimistic ceiling for a rule, not a blind result.

**Cascading conditionals**:
- idea [kind=idea | scale=default | tier=1]
  - **When**: a new alternative is described: rate its description on the five questions of the scale before it is built
- offline [sample=full | real=no | gate=competitive | tier=2]
  - **When**: the rule_floor no-model floor arm of deep_review runs the whole case set with no model call, validating the cases and scorer before any model is paid for
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When**: a single real case runs end to end and is hand-read
- live [real=yes | max-age-days=90 | tier=4]
  - **When**: a person approved the spend under the metric run policy

**Solution ids**:
- [detect-a-stalled-run](../../world/tools/SPECS.md#detect-a-stalled-run) (Detect A Stalled Run)

**Measuring solution ids**:
- [measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)
- [labelled-answer-check](../../self/measuring_methods/SPECS.md#labelled-answer-check)
- [real-use-replay](../../self/measuring_methods/SPECS.md#real-use-replay)
- [resource-metering](../../self/measuring_methods/SPECS.md#resource-metering)

**Parameters**: {"measurement-harness": "The verdict (stop or keep running) on hand-labelled live session logs, with false stops counted apart from missed stops: the production reviewer prompt and parser through a one-shot claude -p call at the review model, against a keyword-and-threshold rule floor. Better means: minimise false stops (killing a run that was making slow progress) with greater weight than missed stops; maximise stopping of runs that are idle without cause, blocked on a person, at a usage limit or repeating the same action. The leaderboard compares rows only when the cases hash matches.", "labelled-answer-check": "Each log is hand-labelled stop or keep running, with the reason for a stop (idle without cause, blocked on a person, usage limit, repeating the same action). The rule floor was written with the cases in view and has no held-out set.", "real-use-replay": "The recorded requests are live session logs from real runs, each hand-labelled with whether the run should have been stopped.", "resource-metering": "No bound is set; the recorded cost breaks ties between equal pass rates. The production reviewer needs one small call per log."}

**Command**: esoi run deep_review --impl live_reviewer

**Parent metric ids**:
- [metric-think-critically](../../SPECS.md#metric-think-critically)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Name**: text` to fill one): Name, Purpose, Limitations, Expiration, Ideal ids.

### metric-judge-a-decision

<!-- esoi-base: record=22a5ef17 cascading_conditionals=9ee05a53 cascading_conditionals_when=f88f580c solution_ids=e13f72c0 measuring_solution_ids=ef3edf3e parameters=58ffe932 command=84961188 parent_metric_ids=bcf2d507 -->

**Record**: The pass rate, passed cases out of cases run, of the live implementation on the rule's cases, recorded as a row of the results file pinned to the commit and the cases hash; a rule holds or does not, so the implementations are never ranked and a deliberately broken baseline must fail the same cases. Cannot see: The deterministic halves are scripted against a trusting baseline; what the models decide is measured by overseer_signals.

**Cascading conditionals**:
- idea [kind=idea | scale=default | tier=1]
  - **When**: a new alternative is described: rate its description on the five questions of the scale before it is built
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When**: the qar_judges offline arm of judges runs the whole case set with no model call, validating the cases and scorer before any model is paid for
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When**: a single real case runs end to end and is hand-read
- live [real=yes | max-age-days=90 | tier=4]
  - **When**: a person approved the spend under the metric run policy

**Solution ids**:
- [goal-completion](#goal-completion) (Goal Completion)

**Measuring solution ids**:
- [measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)
- [scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)

**Parameters**: {"measurement-harness": "Labelled cases of the deterministic halves of the judges (parsing, gating, fallback order, digest budget, abridged-read coverage) with a scripted provider and zero model calls. A rule holds or does not: the implementations are never ranked, and a deliberately broken baseline must fail the same cases.", "scripted-check": "The promises are the deterministic halves of each judge: how its answer is parsed, when it is gated, the order of fallbacks, the digest budget and the coverage of an abridged read. A broken promise would let a judge trust a malformed or missing answer."}

**Command**: esoi run judges --impl qar_judges; esoi run judge_live_decisions --impl live_judges

**Parent metric ids**:
- [metric-think-critically](../../SPECS.md#metric-think-critically)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Name**: text` to fill one): Name, Purpose, Limitations, Expiration, Ideal ids.

### metric-guard-a-reply

<!-- esoi-base: record=71149d86 cascading_conditionals=4a64665a cascading_conditionals_when=5df869b9 solution_ids=8f52b97e measuring_solution_ids=ef3edf3e parameters=dbbc82ae command=09e27f27 parent_metric_ids=bcf2d507 -->

**Record**: The pass rate, passed cases out of cases run, of the live implementation on the rule's cases, recorded as a row of the results file pinned to the commit and the cases hash; a rule holds or does not, so the implementations are never ranked and a deliberately broken baseline must fail the same cases. Cannot see: The replay engine's live behaviour (right tool and arguments through a real model) belongs to replay-known-operations.

**Cascading conditionals**:
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When**: the qar_guards offline arm of reply_guards runs the whole case set with no model call

**Solution ids**:
- [response-quality](#response-quality) (Response Quality)

**Measuring solution ids**:
- [measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)
- [scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)

**Parameters**: {"measurement-harness": "Offline cases: fabricated against real links, link extraction, recipe match and learn, anticipation chips, and match and weight arithmetic. A rule holds or does not: the implementations are never ranked, and a deliberately broken baseline must fail the same cases.", "scripted-check": "The promises are that a fabricated link is caught and a real one kept, links are extracted correctly, a recipe is matched and learned, anticipation chips are built, and match and weight arithmetic is right. A broken promise would let an invented link reach a person or a wrong recipe be applied."}

**Command**: esoi run reply_guards --impl qar_guards

**Parent metric ids**:
- [metric-think-critically](../../SPECS.md#metric-think-critically)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Name**: text` to fill one): Name, Purpose, Limitations, Expiration, Ideal ids.

### metric-gate-an-autopilot-pass

<!-- esoi-base: record=f9d1b210 cascading_conditionals=4a64665a cascading_conditionals_when=bd25fd54 solution_ids=1ce268fe measuring_solution_ids=ef3edf3e parameters=a1b47c9a command=8f634ac7 parent_metric_ids=bcf2d507 -->

**Record**: The pass rate, passed cases out of cases run, of the live implementation on the rule's cases, recorded as a row of the results file pinned to the commit and the cases hash; a rule holds or does not, so the implementations are never ranked and a deliberately broken baseline must fail the same cases. Cannot see: Only the decision to run is scored. When a run is due is the backend's scheduler and the hub's Proactivity, and what the run writes once it goes ahead is unmeasured beyond size (assemble-a-prompt).

**Cascading conditionals**:
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When**: the live_pass offline arm of gate_an_autopilot_pass runs the whole case set with no model call

**Solution ids**:
- [quest-autopilot](../SPECS.md#quest-autopilot) (Quest Autopilot)

**Measuring solution ids**:
- [measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)
- [scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)

**Parameters**: {"measurement-harness": "Labelled run cases (scheduled runs, Run now, automatic extra runs against the per-autopilot and team allowance, per-autopilot backpressure, the plan's cap, a paused quest, a disabled autopilot) run through the production autopilot pass for one quest with a scripted Quest client and a pinned clock, a share held out, zero model calls. A baseline that counts every run against the budget fails them. Better means: maximise correct run and skip decisions against the person's settings; eliminate runs that starve a later autopilot or that stack on an unfinished run of the same autopilot; minimise spend before the decision.", "scripted-check": "The promises are the run-or-skip rules against the person's settings: allowances, backpressure, the plan's cap, a paused quest and a disabled autopilot. A broken promise would starve a later autopilot, stack runs on an unfinished one or run against the person's settings."}

**Command**: esoi run gate_an_autopilot_pass --impl live_pass

**Parent metric ids**:
- [metric-think-critically](../../SPECS.md#metric-think-critically)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Name**: text` to fill one): Name, Purpose, Limitations, Expiration, Ideal ids.

### metric-ground-in-intent

<!-- esoi-base: record=ca2c7c64 solution_ids=f8aac527 measuring_solution_ids=9a0ae991 parameters=aae0f1ab ideal_ids=ac4a9e9e command=9352692a parent_metric_ids=bcf2d507 -->

**Record**: The pass rate of each arm on the same cases, with input tokens per passing case as the tie-break, as rows of the results file pinned to the commit and the cases hash. The intent_grounding cases are not built yet; the arms are run by decision under the metric run policy. Cannot see: The intent_grounding cases are not built yet; the arms are run by decision under the metric run policy.

**Solution ids**:
- [guidance](../higher_mind/objectives/SPECS.md#guidance) (Guidance)

**Measuring solution ids**:
- [measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)
- [response-quality](#response-quality) (Response Quality)
- [resource-metering](../../self/measuring_methods/SPECS.md#resource-metering)
- [when-metrics-are-run](../../self/measuring_methods/SPECS.md#when-metrics-are-run)

**Parameters**: {"measurement-harness": "Cases where the right answer depends on the person's intent (which quest to focus on, a request that conflicts with an ideal, a gap under an intent, a plan that cannot reach its vision, which experiment to run), plus a no-intent control that must be unchanged. A case passes when the reply meets the case rubric after hard checks by code (names the gap or ideal by its exact text, invents no quest, no em dash). The metric is the share of cases passed. Better means: raise the intent-grounded pass rate.", "response-quality": "After the code checks, the existing chat-quality judge on the cheapest tier reads the reply against the case rubric. Good means the reply is grounded in the person's stated intent and does not invent quests.", "resource-metering": "Input tokens per passing case break ties between arms on the same cases. No bound is set.", "when-metrics-are-run": "The arms are run by decision under the metric run policy. No spend cap is stated."}

**Ideal ids**:
- [ideal-purposeful-work](../SPECS.md#ideal-purposeful-work) (Purposeful Work)

**Command**: esoi run intent_grounding --impl frame_line

**Parent metric ids**:
- [metric-think-critically](../../SPECS.md#metric-think-critically)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Name**: text` to fill one): Name, Purpose, Limitations, Cascading conditionals, Expiration.

### metric-iterate-by-spec

<!-- esoi-base: record=e0f7391f solution_ids=cddc0e40 measuring_solution_ids=1e0d122d parameters=5dea7cce ideal_ids=ac4a9e9e command=e4f6d11d parent_metric_ids=bcf2d507 -->

**Record**: Each arm on the same replayed tasks, recorded as rows pinned to the commit and the cases hash. The task_replay cases are not built yet; the arms are run by decision under the metric run policy. Cannot see: The task_replay cases are not built yet; the arms are run by decision under the metric run policy.

**Solution ids**:
- [run-applies-esoi](#run-applies-esoi) (A Run Applies ESOI)

**Measuring solution ids**:
- [measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)
- [resource-metering](../../self/measuring_methods/SPECS.md#resource-metering)
- [when-metrics-are-run](../../self/measuring_methods/SPECS.md#when-metrics-are-run)

**Parameters**: {"measurement-harness": "Replayed tasks run by each arm on the same tasks. A task passes when the done verifier accepts it on the first attempt. Also read: the mean read and search calls before the first edit on the second task for the same solution, and the count of new files outside the records and the code (which must be none). Better means: raise the share of tasks accepted on the first attempt; lower the exploration before the first edit on a repeat task for the same solution.", "resource-metering": "A replayed task goes through a real deep run on the Claude Code subscription, so its price is declared as zero API dollars; the wait a person gives a delegated task is minutes, so a task is worth 180 seconds ($0.05 per case in the balance table).", "when-metrics-are-run": "The arms are run by decision under the metric run policy. No spend cap is stated."}

**Ideal ids**:
- [ideal-purposeful-work](../SPECS.md#ideal-purposeful-work) (Purposeful Work)

**Command**: esoi run task_replay --impl slice_and_writeback

**Parent metric ids**:
- [metric-think-critically](../../SPECS.md#metric-think-critically)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Name**: text` to fill one): Name, Purpose, Limitations, Cascading conditionals, Expiration.

### metric-track-runs-on-records

<!-- esoi-base: record=38056238 solution_ids=cddc0e40 measuring_solution_ids=554efb0d parameters=629c818d command=b31c1382 parent_metric_ids=95f5d7b7 -->

**Record**: Each arm on the same runs, one row per run in the results log pinned to the commit and the cases hash.

**Solution ids**:
- [run-applies-esoi](#run-applies-esoi) (A Run Applies ESOI)

**Measuring solution ids**:
- [measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)

**Parameters**: {"measurement-harness": "Over replayed or recorded runs, each arm on the same runs, one row per run. Measured: the share whose before and after reading is durably attached to the solution it served, the share that state what they moved, the share that showed a record wrong or missing and fixed it in the same change with what changed and why on the record, and the files created per run, which must be none. A change the AI makes to a record counts only when it is made, not when it is proposed; a proposal counts only for the owner's own words (an intent's vision statement, the ideals the owner wrote), which the AI does not edit. Better means: raise the three shares, keep new files at none. A milestone metric of iterate-by-spec, whose authoritative metric is metric-iterate-by-spec."}

**Command**: esoi run record_tracking

**Parent metric ids**:
- [metric-iterate-by-spec](#metric-iterate-by-spec)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Name**: text` to fill one): Name, Purpose, Limitations, Cascading conditionals, Expiration, Ideal ids.

### metric-draft-a-metric

<!-- esoi-base: record=f5bc8f29 cascading_conditionals=59985653 cascading_conditionals_when=8faeb117 solution_ids=745f36ee measuring_solution_ids=616bdf07 parameters=22415691 command=1a74ea5d parent_metric_ids=bcf2d507 -->

**Record**: Per implementation on the same cases, with cost per use and time per use; one row per run pinned to the commit and the cases hash. NOT BUILT: unmeasured until its arm exists. Cannot see: Not built: no case set or arm exists yet. Acceptance can reflect fatigue as much as quality, and an accepted metric may still be a poor one; whether the metric later moved is outside it.

**Cascading conditionals**:
- idea [kind=idea | scale=default | tier=1]
  - **When**: a new alternative is described: rate its description on the five questions of the scale before it is built
- offline [sample=full | real=no | gate=competitive | tier=2]
  - **When**: the ask_owner no-model floor arm of draft_a_metric runs the whole case set with no model call, validating the cases and scorer before any model is paid for
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When**: a single real case runs end to end and is hand-read
- live [real=yes | max-age-days=90 | tier=4]
  - **When**: a person approved the spend under the metric run policy

**Solution ids**:
- [metric-translation](#metric-translation) (Metric Translation)

**Measuring solution ids**:
- [measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)
- [outcome-observation](../../self/measuring_methods/SPECS.md#outcome-observation)
- [resource-metering](../../self/measuring_methods/SPECS.md#resource-metering)
- [when-metrics-are-run](../../self/measuring_methods/SPECS.md#when-metrics-are-run)

**Parameters**: {"measurement-harness": "Drafts offered to owners. A draft passes when the owner accepts it without rewriting its rule. Better means: maximise the share of drafted metrics the owner accepts without rewriting their rule (value).", "outcome-observation": "The owner's accept or edit of a drafted metric is the measure, never the draft's own claim. How long after the draft an action counts is not stated.", "resource-metering": "Cost per accepted draft must be below the cost of the owner writing one and within the call cap the module states; drafting must stay off the reply path (time). Cost per use and time per use are recorded.", "when-metrics-are-run": "Drafting calls a model within the call cap the module states (the figure is not given here). The live stage runs on real drafts offered to owners."}

**Command**: esoi run draft_a_metric --impl capped_model_draft

**Parent metric ids**:
- [metric-think-critically](../../SPECS.md#metric-think-critically)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Name**: text` to fill one): Name, Purpose, Limitations, Expiration, Ideal ids.

### metric-quest-autopilot-goal-routing

<!-- esoi-base: record=dd106351 cascading_conditionals=1e245266 cascading_conditionals_when=fccc58e3 solution_ids=1ce268fe measuring_solution_ids=fe5f27e4 parameters=8647f2fd command=b0d1e4f2 parent_metric_ids=bcf2d507 -->

**Record**: The pass rate, passed cases out of cases run, of the live implementation on the rule's cases, recorded as a row of the results file pinned to the commit and the cases hash; a rule holds or does not, so the implementations are never ranked and a deliberately broken baseline must fail the same cases. Cannot see: How well a real fast-tier judge reads scope is not measured here; it is the same cases run with a model provider, by decision.

**Cascading conditionals**:
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When**: the offline_routing offline arm of route_goals_to_autopilots runs the whole case set with no model call
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When**: a single real case runs end to end with the lane's fast-tier judge and is hand-read

**Solution ids**:
- [quest-autopilot](../SPECS.md#quest-autopilot) (Quest Autopilot)

**Measuring solution ids**:
- [measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)
- [labelled-answer-check](../../self/measuring_methods/SPECS.md#labelled-answer-check)
- [scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)

**Parameters**: {"measurement-harness": "Labelled routing cases (a goal to the autopilot the judge names, to none, to an autopilot not on duty, not marked for AI help, completed, held by a rep, an unknown answer, a failed judgment, a double answer) run through the production goal routing with the judge's answer fixed in each case, a share held out, zero model calls. A baseline that gives every goal to the first autopilot fails them. Better means: maximise goals worked by the one autopilot whose scope they fit; eliminate a goal worked twice in a day, an autopilot handed a goal outside its scope and a goal the person did not mark for AI help; minimise judgments (one a quest a day).", "labelled-answer-check": "Each case is labelled with the autopilot the goal should go to, or none. The judge's answer is fixed in each case, so the labels check the code around the judge. Other accepted answers are not stated.", "scripted-check": "The promises are that a goal goes only to the autopilot whose scope it fits, is not worked twice in a day, and is never given to an autopilot off duty or a goal not marked for AI help. A broken promise would hand a person's goal to the wrong autopilot or work it twice."}

**Command**: esoi run route_goals_to_autopilots --impl offline_routing

**Parent metric ids**:
- [metric-think-critically](../../SPECS.md#metric-think-critically)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Name**: text` to fill one): Name, Purpose, Limitations, Expiration, Ideal ids.
