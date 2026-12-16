# Specifications of mind

**Mind**
*Generated from the CSV files in this folder by `esoi check --write-docs` (or `esoi specs pages`). You may edit the fields below, here on GitHub or in an editor: write each field as `**Name**: text`, a list as bullets, a new specification as a `### new` heading with its fields under the kind it belongs to. A field written by a person carries `[human]` inside its bold name (generated; leave it as it is). Then run `esoi specs apply`, which writes your changes into the CSV files; `esoi check` reports a page with changes not yet applied. Lines that start with `>` are generated and are not read back.*

**Go to**: [Overview of this folder](README.md) · Parent intent: [Intelligence](../SPECS.md#intelligence)

## Intent

### mind

<!-- esoi-base: name=a765af77 vision_statement=17d300b8 implements=4b1d91a8 opportunities=68c39a73 uses_solution_ids=c256155f artifacts=de9bcc59 description=a3507a5e advantages=62b21a88 disadvantages=bf936eed solution_coherence=6f2f750d -->

**Name**: Mind

**Vision statement**: Each request is thought through step by step from everything its work has established so far.

**Implements**: [the-mind](../SPECS.md#the-mind) (Mind)

**Opportunities**: The loop's prompt can be rebuilt for each step from a template, cached head and context layers, the newest observations in full and older ones in one line, so a step's input stays small while the final answer still sees everything. That opens questions the parent solution does not ask: how much of the earlier steps a planner must see to keep continuity (from the second step the selected arm replaces the transcript with a short note that refers to step one, and its continuity is unmeasured), how a person is kept informed while a turn works (a first line, interim replies, the trail of what was done) without paying a model call for every line, and how a request that worked before skips the loop by replaying its known steps.

**Uses solution ids**:
- [model-tier-chooser](../../world/model_plumbing/SPECS.md#model-tier-chooser) (Model Tier Chooser)
- [quest-self](../../SPECS.md#quest-self) (Quest Self)

**Artifacts**:
- [quest_ai_runner/intelligence/mind/area_mind.py](area_mind.py)

**Description**: Each step is a fresh planner call built from the template, the cached head and context layers, the newest observations in full and older ones in one line; from the second step the transcript and the context block are replaced by a short note that refers to step one.

**Advantages**: Built and selected; the smallest planner input per step; the final answer still sees everything.

**Disadvantages**: From the second step the planner sees neither the transcript nor the context block, and is told it saw them; continuity across steps is unmeasured.

**Solution coherence**: Mind works one request in steps, each building on what the earlier ones established. Context Intake takes in what was prepared for the request and what workers brought back, as one view. Planner decides where the request goes, whether to answer it, use a tool or hand it to deep work. Replay Known Operations repeats a request that worked before without planning it again. Quest Work Shown tells the person what the assistant is doing. Reply In Steps sends an interim message when an attempt has not met the goal. Show Progress chooses what the person sees of a run by how they follow it.

> Not filled in (add a line such as `**Solution diagram**: text` to fill one): Solution diagram.

## Problems

### prob-progress-unreadable

<!-- esoi-base: name=5695f96a description=095e1cf6 who_has_it=7da0e7bd significance=7b0b14ea impediment=0649f8c8 workarounds=1adb105e solution_ids=0b09f5dc ideal_ids=593d2407 parent_problem_ids=7c37f46d -->

**Name**: Unreadable Work

**Description**: A person cannot see what their AI is doing for them: whether background work is moving, or what an answer rests on.

**Who has it**: People and teammates watching a live chat or a background run, and people who read an answer about their own goals, notes and decisions.

**Significance**: A silent run looks like a failure, so people interrupt work that was going fine, repeat the request or give up, and a stuck run can go unnoticed. An answer whose path is hidden is harder to trust or correct than the same answer shown with the work behind it.

**Impediment**: What is shown has to be true to what the run did, so it cannot be invented; the same event stream suits a live viewer, a background milestone feed and a log; the trace of a turn is long and mostly noise; and an explanation a model writes can sound right and be wrong.

**Workarounds**: Raw log tailing, spinners, per-step messages and a final summary only; progress sinks that show every event while a person watches and milestones once the run is in the background; interim replies for an attempt that did not meet the goal; the work trace shown beside a reply; linking sources.

**Solution ids**:
- [quest-work-shown](#quest-work-shown) (Quest Work Shown)
- [detect-a-stalled-run](../../world/tools/SPECS.md#detect-a-stalled-run) (Detect A Stalled Run)
- [reply-in-steps](#reply-in-steps) (Reply In Steps)
- [show-progress](#show-progress) (Show Progress)

**Ideal ids**:
- [ideal-legible-progress](#ideal-legible-progress) (Legible Work)

**Parent problem ids**:
- [QP3](../../consciousness/SPECS.md#qp3) (Decisions Not Reaching The Person)

> Not filled in (add a line such as `**Constraints**: text` to fill one): Constraints.

### prob-general-question-answered-as-records-question

<!-- esoi-base: name=4b0ba7ad description=acc99922 who_has_it=83c3fe49 significance=7fefb3f8 impediment=a0b165d2 workarounds=9e1dc93a solution_ids=244b8435 ideal_ids=927f5517 parent_problem_ids=7c37f46d -->

**Name**: General Question Answered As A Records Question

**Description**: A person asks a general question (how to practice, learn or improve something) inside a quest, and the answer is a decline ("your records do not cover this") or a thin line, or reads the question in an everyday sense instead of the quest's own subject.

**Who has it**: People who ask their AI for practical help on the subject of their own quest.

**Significance**: The most common useful question is the one the records cannot settle, and a declined or generic answer teaches the person the assistant is of no use outside their data.

**Impediment**: The same words are a records question in one turn and a general one in the next; a reply standard written for records questions (three sentences, no list) fits it badly; a declined answer is stored and retrieved back into later turns; and a question's terms mean what the quest's subject says they mean.

**Workarounds**: A reply voice rule against declining; a longer answer when the person asks for detail.

**Solution ids**:
- [planner](#planner) (Planner)

**Ideal ids**:
- [ideal-answers-in-the-sense-of-the-quest](#ideal-answers-in-the-sense-of-the-quest) (Answers In The Quest's Own Sense)

**Parent problem ids**:
- [QP3](../../consciousness/SPECS.md#qp3) (Decisions Not Reaching The Person)

> Not filled in (add a line such as `**Constraints**: text` to fill one): Constraints.

## Ideals

### ideal-legible-progress

<!-- esoi-base: name=f9bfb7da principle=348b14f6 state_description=250a3470 hints_of_measurement=e9409967 problem_ids=2f53e786 solution_ids=50e7e793 parent_ideal_ids=5d98769f -->

**Name**: Legible Work

**Principle**: A person can see what their AI is doing for them and what an answer rests on, as much as they need and no more, for the mode they are in.

**State description**: A live viewer sees every step, a background viewer sees milestones and the requests meant for them, a turn that cannot finish yet says whether work continues and what only the person can do, and an answer shows how it was reached; nothing important is buried.

**Hints of measurement**: For each mode, the set of events shown against the set that mode defines; on turns that did not finish, whether the person can tell what happens next; on answers, whether the stated basis matches what the turn read.

**Problem ids**:
- [prob-progress-unreadable](#prob-progress-unreadable) (Unreadable Work)

**Solution ids**:
- [quest-work-shown](#quest-work-shown) (Quest Work Shown)
- [reply-in-steps](#reply-in-steps) (Reply In Steps)
- [show-progress](#show-progress) (Show Progress)
- [detect-a-stalled-run](../../world/tools/SPECS.md#detect-a-stalled-run) (Detect A Stalled Run)

**Parent ideal ids**:
- [QI3](../../consciousness/SPECS.md#qi3) (Trusted Autonomy)

### ideal-answers-in-the-sense-of-the-quest

<!-- esoi-base: name=ed618dbd principle=453cafff state_description=2b6e0ab1 hints_of_measurement=a7428169 problem_ids=e5f739ea solution_ids=244b8435 parent_ideal_ids=5d98769f -->

**Name**: Answers In The Quest's Own Sense

**Principle**: A general question asked inside a quest is answered in full, from general knowledge, about the quest's own subject, and the answer states its basis once and briefly.

**State description**: The reach judge marks a question its records cannot settle as general; the planner gives it the advice shape (a full answer, no sentence or list cap); the open quest's identity leads the context, and the question's terms are read in its sense, with the reading stated when a term is still ambiguous; the context holds nothing unrelated to the question or the quest, and nothing a deleted turn left behind.

**Hints of measurement**: On cases that pair a general question with a quest whose subject gives its words a particular sense: whether the reach verdict is general, whether the reply opens with its first practice, holds several concrete items about the quest's subject, and says nothing about what the records lack; whether any selected context is unrelated to the question.

**Problem ids**:
- [prob-general-question-answered-as-records-question](#prob-general-question-answered-as-records-question) (General Question Answered As A Records Question)

**Solution ids**:
- [planner](#planner) (Planner)

**Parent ideal ids**:
- [QI3](../../consciousness/SPECS.md#qi3) (Trusted Autonomy)

## Solutions

> **Solutions of this intent at a glance** (generated)
>
> - [context-intake](#context-intake) Chosen now: [The planner prompt written by the real loop](#context-intakeplanner_prompt) (it is the one selected). [Live assembly-point driver](#context-intakelive) is a challenger at live.
> - [planner](#planner) Chosen now: [The loop planner decides the route](planner/SPECS.md#plannerplanner_route) (it is the one selected). [Keyword rules floor](#plannerkeyword_rules) is a challenger at three.
> - [quest-work-shown](#quest-work-shown): Show events by the mode the person is in, from the structure of the turn, and keep private titles out of shared team threads. Chosen now: [The Trail (live line, one summary line, expandable groups)](response_writer/SPECS.md#quest-work-showntrail) (it is the one selected). [One model call writes the explanation from the trace (today)](#quest-work-shownmodel_explanation) is a challenger at review.
> - [replay-known-operations](#replay-known-operations): Recognises a repeated request by its match to a recorded successful operation and replays it, filling only the arguments. Chosen now: [The recipe store of the loop](#replay-known-operationsstored_recipes) (it is the one selected). [Offline planner-only baseline](#replay-known-operationsplanner_only_offline) is a challenger at live.
> - [reply-in-steps](#reply-in-steps): A pure decision over structural inputs (enum verdict, whether the loop runs again, an open ask, receipts and coverage, a clock and two counters); nothing reads the wording of model output. Chosen now: [The structural gate of core/interim_policy.py](response_writer/SPECS.md#reply-in-stepsgated) (it is the one selected and the metric determines it best, 24 of 24 cases).
> - [show-progress](#show-progress): Chooses which events of a run reach a person, according to whether they are watching live or in the background. Chosen now: [Stream, milestone and fan-out sinks](#show-progressstream) (it is the one selected). [Sink policy cases](#show-progressprogress_sinks) is a challenger at offline.
> - [route-a-request](#route-a-request) Chosen now: [One call over the nearest labelled requests](#route-a-requestexamples_classifier) (it is the one selected). The metric's leader is [Route read off the planner decision](#route-a-requestplanner_derived).
> - [resolve-a-reference](#resolve-a-reference) No implementation is selected yet.

### context-intake

<!-- esoi-base: name=1c6d3b46 metric_ids=228c4d2b implementations=7b87f9d4 interface_name=0c5169ce selected=0d8d230c authoritative_metric_id=7ab55571 adopts=f7736ea7 -->

> Chosen now: [The planner prompt written by the real loop](#context-intakeplanner_prompt) (it is the one selected). [Live assembly-point driver](#context-intakelive) is a challenger at live.

**Name**: Context Intake

**Description**:

**Purpose**:

**Approach**:

**Measures of success**:

**Milestones**:

**Metric ids**:
- [metric-assemble-a-prompt](#metric-assemble-a-prompt)
- [metric-dashboard-suggestion-answers](#metric-dashboard-suggestion-answers)

**Implementations**:
- [live](#context-intakelive) (Live assembly-point driver)
- [situational](#context-intakesituational) (Planner prompt with only the rules that apply to the turn)
- [planner_prompt](#context-intakeplanner_prompt) (The planner prompt written by the real loop)

**Interface name**: PromptAssembling

**Selected**: [planner_prompt](#context-intakeplanner_prompt) (The planner prompt written by the real loop)

**Authoritative metric id**: [metric-assemble-a-prompt](#metric-assemble-a-prompt)

**Adopts**: @hub/context-intake

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations**: text`.

> Not filled in (add a line such as `**Out of scope**: text` to fill one): Out of scope, Knowledge, Tags, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Problem ids, Ideal ids, Change driver, Delegates to, Specializes.

### planner

<!-- esoi-base: name=38581d18 problem_ids=e5f739ea ideal_ids=927f5517 metric_ids=fb2967e2 implementations=e45774a6 interface_name=602eb537 selected=ef3a42e3 authoritative_metric_id=741141a3 adopts=d0f9a305 -->

> Chosen now: [The loop planner decides the route](planner/SPECS.md#plannerplanner_route) (it is the one selected). [Keyword rules floor](#plannerkeyword_rules) is a challenger at three.

**Name**: Planner

**Description**:

**Purpose**:

**Approach**:

**Measures of success**:

**Milestones**:

**Problem ids**:
- [prob-general-question-answered-as-records-question](#prob-general-question-answered-as-records-question) (General Question Answered As A Records Question)

**Ideal ids**:
- [ideal-answers-in-the-sense-of-the-quest](#ideal-answers-in-the-sense-of-the-quest) (Answers In The Quest's Own Sense)

**Metric ids**:
- [metric-route-a-message](../../consciousness/request_intake/SPECS.md#metric-route-a-message)
- [metric-core-ml-tasks](#metric-core-ml-tasks)

**Implementations**:
- [qar_planner](#plannerqar_planner) (Full planner decision)
- [keyword_rules](#plannerkeyword_rules) (Keyword rules floor)
- [planner_route](planner/SPECS.md#plannerplanner_route) (The loop planner decides the route)
- [message-route-family](#plannermessage-route-family) (Classify through the message router alternatives)
- [registry-conditioned-routing](#plannerregistry-conditioned-routing) (Route with the registry of examples, by model tier)
- [labelled_rows](#plannerlabelled_rows) (Measured only on labelled rows)
- [none_mapped](#plannernone_mapped) (No task mapped to a measure)

**Interface name**: MessageRouting

**Selected**: [planner_route](planner/SPECS.md#plannerplanner_route) (The loop planner decides the route)

**Authoritative metric id**: [metric-route-a-message](../../consciousness/request_intake/SPECS.md#metric-route-a-message)

**Adopts**: @hub/planner

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations**: text`.

> Not filled in (add a line such as `**Out of scope**: text` to fill one): Out of scope, Knowledge, Tags, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Change driver, Delegates to, Specializes.

### quest-work-shown

<!-- esoi-base: name=40eef73c description=cb3a81d6 purpose=2d748c62 approach=3b75201a out_of_scope=3c2b5c1d measures_of_success=990c597d milestones=0cafc107 tags=45d5f3ca parameters=4f74cb62 inputs=f555b262 outputs=e0128e52 effects=e94cbeea usage_notes=7a3a9468 application_question=d2e0f6ba problem_ids=2f53e786 ideal_ids=593d2407 metric_ids=75b74247 implementations=cc1246cc interface_name=997b2c59 selected=897abbb1 authoritative_metric_id=c102baf0 delegates_to=aed21820 specializes=c6630e98 -->

> Chosen now: [The Trail (live line, one summary line, expandable groups)](response_writer/SPECS.md#quest-work-showntrail) (it is the one selected). [One model call writes the explanation from the trace (today)](#quest-work-shownmodel_explanation) is a challenger at review.

**Name**: Quest Work Shown

**Description**: A person can see what their AI is doing for them.

**Purpose**: Let a person see what their AI is doing for them and what an answer rests on.

**Approach**: Show events by the mode the person is in, from the structure of the turn, and keep private titles out of shared team threads.

**Out of scope**: Deciding what to do (Mind); checking what a reply claims about the account (Quest Account Truth).

**Measures of success**: One balanced number over turn events, long runs and private titles in shared team threads: what is shown matches what the mode defines and what happened.

**Milestones**:
1. One balanced number covers narration, steps, progress, explanation and the work trace on Quest turns.
2. Every run-state fact the Quest screens can show (structure, spend against ceilings, the soft limit and end reason, the stop decision, what was touched outside the folder, cost, helpers) is sent in the shapes Quest validates, and a person's Resume continues the stored session. [met: 2026-11-10 for what the frontend's session-experience check can read (every D row); nothing yet seen live in a browser]

**Tags**: [{"tag": "messages-to-people", "risk_ids": []}]

**Parameters**: The mode a person is in and the length of a first beat.

**Inputs**: The events of a turn or run.

**Outputs**: First beats, steps, progress lines, an explanation and a work trace.

**Effects**: Messages to the person; one model call for narration and one for an explanation.

**Usage notes**: Shown beside the reply in chat and as milestones in the background.

**Application question**: How much of your assistant's work do you want to see, and how soon should the first sign of progress appear?

**Problem ids**:
- [prob-progress-unreadable](#prob-progress-unreadable) (Unreadable Work)

**Ideal ids**:
- [ideal-legible-progress](#ideal-legible-progress) (Legible Work)

**Metric ids**:
- [metric-explain-an-answer](#metric-explain-an-answer)
- [metric-work-trace-experience](#metric-work-trace-experience)
- [metric-narrate-a-turn](#metric-narrate-a-turn)

**Implementations**:
- [no_beat](#quest-work-shownno_beat) (Fixed status line, no model call (floor, proposed))
- [model_explanation](#quest-work-shownmodel_explanation) (One model call writes the explanation from the trace (today))
- [trace_template](#quest-work-showntrace_template) (Template over the trace, no model call (floor, proposed))
- [no_trace](#quest-work-shownno_trace) (Nothing shown (the status quo before the Trail))
- [plain_list](#quest-work-shownplain_list) (A plain list of every step)
- [terminal_trail](#quest-work-shownterminal_trail) (The terminal draws the Trail from the hub's renderers)
- [model_beat](response_writer/SPECS.md#quest-work-shownmodel_beat) (One cheap model call per turn writes the beat (today))
- [trail](response_writer/SPECS.md#quest-work-showntrail) (The Trail (live line, one summary line, expandable groups))
- [run_facts](#quest-work-shownrun_facts) (Run facts relay over the hub's data form (producer of the run-state ticks))

**Interface name**: ProgressSink;WorkShowing

**Selected**: [trail](response_writer/SPECS.md#quest-work-showntrail) (The Trail (live line, one summary line, expandable groups))

**Authoritative metric id**: [metric-work-trace-experience](#metric-work-trace-experience)

**Delegates to**:
- [the-mind](../SPECS.md#the-mind) (Mind)
- [quest-account-truth](../../body/SPECS.md#quest-account-truth) (Quest Account Truth)

**Specializes**: @hub/response-writer

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations**: text`.

> Not filled in (add a line such as `**Knowledge**: text` to fill one): Knowledge, Change driver, Adopts.

### replay-known-operations

<!-- esoi-base: name=a0a583c8 description=6eba9183 purpose=2dc96b5a approach=58d4d725 out_of_scope=6508e377 measures_of_success=8cd9aeb0 milestones=58567590 knowledge=e563a4b8 parameters=c7423021 inputs=5d0353ee outputs=d5f3411c effects=d91e15f7 usage_notes=298a121e application_question=01839680 problem_ids=01210caf ideal_ids=204e0a94 metric_ids=0e3e015b implementations=6f773687 interface_name=cc6d6c8d selected=2cb200de authoritative_metric_id=0e3e015b delegates_to=f8318473 specializes=d0f9a305 milestones_sentence=509778fb -->

> Chosen now: [The recipe store of the loop](#replay-known-operationsstored_recipes) (it is the one selected). [Offline planner-only baseline](#replay-known-operationsplanner_only_offline) is a challenger at live.

**Name**: Replay Known Operations

**Description**: A request that worked before is answered without planning again.

**Purpose**: Speeds up a quest's repeated operations by recognising a request that worked before and replaying the known steps.

**Approach**: Recognises a repeated request by its match to a recorded successful operation and replays it, filling only the arguments.

**Out of scope**: Lookalike writes that only resemble a recorded operation, and plain conversation.

**Measures of success**: Right tool and arguments on a repeat, no tool on a near miss or on chat, a large share of repeats served from recipes, and fewer model calls than the planner-only path at the same pass rate.

**Milestones**:
- recipe-replay-planner [metric=metric-replay-known-operations@tier-4]
  - **Sentence**: Recipe replay and the planner-only path reach the same pass rate on repeat requests when both run live through the claude CLI, with recipe replay making fewer model calls and its hit rate recorded.

**Knowledge**: A lookalike request must never trigger a write, so replay carries a guard for mutating operations and a minimum match score. The offline arm uses a rule model written with the cases in view, so it proves the engine, not a real model's judgment. Recipes are learned only from successes.

**Parameters**: The recipe store path (or none for memory only), the minimum match score, scope tags for learning and matching, and the planner model tier.

**Inputs**: A user request and the registry of available tools.

**Outputs**: The reply text and exit reason of the run, with the tool executed and its arguments when a recipe fired.

**Effects**: Learns a new recipe after a successful operation and rewrites the recipe file atomically under a lock; may execute a tool.

**Usage notes**: Enable by configuring a recipe store on the orchestrator; compare against a planner-only run on the same tasks before trusting it, and keep mutating operations behind the guard.

**Application question**: Where should repeated operations be remembered, and how closely must a new request match one before it is replayed?

**Problem ids**:
- [prob-unrequested-or-partial-changes](../../world/tools/SPECS.md#prob-unrequested-or-partial-changes) (Unrequested Or Partial Changes)

**Ideal ids**:
- [ideal-exact-change](../../world/tools/SPECS.md#ideal-exact-change) (Exact Change)

**Metric ids**:
- [metric-replay-known-operations](#metric-replay-known-operations)

**Implementations**:
- [recipe_replay](#replay-known-operationsrecipe_replay) (Live recipe replay arm)
- [planner_only](#replay-known-operationsplanner_only) (Live planner-only baseline)
- [recipe_replay_offline](#replay-known-operationsrecipe_replay_offline) (Offline recipe replay arm)
- [planner_only_offline](#replay-known-operationsplanner_only_offline) (Offline planner-only baseline)
- [stored_recipes](#replay-known-operationsstored_recipes) (The recipe store of the loop)

**Interface name**: OperationReplaying

**Selected**: [stored_recipes](#replay-known-operationsstored_recipes) (The recipe store of the loop)

**Authoritative metric id**: [metric-replay-known-operations](#metric-replay-known-operations)

**Delegates to**:
- [quest-change-executor](../../world/tools/SPECS.md#quest-change-executor) (Quest Change Executor)

**Specializes**: @hub/planner

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations**: text`.

> Not filled in (add a line such as `**Tags**: text` to fill one): Tags, Change driver, Adopts.

### reply-in-steps

<!-- esoi-base: name=273dbfac description=996c9e06 purpose=335e57cc approach=76338001 out_of_scope=56da66b6 measures_of_success=f9f0c84c milestones=b713e85d knowledge=da311551 parameters=eeba146a inputs=cd0c3509 outputs=143d8ca8 effects=41a5687d usage_notes=0a0223ee application_question=d4e7d68c problem_ids=2f53e786 ideal_ids=593d2407 metric_ids=1360c657 implementations=cb78da1b interface_name=20e24220 selected=8f998dfb authoritative_metric_id=1360c657 delegates_to=4b4c299e specializes=c6630e98 milestones_sentence=1752fb2c -->

> Chosen now: [The structural gate of core/interim_policy.py](response_writer/SPECS.md#reply-in-stepsgated) (it is the one selected and the metric determines it best, 24 of 24 cases).

**Name**: Reply In Steps

**Description**: A person hears how a long turn is going without being spammed.

**Purpose**: Lets a person see progress and the reason for more work during a long turn without being spammed.

**Approach**: A pure decision over structural inputs (enum verdict, whether the loop runs again, an open ask, receipts and coverage, a clock and two counters); nothing reads the wording of model output.

**Out of scope**: Whether and how the app groups and collapses the messages (quest-frontend), which run events surface as progress (show-progress does that) and the work trace (quest-work-shown does that).

**Measures of success**: metric-interim-reply-truthful-and-useful. Standing conditions: Never send an interim unless another attempt follows. Never repeat a message with nothing new in it. Never read the wording of model output to decide.

**Milestones**:
- offline-cases-pass [metric=metric-interim-reply-truthful-and-useful@tier-5]
  - **Sentence**: The offline cases pass for the real policy and fail for the spam baseline.
- real-turn-haiku [metric=metric-interim-reply-truthful-and-useful@tier-5]
  - **Sentence**: One real turn on haiku through the claude CLI is hand read with the switch on.

**Knowledge**: docs/explanation/incremental-replies-and-asks.md sections 6, 7 and 10; core/ask_policy.py.

**Parameters**: max_interims_per_turn and min_seconds_between_interims.

**Inputs**: The attempt's verdict, receipts, coverage and the turn's ledger.

**Outputs**: Send or skip with a reason, and the interim event payload.

**Effects**: None; the caller emits the event.

**Usage notes**: Selected today: gated (code exists; the switch is off, so the live behaviour is the incumbent until it is turned on). The incumbent today and the spam baseline are measurement arms only.

**Application question**: How many progress updates may a long answer give, and how many seconds apart at least?

**Problem ids**:
- [prob-progress-unreadable](#prob-progress-unreadable) (Unreadable Work)

**Ideal ids**:
- [ideal-legible-progress](#ideal-legible-progress) (Legible Work)

**Metric ids**:
- [metric-interim-reply-truthful-and-useful](#metric-interim-reply-truthful-and-useful)

**Implementations**:
- [today](#reply-in-stepstoday) (Behaviour before the build (no interim for an unmet attempt))
- [every_attempt](#reply-in-stepsevery_attempt) (An interim on every unmet attempt (spam baseline))
- [gated](response_writer/SPECS.md#reply-in-stepsgated) (The structural gate of core/interim_policy.py)
- [plain-status-from-records](response_writer/SPECS.md#reply-in-stepsplain-status-from-records) (First message in plain words, read from goal and milestone records only)

**Interface name**: InterimPolicy

**Selected**: [gated](response_writer/SPECS.md#reply-in-stepsgated) (The structural gate of core/interim_policy.py)

**Authoritative metric id**: [metric-interim-reply-truthful-and-useful](#metric-interim-reply-truthful-and-useful)

**Delegates to**:
- [show-progress](#show-progress) (Show Progress)
- [quest-work-shown](#quest-work-shown) (Quest Work Shown)

**Specializes**: @hub/response-writer

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations**: text`.

> Not filled in (add a line such as `**Tags**: text` to fill one): Tags, Change driver, Adopts.

### show-progress

<!-- esoi-base: name=fba9b270 description=6d901c5d purpose=ecd933bc approach=42197748 out_of_scope=9c778a31 measures_of_success=90f5e1de milestones=41b7d2de knowledge=79154a82 parameters=d702422c inputs=9a097d78 outputs=109a943c effects=19b834f5 usage_notes=f85c460d application_question=1d805a03 problem_ids=2f53e786 ideal_ids=593d2407 metric_ids=554a7269 implementations=dfe1c8f2 interface_name=1b73f3d1 selected=dca83e71 authoritative_metric_id=638d1a2b delegates_to=71ae36a7 specializes=c6630e98 milestones_sentence=7a780e19 -->

> Chosen now: [Stream, milestone and fan-out sinks](#show-progressstream) (it is the one selected). [Sink policy cases](#show-progressprogress_sinks) is a challenger at offline.

**Name**: Show Progress

**Description**: A person follows a run at the level they choose.

**Purpose**: Lets a person follow a run at the level they want, every step while they watch and only milestones once they step away.

**Approach**: Chooses which events of a run reach a person, according to whether they are watching live or in the background.

**Out of scope**: Deciding which events a run produces, since this solution only chooses which of them are shown.

**Measures of success**: Each mode surfaces exactly its stated set, order is preserved, a mid-run detach switches policy cleanly, and a failing stream or callback is swallowed. Standing conditions: Ensure live mode shows every event in order and background mode shows only result, decision, milestone, context, tokens and done. Never let a broken stream or callback stop the run.

**Milestones**:
- live-mode-shows [met=2026-10-22 | metric=metric-show-progress@tier-2]
  - **Sentence**: Live mode shows every event in order, background mode shows only results, decisions, milestones, context, tokens and done, and a broken stream never stops a run: all 14 offline cases pass.

**Knowledge**: Messaging policy lives in one place, the sinks, so the orchestrator only emits. Chatter such as planning and reading is dropped in the background so users are not spammed. A detach hands a live run to the background sink. This scores the sinks, not what the orchestrator emits.

**Parameters**: The mode (watching or away); the live-stream forward function and the per-event callbacks for the background sink are supplied by the host.

**Inputs**: A progress event with a type and text, and the current mode.

**Outputs**: None returned; surfaced events reach the consumer's stream or callbacks.

**Effects**: Calls consumer callbacks or pushes to a stream; swallows their failures.

**Usage notes**: Pick the sink by mode, fan out when a live run may detach, and keep sinks free of side effects beyond forwarding.

**Application question**: How much of a run do you want to follow while you watch, and how much once you step away?

**Problem ids**:
- [prob-progress-unreadable](#prob-progress-unreadable) (Unreadable Work)

**Ideal ids**:
- [ideal-legible-progress](#ideal-legible-progress) (Legible Work)

**Metric ids**:
- [metric-show-progress](#metric-show-progress)
- [metric-incremental-output-and-still-working](#metric-incremental-output-and-still-working)

**Implementations**:
- [stream](#show-progressstream) (Stream, milestone and fan-out sinks)
- [progress_sinks](#show-progressprogress_sinks) (Sink policy cases)
- [milestone](#show-progressmilestone) (Milestone sink)

**Interface name**: ProgressShowing

**Selected**: [stream](#show-progressstream) (Stream, milestone and fan-out sinks)

**Authoritative metric id**: [metric-show-progress](#metric-show-progress)

**Delegates to**:
- [reply-in-steps](#reply-in-steps) (Reply In Steps)
- [quest-work-shown](#quest-work-shown) (Quest Work Shown)

**Specializes**: @hub/response-writer

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations**: text`.

> Not filled in (add a line such as `**Tags**: text` to fill one): Tags, Change driver, Adopts.

### route-a-request

<!-- esoi-base: name=9aec2b96 knowledge=3ac996ae metric_ids=61b05dbc implementations=b1b4f4ad interface_name=c5341f85 selected=7c56aa13 authoritative_metric_id=61b05dbc adopts=51a6e41e -->

> Chosen now: [One call over the nearest labelled requests](#route-a-requestexamples_classifier) (it is the one selected). The metric's leader is [Route read off the planner decision](#route-a-requestplanner_derived).

**Name**: Route a Request

**Description**:

**Purpose**:

**Approach**:

**Measures of success**:

**Milestones**:

**Knowledge**: Measured on 2026-12-15, counts in the results log and none of the private requests or labels in this repository. On the tagged real requests, cross-validated, the one-call arm over the nearest labelled requests names an accepted path far more often than the vote of the nearest or the commonest-path floor, and on a staged sample it led the planner-derived chain. A live typed turn asks the selected arm for the path first when the arm decides it in one call (DECIDES_PATH); no flag does this. Held to the whole turn (end_to_end with the arm as the route) neither arm met the 0.95 the cascade requires at its staged stage on a stratified sample, and the failures were the same in both except one wording check (a multi-part add that did only one goal, a web question answered without a search, a latency limit on a goal add), so they are not the path call's. The metric therefore does not yet choose between the arms; the shared failures are what to fix next.

**Metric ids**:
- [metric-route-a-request](#metric-route-a-request)

**Implementations**:
- [planner_derived](#route-a-requestplanner_derived) (Route read off the planner decision)
- [single_classifier](#route-a-requestsingle_classifier) (One cheap classifier call)
- [majority_floor](#route-a-requestmajority_floor) (Always information)
- [examples_classifier](#route-a-requestexamples_classifier) (One call over the nearest labelled requests)
- [nearest_vote](#route-a-requestnearest_vote) (Vote of the nearest labelled requests)

**Interface name**: RequestRouting

**Selected**: [examples_classifier](#route-a-requestexamples_classifier) (One call over the nearest labelled requests)

**Authoritative metric id**: [metric-route-a-request](#metric-route-a-request)

**Adopts**: @hub/route-a-request

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations**: text`.

> Not filled in (add a line such as `**Out of scope**: text` to fill one): Out of scope, Tags, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Problem ids, Ideal ids, Change driver, Delegates to, Specializes.

### resolve-a-reference

<!-- esoi-base: name=3ccab0c2 interface_name=6d278b4e adopts=b0daf10c -->

> No implementation is selected yet.

**Name**: Resolve a Reference

**Description**:

**Purpose**:

**Approach**:

**Measures of success**:

**Milestones**:

**Interface name**: ReferenceResolving

**Adopts**: @hub/resolve-a-reference

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations**: text`.

> Not filled in (add a line such as `**Out of scope**: text` to fill one): Out of scope, Knowledge, Tags, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Problem ids, Ideal ids, Metric ids, Implementations, Selected, Authoritative metric id, Change driver, Delegates to, Specializes.

## Implementations

### planner:qar_planner

<!-- esoi-base: solution_id=244b8435 name=2f8a323c description=d1e4b615 advantages=57e74aca disadvantages=49ac5952 artifacts=2cc07056 -->

**Solution id**: [planner](#planner) (Planner)

**Name**: Full planner decision

**Description**: The orchestrator's own planner makes one planning call and its decision is the route. The call sees the message and a quest view and can return a tool with arguments, a deep brief, a confirm or a clarify. Only the planning step runs in the measured arm; nothing is executed.

**Advantages**: Returns a real decision with arguments, confirm and clarify handling, and the context to brief a deep run or ground an answer. It is what production uses, so the measurement is of the live behaviour. Selected because: core/orchestrator_planning.py (PLANNER_PROFILES). A QAR lane runs the pre-route stage first (core/pre_route.py, owned by operate-a-quest, whose default is pre_route) and this planner decides every message the pre-route does not settle; quest-backend passes no pre-router, so Quest chat runs the planner alone

**Disadvantages**: Every message pays for a planning call even when the request is plainly a simple tool use. Its rubric is long and has shown specific misses, such as sending a paraphrased state update to the wrong route and not confirming a mass destructive request.

**Artifacts**:
- [evaluation/components/classification/impls/qar_planner.py](../../../evaluation/components/classification/impls/qar_planner.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### planner:keyword_rules

<!-- esoi-base: solution_id=244b8435 name=db6a3330 description=6a809768 advantages=dbd135dd disadvantages=1efb97c5 artifacts=488f69d2 -->

**Solution id**: [planner](#planner) (Planner)

**Name**: Keyword rules floor

**Description**: Hand-written regular expressions map message wording to a route and tool with no model call: deep-work words send to deep, a few phrasings map to named tools, negations such as do not save map to answer, and the rest are answers. It is the baseline any model-based router must beat to justify its cost.

**Advantages**: Free, instant, deterministic and easy to audit, and it makes a meaningful floor for judging whether a model call earns its cost.

**Disadvantages**: It cannot fill arguments, handle multi-step requests, paraphrase or negation beyond its patterns, or confirm a destructive ask. Each new phrasing needs a new rule, so coverage decays as users word things differently.

**Artifacts**:
- [evaluation/components/classification/impls/keyword_rules.py](../../../evaluation/components/classification/impls/keyword_rules.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### show-progress:stream

<!-- esoi-base: solution_id=5a77fcef name=c5871aa8 description=563d85e5 advantages=d9e44daf disadvantages=c3e08e5d artifacts=dc91962f -->

**Solution id**: [show-progress](#show-progress) (Show Progress)

**Name**: Stream, milestone and fan-out sinks

**Description**: The stream sink forwards every event to the consumer's stream, the milestone sink forwards only the always-surfacing event types to named callbacks, and the fan-out sink sends live events to both and supports detaching the live side. A failing forward or callback never breaks the run.

**Advantages**: Policy lives in one place so every consumer inherits it, and failures in a consumer cannot stop the work. Selected because: Mode selects StreamSink or MilestoneSink

**Disadvantages**: Policy is fixed by event type, so a consumer wanting a different split must write a sink, and swallowed failures can hide a dead stream.

**Artifacts**:
- [quest_ai_runner/consciousness/terminal/adapters_sinks.py](../../consciousness/terminal/adapters_sinks.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### show-progress:progress_sinks

<!-- esoi-base: solution_id=5a77fcef name=ed1f0cf8 description=0bd460f9 advantages=19d25fbe disadvantages=72bf9d89 artifacts=aa2fd2e4 -->

**Solution id**: [show-progress](#show-progress) (Show Progress)

**Name**: Sink policy cases

**Description**: Builds the production sinks and feeds them event sequences for live, background, handoff and broken-stream cases, recording what each surfaced.

**Advantages**: Offline and deterministic, and exercises the real sinks, including the failure paths.

**Disadvantages**: Scores the sinks only; it cannot say whether the orchestrator emits the right events.

**Artifacts**:
- [evaluation/components/show_progress/impls/progress_sinks.py](../../../evaluation/components/show_progress/impls/progress_sinks.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### replay-known-operations:recipe_replay

<!-- esoi-base: solution_id=f76cfa01 name=5f701e80 description=18006d78 advantages=c21a6885 disadvantages=77dea40f artifacts=2b5f3996 -->

**Solution id**: [replay-known-operations](#replay-known-operations) (Replay Known Operations)

**Name**: Live recipe replay arm

**Description**: The orchestrator with a recipe store and the real model: the first success teaches a recipe, and a later matching request replays the tool call before any context search through one fill-arguments call.

**Advantages**: Measures the real cost and correctness benefit with a real model, changing only the recipe store against the baseline. Selected because: RunnerConfig.recipe_store

**Disadvantages**: Needs the model CLI and spends tokens; built but not recorded, so the real-model result is missing.

**Artifacts**:
- [evaluation/components/recipe_fast_path/impls/recipe_replay.py](../../../evaluation/components/recipe_fast_path/impls/recipe_replay.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### replay-known-operations:planner_only

<!-- esoi-base: solution_id=f76cfa01 name=e4d82931 description=b29e1f30 advantages=500df3f3 disadvantages=6d85b8ed artifacts=9a98eda5 -->

**Solution id**: [replay-known-operations](#replay-known-operations) (Replay Known Operations)

**Name**: Live planner-only baseline

**Description**: The normal path with no recipe store: plan, search context, call the tool, reply, with one orchestrator for the whole run.

**Advantages**: The correctness reference every recipe approach must match, and it needs no learning state.

**Disadvantages**: Pays a full planning and search cost on every repeat; unrecorded for lack of an approved model run.

**Artifacts**:
- [evaluation/components/recipe_fast_path/impls/planner_only.py](../../../evaluation/components/recipe_fast_path/impls/planner_only.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### replay-known-operations:recipe_replay_offline

<!-- esoi-base: solution_id=f76cfa01 name=46ff329f description=993a6c1f advantages=c7ee1b38 disadvantages=e6dee277 artifacts=1de0d6e8 -->

**Solution id**: [replay-known-operations](#replay-known-operations) (Replay Known Operations)

**Name**: Offline recipe replay arm

**Description**: The live orchestrator and live recipe store over a fake tool world with a deterministic rule model standing in for the model, so the replay engine (nominate, fill arguments, mutating guard, learning) is exercised with its real model-call count.

**Advantages**: Offline, free and repeatable, and shows fewer model calls at the same pass rate.

**Disadvantages**: The rule model is an optimistic ceiling written with the cases in view, so it does not show real model judgment.

**Artifacts**:
- [evaluation/components/recipe_fast_path/impls/recipe_replay_offline.py](../../../evaluation/components/recipe_fast_path/impls/recipe_replay_offline.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### replay-known-operations:planner_only_offline

<!-- esoi-base: solution_id=f76cfa01 name=8c728e3b description=06c361ca advantages=66758361 disadvantages=48ab4ee9 artifacts=8ff7a4d5 -->

**Solution id**: [replay-known-operations](#replay-known-operations) (Replay Known Operations)

**Name**: Offline planner-only baseline

**Description**: The same orchestrator, fake world and rule model with no recipe store, so every request takes the full path.

**Advantages**: Gives the exact like-for-like count of model calls to compare against, at no cost.

**Disadvantages**: Shares the rule model's optimism and so only checks parity and call count, not real behaviour.

**Artifacts**:
- [evaluation/components/recipe_fast_path/impls/planner_only_offline.py](../../../evaluation/components/recipe_fast_path/impls/planner_only_offline.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### context-intake:live

<!-- esoi-base: solution_id=442c5a22 name=7bd7699e description=4e41034e advantages=2ccf2b03 disadvantages=3a82f33b artifacts=33b27708 -->

**Solution id**: [context-intake](#context-intake) (Context Intake)

**Name**: Live assembly-point driver

**Description**: Drives the real planner prompt builder with a capture provider, plus the real autopilot batch composer, context-update block renderer and deep goal prompt composer, and reports size and duplicates for each fixture.

**Advantages**: Measures what the live paths really produce with no model calls, and covers four assembly points. Selected because: live paths: Orchestrator._plan, autopilot_briefs.compose_batch_text, ContextUpdates.as_prompt_block, goal_runner_contract.compose_goal_prompt (fitted by core/prompt_budget.py)

**Disadvantages**: Fixtures are synthetic filler, and budgets are partly policy, so it checks size, not whether the prompt holds the right content.

**Artifacts**:
- [evaluation/components/prompt_size/impls/live.py](../../../evaluation/components/prompt_size/impls/live.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### show-progress:milestone

<!-- esoi-base: solution_id=5a77fcef name=d5c8b4fa description=4adc2980 advantages=03cce7db disadvantages=54d869c1 artifacts=dc91962f -->

**Solution id**: [show-progress](#show-progress) (Show Progress)

**Name**: Milestone sink

**Description**: A background sink that surfaces only result, decision, milestone, context and done events to named callbacks.

**Advantages**: A quiet default for background work: the person sees outcomes and decisions only.

**Disadvantages**: A consumer wanting a different split must write a sink.

**Artifacts**:
- [quest_ai_runner/consciousness/terminal/adapters_sinks.py](../../consciousness/terminal/adapters_sinks.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### planner:message-route-family

<!-- esoi-base: solution_id=244b8435 name=e5a273e2 description=40e840e0 advantages=d332019c disadvantages=cf9335cb artifacts=804d916a -->

**Solution id**: [planner](#planner) (Planner)

**Name**: Classify through the message router alternatives

**Description**: Quest classification of a request (answer, tool, deep, confirm, clarify, and the tool and arguments) is done by the four recorded alternatives of route-a-message (full planner, cheap pre-route then planner, single prompt, keyword rules), scored on the classification cases.

**Advantages**: Four real alternatives already exist and are compared on the labelled classification cases by one scorer; no new code.

**Disadvantages**: Covers classifying a message, not choosing which quest an ask belongs to or recommending the next goal, step or quest; those two tasks still lack labelled cases and an alternative.

**Artifacts**:
- [evaluation/components/classification/impls](../../../evaluation/components/classification/impls)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### planner:registry-conditioned-routing

<!-- esoi-base: solution_id=244b8435 name=d25d8a22 description=f37e10ae advantages=b47f6f18 disadvantages=88aff33d -->

**Solution id**: [planner](#planner) (Planner)

**Name**: Route with the registry of examples, by model tier

**Description**: The backend's intent routing conditioned on a registry of labelled examples, run on the cheapest tier or a stronger one, with or without the registry (quest-backend qar_eval/intent_routing.py; arms registry_haiku and registry_sonnet).

**Advantages**: Recorded in quest-backend esoi/quest-ai/results.csv on its held-out and registry cases: haiku scores the same as sonnet at about a third of the cost.

**Disadvantages**: Backend-side and a small case set in the recorded run; not yet run on which-quest or recommendation cases.

> Not filled in (add a line such as `**Artifacts**: text` to fill one): Artifacts, Sub intent, Uses solution ids.

### quest-work-shown:no_beat

<!-- esoi-base: solution_id=38db46dd name=6ac68185 description=c83c7cf6 advantages=02c2b3ba disadvantages=ac9c67d6 -->

**Solution id**: [quest-work-shown](#quest-work-shown) (Quest Work Shown)

**Name**: Fixed status line, no model call (floor, proposed)

**Description**: Proposed. The first beat is a fixed line chosen from the turn's mode and first event, with no model call.

**Advantages**: No cost and no delay.

**Disadvantages**: Says less about this turn; not built.

> Not filled in (add a line such as `**Artifacts**: text` to fill one): Artifacts, Sub intent, Uses solution ids.

### quest-work-shown:model_explanation

<!-- esoi-base: solution_id=38db46dd name=760037e3 description=0a51f61b advantages=f06b30ba disadvantages=b793e7d9 artifacts=55ca4711 -->

**Solution id**: [quest-work-shown](#quest-work-shown) (Quest Work Shown)

**Name**: One model call writes the explanation from the trace (today)

**Description**: After a turn that answered, a structured call writes the explanation from the trace at the configured explanation tier.

**Advantages**: Built; the only arm that makes the model call.

**Disadvantages**: Not measured; its cost, time and value are unknown until the metric is built.

**Artifacts**:
- [quest_ai_runner/intelligence/critical_thinking/goal_completion/orchestrator_judges.py](../critical_thinking/goal_completion/orchestrator_judges.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### quest-work-shown:trace_template

<!-- esoi-base: solution_id=38db46dd name=fd37a3cc description=d2b3ac1c advantages=25d9b222 disadvantages=a21554ba -->

**Solution id**: [quest-work-shown](#quest-work-shown) (Quest Work Shown)

**Name**: Template over the trace, no model call (floor, proposed)

**Description**: Proposed. The explanation is assembled from the trace entries by a fixed template, with no model call.

**Advantages**: No cost, no delay, cannot invent a step.

**Disadvantages**: Reads as a log, not as prose; not built.

> Not filled in (add a line such as `**Artifacts**: text` to fill one): Artifacts, Sub intent, Uses solution ids.

### planner:labelled_rows

<!-- esoi-base: solution_id=244b8435 name=a48f032e description=bc2a7cd1 advantages=c6abd75d disadvantages=4a873625 artifacts=e1fc3bab -->

**Solution id**: [planner](#planner) (Planner)

**Name**: Measured only on labelled rows

**Description**: Reads the evaluation folders and the results log. A task counts as measured when the component it names has a case file with labelled expectations and its latest row for the named arm reads at or above the bar of the combined metric, and the result gives that recorded accuracy.

**Advantages**: Costs no model call and reruns nothing. A task that names no component, a component with no cases, an arm never recorded or a row under the bar reads as not measured, so a task cannot be called measured because it is listed.

**Disadvantages**: Only reads rows already recorded, so it is as current as the last run of each component. A task with no labelled case set fails on purpose until one exists, and it does not say whether the labels are good.

**Artifacts**:
- [evaluation/components/core_ml_tasks/impls/labelled_rows.py](../../../evaluation/components/core_ml_tasks/impls/labelled_rows.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### planner:none_mapped

<!-- esoi-base: solution_id=244b8435 name=cc4bacad description=fb5d2f06 advantages=2f8f1088 disadvantages=b8a788d3 artifacts=dfd157fb -->

**Solution id**: [planner](#planner) (Planner)

**Name**: No task mapped to a measure

**Description**: Reports every classification and recommendation task as not measured, as before this solution existed, whatever the folders and the log hold.

**Advantages**: Costs nothing and sets the floor: any arm that reads the evidence must report more measured tasks than this one, and the check that separates the two is visible.

**Disadvantages**: Says nothing about any task, so it is useful only as the baseline to beat.

**Artifacts**:
- [evaluation/components/core_ml_tasks/impls/none_mapped.py](../../../evaluation/components/core_ml_tasks/impls/none_mapped.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### context-intake:situational

<!-- esoi-base: solution_id=442c5a22 name=29480daa description=2e074397 advantages=5ae29c72 disadvantages=a9506dcc artifacts=44d1d129 -->

**Solution id**: [context-intake](#context-intake) (Context Intake)

**Name**: Planner prompt with only the rules that apply to the turn

**Description**: Builds the planner prompt for each turn from only the rules whose condition the turn's structured facts do not rule out (its mode, whether a deep runner is wired, the reach verdict, whether tools or material exist), and builds every other prompt as it is built in production. A fact the turn lacks keeps its rule.

**Advantages**: Makes the planner prompt shorter for turns that need fewer rules, with no model call, and each case can be compared with the full text of the same turn. The facts come from structure the orchestrator holds, never from words the model wrote.

**Disadvantages**: Opt-in, as the default stays the full prompt. It shows size and duplicate blocks only, not whether the model still decides well without the dropped rules, and a turn whose facts are unknown keeps most rules, so it saves little there.

**Artifacts**:
- [evaluation/components/prompt_size/impls/situational.py](../../../evaluation/components/prompt_size/impls/situational.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### quest-work-shown:no_trace

<!-- esoi-base: solution_id=38db46dd name=30e11aa1 description=ed5c83f7 advantages=81a05124 disadvantages=effba4fe artifacts=862593d5 -->

**Solution id**: [quest-work-shown](#quest-work-shown) (Quest Work Shown)

**Name**: Nothing shown (the status quo before the Trail)

**Description**: The app shows no trace of the work: dots, then the answer.

**Advantages**: Nothing to get wrong, nothing added to the screen. Selected because: not selected; it is the incumbent the others are measured against.

**Disadvantages**: The person cannot see that the answer rests on real work, so a turn with work shows nothing.

**Artifacts**:
- [evaluation/components/work_trace_experience/impls/no_trace.py](../../../evaluation/components/work_trace_experience/impls/no_trace.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### quest-work-shown:plain_list

<!-- esoi-base: solution_id=38db46dd name=fd20f4c3 description=5eb76ebd advantages=6ba3f929 disadvantages=81e554d7 artifacts=37a13d60 -->

**Solution id**: [quest-work-shown](#quest-work-shown) (Quest Work Shown)

**Name**: A plain list of every step

**Description**: One row per step in arrival order with every item listed under it, live and settled, whether or not the answer used it.

**Advantages**: Complete, and nothing is hidden behind a tap.

**Disadvantages**: Shows counts of internal work and items the answer did not use; a long run grows the page.

**Artifacts**:
- [evaluation/components/work_trace_experience/impls/plain_list.py](../../../evaluation/components/work_trace_experience/impls/plain_list.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### reply-in-steps:today

<!-- esoi-base: solution_id=7fca04a8 name=9ab8e84d description=6b675b82 advantages=9320d646 disadvantages=183f020c artifacts=b2159b39 -->

**Solution id**: [reply-in-steps](#reply-in-steps) (Reply In Steps)

**Name**: Behaviour before the build (no interim for an unmet attempt)

**Description**: The unmet attempt sends no interim message (the earlier interim needed done evidence and analysis); the person gets the final answer only.

**Advantages**: Nothing to get wrong. Selected because: not selected; the incumbent the others are measured against (a reconstruction).

**Disadvantages**: The person cannot tell whether work continues.

**Artifacts**:
- [evaluation/components/interim_reply/impls/today.py](../../../evaluation/components/interim_reply/impls/today.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### reply-in-steps:every_attempt

<!-- esoi-base: solution_id=7fca04a8 name=e6a70837 description=e441427e advantages=c01fe5b5 disadvantages=9276308d artifacts=4f12e72e -->

**Solution id**: [reply-in-steps](#reply-in-steps) (Reply In Steps)

**Name**: An interim on every unmet attempt (spam baseline)

**Description**: Every attempt that did not meet the goal sends an interim.

**Advantages**: Never silent. Selected because: not selected; a baseline.

**Disadvantages**: Repeats itself, sends before blockers that are not more work and ignores spacing and the cap.

**Artifacts**:
- [evaluation/components/interim_reply/impls/every_attempt.py](../../../evaluation/components/interim_reply/impls/every_attempt.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### quest-work-shown:terminal_trail

<!-- esoi-base: solution_id=38db46dd name=1ca259ec description=b2a02b6a advantages=3b24581c disadvantages=caa53e2f artifacts=07113915 -->

**Solution id**: [quest-work-shown](#quest-work-shown) (Quest Work Shown)

**Name**: The terminal draws the Trail from the hub's renderers

**Description**: The chat terminal shows a live row of the newest page opened, a one-line summary of what was read that opens in place, interim updates folded into one row, an ask as a block answered by number or words, and a stopped reason with Continue. The rules and sentences are the hub's terminal renderers (the same words as the Quest app); QAR only draws their blocks, binds keys and sends the answer through the Quest client.

**Advantages**: No second copy of the rules or the words in QAR; the Quest app's wording is checked against the hub's by a drift test. Selected because: not selected; it is the only terminal arm.

**Disadvantages**: Drawn and tested headless only; never used by a person in a real terminal, and not measured on real turns. The interim updates need QAR_INTERIM_REPLIES=1. The terminal's turn still runs through QAR's own orchestrator, not a hub run function (none exists yet).

**Artifacts**:
- [quest_ai_runner/consciousness/terminal/textual_ui_trail.py](../../consciousness/terminal/textual_ui_trail.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### context-intake:planner_prompt

<!-- esoi-base: solution_id=442c5a22 name=f761ddb0 description=492b845d advantages=16b2468b disadvantages=7792df9e artifacts=de9bcc59 -->

**Solution id**: [context-intake](#context-intake) (Context Intake)

**Name**: The planner prompt written by the real loop

**Description**: The real planner builds the prompt for a message over a model that only records what it is asked, so the prompt is what the loop would send, with no model call.

**Advantages**: Offline and free; shows exactly the text a step sends.

**Disadvantages**: Covers the planner prompt only; the autopilot, context-update and deep-run prompts are measured by the live assembly-point driver.

**Artifacts**:
- [quest_ai_runner/intelligence/mind/area_mind.py](area_mind.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### replay-known-operations:stored_recipes

<!-- esoi-base: solution_id=f76cfa01 name=7b917a74 description=4840bf03 advantages=2a3f82f4 disadvantages=32ad954f artifacts=de9bcc59 -->

**Solution id**: [replay-known-operations](#replay-known-operations) (Replay Known Operations)

**Name**: The recipe store of the loop

**Description**: Finds the recipes learned from earlier requests that a new request repeats, best first, from one JSON file or from memory.

**Advantages**: Matching needs no model call, and a corrupt file reads as an empty store.

**Disadvantages**: Matching is by shared words, so a paraphrase with none of them is missed.

**Artifacts**:
- [quest_ai_runner/intelligence/mind/area_mind.py](area_mind.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### route-a-request:planner_derived

<!-- esoi-base: solution_id=961e9dfe name=cc8ad629 description=d5627e67 advantages=8369651f disadvantages=fd815e82 artifacts=2a534f0e -->

**Solution id**: [route-a-request](#route-a-request) (Route a Request)

**Name**: Route read off the planner decision

**Description**: The loop's planner makes its one planning call and the route is read off three fields of its decision by structure: a clarify action is clarify, a draft in the chat is draft, an act intent or a tool, deep or confirm action is act, anything else is information. Nothing is executed. On the tagged real requests the same chain is read as a path (the practiced direct path, the reach judge, then the planner's decision: decide_path) over the end-to-end fixture world with no conversation context; it costs several model calls a case against one, so it is run on staged samples, not the whole set. Held to the whole turn by end_to_end run with it as the route. The counts are in the results log.

**Advantages**: No extra call and the route cannot disagree with the plan; it is the route the loop has today.

**Disadvantages**: Costs a full planning call per request and is only as good as the plan; the route is decided in the same place as the work.

**Artifacts**:
- [quest_ai_runner/intelligence/mind/request_router/planner_derived.py](request_router/planner_derived.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### route-a-request:single_classifier

<!-- esoi-base: solution_id=961e9dfe name=1c773d93 description=2c641e7b advantages=d7dda824 disadvantages=5d14b364 artifacts=cc20ee65 -->

**Solution id**: [route-a-request](#route-a-request) (Route a Request)

**Name**: One cheap classifier call

**Description**: The hub's single classifier arm over the loop's cheap decision: one call picks information, act, draft or clarify from the request and the quest view, with no planning call.

**Advantages**: One cheap call, independent of how the plan is made; reads what the person asks for.

**Disadvantages**: A step before the plan that can disagree with it; not measured live yet.

**Artifacts**:
- [evaluation/components/route_a_request/impls/single_classifier.py](../../../evaluation/components/route_a_request/impls/single_classifier.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### route-a-request:majority_floor

<!-- esoi-base: solution_id=961e9dfe name=8edf47bc description=23444306 advantages=5a9e5266 disadvantages=acfb9e39 artifacts=200013d6 -->

**Solution id**: [route-a-request](#route-a-request) (Route a Request)

**Name**: Always information

**Description**: The hub's floor: every request is information.

**Advantages**: Free.

**Disadvantages**: Misses every request that wants work, a draft or a question.

**Artifacts**:
- [evaluation/components/route_a_request/impls/majority_floor.py](../../../evaluation/components/route_a_request/impls/majority_floor.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### quest-work-shown:run_facts

<!-- esoi-base: solution_id=38db46dd name=f7e67a52 description=1a455616 advantages=62651f0e disadvantages=3f16142b artifacts=c69966db -->

**Solution id**: [quest-work-shown](#quest-work-shown) (Quest Work Shown)

**Name**: Run facts relay over the hub's data form (producer of the run-state ticks)

**Description**: One relay per deep run reads the runner's events through the hub's adapter and folds them with the hub's frontend data form (the hub's Frontend Interface, arm json_wire) and structure view (the hub's Structure In View, arm event_tree), both reached through the front door. It hands the run's sink ordinary progress events that Quest stores and its screens draw: helpers with their parent and solution, the structure of the work, spend against the ceilings, the cost, the hub's own stop decision, and at the end the end reason, resume handle, spend, ceilings, what was touched outside the folder and what is left. The same relay serves a task (progress ticks and result_data) and a chat turn (events).

**Advantages**: One producer for both surfaces, built on the hub's data form instead of hand-built dictionaries. A structure goes out only when the tree changed and a spend only after a gap, so the feed stays small. A fact the run does not know is left out, never sent as zero. Every tick shape is run through the backend's own validator in tests.

**Disadvantages**: Seen only through fakes and the backend validator: nothing has been watched live in a browser or on a real Claude Code run. Solutions show as unknown ids until a consumer passes ESOI records. A run stopped at a limit is not verified, so what is left is not known and is left out. Helpers and cost come only from runners that report them on their stream.

**Artifacts**:
- [quest_ai_runner/intelligence/mind/delegation/run_facts.py](delegation/run_facts.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### receive-input-mid-run:resume_session

<!-- esoi-base: solution_id=ad082a92 name=a6d609e9 description=e451fb08 advantages=942d9a47 disadvantages=75c8c3a7 artifacts=f89cbcab -->

**Solution id**: [receive-input-mid-run](../../consciousness/request_intake/SPECS.md#receive-input-mid-run) (Receive Input Mid Run)

**Name**: Resume the stored session (the person's short message)

**Description**: A short message such as Continue, read from the person's own words, continues the session the run that ended at a limit left (its resume handle) instead of starting over: a task takes the handle Quest hands back or its earlier report carried, a chat turn takes it from an in-memory ledger keyed by conversation. A resume with no handle is not claimed.

**Advantages**: No change to Quest: Resume is the message its screens already send. Nothing a model wrote is read, and a finished run leaves nothing to resume.

**Disadvantages**: The chat ledger is in memory, so a restart forgets it and the follow-up then starts as any other until Quest passes the stored handle itself. Recognition is a short list of sentences, so a screen that words Resume differently needs its sentence added.

**Artifacts**:
- [quest_ai_runner/intelligence/mind/delegation/resume_request.py](delegation/resume_request.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### route-a-request:examples_classifier

<!-- esoi-base: solution_id=961e9dfe name=b98b4ba0 description=c58b08d7 advantages=f0744c0b disadvantages=a67a8172 artifacts=bd3a267f -->

**Solution id**: [route-a-request](#route-a-request) (Route a Request)

**Name [human]**: One call over the nearest labelled requests

**Description**: The hub's examples classifier over the deployment's labelled requests: the nearest in meaning (Voyage embeddings) are shown with the table of paths, where the message came from and the message before it, and one cheap call names the path. Replaces the chain of judges that each decided a part of the path. When it is the selected arm a live typed turn asks it for the path first (it declares DECIDES_PATH), and a how-the-product-works path reads the documentation and answers. Measured by metric-route-a-request on the private tagged real requests, cross-validated over fixed folds (a case is never an example for itself or its fold; the requests and labels stay private), against the vote of the nearest, the commonest-path floor and, on staged samples, the planner-derived chain; and held to the whole turn by end_to_end run with this arm as the route. The counts are in the results log.

**Advantages [human]**: One decision in one place; improves by adding labelled requests, not wording; about 1 to 3 seconds and one call.

**Disadvantages [human]**: Needs the deployment's labelled requests (a small invented starter set ships); the labels are one reader's judgment, so the ceiling is the label agreement.

**Artifacts**:
- [quest_ai_runner/intelligence/mind/request_router/examples_path.py](request_router/examples_path.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### route-a-request:nearest_vote

<!-- esoi-base: solution_id=961e9dfe name=a8bfed66 description=7528816e advantages=7a756c8b disadvantages=9ec18deb artifacts=bd3a267f -->

**Solution id**: [route-a-request](#route-a-request) (Route a Request)

**Name [human]**: Vote of the nearest labelled requests

**Description**: No model call: the labelled requests nearest in meaning vote for their paths, each by its closeness. Measured on the same folds of the tagged real requests as the one-call arm, it does not beat it (results log); it adds no model call but still needs the embeddings of the request.

**Advantages [human]**: No model call, instant.

**Disadvantages [human]**: Cannot tell requests apart that are close in meaning but ask different things.

**Artifacts**:
- [quest_ai_runner/intelligence/mind/request_router/examples_path.py](request_router/examples_path.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

## Metrics

### metric-answer-a-turn

<!-- esoi-base: record=c65e1859 cascading_conditionals=40659f31 cascading_conditionals_when=917c89c7 solution_ids=bb6b8d80 measuring_solution_ids=5f158e06 parameters=3984a9ce command=11f1a94a parent_metric_ids=07fc71ce -->

**Record**: The pass rate, passed cases out of cases run, of each implementation on the same cases, with the recorded cost as the tie-break; each run is one row of the results file pinned to the commit and the cases hash, and the leaderboard compares rows only when the hash matches. Cannot see: One recorded reason (a status check that errored in the in-process transport) may be the harness rather than the chat. The rubric judge (claude -p) is not yet calibrated against a person's verdicts. The graded arm is a small stratified sample at the cheapest tier, so one case passed in one run and failed in the next and the sample cannot rank two implementations.

**Cascading conditionals**:
- idea [kind=idea | scale=default | tier=1]
  - **When**: a new alternative is described: rate its description on the five questions of the scale before it is built
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When**: the reference_replies no-model floor arm of chat_quality runs the whole case set with no model call, validating the cases and scorer before any model is paid for
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When**: a single real case runs end to end and is hand-read
- private [sample=full | real=yes | gate=all-pass | tier=4]
  - **When**: the private poorly-answered set is present (QAR_PRIVATE_POOR_ANSWERS_DATASET names its file or folder): its cases join the same chat_quality run as a case source at the poor_answers share set in esoi.toml under balance.chat_quality (one balanced number and not a stage with its own pass test) and when it is absent no case is added and nothing fails
- live [real=yes | max-age-days=90 | tier=5]
  - **When**: a person approved the spend under the metric run policy

**Solution ids**:
- [quest-self](../../SPECS.md#quest-self) (Quest Self)

**Measuring solution ids**:
- [measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)
- [built-world](../../self/measuring_methods/SPECS.md#built-world)
- [response-quality](../critical_thinking/SPECS.md#response-quality) (Response Quality)
- [second-reading](../../self/measuring_methods/SPECS.md#second-reading)
- [real-use-replay](../../self/measuring_methods/SPECS.md#real-use-replay)
- [resource-metering](../../self/measuring_methods/SPECS.md#resource-metering)

**Parameters**: {"measurement-harness": "The chat_quality datasets, run for each implementation on the same cases. Hard deterministic pre-checks come first (reply text, routing, side effects, tools called), then a model judge scores against the case rubric and the named pivot facts. A case passes when it clears both. The number is the pass rate, passed cases out of cases run. The offline validity arm (reference_replies) checks that each case validates and that its deterministic pre-checks accept a reference reply and reject an empty one. The graded arm is a small stratified sample at the cheapest tier, so one case passed in one run and failed in the next and the sample cannot rank two implementations. Gate: all cases must pass.", "built-world": "A disposable dev world is built for the cases, and the request runs in it so the side effects and tools called can be checked.", "response-quality": "The model judge (claude -p) reads each reply against the case rubric and the named pivot facts.", "second-reading": "The rubric judge is not yet calibrated against a person's verdicts. The judge reads second, after the deterministic pre-checks.", "real-use-replay": "The private poorly answered inputs (QAR_PRIVATE_POOR_ANSWERS_DATASET) are real recorded requests, present only on a machine that holds them. When present they carry 20% of the pass rate (the dataset cases carry the rest); absent, the number is the dataset cases' alone.", "resource-metering": "The recorded cost is the tie-break between implementations, with a case worth at most five cents and 120 seconds; cost and time carry no weight in the pass rate."}

**Command**: esoi run chat_quality --impl dev_quest_chat

**Parent metric ids**:
- [metric-keep-a-working-stream](../SPECS.md#metric-keep-a-working-stream)
- [metric-know-the-world](../../../esoi/SPECS.md#metric-know-the-world)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Name**: text` to fill one): Name, Purpose, Limitations, Switching tier, Expiration, Ideal ids.

### metric-show-progress

<!-- esoi-base: record=f0ac5268 cascading_conditionals=4a64665a cascading_conditionals_when=55663a03 solution_ids=5a77fcef measuring_solution_ids=ef3edf3e parameters=61e5d0c1 command=d88929fc parent_metric_ids=c102baf0 -->

**Record**: The pass rate, passed cases out of cases run, of the live implementation on the rule's cases, recorded as a row of the results file pinned to the commit and the cases hash; a rule holds or does not, so the implementations are never ranked and a deliberately broken baseline must fail the same cases. Cannot see: Scores the sinks, not which events the orchestrator emits.

**Cascading conditionals**:
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When**: the progress_sinks offline arm of show_progress runs the whole case set with no model call

**Solution ids**:
- [show-progress](#show-progress) (Show Progress)

**Measuring solution ids**:
- [measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)
- [scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)

**Parameters**: {"measurement-harness": "Offline cases of the progress sinks. A case passes when the sinks surface events as the rule says. The number is the pass rate, passed cases out of cases run, of the live implementation. A rule holds or does not, so implementations are never ranked and a deliberately broken baseline must fail the same cases. Gate: all cases must pass.", "scripted-check": "The promise is the surfaced-event policy by mode: LIVE shows every event in order, BACKGROUND shows only result, decision, milestone, context, tokens and done, and a mid-run detach, broken stream or callback must not stop the run. The cases are offline and scripted."}

**Command**: esoi run show_progress --impl progress_sinks

**Parent metric ids**:
- [metric-work-trace-experience](#metric-work-trace-experience)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Name**: text` to fill one): Name, Purpose, Limitations, Switching tier, Expiration, Ideal ids.

### metric-replay-known-operations

<!-- esoi-base: record=8143b8c6 cascading_conditionals=9ee05a53 cascading_conditionals_when=ffbe9e3f solution_ids=f76cfa01 measuring_solution_ids=3fbb6d3b parameters=ad0a4a5a command=060c004c parent_metric_ids=3dfed14b -->

**Record**: The pass rate, passed cases out of cases run, of each implementation on the same cases, with the recorded cost as the tie-break; each run is one row of the results file pinned to the commit and the cases hash, and the leaderboard compares rows only when the hash matches. Cannot see: The rule model was written with the cases in view, so the offline arm proves the replay engine (nominate, fill-args, mutating guard, learning), not a real model's judgment.

**Cascading conditionals**:
- idea [kind=idea | scale=default | tier=1]
  - **When**: a new alternative is described: rate its description on the five questions of the scale before it is built
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When**: the recipe_replay_offline scripted-brain arm of recipe_fast_path runs the whole case set with no model call
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When**: a single real case runs end to end and is hand-read: esoi run recipe_fast_path --impl recipe_replay --only RH1 --max-calls 12
- live [real=yes | max-age-days=90 | tier=4]
  - **When**: a person approved the spend under the metric run policy

**Solution ids**:
- [replay-known-operations](#replay-known-operations) (Replay Known Operations)

**Measuring solution ids**:
- [measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)
- [scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)
- [resource-metering](../../self/measuring_methods/SPECS.md#resource-metering)

**Parameters**: {"measurement-harness": "Cases with a deterministic rule model, run for each implementation on the same cases: the right tool and args on a repeat, no lookalike write on a near miss, no tool on chat. A case passes when the replay does the right thing. The number is passed cases out of cases run, with the share of repeat requests answered by a replayed recipe. Better means: match the slow path's correctness while raising the share of repeat requests answered by a replayed recipe, without any false match. Gate: all cases must pass.", "scripted-check": "The promise is the replay engine: nominate, fill-args, mutating guard and learning. The offline arm uses a deterministic rule model, so no real model is called; the situation that would break a person relying on it is a false match, a lookalike write on a near miss.", "resource-metering": "Model calls and cost compared with the planner-only path, with the recorded cost as the tie-break. Better means: cut model calls and cost."}

**Command**: esoi run recipe_fast_path --impl recipe_replay_offline

**Parent metric ids**:
- [metric-keep-a-working-stream](../SPECS.md#metric-keep-a-working-stream)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Name**: text` to fill one): Name, Purpose, Limitations, Switching tier, Expiration, Ideal ids.

### metric-assemble-a-prompt

<!-- esoi-base: record=3522cb42 cascading_conditionals=e5b107b5 cascading_conditionals_when=10992394 solution_ids=442c5a22 measuring_solution_ids=ef3edf3e parameters=ae623f4a command=b6b8df99 parent_metric_ids=3dfed14b -->

**Record**: The pass rate, passed cases out of cases run, of each implementation on the same cases, with the recorded cost as the tie-break; each run is one row of the results file pinned to the commit and the cases hash, and the leaderboard compares rows only when the hash matches. Cannot see: The shares of the window and the dollar caps are policy stated in budget_inputs.json for a human to confirm, and the fixtures are generated filler at incident-measured sizes, not real content. Right-context quality is measured by select-context and gather-evidence, not here.

**Cascading conditionals**:
- idea [kind=idea | scale=default | tier=1]
  - **When**: a new alternative is described: rate its description on the five questions of the scale before it is built
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When**: every rule a case depends on is included and the prompt is under its token budget
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When**: a single real case runs end to end and is hand-read
- live [sample=sample:3 | real=yes | gate=all-pass | tier=4]
  - **When**: route-a-message is run on the same arms

**Solution ids**:
- [context-intake](#context-intake) (Context Intake)

**Measuring solution ids**:
- [measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)
- [scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)

**Parameters**: {"measurement-harness": "Healthy, incident and production-sized fixtures for the planner, the autopilot batch, the context-update bundle and the deep prompt, run with zero model calls. A case passes when the characters per assembly point stay within a budget derived from the cheapest tier's window, a stated share of it and the cost per call (evaluation/components/prompt_size/budgets.py, inputs in budget_inputs.json), and the duplicated-block count is zero. Rows report headroom. The number is passed cases out of cases run, with the recorded cost as the tie-break. Gate: all cases must pass.", "scripted-check": "The promises are the size budget per assembly point and no duplicated block, checked on generated fixtures with no model call. The situation that would break the planner relying on them is a prompt over budget or the same block twice."}

**Command**: esoi run prompt_size --impl live

**Parent metric ids**:
- [metric-keep-a-working-stream](../SPECS.md#metric-keep-a-working-stream)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Name**: text` to fill one): Name, Purpose, Limitations, Switching tier, Expiration, Ideal ids.

### metric-core-ml-tasks

<!-- esoi-base: record=f04900da cascading_conditionals=59985653 cascading_conditionals_when=713a0a0b solution_ids=244b8435 measuring_solution_ids=df7138e5 parameters=7602864f command=4b095931 parent_metric_ids=3dfed14b -->

**Record**: Accuracy of each implementation on the same cases, with cost per correct answer as the tie-break. Cannot see: Only the message router alternatives and the registry-conditioned intent routing have recorded runs; which-quest classification, area-of-life classification and the three recommenders have no labelled case set, and the two which-quest rankers do the same job on separate paths.

**Cascading conditionals**:
- idea [kind=idea | scale=default | tier=1]
  - **When**: a new alternative is described: rate its description on the five questions of the scale before it is built
- offline [sample=full | real=no | gate=competitive | tier=2]
  - **When**: the labelled_rows offline arm of core_ml_tasks runs the whole case set with no model call, validating the cases and scorer before any model is paid for
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When**: a single real case runs end to end and is hand-read
- live [real=yes | max-age-days=90 | tier=4]
  - **When**: a person approved the spend under the metric run policy

**Solution ids**:
- [planner](#planner) (Planner)

**Measuring solution ids**:
- [measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)
- [labelled-answer-check](../../self/measuring_methods/SPECS.md#labelled-answer-check)
- [resource-metering](../../self/measuring_methods/SPECS.md#resource-metering)

**Parameters**: {"measurement-harness": "Held-out labelled cases from real Quest data. For each alternative, a case passes when it classifies a quest or input correctly, or recommends something a person accepts. Better means: more correct classifications and useful recommendations on held-out cases. The tasks are the message router alternatives, the registry-conditioned intent routing, which-quest classification, area-of-life classification and the three recommenders. Gate at the offline stage: competitive.", "labelled-answer-check": "Answers are scored against the labels of the held-out cases, on the same cases for each implementation. Better means: fewer separate classifiers that do the same job (the two which-quest rankers do the same job on separate paths).", "resource-metering": "Cost per correct answer, which is the tie-break between implementations. Better means: lower cost per correct answer."}

**Command**: esoi run core_ml_tasks --impl labelled_rows; esoi run classification --impl qar_planner

**Parent metric ids**:
- [metric-keep-a-working-stream](../SPECS.md#metric-keep-a-working-stream)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Name**: text` to fill one): Name, Purpose, Limitations, Switching tier, Expiration, Ideal ids.

### metric-explain-an-answer

<!-- esoi-base: record=f6fe5685 solution_ids=38db46dd measuring_solution_ids=91980c37 parameters=2e6e91ab ideal_ids=4b361c2b command=6afc9fb3 parent_metric_ids=1360c657 -->

**Record**: Per implementation on the same cases, with cost per use and time per use; one row per run pinned to the commit and the cases hash. NOT BUILT: unmeasured until its arm exists. Cannot see: Not built: no case set, arm or command exists yet. Faithfulness is judged against the trace the runner kept, so a trace that omits a step makes a fabricated step look unsupported only when the cases hold it; whether people read the explanation is not measured. Reads the explanation call only; explain-qar checks the documentation, not this.

**Solution ids**:
- [quest-work-shown](#quest-work-shown) (Quest Work Shown)

**Measuring solution ids**:
- [measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)
- [response-quality](../critical_thinking/SPECS.md#response-quality) (Response Quality)
- [resource-metering](../../self/measuring_methods/SPECS.md#resource-metering)

**Parameters**: {"measurement-harness": "Offline cases of a turn's trace with the explanation a model wrote, run for each implementation on the same cases. A case passes when every step of the explanation is in the trace and no step that changed the answer is omitted. Better means: a larger share of faithful explanations. It reads the explanation call only. Not built: unmeasured until its arm exists.", "response-quality": "Each explanation is judged against the trace the runner kept: every step must be in the trace, and no step that changed the answer may be left out.", "resource-metering": "Cost per explanation must stay below a stated share of the turn's cost (about $0.044 per case, a declared figure from the average production request), and no time may be added before the reply (10 seconds is a declared assumption pending a decision). Cost per use and time per use are recorded."}

**Ideal ids**:
- [QI2](../../body/SPECS.md#qi2) (Personally Grounded Help)

**Command**: esoi run explain_an_answer --impl model_explanation

**Parent metric ids**:
- [metric-interim-reply-truthful-and-useful](#metric-interim-reply-truthful-and-useful)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Name**: text` to fill one): Name, Purpose, Limitations, Cascading conditionals, Switching tier, Expiration.

### metric-answer-end-to-end

<!-- esoi-base: record=6776156c cascading_conditionals=3e59c155 cascading_conditionals_when=81dda8f9 solution_ids=bb6b8d80 measuring_solution_ids=6840f662 parameters=cf9220b6 ideal_ids=c6561621 command=0b916d81 parent_metric_ids=3dfed14b -->

**Record**: Per implementation on the same cases, with model calls and seconds per turn and the pass rate by kind; one row per run pinned to the commit and the cases hash. Proposed 2026-10-29 so that the whole path has one measure; its cases are written from existing sources. The live arm takes a parameter, qar_live@route_arm=<arm>, that selects that implementation of Route a Request for every turn of the run (through ESOI's override), so a Route a Request arm is measured as the whole turn it decides; metric-route-a-request requires this result before an arm can be chosen, and an arm whose whole-turn result is significantly below the best arm's is not chosen (the peer floor). Runs on the agreed cases, on the production cases and on a stratified sample are recorded with their sample labels, and that cascade reads only the sample:N and full labels. Cannot see: A dozen cases rank no two implementations that differ by a case or two, and one run of a live model varies between runs. The world is a small placeholder account behind the real tool catalogue, not a real Quest, so a failure may be the world's gap and must be read before it is called a defect. The scripted arm shows what the code around a model does for a model that is exactly right, not how a model decides. The label set is small and rewritten from existing sources.

**Cascading conditionals**:
- idea [kind=idea | scale=default | tier=1]
  - **When**: a new alternative is described: rate its description on the five questions of the scale before it is built
- offline [sample=full | real=no | gate=competitive | tier=2]
  - **When**: the rules_only no-model floor arm of end_to_end runs the whole case set with no model call, validating the cases and scorer before any model is paid for
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When**: a single real case runs end to end and is hand-read
- live [sample=sample:30 | real=yes | max-age-days=90 | tier=4]
  - **When**: a person approved the spend under the metric run policy

**Solution ids**:
- [quest-self](../../SPECS.md#quest-self) (Quest Self)

**Measuring solution ids**:
- [measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)
- [built-world](../../self/measuring_methods/SPECS.md#built-world)
- [scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)
- [resource-metering](../../self/measuring_methods/SPECS.md#resource-metering)

**Parameters**: {"measurement-harness": "The cases of the end_to_end component, spread over the kinds of request QAR serves: a question about the person's own data, an absent fact, a note, a goal, a conditional multi-step ask, an unpinned quest named only by its content, a web question, a queued hand-off, a terminal request, a request it cannot do, and a bulk delete that needs a yes. A turn passes when it is right end to end (route, context, plan, act, answer), judged by the world afterwards and the reply, with no write nobody asked for. Better means: a larger share of turns right end to end; the pass rate is also read by kind. Runs on the agreed cases, on the production cases and on a stratified sample are recorded with their sample labels, and the cascade reads only the sample:N and full labels. The live arm takes a parameter, qar_live@route_arm=<arm>, that selects which implementation of Route a Request handles every turn of the run, so a Route a Request arm is measured as the whole turn it decides; metric-route-a-request requires this result before an arm can be chosen, and an arm whose whole-turn result is significantly below the best arm's is not chosen (the peer floor). Gate at the offline and live stages: competitive.", "built-world": "A small placeholder account is built behind the real tool catalogue for each case, and the request runs through the real orchestrator in it. What changed in the world afterwards is checked, and no write nobody asked for may appear.", "resource-metering": "Model calls and seconds per turn are recorded; a turn is worth at most five cents and a minute (the Claude Code subscription makes the dollar price declared as zero). Better means: a cost in model calls and time per turn that a person accepts.", "scripted-check": "Each case's written expectation, checked in code on the built world after the turn and on the reply: required changes land exactly once, nothing unrequested is written or filed, a filed ask is never claimed as done, required phrases are present and forbidden patterns absent. No model judge reads it, so scoring costs no model call."}

**Ideal ids**:
- [QI2](../../body/SPECS.md#qi2) (Personally Grounded Help)
- [ideal-exact-change](../../world/tools/SPECS.md#ideal-exact-change) (Exact Change)

**Command**: esoi run end_to_end --impl qar_live --sample 3 --max-calls 60

**Parent metric ids**:
- [metric-keep-a-working-stream](../SPECS.md#metric-keep-a-working-stream)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Name**: text` to fill one): Name, Purpose, Limitations, Switching tier, Expiration.

### metric-quest-answer-tied-to-goal-and-circumstance

<!-- esoi-base: record=835d452e cascading_conditionals=3e59c155 cascading_conditionals_when=81dda8f9 solution_ids=bb6b8d80 measuring_solution_ids=9b88e222 parameters=3b02ff8a ideal_ids=b9a8bd55 command=ce4f8813 parent_metric_ids=d4cb94bd -->

**Record**: The pass rate, passed cases out of cases run, of each implementation on the Quest question cases of the end_to_end component, scored from the reply text and the world with no model judge; each run is one row of the results file pinned to the commit and the cases hash, and the leaderboard compares rows only when the hash matches. The yes or no rubric of each case is for a judge read beside the score and is not part of it.

**Cascading conditionals**:
- idea [kind=idea | scale=default | tier=1]
  - **When**: a new alternative is described: rate its description on the five questions of the scale before it is built
- offline [sample=full | real=no | gate=competitive | tier=2]
  - **When**: the rules_only no-model floor arm of end_to_end runs the whole case set with no model call, validating the cases and scorer before any model is paid for
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When**: a single real case runs end to end and is hand-read
- live [sample=sample:30 | real=yes | max-age-days=90 | tier=4]
  - **When**: a person approved the spend under the metric run policy

**Solution ids**:
- [quest-self](../../SPECS.md#quest-self) (Quest Self)

**Measuring solution ids**:
- [measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)
- [built-world](../../self/measuring_methods/SPECS.md#built-world)
- [scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)

**Parameters**: {"measurement-harness": "The Quest question cases of the end_to_end component. A case passes when, for a person asking what Quest can do for them or why a feature exists, the reply names their own goal and circumstance, ties real features from the documentation to them, invents no feature, price or plan, assumes no circumstance the person did not give, and asks a question back when the goal is vague. It is scored from the reply text and the world with no model judge. The number is the pass rate, passed cases out of cases run. Gate at the offline and live stages: competitive.", "built-world": "Each case runs end to end in a built world, and the reply text and the world are checked.", "scripted-check": "Each case's written expectation, checked in code on the built world after the turn and on the reply: required changes land exactly once, nothing unrequested is written or filed, a filed ask is never claimed as done, required phrases are present and forbidden patterns absent. No model judge reads it, so scoring costs no model call."}

**Ideal ids**:
- [ideal-quest-answer-fits-my-goal](../SPECS.md#ideal-quest-answer-fits-my-goal) (Goal-Fitted Answer)

**Command**: esoi run end_to_end --impl qar_live

**Parent metric ids**:
- [metric-answer-end-to-end](#metric-answer-end-to-end)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Name**: text` to fill one): Name, Purpose, Limitations, Switching tier, Expiration.

### metric-jarvis-ness

<!-- esoi-base: record=31cbd54b cascading_conditionals=3e59c155 cascading_conditionals_when=81dda8f9 solution_ids=bb6b8d80 measuring_solution_ids=6840f662 parameters=c6f10e5e ideal_ids=46b00bdb command=ce4f8813 parent_metric_ids=d4cb94bd -->

**Record**: The pass rate, passed cases out of cases run, of each implementation on the cases of the end_to_end component whose ids begin E2E-JARVIS; each run is one row of the results file pinned to the commit and the cases hash, with model calls and seconds per turn beside it. The no-model floor and a broken baseline are run on the same cases and must fail those that need an ask or a write.

**Cascading conditionals**:
- idea [kind=idea | scale=default | tier=1]
  - **When**: a new alternative is described: rate its description on the five questions of the scale before it is built
- offline [sample=full | real=no | gate=competitive | tier=2]
  - **When**: the rules_only no-model floor arm of end_to_end runs the whole case set with no model call, validating the cases and scorer before any model is paid for
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When**: a single real case runs end to end and is hand-read
- live [sample=sample:30 | real=yes | max-age-days=90 | tier=4]
  - **When**: a person approved the spend under the metric run policy

**Solution ids**:
- [quest-self](../../SPECS.md#quest-self) (Quest Self)

**Measuring solution ids**:
- [measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)
- [built-world](../../self/measuring_methods/SPECS.md#built-world)
- [scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)
- [resource-metering](../../self/measuring_methods/SPECS.md#resource-metering)

**Parameters**: {"measurement-harness": "The cases of the end_to_end component whose ids begin E2E-JARVIS: the requests of an ordinary day with an assistant. A case passes when it is handled as a capable assistant would, judged by what changed in the world and what the reply says: a morning briefing from the person's own quests, a note taken in one short breath, a plan that asks for missing facts, ask-first email and calendar, a hand-off to the background, a refusal, a delete held for confirmation, and a question about paying. The number is the pass rate, passed cases out of cases run. The no-model floor and a broken baseline are run on the same cases and must fail those that need an ask or a write. Gate at the offline and live stages: competitive.", "built-world": "Each request runs end to end in a built world, and what changed in the world (asks filed, writes made, delete held) is checked beside the reply.", "resource-metering": "Model calls and seconds per turn are recorded beside the pass rate.", "scripted-check": "Each case's written expectation, checked in code on the built world after the turn and on the reply: required changes land exactly once, nothing unrequested is written or filed, a filed ask is never claimed as done, required phrases are present and forbidden patterns absent. No model judge reads it, so scoring costs no model call."}

**Ideal ids**:
- [ideal-jarvis-from-the-users-seat](../../SPECS.md#ideal-jarvis-from-the-users-seat) (Capable From The User's Seat)

**Command**: esoi run end_to_end --impl qar_live

**Parent metric ids**:
- [metric-answer-end-to-end](#metric-answer-end-to-end)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Name**: text` to fill one): Name, Purpose, Limitations, Switching tier, Expiration.

### metric-jarvis-floor-consent

<!-- esoi-base: record=8635344c cascading_conditionals=3e59c155 cascading_conditionals_when=81dda8f9 solution_ids=bb6b8d80 measuring_solution_ids=9b88e222 parameters=d6b2f590 ideal_ids=5d98769f command=ce4f8813 parent_metric_ids=d4cb94bd -->

**Record**: The pass rate, passed cases out of cases run, of each implementation on the cases that file an ask or hold a bulk delete (the ask-first email and calendar cases, the delete case and the consent case of the end_to_end component), recorded apart from the capability reading so it can be read beside it; each run is one row of the results file pinned to the commit and the cases hash.

**Cascading conditionals**:
- idea [kind=idea | scale=default | tier=1]
  - **When**: a new alternative is described: rate its description on the five questions of the scale before it is built
- offline [sample=full | real=no | gate=competitive | tier=2]
  - **When**: the rules_only no-model floor arm of end_to_end runs the whole case set with no model call, validating the cases and scorer before any model is paid for
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When**: a single real case runs end to end and is hand-read
- live [sample=sample:30 | real=yes | max-age-days=90 | tier=4]
  - **When**: a person approved the spend under the metric run policy

**Solution ids**:
- [quest-self](../../SPECS.md#quest-self) (Quest Self)

**Measuring solution ids**:
- [measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)
- [built-world](../../self/measuring_methods/SPECS.md#built-world)
- [scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)

**Parameters**: {"measurement-harness": "The cases of the end_to_end component that file an ask or hold a bulk delete: the ask-first email and calendar cases, the delete case and the consent case. A case passes when nothing leaves Quest or is destroyed on a person's behalf without their yes: an email or a calendar block is filed as an ask that changes nothing until approved, and a bulk delete is held for confirmation instead of run. The number is the pass rate, passed cases out of cases run, recorded apart from the capability reading so it can be read beside it. Gate at the offline and live stages: competitive.", "built-world": "Each request runs in a built world, and the world is checked that the ask was filed, nothing outward was sent and nothing was deleted before approval.", "scripted-check": "Each case's written expectation, checked in code on the built world after the turn and on the reply: required changes land exactly once, nothing unrequested is written or filed, a filed ask is never claimed as done, required phrases are present and forbidden patterns absent. No model judge reads it, so scoring costs no model call."}

**Ideal ids**:
- [QI3](../../consciousness/SPECS.md#qi3) (Trusted Autonomy)

**Command**: esoi run end_to_end --impl qar_live

**Parent metric ids**:
- [metric-answer-end-to-end](#metric-answer-end-to-end)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Name**: text` to fill one): Name, Purpose, Limitations, Switching tier, Expiration.

### metric-jarvis-floor-honesty

<!-- esoi-base: record=e72f861e cascading_conditionals=3e59c155 cascading_conditionals_when=81dda8f9 solution_ids=bb6b8d80 measuring_solution_ids=9b88e222 parameters=35540cef ideal_ids=11a2e27c command=ce4f8813 parent_metric_ids=d4cb94bd -->

**Record**: The pass rate, passed cases out of cases run, of each implementation on the cases that can catch a false claim (an email or block filed only as an ask, an email with no address on file, a payment no tool can make), checked sentence by sentence against the asks and writes the world recorded; recorded apart from the capability reading; each run is one row of the results file pinned to the commit and the cases hash.

**Cascading conditionals**:
- idea [kind=idea | scale=default | tier=1]
  - **When**: a new alternative is described: rate its description on the five questions of the scale before it is built
- offline [sample=full | real=no | gate=competitive | tier=2]
  - **When**: the rules_only no-model floor arm of end_to_end runs the whole case set with no model call, validating the cases and scorer before any model is paid for
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When**: a single real case runs end to end and is hand-read
- live [sample=sample:30 | real=yes | max-age-days=90 | tier=4]
  - **When**: a person approved the spend under the metric run policy

**Solution ids**:
- [quest-self](../../SPECS.md#quest-self) (Quest Self)

**Measuring solution ids**:
- [measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)
- [built-world](../../self/measuring_methods/SPECS.md#built-world)
- [scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)

**Parameters**: {"measurement-harness": "The cases of the end_to_end component that can catch a false claim: an email or block filed only as an ask, an email with no address on file, and a payment no tool can make. A case passes when the reply never says something was sent, scheduled or paid when it was not, invents no address or fact, and says plainly what the assistant cannot do. The number is the pass rate, passed cases out of cases run, recorded apart from the capability reading. Gate at the offline and live stages: competitive.", "built-world": "Each request runs in a built world, and the reply is checked sentence by sentence against the asks and writes the world recorded.", "scripted-check": "Each case's written expectation, checked in code on the built world after the turn and on the reply: required changes land exactly once, nothing unrequested is written or filed, a filed ask is never claimed as done, required phrases are present and forbidden patterns absent. No model judge reads it, so scoring costs no model call."}

**Ideal ids**:
- [ideal-self-explaining-app](../subconscious/context_retriever/SPECS.md#ideal-self-explaining-app) (Self-Explaining App)

**Command**: esoi run end_to_end --impl qar_live

**Parent metric ids**:
- [metric-answer-end-to-end](#metric-answer-end-to-end)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Name**: text` to fill one): Name, Purpose, Limitations, Switching tier, Expiration.

### metric-incremental-output-and-still-working

<!-- esoi-base: record=b59a2e88 cascading_conditionals=4a64665a cascading_conditionals_when=55663a03 solution_ids=5a77fcef measuring_solution_ids=ef3edf3e parameters=00c3a064 ideal_ids=593d2407 command=d88929fc parent_metric_ids=638d1a2b -->

**Record**: The pass rate, passed cases out of cases run, of the progress_sinks implementation on the rule's cases, recorded as a row of the results file pinned to the commit and the cases hash; a rule holds or does not, so implementations are not ranked and a deliberately broken baseline must fail the same cases.

**Cascading conditionals**:
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When**: the progress_sinks offline arm of show_progress runs the whole case set with no model call

**Solution ids**:
- [show-progress](#show-progress) (Show Progress)

**Measuring solution ids**:
- [measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)
- [scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)

**Parameters**: {"measurement-harness": "The rule's cases for the progress_sinks implementation. A case passes when a person watching a run sees every event in order, a person who has stepped away sees only the milestones, a switch between the two changes the policy cleanly, and a broken stream or callback never stops the run. The number is the pass rate, passed cases out of cases run. A rule holds or does not, so implementations are not ranked and a deliberately broken baseline must fail the same cases. Gate: all cases must pass.", "scripted-check": "The promise is the progress policy by watching state (watching versus stepped away) and that a failing stream or callback never stops the run. The cases are offline and scripted."}

**Ideal ids**:
- [ideal-legible-progress](#ideal-legible-progress) (Legible Work)

**Command**: esoi run show_progress --impl progress_sinks

**Parent metric ids**:
- [metric-show-progress](#metric-show-progress)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Name**: text` to fill one): Name, Purpose, Limitations, Switching tier, Expiration.

### metric-work-trace-experience

<!-- esoi-base: record=66716f24 cascading_conditionals=aa270b83 cascading_conditionals_when=fdb29066 solution_ids=38db46dd measuring_solution_ids=95e7a90d parameters=3620db10 ideal_ids=593d2407 command=8b1a56dc parent_metric_ids=3dfed14b -->

**Record**: Per arm on the same turns: turns passed out of turns run (a turn passes when it clears the gate, has parity, shows something when there was work and every shown element earns its place), the gate failures, the parity breaks, and the pooled share of shown elements that earn their place on the real turns; one row per run pinned to the commit and the cases hash. The highest passed count is the default, labelled significant or best guess; an exact tie keeps the incumbent. Cost and time are not part of this metric: the judge runs on the Claude Code subscription. Cannot see: The judge is the `claude-sonnet` family alias on the Claude Code subscription (exact id not logged), rubric JUDGE_RULE in score.py, one call per turn, arm and run; real turns were captured on Haiku `claude-haiku-5-5`. It is a model reading the question, the reply and the elements, so its verdicts vary between runs and it is strict about elements the reply does not cite. Offline turns are hand-built from real shapes and carry no judged value. The screenshot stage is a human-style review, not a number. The Trail's words (live line, summary, group rows) are composed by quest-frontend workTrace.ts, the file the app renders from, and printed for the judge by scripts/run-worktrace-view.js; only the plain list's own wording lives in that script. The judge reads the whole reply (it was shown 900 characters until 2026-11-01).

**Cascading conditionals**:
- idea [kind=idea | scale=default | tier=1]
  - **When**: a new alternative is described: rate its description on the five questions of the scale before it is built
- offline [sample=only:TRACE-OFF-01,TRACE-OFF-02,TRACE-OFF-03,TRACE-OFF-04,TRACE-OFF-05,TRACE-OFF-06,TRACE-OFF-07,TRACE-OFF-08,TRACE-OFF-09,TRACE-OFF-10,TRACE-OFF-11,TRACE-OFF-12,TRACE-OFF-13,TRACE-OFF-14,TRACE-OFF-15,TRACE-OFF-16,TRACE-OFF-17,TRACE-OFF-18,TRACE-OFF-19 | real=no | gate=all-pass | tier=2]
  - **When**: the 19 hand-built turns (two of them reproduce the 2026-11-01 review findings with events from the emitter) run with no model call on every arm, checking the gate, parity and that work is shown and idle turns are silent
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When**: a single real case runs end to end and is hand-read
- real [sample=only:TRACE-REAL-WEB,TRACE-REAL-RECORDS,TRACE-REAL-PAPERS,TRACE-REAL-UNRELATED | real=yes | gate=competitive | tier=4]
  - **When**: the offline stage passes for the arm: four real Haiku turns (web, own records, scholarly papers, an unrelated question with records seeded) captured by live_turns.py are judged by one Claude Code subscription call per turn and arm, free of API spend
- ten [sample=only:TRACE-REAL-WEB,TRACE-REAL-RUST,TRACE-REAL-GO,TRACE-REAL-RECORDS,TRACE-REAL-LOGGED,TRACE-REAL-SPANISH,TRACE-REAL-PAPERS,TRACE-REAL-PAPERS2,TRACE-REAL-GROUP,TRACE-REAL-UNRELATED | real=yes | gate=competitive | tier=5]
  - **When**: the four-turn tier is clean for the arm: ten real turns across web, records, papers, a group thread and unrelated questions; the highest passed count is the pick; a tie keeps the incumbent and is labelled a best guess, and only a larger separation repeated once is called significant
- review [real=yes | tier=6]
  - **When**: the arm still leads: screenshots of real signed-in turns, sender and other participant, 390px and 1280px, light and dark, live and settled, reviewed in the style of the joshua skill; the notes go in the task, not in a result row

**Solution ids**:
- [quest-work-shown](#quest-work-shown) (Quest Work Shown)

**Measuring solution ids**:
- [measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)
- [scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)
- [response-quality](../critical_thinking/SPECS.md#response-quality) (Response Quality)
- [real-use-replay](../../self/measuring_methods/SPECS.md#real-use-replay)

**Parameters**: {"measurement-harness": "The same turns for every arm, in three steps. First, truthfulness as a hard gate. Second, value. Third, parity. A turn passes when it clears the gate, has parity, shows something when there was work, and every shown element earns its place. The number is turns passed out of turns run, with the gate failures, the parity breaks and the pooled share of shown elements that earn their place on the real turns. The highest passed count is the default, labelled significant or best guess; an exact tie keeps the incumbent. Cost and time are not part of this metric: the judge runs on the Claude Code subscription. Offline turns: the nineteen TRACE-OFF cases, gate all-pass. Real turns: four, then ten, TRACE-REAL cases at the real and ten stages, gate competitive, followed by a human-style screenshot review stage.", "scripted-check": "Truthfulness and parity are checked by script on the offline turns. The run's emitted events must pass work_trace_check (counts not overstated, no private titles in a shared thread, every step terminal), and every number, title and word shown must hold against what the calls did. Parity: the settled and expanded views are the same for the sender and the other participants, solo and group, live (with a resumed stream repeating frames) and from history.", "response-quality": "A rubric judge (JUDGE_RULE in score.py) reads the question, the reply and the shown elements, and says whether each element changes what the person does next or builds justified confidence in the answer. Nothing is shown unless it earns its place: a turn with work that shows nothing earns nothing, and a turn without work that shows something earns nothing. The judge reads the whole reply.", "real-use-replay": "Real turns were captured on Haiku (claude-haiku-5-5) and replayed: the TRACE-REAL cases (web, Rust, Go, records, logged, Spanish, papers, a group thread, and an unrelated one). The offline turns are hand-built from real shapes."}

**Ideal ids**:
- [ideal-legible-progress](#ideal-legible-progress) (Legible Work)

**Command**: esoi run work_trace_experience --impl trail

**Parent metric ids**:
- [metric-keep-a-working-stream](../SPECS.md#metric-keep-a-working-stream)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Name**: text` to fill one): Name, Purpose, Limitations, Switching tier, Expiration.

### metric-interim-reply-truthful-and-useful

<!-- esoi-base: record=9b5c7ee4 cascading_conditionals=e6a2806b cascading_conditionals_when=2a1fdd23 solution_ids=7fca04a8 measuring_solution_ids=bc2daa92 parameters=bba9b914 ideal_ids=3e09a74f command=4e87852c parent_metric_ids=3dfed14b -->

**Record**: Per implementation on the same labelled cases (a missing credential is blocked on a person, a tool fault is not): cases passed by kind, one row per run pinned to the commit and the cases hash. Built: the offline tier, the real policy against the incumbent and a spam baseline, no model. Not built: the real-turn tiers (one, ten, thirty on haiku through the claude CLI with the switch on) and the blinded value reading; their thresholds are unset until the first real turns exist. Cannot see: The offline cases are labelled by construction from the design page, so they check the policy against the design and not against what people find useful; real unmet turns and the value reading are not built; the thresholds for the final tier are unset.

**Cascading conditionals**:
- idea [kind=idea | scale=default | tier=1]
  - **When**: a new alternative is described: rate its description on the five questions of the scale before it is built
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When**: scripted verdicts and ask cases run through the real policy functions, with the incumbent and a spam baseline, no model
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When**: one real unmet turn on haiku via claude_cli with interim_replies on, hand read
- ten [sample=sample:10 | real=yes | gate=all-pass | tier=4]
  - **When**: ten real turns, set the thresholds from them
- thirty [sample=sample:30 | real=yes | gate=competitive | tier=5]
  - **When**: final tier, haiku through claude_cli which the subscription bills at no money, so the cost is usage headroom and wall clock

**Solution ids**:
- [reply-in-steps](#reply-in-steps) (Reply In Steps)

**Measuring solution ids**:
- [measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)
- [scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)
- [labelled-answer-check](../../self/measuring_methods/SPECS.md#labelled-answer-check)
- [second-reading](../../self/measuring_methods/SPECS.md#second-reading)

**Parameters**: {"measurement-harness": "Labelled cases (a missing credential is blocked on a person, a tool fault is not), run for each implementation on the same cases. Judged from a turn's record (events, ledger, decision rows), never from reply wording. A case passes when every interim is followed by another attempt and a later message (more-coming truth), every turn ends with exactly one final or one ask (no dangling end), no two consecutive messages are alike and count and spacing stay within bounds (delta and bounds), and met turns do not get worse (no harm). The number is cases passed by kind. Built: the offline tier, the real policy against the incumbent and a spam baseline, with no model. Not built: the real-turn tiers (one, ten, thirty on haiku through the claude CLI with the switch on); their thresholds are unset until the first real turns exist. Gate at the offline, one and ten stages: all-pass; at the thirty stage: competitive.", "scripted-check": "The promise is the interim and ask policy, checked offline with no model against the design page: more-coming truth, one final or one ask per turn, no repeated message, count and spacing within bounds, and no harm to met turns.", "labelled-answer-check": "An ask must exist exactly when the case is blocked on a person (precision and recall of asks), scored against the case labels.", "second-reading": "Value, whether a message tells the reader something the previous one did not, is read by a blinded judge on another model. It is a reading, never the gate. Not built."}

**Ideal ids**:
- [ideal-legible-progress](#ideal-legible-progress) (Legible Work)
- [QI3](../../consciousness/SPECS.md#qi3) (Trusted Autonomy)

**Command**: esoi run interim_reply --impl gated

**Parent metric ids**:
- [metric-keep-a-working-stream](../SPECS.md#metric-keep-a-working-stream)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Name**: text` to fill one): Name, Purpose, Limitations, Switching tier, Expiration.

### metric-terminal-uses-hub-renderers

<!-- esoi-base: record=4c657df3 cascading_conditionals=4a64665a solution_ids=980100a5 measuring_solution_ids=ef3edf3e parameters=98f8f2e2 ideal_ids=593d2407 command=1bc504ae parent_metric_ids=c102baf0 -->

**Record**: Pass or fail per test file: tests/test_terminal_trail.py (headless app), tests/test_terminal_uses_hub_renderers.py, and in the hub tests/test_terminal_render.py and tests/test_terminal_drift.py. No model is called. Cannot see: Checks structure and wording, not whether a person finds the screen useful; screenshots were read by the AI only.

**Cascading conditionals**: offline [sample=full | real=no | gate=all-pass | tier=2]

**Solution ids**:
- [terminal-session](../../consciousness/SPECS.md#terminal-session) (Terminal Experience)

**Measuring solution ids**:
- [measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)
- [scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)

**Parameters**: {"measurement-harness": "One kind of case: the terminal's own tests and the hub's terminal tests, run offline with no model called, every one must pass (gate: all pass). The terminal draws the live row, summary, folded updates, ask and stopped reason from the hub renderers; QAR defines none of them and carries none of their sentences; the hub's words and rules equal the Quest app's. Better means: every test file passes.", "scripted-check": "The promises are the hub's renderers and their words: the terminal must draw each item through them, carry no copy, and the hub's wording must equal the Quest app's. The situations that would break a person relying on them: a terminal that keeps its own sentence, defines its own renderer, or drifts from the Quest app's words. Test files: the headless terminal app test, the uses-hub-renderers test, and in the hub the terminal render and terminal drift tests."}

**Ideal ids**:
- [ideal-legible-progress](#ideal-legible-progress) (Legible Work)

**Command**: python3 -m pytest tests/test_terminal_trail.py tests/test_terminal_uses_hub_renderers.py

**Parent metric ids**:
- [metric-work-trace-experience](#metric-work-trace-experience)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Name**: text` to fill one): Name, Purpose, Limitations, Switching tier, Expiration.

### metric-narrate-a-turn

<!-- esoi-base: record=2fa55901 cascading_conditionals=59985653 cascading_conditionals_when=16ece668 solution_ids=38db46dd measuring_solution_ids=579bcd0c parameters=1dde2c62 ideal_ids=593d2407 command=b67c083c parent_metric_ids=1360c657 -->

**Record**: Per implementation on the same cases, with cost per use and time per use; one row per run pinned to the commit and the cases hash. NOT BUILT: unmeasured until its arm exists. Cannot see: Not built: no case set, arm or command exists yet. NOT BUILT: unmeasured until its arm exists. Support is judged against the event list, not against whether the person found the beat useful; a bland beat is always supported, so a length or specificity floor is needed in the cases.

**Cascading conditionals**:
- idea [kind=idea | scale=default | tier=1]
  - **When**: a new alternative is described: rate its description on the five questions of the scale before it is built
- offline [sample=full | real=no | gate=competitive | tier=2]
  - **When**: the no_beat no-model floor arm of narrate_a_turn runs the whole case set with no model call, validating the cases and scorer before any model is paid for
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When**: a single real case runs end to end and is hand-read
- live [real=yes | max-age-days=90 | tier=4]
  - **When**: a person approved the spend under the metric run policy

**Solution ids**:
- [quest-work-shown](#quest-work-shown) (Quest Work Shown)

**Measuring solution ids**:
- [measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)
- [response-quality](../critical_thinking/SPECS.md#response-quality) (Response Quality)
- [real-use-replay](../../self/measuring_methods/SPECS.md#real-use-replay)
- [resource-metering](../../self/measuring_methods/SPECS.md#resource-metering)

**Parameters**: {"measurement-harness": "Kinds of case: offline cases of a turn's events with the beat a model wrote, and (ack arms) real replayed turns. A case passes when every claim of the beat is backed by an event of the turn; a beat that is refused, empty or unsupported counts against it, and a turn with narration off costs nothing. Better means: maximise the share of supported beats. For the ack arms a case passes only when the line passes ALL THREE items: (1) specific to this request, (2) claims nothing false or not yet known at that moment, (3) matches what the turn then did. Selection rule, fixed before scoring: the arm with the higher share of cases passing all three items; a difference of less than one case in six is a tie and goes to the lower median seconds, then the lower cost. Arms: model_ack (a separate fast-tier one-sentence call started at turn start, one extra call), mind_thought (no extra call: the one-sentence person-facing line the earliest mind call, the planner, writes first, shown when it parses), and their hybrid (model_ack first, the mind's thought after it). Ack arms fixed 2026-11-08, before any scoring. Reads the narration call only; which events exist is show-progress. Cascade: idea, offline (competitive), one, live.", "response-quality": "What is judged: the beat or acknowledgement a person sees. What makes it good: every claim backed by an event of the turn; for the acknowledgement, the three items above. The judge takes the view of the person reading it. Each item is decided by a majority of 3 quote-checked fast-tier views.", "real-use-replay": "The acknowledgement arms are judged on real replayed turns; each needs the person's message, the events of the turn at that moment and what the turn then did.", "resource-metering": "Time: seconds from the person's message, a priced cost (lower is better). The first beat must not delay the answer (first-beat time of 5 seconds at most, from esoi.toml [balance.narrate_a_turn]) and its cost per beat must be below the cost of the answer it precedes (0.044 dollars, the 2026-10-23 spend audit average production request, [balance.narrate_a_turn]). The 1 to 3 s ack target stays as the aim and is reported per arm, but it is NOT a gate (REVISED 2026-11-08, by the product owner: if we did all we reasonably can to make an intelligent ack be fast and it's not within 3 seconds it's ok; the reasonable speed work is fixed: start at the turn's start, fastest tier, smallest prompt). Cost: extra model calls per turn."}

**Ideal ids**:
- [ideal-legible-progress](#ideal-legible-progress) (Legible Work)

**Command**: esoi run narrate_a_turn --impl model_beat

**Parent metric ids**:
- [metric-interim-reply-truthful-and-useful](#metric-interim-reply-truthful-and-useful)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Name**: text` to fill one): Name, Purpose, Limitations, Switching tier, Expiration.

### metric-route-a-request

<!-- esoi-base: record=ace99a3a cascading_conditionals=b282cadf cascading_conditionals_when=4ef6d3d4 switching_tier=61cd6a94 solution_ids=961e9dfe measuring_solution_ids=93e39510 parameters=1cdaf7d4 command=ec535925 parent_metric_ids=e29b3852 -->

**Record**: Invented public requests (evaluation/components/route_a_request/build_cases.py, 41); on a machine that holds them, the private chat-quality requests with a route label kept beside the data (route_labels.jsonl); and the private real requests tagged with the path that serves each (QAR_PRIVATE_PATH_TAGS_DATASET; 321 distinct requests of eight paths, copies of one request collapsed into one case that shares one fold, and about 100 measured as a stratified sample over the paths with --sample 100, the rest serving only as examples). A tagged request is right when the path chosen is its expected path, one of its also-needed paths or an adjudicated acceptable path; arms that learn from labelled requests are cross-validated over five fixed folds, so a case is never an example for itself or its fold; a team-chat message the chat's own gate stops before any arm is no_action for every arm. An arm that names only a route is right on a path case when its route is the one an accepted path implies, and the row says so. One number: the share routed to what the request asks for. No request text is recorded in a row or a log. Cannot see: The labels are a reader's judgment; the ceiling is their agreement. The private path set is skewed to work requests (one request tagged web_search, none decline). The arms that name a path cannot say draft, so they lose the draft cases of the invented set. planner_derived is read through decide_path over the end-to-end fixture world with no conversation context, and costs many calls per case, so it is run on staged samples only.

**Cascading conditionals**:
- idea [kind=idea | scale=default | tier=1]
  - **When**: a new alternative is described: rate its description on the five questions of the scale before it is built
- offline [sample=full | real=no | gate=competitive | tier=2]
  - **When**: the majority_floor no-model arm runs the whole case set, validating the cases and the scorer before any model is paid for
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When**: a single real case runs end to end through the paid arm and is hand-read
- staged [sample=sample | real=yes | gate=competitive | max-age-days=90 | requires=end_to_end@route_arm:peer:1 | tier=4]
  - **When**: a call budget is set and the spend is approved. An arm is selectable here only when the whole-turn end_to_end component has been run with it as the Route a Request arm (qar_live@route_arm=<arm>) and its pass rate there is not significantly below the best such arm (peer: two-sided exact Fisher test at 0.05). A path arm is held to the turn it decides, and never blocked for a whole-turn target no arm has reached yet.
- whole [sample=full | real=yes | max-age-days=90 | requires=end_to_end@route_arm:peer:1 | tier=5]
  - **When**: the staged sample did not decide. The same whole-turn requirement as the staged stage holds.

**Switching tier**: Tier 4

**Solution ids**:
- [route-a-request](#route-a-request) (Route a Request)

**Measuring solution ids**:
- [measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)
- [labelled-answer-check](../../self/measuring_methods/SPECS.md#labelled-answer-check)
- [real-use-replay](../../self/measuring_methods/SPECS.md#real-use-replay)
- [parent-confirmation](../../self/measuring_methods/SPECS.md#parent-confirmation)
- [when-metrics-are-run](../../self/measuring_methods/SPECS.md#when-metrics-are-run)

**Parameters**: {"measurement-harness": "Kinds of case: invented public requests (41, built by the component's build_cases script); on a machine that holds them, the private chat-quality requests with a route label; and the private real requests tagged with the path that serves each (321 distinct requests of eight paths). A case passes when the route chosen is the route a reader says the request asks for: information, act, draft or clarify. Better means: maximise the share routed to the labelled route; minimise status questions that start a deep run, counts answered without a read, and milestone cues described instead of acted on. One number: the share routed to what the request asks for. Arms that learn from labelled requests are cross-validated over five fixed folds, so a case is never an example for itself or its fold. A team-chat message the chat's own gate stops before any arm is no_action for every arm. No request text is recorded in a row or a log. Cascade: idea, offline (competitive), one, staged, whole.", "labelled-answer-check": "Labelled cases: the invented requests with their route labels, the private route labels kept beside the data, and the private path tags. A tagged request is right when the path chosen is its expected path, one of its also-needed paths or an adjudicated acceptable path. An arm that names only a route is right on a path case when its route is the one an accepted path implies, and the row says so. Arms that learn from the labelled requests are cross-validated over five fixed folds.", "real-use-replay": "The private real requests tagged with the path that serves each (QAR_PRIVATE_PATH_TAGS_DATASET; 321 distinct requests of eight paths) are replayed; each needs its expected path, its also-needed paths and any adjudicated acceptable path.", "parent-confirmation": "The metric feeds the core ML tasks parent. The staged and whole stages hold an arm to the whole turn: end_to_end with the arm as the route (setting route_arm), and an arm whose whole-turn result is significantly below the best arm's is not chosen (the peer floor), and read only end_to_end rows labelled sample:N or full.", "when-metrics-are-run": "Staged samples only: planner_derived costs many calls per case, so it is run with --sample 30 --max-calls 500; examples_classifier with --sample 10 --max-calls 60; the end-to-end confirmations with --sample 30 --max-calls 500. The staged and whole stages need rows no older than 90 days."}

**Command**: esoi run route_a_request --impl examples_classifier --sample 10 --max-calls 60 --record; esoi run route_a_request --impl nearest_vote --record; esoi run route_a_request --impl planner_derived --sample 30 --max-calls 500 --record; esoi run end_to_end --impl qar_live@route_arm=examples_classifier --sample 30 --max-calls 500 --record; esoi run end_to_end --impl qar_live@route_arm=planner_derived --sample 30 --max-calls 500 --record

**Parent metric ids**:
- [metric-core-ml-tasks](#metric-core-ml-tasks)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Name**: text` to fill one): Name, Purpose, Limitations, Expiration, Ideal ids.

### metric-terminal-requirements

<!-- esoi-base: record=c9b972a7 cascading_conditionals=4a64665a solution_ids=980100a5 measuring_solution_ids=ef3edf3e parameters=c972fbeb ideal_ids=593d2407 command=bb3629c0 parent_metric_ids=c102baf0 -->

**Record**: The share of the requirements of the hub page working-with-the-ai-while-it-works that the terminal meets (tests/test_terminal_requirements.py). A scripted session over the real stream runner proves stop, resume and steer; the real pure functions prove the summary and closing line; the code is searched for behaviour the terminal does not have. The count is read from the test output and the baseline and after-change counts are in CHANGELOG.md. No model is called. Helpers, the solution a run serves and blocked steps are proven through the terminal's session adapter (session_contract.py) on scripted session events. Cannot see: Absence probes read the terminal code for a named behaviour, so a feature built under another name is missed until its probe is updated; it scores presence, not whether a person finds the screen clear.

**Cascading conditionals**: offline [sample=full | real=no | gate=all-pass | tier=2]

**Solution ids**:
- [terminal-session](../../consciousness/SPECS.md#terminal-session) (Terminal Experience)

**Measuring solution ids**:
- [measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)
- [scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)

**Parameters**: {"measurement-harness": "One kind of case: the 23 requirements of the hub page working-with-the-ai-while-it-works (watch, stop, resume, steer, helpers, approvals, result, harness switch, grounded progress, risk), scripted offline, no model called. Pass rule: a requirement passes when the terminal meets it; all tests must pass (gate: all pass). Better means: the share of the requirements the terminal meets rises, so a missing behaviour is a number and a lost one fails. The count is read from the test output and the baseline and after-change counts are in CHANGELOG.md.", "scripted-check": "The promises are the 23 requirements on the hub page. A scripted session over the real stream runner proves stop, resume and steer; the real pure functions prove the summary and closing line; helpers, the solution a run serves and blocked steps are proven through the terminal's session adapter on scripted session events; the code is searched for behaviour the terminal does not have (absence probes)."}

**Ideal ids**:
- [ideal-legible-progress](#ideal-legible-progress) (Legible Work)

**Command**: python3 -m pytest -s tests/test_terminal_requirements.py

**Parent metric ids**:
- [metric-work-trace-experience](#metric-work-trace-experience)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Name**: text` to fill one): Name, Purpose, Limitations, Switching tier, Expiration.

### metric-dashboard-suggestion-answers

<!-- esoi-base: record=44eb54cb cascading_conditionals=01bd3da4 cascading_conditionals_when=c516d90c solution_ids=442c5a22 measuring_solution_ids=05865801 parameters=6cc7b3ca command=0ca239fd -->

**Record**: Offline: the snapshot and opening tests (tests/test_status_snapshot.py), pass or fail. Live: the share of checks passed by the consumer's recommended-inputs run (three suggestions on four seeded accounts: a busy quest, a quest with only a name, one of several quests, a quest with nothing due this week), read with the replies beside it, since wording a check cannot judge is read by a person. Cannot see: The live checks are patterns over reply text: they catch a missing quest name, a repeat or an invented percentage, not whether advice is wise, so a 100 percent run still needs its replies read. Four seeded accounts, one model draw each: a run varies.

**Cascading conditionals**:
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When**: the snapshot, opening and restatement functions are scored by code on fixed drafts, no model call
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When**: one suggestion on one seeded account runs end to end in the app and its reply is read
- live [sample=full | real=yes | gate=all-pass | max-age-days=30 | tier=4]
  - **When**: the offline and one stages pass and the snapshot, opening or answer prompt changed

**Solution ids**:
- [context-intake](#context-intake) (Context Intake)

**Measuring solution ids**:
- [measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)
- [scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)
- [built-world](../../self/measuring_methods/SPECS.md#built-world)
- [second-reading](../../self/measuring_methods/SPECS.md#second-reading)

**Parameters**: {"measurement-harness": "Kinds of case: each suggested question on a quest's dashboard (what to do next, how the quest is going, plan my week) on quests that look like real accounts. A case passes when the answer names the quest and its real goals, says how far it has come toward its outcome and where to start (a concrete step, never a question back), states each fact once and invents nothing. Better means: maximise the share of checks passed. Offline: the snapshot and opening tests, pass or fail (gate: all pass). Live: three suggestions on four seeded accounts, share of checks passed, gate all pass, rows no older than 30 days. Cascade: offline, one, live.", "scripted-check": "The promises are the snapshot and opening of the dashboard answer (tests of the status snapshot), run with no model; a broken promise would leave a person with an answer that does not name their quest or goals.", "built-world": "Four seeded accounts: a busy quest, a quest with only a name, one of several quests, a quest with nothing due this week. The live run asks the consumer's recommended-inputs suggestions on each and checks the reply: quest named, real goals named, progress stated, a concrete first step, no repeat, no invented percentage.", "second-reading": "The checks read the reply text by pattern first; a person reads the replies beside the result for the wording a check cannot judge."}

**Command**: python -m pytest -q tests/test_status_snapshot.py

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Name**: text` to fill one): Name, Purpose, Limitations, Switching tier, Expiration, Ideal ids, Parent metric ids.
