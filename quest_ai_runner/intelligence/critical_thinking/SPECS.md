# Specifications of critical_thinking

**Critical Thinking**
*Generated from the CSV files in this folder by `esoi check --write-docs` (or `esoi specs pages`). You may edit the fields below, here on GitHub or in an editor: write each field as `**Name**: text`, a list as bullets, a new specification as a `### new` heading with its fields under the kind it belongs to. A field written by a person carries `[human]` inside its bold name (generated; leave it as it is). Then run `esoi specs apply`, which writes your changes into the CSV files; `esoi check` reports a page with changes not yet applied. Lines that start with `>` are generated and are not read back.*

**Go to**: [Overview of this folder](README.md) · Parent intent: [Intelligence](../SPECS.md#intelligence)

## Intent

### critical_thinking

<!-- esoi-base: name=d0b1fa4e vision_statement=19690fe0 opportunities=33765db2 solution_coherence=fab51487 implements=86cc1503 uses_solution_ids=9a0d0fb1 artifacts=840b4ae4 description=7e7fb985 advantages=540c6e86 disadvantages=d1dbe2b8 -->

**Name:** Critical Thinking

**Vision statement:** The AI checks its work against what success means for the person.

**Opportunities:** A deep run can be held to the metric that serves its goal, and so can every other request, which is wider than the parent solution asks. That opens questions of its own: slicing the specification a task concerns before the run and writing back what the run learned, choosing the records an input concerns by lexical, vector and gated search, settling a narrow question with one guarded model call and a safe default, stopping unverified links and recognising repeated requests, telling a stuck run from a slow one, drafting a metric for a task that has none, and keeping background work to the days, hours and budget a person set.

**Solution coherence:** Critical Thinking holds a request to a measure. Metric Translation turns the request into a metric with a target. A Run Applies ESOI finds the specifications the request concerns and works to them. ESOI Application edits the ESOI records when a change to them is proposed. Goal Completion judges whether the goal was met and not merely claimed. Response Quality guards what a reply says against what is known.

**Implements:** [think-critically-about-a-request](../SPECS.md#think-critically-about-a-request) (Think critically about a request)

**Uses solution ids:**
- [retrieve-context-within-a-token-budget](../subconscious/context_retriever/SPECS.md#retrieve-context-within-a-token-budget) (Retrieve context within a token budget)
- [guide-toward-longer-term-outcomes](../higher_mind/objectives/SPECS.md#guide-toward-longer-term-outcomes) (Guide toward longer-term outcomes)
- [delegate-work-to-agent-sessions](../../world/tools/SPECS.md#delegate-work-to-agent-sessions) (Delegate work to agent sessions)
- [quest-autopilot](../../../esoi/run-and-cost-declaration/SPECS.md#quest-autopilot) (Run Quest work unasked when allowed)
- @esoi/evolve-python-code

**Artifacts:**
- [quest_ai_runner/intelligence/critical_thinking/area.py](area.py)

**Description:** Around every deep goal the slice is found, the metric is read before and after by the runner's meters, rows go to the ledger, and a changed run with nothing on record is asked once and otherwise marked missing; chat turns and in-process work are not covered.

**Advantages:** Built and shown in the terminal and the host's chat; decided from the ledger, never from words.

**Disadvantages:** Covers only deep runs; nothing acts on a regression or a missing metric; no metric is proposed when none applies.

> Not filled in (add a line such as `**Solution diagram:** text` to fill one): Solution diagram, Definitions.

> **Definitions inherited from the intents above** (generated)
>
> - **Hub** ([defined in Quest AI Runner](../../../esoi/SPECS.md#quest-ai-runner)): The AI Hub of Hubs, the shared library that does the thinking any product could use: choosing what to read, planning, calling AI models, checking the work and learning from corrections.
> - **Quest** ([defined in Quest AI Runner](../../../esoi/SPECS.md#quest-ai-runner)): The app where a person keeps what they are working toward, with its goals, habits, notes and tasks.
> - **A quest** ([defined in Quest AI Runner](../../../esoi/SPECS.md#quest-ai-runner)): One thing a person is working toward in Quest, with everything recorded about it.
> - **Representative** ([defined in Quest AI Runner](../../../esoi/SPECS.md#quest-ai-runner)): The AI character that answers for a person or a team in Quest.

## Solutions

> **Solutions of this intent at a glance** (generated)
>
> - [run-applies-esoi](#run-applies-esoi): Carry the ESOI method in the deep run's standing instructions, put the slice of the specification the goal serves (its next milestone and the metric that measures it) into the brief, and have the runner read that metric before and after the work and write both readings to the run's record. The solution and metric a task's result names are those of the specification of the task's own quest (its solutions are listed in the brief): the AI system's own records (Quest AI Runner's and the hub library's) are refused for a task unless that quest's specification holds them, by the tool and again when the run's payload is built (task_metric_scope), and a task whose quest has no fitting solution adds one to that specification or reports no metric with a reason. Chosen now: [Slice Before and Write-Back After](#run-applies-esoislice-and-writeback) (it is the one selected and the metric determines it best, 8 of 9 cases).
> - [apply-changes-to-esoi-specifications](#apply-changes-to-esoi-specifications) Chosen now: [Edit a Quest's Specification in Quest](#apply-changes-to-esoi-specificationsquest_spec_records) (it is the one selected).
> - [translate-success-into-metrics](#translate-success-into-metrics) Chosen now: [Capped Model Draft per Task (Today)](#translate-success-into-metricscapped_model_draft) (it is the one selected and the metric determines it best, 20 of 20 in 2 runs of 10 cases).
> - [check-goal-completion](#check-goal-completion) Chosen now: [Production Judges Under a Scripted Provider](#check-goal-completionqar_judges) (it is the one selected and it leads the metric, 61 of 61 cases).
> - [judge-response-quality](#judge-response-quality) Chosen now: [Production Guard Engines Under Test](#judge-response-qualityqar_guards) (it is the one selected and it leads the metric, 54 of 54 cases).
> - [check-a-decision-with-independent-views](#check-a-decision-with-independent-views) Chosen now: `agreement_check` (it is the one selected).
> - [specify-what-work-settles](#specify-what-work-settles) Chosen now: [A Chat's Quest as the Place](#specify-what-work-settleschat_on_a_quest) (it is the one selected).

### run-applies-esoi

<!-- esoi-base: name=03d045a8 approach=efceccbc purpose=1494d50c description=ec5dc095 out_of_scope=a3923f43 measures_of_success=2b0b9b9b milestones=ac550423 knowledge=2e16dbee parameters=1c1b684e inputs=16b63162 outputs=d57132c4 effects=6bbdcb64 usage_notes=35a56398 metric_ids=a1b9ca9e implementations=365dae1b interface_name=d9cb9310 selected=3fd6fbe0 authoritative_metric_id=95f5d7b7 milestones_sentence=425dc43a -->

> Chosen now: [Slice Before and Write-Back After](#run-applies-esoislice-and-writeback) (it is the one selected and the metric determines it best, 8 of 9 cases).

**Name:** Apply ESOI in a run

**Approach:** Carry the ESOI method in the deep run's standing instructions, put the slice of the specification the goal serves (its next milestone and the metric that measures it) into the brief, and have the runner read that metric before and after the work and write both readings to the run's record. The solution and metric a task's result names are those of the specification of the task's own quest (its solutions are listed in the brief): the AI system's own records (Quest AI Runner's and the hub library's) are refused for a task unless that quest's specification holds them, by the tool and again when the run's payload is built (task_metric_scope), and a task whose quest has no fitting solution adds one to that specification or reports no metric with a reason.

**Purpose:** A deep run applies ESOI behaviour: it carries the method in its standing instructions, is shown the slice of the specification its goal serves before the task, and has its metric read before and after and written to the run's record.

**Description:** A deep run follows the specification of what it works on, and leaves its metric result before and after.

**Out of scope:** Editing ESOI records (adding or changing a record or field), and the mechanics of reading a metric's value or drafting a metric for a task that has none.

**Measures of success:** Replayed tasks pass the done verifier on the first attempt, runs that change something leave a durable attributed record of the before and after reading, and the principles in the instructions are followed in replies. Standing conditions: a repository without records or a goal with no working folder gets no slice and the run waits for nothing.

**Milestones:**
- deep-run-s
  - **Sentence:** Every deep run's metric result before and after is recorded by code (selected by direction, 2026-10-21).
- replayed-tasks-accepted
  - **Sentence:** Replayed tasks are accepted on the first attempt at least as often as without the slice (task_replay).

**Knowledge:** Gap seen on a real run, 2026-12-27: the default slice source reads only a folder under an esoi.toml. On a quest folder that holds a synced ESOI_SPEC.md and no esoi.toml, slice_for returned None for two requests naming its solution and metric, so the selected arm (slice-and-writeback) gave no slice and read no metric there; the slice in that run's brief came from elsewhere. A SliceSource for synced quest folders is the extension that would close it.

**Parameters:** arm (the arm), metric_meters (the meters that read a metric, QAR_METRIC_METERS), reading_bound (the bound on a reading)

**Inputs:** goal_text (the goal text), working_folder (the working folder of the run)

**Outputs:** spec_slice (a slice of the specification for the brief, or none), readings (the before and after readings)

**Effects:** run_meters (runs the meters around a deep goal and appends the readings to the metric ledger; no model call of its own)

**Usage notes:** Distinct from apply-changes-to-esoi-specifications (the hub's job: apply a proposed edit to ESOI records), from translate-success-into-metrics (turns a request into a metric with a target and reads it) and from check-goal-completion (judges whether a decision or goal is done): this one is only how a run behaves around its own goal. A lane turns the code's part off with ESOI_SELECT_QUEST_AI_RUNNER_RUN_APPLIES_ESOI=generic-doctrine.

**Metric ids:**
- [metric-iterate-by-spec](#metric-for-apply-esoi-in-a-run-iterate-by-spec)
- [metric-track-runs-on-records](#metric-for-apply-esoi-in-a-run-track-runs-on-records)
- [metric-behave-by-esoi](../../self/integrity/SPECS.md#metric-for-apply-esoi-in-a-run-behave-by-esoi)

**Implementations:**
- [generic-doctrine](#run-applies-esoigeneric-doctrine) (Generic Method in the Standing Instructions)
- [slice-only](#run-applies-esoislice-only) (Slice of the Specification Before the Task)
- [slice-and-writeback](#run-applies-esoislice-and-writeback) (Slice Before and Write-Back After)
- [writeback-on-the-record](#run-applies-esoiwriteback-on-the-record) (Slice Before and Write-Back onto Each Record (Planned))
- [insitu_standing_instructions](#run-applies-esoiinsitu_standing_instructions) (Shipped Deep-Run Prompt with Standing Instructions)
- [insitu_plain](#run-applies-esoiinsitu_plain) (In-Situ Prompt Without the Instruction Layer)
- [standing_instructions](#run-applies-esoistanding_instructions) (Chat-Completion Ablation with Instructions)
- [plain](#run-applies-esoiplain) (Chat-Completion Baseline Without Instructions)

**Interface name:** GoalIteration

**Selected:** [slice-and-writeback](#run-applies-esoislice-and-writeback) (Slice Before and Write-Back After)

**Authoritative metric id:** [metric-iterate-by-spec](#metric-for-apply-esoi-in-a-run-iterate-by-spec)

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Tags:** text` to fill one): Tags, Application question, Specializes, Problem ids, Ideal ids, Adopts, Selected by.

### apply-changes-to-esoi-specifications

<!-- esoi-base: name=93ef3fc7 implementations=d0aba70a interface_name=bdc78ab4 selected=64e4325d authoritative_metric_id=f8f761a8 adopts=db8cbfe7 -->

> Chosen now: [Edit a Quest's Specification in Quest](#apply-changes-to-esoi-specificationsquest_spec_records) (it is the one selected).

**Name:** Apply changes to ESOI specifications

**Approach:**

**Purpose:**

**Description:**

**Measures of success:**

**Milestones:**

**Implementations:**
- [quest_spec_records](#apply-changes-to-esoi-specificationsquest_spec_records) (Edit a Quest's Specification in Quest)
- [metric_source](#apply-changes-to-esoi-specificationsmetric_source) (Read a Metric's Current Value from Its Named Source)
- [derived_flag](#apply-changes-to-esoi-specificationsderived_flag) (Skip a Quest's Own Rows by the Wire Derived Flag)

**Interface name:** RecordsEditing

**Selected:** [quest_spec_records](#apply-changes-to-esoi-specificationsquest_spec_records) (Edit a Quest's Specification in Quest)

**Authoritative metric id:** [metric-work-esoi-application](esoi_application/SPECS.md#metric-for-apply-changes-to-esoi-specifications-work-esoi-application)

**Adopts:** @hub/apply-changes-to-esoi-specifications

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Out of scope:** text` to fill one): Out of scope, Knowledge, Tags, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Specializes, Problem ids, Ideal ids, Metric ids, Selected by.

### translate-success-into-metrics

<!-- esoi-base: name=e450ba1d metric_ids=1c3bc8ba implementations=9b97d436 interface_name=e58b5635 selected=6457dc65 adopts=e121daa4 -->

> Chosen now: [Capped Model Draft per Task (Today)](#translate-success-into-metricscapped_model_draft) (it is the one selected and the metric determines it best, 20 of 20 in 2 runs of 10 cases).

**Name:** Translate success into metrics

**Approach:**

**Purpose:**

**Description:**

**Measures of success:**

**Milestones:**

**Metric ids:**
- [metric-draft-a-metric](#metric-for-translate-success-into-metrics)

**Implementations:**
- [capped_model_draft](#translate-success-into-metricscapped_model_draft) (Capped Model Draft per Task (Today))
- [ask_owner](#translate-success-into-metricsask_owner) (Ask the Owner to Write It (Floor, Proposed))

**Interface name:** MetricDrafting

**Selected:** [capped_model_draft](#translate-success-into-metricscapped_model_draft) (Capped Model Draft per Task (Today))

**Adopts:** @hub/translate-success-into-metrics

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Out of scope:** text` to fill one): Out of scope, Knowledge, Tags, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Specializes, Problem ids, Ideal ids, Authoritative metric id, Selected by.

### check-goal-completion

<!-- esoi-base: name=ff86d367 metric_ids=f2818347 implementations=0a05c322 interface_name=065e0f99 selected=f498efc7 adopts=9a8a387b -->

> Chosen now: [Production Judges Under a Scripted Provider](#check-goal-completionqar_judges) (it is the one selected and it leads the metric, 61 of 61 cases).

**Name:** Check goal completion

**Approach:**

**Purpose:**

**Description:**

**Measures of success:**

**Milestones:**

**Metric ids:**
- [metric-judge-a-decision](#metric-for-check-goal-completion)

**Implementations:**
- [qar_judges](#check-goal-completionqar_judges) (Production Judges Under a Scripted Provider)
- [no_call_floor](#check-goal-completionno_call_floor) (No-Call Floor of the Quest Ranker and Reach Judge)
- [live_judges](#check-goal-completionlive_judges) (Live Quest Ranker and Reach Judge on a Small Model)

**Interface name:** DecisionJudging

**Selected:** [qar_judges](#check-goal-completionqar_judges) (Production Judges Under a Scripted Provider)

**Adopts:** @hub/check-goal-completion

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Out of scope:** text` to fill one): Out of scope, Knowledge, Tags, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Specializes, Problem ids, Ideal ids, Authoritative metric id, Selected by.

### judge-response-quality

<!-- esoi-base: name=5410d6f0 knowledge=c330815b metric_ids=17e16786 implementations=ec6b107c interface_name=1440da8a selected=a1e6a4ef authoritative_metric_id=094481a2 adopts=91c86fad -->

> Chosen now: [Production Guard Engines Under Test](#judge-response-qualityqar_guards) (it is the one selected and it leads the metric, 54 of 54 cases).

**Name:** Judge response quality

**Approach:**

**Purpose:**

**Description:**

**Measures of success:**

**Milestones:**

**Knowledge:**
- 2026-12-15, measured on real-shaped cases and read by a person: a reply cut a true due date because the date check counted the 50 and 10 inside a quest's own name (Sub-50 10K) as readings the date was carried from; numbers inside names the evidence holds are not figures. A question about one named thing (a supplier, a purchase) answered through the quest-wide status snapshot got the quest's counts and the next goal of another part of it; it is answered from only the goals it is about. A how-does-it-stand sentence written from goals alone ignored the quest's state and notes in context; the sentence is now given them. Detail-read gate read the notes of tool names listed like quests. A conditional order whose condition is false (add a goal if over the cap) must be declared act_declined, else the act-without-write gate replans it as tool steps and the planner hunts for entries the context already holds (the run spent many more model calls than the context needed, and now spends far fewer). 2026-12-15 (later, read by a person on production-shaped cases): a request for one day's plan (the analyser's plans_one_day, beside plans_period) is answered from today alone with a one-day directive, no counts line and no week layout, with assumptions in one short sentence after the plan, since a week-shaped snapshot spread a day's blocks over several days and opened with a status line; clock times in a plan are its own proposal and need no source; an order's reply (user_intent act) is held to the settled standard whatever default-like shape the planner named (brief, readback), since a brief shape let a write turn add unasked next-up lines about other goals; an empty schedule read says nothing is scheduled (the end-to-end world now answers get_schedule in production's shape, so the placeholder that made the reply say the lookup returned nothing is gone); the detail-read gate no longer reads a practiced operation's name (place_goal_at_time) as a quest, which cost two planner steps and lost the plan shape on every plan turn.
- - 2026-12-22, standing rule from the owner ("What even is the length limit I never specified one"): no built-in sentence or character limit on any kind of reply, and no rewrite or trim that enforces one. Length applies only when the person, or a preference they set, asks for it, and even then completeness and truth come first. A reply read aloud keeps brevity as guidance, never by cutting.

**Metric ids:**
- [metric-guard-a-reply](#metric-for-judge-response-quality-guard-a-reply)
- [metric-judge-esoi-behavior](../../self/integrity/SPECS.md#metric-for-judge-response-quality-judge-esoi-behavior)

**Implementations:**
- [qar_guards](#judge-response-qualityqar_guards) (Production Guard Engines Under Test)
- [model_judge](#judge-response-qualitymodel_judge) (Rubric-Based Model Judge)
- [regex_only](#judge-response-qualityregex_only) (Regex-Check Floor)

**Interface name:** ReplyGuarding

**Selected:** [qar_guards](#judge-response-qualityqar_guards) (Production Guard Engines Under Test)

**Authoritative metric id:** [metric-guard-a-reply](#metric-for-judge-response-quality-guard-a-reply)

**Adopts:** @hub/judge-response-quality

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Out of scope:** text` to fill one): Out of scope, Tags, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Specializes, Problem ids, Ideal ids, Selected by.

### check-a-decision-with-independent-views

<!-- esoi-base: name=7abacb59 implementations=6ec007a5 selected=1c1ec38a adopts=f254df50 selected_by=3a717e50 -->

> Chosen now: `agreement_check` (it is the one selected).
> - Ruled out: Chat Reply Held to the Turn's Reads and Executed Actions, because: The old request loop is removed and the hub's request flow checks its own reply. Last commit holding this code: fadee15a21e828bd4f9692a5184be5aca2207b3a

**Name:** Check a decision with independent views

**Approach:**

**Purpose:**

**Description:**

**Measures of success:**

**Milestones:**

**Implementations:**
- agreement_check
- [chat_reply_views](#check-a-decision-with-independent-viewschat_reply_views) (Chat Reply Held to the Turn's Reads and Executed Actions)

**Selected:** agreement_check

**Adopts:** @hub/check-a-decision-with-independent-views

**Selected by:** set 2026-12-25 by ai (esoi specs set)

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Out of scope:** text` to fill one): Out of scope, Knowledge, Tags, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Specializes, Problem ids, Ideal ids, Metric ids, Interface name, Authoritative metric id.

### specify-what-work-settles

<!-- esoi-base: name=d3a6d714 knowledge=59d9f236 metric_ids=a1a1817d implementations=1f2b8598 interface_name=78b0832d selected=1f2b8598 authoritative_metric_id=a1a1817d adopts=4f1d3679 -->

> Chosen now: [A Chat's Quest as the Place](#specify-what-work-settleschat_on_a_quest) (it is the one selected).

**Name:** Specify what work settles

**Approach:**

**Purpose:**

**Description:**

**Measures of success:**

**Milestones:**

**Knowledge:** - 2026-12-26, evidence: scripts/checks/check_chat_applies_esoi.py on a real development quest, with real models and two people: 29 of 29 checks pass, 10 with changes made at once, 14 with changes that wait for a yes and 5 for a queued task whose finished report is given to the check, so there the work itself is not run; one real queued task beside it found the cause in its readings, raised one ask, and after the yes another member's next chat answered from it (each run stands in scripts/checks/results/chat_applies_esoi.jsonl of quest-backend). A step is added to a list of milestones that a person wrote with the words they said it in, since it leaves theirs as they were; a day that moves takes the place of the earlier one, and goes when its step is dropped.

**Metric ids:**
- [metric-settled-on-a-quest](#metric-for-specify-what-work-settles)

**Implementations:**
- [chat_on_a_quest](#specify-what-work-settleschat_on_a_quest) (A Chat's Quest as the Place)

**Interface name:** WorkSpecifying

**Selected:** [chat_on_a_quest](#specify-what-work-settleschat_on_a_quest) (A Chat's Quest as the Place)

**Authoritative metric id:** [metric-settled-on-a-quest](#metric-for-specify-what-work-settles)

**Adopts:** @hub/specify-what-work-settles

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Out of scope:** text` to fill one): Out of scope, Tags, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Specializes, Problem ids, Ideal ids, Selected by.

## Implementations

### check-goal-completion:qar_judges

<!-- esoi-base: name=94ef9f9c description=fc210141 advantages=120931fb disadvantages=9a8570b3 artifacts=840b4ae4 solution_id=d15fdf23 uses_solution_ids=61eb08a5 -->

**Name:** Production Judges Under a Scripted Provider

**Description:** Calls the real overseer, reach-judge parser and block builder, quest ranker and sufficiency helpers with a scripted provider that returns fixed output or raises, so only the deterministic halves are exercised.

**Advantages:** Fast, free and exact on the parts that must never fail, with failure injection. Selected because: core/reach_judge.py, core/quest_judge.py, core/overseer.py, core/sufficiency.py wired by core/orchestrator_judges.py

**Disadvantages:** Compared against a trusting baseline only, and it says nothing about what the real models decide.

**Artifacts:**
- [quest_ai_runner/intelligence/critical_thinking/area.py](area.py)

**Solution id:** [check-goal-completion](#check-goal-completion) (Check goal completion)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Archived.

### judge-response-quality:qar_guards

<!-- esoi-base: name=70c329c8 description=ccd1ab6a advantages=389e80c0 disadvantages=c555b795 artifacts=840b4ae4 solution_id=20157bc7 uses_solution_ids=61eb08a5 -->

**Name:** Production Guard Engines Under Test

**Description:** Calls the real link guard with a fake fetch table, link extraction, an in-memory recipe store and the pure anticipation functions directly, with no model or network.

**Advantages:** Deterministic and fast, and covers all three guards with the real code. Selected because: core/link_guard.py (build_link_guard), core/recipes.py, core/anticipation.py wired by config

**Disadvantages:** Does not show live behaviour of replay through a real model or real network noise, which other solutions own.

**Artifacts:**
- [quest_ai_runner/intelligence/critical_thinking/area.py](area.py)

**Solution id:** [judge-response-quality](#judge-response-quality) (Judge response quality)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Archived.

### run-applies-esoi:generic-doctrine

<!-- esoi-base: name=053c9ade description=3b73f98c advantages=3d2643d5 disadvantages=88da4314 artifacts=5e7446e2 solution_id=cddc0e40 uses_solution_ids=61eb08a5 -->

**Name:** Generic Method in the Standing Instructions

**Description:** Every deep run carries the same principles as required standing instructions, whatever the task serves.

**Advantages:** Carries the author's principles into every run with nothing to build.

**Disadvantages:** Large, and says nothing about the problem, ideal or metric the task serves.

**Artifacts:**
- [quest_ai_runner/intelligence/critical_thinking/goal_iteration.py](goal_iteration.py)

**Solution id:** [run-applies-esoi](#run-applies-esoi) (Apply ESOI in a run)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Archived.

### run-applies-esoi:slice-only

<!-- esoi-base: name=6cfc89d8 description=a4346efb advantages=eaf1a104 disadvantages=39bd1d22 artifacts=5e7446e2 solution_id=cddc0e40 uses_solution_ids=61eb08a5 -->

**Name:** Slice of the Specification Before the Task

**Description:** The brief gets the slice for the quest or solution the task serves, with the standing instructions kept short.

**Advantages:** Specific to the task and small.

**Disadvantages:** Needs a source for the slice for each kind of specification; built for a repository's ESOI records only.

**Artifacts:**
- [quest_ai_runner/intelligence/critical_thinking/goal_iteration.py](goal_iteration.py)

**Solution id:** [run-applies-esoi](#run-applies-esoi) (Apply ESOI in a run)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Archived.

### run-applies-esoi:slice-and-writeback

<!-- esoi-base: name=0e8584ba description=5a702f98 advantages=aeb2f431 disadvantages=efa7d816 artifacts=5e7446e2 solution_id=cddc0e40 uses_solution_ids=61eb08a5 -->

**Name:** Slice Before and Write-Back After

**Description:** The slice before the task, and the runner reads the metric before and after the work and writes the readings to the run's metric ledger, beside any result the worker records. The readings go to a per-run file of readings in a temporary folder (the metric ledger of docs/explanation/metric-results.md, core/metric_results.py) and onto the task report; a card's usage_count and last_outcome are set by FileContextStore.record from the kind of turn.

**Advantages:** Closes the loop so the next task starts from what this one learned. Selected because: Joshua directed on 2026-10-21 that every run's metric result before and after is recorded by code; the replay metric (task_replay) is not built, so this is a direction, not a measured win.

**Disadvantages:** Needs the measured replay to confirm it helps. Readings expire with the temporary folder and never reach the record; nothing says what moved; nothing makes a run fix a record it found wrong; a card's outcome is not tied to any metric.

**Artifacts:**
- [quest_ai_runner/intelligence/critical_thinking/goal_iteration.py](goal_iteration.py)

**Solution id:** [run-applies-esoi](#run-applies-esoi) (Apply ESOI in a run)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Archived.

### run-applies-esoi:writeback-on-the-record

<!-- esoi-base: name=12d948a7 description=e0b72ec8 advantages=567acb01 disadvantages=40f9c8ab solution_id=cddc0e40 -->

**Name:** Slice Before and Write-Back onto Each Record (Planned)

**Description:** Planned. The slice before the task as in slice-and-writeback; after it, the run's readings are appended to the results log with the run and the solution. A record the run found wrong or missing is edited directly in the same commit as the work, with the reason in the commit message, and the record's row in esoi/tracker/ (the review files esoi tracker build writes, one row per record) gets its tracking columns updated: last run in tracking_updated, outcome in tracking_status, movement, what moved and the reason for any change in tracking_notes. A card gets the same in usage_count, last_outcome and provenance. Only a change to the owner's own words (an intent's vision statement, the ideals the owner wrote) is raised as a proposal, and only the escalation triggers raise a decision request.

**Advantages:** One source of truth per kind, no new file per run, specifications kept current by the runs that use them, and people asked only when a change needs them.

**Disadvantages:** The tracking columns are filled by hand today, so a machine writer needs a lock for concurrent runs; a wrong edit is caught only by review of the history or by the metric; a run with no offline arm still has only a recorded reading.

**Solution id:** [run-applies-esoi](#run-applies-esoi) (Apply ESOI in a run)

> Not filled in (add a line such as `**Artifacts:** text` to fill one): Artifacts, Sub intent, Uses solution ids, Archived.

### translate-success-into-metrics:capped_model_draft

<!-- esoi-base: name=402b25b8 description=ccbd3eb4 advantages=f06b30ba disadvantages=b793e7d9 artifacts=840b4ae4 solution_id=fe1df797 uses_solution_ids=9bff2697 -->

**Name:** Capped Model Draft per Task (Today)

**Description:** A model drafts a metric from the task, bounded by a maximum number of calls per task.

**Advantages:** Built; the only arm that makes the model call.

**Disadvantages:** Not measured; its cost, time and value are unknown until the metric is built.

**Artifacts:**
- [quest_ai_runner/intelligence/critical_thinking/area.py](area.py)

**Solution id:** [translate-success-into-metrics](#translate-success-into-metrics) (Translate success into metrics)

**Uses solution ids:**
- [call-a-vendors-model](../../world/model_plumbing/SPECS.md#call-a-vendors-model) (Call a vendor's model)
- [quest-body](../../SPECS.md#quest-body) (Declare what Quest holds and can do)
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Archived.

### translate-success-into-metrics:ask_owner

<!-- esoi-base: name=9fe24e01 description=23d0083e advantages=0cecaa91 disadvantages=a35c805d artifacts=ebf7ac65 solution_id=fe1df797 uses_solution_ids=61eb08a5 -->

**Name:** Ask the Owner to Write It (Floor, Proposed)

**Description:** Proposed. No draft is made; the owner is asked for the metric.

**Advantages:** No cost; the metric is the owner's own words.

**Disadvantages:** Most tasks stay metric-less; not built.

**Artifacts:**
- [evaluation/components/draft_a_metric/impls/ask_owner.py](../../../evaluation/components/draft_a_metric/impls/ask_owner.py)

**Solution id:** [translate-success-into-metrics](#translate-success-into-metrics) (Translate success into metrics)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Archived.

### check-goal-completion:no_call_floor

<!-- esoi-base: name=75a71f86 description=de3fa82b advantages=b2b8dccf disadvantages=52ea5940 artifacts=4984c2d7 solution_id=d15fdf23 uses_solution_ids=61eb08a5 -->

**Name:** No-Call Floor of the Quest Ranker and Reach Judge

**Description:** The model call of each judge is dropped: the quest ranker falls back to the home quest and no reach verdict is stamped, so the planner plans as for a request inside the readable sources.

**Advantages:** Free and exact; the ablation that shows what the calls buy on hand-labelled cases.

**Disadvantages:** Says nothing about what the models decide.

**Artifacts:**
- [evaluation/components/judge_live_decisions/impls/no_call_floor.py](../../../evaluation/components/judge_live_decisions/impls/no_call_floor.py)

**Solution id:** [check-goal-completion](#check-goal-completion) (Check goal completion)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Archived.

### check-goal-completion:live_judges

<!-- esoi-base: name=7f5dafa8 description=c5e35ef0 advantages=bd989f0c disadvantages=87c6f93d artifacts=5feea938 solution_id=d15fdf23 uses_solution_ids=61eb08a5 -->

**Name:** Live Quest Ranker and Reach Judge on a Small Model

**Description:** The shipped quest-ranking and reach-judge prompts with a small model behind them (claude -p, cheapest tier), over hand-labelled cases on synthetic quests.

**Advantages:** Measures what the two judges decide, with per-call tokens, seconds and cost tagged by prompt id for justified_model_spend.

**Disadvantages:** Small case set; the cheapest tier is not the deployment's configured tier for the reach judge.

**Artifacts:**
- [evaluation/components/judge_live_decisions/impls/live_judges.py](../../../evaluation/components/judge_live_decisions/impls/live_judges.py)

**Solution id:** [check-goal-completion](#check-goal-completion) (Check goal completion)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Archived.

### run-applies-esoi:insitu_standing_instructions

<!-- esoi-base: name=4b10b2e7 description=61589fd8 advantages=0c018809 disadvantages=f2041b1f artifacts=dfc003ba solution_id=cddc0e40 uses_solution_ids=61eb08a5 -->

**Name:** Shipped Deep-Run Prompt with Standing Instructions

**Description:** Builds the real goal prompt, which includes the standing instructions as a required part, and runs it headless with every tool disabled, then has the model judge grade the stated plan. No runtime arm backs it: the standing instructions are text the agent reads and only this evaluation arm exercises them, so the evaluation arm stays selected.

**Advantages:** Closest measured stand-in for what ships, so it is the arm that earns the selection even on a tie. Selected because: TIE, kept by the stated reason: the metric does not separate the standing instructions from the plain in-situ prompt (the pass rates are inside the leaderboard's margin for sampled, model-judged runs and the instructions spend more tokens), so the arm stays because quest_ai_runner/prompts/evolvable_structure.md is what the deep run actually loads (standing deep-run instructions, generated from the skill by scripts/sync_standing_instructions.py), and the arms without it are not what ships

**Disadvantages:** Costs real model calls, spends extra tokens on the instructions, and scores only a described plan, not real edits.

**Artifacts:**
- [evaluation/components/esoi_behavior/impls/insitu_standing_instructions.py](../../../evaluation/components/esoi_behavior/impls/insitu_standing_instructions.py)

**Solution id:** [run-applies-esoi](#run-applies-esoi) (Apply ESOI in a run)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Archived.

### run-applies-esoi:insitu_plain

<!-- esoi-base: name=e0111fd3 description=6317e3e0 advantages=690b3289 disadvantages=b1a9446b artifacts=7d8e84b6 solution_id=cddc0e40 uses_solution_ids=61eb08a5 -->

**Name:** In-Situ Prompt Without the Instruction Layer

**Description:** The same headless, tool-less deep-run path with the standing-instructions layer emptied, so the only difference from the shipped arm is the layer itself. It is a baseline.

**Advantages:** Isolates the effect of the instruction layer cleanly and is cheaper in tokens.

**Disadvantages:** It is not what ships, and the model may already behave well on many scenarios without help.

**Artifacts:**
- [evaluation/components/esoi_behavior/impls/insitu_plain.py](../../../evaluation/components/esoi_behavior/impls/insitu_plain.py)

**Solution id:** [run-applies-esoi](#run-applies-esoi) (Apply ESOI in a run)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Archived.

### run-applies-esoi:standing_instructions

<!-- esoi-base: name=710a22c4 description=b038cee4 advantages=fb62bfe5 disadvantages=368bb348 artifacts=ead6cdc2 solution_id=cddc0e40 uses_solution_ids=61eb08a5 -->

**Name:** Chat-Completion Ablation with Instructions

**Description:** One plain model call per case with the instruction file as the system prompt, then the judge. It is an ablation that measures the instructions alone, outside the deep-run path.

**Advantages:** Simple and cheap to run, and it separates the instruction text from the surrounding prompt.

**Disadvantages:** A bare chat completion is not the setting the instructions ship in, so it should never be adopted on its own.

**Artifacts:**
- [evaluation/components/esoi_behavior/impls/standing_instructions.py](../../../evaluation/components/esoi_behavior/impls/standing_instructions.py)

**Solution id:** [run-applies-esoi](#run-applies-esoi) (Apply ESOI in a run)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Archived.

### run-applies-esoi:plain

<!-- esoi-base: name=6634cea8 description=a97834e9 advantages=e1d480ee disadvantages=9e505e10 artifacts=72208f31 solution_id=cddc0e40 uses_solution_ids=61eb08a5 -->

**Name:** Chat-Completion Baseline Without Instructions

**Description:** One call per case with a generic helpful-assistant system prompt, then the judge, so the gain from the instructions is a measured difference.

**Advantages:** Cheapest comparator and gives a clear zero-instruction reference.

**Disadvantages:** Not representative of the deep run, and a strong model may pass many cases without any help, which makes the gain look small.

**Artifacts:**
- [evaluation/components/esoi_behavior/impls/plain.py](../../../evaluation/components/esoi_behavior/impls/plain.py)

**Solution id:** [run-applies-esoi](#run-applies-esoi) (Apply ESOI in a run)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Archived.

### judge-response-quality:model_judge

<!-- esoi-base: name=cd981f8c description=66883c65 advantages=e3e5145d disadvantages=a7ba8881 artifacts=bc02e11d solution_id=20157bc7 uses_solution_ids=61eb08a5 -->

**Name:** Rubric-Based Model Judge

**Description:** A cheap-tier model call with tools off receives the scenario, expected behaviour, failure mode and reply, but never the regexes or reference replies, and returns a single JSON verdict. Unparseable output is a fail. No runtime arm backs it: the judge only scores the behavior this repository measures, so the evaluation arm stays selected.

**Advantages:** Grades behaviour in different words, resists vocabulary gaming, and generalises to new cases. Selected because: evaluation/components/esoi_behavior/judge.py (build_judge), used by every judged esoi_behavior arm

**Disadvantages:** Can favour its own phrasing when it is the same model as the replies, costs a call per reply, and is only as good as the case author's rubric.

**Artifacts:**
- [evaluation/components/esoi_judge/impls/model_judge.py](../../../evaluation/components/esoi_judge/impls/model_judge.py)

**Solution id:** [judge-response-quality](#judge-response-quality) (Judge response quality)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Archived.

### judge-response-quality:regex_only

<!-- esoi-base: name=f084c45c description=0b93b999 advantages=6b7bfdc3 disadvantages=a53c4b6a artifacts=c7e262cf solution_id=20157bc7 uses_solution_ids=61eb08a5 -->

**Name:** Regex-Check Floor

**Description:** Passes a reply when every required pattern matches and no forbidden pattern does, with no model call. It is a baseline.

**Advantages:** Free, instant and fully deterministic.

**Disadvantages:** Agrees with the labels almost by construction since the same author wrote both, and it rewards the right words rather than the right action.

**Artifacts:**
- [evaluation/components/esoi_judge/impls/regex_only.py](../../../evaluation/components/esoi_judge/impls/regex_only.py)

**Solution id:** [judge-response-quality](#judge-response-quality) (Judge response quality)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Archived.

### apply-changes-to-esoi-specifications:quest_spec_records

<!-- esoi-base: name=f62a95f7 description=e1a8157d advantages=5a22fe5a disadvantages=74a5308c artifacts=9adac9a3 solution_id=5cb71025 uses_solution_ids=61eb08a5 -->

**Name:** Edit a Quest's Specification in Quest

**Description:** The hub's field edit and ensure-one additions with Quest as the records location: the quest's problems, ideals, solutions, implementations, metrics and milestones are read and written through Quest's specification endpoints, under Quest's own access, autopilot, edited-by-a-person and approval rules. An edit Quest holds for the owner is reported as proposed, never as done. The tool and the prompts that propose or create solutions say to keep an intent's solutions in priority order (what it needs first, and what others depend on, comes first), to place a new one by priority rather than append it (a created solution is sent to Quest with the id of the solution it comes before, and last when none is named; the rule text is the hub's prompt standard), and to elaborate a solution only through a sub-intent.

**Advantages:** The edit is made where the person sees and edits the specification, with nothing copied to files, and a repeat adds nothing.

**Disadvantages:** Only as able as the Quest account behind it: a quest with autopilot off, a field a person edited or a row derived from the quest's own fields is refused or held for approval.

**Artifacts:**
- [quest_ai_runner/intelligence/critical_thinking/esoi_application/quest_spec_edit.py](esoi_application/quest_spec_edit.py)

**Solution id:** [apply-changes-to-esoi-specifications](#apply-changes-to-esoi-specifications) (Apply changes to ESOI specifications)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Archived.

### apply-changes-to-esoi-specifications:metric_source

<!-- esoi-base: name=012c8612 description=87d0f3b6 advantages=d9af3468 disadvantages=4658c841 artifacts=63a1166d solution_id=5cb71025 uses_solution_ids=61eb08a5 -->

**Name:** Read a Metric's Current Value from Its Named Source

**Description:** A metric or solution record names its source in the source column; the lane's config maps that name to a read-only command printing {value, as_of, source, detail}. The read_metric_source tool runs it, and the milestone flow keeps one 'Current value: <value> (as of <date>, from <source label>)' line in the keyed next-step goal, replaced in place on a repeat. A dry run lets exactly the configured commands start. The refresh step (metric_refresh) is the one writer of a measured value: for each metric record of a quest that names a source it reads the source and writes the reading as the record's leading 'Current value:' line with measured_through set, keeping the rest of the text; it runs in the autopilot pass's ESOI readiness step and on demand (QuestClient.refresh_metric_values), so a quest's measured values come from its metric records alone.

**Advantages:** The value is what the source computes, with the day it covers and a label a person can check; a repeat updates the same line of the same goal; a new source is a config entry and a script, with no change to the brain. A repeat writes nothing; a reading older than the record's is left alone.

**Disadvantages:** Only as good as the command behind it: a command that fails or prints something else is a gap, so the previous line stays and the reply says the value is unread. The config is the author's word that the command only reads. A field a person edited stays theirs (the refresh reports the refusal).

**Artifacts:**
- [quest_ai_runner/intelligence/critical_thinking/esoi_application/tools_metric_source.py](esoi_application/tools_metric_source.py)

**Solution id:** [apply-changes-to-esoi-specifications](#apply-changes-to-esoi-specifications) (Apply changes to ESOI specifications)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Archived.

### check-a-decision-with-independent-views:chat_reply_views

<!-- esoi-base: name=e1372dc9 description=de0df8d0 advantages=07989702 disadvantages=cb2fbcdc solution_id=fa6bda49 uses_solution_ids=61eb08a5 archived=7e9d1df7 -->

**Name:** Chat Reply Held to the Turn's Reads and Executed Actions

**Description:** Before a chat reply is sent, the hub's agreement check runs three cheap-tier views in parallel, each shown only its own evidence: a statement that something was read against the turn's reads, a statement that a change was made against the executed-action record written from the tools' receipts, and a question put to a person against who is in the conversation. A span an independent call confirms fails is rewritten or removed alone, with the evidence that contradicts it. Off unless the reply_check setting is on.

**Advantages:** Holds a reply to the record by structure, with a small model that sees one kind of evidence at a time; repairs only the failing span; spends calls only when a view finds a span.

**Disadvantages:** Costs a call per view; the views are only as good as the turn's record of reads and actions; not yet measured on the chat evaluation, so it stays off.

**Solution id:** [check-a-decision-with-independent-views](#check-a-decision-with-independent-views) (Check a decision with independent views)

**Uses solution ids:**
- @esoi/evolve-python-code

**Archived:** 2026-12-25: retired; The old request loop is removed and the hub's request flow checks its own reply. Last commit holding this code: fadee15a21e828bd4f9692a5184be5aca2207b3a

> Not filled in (add a line such as `**Artifacts:** text` to fill one): Artifacts, Sub intent.

### apply-changes-to-esoi-specifications:derived_flag

<!-- esoi-base: name=60f0c976 description=c6697f94 advantages=9f95cbd5 disadvantages=1989e195 artifacts=9a1abb0a solution_id=5cb71025 uses_solution_ids=61eb08a5 -->

**Name:** Skip a Quest's Own Rows by the Wire Derived Flag

**Description:** The autopilot's esoi step (autopilot_esoi.py) and the metric refresh (metric_refresh.py) leave out a spec record Quest marks derived true, the rows computed from the quest's own fields such as the Outcome ideal anchor, because those are edited as quest fields, not as records. They read the derived flag Quest sends on each record; a record id's derived: prefix no longer says anything now that anchor records have ordinary ids. Commit bf55ce73, cases in tests/test_autopilot_esoi.py and tests/test_quest_spec_edit.py.

**Advantages:** A derived row is never edited or refreshed by mistake, whatever its id looks like.

**Disadvantages:** Relies on Quest sending the derived flag on every record; a record without it counts as stored.

**Artifacts:**
- [quest_ai_runner/intelligence/critical_thinking/esoi_application/autopilot_esoi.py](esoi_application/autopilot_esoi.py)

**Solution id:** [apply-changes-to-esoi-specifications](#apply-changes-to-esoi-specifications) (Apply changes to ESOI specifications)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Archived.

### specify-what-work-settles:chat_on_a_quest

<!-- esoi-base: name=13ecb19c description=820fd348 advantages=e48e3ec1 disadvantages=11ed8da0 artifacts=f60cd6b1 solution_id=63b8f37f uses_solution_ids=61eb08a5 -->

**Name:** A Chat's Quest as the Place

**Description:** The hub's solution bound to the quest a chat is on. A chat starts from what the quest has specified, and what it settles goes into that quest, where everybody on it can read and change it: a rule or a reason into the knowledge of the solution it bears on, a milestone they say is reached is marked. Where changes wait for the person's yes, it is worked out on a copy in memory and put up as one ask, which their yes carries out. The name and the vision of a quest are never written.

**Advantages:** Nobody has to ask for it or say a thing twice, and others on the quest have it too. The person's own setting decides whether a yes comes first.

**Disadvantages:** A quest with no solution and nothing said about one keeps nothing from a bare rule. A chat on no quest or on several, and one that others read, goes without it. A queued task puts up only what its work found, always as one ask, since the words of its brief can be an AI's own: a rule in the brief is not kept. A chat doesn't keep what the reply itself found out, only what the person said.

**Artifacts:**
- [quest_ai_runner/consciousness/request_intake/chat_specifications.py](../../consciousness/request_intake/chat_specifications.py)
- [quest_ai_runner/body/internal_context/quest/quest_specifications.py](../../body/internal_context/quest/quest_specifications.py)
- [quest_ai_runner/body/internal_context/quest/quest_specification_draft.py](../../body/internal_context/quest/quest_specification_draft.py)

**Solution id:** [specify-what-work-settles](#specify-what-work-settles) (Specify what work settles)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Archived.

## Metrics

### Metric for Detect a stalled run

<!-- esoi-base: purpose=a5d7701a cascading_conditionals=59985653 formula=88b2b32d cascading_conditionals_when=458cccd1 solution_ids=167777f2 measuring_solution_ids=95fcc457 command=2c698537 parent_metric_ids=bcf2d507 -->

**Metric id:** metric-detect-a-stalled-run · **Measures:** [detect-a-stalled-run](../../world/tools/SPECS.md#detect-a-stalled-run)

**Formula:** [(measurement-harness, 0.25), (labelled-answer-check, 0.25), (real-use-replay, 0.25), (resource-metering, 0.25)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness))
> - **labelled-answer-check** ([labelled-answer-check](../../self/measuring_methods/SPECS.md#labelled-answer-check))
> - **real-use-replay** ([real-use-replay](../../self/measuring_methods/SPECS.md#real-use-replay))
> - **resource-metering** ([resource-metering](../../self/measuring_methods/SPECS.md#resource-metering))

**Purpose:** The pass rate, passed cases out of cases run, of each implementation on the same cases, with the recorded cost as the tie-break; each run is one row of the results file pinned to the commit and the cases hash, and the leaderboard compares rows only when the hash matches. Cannot see: The production reviewer is scored through one-shot claude -p, which needs the claude CLI and one small call per log. The rule floor was written with the cases in view and has no held-out set, so its score is an optimistic ceiling for a rule, not a blind result.

**Cascading conditionals:**
- idea [kind=idea | scale=default | tier=1]
  - **When:** a new alternative is described: rate its description on the five questions of the scale before it is built
- offline [sample=full | real=no | gate=competitive | tier=2]
  - **When:** the rule_floor no-model floor arm of deep_review runs the whole case set with no model call, validating the cases and scorer before any model is paid for
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When:** a single real case runs end to end and is hand-read
- live [real=yes | max-age-days=90 | tier=4]
  - **When:** a person approved the spend under the metric run policy

**Solution ids:**
- [detect-a-stalled-run](../../world/tools/SPECS.md#detect-a-stalled-run) (Detect a stalled run)

**Measuring solution ids:**
- [measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)
- [labelled-answer-check](../../self/measuring_methods/SPECS.md#labelled-answer-check)
- [real-use-replay](../../self/measuring_methods/SPECS.md#real-use-replay)
- [resource-metering](../../self/measuring_methods/SPECS.md#resource-metering)

**Command:** esoi run deep_review --impl live_reviewer

**Parent metric ids:**
- [metric-think-critically](../../SPECS.md#metric-for-think-critically-about-a-request)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Expiration, Parameters, Ideal ids.

### Metric for Check goal completion

<!-- esoi-base: purpose=22a5ef17 cascading_conditionals=9ee05a53 formula=99ce181c cascading_conditionals_when=f88f580c solution_ids=d15fdf23 measuring_solution_ids=ef3edf3e command=84961188 parent_metric_ids=bcf2d507 -->

**Metric id:** metric-judge-a-decision · **Measures:** [check-goal-completion](#check-goal-completion)

**Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness))
> - **scripted-check** ([scripted-check](../../self/measuring_methods/SPECS.md#scripted-check))

**Purpose:** The pass rate, passed cases out of cases run, of the live implementation on the rule's cases, recorded as a row of the results file pinned to the commit and the cases hash; a rule holds or does not, so the implementations are never ranked and a deliberately broken baseline must fail the same cases. Cannot see: The deterministic halves are scripted against a trusting baseline; what the models decide is measured by overseer_signals.

**Cascading conditionals:**
- idea [kind=idea | scale=default | tier=1]
  - **When:** a new alternative is described: rate its description on the five questions of the scale before it is built
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When:** the qar_judges offline arm of judges runs the whole case set with no model call, validating the cases and scorer before any model is paid for
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When:** a single real case runs end to end and is hand-read
- live [real=yes | max-age-days=90 | tier=4]
  - **When:** a person approved the spend under the metric run policy

**Solution ids:**
- [check-goal-completion](#check-goal-completion) (Check goal completion)

**Measuring solution ids:**
- [measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)
- [scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)

**Command:** esoi run judges --impl qar_judges; esoi run judge_live_decisions --impl live_judges

**Parent metric ids:**
- [metric-think-critically](../../SPECS.md#metric-for-think-critically-about-a-request)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Expiration, Parameters, Ideal ids.

### Metric for Judge response quality (guard-a-reply)

<!-- esoi-base: purpose=71149d86 cascading_conditionals=4a64665a formula=99ce181c cascading_conditionals_when=5df869b9 solution_ids=20157bc7 measuring_solution_ids=ef3edf3e command=09e27f27 parent_metric_ids=bcf2d507 -->

**Metric id:** metric-guard-a-reply · **Measures:** [judge-response-quality](#judge-response-quality)

**Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness))
> - **scripted-check** ([scripted-check](../../self/measuring_methods/SPECS.md#scripted-check))

**Purpose:** The pass rate, passed cases out of cases run, of the live implementation on the rule's cases, recorded as a row of the results file pinned to the commit and the cases hash; a rule holds or does not, so the implementations are never ranked and a deliberately broken baseline must fail the same cases. Cannot see: The replay engine's live behaviour (right tool and arguments through a real model) belongs to replay-known-operations.

**Cascading conditionals:**
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When:** the qar_guards offline arm of reply_guards runs the whole case set with no model call

**Solution ids:**
- [judge-response-quality](#judge-response-quality) (Judge response quality)

**Measuring solution ids:**
- [measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)
- [scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)

**Command:** esoi run reply_guards --impl qar_guards

**Parent metric ids:**
- [metric-think-critically](../../SPECS.md#metric-for-think-critically-about-a-request)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Expiration, Parameters, Ideal ids.

### Metric for Run Quest work unasked when allowed (gate-an-autopilot-pass)

<!-- esoi-base: purpose=f9d1b210 cascading_conditionals=4a64665a formula=99ce181c cascading_conditionals_when=bd25fd54 solution_ids=1ce268fe measuring_solution_ids=ef3edf3e command=8f634ac7 parent_metric_ids=bcf2d507 -->

**Metric id:** metric-gate-an-autopilot-pass · **Measures:** [quest-autopilot](../../../esoi/run-and-cost-declaration/SPECS.md#quest-autopilot)

**Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness))
> - **scripted-check** ([scripted-check](../../self/measuring_methods/SPECS.md#scripted-check))

**Purpose:** The pass rate, passed cases out of cases run, of the live implementation on the rule's cases, recorded as a row of the results file pinned to the commit and the cases hash; a rule holds or does not, so the implementations are never ranked and a deliberately broken baseline must fail the same cases. Cannot see: Only the decision to run is scored. When a run is due is the backend's scheduler and the hub's Proactivity, and what the run writes once it goes ahead is unmeasured beyond size (assemble-a-prompt).

**Cascading conditionals:**
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When:** the live_pass offline arm of gate_an_autopilot_pass runs the whole case set with no model call

**Solution ids:**
- [quest-autopilot](../../../esoi/run-and-cost-declaration/SPECS.md#quest-autopilot) (Run Quest work unasked when allowed)

**Measuring solution ids:**
- [measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)
- [scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)

**Command:** esoi run gate_an_autopilot_pass --impl live_pass

**Parent metric ids:**
- [metric-think-critically](../../SPECS.md#metric-for-think-critically-about-a-request)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Expiration, Parameters, Ideal ids.

### Metric for Guide toward longer-term outcomes

<!-- esoi-base: purpose=2c6b58bd cascading_conditionals=b82d074d formula=6fe32c5e cascading_conditionals_when=951c85e9 solution_ids=46417f79 measuring_solution_ids=f643791d ideal_ids=ac4a9e9e command=9352692a parent_metric_ids=bcf2d507 -->

**Metric id:** metric-ground-in-intent · **Measures:** [guide-toward-longer-term-outcomes](../higher_mind/objectives/SPECS.md#guide-toward-longer-term-outcomes)

**Formula:** [(measurement-harness, 0.25), (judge-response-quality, 0.25), (resource-metering, 0.25), (when-metrics-are-run, 0.25)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness))
> - **Judge response quality** ([judge-response-quality](#judge-response-quality))
> - **resource-metering** ([resource-metering](../../self/measuring_methods/SPECS.md#resource-metering))
> - **when-metrics-are-run** ([when-metrics-are-run](../../self/measuring_methods/SPECS.md#when-metrics-are-run))

**Purpose:** The pass rate of each arm on the same cases, with input tokens per passing case as the tie-break, as rows of the results file pinned to the commit and the cases hash. The intent_grounding cases are not built yet; the arms are run by decision under the metric run policy. Cannot see: The intent_grounding cases are not built yet; the arms are run by decision under the metric run policy. Both intent_grounding arms generate through a model. Build needed: a scripted-ideal-reply arm that scores the framed prompt without a model.

**Cascading conditionals:**
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When:** a single real case runs end to end and is hand-read

**Solution ids:**
- [guide-toward-longer-term-outcomes](../higher_mind/objectives/SPECS.md#guide-toward-longer-term-outcomes) (Guide toward longer-term outcomes)

**Measuring solution ids:**
- [measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)
- [judge-response-quality](#judge-response-quality) (Judge response quality)
- [resource-metering](../../self/measuring_methods/SPECS.md#resource-metering)
- [when-metrics-are-run](../../self/measuring_methods/SPECS.md#when-metrics-are-run)

**Ideal ids:**
- [ideal-purposeful-work](../SPECS.md#ideal-purposeful-work) (Purposeful Work)

**Command:** esoi run intent_grounding --impl frame_line

**Parent metric ids:**
- [metric-think-critically](../../SPECS.md#metric-for-think-critically-about-a-request)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Expiration, Parameters.

### Metric for Apply ESOI in a run (iterate-by-spec)

<!-- esoi-base: purpose=e0f7391f formula=4cd3582a solution_ids=cddc0e40 measuring_solution_ids=1e0d122d ideal_ids=ac4a9e9e command=e4f6d11d parent_metric_ids=bcf2d507 -->

**Metric id:** metric-iterate-by-spec · **Measures:** [run-applies-esoi](#run-applies-esoi)

**Formula:** [(measurement-harness, 0.3333), (resource-metering, 0.3333), (when-metrics-are-run, 0.3333)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness))
> - **resource-metering** ([resource-metering](../../self/measuring_methods/SPECS.md#resource-metering))
> - **when-metrics-are-run** ([when-metrics-are-run](../../self/measuring_methods/SPECS.md#when-metrics-are-run))

**Purpose:** Each arm on the same replayed tasks, recorded as rows pinned to the commit and the cases hash. The task_replay cases are not built yet; the arms are run by decision under the metric run policy. Cannot see: The task_replay cases are not built yet; the arms are run by decision under the metric run policy.

**Cascading conditionals:**

**Solution ids:**
- [run-applies-esoi](#run-applies-esoi) (Apply ESOI in a run)

**Measuring solution ids:**
- [measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)
- [resource-metering](../../self/measuring_methods/SPECS.md#resource-metering)
- [when-metrics-are-run](../../self/measuring_methods/SPECS.md#when-metrics-are-run)

**Ideal ids:**
- [ideal-purposeful-work](../SPECS.md#ideal-purposeful-work) (Purposeful Work)

**Command:** esoi run task_replay --impl slice_and_writeback

**Parent metric ids:**
- [metric-think-critically](../../SPECS.md#metric-for-think-critically-about-a-request)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Expiration, Parameters.

### Metric for Apply ESOI in a run (track-runs-on-records)

<!-- esoi-base: purpose=38056238 formula=0099c5fa solution_ids=cddc0e40 measuring_solution_ids=554efb0d command=b31c1382 parent_metric_ids=95f5d7b7 -->

**Metric id:** metric-track-runs-on-records · **Measures:** [run-applies-esoi](#run-applies-esoi)

**Formula:** [(measurement-harness, 1)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness))

**Purpose:** Each arm on the same runs, one row per run in the results log pinned to the commit and the cases hash.

**Cascading conditionals:**

**Solution ids:**
- [run-applies-esoi](#run-applies-esoi) (Apply ESOI in a run)

**Measuring solution ids:**
- [measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)

**Command:** esoi run record_tracking

**Parent metric ids:**
- [metric-iterate-by-spec](#metric-for-apply-esoi-in-a-run-iterate-by-spec)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Expiration, Parameters, Ideal ids.

### Metric for Translate success into metrics

<!-- esoi-base: purpose=f5bc8f29 cascading_conditionals=59985653 formula=a9ea0217 cascading_conditionals_when=8faeb117 solution_ids=fe1df797 measuring_solution_ids=616bdf07 command=1a74ea5d parent_metric_ids=bcf2d507 -->

**Metric id:** metric-draft-a-metric · **Measures:** [translate-success-into-metrics](#translate-success-into-metrics)

**Formula:** [(measurement-harness, 0.25), (outcome-observation, 0.25), (resource-metering, 0.25), (when-metrics-are-run, 0.25)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness))
> - **outcome-observation** ([outcome-observation](../../self/measuring_methods/SPECS.md#outcome-observation))
> - **resource-metering** ([resource-metering](../../self/measuring_methods/SPECS.md#resource-metering))
> - **when-metrics-are-run** ([when-metrics-are-run](../../self/measuring_methods/SPECS.md#when-metrics-are-run))

**Purpose:** Per implementation on the same cases, with cost per use and time per use; one row per run pinned to the commit and the cases hash. NOT BUILT: unmeasured until its arm exists. Cannot see: Not built: no case set or arm exists yet. Acceptance can reflect fatigue as much as quality, and an accepted metric may still be a poor one; whether the metric later moved is outside it.

**Cascading conditionals:**
- idea [kind=idea | scale=default | tier=1]
  - **When:** a new alternative is described: rate its description on the five questions of the scale before it is built
- offline [sample=full | real=no | gate=competitive | tier=2]
  - **When:** the ask_owner no-model floor arm of draft_a_metric runs the whole case set with no model call, validating the cases and scorer before any model is paid for
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When:** a single real case runs end to end and is hand-read
- live [real=yes | max-age-days=90 | tier=4]
  - **When:** a person approved the spend under the metric run policy

**Solution ids:**
- [translate-success-into-metrics](#translate-success-into-metrics) (Translate success into metrics)

**Measuring solution ids:**
- [measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)
- [outcome-observation](../../self/measuring_methods/SPECS.md#outcome-observation)
- [resource-metering](../../self/measuring_methods/SPECS.md#resource-metering)
- [when-metrics-are-run](../../self/measuring_methods/SPECS.md#when-metrics-are-run)

**Command:** esoi run draft_a_metric --impl capped_model_draft

**Parent metric ids:**
- [metric-think-critically](../../SPECS.md#metric-for-think-critically-about-a-request)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Expiration, Parameters, Ideal ids.

### Metric for Run Quest work unasked when allowed (goal-routing)

<!-- esoi-base: purpose=dd106351 cascading_conditionals=1e245266 formula=03289ec4 cascading_conditionals_when=fccc58e3 solution_ids=1ce268fe measuring_solution_ids=fe5f27e4 command=b0d1e4f2 parent_metric_ids=bcf2d507 -->

**Metric id:** metric-quest-autopilot-goal-routing · **Measures:** [quest-autopilot](../../../esoi/run-and-cost-declaration/SPECS.md#quest-autopilot)

**Formula:** [(measurement-harness, 0.3333), (labelled-answer-check, 0.3333), (scripted-check, 0.3333)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness))
> - **labelled-answer-check** ([labelled-answer-check](../../self/measuring_methods/SPECS.md#labelled-answer-check))
> - **scripted-check** ([scripted-check](../../self/measuring_methods/SPECS.md#scripted-check))

**Purpose:** The pass rate, passed cases out of cases run, of the live implementation on the rule's cases, recorded as a row of the results file pinned to the commit and the cases hash; a rule holds or does not, so the implementations are never ranked and a deliberately broken baseline must fail the same cases. Cannot see: How well a real fast-tier judge reads scope is not measured here; it is the same cases run with a model provider, by decision.

**Cascading conditionals:**
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When:** the offline_routing offline arm of route_goals_to_autopilots runs the whole case set with no model call
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When:** a single real case runs end to end with the lane's fast-tier judge and is hand-read

**Solution ids:**
- [quest-autopilot](../../../esoi/run-and-cost-declaration/SPECS.md#quest-autopilot) (Run Quest work unasked when allowed)

**Measuring solution ids:**
- [measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)
- [labelled-answer-check](../../self/measuring_methods/SPECS.md#labelled-answer-check)
- [scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)

**Command:** esoi run route_goals_to_autopilots --impl offline_routing

**Parent metric ids:**
- [metric-think-critically](../../SPECS.md#metric-for-think-critically-about-a-request)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Expiration, Parameters, Ideal ids.

### Metric for Specify what work settles

<!-- esoi-base: purpose=a54b567f limitations=8707e7e8 cascading_conditionals=1c5a2d65 formula=0099c5fa cascading_conditionals_when=3e3e8077 solution_ids=63b8f37f measuring_solution_ids=554efb0d command=31f5d132 -->

**Metric id:** metric-settled-on-a-quest · **Measures:** [specify-what-work-settles](#specify-what-work-settles)

**Formula:** [(measurement-harness, 1)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness))

**Purpose:** Ensures that a quest holds what its people settled in a chat, that the next chat of anyone on it follows that, and that nothing is changed without the yes a person asked to give.

**Limitations:** One invented quest with two people says that it works from end to end, not how often it does for real people.

**Cascading conditionals:**
- idea [kind=idea | scale=default | tier=1]
  - **When:** a new alternative is described
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When:** the code changed: tests/test_quest_specifications.py, with a scripted model and a quest in memory
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When:** a real chat on a development quest, with changes made at once and with changes that wait for a yes
- staged [sample=sample:30 | real=yes | min-pass-rate=0.9 | max-age-days=90 | tier=4]
  - **When:** the real case passed and a release calls for it

**Solution ids:**
- [specify-what-work-settles](#specify-what-work-settles) (Specify what work settles)

**Measuring solution ids:**
- [measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)

**Command:** python scripts/checks/check_chat_applies_esoi.py (in the backend of the deployment)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Expiration, Parameters, Ideal ids, Parent metric ids.
