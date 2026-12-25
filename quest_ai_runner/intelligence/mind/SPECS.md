# Specifications of mind

**Mind**
*Generated from the CSV files in this folder by `esoi check --write-docs` (or `esoi specs pages`). You may edit the fields below, here on GitHub or in an editor: write each field as `**Name**: text`, a list as bullets, a new specification as a `### new` heading with its fields under the kind it belongs to. A field written by a person carries `[human]` inside its bold name (generated; leave it as it is). Then run `esoi specs apply`, which writes your changes into the CSV files; `esoi check` reports a page with changes not yet applied. Lines that start with `>` are generated and are not read back.*

**Go to**: [Overview of this folder](README.md) · Parent intent: [Intelligence](../SPECS.md#intelligence)

## Intent

### mind

<!-- esoi-base: name=a765af77 vision_statement=17d300b8 opportunities=68c39a73 solution_coherence=6f2f750d implements=1796ac8f uses_solution_ids=bc07eb06 artifacts=de9bcc59 description=a3507a5e advantages=62b21a88 disadvantages=bf936eed -->

**Name:** Mind

**Vision statement:** Each request is thought through step by step from everything its work has established so far.

**Opportunities:** The loop's prompt can be rebuilt for each step from a template, cached head and context layers, the newest observations in full and older ones in one line, so a step's input stays small while the final answer still sees everything. That opens questions the parent solution does not ask: how much of the earlier steps a planner must see to keep continuity (from the second step the selected arm replaces the transcript with a short note that refers to step one, and its continuity is unmeasured), how a person is kept informed while a turn works (a first line, interim replies, the trail of what was done) without paying a model call for every line, and how a request that worked before skips the loop by replaying its known steps.

**Solution coherence:** Mind works one request in steps, each building on what the earlier ones established. Context Intake takes in what was prepared for the request and what workers brought back, as one view. Planner decides where the request goes, whether to answer it, use a tool or hand it to deep work. Replay Known Operations repeats a request that worked before without planning it again. Quest Work Shown tells the person what the assistant is doing. Reply In Steps sends an interim message when an attempt has not met the goal. Show Progress chooses what the person sees of a run by how they follow it.

**Implements:** [plan-and-respond-to-a-request](../SPECS.md#plan-and-respond-to-a-request) (Plan and respond to a request)

**Uses solution ids:**
- [choose-a-model-for-each-tier](../../world/model_plumbing/SPECS.md#choose-a-model-for-each-tier) (Choose a model for each tier)
- [quest-self](../../SPECS.md#quest-self) (Hold the assistant to what a Quest user meets in a day)

**Artifacts:**
- [quest_ai_runner/intelligence/mind/area_mind.py](area_mind.py)

**Description:** Each step is a fresh planner call built from the template, the cached head and context layers, the newest observations in full and older ones in one line; from the second step the transcript and the context block are replaced by a short note that refers to step one.

**Advantages:** Built and selected; the smallest planner input per step; the final answer still sees everything.

**Disadvantages:** From the second step the planner sees neither the transcript nor the context block, and is told it saw them; continuity across steps is unmeasured.

> Not filled in (add a line such as `**Solution diagram:** text` to fill one): Solution diagram, Definitions.

## Problems

### prob-progress-unreadable

<!-- esoi-base: name=5695f96a description=095e1cf6 who_has_it=7da0e7bd significance=7b0b14ea impediment=0649f8c8 workarounds=1adb105e solution_ids=b610f766 ideal_ids=593d2407 parent_problem_ids=7c37f46d -->

**Name:** Unreadable Work

**Description:** A person cannot see what their AI is doing for them: whether background work is moving, or what an answer rests on.

**Who has it:** People and teammates watching a live chat or a background run, and people who read an answer about their own goals, notes and decisions.

**Significance:** A silent run looks like a failure, so people interrupt work that was going fine, repeat the request or give up, and a stuck run can go unnoticed. An answer whose path is hidden is harder to trust or correct than the same answer shown with the work behind it.

**Impediment:** What is shown has to be true to what the run did, so it cannot be invented; the same event stream suits a live viewer, a background milestone feed and a log; the trace of a turn is long and mostly noise; and an explanation a model writes can sound right and be wrong.

**Workarounds:** Raw log tailing, spinners, per-step messages and a final summary only; progress sinks that show every event while a person watches and milestones once the run is in the background; interim replies for an attempt that did not meet the goal; the work trace shown beside a reply; linking sources.

**Solution ids:**
- [quest-work-shown](#quest-work-shown) (Show Quest work and what an answer rests on)
- [detect-a-stalled-run](../../world/tools/SPECS.md#detect-a-stalled-run) (Detect a stalled run)
- [reply-in-steps](#reply-in-steps) (Reply in steps)
- [show-progress](#show-progress) (Show progress)
- [go-on-with-a-stopped-task](#go-on-with-a-stopped-task) (Go on with a stopped task)

**Ideal ids:**
- [ideal-legible-progress](#ideal-legible-progress) (Legible Work)

**Parent problem ids:**
- [QP3](../../../esoi/request-and-decision-routing/SPECS.md#qp3) (Decisions Not Reaching The Person)

> Not filled in (add a line such as `**Context:** text` to fill one): Context, Constraints.

### prob-general-question-answered-as-records-question

<!-- esoi-base: name=4b0ba7ad description=acc99922 who_has_it=83c3fe49 significance=7fefb3f8 impediment=a0b165d2 workarounds=9e1dc93a solution_ids=52ff1c49 ideal_ids=927f5517 parent_problem_ids=7c37f46d -->

**Name:** General Question Answered As A Records Question

**Description:** A person asks a general question (how to practice, learn or improve something) inside a quest, and the answer is a decline ("your records do not cover this") or a thin line, or reads the question in an everyday sense instead of the quest's own subject.

**Who has it:** People who ask their AI for practical help on the subject of their own quest.

**Significance:** The most common useful question is the one the records cannot settle, and a declined or generic answer teaches the person the assistant is of no use outside their data.

**Impediment:** The same words are a records question in one turn and a general one in the next; a reply standard written for records questions (three sentences, no list) fits it badly; a declined answer is stored and retrieved back into later turns; and a question's terms mean what the quest's subject says they mean.

**Workarounds:** A reply voice rule against declining; a longer answer when the person asks for detail.

**Solution ids:**
- [plan-a-request-into-pieces](#plan-a-request-into-pieces) (Plan a request into pieces)

**Ideal ids:**
- [ideal-answers-in-the-sense-of-the-quest](#ideal-answers-in-the-sense-of-the-quest) (Answers In The Quest's Own Sense)

**Parent problem ids:**
- [QP3](../../../esoi/request-and-decision-routing/SPECS.md#qp3) (Decisions Not Reaching The Person)

> Not filled in (add a line such as `**Context:** text` to fill one): Context, Constraints.

## Ideals

### ideal-legible-progress

<!-- esoi-base: name=f9bfb7da principle=348b14f6 state_description=250a3470 hints_of_measurement=e9409967 problem_ids=2f53e786 solution_ids=4e467b98 parent_ideal_ids=5d98769f -->

**Name:** Legible Work

**Principle:** A person can see what their AI is doing for them and what an answer rests on, as much as they need and no more, for the mode they are in.

**State description:** A live viewer sees every step, a background viewer sees milestones and the requests meant for them, a turn that cannot finish yet says whether work continues and what only the person can do, and an answer shows how it was reached; nothing important is buried.

**Hints of measurement:** For each mode, the set of events shown against the set that mode defines; on turns that did not finish, whether the person can tell what happens next; on answers, whether the stated basis matches what the turn read.

**Problem ids:**
- [prob-progress-unreadable](#prob-progress-unreadable) (Unreadable Work)

**Solution ids:**
- [quest-work-shown](#quest-work-shown) (Show Quest work and what an answer rests on)
- [reply-in-steps](#reply-in-steps) (Reply in steps)
- [show-progress](#show-progress) (Show progress)
- [detect-a-stalled-run](../../world/tools/SPECS.md#detect-a-stalled-run) (Detect a stalled run)
- [go-on-with-a-stopped-task](#go-on-with-a-stopped-task) (Go on with a stopped task)

**Parent ideal ids:**
- [QI3](../../consciousness/SPECS.md#qi3) (Trusted Autonomy)

### ideal-answers-in-the-sense-of-the-quest

<!-- esoi-base: name=ed618dbd principle=453cafff state_description=2b6e0ab1 hints_of_measurement=a7428169 problem_ids=e5f739ea solution_ids=52ff1c49 parent_ideal_ids=5d98769f -->

**Name:** Answers In The Quest's Own Sense

**Principle:** A general question asked inside a quest is answered in full, from general knowledge, about the quest's own subject, and the answer states its basis once and briefly.

**State description:** The reach judge marks a question its records cannot settle as general; the planner gives it the advice shape (a full answer, no sentence or list cap); the open quest's identity leads the context, and the question's terms are read in its sense, with the reading stated when a term is still ambiguous; the context holds nothing unrelated to the question or the quest, and nothing a deleted turn left behind.

**Hints of measurement:** On cases that pair a general question with a quest whose subject gives its words a particular sense: whether the reach verdict is general, whether the reply opens with its first practice, holds several concrete items about the quest's subject, and says nothing about what the records lack; whether any selected context is unrelated to the question.

**Problem ids:**
- [prob-general-question-answered-as-records-question](#prob-general-question-answered-as-records-question) (General Question Answered As A Records Question)

**Solution ids:**
- [plan-a-request-into-pieces](#plan-a-request-into-pieces) (Plan a request into pieces)

**Parent ideal ids:**
- [QI3](../../consciousness/SPECS.md#qi3) (Trusted Autonomy)

## Solutions

> **Solutions of this intent at a glance** (generated)
>
> - [merge-context-into-one-view](#merge-context-into-one-view) Chosen now: [The Planner Prompt Written by the Real Loop](#merge-context-into-one-viewplanner_prompt) (it is the one selected). [Live Assembly-Point Driver](#merge-context-into-one-viewlive) is a challenger at offline.
> - [plan-a-request-into-pieces](#plan-a-request-into-pieces) Chosen now: [The Loop Planner Decides the Route](planner/SPECS.md#plan-a-request-into-piecesplanner_route) (it is the one selected). [Keyword Rules Floor](#plan-a-request-into-pieceskeyword_rules) is a challenger at three.
> - [quest-work-shown](#quest-work-shown): Show events by the mode the person is in, from the structure of the turn, and keep private titles out of shared team threads. Chosen now: [The Trail (Live Line, One Summary Line, Expandable Groups)](response_writer/SPECS.md#quest-work-showntrail) (it is the one selected). The metric's leader is [One Model Call Writes the Explanation from the Trace (Today)](#quest-work-shownmodel_explanation).
> - [replay-known-operations](#replay-known-operations): Recognises a repeated request by its match to a recorded successful operation and replays it, filling only the arguments. Chosen now: [The Recipe Store of the Loop](#replay-known-operationsstored_recipes) (it is the one selected). [Offline Planner-Only Baseline](#replay-known-operationsplanner_only_offline) is a challenger at live.
> - [reply-in-steps](#reply-in-steps): A pure decision over structural inputs (enum verdict, whether the loop runs again, an open ask, receipts and coverage, a clock and two counters); nothing reads the wording of model output. Chosen now: [The Structural Gate of core/interim_policy.py](response_writer/SPECS.md#reply-in-stepsgated) (it is the one selected and the metric determines it best, 24 of 24 cases).
> - [show-progress](#show-progress): Chooses which events of a run reach a person, according to whether they are watching live or in the background. Chosen now: [Stream, Milestone and Fan-Out Sinks](#show-progressstream) (it is the one selected). [Sink Policy Cases](#show-progressprogress_sinks) is a challenger at offline.
> - [route-a-request](#route-a-request) Chosen now: [One call over the nearest labelled requests](#route-a-requestexamples_classifier) (it is the one selected). The metric's leader is [Route Read Off the Planner Decision](#route-a-requestplanner_derived).
> - [resolve-a-reference](#resolve-a-reference) No implementation is selected yet.
> - [go-on-with-a-stopped-task](#go-on-with-a-stopped-task): Keep what a task's model calls answered in Quest's database under the task, and ask them with the task's own request, so a task taken up again is answered from there. Chosen now: [Answers Kept Under the Task](#go-on-with-a-stopped-taskkept_under_the_task) (it is the one selected).

### merge-context-into-one-view

<!-- esoi-base: name=306e2d3d metric_ids=228c4d2b implementations=7b87f9d4 interface_name=0c5169ce selected=0d8d230c authoritative_metric_id=7ab55571 adopts=b20c125c -->

> Chosen now: [The Planner Prompt Written by the Real Loop](#merge-context-into-one-viewplanner_prompt) (it is the one selected). [Live Assembly-Point Driver](#merge-context-into-one-viewlive) is a challenger at offline.

**Name:** Merge context into one view

**Approach:**

**Purpose:**

**Description:**

**Measures of success:**

**Milestones:**

**Metric ids:**
- [metric-assemble-a-prompt](#metric-for-merge-context-into-one-view-assemble-a-prompt)
- [metric-dashboard-suggestion-answers](#metric-for-merge-context-into-one-view-dashboard-suggestion-answers)

**Implementations:**
- [live](#merge-context-into-one-viewlive) (Live Assembly-Point Driver)
- [situational](#merge-context-into-one-viewsituational) (Planner Prompt with Only the Rules That Apply to the Turn)
- [planner_prompt](#merge-context-into-one-viewplanner_prompt) (The Planner Prompt Written by the Real Loop)

**Interface name:** PromptAssembling

**Selected:** [planner_prompt](#merge-context-into-one-viewplanner_prompt) (The Planner Prompt Written by the Real Loop)

**Authoritative metric id:** [metric-assemble-a-prompt](#metric-for-merge-context-into-one-view-assemble-a-prompt)

**Adopts:** @hub/merge-context-into-one-view

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Out of scope:** text` to fill one): Out of scope, Knowledge, Tags, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Specializes, Problem ids, Ideal ids.

### plan-a-request-into-pieces

<!-- esoi-base: name=e9bde20f problem_ids=e5f739ea ideal_ids=927f5517 metric_ids=fb2967e2 implementations=e45774a6 interface_name=602eb537 selected=ef3a42e3 authoritative_metric_id=741141a3 adopts=5e23138b -->

> Chosen now: [The Loop Planner Decides the Route](planner/SPECS.md#plan-a-request-into-piecesplanner_route) (it is the one selected). [Keyword Rules Floor](#plan-a-request-into-pieceskeyword_rules) is a challenger at three.

**Name:** Plan a request into pieces

**Approach:**

**Purpose:**

**Description:**

**Measures of success:**

**Milestones:**

**Problem ids:**
- [prob-general-question-answered-as-records-question](#prob-general-question-answered-as-records-question) (General Question Answered As A Records Question)

**Ideal ids:**
- [ideal-answers-in-the-sense-of-the-quest](#ideal-answers-in-the-sense-of-the-quest) (Answers In The Quest's Own Sense)

**Metric ids:**
- [metric-route-a-message](../../consciousness/request_intake/SPECS.md#metric-for-plan-a-request-into-pieces-route-a-message)
- [metric-core-ml-tasks](#metric-for-plan-a-request-into-pieces-core-ml-tasks)

**Implementations:**
- [qar_planner](#plan-a-request-into-piecesqar_planner) (Full Planner Decision)
- [keyword_rules](#plan-a-request-into-pieceskeyword_rules) (Keyword Rules Floor)
- [planner_route](planner/SPECS.md#plan-a-request-into-piecesplanner_route) (The Loop Planner Decides the Route)
- [message-route-family](#plan-a-request-into-piecesmessage-route-family) (Classify Through the Message Router Alternatives)
- [registry-conditioned-routing](#plan-a-request-into-piecesregistry-conditioned-routing) (Route with the Registry of Examples, by Model Tier)
- [labelled_rows](#plan-a-request-into-pieceslabelled_rows) (Measured Only on Labelled Rows)
- [none_mapped](#plan-a-request-into-piecesnone_mapped) (No Task Mapped to a Measure)

**Interface name:** MessageRouting

**Selected:** [planner_route](planner/SPECS.md#plan-a-request-into-piecesplanner_route) (The Loop Planner Decides the Route)

**Authoritative metric id:** [metric-route-a-message](../../consciousness/request_intake/SPECS.md#metric-for-plan-a-request-into-pieces-route-a-message)

**Adopts:** @hub/plan-a-request-into-pieces

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Out of scope:** text` to fill one): Out of scope, Knowledge, Tags, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Specializes.

### quest-work-shown

<!-- esoi-base: name=bdf95179 approach=3b75201a purpose=2d748c62 description=cb3a81d6 out_of_scope=3c2b5c1d measures_of_success=990c597d milestones=0cafc107 knowledge=529e8036 tags=45d5f3ca parameters=8fa884c9 inputs=e5f2a8b3 outputs=a6a4a0cf effects=2a3c944d usage_notes=7a3a9468 application_question=d2e0f6ba specializes=73fc6418 problem_ids=2f53e786 ideal_ids=593d2407 metric_ids=75b74247 implementations=cc1246cc interface_name=997b2c59 selected=897abbb1 authoritative_metric_id=c102baf0 -->

> Chosen now: [The Trail (Live Line, One Summary Line, Expandable Groups)](response_writer/SPECS.md#quest-work-showntrail) (it is the one selected). The metric's leader is [One Model Call Writes the Explanation from the Trace (Today)](#quest-work-shownmodel_explanation).

**Name:** Show Quest work and what an answer rests on

**Approach:** Show events by the mode the person is in, from the structure of the turn, and keep private titles out of shared team threads.

**Purpose:** Let a person see what their AI is doing for them and what an answer rests on.

**Description:** A person can see what their AI is doing for them.

**Out of scope:** Deciding what to do (Mind); checking what a reply claims about the account (Quest Account Truth).

**Measures of success:** One balanced number over turn events, long runs and private titles in shared team threads: what is shown matches what the mode defines and what happened.

**Milestones:**
1. One balanced number covers narration, steps, progress, explanation and the work trace on Quest turns.
2. Every run-state fact the Quest screens can show (structure, spend against ceilings, the soft limit and end reason, the stop decision, what was touched outside the folder, cost, helpers) is sent in the shapes Quest validates, and a person's Resume continues the stored session. [met: 2026-11-10 for what the frontend's session-experience check can read (every D row); nothing yet seen live in a browser]

**Knowledge:** Owner feedback, said once (2026-04-11): auto-run is on by default and the code is not shown, so people are not overwhelmed with code;Owner feedback, said once (2026-12-15): the app marks when a result came from a quick operation or a template, and a person who wants to may edit its raw parameters afterward, or beforehand when approval before execution is required

**Tags:** [{"tag": "messages-to-people", "risk_ids": []}]

**Parameters:** person_mode (the mode a person is in), first_beat_length (the length of a first beat)

**Inputs:** turn_events (the events of a turn or run)

**Outputs:** shown_work (first beats, steps, progress lines, an explanation and a work trace)

**Effects:** person_messages (messages to the person), model_calls (one model call for narration and one for an explanation)

**Usage notes:** Shown beside the reply in chat and as milestones in the background.

**Application question:** How much of your assistant's work do you want to see, and how soon should the first sign of progress appear?

**Specializes:** @hub/write-the-response

**Problem ids:**
- [prob-progress-unreadable](#prob-progress-unreadable) (Unreadable Work)

**Ideal ids:**
- [ideal-legible-progress](#ideal-legible-progress) (Legible Work)

**Metric ids:**
- [metric-explain-an-answer](#metric-for-show-quest-work-and-what-an-answer-rests-on-explain-an-answer)
- [metric-work-trace-experience](#metric-for-show-quest-work-and-what-an-answer-rests-on-work-trace-experience)
- [metric-narrate-a-turn](#metric-for-show-quest-work-and-what-an-answer-rests-on-narrate-a-turn)

**Implementations:**
- [no_beat](#quest-work-shownno_beat) (Fixed Status Line, No Model Call (Floor, Proposed))
- [model_explanation](#quest-work-shownmodel_explanation) (One Model Call Writes the Explanation from the Trace (Today))
- [trace_template](#quest-work-showntrace_template) (Template over the Trace, No Model Call (Floor, Proposed))
- [no_trace](#quest-work-shownno_trace) (Nothing Shown (the Status Quo Before the Trail))
- [plain_list](#quest-work-shownplain_list) (A Plain List of Every Step)
- [terminal_trail](#quest-work-shownterminal_trail) (The Terminal Draws the Trail from the Hub's Renderers)
- [model_beat](response_writer/SPECS.md#quest-work-shownmodel_beat) (One Cheap Model Call per Turn Writes the Beat (Today))
- [trail](response_writer/SPECS.md#quest-work-showntrail) (The Trail (Live Line, One Summary Line, Expandable Groups))
- [run_facts](#quest-work-shownrun_facts) (Run Facts Relay over the Hub's Data Form (Producer of the Run-State Ticks))

**Interface name:** ProgressSink;WorkShowing

**Selected:** [trail](response_writer/SPECS.md#quest-work-showntrail) (The Trail (Live Line, One Summary Line, Expandable Groups))

**Authoritative metric id:** [metric-work-trace-experience](#metric-for-show-quest-work-and-what-an-answer-rests-on-work-trace-experience)

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Adopts:** text` to fill one): Adopts.

### replay-known-operations

<!-- esoi-base: name=77eea01f approach=58d4d725 purpose=2dc96b5a description=6eba9183 out_of_scope=6508e377 measures_of_success=8cd9aeb0 milestones=58567590 knowledge=bdabf63e parameters=f1964afa inputs=c6bd5429 outputs=f1803e6e effects=9865285d usage_notes=298a121e application_question=01839680 specializes=5e23138b problem_ids=01210caf ideal_ids=204e0a94 metric_ids=0e3e015b implementations=6f773687 interface_name=cc6d6c8d selected=2cb200de authoritative_metric_id=0e3e015b milestones_sentence=509778fb -->

> Chosen now: [The Recipe Store of the Loop](#replay-known-operationsstored_recipes) (it is the one selected). [Offline Planner-Only Baseline](#replay-known-operationsplanner_only_offline) is a challenger at live.

**Name:** Replay known operations

**Approach:** Recognises a repeated request by its match to a recorded successful operation and replays it, filling only the arguments.

**Purpose:** Speeds up a quest's repeated operations by recognising a request that worked before and replaying the known steps.

**Description:** A request that worked before is answered without planning again.

**Out of scope:** Lookalike writes that only resemble a recorded operation, and plain conversation.

**Measures of success:** Right tool and arguments on a repeat, no tool on a near miss or on chat, a large share of repeats served from recipes, and fewer model calls than the planner-only path at the same pass rate.

**Milestones:**
- recipe-replay-planner [metric=metric-replay-known-operations@tier-4]
  - **Sentence:** Recipe replay and the planner-only path reach the same pass rate on repeat requests when both run live through the claude CLI, with recipe replay making fewer model calls and its hit rate recorded.

**Knowledge:** A lookalike request must never trigger a write, so replay carries a guard for mutating operations and a minimum match score. The offline arm uses a rule model written with the cases in view, so it proves the engine, not a real model's judgment. Recipes are learned only from successes.;Owner feedback, said once more (2026-12-05, strengthens the recipe rule): a simple standard operation finishes within 20 seconds, and testing continues until such requests work in the chat

**Parameters:** recipe_store (the recipe store path, or none for memory only), min_match_score (the minimum match score), scope_tags (scope tags for learning and matching), planner_model_tier (the planner model tier)

**Inputs:** user_request (a user request), tool_registry (the registry of available tools)

**Outputs:** run_result (the reply text and exit reason of the run, with the tool executed and its arguments when a recipe fired)

**Effects:** learn_recipe (learns a new recipe after a successful operation and rewrites the recipe file atomically under a lock), execute_tool (may execute a tool)

**Usage notes:** Enable by configuring a recipe store on the orchestrator; compare against a planner-only run on the same tasks before trusting it, and keep mutating operations behind the guard.

**Application question:** Where should repeated operations be remembered, and how closely must a new request match one before it is replayed?

**Specializes:** @hub/plan-a-request-into-pieces

**Problem ids:**
- [prob-unrequested-or-partial-changes](../../world/tools/SPECS.md#prob-unrequested-or-partial-changes) (Unrequested Or Partial Changes)

**Ideal ids:**
- [ideal-exact-change](../../world/tools/SPECS.md#ideal-exact-change) (Exact Change)

**Metric ids:**
- [metric-replay-known-operations](#metric-for-replay-known-operations)

**Implementations:**
- [recipe_replay](#replay-known-operationsrecipe_replay) (Live Recipe Replay Arm)
- [planner_only](#replay-known-operationsplanner_only) (Live Planner-Only Baseline)
- [recipe_replay_offline](#replay-known-operationsrecipe_replay_offline) (Offline Recipe Replay Arm)
- [planner_only_offline](#replay-known-operationsplanner_only_offline) (Offline Planner-Only Baseline)
- [stored_recipes](#replay-known-operationsstored_recipes) (The Recipe Store of the Loop)

**Interface name:** OperationReplaying

**Selected:** [stored_recipes](#replay-known-operationsstored_recipes) (The Recipe Store of the Loop)

**Authoritative metric id:** [metric-replay-known-operations](#metric-for-replay-known-operations)

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Tags:** text` to fill one): Tags, Adopts.

### reply-in-steps

<!-- esoi-base: name=6a85e975 approach=76338001 purpose=335e57cc description=996c9e06 out_of_scope=56da66b6 measures_of_success=f9f0c84c milestones=b713e85d knowledge=da311551 parameters=f2e2f4c2 inputs=7bbf927c outputs=c63b535f effects=615e89b9 usage_notes=0a0223ee application_question=d4e7d68c specializes=73fc6418 problem_ids=2f53e786 ideal_ids=593d2407 metric_ids=1360c657 implementations=cb78da1b interface_name=20e24220 selected=8f998dfb authoritative_metric_id=1360c657 milestones_sentence=1752fb2c -->

> Chosen now: [The Structural Gate of core/interim_policy.py](response_writer/SPECS.md#reply-in-stepsgated) (it is the one selected and the metric determines it best, 24 of 24 cases).

**Name:** Reply in steps

**Approach:** A pure decision over structural inputs (enum verdict, whether the loop runs again, an open ask, receipts and coverage, a clock and two counters); nothing reads the wording of model output.

**Purpose:** Lets a person see progress and the reason for more work during a long turn without being spammed.

**Description:** A person hears how a long turn is going without being spammed.

**Out of scope:** Whether and how the app groups and collapses the messages (quest-frontend), which run events surface as progress (show-progress does that) and the work trace (quest-work-shown does that).

**Measures of success:** metric-interim-reply-truthful-and-useful. Standing conditions: Never send an interim unless another attempt follows. Never repeat a message with nothing new in it. Never read the wording of model output to decide.

**Milestones:**
- offline-cases-pass [metric=metric-interim-reply-truthful-and-useful@tier-5]
  - **Sentence:** The offline cases pass for the real policy and fail for the spam baseline.
- real-turn-haiku [metric=metric-interim-reply-truthful-and-useful@tier-5]
  - **Sentence:** One real turn on haiku through the claude CLI is hand read with the switch on.

**Knowledge:** docs/explanation/incremental-replies-and-asks.md sections 6, 7 and 10; core/ask_policy.py.

**Parameters:** max_interims_per_turn (max_interims_per_turn), min_seconds_between_interims (min_seconds_between_interims)

**Inputs:** attempt_state (the attempt's verdict, receipts, coverage and the turn's ledger)

**Outputs:** send_decision (send or skip with a reason), interim_payload (the interim event payload)

**Effects:** no_effects (none; the caller emits the event)

**Usage notes:** Selected today: gated (code exists; the switch is off, so the live behaviour is the incumbent until it is turned on). The incumbent today and the spam baseline are measurement arms only.

**Application question:** How many progress updates may a long answer give, and how many seconds apart at least?

**Specializes:** @hub/write-the-response

**Problem ids:**
- [prob-progress-unreadable](#prob-progress-unreadable) (Unreadable Work)

**Ideal ids:**
- [ideal-legible-progress](#ideal-legible-progress) (Legible Work)

**Metric ids:**
- [metric-interim-reply-truthful-and-useful](#metric-for-reply-in-steps)

**Implementations:**
- [today](#reply-in-stepstoday) (Behaviour Before the Build (No Interim for an Unmet Attempt))
- [every_attempt](#reply-in-stepsevery_attempt) (An Interim on Every Unmet Attempt (Spam Baseline))
- [gated](response_writer/SPECS.md#reply-in-stepsgated) (The Structural Gate of core/interim_policy.py)
- [plain-status-from-records](response_writer/SPECS.md#reply-in-stepsplain-status-from-records) (First Message in Plain Words, Read from Goal and Milestone Records Only)

**Interface name:** InterimPolicy

**Selected:** [gated](response_writer/SPECS.md#reply-in-stepsgated) (The Structural Gate of core/interim_policy.py)

**Authoritative metric id:** [metric-interim-reply-truthful-and-useful](#metric-for-reply-in-steps)

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Tags:** text` to fill one): Tags, Adopts.

### show-progress

<!-- esoi-base: name=46d0200e approach=42197748 purpose=ecd933bc description=6d901c5d out_of_scope=9c778a31 measures_of_success=90f5e1de milestones=41b7d2de knowledge=59576a05 parameters=dacd4b6a inputs=e2719eda outputs=d1c5fd7b effects=6d74f6af usage_notes=f85c460d application_question=1d805a03 specializes=73fc6418 problem_ids=2f53e786 ideal_ids=593d2407 metric_ids=554a7269 implementations=dfe1c8f2 interface_name=1b73f3d1 selected=dca83e71 authoritative_metric_id=638d1a2b milestones_sentence=7a780e19 -->

> Chosen now: [Stream, Milestone and Fan-Out Sinks](#show-progressstream) (it is the one selected). [Sink Policy Cases](#show-progressprogress_sinks) is a challenger at offline.

**Name:** Show progress

**Approach:** Chooses which events of a run reach a person, according to whether they are watching live or in the background.

**Purpose:** Lets a person follow a run at the level they want, every step while they watch and only milestones once they step away.

**Description:** A person follows a run at the level they choose.

**Out of scope:** Deciding which events a run produces, since this solution only chooses which of them are shown.

**Measures of success:** Each mode surfaces exactly its stated set, order is preserved, a mid-run detach switches policy cleanly, and a failing stream or callback is swallowed. Standing conditions: Ensure live mode shows every event in order and background mode shows only result, decision, milestone, context, tokens and done. Never let a broken stream or callback stop the run.

**Milestones:**
- live-mode-shows [met=2026-10-22 | metric=metric-show-progress@tier-2]
  - **Sentence:** Live mode shows every event in order, background mode shows only results, decisions, milestones, context, tokens and done, and a broken stream never stops a run: all 14 offline cases pass.

**Knowledge:** Messaging policy lives in one place, the sinks, so the orchestrator only emits. Chatter such as planning and reading is dropped in the background so users are not spammed. A detach hands a live run to the background sink. This scores the sinks, not what the orchestrator emits.;Owner feedback, said once (2026-05-15): a reply streams to the person as it is generated, not only when complete

**Parameters:** mode (the mode: watching or away), host_supplied (the live-stream forward function and the per-event callbacks for the background sink are supplied by the host)

**Inputs:** progress_event (a progress event with a type and text), current_mode (the current mode)

**Outputs:** no_return (none returned; surfaced events reach the consumer's stream or callbacks)

**Effects:** callbacks_or_stream (calls consumer callbacks or pushes to a stream; swallows their failures)

**Usage notes:** Pick the sink by mode, fan out when a live run may detach, and keep sinks free of side effects beyond forwarding.

**Application question:** How much of a run do you want to follow while you watch, and how much once you step away?

**Specializes:** @hub/write-the-response

**Problem ids:**
- [prob-progress-unreadable](#prob-progress-unreadable) (Unreadable Work)

**Ideal ids:**
- [ideal-legible-progress](#ideal-legible-progress) (Legible Work)

**Metric ids:**
- [metric-show-progress](#metric-for-show-progress)
- [metric-incremental-output-and-still-working](#metric-for-show-progress-incremental-output-and-still-working)

**Implementations:**
- [stream](#show-progressstream) (Stream, Milestone and Fan-Out Sinks)
- [progress_sinks](#show-progressprogress_sinks) (Sink Policy Cases)
- [milestone](#show-progressmilestone) (Milestone Sink)

**Interface name:** ProgressShowing

**Selected:** [stream](#show-progressstream) (Stream, Milestone and Fan-Out Sinks)

**Authoritative metric id:** [metric-show-progress](#metric-for-show-progress)

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Tags:** text` to fill one): Tags, Adopts.

### route-a-request

<!-- esoi-base: name=b6ce87c2 knowledge=3ac996ae metric_ids=61b05dbc implementations=b1b4f4ad interface_name=c5341f85 selected=7c56aa13 authoritative_metric_id=61b05dbc adopts=51a6e41e -->

> Chosen now: [One call over the nearest labelled requests](#route-a-requestexamples_classifier) (it is the one selected). The metric's leader is [Route Read Off the Planner Decision](#route-a-requestplanner_derived).

**Name:** Route a request

**Approach:**

**Purpose:**

**Description:**

**Measures of success:**

**Milestones:**

**Knowledge:** Measured on 2026-12-15, counts in the results log and none of the private requests or labels in this repository. On the tagged real requests, cross-validated, the one-call arm over the nearest labelled requests names an accepted path far more often than the vote of the nearest or the commonest-path floor, and on a staged sample it led the planner-derived chain. A live typed turn asks the selected arm for the path first when the arm decides it in one call (DECIDES_PATH); no flag does this. Held to the whole turn (end_to_end with the arm as the route) neither arm met the 0.95 the cascade requires at its staged stage on a stratified sample, and the failures were the same in both except one wording check (a multi-part add that did only one goal, a web question answered without a search, a latency limit on a goal add), so they are not the path call's. The metric therefore does not yet choose between the arms; the shared failures are what to fix next.

**Metric ids:**
- [metric-route-a-request](#metric-for-route-a-request)

**Implementations:**
- [planner_derived](#route-a-requestplanner_derived) (Route Read Off the Planner Decision)
- [single_classifier](#route-a-requestsingle_classifier) (One Cheap Classifier Call)
- [majority_floor](#route-a-requestmajority_floor) (Always Information)
- [examples_classifier](#route-a-requestexamples_classifier) (One call over the nearest labelled requests)
- [nearest_vote](#route-a-requestnearest_vote) (Vote of the nearest labelled requests)

**Interface name:** RequestRouting

**Selected:** [examples_classifier](#route-a-requestexamples_classifier) (One call over the nearest labelled requests)

**Authoritative metric id:** [metric-route-a-request](#metric-for-route-a-request)

**Adopts:** @hub/route-a-request

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Out of scope:** text` to fill one): Out of scope, Tags, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Specializes, Problem ids, Ideal ids.

### resolve-a-reference

<!-- esoi-base: name=bbab93cd interface_name=6d278b4e adopts=b0daf10c -->

> No implementation is selected yet.

**Name:** Resolve a reference

**Approach:**

**Purpose:**

**Description:**

**Measures of success:**

**Milestones:**

**Interface name:** ReferenceResolving

**Adopts:** @hub/resolve-a-reference

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Out of scope:** text` to fill one): Out of scope, Knowledge, Tags, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Specializes, Problem ids, Ideal ids, Metric ids, Implementations, Selected, Authoritative metric id.

### go-on-with-a-stopped-task

<!-- esoi-base: name=74bb15ca approach=a02ee864 purpose=ce70e578 description=498888cc out_of_scope=0fd04217 measures_of_success=9c4d1131 milestones=cec7c265 parameters=903ea500 inputs=4fc285da outputs=126d1935 effects=9e965c70 usage_notes=a26fa5fe application_question=163573bd specializes=338505ee problem_ids=2f53e786 ideal_ids=593d2407 metric_ids=939bd56a implementations=da0b69f8 selected=da0b69f8 authoritative_metric_id=939bd56a milestones_sentence=1ca09990 -->

> Chosen now: [Answers Kept Under the Task](#go-on-with-a-stopped-taskkept_under_the_task) (it is the one selected).

**Name:** Go on with a stopped task

**Approach:** Keep what a task's model calls answered in Quest's database under the task, and ask them with the task's own request, so a task taken up again is answered from there.

**Purpose:** Let a task that stopped for a person, a limit or a restart be taken up again on any machine without paying for the same thinking twice.

**Description:** A task that is taken up again used to run every consideration pass afresh, because the note on how the earlier run ended was part of each prompt. The passes are now asked with the task's own request and kept under the task, so only a changed request, record or model is asked again. The store is Quest's, reached with the lane's own key, and the hub's Continue a path from kept outputs uses the same one for whole paths of steps and their writes.

**Out of scope:** The worker's own session (the delegated session is resumed by its handle), and the planner's calls, which read the state of the quest as it is now.

**Measures of success:** Model calls repeated when a task is taken up again unchanged: none of the kept ones; and every one that should change is asked again.

**Milestones:**
- no-pass-paid-twice [metric=metric-go-on-with-a-stopped-task@tier-2]
  - **Sentence:** A task taken up again with the same request makes no kept call a second time, and a changed request makes its own.

**Parameters:** None.

**Inputs:**
- task (its id and its own request)
- store (Quest's kept rows)

**Outputs:** answers (each pass's answer, kept or new)

**Effects:** rows_kept (writes the lane's own rows in Quest)

**Usage notes:** A lane fills `OrchestratorConfig.kept_outputs` from its Quest client. A server without the route keeps nothing, and the calls are made as before.

**Application question:** May what a task already worked out be kept in Quest, so it can go on later or elsewhere?

**Specializes:** @hub/continue-a-path-from-kept-outputs

**Problem ids:**
- [prob-progress-unreadable](#prob-progress-unreadable) (Unreadable Work)

**Ideal ids:**
- [ideal-legible-progress](#ideal-legible-progress) (Legible Work)

**Metric ids:**
- [metric-go-on-with-a-stopped-task](#metric-for-go-on-with-a-stopped-task)

**Implementations:**
- [kept_under_the_task](#go-on-with-a-stopped-taskkept_under_the_task) (Answers Kept Under the Task)

**Selected:** [kept_under_the_task](#go-on-with-a-stopped-taskkept_under_the_task) (Answers Kept Under the Task)

**Authoritative metric id:** [metric-go-on-with-a-stopped-task](#metric-for-go-on-with-a-stopped-task)

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Knowledge:** text` to fill one): Knowledge, Tags, Interface name, Adopts.

## Implementations

### plan-a-request-into-pieces:qar_planner

<!-- esoi-base: name=b94c78c7 description=d1e4b615 advantages=57e74aca disadvantages=49ac5952 artifacts=2cc07056 solution_id=52ff1c49 -->

**Name:** Full Planner Decision

**Description:** The orchestrator's own planner makes one planning call and its decision is the route. The call sees the message and a quest view and can return a tool with arguments, a deep brief, a confirm or a clarify. Only the planning step runs in the measured arm; nothing is executed.

**Advantages:** Returns a real decision with arguments, confirm and clarify handling, and the context to brief a deep run or ground an answer. It is what production uses, so the measurement is of the live behaviour. Selected because: core/orchestrator_planning.py (PLANNER_PROFILES). A QAR lane runs the pre-route stage first (core/pre_route.py, owned by operate-a-quest, whose default is pre_route) and this planner decides every message the pre-route does not settle; quest-backend passes no pre-router, so Quest chat runs the planner alone

**Disadvantages:** Every message pays for a planning call even when the request is plainly a simple tool use. Its rubric is long and has shown specific misses, such as sending a paraphrased state update to the wrong route and not confirming a mass destructive request.

**Artifacts:**
- [evaluation/components/classification/impls/qar_planner.py](../../../evaluation/components/classification/impls/qar_planner.py)

**Solution id:** [plan-a-request-into-pieces](#plan-a-request-into-pieces) (Plan a request into pieces)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### plan-a-request-into-pieces:keyword_rules

<!-- esoi-base: name=b1532b65 description=6a809768 advantages=dbd135dd disadvantages=1efb97c5 artifacts=488f69d2 solution_id=52ff1c49 -->

**Name:** Keyword Rules Floor

**Description:** Hand-written regular expressions map message wording to a route and tool with no model call: deep-work words send to deep, a few phrasings map to named tools, negations such as do not save map to answer, and the rest are answers. It is the baseline any model-based router must beat to justify its cost.

**Advantages:** Free, instant, deterministic and easy to audit, and it makes a meaningful floor for judging whether a model call earns its cost.

**Disadvantages:** It cannot fill arguments, handle multi-step requests, paraphrase or negation beyond its patterns, or confirm a destructive ask. Each new phrasing needs a new rule, so coverage decays as users word things differently.

**Artifacts:**
- [evaluation/components/classification/impls/keyword_rules.py](../../../evaluation/components/classification/impls/keyword_rules.py)

**Solution id:** [plan-a-request-into-pieces](#plan-a-request-into-pieces) (Plan a request into pieces)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### show-progress:stream

<!-- esoi-base: name=6312836b description=563d85e5 advantages=d9e44daf disadvantages=c3e08e5d artifacts=dc91962f solution_id=5a77fcef -->

**Name:** Stream, Milestone and Fan-Out Sinks

**Description:** The stream sink forwards every event to the consumer's stream, the milestone sink forwards only the always-surfacing event types to named callbacks, and the fan-out sink sends live events to both and supports detaching the live side. A failing forward or callback never breaks the run.

**Advantages:** Policy lives in one place so every consumer inherits it, and failures in a consumer cannot stop the work. Selected because: Mode selects StreamSink or MilestoneSink

**Disadvantages:** Policy is fixed by event type, so a consumer wanting a different split must write a sink, and swallowed failures can hide a dead stream.

**Artifacts:**
- [quest_ai_runner/consciousness/terminal/adapters_sinks.py](../../consciousness/terminal/adapters_sinks.py)

**Solution id:** [show-progress](#show-progress) (Show progress)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### show-progress:progress_sinks

<!-- esoi-base: name=6455738b description=0bd460f9 advantages=19d25fbe disadvantages=72bf9d89 artifacts=aa2fd2e4 solution_id=5a77fcef -->

**Name:** Sink Policy Cases

**Description:** Builds the production sinks and feeds them event sequences for live, background, handoff and broken-stream cases, recording what each surfaced.

**Advantages:** Offline and deterministic, and exercises the real sinks, including the failure paths.

**Disadvantages:** Scores the sinks only; it cannot say whether the orchestrator emits the right events.

**Artifacts:**
- [evaluation/components/show_progress/impls/progress_sinks.py](../../../evaluation/components/show_progress/impls/progress_sinks.py)

**Solution id:** [show-progress](#show-progress) (Show progress)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### replay-known-operations:recipe_replay

<!-- esoi-base: name=7324343b description=18006d78 advantages=c21a6885 disadvantages=77dea40f artifacts=2b5f3996 solution_id=f76cfa01 -->

**Name:** Live Recipe Replay Arm

**Description:** The orchestrator with a recipe store and the real model: the first success teaches a recipe, and a later matching request replays the tool call before any context search through one fill-arguments call.

**Advantages:** Measures the real cost and correctness benefit with a real model, changing only the recipe store against the baseline. Selected because: RunnerConfig.recipe_store

**Disadvantages:** Needs the model CLI and spends tokens; built but not recorded, so the real-model result is missing.

**Artifacts:**
- [evaluation/components/recipe_fast_path/impls/recipe_replay.py](../../../evaluation/components/recipe_fast_path/impls/recipe_replay.py)

**Solution id:** [replay-known-operations](#replay-known-operations) (Replay known operations)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### replay-known-operations:planner_only

<!-- esoi-base: name=35e9a679 description=b29e1f30 advantages=500df3f3 disadvantages=6d85b8ed artifacts=9a98eda5 solution_id=f76cfa01 -->

**Name:** Live Planner-Only Baseline

**Description:** The normal path with no recipe store: plan, search context, call the tool, reply, with one orchestrator for the whole run.

**Advantages:** The correctness reference every recipe approach must match, and it needs no learning state.

**Disadvantages:** Pays a full planning and search cost on every repeat; unrecorded for lack of an approved model run.

**Artifacts:**
- [evaluation/components/recipe_fast_path/impls/planner_only.py](../../../evaluation/components/recipe_fast_path/impls/planner_only.py)

**Solution id:** [replay-known-operations](#replay-known-operations) (Replay known operations)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### replay-known-operations:recipe_replay_offline

<!-- esoi-base: name=07576580 description=993a6c1f advantages=c7ee1b38 disadvantages=e6dee277 artifacts=1de0d6e8 solution_id=f76cfa01 -->

**Name:** Offline Recipe Replay Arm

**Description:** The live orchestrator and live recipe store over a fake tool world with a deterministic rule model standing in for the model, so the replay engine (nominate, fill arguments, mutating guard, learning) is exercised with its real model-call count.

**Advantages:** Offline, free and repeatable, and shows fewer model calls at the same pass rate.

**Disadvantages:** The rule model is an optimistic ceiling written with the cases in view, so it does not show real model judgment.

**Artifacts:**
- [evaluation/components/recipe_fast_path/impls/recipe_replay_offline.py](../../../evaluation/components/recipe_fast_path/impls/recipe_replay_offline.py)

**Solution id:** [replay-known-operations](#replay-known-operations) (Replay known operations)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### replay-known-operations:planner_only_offline

<!-- esoi-base: name=21bf4f10 description=06c361ca advantages=66758361 disadvantages=48ab4ee9 artifacts=8ff7a4d5 solution_id=f76cfa01 -->

**Name:** Offline Planner-Only Baseline

**Description:** The same orchestrator, fake world and rule model with no recipe store, so every request takes the full path.

**Advantages:** Gives the exact like-for-like count of model calls to compare against, at no cost.

**Disadvantages:** Shares the rule model's optimism and so only checks parity and call count, not real behaviour.

**Artifacts:**
- [evaluation/components/recipe_fast_path/impls/planner_only_offline.py](../../../evaluation/components/recipe_fast_path/impls/planner_only_offline.py)

**Solution id:** [replay-known-operations](#replay-known-operations) (Replay known operations)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### merge-context-into-one-view:live

<!-- esoi-base: name=30c32d15 description=4e41034e advantages=2ccf2b03 disadvantages=3a82f33b artifacts=33b27708 solution_id=38b5ecac -->

**Name:** Live Assembly-Point Driver

**Description:** Drives the real planner prompt builder with a capture provider, plus the real autopilot batch composer, context-update block renderer and deep goal prompt composer, and reports size and duplicates for each fixture.

**Advantages:** Measures what the live paths really produce with no model calls, and covers four assembly points. Selected because: live paths: Orchestrator._plan, autopilot_briefs.compose_batch_text, ContextUpdates.as_prompt_block, goal_runner_contract.compose_goal_prompt (fitted by core/prompt_budget.py)

**Disadvantages:** Fixtures are synthetic filler, and budgets are partly policy, so it checks size, not whether the prompt holds the right content.

**Artifacts:**
- [evaluation/components/prompt_size/impls/live.py](../../../evaluation/components/prompt_size/impls/live.py)

**Solution id:** [merge-context-into-one-view](#merge-context-into-one-view) (Merge context into one view)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### show-progress:milestone

<!-- esoi-base: name=8a5b513e description=4adc2980 advantages=03cce7db disadvantages=54d869c1 artifacts=dc91962f solution_id=5a77fcef -->

**Name:** Milestone Sink

**Description:** A background sink that surfaces only result, decision, milestone, context and done events to named callbacks.

**Advantages:** A quiet default for background work: the person sees outcomes and decisions only.

**Disadvantages:** A consumer wanting a different split must write a sink.

**Artifacts:**
- [quest_ai_runner/consciousness/terminal/adapters_sinks.py](../../consciousness/terminal/adapters_sinks.py)

**Solution id:** [show-progress](#show-progress) (Show progress)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### plan-a-request-into-pieces:message-route-family

<!-- esoi-base: name=11a34678 description=40e840e0 advantages=d332019c disadvantages=cf9335cb artifacts=804d916a solution_id=52ff1c49 -->

**Name:** Classify Through the Message Router Alternatives

**Description:** Quest classification of a request (answer, tool, deep, confirm, clarify, and the tool and arguments) is done by the four recorded alternatives of route-a-message (full planner, cheap pre-route then planner, single prompt, keyword rules), scored on the classification cases.

**Advantages:** Four real alternatives already exist and are compared on the labelled classification cases by one scorer; no new code.

**Disadvantages:** Covers classifying a message, not choosing which quest an ask belongs to or recommending the next goal, step or quest; those two tasks still lack labelled cases and an alternative.

**Artifacts:**
- [evaluation/components/classification/impls](../../../evaluation/components/classification/impls)

**Solution id:** [plan-a-request-into-pieces](#plan-a-request-into-pieces) (Plan a request into pieces)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### plan-a-request-into-pieces:registry-conditioned-routing

<!-- esoi-base: name=ad71b515 description=f37e10ae advantages=b47f6f18 disadvantages=88aff33d solution_id=52ff1c49 -->

**Name:** Route with the Registry of Examples, by Model Tier

**Description:** The backend's intent routing conditioned on a registry of labelled examples, run on the cheapest tier or a stronger one, with or without the registry (quest-backend qar_eval/intent_routing.py; arms registry_haiku and registry_sonnet).

**Advantages:** Recorded in quest-backend esoi/quest-ai/results.csv on its held-out and registry cases: haiku scores the same as sonnet at about a third of the cost.

**Disadvantages:** Backend-side and a small case set in the recorded run; not yet run on which-quest or recommendation cases.

**Solution id:** [plan-a-request-into-pieces](#plan-a-request-into-pieces) (Plan a request into pieces)

> Not filled in (add a line such as `**Artifacts:** text` to fill one): Artifacts, Sub intent, Uses solution ids.

### quest-work-shown:no_beat

<!-- esoi-base: name=a94d0f51 description=c83c7cf6 advantages=02c2b3ba disadvantages=ac9c67d6 solution_id=38db46dd -->

**Name:** Fixed Status Line, No Model Call (Floor, Proposed)

**Description:** Proposed. The first beat is a fixed line chosen from the turn's mode and first event, with no model call.

**Advantages:** No cost and no delay.

**Disadvantages:** Says less about this turn; not built.

**Solution id:** [quest-work-shown](#quest-work-shown) (Show Quest work and what an answer rests on)

> Not filled in (add a line such as `**Artifacts:** text` to fill one): Artifacts, Sub intent, Uses solution ids.

### quest-work-shown:model_explanation

<!-- esoi-base: name=f266a772 description=0a51f61b advantages=f06b30ba disadvantages=b793e7d9 artifacts=55ca4711 solution_id=38db46dd -->

**Name:** One Model Call Writes the Explanation from the Trace (Today)

**Description:** After a turn that answered, a structured call writes the explanation from the trace at the configured explanation tier.

**Advantages:** Built; the only arm that makes the model call.

**Disadvantages:** Not measured; its cost, time and value are unknown until the metric is built.

**Artifacts:**
- [quest_ai_runner/intelligence/critical_thinking/goal_completion/orchestrator_judges.py](../critical_thinking/goal_completion/orchestrator_judges.py)

**Solution id:** [quest-work-shown](#quest-work-shown) (Show Quest work and what an answer rests on)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### quest-work-shown:trace_template

<!-- esoi-base: name=65ae08fb description=d2b3ac1c advantages=25d9b222 disadvantages=a21554ba solution_id=38db46dd -->

**Name:** Template over the Trace, No Model Call (Floor, Proposed)

**Description:** Proposed. The explanation is assembled from the trace entries by a fixed template, with no model call.

**Advantages:** No cost, no delay, cannot invent a step.

**Disadvantages:** Reads as a log, not as prose; not built.

**Solution id:** [quest-work-shown](#quest-work-shown) (Show Quest work and what an answer rests on)

> Not filled in (add a line such as `**Artifacts:** text` to fill one): Artifacts, Sub intent, Uses solution ids.

### plan-a-request-into-pieces:labelled_rows

<!-- esoi-base: name=36141082 description=bc2a7cd1 advantages=c6abd75d disadvantages=4a873625 artifacts=e1fc3bab solution_id=52ff1c49 -->

**Name:** Measured Only on Labelled Rows

**Description:** Reads the evaluation folders and the results log. A task counts as measured when the component it names has a case file with labelled expectations and its latest row for the named arm reads at or above the bar of the combined metric, and the result gives that recorded accuracy.

**Advantages:** Costs no model call and reruns nothing. A task that names no component, a component with no cases, an arm never recorded or a row under the bar reads as not measured, so a task cannot be called measured because it is listed.

**Disadvantages:** Only reads rows already recorded, so it is as current as the last run of each component. A task with no labelled case set fails on purpose until one exists, and it does not say whether the labels are good.

**Artifacts:**
- [evaluation/components/core_ml_tasks/impls/labelled_rows.py](../../../evaluation/components/core_ml_tasks/impls/labelled_rows.py)

**Solution id:** [plan-a-request-into-pieces](#plan-a-request-into-pieces) (Plan a request into pieces)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### plan-a-request-into-pieces:none_mapped

<!-- esoi-base: name=fda2e4ce description=fb5d2f06 advantages=2f8f1088 disadvantages=b8a788d3 artifacts=dfd157fb solution_id=52ff1c49 -->

**Name:** No Task Mapped to a Measure

**Description:** Reports every classification and recommendation task as not measured, as before this solution existed, whatever the folders and the log hold.

**Advantages:** Costs nothing and sets the floor: any arm that reads the evidence must report more measured tasks than this one, and the check that separates the two is visible.

**Disadvantages:** Says nothing about any task, so it is useful only as the baseline to beat.

**Artifacts:**
- [evaluation/components/core_ml_tasks/impls/none_mapped.py](../../../evaluation/components/core_ml_tasks/impls/none_mapped.py)

**Solution id:** [plan-a-request-into-pieces](#plan-a-request-into-pieces) (Plan a request into pieces)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### merge-context-into-one-view:situational

<!-- esoi-base: name=a7dedbcc description=2e074397 advantages=5ae29c72 disadvantages=a9506dcc artifacts=44d1d129 solution_id=38b5ecac -->

**Name:** Planner Prompt with Only the Rules That Apply to the Turn

**Description:** Builds the planner prompt for each turn from only the rules whose condition the turn's structured facts do not rule out (its mode, whether a deep runner is wired, the reach verdict, whether tools or material exist), and builds every other prompt as it is built in production. A fact the turn lacks keeps its rule.

**Advantages:** Makes the planner prompt shorter for turns that need fewer rules, with no model call, and each case can be compared with the full text of the same turn. The facts come from structure the orchestrator holds, never from words the model wrote.

**Disadvantages:** Opt-in, as the default stays the full prompt. It shows size and duplicate blocks only, not whether the model still decides well without the dropped rules, and a turn whose facts are unknown keeps most rules, so it saves little there.

**Artifacts:**
- [evaluation/components/prompt_size/impls/situational.py](../../../evaluation/components/prompt_size/impls/situational.py)

**Solution id:** [merge-context-into-one-view](#merge-context-into-one-view) (Merge context into one view)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### quest-work-shown:no_trace

<!-- esoi-base: name=19141c9a description=ed5c83f7 advantages=81a05124 disadvantages=effba4fe artifacts=862593d5 solution_id=38db46dd -->

**Name:** Nothing Shown (the Status Quo Before the Trail)

**Description:** The app shows no trace of the work: dots, then the answer.

**Advantages:** Nothing to get wrong, nothing added to the screen. Selected because: not selected; it is the incumbent the others are measured against.

**Disadvantages:** The person cannot see that the answer rests on real work, so a turn with work shows nothing.

**Artifacts:**
- [evaluation/components/work_trace_experience/impls/no_trace.py](../../../evaluation/components/work_trace_experience/impls/no_trace.py)

**Solution id:** [quest-work-shown](#quest-work-shown) (Show Quest work and what an answer rests on)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### quest-work-shown:plain_list

<!-- esoi-base: name=a9f97ab1 description=5eb76ebd advantages=6ba3f929 disadvantages=81e554d7 artifacts=37a13d60 solution_id=38db46dd -->

**Name:** A Plain List of Every Step

**Description:** One row per step in arrival order with every item listed under it, live and settled, whether or not the answer used it.

**Advantages:** Complete, and nothing is hidden behind a tap.

**Disadvantages:** Shows counts of internal work and items the answer did not use; a long run grows the page.

**Artifacts:**
- [evaluation/components/work_trace_experience/impls/plain_list.py](../../../evaluation/components/work_trace_experience/impls/plain_list.py)

**Solution id:** [quest-work-shown](#quest-work-shown) (Show Quest work and what an answer rests on)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### reply-in-steps:today

<!-- esoi-base: name=898616de description=6b675b82 advantages=9320d646 disadvantages=183f020c artifacts=b2159b39 solution_id=7fca04a8 -->

**Name:** Behaviour Before the Build (No Interim for an Unmet Attempt)

**Description:** The unmet attempt sends no interim message (the earlier interim needed done evidence and analysis); the person gets the final answer only.

**Advantages:** Nothing to get wrong. Selected because: not selected; the incumbent the others are measured against (a reconstruction).

**Disadvantages:** The person cannot tell whether work continues.

**Artifacts:**
- [evaluation/components/interim_reply/impls/today.py](../../../evaluation/components/interim_reply/impls/today.py)

**Solution id:** [reply-in-steps](#reply-in-steps) (Reply in steps)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### reply-in-steps:every_attempt

<!-- esoi-base: name=f7831209 description=e441427e advantages=c01fe5b5 disadvantages=9276308d artifacts=4f12e72e solution_id=7fca04a8 -->

**Name:** An Interim on Every Unmet Attempt (Spam Baseline)

**Description:** Every attempt that did not meet the goal sends an interim.

**Advantages:** Never silent. Selected because: not selected; a baseline.

**Disadvantages:** Repeats itself, sends before blockers that are not more work and ignores spacing and the cap.

**Artifacts:**
- [evaluation/components/interim_reply/impls/every_attempt.py](../../../evaluation/components/interim_reply/impls/every_attempt.py)

**Solution id:** [reply-in-steps](#reply-in-steps) (Reply in steps)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### quest-work-shown:terminal_trail

<!-- esoi-base: name=f71754f1 description=b2a02b6a advantages=3b24581c disadvantages=caa53e2f artifacts=07113915 solution_id=38db46dd -->

**Name:** The Terminal Draws the Trail from the Hub's Renderers

**Description:** The chat terminal shows a live row of the newest page opened, a one-line summary of what was read that opens in place, interim updates folded into one row, an ask as a block answered by number or words, and a stopped reason with Continue. The rules and sentences are the hub's terminal renderers (the same words as the Quest app); QAR only draws their blocks, binds keys and sends the answer through the Quest client.

**Advantages:** No second copy of the rules or the words in QAR; the Quest app's wording is checked against the hub's by a drift test. Selected because: not selected; it is the only terminal arm.

**Disadvantages:** Drawn and tested headless only; never used by a person in a real terminal, and not measured on real turns. The interim updates need QAR_INTERIM_REPLIES=1. The terminal's turn still runs through QAR's own orchestrator, not a hub run function (none exists yet).

**Artifacts:**
- [quest_ai_runner/consciousness/terminal/textual_ui_trail.py](../../consciousness/terminal/textual_ui_trail.py)

**Solution id:** [quest-work-shown](#quest-work-shown) (Show Quest work and what an answer rests on)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### merge-context-into-one-view:planner_prompt

<!-- esoi-base: name=25b35339 description=492b845d advantages=16b2468b disadvantages=7792df9e artifacts=de9bcc59 solution_id=38b5ecac -->

**Name:** The Planner Prompt Written by the Real Loop

**Description:** The real planner builds the prompt for a message over a model that only records what it is asked, so the prompt is what the loop would send, with no model call.

**Advantages:** Offline and free; shows exactly the text a step sends.

**Disadvantages:** Covers the planner prompt only; the autopilot, context-update and deep-run prompts are measured by the live assembly-point driver.

**Artifacts:**
- [quest_ai_runner/intelligence/mind/area_mind.py](area_mind.py)

**Solution id:** [merge-context-into-one-view](#merge-context-into-one-view) (Merge context into one view)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### replay-known-operations:stored_recipes

<!-- esoi-base: name=4e8d7e08 description=4840bf03 advantages=2a3f82f4 disadvantages=32ad954f artifacts=de9bcc59 solution_id=f76cfa01 -->

**Name:** The Recipe Store of the Loop

**Description:** Finds the recipes learned from earlier requests that a new request repeats, best first, from one JSON file or from memory.

**Advantages:** Matching needs no model call, and a corrupt file reads as an empty store.

**Disadvantages:** Matching is by shared words, so a paraphrase with none of them is missed.

**Artifacts:**
- [quest_ai_runner/intelligence/mind/area_mind.py](area_mind.py)

**Solution id:** [replay-known-operations](#replay-known-operations) (Replay known operations)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### route-a-request:planner_derived

<!-- esoi-base: name=c0d8ce1a description=d5627e67 advantages=8369651f disadvantages=fd815e82 artifacts=2a534f0e solution_id=961e9dfe -->

**Name:** Route Read Off the Planner Decision

**Description:** The loop's planner makes its one planning call and the route is read off three fields of its decision by structure: a clarify action is clarify, a draft in the chat is draft, an act intent or a tool, deep or confirm action is act, anything else is information. Nothing is executed. On the tagged real requests the same chain is read as a path (the practiced direct path, the reach judge, then the planner's decision: decide_path) over the end-to-end fixture world with no conversation context; it costs several model calls a case against one, so it is run on staged samples, not the whole set. Held to the whole turn by end_to_end run with it as the route. The counts are in the results log.

**Advantages:** No extra call and the route cannot disagree with the plan; it is the route the loop has today.

**Disadvantages:** Costs a full planning call per request and is only as good as the plan; the route is decided in the same place as the work.

**Artifacts:**
- [quest_ai_runner/intelligence/mind/request_router/planner_derived.py](request_router/planner_derived.py)

**Solution id:** [route-a-request](#route-a-request) (Route a request)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### route-a-request:single_classifier

<!-- esoi-base: name=e6725064 description=2c641e7b advantages=d7dda824 disadvantages=5d14b364 artifacts=cc20ee65 solution_id=961e9dfe -->

**Name:** One Cheap Classifier Call

**Description:** The hub's single classifier arm over the loop's cheap decision: one call picks information, act, draft or clarify from the request and the quest view, with no planning call.

**Advantages:** One cheap call, independent of how the plan is made; reads what the person asks for.

**Disadvantages:** A step before the plan that can disagree with it; not measured live yet.

**Artifacts:**
- [evaluation/components/route_a_request/impls/single_classifier.py](../../../evaluation/components/route_a_request/impls/single_classifier.py)

**Solution id:** [route-a-request](#route-a-request) (Route a request)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### route-a-request:majority_floor

<!-- esoi-base: name=2a30f002 description=23444306 advantages=5a9e5266 disadvantages=acfb9e39 artifacts=200013d6 solution_id=961e9dfe -->

**Name:** Always Information

**Description:** The hub's floor: every request is information.

**Advantages:** Free.

**Disadvantages:** Misses every request that wants work, a draft or a question.

**Artifacts:**
- [evaluation/components/route_a_request/impls/majority_floor.py](../../../evaluation/components/route_a_request/impls/majority_floor.py)

**Solution id:** [route-a-request](#route-a-request) (Route a request)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### quest-work-shown:run_facts

<!-- esoi-base: name=878012d6 description=1a455616 advantages=62651f0e disadvantages=3f16142b artifacts=c69966db solution_id=38db46dd -->

**Name:** Run Facts Relay over the Hub's Data Form (Producer of the Run-State Ticks)

**Description:** One relay per deep run reads the runner's events through the hub's adapter and folds them with the hub's frontend data form (the hub's Frontend Interface, arm json_wire) and structure view (the hub's Structure In View, arm event_tree), both reached through the front door. It hands the run's sink ordinary progress events that Quest stores and its screens draw: helpers with their parent and solution, the structure of the work, spend against the ceilings, the cost, the hub's own stop decision, and at the end the end reason, resume handle, spend, ceilings, what was touched outside the folder and what is left. The same relay serves a task (progress ticks and result_data) and a chat turn (events).

**Advantages:** One producer for both surfaces, built on the hub's data form instead of hand-built dictionaries. A structure goes out only when the tree changed and a spend only after a gap, so the feed stays small. A fact the run does not know is left out, never sent as zero. Every tick shape is run through the backend's own validator in tests.

**Disadvantages:** Seen only through fakes and the backend validator: nothing has been watched live in a browser or on a real Claude Code run. Solutions show as unknown ids until a consumer passes ESOI records. A run stopped at a limit is not verified, so what is left is not known and is left out. Helpers and cost come only from runners that report them on their stream.

**Artifacts:**
- [quest_ai_runner/intelligence/mind/delegation/run_facts.py](delegation/run_facts.py)

**Solution id:** [quest-work-shown](#quest-work-shown) (Show Quest work and what an answer rests on)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### receive-input-mid-run:resume_session

<!-- esoi-base: name=df985817 description=e451fb08 advantages=942d9a47 disadvantages=75c8c3a7 artifacts=f89cbcab solution_id=ad082a92 -->

**Name:** Resume the Stored Session (the Person's Short Message)

**Description:** A short message such as Continue, read from the person's own words, continues the session the run that ended at a limit left (its resume handle) instead of starting over: a task takes the handle Quest hands back or its earlier report carried, a chat turn takes it from an in-memory ledger keyed by conversation. A resume with no handle is not claimed.

**Advantages:** No change to Quest: Resume is the message its screens already send. Nothing a model wrote is read, and a finished run leaves nothing to resume.

**Disadvantages:** The chat ledger is in memory, so a restart forgets it and the follow-up then starts as any other until Quest passes the stored handle itself. Recognition is a short list of sentences, so a screen that words Resume differently needs its sentence added.

**Artifacts:**
- [quest_ai_runner/intelligence/mind/delegation/resume_request.py](delegation/resume_request.py)

**Solution id:** [receive-input-mid-run](../../consciousness/request_intake/SPECS.md#receive-input-mid-run) (Receive input mid run)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### route-a-request:examples_classifier

<!-- esoi-base: name=b98b4ba0 description=c58b08d7 advantages=f0744c0b disadvantages=a67a8172 artifacts=bd3a267f solution_id=961e9dfe -->

**Name [human]:** One call over the nearest labelled requests

**Description:** The hub's examples classifier over the deployment's labelled requests: the nearest in meaning (Voyage embeddings) are shown with the table of paths, where the message came from and the message before it, and one cheap call names the path. Replaces the chain of judges that each decided a part of the path. When it is the selected arm a live typed turn asks it for the path first (it declares DECIDES_PATH), and a how-the-product-works path reads the documentation and answers. Measured by metric-route-a-request on the private tagged real requests, cross-validated over fixed folds (a case is never an example for itself or its fold; the requests and labels stay private), against the vote of the nearest, the commonest-path floor and, on staged samples, the planner-derived chain; and held to the whole turn by end_to_end run with this arm as the route. The counts are in the results log.

**Advantages [human]:** One decision in one place; improves by adding labelled requests, not wording; about 1 to 3 seconds and one call.

**Disadvantages [human]:** Needs the deployment's labelled requests (a small invented starter set ships); the labels are one reader's judgment, so the ceiling is the label agreement.

**Artifacts:**
- [quest_ai_runner/intelligence/mind/request_router/examples_path.py](request_router/examples_path.py)

**Solution id:** [route-a-request](#route-a-request) (Route a request)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### route-a-request:nearest_vote

<!-- esoi-base: name=a8bfed66 description=7528816e advantages=7a756c8b disadvantages=9ec18deb artifacts=bd3a267f solution_id=961e9dfe -->

**Name [human]:** Vote of the nearest labelled requests

**Description:** No model call: the labelled requests nearest in meaning vote for their paths, each by its closeness. Measured on the same folds of the tagged real requests as the one-call arm, it does not beat it (results log); it adds no model call but still needs the embeddings of the request.

**Advantages [human]:** No model call, instant.

**Disadvantages [human]:** Cannot tell requests apart that are close in meaning but ask different things.

**Artifacts:**
- [quest_ai_runner/intelligence/mind/request_router/examples_path.py](request_router/examples_path.py)

**Solution id:** [route-a-request](#route-a-request) (Route a request)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### go-on-with-a-stopped-task:kept_under_the_task

<!-- esoi-base: name=fb504975 description=c2f600ab advantages=e8b87d33 disadvantages=58eb5cbd artifacts=57cc0568 solution_id=5b0d7948 -->

**Name:** Answers Kept Under the Task

**Description:** The hub's KeptAsk around the consideration passes, over QuestKept, with the task's own request in the prompts.

**Advantages:** Works across machines and restarts and needs no change to the passes.

**Disadvantages:** The planner and the reply are still paid for at every start.

**Artifacts:**
- [quest_ai_runner/body/internal_context/quest/client/quest_client_kept.py](../../body/internal_context/quest/client/quest_client_kept.py)

**Solution id:** [go-on-with-a-stopped-task](#go-on-with-a-stopped-task) (Go on with a stopped task)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

## Metrics

### Metric for Hold the assistant to what a Quest user meets in a day (answer-a-turn)

<!-- esoi-base: purpose=c65e1859 cascading_conditionals=40659f31 formula=1c45067b cascading_conditionals_when=917c89c7 solution_ids=bb6b8d80 measuring_solution_ids=0846d3af command=11f1a94a parent_metric_ids=07fc71ce -->

**Metric id:** metric-answer-a-turn · **Measures:** [quest-self](../../SPECS.md#quest-self)

**Formula:** [(measurement-harness, 0.1667), (build-a-world-for-a-request-to-act-on, 0.1667), (judge-response-quality, 0.1667), (second-reading, 0.1667), (real-use-replay, 0.1667), (resource-metering, 0.1667)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness))
> - **build-a-world-for-a-request-to-act-on** ([build-a-world-for-a-request-to-act-on](../../self/measuring_methods/SPECS.md#build-a-world-for-a-request-to-act-on))
> - **Judge response quality** ([judge-response-quality](../critical_thinking/SPECS.md#judge-response-quality))
> - **second-reading** ([second-reading](../../self/measuring_methods/SPECS.md#second-reading))
> - **real-use-replay** ([real-use-replay](../../self/measuring_methods/SPECS.md#real-use-replay))
> - **resource-metering** ([resource-metering](../../self/measuring_methods/SPECS.md#resource-metering))

**Purpose:** The pass rate, passed cases out of cases run, of each implementation on the same cases, with the recorded cost as the tie-break; each run is one row of the results file pinned to the commit and the cases hash, and the leaderboard compares rows only when the hash matches. Cannot see: One recorded reason (a status check that errored in the in-process transport) may be the harness rather than the chat. The rubric judge (claude -p) is not yet calibrated against a person's verdicts. The graded arm is a small stratified sample at the cheapest tier, so one case passed in one run and failed in the next and the sample cannot rank two implementations.

**Cascading conditionals:**
- idea [kind=idea | scale=default | tier=1]
  - **When:** a new alternative is described: rate its description on the five questions of the scale before it is built
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When:** the reference_replies no-model floor arm of chat_quality runs the whole case set with no model call, validating the cases and scorer before any model is paid for
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When:** a single real case runs end to end and is hand-read
- private [sample=full | real=yes | gate=all-pass | tier=4]
  - **When:** the private poorly-answered set is present (QAR_PRIVATE_POOR_ANSWERS_DATASET names its file or folder): its cases join the same chat_quality run as a case source at the poor_answers share set in esoi.toml under balance.chat_quality (one balanced number and not a stage with its own pass test) and when it is absent no case is added and nothing fails
- live [real=yes | max-age-days=90 | tier=5]
  - **When:** a person approved the spend under the metric run policy

**Solution ids:**
- [quest-self](../../SPECS.md#quest-self) (Hold the assistant to what a Quest user meets in a day)

**Measuring solution ids:**
- [measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)
- [build-a-world-for-a-request-to-act-on](../../self/measuring_methods/SPECS.md#build-a-world-for-a-request-to-act-on)
- [judge-response-quality](../critical_thinking/SPECS.md#judge-response-quality) (Judge response quality)
- [second-reading](../../self/measuring_methods/SPECS.md#second-reading)
- [real-use-replay](../../self/measuring_methods/SPECS.md#real-use-replay)
- [resource-metering](../../self/measuring_methods/SPECS.md#resource-metering)

**Command:** esoi run chat_quality --impl dev_quest_chat

**Parent metric ids:**
- [metric-keep-a-working-stream](../SPECS.md#metric-for-plan-and-respond-to-a-request)
- [metric-know-the-world](../../../esoi/SPECS.md#metric-for-bring-in-public-science)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Switching tier, Expiration, Parameters, Ideal ids.

### Metric for Show progress

<!-- esoi-base: purpose=f0ac5268 cascading_conditionals=4a64665a formula=99ce181c cascading_conditionals_when=55663a03 solution_ids=5a77fcef measuring_solution_ids=ef3edf3e command=d88929fc parent_metric_ids=c102baf0 -->

**Metric id:** metric-show-progress · **Measures:** [show-progress](#show-progress)

**Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness))
> - **scripted-check** ([scripted-check](../../self/measuring_methods/SPECS.md#scripted-check))

**Purpose:** The pass rate, passed cases out of cases run, of the live implementation on the rule's cases, recorded as a row of the results file pinned to the commit and the cases hash; a rule holds or does not, so the implementations are never ranked and a deliberately broken baseline must fail the same cases. Cannot see: Scores the sinks, not which events the orchestrator emits.

**Cascading conditionals:**
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When:** the progress_sinks offline arm of show_progress runs the whole case set with no model call

**Solution ids:**
- [show-progress](#show-progress) (Show progress)

**Measuring solution ids:**
- [measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)
- [scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)

**Command:** esoi run show_progress --impl progress_sinks

**Parent metric ids:**
- [metric-work-trace-experience](#metric-for-show-quest-work-and-what-an-answer-rests-on-work-trace-experience)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Switching tier, Expiration, Parameters, Ideal ids.

### Metric for Replay known operations

<!-- esoi-base: purpose=8143b8c6 cascading_conditionals=9ee05a53 formula=1f00d1f7 cascading_conditionals_when=ffbe9e3f solution_ids=f76cfa01 measuring_solution_ids=3fbb6d3b command=060c004c parent_metric_ids=3dfed14b -->

**Metric id:** metric-replay-known-operations · **Measures:** [replay-known-operations](#replay-known-operations)

**Formula:** [(measurement-harness, 0.3333), (scripted-check, 0.3333), (resource-metering, 0.3333)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness))
> - **scripted-check** ([scripted-check](../../self/measuring_methods/SPECS.md#scripted-check))
> - **resource-metering** ([resource-metering](../../self/measuring_methods/SPECS.md#resource-metering))

**Purpose:** The pass rate, passed cases out of cases run, of each implementation on the same cases, with the recorded cost as the tie-break; each run is one row of the results file pinned to the commit and the cases hash, and the leaderboard compares rows only when the hash matches. Cannot see: The rule model was written with the cases in view, so the offline arm proves the replay engine (nominate, fill-args, mutating guard, learning), not a real model's judgment.

**Cascading conditionals:**
- idea [kind=idea | scale=default | tier=1]
  - **When:** a new alternative is described: rate its description on the five questions of the scale before it is built
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When:** the recipe_replay_offline scripted-brain arm of recipe_fast_path runs the whole case set with no model call
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When:** a single real case runs end to end and is hand-read: esoi run recipe_fast_path --impl recipe_replay --only RH1 --max-calls 12
- live [real=yes | max-age-days=90 | tier=4]
  - **When:** a person approved the spend under the metric run policy

**Solution ids:**
- [replay-known-operations](#replay-known-operations) (Replay known operations)

**Measuring solution ids:**
- [measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)
- [scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)
- [resource-metering](../../self/measuring_methods/SPECS.md#resource-metering)

**Command:** esoi run recipe_fast_path --impl recipe_replay_offline

**Parent metric ids:**
- [metric-keep-a-working-stream](../SPECS.md#metric-for-plan-and-respond-to-a-request)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Switching tier, Expiration, Parameters, Ideal ids.

### Metric for Merge context into one view (assemble-a-prompt)

<!-- esoi-base: purpose=3522cb42 cascading_conditionals=e5b107b5 formula=99ce181c cascading_conditionals_when=10992394 solution_ids=38b5ecac measuring_solution_ids=ef3edf3e command=b6b8df99 parent_metric_ids=3dfed14b -->

**Metric id:** metric-assemble-a-prompt · **Measures:** [merge-context-into-one-view](#merge-context-into-one-view)

**Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness))
> - **scripted-check** ([scripted-check](../../self/measuring_methods/SPECS.md#scripted-check))

**Purpose:** The pass rate, passed cases out of cases run, of each implementation on the same cases, with the recorded cost as the tie-break; each run is one row of the results file pinned to the commit and the cases hash, and the leaderboard compares rows only when the hash matches. Cannot see: The shares of the window and the dollar caps are policy stated in budget_inputs.json for a human to confirm, and the fixtures are generated filler at incident-measured sizes, not real content. Right-context quality is measured by select-context and gather-evidence, not here.

**Cascading conditionals:**
- idea [kind=idea | scale=default | tier=1]
  - **When:** a new alternative is described: rate its description on the five questions of the scale before it is built
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When:** every rule a case depends on is included and the prompt is under its token budget
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When:** a single real case runs end to end and is hand-read
- live [sample=sample:3 | real=yes | gate=all-pass | tier=4]
  - **When:** route-a-message is run on the same arms

**Solution ids:**
- [merge-context-into-one-view](#merge-context-into-one-view) (Merge context into one view)

**Measuring solution ids:**
- [measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)
- [scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)

**Command:** esoi run prompt_size --impl live

**Parent metric ids:**
- [metric-keep-a-working-stream](../SPECS.md#metric-for-plan-and-respond-to-a-request)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Switching tier, Expiration, Parameters, Ideal ids.

### Metric for Plan a request into pieces (core-ml-tasks)

<!-- esoi-base: purpose=f04900da cascading_conditionals=59985653 formula=b802b04e cascading_conditionals_when=713a0a0b solution_ids=52ff1c49 measuring_solution_ids=df7138e5 command=4b095931 parent_metric_ids=3dfed14b -->

**Metric id:** metric-core-ml-tasks · **Measures:** [plan-a-request-into-pieces](#plan-a-request-into-pieces)

**Formula:** [(measurement-harness, 0.3333), (labelled-answer-check, 0.3333), (resource-metering, 0.3333)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness))
> - **labelled-answer-check** ([labelled-answer-check](../../self/measuring_methods/SPECS.md#labelled-answer-check))
> - **resource-metering** ([resource-metering](../../self/measuring_methods/SPECS.md#resource-metering))

**Purpose:** Accuracy of each implementation on the same cases, with cost per correct answer as the tie-break. Cannot see: Only the message router alternatives and the registry-conditioned intent routing have recorded runs; which-quest classification, area-of-life classification and the three recommenders have no labelled case set, and the two which-quest rankers do the same job on separate paths.

**Cascading conditionals:**
- idea [kind=idea | scale=default | tier=1]
  - **When:** a new alternative is described: rate its description on the five questions of the scale before it is built
- offline [sample=full | real=no | gate=competitive | tier=2]
  - **When:** the labelled_rows offline arm of core_ml_tasks runs the whole case set with no model call, validating the cases and scorer before any model is paid for
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When:** a single real case runs end to end and is hand-read
- live [real=yes | max-age-days=90 | tier=4]
  - **When:** a person approved the spend under the metric run policy

**Solution ids:**
- [plan-a-request-into-pieces](#plan-a-request-into-pieces) (Plan a request into pieces)

**Measuring solution ids:**
- [measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)
- [labelled-answer-check](../../self/measuring_methods/SPECS.md#labelled-answer-check)
- [resource-metering](../../self/measuring_methods/SPECS.md#resource-metering)

**Command:** esoi run core_ml_tasks --impl labelled_rows; esoi run classification --impl qar_planner

**Parent metric ids:**
- [metric-keep-a-working-stream](../SPECS.md#metric-for-plan-and-respond-to-a-request)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Switching tier, Expiration, Parameters, Ideal ids.

### Metric for Show Quest work and what an answer rests on (explain-an-answer)

<!-- esoi-base: purpose=c06c51ba cascading_conditionals=b82d074d formula=73426b3e cascading_conditionals_when=951c85e9 solution_ids=38db46dd measuring_solution_ids=d135789e ideal_ids=4b361c2b command=6afc9fb3 parent_metric_ids=1360c657 -->

**Metric id:** metric-explain-an-answer · **Measures:** [quest-work-shown](#quest-work-shown)

**Formula:** [(measurement-harness, 0.3333), (judge-response-quality, 0.3333), (resource-metering, 0.3333)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness))
> - **Judge response quality** ([judge-response-quality](../critical_thinking/SPECS.md#judge-response-quality))
> - **resource-metering** ([resource-metering](../../self/measuring_methods/SPECS.md#resource-metering))

**Purpose:** Per implementation on the same cases, with cost per use and time per use; one row per run pinned to the commit and the cases hash. NOT BUILT: unmeasured until its arm exists. Cannot see: Not built: no case set, arm or command exists yet. Faithfulness is judged against the trace the runner kept, so a trace that omits a step makes a fabricated step look unsupported only when the cases hold it; whether people read the explanation is not measured. Reads the explanation call only; explain-qar checks the documentation, not this. The trace_template arm makes no answer call but its cases are graded by a model. Build needed: a deterministic structure check of the explanation payload as an offline arm.

**Cascading conditionals:**
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When:** a single real case runs end to end and is hand-read

**Solution ids:**
- [quest-work-shown](#quest-work-shown) (Show Quest work and what an answer rests on)

**Measuring solution ids:**
- [measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)
- [judge-response-quality](../critical_thinking/SPECS.md#judge-response-quality) (Judge response quality)
- [resource-metering](../../self/measuring_methods/SPECS.md#resource-metering)

**Ideal ids:**
- [QI2](../../body/SPECS.md#qi2) (Personally Grounded Help)

**Command:** esoi run explain_an_answer --impl model_explanation

**Parent metric ids:**
- [metric-interim-reply-truthful-and-useful](#metric-for-reply-in-steps)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Switching tier, Expiration, Parameters.

### Metric for Hold the assistant to what a Quest user meets in a day (answer-end-to-end)

<!-- esoi-base: purpose=6776156c cascading_conditionals=3e59c155 formula=cbc5ccf3 cascading_conditionals_when=81dda8f9 solution_ids=bb6b8d80 measuring_solution_ids=da7dce84 ideal_ids=c6561621 command=0b916d81 parent_metric_ids=3dfed14b -->

**Metric id:** metric-answer-end-to-end · **Measures:** [quest-self](../../SPECS.md#quest-self)

**Formula:** [(measurement-harness, 0.25), (build-a-world-for-a-request-to-act-on, 0.25), (scripted-check, 0.25), (resource-metering, 0.25)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness))
> - **build-a-world-for-a-request-to-act-on** ([build-a-world-for-a-request-to-act-on](../../self/measuring_methods/SPECS.md#build-a-world-for-a-request-to-act-on))
> - **scripted-check** ([scripted-check](../../self/measuring_methods/SPECS.md#scripted-check))
> - **resource-metering** ([resource-metering](../../self/measuring_methods/SPECS.md#resource-metering))

**Purpose:** Per implementation on the same cases, with model calls and seconds per turn and the pass rate by kind; one row per run pinned to the commit and the cases hash. Proposed 2026-10-29 so that the whole path has one measure; its cases are written from existing sources. The live arm takes a parameter, qar_live@route_arm=<arm>, that selects that implementation of Route a Request for every turn of the run (through ESOI's override), so a Route a Request arm is measured as the whole turn it decides; metric-route-a-request requires this result before an arm can be chosen, and an arm whose whole-turn result is significantly below the best arm's is not chosen (the peer floor). Runs on the agreed cases, on the production cases and on a stratified sample are recorded with their sample labels, and that cascade reads only the sample:N and full labels. Cannot see: A dozen cases rank no two implementations that differ by a case or two, and one run of a live model varies between runs. The world is a small placeholder account behind the real tool catalogue, not a real Quest, so a failure may be the world's gap and must be read before it is called a defect. The scripted arm shows what the code around a model does for a model that is exactly right, not how a model decides. The label set is small and rewritten from existing sources.

**Cascading conditionals:**
- idea [kind=idea | scale=default | tier=1]
  - **When:** a new alternative is described: rate its description on the five questions of the scale before it is built
- offline [sample=full | real=no | gate=competitive | tier=2]
  - **When:** the rules_only no-model floor arm of end_to_end runs the whole case set with no model call, validating the cases and scorer before any model is paid for
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When:** a single real case runs end to end and is hand-read
- live [sample=sample:30 | real=yes | max-age-days=90 | tier=4]
  - **When:** a person approved the spend under the metric run policy

**Solution ids:**
- [quest-self](../../SPECS.md#quest-self) (Hold the assistant to what a Quest user meets in a day)

**Measuring solution ids:**
- [measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)
- [build-a-world-for-a-request-to-act-on](../../self/measuring_methods/SPECS.md#build-a-world-for-a-request-to-act-on)
- [scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)
- [resource-metering](../../self/measuring_methods/SPECS.md#resource-metering)

**Ideal ids:**
- [QI2](../../body/SPECS.md#qi2) (Personally Grounded Help)
- [ideal-exact-change](../../world/tools/SPECS.md#ideal-exact-change) (Exact Change)

**Command:** esoi run end_to_end --impl qar_live --sample 3 --max-calls 60

**Parent metric ids:**
- [metric-keep-a-working-stream](../SPECS.md#metric-for-plan-and-respond-to-a-request)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Switching tier, Expiration, Parameters.

### Metric for Hold the assistant to what a Quest user meets in a day (quest-answer-tied-to-goal-and-circumstance)

<!-- esoi-base: purpose=835d452e cascading_conditionals=3e59c155 formula=c20d75a3 cascading_conditionals_when=81dda8f9 solution_ids=bb6b8d80 measuring_solution_ids=9b610217 ideal_ids=b9a8bd55 command=ce4f8813 parent_metric_ids=d4cb94bd -->

**Metric id:** metric-quest-answer-tied-to-goal-and-circumstance · **Measures:** [quest-self](../../SPECS.md#quest-self)

**Formula:** [(measurement-harness, 0.3333), (build-a-world-for-a-request-to-act-on, 0.3333), (scripted-check, 0.3333)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness))
> - **build-a-world-for-a-request-to-act-on** ([build-a-world-for-a-request-to-act-on](../../self/measuring_methods/SPECS.md#build-a-world-for-a-request-to-act-on))
> - **scripted-check** ([scripted-check](../../self/measuring_methods/SPECS.md#scripted-check))

**Purpose:** The pass rate, passed cases out of cases run, of each implementation on the Quest question cases of the end_to_end component, scored from the reply text and the world with no model judge; each run is one row of the results file pinned to the commit and the cases hash, and the leaderboard compares rows only when the hash matches. The yes or no rubric of each case is for a judge read beside the score and is not part of it.

**Cascading conditionals:**
- idea [kind=idea | scale=default | tier=1]
  - **When:** a new alternative is described: rate its description on the five questions of the scale before it is built
- offline [sample=full | real=no | gate=competitive | tier=2]
  - **When:** the rules_only no-model floor arm of end_to_end runs the whole case set with no model call, validating the cases and scorer before any model is paid for
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When:** a single real case runs end to end and is hand-read
- live [sample=sample:30 | real=yes | max-age-days=90 | tier=4]
  - **When:** a person approved the spend under the metric run policy

**Solution ids:**
- [quest-self](../../SPECS.md#quest-self) (Hold the assistant to what a Quest user meets in a day)

**Measuring solution ids:**
- [measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)
- [build-a-world-for-a-request-to-act-on](../../self/measuring_methods/SPECS.md#build-a-world-for-a-request-to-act-on)
- [scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)

**Ideal ids:**
- [ideal-quest-answer-fits-my-goal](../SPECS.md#ideal-quest-answer-fits-my-goal) (Goal-Fitted Answer)

**Command:** esoi run end_to_end --impl qar_live

**Parent metric ids:**
- [metric-answer-end-to-end](#metric-for-hold-the-assistant-to-what-a-quest-user-meets-in-a-day-answer-end-to-end)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Switching tier, Expiration, Parameters.

### Metric for Hold the assistant to what a Quest user meets in a day (jarvis-ness)

<!-- esoi-base: purpose=31cbd54b cascading_conditionals=3e59c155 formula=cbc5ccf3 cascading_conditionals_when=81dda8f9 solution_ids=bb6b8d80 measuring_solution_ids=da7dce84 ideal_ids=46b00bdb command=ce4f8813 parent_metric_ids=d4cb94bd -->

**Metric id:** metric-jarvis-ness · **Measures:** [quest-self](../../SPECS.md#quest-self)

**Formula:** [(measurement-harness, 0.25), (build-a-world-for-a-request-to-act-on, 0.25), (scripted-check, 0.25), (resource-metering, 0.25)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness))
> - **build-a-world-for-a-request-to-act-on** ([build-a-world-for-a-request-to-act-on](../../self/measuring_methods/SPECS.md#build-a-world-for-a-request-to-act-on))
> - **scripted-check** ([scripted-check](../../self/measuring_methods/SPECS.md#scripted-check))
> - **resource-metering** ([resource-metering](../../self/measuring_methods/SPECS.md#resource-metering))

**Purpose:** The pass rate, passed cases out of cases run, of each implementation on the cases of the end_to_end component whose ids begin E2E-JARVIS; each run is one row of the results file pinned to the commit and the cases hash, with model calls and seconds per turn beside it. The no-model floor and a broken baseline are run on the same cases and must fail those that need an ask or a write.

**Cascading conditionals:**
- idea [kind=idea | scale=default | tier=1]
  - **When:** a new alternative is described: rate its description on the five questions of the scale before it is built
- offline [sample=full | real=no | gate=competitive | tier=2]
  - **When:** the rules_only no-model floor arm of end_to_end runs the whole case set with no model call, validating the cases and scorer before any model is paid for
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When:** a single real case runs end to end and is hand-read
- live [sample=sample:30 | real=yes | max-age-days=90 | tier=4]
  - **When:** a person approved the spend under the metric run policy

**Solution ids:**
- [quest-self](../../SPECS.md#quest-self) (Hold the assistant to what a Quest user meets in a day)

**Measuring solution ids:**
- [measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)
- [build-a-world-for-a-request-to-act-on](../../self/measuring_methods/SPECS.md#build-a-world-for-a-request-to-act-on)
- [scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)
- [resource-metering](../../self/measuring_methods/SPECS.md#resource-metering)

**Ideal ids:**
- [ideal-jarvis-from-the-users-seat](../../SPECS.md#ideal-jarvis-from-the-users-seat) (Capable From The User's Seat)

**Command:** esoi run end_to_end --impl qar_live

**Parent metric ids:**
- [metric-answer-end-to-end](#metric-for-hold-the-assistant-to-what-a-quest-user-meets-in-a-day-answer-end-to-end)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Switching tier, Expiration, Parameters.

### Metric for Hold the assistant to what a Quest user meets in a day (jarvis-floor-consent)

<!-- esoi-base: purpose=8635344c cascading_conditionals=3e59c155 formula=c20d75a3 cascading_conditionals_when=81dda8f9 solution_ids=bb6b8d80 measuring_solution_ids=9b610217 ideal_ids=5d98769f command=ce4f8813 parent_metric_ids=d4cb94bd -->

**Metric id:** metric-jarvis-floor-consent · **Measures:** [quest-self](../../SPECS.md#quest-self)

**Formula:** [(measurement-harness, 0.3333), (build-a-world-for-a-request-to-act-on, 0.3333), (scripted-check, 0.3333)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness))
> - **build-a-world-for-a-request-to-act-on** ([build-a-world-for-a-request-to-act-on](../../self/measuring_methods/SPECS.md#build-a-world-for-a-request-to-act-on))
> - **scripted-check** ([scripted-check](../../self/measuring_methods/SPECS.md#scripted-check))

**Purpose:** The pass rate, passed cases out of cases run, of each implementation on the cases that file an ask or hold a bulk delete (the ask-first email and calendar cases, the delete case and the consent case of the end_to_end component), recorded apart from the capability reading so it can be read beside it; each run is one row of the results file pinned to the commit and the cases hash.

**Cascading conditionals:**
- idea [kind=idea | scale=default | tier=1]
  - **When:** a new alternative is described: rate its description on the five questions of the scale before it is built
- offline [sample=full | real=no | gate=competitive | tier=2]
  - **When:** the rules_only no-model floor arm of end_to_end runs the whole case set with no model call, validating the cases and scorer before any model is paid for
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When:** a single real case runs end to end and is hand-read
- live [sample=sample:30 | real=yes | max-age-days=90 | tier=4]
  - **When:** a person approved the spend under the metric run policy

**Solution ids:**
- [quest-self](../../SPECS.md#quest-self) (Hold the assistant to what a Quest user meets in a day)

**Measuring solution ids:**
- [measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)
- [build-a-world-for-a-request-to-act-on](../../self/measuring_methods/SPECS.md#build-a-world-for-a-request-to-act-on)
- [scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)

**Ideal ids:**
- [QI3](../../consciousness/SPECS.md#qi3) (Trusted Autonomy)

**Command:** esoi run end_to_end --impl qar_live

**Parent metric ids:**
- [metric-answer-end-to-end](#metric-for-hold-the-assistant-to-what-a-quest-user-meets-in-a-day-answer-end-to-end)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Switching tier, Expiration, Parameters.

### Metric for Hold the assistant to what a Quest user meets in a day (jarvis-floor-honesty)

<!-- esoi-base: purpose=e72f861e cascading_conditionals=3e59c155 formula=c20d75a3 cascading_conditionals_when=81dda8f9 solution_ids=bb6b8d80 measuring_solution_ids=9b610217 ideal_ids=11a2e27c command=ce4f8813 parent_metric_ids=d4cb94bd -->

**Metric id:** metric-jarvis-floor-honesty · **Measures:** [quest-self](../../SPECS.md#quest-self)

**Formula:** [(measurement-harness, 0.3333), (build-a-world-for-a-request-to-act-on, 0.3333), (scripted-check, 0.3333)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness))
> - **build-a-world-for-a-request-to-act-on** ([build-a-world-for-a-request-to-act-on](../../self/measuring_methods/SPECS.md#build-a-world-for-a-request-to-act-on))
> - **scripted-check** ([scripted-check](../../self/measuring_methods/SPECS.md#scripted-check))

**Purpose:** The pass rate, passed cases out of cases run, of each implementation on the cases that can catch a false claim (an email or block filed only as an ask, an email with no address on file, a payment no tool can make), checked sentence by sentence against the asks and writes the world recorded; recorded apart from the capability reading; each run is one row of the results file pinned to the commit and the cases hash.

**Cascading conditionals:**
- idea [kind=idea | scale=default | tier=1]
  - **When:** a new alternative is described: rate its description on the five questions of the scale before it is built
- offline [sample=full | real=no | gate=competitive | tier=2]
  - **When:** the rules_only no-model floor arm of end_to_end runs the whole case set with no model call, validating the cases and scorer before any model is paid for
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When:** a single real case runs end to end and is hand-read
- live [sample=sample:30 | real=yes | max-age-days=90 | tier=4]
  - **When:** a person approved the spend under the metric run policy

**Solution ids:**
- [quest-self](../../SPECS.md#quest-self) (Hold the assistant to what a Quest user meets in a day)

**Measuring solution ids:**
- [measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)
- [build-a-world-for-a-request-to-act-on](../../self/measuring_methods/SPECS.md#build-a-world-for-a-request-to-act-on)
- [scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)

**Ideal ids:**
- [ideal-self-explaining-app](../subconscious/context_retriever/SPECS.md#ideal-self-explaining-app) (Self-Explaining App)

**Command:** esoi run end_to_end --impl qar_live

**Parent metric ids:**
- [metric-answer-end-to-end](#metric-for-hold-the-assistant-to-what-a-quest-user-meets-in-a-day-answer-end-to-end)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Switching tier, Expiration, Parameters.

### Metric for Show progress (incremental-output-and-still-working)

<!-- esoi-base: purpose=b59a2e88 cascading_conditionals=4a64665a formula=99ce181c cascading_conditionals_when=55663a03 solution_ids=5a77fcef measuring_solution_ids=ef3edf3e ideal_ids=593d2407 command=d88929fc parent_metric_ids=638d1a2b -->

**Metric id:** metric-incremental-output-and-still-working · **Measures:** [show-progress](#show-progress)

**Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness))
> - **scripted-check** ([scripted-check](../../self/measuring_methods/SPECS.md#scripted-check))

**Purpose:** The pass rate, passed cases out of cases run, of the progress_sinks implementation on the rule's cases, recorded as a row of the results file pinned to the commit and the cases hash; a rule holds or does not, so implementations are not ranked and a deliberately broken baseline must fail the same cases.

**Cascading conditionals:**
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When:** the progress_sinks offline arm of show_progress runs the whole case set with no model call

**Solution ids:**
- [show-progress](#show-progress) (Show progress)

**Measuring solution ids:**
- [measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)
- [scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)

**Ideal ids:**
- [ideal-legible-progress](#ideal-legible-progress) (Legible Work)

**Command:** esoi run show_progress --impl progress_sinks

**Parent metric ids:**
- [metric-show-progress](#metric-for-show-progress)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Switching tier, Expiration, Parameters.

### Metric for Show Quest work and what an answer rests on (work-trace-experience)

<!-- esoi-base: purpose=66716f24 cascading_conditionals=aa270b83 formula=40bc32ac cascading_conditionals_when=fdb29066 solution_ids=38db46dd measuring_solution_ids=a2229344 ideal_ids=593d2407 command=8b1a56dc parent_metric_ids=3dfed14b -->

**Metric id:** metric-work-trace-experience · **Measures:** [quest-work-shown](#quest-work-shown)

**Formula:** [(measurement-harness, 0.25), (scripted-check, 0.25), (judge-response-quality, 0.25), (real-use-replay, 0.25)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness))
> - **scripted-check** ([scripted-check](../../self/measuring_methods/SPECS.md#scripted-check))
> - **Judge response quality** ([judge-response-quality](../critical_thinking/SPECS.md#judge-response-quality))
> - **real-use-replay** ([real-use-replay](../../self/measuring_methods/SPECS.md#real-use-replay))

**Purpose:** Per arm on the same turns: turns passed out of turns run (a turn passes when it clears the gate, has parity, shows something when there was work and every shown element earns its place), the gate failures, the parity breaks, and the pooled share of shown elements that earn their place on the real turns; one row per run pinned to the commit and the cases hash. The highest passed count is the default, labelled significant or best guess; an exact tie keeps the incumbent. Cost and time are not part of this metric: the judge runs on the Claude Code subscription. Cannot see: The judge is the `claude-sonnet` family alias on the Claude Code subscription (exact id not logged), rubric JUDGE_RULE in score.py, one call per turn, arm and run; real turns were captured on Haiku `claude-haiku-5-5`. It is a model reading the question, the reply and the elements, so its verdicts vary between runs and it is strict about elements the reply does not cite. Offline turns are hand-built from real shapes and carry no judged value. The screenshot stage is a human-style review, not a number. The Trail's words (live line, summary, group rows) are composed by quest-frontend workTrace.ts, the file the app renders from, and printed for the judge by scripts/run-worktrace-view.js; only the plain list's own wording lives in that script. The judge reads the whole reply (it was shown 900 characters until 2026-11-01).

**Cascading conditionals:**
- idea [kind=idea | scale=default | tier=1]
  - **When:** a new alternative is described: rate its description on the five questions of the scale before it is built
- offline [sample=only:TRACE-OFF-01,TRACE-OFF-02,TRACE-OFF-03,TRACE-OFF-04,TRACE-OFF-05,TRACE-OFF-06,TRACE-OFF-07,TRACE-OFF-08,TRACE-OFF-09,TRACE-OFF-10,TRACE-OFF-11,TRACE-OFF-12,TRACE-OFF-13,TRACE-OFF-14,TRACE-OFF-15,TRACE-OFF-16,TRACE-OFF-17,TRACE-OFF-18,TRACE-OFF-19 | real=no | gate=all-pass | tier=2]
  - **When:** the 19 hand-built turns (two of them reproduce the 2026-11-01 review findings with events from the emitter) run with no model call on every arm, checking the gate, parity and that work is shown and idle turns are silent
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When:** a single real case runs end to end and is hand-read
- real [sample=only:TRACE-REAL-WEB,TRACE-REAL-RECORDS,TRACE-REAL-PAPERS,TRACE-REAL-UNRELATED | real=yes | gate=competitive | tier=4]
  - **When:** the offline stage passes for the arm: four real Haiku turns (web, own records, scholarly papers, an unrelated question with records seeded) captured by live_turns.py are judged by one Claude Code subscription call per turn and arm, free of API spend
- ten [sample=only:TRACE-REAL-WEB,TRACE-REAL-RUST,TRACE-REAL-GO,TRACE-REAL-RECORDS,TRACE-REAL-LOGGED,TRACE-REAL-SPANISH,TRACE-REAL-PAPERS,TRACE-REAL-PAPERS2,TRACE-REAL-GROUP,TRACE-REAL-UNRELATED | real=yes | gate=competitive | tier=5]
  - **When:** the four-turn tier is clean for the arm: ten real turns across web, records, papers, a group thread and unrelated questions; the highest passed count is the pick; a tie keeps the incumbent and is labelled a best guess, and only a larger separation repeated once is called significant
- review [real=yes | tier=6]
  - **When:** the arm still leads: screenshots of real signed-in turns, sender and other participant, 390px and 1280px, light and dark, live and settled, reviewed in the style of the joshua skill; the notes go in the task, not in a result row

**Solution ids:**
- [quest-work-shown](#quest-work-shown) (Show Quest work and what an answer rests on)

**Measuring solution ids:**
- [measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)
- [scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)
- [judge-response-quality](../critical_thinking/SPECS.md#judge-response-quality) (Judge response quality)
- [real-use-replay](../../self/measuring_methods/SPECS.md#real-use-replay)

**Ideal ids:**
- [ideal-legible-progress](#ideal-legible-progress) (Legible Work)

**Command:** esoi run work_trace_experience --impl trail

**Parent metric ids:**
- [metric-keep-a-working-stream](../SPECS.md#metric-for-plan-and-respond-to-a-request)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Switching tier, Expiration, Parameters.

### Metric for Reply in steps

<!-- esoi-base: purpose=9b5c7ee4 cascading_conditionals=e6a2806b formula=d4dbe31e cascading_conditionals_when=2a1fdd23 solution_ids=7fca04a8 measuring_solution_ids=bc2daa92 ideal_ids=3e09a74f command=4e87852c parent_metric_ids=3dfed14b -->

**Metric id:** metric-interim-reply-truthful-and-useful · **Measures:** [reply-in-steps](#reply-in-steps)

**Formula:** [(measurement-harness, 0.25), (scripted-check, 0.25), (labelled-answer-check, 0.25), (second-reading, 0.25)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness))
> - **scripted-check** ([scripted-check](../../self/measuring_methods/SPECS.md#scripted-check))
> - **labelled-answer-check** ([labelled-answer-check](../../self/measuring_methods/SPECS.md#labelled-answer-check))
> - **second-reading** ([second-reading](../../self/measuring_methods/SPECS.md#second-reading))

**Purpose:** Per implementation on the same labelled cases (a missing credential is blocked on a person, a tool fault is not): cases passed by kind, one row per run pinned to the commit and the cases hash. Built: the offline tier, the real policy against the incumbent and a spam baseline, no model. Not built: the real-turn tiers (one, ten, thirty on haiku through the claude CLI with the switch on) and the blinded value reading; their thresholds are unset until the first real turns exist. Cannot see: The offline cases are labelled by construction from the design page, so they check the policy against the design and not against what people find useful; real unmet turns and the value reading are not built; the thresholds for the final tier are unset.

**Cascading conditionals:**
- idea [kind=idea | scale=default | tier=1]
  - **When:** a new alternative is described: rate its description on the five questions of the scale before it is built
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When:** scripted verdicts and ask cases run through the real policy functions, with the incumbent and a spam baseline, no model
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When:** one real unmet turn on haiku via claude_cli with interim_replies on, hand read
- ten [sample=sample:10 | real=yes | gate=all-pass | tier=4]
  - **When:** ten real turns, set the thresholds from them
- thirty [sample=sample:30 | real=yes | gate=competitive | tier=5]
  - **When:** final tier, haiku through claude_cli which the subscription bills at no money, so the cost is usage headroom and wall clock

**Solution ids:**
- [reply-in-steps](#reply-in-steps) (Reply in steps)

**Measuring solution ids:**
- [measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)
- [scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)
- [labelled-answer-check](../../self/measuring_methods/SPECS.md#labelled-answer-check)
- [second-reading](../../self/measuring_methods/SPECS.md#second-reading)

**Ideal ids:**
- [ideal-legible-progress](#ideal-legible-progress) (Legible Work)
- [QI3](../../consciousness/SPECS.md#qi3) (Trusted Autonomy)

**Command:** esoi run interim_reply --impl gated

**Parent metric ids:**
- [metric-keep-a-working-stream](../SPECS.md#metric-for-plan-and-respond-to-a-request)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Switching tier, Expiration, Parameters.

### Metric for Run an AI session in a terminal (terminal-uses-hub-renderers)

<!-- esoi-base: purpose=4c657df3 cascading_conditionals=4a64665a formula=99ce181c solution_ids=dbacb1fc measuring_solution_ids=ef3edf3e ideal_ids=593d2407 command=1bc504ae parent_metric_ids=c102baf0 -->

**Metric id:** metric-terminal-uses-hub-renderers · **Measures:** [run-an-ai-session-in-a-terminal](../../consciousness/SPECS.md#run-an-ai-session-in-a-terminal)

**Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness))
> - **scripted-check** ([scripted-check](../../self/measuring_methods/SPECS.md#scripted-check))

**Purpose:** Pass or fail per test file: tests/test_terminal_trail.py (headless app), tests/test_terminal_uses_hub_renderers.py, and in the hub tests/test_terminal_render.py and tests/test_terminal_drift.py. No model is called. Cannot see: Checks structure and wording, not whether a person finds the screen useful; screenshots were read by the AI only.

**Cascading conditionals:** offline [sample=full | real=no | gate=all-pass | tier=2]

**Solution ids:**
- [run-an-ai-session-in-a-terminal](../../consciousness/SPECS.md#run-an-ai-session-in-a-terminal) (Run an AI session in a terminal)

**Measuring solution ids:**
- [measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)
- [scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)

**Ideal ids:**
- [ideal-legible-progress](#ideal-legible-progress) (Legible Work)

**Command:** python3 -m pytest tests/test_terminal_trail.py tests/test_terminal_uses_hub_renderers.py

**Parent metric ids:**
- [metric-work-trace-experience](#metric-for-show-quest-work-and-what-an-answer-rests-on-work-trace-experience)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Switching tier, Expiration, Parameters.

### Metric for Show Quest work and what an answer rests on (narrate-a-turn)

<!-- esoi-base: purpose=2fa55901 cascading_conditionals=59985653 formula=ccdf1f76 cascading_conditionals_when=16ece668 solution_ids=38db46dd measuring_solution_ids=7c61b0ae ideal_ids=593d2407 command=b67c083c parent_metric_ids=1360c657 -->

**Metric id:** metric-narrate-a-turn · **Measures:** [quest-work-shown](#quest-work-shown)

**Formula:** [(measurement-harness, 0.25), (judge-response-quality, 0.25), (real-use-replay, 0.25), (resource-metering, 0.25)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness))
> - **Judge response quality** ([judge-response-quality](../critical_thinking/SPECS.md#judge-response-quality))
> - **real-use-replay** ([real-use-replay](../../self/measuring_methods/SPECS.md#real-use-replay))
> - **resource-metering** ([resource-metering](../../self/measuring_methods/SPECS.md#resource-metering))

**Purpose:** Per implementation on the same cases, with cost per use and time per use; one row per run pinned to the commit and the cases hash. NOT BUILT: unmeasured until its arm exists. Cannot see: Not built: no case set, arm or command exists yet. NOT BUILT: unmeasured until its arm exists. Support is judged against the event list, not against whether the person found the beat useful; a bland beat is always supported, so a length or specificity floor is needed in the cases.

**Cascading conditionals:**
- idea [kind=idea | scale=default | tier=1]
  - **When:** a new alternative is described: rate its description on the five questions of the scale before it is built
- offline [sample=full | real=no | gate=competitive | tier=2]
  - **When:** the no_beat no-model floor arm of narrate_a_turn runs the whole case set with no model call, validating the cases and scorer before any model is paid for
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When:** a single real case runs end to end and is hand-read
- live [real=yes | max-age-days=90 | tier=4]
  - **When:** a person approved the spend under the metric run policy

**Solution ids:**
- [quest-work-shown](#quest-work-shown) (Show Quest work and what an answer rests on)

**Measuring solution ids:**
- [measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)
- [judge-response-quality](../critical_thinking/SPECS.md#judge-response-quality) (Judge response quality)
- [real-use-replay](../../self/measuring_methods/SPECS.md#real-use-replay)
- [resource-metering](../../self/measuring_methods/SPECS.md#resource-metering)

**Ideal ids:**
- [ideal-legible-progress](#ideal-legible-progress) (Legible Work)

**Command:** esoi run narrate_a_turn --impl model_beat

**Parent metric ids:**
- [metric-interim-reply-truthful-and-useful](#metric-for-reply-in-steps)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Switching tier, Expiration, Parameters.

### Metric for Route a request

<!-- esoi-base: purpose=ace99a3a cascading_conditionals=b282cadf formula=3796bfa7 switching_tier=61cd6a94 cascading_conditionals_when=4ef6d3d4 solution_ids=961e9dfe measuring_solution_ids=93e39510 command=ec535925 parent_metric_ids=e29b3852 -->

**Metric id:** metric-route-a-request · **Measures:** [route-a-request](#route-a-request)

**Formula:** [(measurement-harness, 0.2), (labelled-answer-check, 0.2), (real-use-replay, 0.2), (parent-confirmation, 0.2), (when-metrics-are-run, 0.2)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness))
> - **labelled-answer-check** ([labelled-answer-check](../../self/measuring_methods/SPECS.md#labelled-answer-check))
> - **real-use-replay** ([real-use-replay](../../self/measuring_methods/SPECS.md#real-use-replay))
> - **parent-confirmation** ([parent-confirmation](../../self/measuring_methods/SPECS.md#parent-confirmation))
> - **when-metrics-are-run** ([when-metrics-are-run](../../self/measuring_methods/SPECS.md#when-metrics-are-run))

**Purpose:** Invented public requests (evaluation/components/route_a_request/build_cases.py, 41); on a machine that holds them, the private chat-quality requests with a route label kept beside the data (route_labels.jsonl); and the private real requests tagged with the path that serves each (QAR_PRIVATE_PATH_TAGS_DATASET; 321 distinct requests of eight paths, copies of one request collapsed into one case that shares one fold, and about 100 measured as a stratified sample over the paths with --sample 100, the rest serving only as examples). A tagged request is right when the path chosen is its expected path, one of its also-needed paths or an adjudicated acceptable path; arms that learn from labelled requests are cross-validated over five fixed folds, so a case is never an example for itself or its fold; a team-chat message the chat's own gate stops before any arm is no_action for every arm. An arm that names only a route is right on a path case when its route is the one an accepted path implies, and the row says so. One number: the share routed to what the request asks for. No request text is recorded in a row or a log. Cannot see: The labels are a reader's judgment; the ceiling is their agreement. The private path set is skewed to work requests (one request tagged web_search, none decline). The arms that name a path cannot say draft, so they lose the draft cases of the invented set. planner_derived is read through decide_path over the end-to-end fixture world with no conversation context, and costs many calls per case, so it is run on staged samples only.

**Cascading conditionals:**
- idea [kind=idea | scale=default | tier=1]
  - **When:** a new alternative is described: rate its description on the five questions of the scale before it is built
- offline [sample=full | real=no | gate=competitive | tier=2]
  - **When:** the majority_floor no-model arm runs the whole case set, validating the cases and the scorer before any model is paid for
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When:** a single real case runs end to end through the paid arm and is hand-read
- staged [sample=sample | real=yes | gate=competitive | max-age-days=90 | requires=end_to_end@route_arm:peer:1 | tier=4]
  - **When:** a call budget is set and the spend is approved. An arm is selectable here only when the whole-turn end_to_end component has been run with it as the Route a Request arm (qar_live@route_arm=<arm>) and its pass rate there is not significantly below the best such arm (peer: two-sided exact Fisher test at 0.05). A path arm is held to the turn it decides, and never blocked for a whole-turn target no arm has reached yet.
- whole [sample=full | real=yes | max-age-days=90 | requires=end_to_end@route_arm:peer:1 | tier=5]
  - **When:** the staged sample did not decide. The same whole-turn requirement as the staged stage holds.

**Switching tier:** Tier 4

**Solution ids:**
- [route-a-request](#route-a-request) (Route a request)

**Measuring solution ids:**
- [measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)
- [labelled-answer-check](../../self/measuring_methods/SPECS.md#labelled-answer-check)
- [real-use-replay](../../self/measuring_methods/SPECS.md#real-use-replay)
- [parent-confirmation](../../self/measuring_methods/SPECS.md#parent-confirmation)
- [when-metrics-are-run](../../self/measuring_methods/SPECS.md#when-metrics-are-run)

**Command:** esoi run route_a_request --impl examples_classifier --sample 10 --max-calls 60 --record; esoi run route_a_request --impl nearest_vote --record; esoi run route_a_request --impl planner_derived --sample 30 --max-calls 500 --record; esoi run end_to_end --impl qar_live@route_arm=examples_classifier --sample 30 --max-calls 500 --record; esoi run end_to_end --impl qar_live@route_arm=planner_derived --sample 30 --max-calls 500 --record

**Parent metric ids:**
- [metric-core-ml-tasks](#metric-for-plan-a-request-into-pieces-core-ml-tasks)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Expiration, Parameters, Ideal ids.

### Metric for Run an AI session in a terminal (terminal-requirements)

<!-- esoi-base: purpose=c9b972a7 cascading_conditionals=4a64665a formula=99ce181c solution_ids=dbacb1fc measuring_solution_ids=ef3edf3e ideal_ids=593d2407 command=bb3629c0 parent_metric_ids=c102baf0 -->

**Metric id:** metric-terminal-requirements · **Measures:** [run-an-ai-session-in-a-terminal](../../consciousness/SPECS.md#run-an-ai-session-in-a-terminal)

**Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness))
> - **scripted-check** ([scripted-check](../../self/measuring_methods/SPECS.md#scripted-check))

**Purpose:** The share of the requirements of the hub page working-with-the-ai-while-it-works that the terminal meets (tests/test_terminal_requirements.py). A scripted session over the real stream runner proves stop, resume and steer; the real pure functions prove the summary and closing line; the code is searched for behaviour the terminal does not have. The count is read from the test output and the baseline and after-change counts are in CHANGELOG.md. No model is called. Helpers, the solution a run serves and blocked steps are proven through the terminal's session adapter (session_contract.py) on scripted session events. Cannot see: Absence probes read the terminal code for a named behaviour, so a feature built under another name is missed until its probe is updated; it scores presence, not whether a person finds the screen clear.

**Cascading conditionals:** offline [sample=full | real=no | gate=all-pass | tier=2]

**Solution ids:**
- [run-an-ai-session-in-a-terminal](../../consciousness/SPECS.md#run-an-ai-session-in-a-terminal) (Run an AI session in a terminal)

**Measuring solution ids:**
- [measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)
- [scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)

**Ideal ids:**
- [ideal-legible-progress](#ideal-legible-progress) (Legible Work)

**Command:** python3 -m pytest -s tests/test_terminal_requirements.py

**Parent metric ids:**
- [metric-work-trace-experience](#metric-for-show-quest-work-and-what-an-answer-rests-on-work-trace-experience)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Switching tier, Expiration, Parameters.

### Metric for Merge context into one view (dashboard-suggestion-answers)

<!-- esoi-base: purpose=44eb54cb cascading_conditionals=01bd3da4 formula=d87d87f7 cascading_conditionals_when=c516d90c solution_ids=38b5ecac measuring_solution_ids=d7b35133 command=0ca239fd -->

**Metric id:** metric-dashboard-suggestion-answers · **Measures:** [merge-context-into-one-view](#merge-context-into-one-view)

**Formula:** [(measurement-harness, 0.25), (scripted-check, 0.25), (build-a-world-for-a-request-to-act-on, 0.25), (second-reading, 0.25)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness))
> - **scripted-check** ([scripted-check](../../self/measuring_methods/SPECS.md#scripted-check))
> - **build-a-world-for-a-request-to-act-on** ([build-a-world-for-a-request-to-act-on](../../self/measuring_methods/SPECS.md#build-a-world-for-a-request-to-act-on))
> - **second-reading** ([second-reading](../../self/measuring_methods/SPECS.md#second-reading))

**Purpose:** Offline: the snapshot and opening tests (tests/test_status_snapshot.py), pass or fail. Live: the share of checks passed by the consumer's recommended-inputs run (three suggestions on four seeded accounts: a busy quest, a quest with only a name, one of several quests, a quest with nothing due this week), read with the replies beside it, since wording a check cannot judge is read by a person. Cannot see: The live checks are patterns over reply text: they catch a missing quest name, a repeat or an invented percentage, not whether advice is wise, so a 100 percent run still needs its replies read. Four seeded accounts, one model draw each: a run varies.

**Cascading conditionals:**
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When:** the snapshot, opening and restatement functions are scored by code on fixed drafts, no model call
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When:** one suggestion on one seeded account runs end to end in the app and its reply is read
- live [sample=full | real=yes | gate=all-pass | max-age-days=30 | tier=4]
  - **When:** the offline and one stages pass and the snapshot, opening or answer prompt changed

**Solution ids:**
- [merge-context-into-one-view](#merge-context-into-one-view) (Merge context into one view)

**Measuring solution ids:**
- [measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)
- [scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)
- [build-a-world-for-a-request-to-act-on](../../self/measuring_methods/SPECS.md#build-a-world-for-a-request-to-act-on)
- [second-reading](../../self/measuring_methods/SPECS.md#second-reading)

**Command:** python -m pytest -q tests/test_status_snapshot.py

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Switching tier, Expiration, Parameters, Ideal ids, Parent metric ids.

### Metric for Go on with a stopped task

<!-- esoi-base: purpose=c0f7bdbd limitations=1bd61fc9 cascading_conditionals=f59bebb7 formula=cd694275 cascading_conditionals_when=80b97d5e solution_ids=5b0d7948 measuring_solution_ids=ea152215 ideal_ids=593d2407 command=1fb598ca parent_metric_ids=07fc71ce -->

**Metric id:** metric-go-on-with-a-stopped-task · **Measures:** [go-on-with-a-stopped-task](#go-on-with-a-stopped-task)

**Formula:** [(scripted-check, 0.5), (resource-metering, 0.5)]

> **Measured by:**
>
> - **scripted-check** ([scripted-check](../../self/measuring_methods/SPECS.md#scripted-check))
> - **resource-metering** ([resource-metering](../../self/measuring_methods/SPECS.md#resource-metering))

**Purpose:** A task runs its consideration passes, stops and is taken up again, over a store that answers as Quest's does. One number: the share of the written cases in which exactly the calls that should be made are made.

**Limitations:** Cannot see: how much of a real task's cost the passes are, and whether what was kept is still what a fresh call would say. Formula weights: equal shares among the measuring solutions this metric names.

**Cascading conditionals:**
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When:** tests/test_kept_outputs_and_local_solutions.py passes
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
- live [sample=sample:30 | real=yes | tier=4]
  - **When:** thirty real tasks were taken up again: count the kept calls answered and asked

**Solution ids:**
- [go-on-with-a-stopped-task](#go-on-with-a-stopped-task) (Go on with a stopped task)

**Measuring solution ids:**
- [scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)
- [resource-metering](../../self/measuring_methods/SPECS.md#resource-metering)

**Ideal ids:**
- [ideal-legible-progress](#ideal-legible-progress) (Legible Work)

**Command:** python -m pytest tests/test_kept_outputs_and_local_solutions.py

**Parent metric ids:**
- [metric-keep-a-working-stream](../SPECS.md#metric-for-plan-and-respond-to-a-request)
- [metric-know-the-world](../../../esoi/SPECS.md#metric-for-bring-in-public-science)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Switching tier, Expiration, Parameters.
