# Specifications of intelligence

**Intelligence**
*Generated from the CSV files in this folder by `esoi check --write-docs` (or `esoi specs pages`). You may edit the fields below, here on GitHub or in an editor: write each field as `**Name**: text`, a list as bullets, a new specification as a `### new` heading with its fields under the kind it belongs to. A field written by a person carries `[human]` inside its bold name (generated; leave it as it is). Then run `esoi specs apply`, which writes your changes into the CSV files; `esoi check` reports a page with changes not yet applied. Lines that start with `>` are generated and are not read back.*

**Go to**: [Overview of this folder](README.md) · Parent intent: [Quest AI Runner](../../esoi/SPECS.md#quest-ai-runner)

**Sub-intents**:
- [critical_thinking](critical_thinking/SPECS.md#critical_thinking) (Critical Thinking)
- [mind](mind/SPECS.md#mind) (Mind)
- [subconscious](subconscious/SPECS.md#subconscious) (Subconscious)
- [objectives](higher_mind/objectives/SPECS.md#objectives) (Quest Intents)

## Intent

### intelligence

<!-- esoi-base: name=78ea5ef3 vision_statement=76d23385 implements=0daec3d6 opportunities=7b810113 artifacts=8cfb3b69 disadvantages=f4a26930 advantages=f720d875 description=fc4818ff solution_coherence=cc8ed60b -->

**Name**: Intelligence

**Vision statement**: Each request is understood against what the person is working toward.

**Implements**: [quest-intelligence](../SPECS.md#quest-intelligence) (Quest Intelligence)

**Opportunities**: Which request deserves which handling changes as models and the person's intents change, so each part of handling a request is a swappable solution with its own measure.

**Artifacts**:
- [quest_ai_runner/intelligence/flow.py](flow.py)

**Disadvantages**: Each line only hands a request to its member, so it adds a hop and no logic of its own.

**Advantages**: One handle reads a request against the person's intents, chooses its context, thinks it through and measures the work.

**Description**: A request read against the person's intents, its context chosen, thought through and held to a measure.

**Solution coherence**: Intelligence turns one request into a response. Quest Intents says which of the person's quests the request serves and what the work is for, and in what order its goals come, each period goal being one milestone of a solution. Subconscious prepares what the request needs before it is asked for. Mind thinks the request through step by step. Nervous System watches the run and brings in a person only where only a person can decide. Critical Thinking holds the work to the measure that serves the person's goals, and hands work nobody asked for to Quest Autopilot, which starts it only when the person allows. Quest Autopilot asks Proactivity what standing work is due, from the schedule a quest states and the events Quest reports.

> Not filled in (add a line such as `**Solution diagram**: text` to fill one): Solution diagram.

## Problems

### prob-work-misses-its-why

<!-- esoi-base: name=f675c210 description=f94f577e who_has_it=74cc686b significance=bc0d134d impediment=a0e40984 workarounds=cabec46a solution_ids=25de4398 ideal_ids=ac4a9e9e parent_problem_ids=4421a273 -->

**Name**: Work Cut Off From Its Purpose

**Description**: Replies, experiments and finished work are chosen and judged from the quest alone, not from the top intent and metrics the quest serves, so effort can drift from what the person cares about most and gaps under an intent can go unnoticed.

**Who has it**: Anyone with top intents above their quests, and maintainers iterating on a repository's solutions.

**Significance**: The work done can differ from the work that matters, and the person is not told when an ideal has no solution, a solution has no quest or a metric has no data.

**Impediment**: The purpose lives in a specification that no prompt used to read, and adding it naively inflates every prompt and charges users who have no intents.

**Workarounds**: Life intents specifications, written but read by little that does work; generic standing instructions in deep runs.

**Solution ids**:
- [quest-intents](#quest-intents) (Quest Intents)
- [quest-intelligence](../SPECS.md#quest-intelligence) (Quest Intelligence)

**Ideal ids**:
- [ideal-purposeful-work](#ideal-purposeful-work) (Purposeful Work)

**Parent problem ids**:
- [QP2](../body/SPECS.md#qp2) (Help That Does Not Know The Person)

> Not filled in (add a line such as `**Constraints**: text` to fill one): Constraints.

### prob-quest-answer-not-tied-to-my-goal

<!-- esoi-base: name=21c175ba description=340e39ef who_has_it=ed419b5a significance=b8c8486d impediment=1213a45b workarounds=ee725e5a solution_ids=c4805990 ideal_ids=b9a8bd55 parent_problem_ids=ba819c74 -->

**Name**: Answers Not Tied To The Person's Goal

**Description**: Asked how Quest could help, what a feature is for, or whether it is worth it, Quest AI can answer with a list of everything Quest has, or with a generic description, instead of the few features that fit this person's goal and circumstance, or it can assume a circumstance the person did not give.

**Who has it**: People new to Quest, including visitors on the free plan, who describe a goal in a sentence and want to know what Quest would do for them.

**Significance**: These questions help decide whether a person starts using Quest. A reply that leaves them to work out which features matter, or that describes a life they do not have, reads as a brochure and is easy to ignore.

**Impediment**: The fit needs the goal and circumstance from the message, the features from the documentation, and the judgment to leave out what does not help; a vague goal needs a question first, and a long list looks thorough, so padding is easy and is what a model often writes.

**Workarounds**: A feature list written from the documentation, a guide page that lists the questions to ask back for a vague goal, and end-to-end cases that require the reply to name the person's own goal and circumstance and to invent no feature.

**Solution ids**:
- [quest-intents](#quest-intents) (Quest Intents)

**Ideal ids**:
- [ideal-quest-answer-fits-my-goal](#ideal-quest-answer-fits-my-goal) (Goal-Fitted Answer)

**Parent problem ids**:
- [prob-app-help-unreliable](subconscious/context_retriever/SPECS.md#prob-app-help-unreliable) (Unreliable Help With The App)

> Not filled in (add a line such as `**Constraints**: text` to fill one): Constraints.

### prob-autopilot-works-when-unwanted

<!-- esoi-base: name=2f5fa046 description=2330b56d who_has_it=368b2721 significance=61d00049 impediment=6260b00e workarounds=1f475b60 solution_ids=00f4d975 ideal_ids=0bf16db0 parent_problem_ids=d0488842 -->

**Name**: Unwanted Background Work

**Description**: Recurring background passes can work when the person's settings say they should not: past the daily budget, on a day outside the roster, or without a cadence being due.

**Who has it**: People who set an autopilot cadence and budget for their quest.

**Significance**: An autopilot that ignores its settings spends money and writes to a quest the person did not ask it to touch, which breaks the promise of the setting.

**Impediment**: The decision depends on budget, cadence, a pending run-now request, reactive triggers and a roster, and it has to be made before any goal is read or any model is called.

**Workarounds**: A cron schedule, a global on or off switch, and per-run checks inside the pass.

**Solution ids**:
- [quest-autopilot](#quest-autopilot) (Quest Autopilot)
- [quest-intelligence](../SPECS.md#quest-intelligence) (Quest Intelligence)

**Ideal ids**:
- [ideal-permitted-timing](#ideal-permitted-timing) (Permitted Timing)

**Parent problem ids**:
- [QP1](../consciousness/request_intake/SPECS.md#qp1) (Lost Or Unreported Tasks)

> Not filled in (add a line such as `**Constraints**: text` to fill one): Constraints.

## Ideals

### ideal-purposeful-work

<!-- esoi-base: name=8b96df5f principle=50970e99 state_description=a967c629 hints_of_measurement=dd5ddc18 problem_ids=6155456e solution_ids=25de4398 parent_ideal_ids=4b361c2b -->

**Name**: Purposeful Work

**Principle**: Every piece of work names the ideal or gap it serves and is judged by that intent's metric.

**State description**: The AI's choice of what to do next reads like the person's own priorities, a gap under an intent is named by its exact text, and finished work leaves its solution's specification better than it found it.

**Hints of measurement**: Intent-grounded pass rate; first-pass done rate on tasks that carry a slice; zero extra tokens for a person with no intents.

**Problem ids**:
- [prob-work-misses-its-why](#prob-work-misses-its-why) (Work Cut Off From Its Purpose)

**Solution ids**:
- [quest-intents](#quest-intents) (Quest Intents)
- [quest-intelligence](../SPECS.md#quest-intelligence) (Quest Intelligence)

**Parent ideal ids**:
- [QI2](../body/SPECS.md#qi2) (Personally Grounded Help)

### ideal-quest-answer-fits-my-goal

<!-- esoi-base: name=66b30150 principle=ef3bab4e state_description=bb55e659 hints_of_measurement=18ea73ac problem_ids=dc13344c solution_ids=c4805990 parent_ideal_ids=11a2e27c -->

**Name**: Goal-Fitted Answer

**Principle**: When a person asks what Quest can do for them, the answer picks the few features that fit their own goal and circumstance and says why each helps, instead of listing everything.

**State description**: A nurse on shifting night shifts who wants to run a half marathon is told which two to four features suit that goal and that schedule, in plain words. A person who gives only a vague goal is asked one or two specific questions first, and nothing is assumed about their circumstance.

**Hints of measurement**: On Quest questions the reply names the person's own goal and circumstance, ties at least one real feature from the documentation to them, invents no feature and assumes no circumstance the person did not give, and a vague goal gets a question back; checked on labelled cases by the answer-end-to-end check, with a yes or no rubric for a judge read beside it.

**Problem ids**:
- [prob-quest-answer-not-tied-to-my-goal](#prob-quest-answer-not-tied-to-my-goal) (Answers Not Tied To The Person's Goal)

**Solution ids**:
- [quest-intents](#quest-intents) (Quest Intents)

**Parent ideal ids**:
- [ideal-self-explaining-app](subconscious/context_retriever/SPECS.md#ideal-self-explaining-app) (Self-Explaining App)

### ideal-permitted-timing

<!-- esoi-base: name=20bd8a6c principle=ea7ba2ef state_description=4f4a37f0 hints_of_measurement=7fd2d891 problem_ids=b4b31daf solution_ids=00f4d975 -->

**Name**: Permitted Timing

**Principle**: Background work happens exactly when the person's settings allow and never otherwise.

**State description**: A quest is worked when budget, cadence, a run-now request, a trigger and the roster all allow it, and not on any day or past any budget the person set.

**Hints of measurement**: Scripted settings and clocks give the expected run or no-run decision for every combination.

**Problem ids**:
- [prob-autopilot-works-when-unwanted](#prob-autopilot-works-when-unwanted) (Unwanted Background Work)

**Solution ids**:
- [quest-autopilot](#quest-autopilot) (Quest Autopilot)
- [quest-intelligence](../SPECS.md#quest-intelligence) (Quest Intelligence)

> Not filled in (add a line such as `**Parent ideal ids**: text` to fill one): Parent ideal ids.

## Solutions

> **Solutions of this intent at a glance** (generated)
>
> - [the-subconscious](#the-subconscious) Chosen now: [Subconscious](subconscious/SPECS.md#subconscious) (it is the one selected and the metric determines it best, 4 of 9 cases).
> - [the-mind](#the-mind) Chosen now: [Mind](mind/SPECS.md#mind) (it is the one selected). The metric's leader is [Rebuilt prompt per step with the context re-sent from cache](#the-mindrebuilt_full_context).
> - [critical-thinking](#critical-thinking) Chosen now: [Critical Thinking](critical_thinking/SPECS.md#critical_thinking) (it is the one selected). [Every request measured by code (built, not selected)](#critical-thinkingevery_request_measured) is a challenger at offline.
> - [nervous-system](#nervous-system) Chosen now: [Digest-driven overseer](nervous_system/SPECS.md#nervous-systemoverseer) (it is the one selected). The metric's leader is [No-judgement digest probe](../../evaluation/components/overseer_signals/impls/SPECS.md#nervous-systemdigest_probe).
> - [quest-autopilot](#quest-autopilot): Ask the hub's Proactivity what is due, from the quest's own settings written as a schedule and the quest's asks pulled as events by a Quest events adapter of Intake Sources, ask the hub's Prioritization (through Quest's ordering arm, which calls the hub's arm for everything generic and adds only Quest's own rules) what matters first among the work waiting, then decide to run or skip before any goal is read or model called, from the grace of a scheduled run, the plan's cap, a pinned clock, backpressure per autopilot and holds. The work it orders is the asks to answer first, the goals of the periods running (period goals, by horizon then deadline) and the solution whose milestone is next; the day's goals are tasks and are not started by a pass. Whether a run happens is NOT decided here: the backend decides it once (quest-backend autopilot_decision.decide_run, for the schedule, an answered ask, an email reply and Run now; the once-per-window rule, the plan, the reactive_replies switch and the extra-runs budget live there only) and stores the decision on the task as run_decision, so a run that would be skipped is never created. This gate keeps only what is known at execution time: a scheduled run that waited past its grace because the lane was down, and opt-in backpressure and holds; a task with no run_decision is logged. Chosen now: [Scripted-client gate evaluation arm](#quest-autopilotlive_pass) (it is the one selected and the metric determines it best, 12 of 12 cases).
> - [quest-intents](#quest-intents): Hold the quests and their intents as the view each representative acts from, and frame work with the intent behind it. The goals under an intent are of three levels, each ordered by the hub's Prioritization (Quest's arm calls the hub's and adds only Quest's rules): a solution's milestones (the hub's concept), a quest's period goals (each for a particular solution or strategy on the quest) and the day's goals, which are tasks. One to one: a period goal is a milestone of the solution it is for, linked by Quest's spec_solution_id (a goal's spec_metric_id and metric_target_value are optional, so a goal with no metric value is still a milestone); its order is its milestone's, with no ranking of its own. A goal that names no solution yet is asked about once, never given a second milestone; the day's tasks sit under the period goal they serve. Chosen now: [Quest Intents](higher_mind/objectives/SPECS.md#objectives) (it is the one selected and the metric determines it best, 13 of 15 cases).
> - [proactivity](#proactivity) No implementation is selected yet.

### the-subconscious

<!-- esoi-base: name=c68a7a2d tags=98f47878 outputs=bb12d722 metric_ids=5eac7e06 implementations=1b0e3e2d interface_name=1a7a4d08 selected=34b6619f adopts=f093258f -->

> Chosen now: [Subconscious](subconscious/SPECS.md#subconscious) (it is the one selected and the metric determines it best, 4 of 9 cases).

**Name**: Subconscious

**Description**:

**Purpose**:

**Approach**:

**Measures of success**:

**Milestones**:

**Tags**: [{"tag": "private-data", "risk_ids": []}]

**Outputs**: The cards and files a request needs, ready before it is asked for.

**Metric ids**:
- [metric-admit-to-the-mind](#metric-admit-to-the-mind)

**Implementations**:
- [goal_judge](#the-subconsciousgoal_judge) (Small-model judge of every candidate (proposed))
- [score_thresholds](#the-subconsciousscore_thresholds) (Score thresholds per source (proposed))
- [thresholds_then_judge](#the-subconsciousthresholds_then_judge) (Thresholds with a judge on the borderline (proposed))
- [outcome_precedents](#the-subconsciousoutcome_precedents) (Outcome precedents surfaced at admission (proposed))
- [subconscious](subconscious/SPECS.md#subconscious) (Subconscious)

**Interface name**: CardRecall

**Selected**: [subconscious](subconscious/SPECS.md#subconscious) (Subconscious)

**Adopts**: @hub/the-subconscious

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations**: text`.

> Not filled in (add a line such as `**Out of scope**: text` to fill one): Out of scope, Knowledge, Parameters, Inputs, Effects, Usage notes, Application question, Problem ids, Ideal ids, Authoritative metric id, Change driver, Delegates to, Specializes.

### the-mind

<!-- esoi-base: name=a765af77 metric_ids=3dfed14b implementations=fb0156ce interface_name=808dd926 selected=1c48f631 adopts=a6b5e445 -->

> Chosen now: [Mind](mind/SPECS.md#mind) (it is the one selected). The metric's leader is [Rebuilt prompt per step with the context re-sent from cache](#the-mindrebuilt_full_context).

**Name**: Mind

**Description**:

**Purpose**:

**Approach**:

**Measures of success**:

**Milestones**:

**Metric ids**:
- [metric-keep-a-working-stream](#metric-keep-a-working-stream)

**Implementations**:
- [append_only_stream](#the-mindappend_only_stream) (Carried message stream per request (proposed))
- [stream_with_compaction](#the-mindstream_with_compaction) (Carried stream with compaction (proposed))
- [mind](mind/SPECS.md#mind) (Mind)
- [rebuilt_full_context](#the-mindrebuilt_full_context) (Rebuilt prompt per step with the context re-sent from cache)

**Interface name**: StepReasoning

**Selected**: [mind](mind/SPECS.md#mind) (Mind)

**Adopts**: @hub/the-mind

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations**: text`.

> Not filled in (add a line such as `**Out of scope**: text` to fill one): Out of scope, Knowledge, Tags, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Problem ids, Ideal ids, Authoritative metric id, Change driver, Delegates to, Specializes.

### critical-thinking

<!-- esoi-base: name=d0b1fa4e tags=3619981d metric_ids=bcf2d507 implementations=07333c6e interface_name=32094883 selected=cc4f3c74 adopts=2b1d5860 -->

> Chosen now: [Critical Thinking](critical_thinking/SPECS.md#critical_thinking) (it is the one selected). [Every request measured by code (built, not selected)](#critical-thinkingevery_request_measured) is a challenger at offline.

**Name**: Critical Thinking

**Description**:

**Purpose**:

**Approach**:

**Measures of success**:

**Milestones**:

**Tags**: [{"tag": "unattended", "risk_ids": []}]

**Metric ids**:
- [metric-think-critically](../SPECS.md#metric-think-critically)

**Implementations**:
- [every_request_measured](#critical-thinkingevery_request_measured) (Every request measured by code (built, not selected))
- [measured_proposed_and_answered](#critical-thinkingmeasured_proposed_and_answered) (Measured, proposed and answered (proposed))
- [critical_thinking](critical_thinking/SPECS.md#critical_thinking) (Critical Thinking)
- [instruction_only](#critical-thinkinginstruction_only) (Standing instruction alone (floor))

**Interface name**: MetricHolding

**Selected**: [critical_thinking](critical_thinking/SPECS.md#critical_thinking) (Critical Thinking)

**Adopts**: @hub/critical-thinking

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations**: text`.

> Not filled in (add a line such as `**Out of scope**: text` to fill one): Out of scope, Knowledge, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Problem ids, Ideal ids, Authoritative metric id, Change driver, Delegates to, Specializes.

### nervous-system

<!-- esoi-base: name=3633b916 tags=3619981d metric_ids=fc148c94 implementations=7d347c7c interface_name=3e6cc7ca selected=e117fc61 adopts=69d2afe6 -->

> Chosen now: [Digest-driven overseer](nervous_system/SPECS.md#nervous-systemoverseer) (it is the one selected). The metric's leader is [No-judgement digest probe](../../evaluation/components/overseer_signals/impls/SPECS.md#nervous-systemdigest_probe).

**Name**: Nervous System

**Description**:

**Purpose**:

**Approach**:

**Measures of success**:

**Milestones**:

**Tags**: [{"tag": "unattended", "risk_ids": []}]

**Metric ids**:
- [metric-watch-a-run](../../esoi/SPECS.md#metric-watch-a-run)

**Implementations**:
- [fact_questions](#nervous-systemfact_questions) (Overseer that asks questions of fact (proposed))
- [per_risk_response](#nervous-systemper_risk_response) (Per-risk response chosen by metric (proposed))
- [digest_probe](../../evaluation/components/overseer_signals/impls/SPECS.md#nervous-systemdigest_probe) (No-judgement digest probe)
- [live_model](../../evaluation/components/overseer_signals/impls/SPECS.md#nervous-systemlive_model) (Live overseer model arm)
- [overseer](nervous_system/SPECS.md#nervous-systemoverseer) (Digest-driven overseer)
- [no_overseer](#nervous-systemno_overseer) (No overseer (configuration off))

**Interface name**: RunWatching

**Selected**: [overseer](nervous_system/SPECS.md#nervous-systemoverseer) (Digest-driven overseer)

**Adopts**: @hub/nervous-system

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations**: text`.

> Not filled in (add a line such as `**Out of scope**: text` to fill one): Out of scope, Knowledge, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Problem ids, Ideal ids, Authoritative metric id, Change driver, Delegates to, Specializes.

### quest-autopilot

<!-- esoi-base: name=9909b729 description=fa7be44d purpose=a446250c approach=ecca59d5 out_of_scope=63019619 measures_of_success=680775b0 milestones=c3220402 knowledge=6d959f05 tags=3619981d parameters=0b54cbbc inputs=4b1afc64 outputs=dcfeee55 effects=68924d0b usage_notes=d7ca22b2 application_question=e60818fc problem_ids=b4b31daf ideal_ids=0bf16db0 metric_ids=f0f197ba implementations=6e8010a8 interface_name=70163bfe selected=b334bca1 authoritative_metric_id=2dbeb0d4 delegates_to=8deea7ce specializes=95ab4384 milestones_sentence=d00d045b -->

> Chosen now: [Scripted-client gate evaluation arm](#quest-autopilotlive_pass) (it is the one selected and the metric determines it best, 12 of 12 cases).

**Name**: Quest Autopilot

**Description**: Quest work runs unasked only when the person allows.

**Purpose**: Run Quest work unasked only when the person allows it.

**Approach**: Ask the hub's Proactivity what is due, from the quest's own settings written as a schedule and the quest's asks pulled as events by a Quest events adapter of Intake Sources, ask the hub's Prioritization (through Quest's ordering arm, which calls the hub's arm for everything generic and adds only Quest's own rules) what matters first among the work waiting, then decide to run or skip before any goal is read or model called, from the grace of a scheduled run, the plan's cap, a pinned clock, backpressure per autopilot and holds. The work it orders is the asks to answer first, the goals of the periods running (period goals, by horizon then deadline) and the solution whose milestone is next; the day's goals are tasks and are not started by a pass. Whether a run happens is NOT decided here: the backend decides it once (quest-backend autopilot_decision.decide_run, for the schedule, an answered ask, an email reply and Run now; the once-per-window rule, the plan, the reactive_replies switch and the extra-runs budget live there only) and stores the decision on the task as run_decision, so a run that would be skipped is never created. This gate keeps only what is known at execution time: a scheduled run that waited past its grace because the lane was down, and opt-in backpressure and holds; a task with no run_decision is logged.

**Out of scope**: What the pass does once started; when work is due and what matters first, which the hub's Proactivity and Prioritization own, so Quest keeps only its settings, its events and its ordering rules; whether work may be done unasked at all, which Judgment Calls owns.

**Measures of success**: Scripted settings and clocks give the expected run or skip for every combination of budget, cadence, roster day and run-now request.

**Milestones**:
- budget-cadence-roster [metric=metric-gate-an-autopilot-pass@tier-2]
  - **Sentence**: Budget, cadence, roster and pinned-clock cases give the expected run or skip.

**Knowledge**: Evidence 2026-12-01: quest_e8257dd0aa3d had eight runs end needs_you back to back, 10 to 32 seconds apart, because answered asks stay due until a done run settles them and a run blocked on a person never does. The runner queues no autopilot task itself (the backend does). A first fix (2026-12-03) mirrored the window rule in the backend's answered-ask path, leaving two deciders that had to agree; on 2026-12-04 Joshua asked for one, so the window gate, its state records and the extra-runs allowance were removed here and the rules live only in the backend's autopilot_decision. PROPOSED ideal (needs Joshua's approval), recorded in quest-backend esoi: bideal-one-decision-for-an-autopilot-run.

**Tags**: [{"tag": "unattended", "risk_ids": []}]

**Parameters**: The quest's daily budget, cadence, roster and clock.

**Inputs**: A quest id and the time.

**Outputs**: Run or skip, with the reason.

**Effects**: None: the decision is read only.

**Usage notes**: Called before any goal is read or model is called. Due comes from quest_ai_runner.run("proactivity", ...) and the order of waiting work from quest_ai_runner.run("prioritization", ...); nothing here restates either. A quest may also carry named single-purpose autopilots (routines, `autopilot_routines.py`): each does one kind of work on its own days and hour with its own gate, built on the same Proactivity and never on goals, tasks or planning. The brief of every run carries the evolvable-structure skill's own text as a required section before the rules (`autopilot_briefs.esoi_skill_section`, loaded from the ESOI library with `esoi.skill_text`, else the packaged file of an older esoi, else the QAR_SKILLS_ROOT path line, else left out with a logged warning); the skill stays the one home, read from the library each time and never copied into this repository.

**Application question**: How much may your assistant do on this quest without being asked each day, how often, and who is on its roster?

**Problem ids**:
- [prob-autopilot-works-when-unwanted](#prob-autopilot-works-when-unwanted) (Unwanted Background Work)

**Ideal ids**:
- [ideal-permitted-timing](#ideal-permitted-timing) (Permitted Timing)

**Metric ids**:
- [metric-gate-an-autopilot-pass](critical_thinking/SPECS.md#metric-gate-an-autopilot-pass)
- [metric-quest-autopilot-goal-routing](critical_thinking/SPECS.md#metric-quest-autopilot-goal-routing)

**Implementations**:
- [autopilot_gates](proactivity/SPECS.md#quest-autopilotautopilot_gates) (Eligibility gate mixin)
- [autopilot_routing](proactivity/SPECS.md#quest-autopilotautopilot_routing) (Goal routing by scope)
- [autopilot_sources](proactivity/SPECS.md#quest-autopilotautopilot_sources) (Work sources)
- [live_pass](#quest-autopilotlive_pass) (Scripted-client gate evaluation arm)
- [quest_ai_latest](proactivity/SPECS.md#quest-autopilotquest_ai_latest) (Quest AI latest look (no autopilot))
- [structure_watch_binding](proactivity/SPECS.md#quest-autopilotstructure_watch_binding) (Structure watch binding)

**Interface name**: PassGating

**Selected**: [live_pass](#quest-autopilotlive_pass) (Scripted-client gate evaluation arm)

**Authoritative metric id**: [metric-gate-an-autopilot-pass](critical_thinking/SPECS.md#metric-gate-an-autopilot-pass)

**Delegates to**:
- [quest-intents](#quest-intents) (Quest Intents)
- [quest-representatives](../consciousness/SPECS.md#quest-representatives) (Quest Representatives)
- [proactivity](#proactivity) (Proactivity)
- [prioritization](../consciousness/SPECS.md#prioritization) (Prioritization)

**Specializes**: @hub/proactivity

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations**: text`.

> Not filled in (add a line such as `**Change driver**: text` to fill one): Change driver, Adopts.

### quest-intents

<!-- esoi-base: name=83397d88 description=ea39d17c purpose=906cabea approach=ca7cd5ee out_of_scope=e4ce97ac measures_of_success=dafc5fbd milestones=e7dd3af7 tags=98f47878 parameters=4e4ec2c9 inputs=a41cb719 outputs=199131e7 effects=0d18f745 usage_notes=a7b38427 application_question=e7d564fc problem_ids=07cb1b64 ideal_ids=2ed6c94b metric_ids=580ab68f implementations=fee4dbf0 interface_name=daf4769f selected=ea2e8f19 change_driver=59e094f3 delegates_to=456056fe specializes=b9e29600 milestones_sentence=67dfb5b9 -->

> Chosen now: [Quest Intents](higher_mind/objectives/SPECS.md#objectives) (it is the one selected and the metric determines it best, 13 of 15 cases).

**Name**: Quest Intents

**Description**: The person's quests as the standing view of what they are working toward, used to say what the work is for.

**Purpose**: Make the AI work from the person's quests.

**Approach**: Hold the quests and their intents as the view each representative acts from, and frame work with the intent behind it. The goals under an intent are of three levels, each ordered by the hub's Prioritization (Quest's arm calls the hub's and adds only Quest's rules): a solution's milestones (the hub's concept), a quest's period goals (each for a particular solution or strategy on the quest) and the day's goals, which are tasks. One to one: a period goal is a milestone of the solution it is for, linked by Quest's spec_solution_id (a goal's spec_metric_id and metric_target_value are optional, so a goal with no metric value is still a milestone); its order is its milestone's, with no ranking of its own. A goal that names no solution yet is asked about once, never given a second milestone; the day's tasks sit under the period goal they serve.

**Out of scope**: Which representative holds a quest (Quest Representatives); remembering conversations (Long-Term Memory); moving the intent forward (Intent Evolution); which quest a message belongs to (Place On A Quest).

**Measures of success**: One balanced number over carry-through across a representative's quests and intent grounding cases.

**Milestones**:
- top-intent-grounding [metric=metric-hold-the-long-view@tier-2]
  - **Sentence**: Top-intent grounding is scored on labelled cases from quest-backend.

**Tags**: [{"tag": "private-data", "risk_ids": []}]

**Parameters**: The quests a representative holds.

**Inputs**: A quest and a message.

**Outputs**: The intent frame for the work.

**Effects**: Reads of quests and conversation notes.

**Usage notes**: Reached by the flow before context is chosen.

**Application question**: What quests should your assistant hold and work from?

**Problem ids**:
- [prob-work-misses-its-why](#prob-work-misses-its-why) (Work Cut Off From Its Purpose)
- [prob-quest-answer-not-tied-to-my-goal](#prob-quest-answer-not-tied-to-my-goal) (Answers Not Tied To The Person's Goal)

**Ideal ids**:
- [ideal-purposeful-work](#ideal-purposeful-work) (Purposeful Work)
- [ideal-quest-answer-fits-my-goal](#ideal-quest-answer-fits-my-goal) (Goal-Fitted Answer)

**Metric ids**:
- [metric-hold-the-long-view](#metric-hold-the-long-view)

**Implementations**:
- [per_quest_note](#quest-intentsper_quest_note) (Maintained view per quest only (proposed))
- [periodic_reflection](#quest-intentsperiodic_reflection) (Periodic reflection on the best tier (proposed))
- [per_intent_cascade](#quest-intentsper_intent_cascade) (One view per intent, cascading down (proposed))
- [per_rep_assigned_view](#quest-intentsper_rep_assigned_view) (One view per representative across its assigned quests, placed in the hierarc...)
- [objectives](higher_mind/objectives/SPECS.md#objectives) (Quest Intents)
- [repository_sync_adapter](#quest-intentsrepository_sync_adapter) (Keep a repository's specification files and Quest's in step through the esoi...)

**Interface name**: IntentHolding

**Selected**: [objectives](higher_mind/objectives/SPECS.md#objectives) (Quest Intents)

**Change driver**: alignment with humans or policies

**Delegates to**:
- [long-term-memory](higher_mind/objectives/SPECS.md#long-term-memory) (Long-Term Memory)
- [guidance](higher_mind/objectives/SPECS.md#guidance) (Guidance)
- [quest-representatives](../consciousness/SPECS.md#quest-representatives) (Quest Representatives)
- [place-on-a-quest](higher_mind/objectives/place_on_a_quest/SPECS.md#place-on-a-quest) (Place On A Quest)

**Specializes**: @hub/live-objectives

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations**: text`.

> Not filled in (add a line such as `**Knowledge**: text` to fill one): Knowledge, Authoritative metric id, Adopts.

### proactivity

<!-- esoi-base: name=8526c706 outputs=b279ed6c interface_name=bc82f7f1 adopts=95ab4384 -->

> No implementation is selected yet.

**Name**: Proactivity

**Description**:

**Purpose**:

**Approach**:

**Measures of success**:

**Milestones**:

**Outputs**: The triggers that are due now, each with why it is due.

**Interface name**: Proactive

**Adopts**: @hub/proactivity

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations**: text`.

> Not filled in (add a line such as `**Out of scope**: text` to fill one): Out of scope, Knowledge, Tags, Parameters, Inputs, Effects, Usage notes, Application question, Problem ids, Ideal ids, Metric ids, Implementations, Selected, Authoritative metric id, Change driver, Delegates to, Specializes.

## Implementations

### the-mind:append_only_stream

<!-- esoi-base: solution_id=4b1d91a8 name=c1d02278 description=9bacfc3c advantages=982e32eb disadvantages=82bec635 uses_solution_ids=aba16335 -->

**Solution id**: [the-mind](#the-mind) (Mind)

**Name**: Carried message stream per request (proposed)

**Description**: Proposed. One message list per request: the first step's prompt opens it, each step adds its decision and the observations admitted to it, and the provider's prefix cache covers everything before the newest step, as a coding agent's session does.

**Advantages**: Closest to the session that makes a coding agent reliable; each step sees every earlier step's reasoning; cache reads keep the repeat cost low.

**Disadvantages**: Grows with every step; a wrong item stays for the rest of the request; needs a many-message plan call on every provider, including those that render the tool schema into the prompt; not built.

**Uses solution ids**:
- [the-subconscious](#the-subconscious) (Subconscious)
- [vendor-model-caller](../world/model_plumbing/SPECS.md#vendor-model-caller) (Vendor Model Caller)

> Not filled in (add a line such as `**Artifacts**: text` to fill one): Artifacts, Sub intent.

### the-mind:stream_with_compaction

<!-- esoi-base: solution_id=4b1d91a8 name=d5398746 description=cd8f3800 advantages=1024dc8c disadvantages=d97f6dd9 uses_solution_ids=aba16335 -->

**Solution id**: [the-mind](#the-mind) (Mind)

**Name**: Carried stream with compaction (proposed)

**Description**: Proposed. The carried stream, compacted to a summary of its settled part when it passes a budget, keeping refusals, corrections and the resolved request word for word.

**Advantages**: Bounded cost on long requests while keeping a stream's continuity.

**Disadvantages**: Each compaction can drop a detail a later step needs and costs a model call; the compaction rule is one more thing to measure; not built.

**Uses solution ids**:
- [the-subconscious](#the-subconscious) (Subconscious)
- [vendor-model-caller](../world/model_plumbing/SPECS.md#vendor-model-caller) (Vendor Model Caller)

> Not filled in (add a line such as `**Artifacts**: text` to fill one): Artifacts, Sub intent.

### the-subconscious:goal_judge

<!-- esoi-base: solution_id=f1229e8e name=bf1b9da8 description=f17e39a4 advantages=2050547e disadvantages=163bb0e3 uses_solution_ids=d56492b0 -->

**Solution id**: [the-subconscious](#the-subconscious) (Subconscious)

**Name**: Small-model judge of every candidate (proposed)

**Description**: Proposed. Every candidate item is judged by a small model against the goal condition before it is admitted.

**Advantages**: Understands relevance and near misses; gives a reason per item.

**Disadvantages**: At least one model call per step and its latency on the fast path; not built.

**Uses solution ids**:
- [goal-completion](critical_thinking/SPECS.md#goal-completion) (Goal Completion)
- [context-retriever](subconscious/context_retriever/SPECS.md#context-retriever) (Context Retriever)

> Not filled in (add a line such as `**Artifacts**: text` to fill one): Artifacts, Sub intent.

### the-subconscious:score_thresholds

<!-- esoi-base: solution_id=f1229e8e name=b09351ff description=4c9906c4 advantages=171e9fb6 disadvantages=2052c447 -->

**Solution id**: [the-subconscious](#the-subconscious) (Subconscious)

**Name**: Score thresholds per source (proposed)

**Description**: Proposed. Retrieval scores and the item's source decide admission with fixed thresholds, with no model call.

**Advantages**: Free, fast and deterministic.

**Disadvantages**: Scores do not know the goal, so near misses with high word overlap get through; not built.

> Not filled in (add a line such as `**Artifacts**: text` to fill one): Artifacts, Sub intent, Uses solution ids.

### the-subconscious:thresholds_then_judge

<!-- esoi-base: solution_id=f1229e8e name=d936ff35 description=6af1d5c8 advantages=ed00c911 disadvantages=80641bda uses_solution_ids=d56492b0 -->

**Solution id**: [the-subconscious](#the-subconscious) (Subconscious)

**Name**: Thresholds with a judge on the borderline (proposed)

**Description**: Proposed. Thresholds settle clear admits and clear drops; only items in a borderline band go to a small model asked whether the item bears on the goal.

**Advantages**: Likely the cheapest accurate mix: most steps make no model call.

**Disadvantages**: Two stages and a band to tune; not built.

**Uses solution ids**:
- [goal-completion](critical_thinking/SPECS.md#goal-completion) (Goal Completion)
- [context-retriever](subconscious/context_retriever/SPECS.md#context-retriever) (Context Retriever)

> Not filled in (add a line such as `**Artifacts**: text` to fill one): Artifacts, Sub intent.

### quest-intents:per_quest_note

<!-- esoi-base: solution_id=c4805990 name=bbd3da52 description=72bf277d advantages=e2090a9a disadvantages=a527cd18 uses_solution_ids=586ca67b -->

**Solution id**: [quest-intents](#quest-intents) (Quest Intents)

**Name**: Maintained view per quest only (proposed)

**Description**: Proposed. After each request a cheap model rewrites, in the background, a short note for the quest of what was decided, declined, learned and is next, each line citing its source; every request on that quest reads it first. This is the lowest level of the hierarchy, with nothing above it.

**Advantages**: Simple; the fence stays the existing per-quest tag; no time added before the reply.

**Disadvantages**: Nothing learned at an intent above the quest reaches it, which is the gap the owner named; a wrong line persists until corrected; not built.

**Uses solution ids**:
- [feedback-learning](../consciousness/feedback_learning/SPECS.md#feedback-learning) (Feedback Learning)
- [long-term-memory](higher_mind/objectives/SPECS.md#long-term-memory) (Long-Term Memory)
- [vendor-model-caller](../world/model_plumbing/SPECS.md#vendor-model-caller) (Vendor Model Caller)

> Not filled in (add a line such as `**Artifacts**: text` to fill one): Artifacts, Sub intent.

### quest-intents:periodic_reflection

<!-- esoi-base: solution_id=c4805990 name=36dc4355 description=2f49eebc advantages=999c8bc7 disadvantages=e62bd279 uses_solution_ids=bc1f83dc -->

**Solution id**: [quest-intents](#quest-intents) (Quest Intents)

**Name**: Periodic reflection on the best tier (proposed)

**Description**: Proposed. On a schedule a best-tier model reviews a quest's recent requests and outcomes and writes its long view.

**Advantages**: A true long view from few calls.

**Disadvantages**: Stale between runs; best-tier cost; not built.

**Uses solution ids**:
- [long-term-memory](higher_mind/objectives/SPECS.md#long-term-memory) (Long-Term Memory)
- [vendor-model-caller](../world/model_plumbing/SPECS.md#vendor-model-caller) (Vendor Model Caller)

> Not filled in (add a line such as `**Artifacts**: text` to fill one): Artifacts, Sub intent.

### the-subconscious:outcome_precedents

<!-- esoi-base: solution_id=f1229e8e name=61a303d5 description=9c3a754a advantages=b2f7c0a9 disadvantages=02999a78 uses_solution_ids=df85c975 -->

**Solution id**: [the-subconscious](#the-subconscious) (Subconscious)

**Name**: Outcome precedents surfaced at admission (proposed)

**Description**: Proposed. Each finished request is logged by the long view with its kind and how it ended (accepted, refused, stuck, contradicted); at admission a new request is matched to similar past ones without a model call, and a precedent that ended badly is admitted to the working stream as a hint, never as a decision.

**Advantages**: Model-free and cheap; turns the history of failures into a warning before the same step repeats.

**Disadvantages**: Word similarity misses paraphrase; outcome labels need a signal from the host (a refusal, a rework); overlaps recipe replay for operations that succeeded; a hint the planner ignores changes nothing; not built.

**Uses solution ids**:
- [quest-intents](#quest-intents) (Quest Intents)
- [intuition](subconscious/SPECS.md#intuition) (Intuition)
- [planner](mind/SPECS.md#planner) (Planner)

> Not filled in (add a line such as `**Artifacts**: text` to fill one): Artifacts, Sub intent.

### nervous-system:fact_questions

<!-- esoi-base: solution_id=8c247693 name=b80c2b09 description=fc07358d advantages=2c9b2f79 disadvantages=6a80e678 uses_solution_ids=e13f72c0 -->

**Solution id**: [nervous-system](#nervous-system) (Nervous System)

**Name**: Overseer that asks questions of fact (proposed)

**Description**: Proposed. Instead of judging the run, the overseer asks one or two narrow questions of fact from the digest (has the goal condition been met by what was gathered; is the pending proposal one the person declined; is what is still needed within reach), and the answers reach the working stream as facts while the planner keeps the decision.

**Advantages**: Follows the measured pattern where a question of fact beat a review of the decision; the stronger tier still reads few tokens.

**Disadvantages**: A fact the planner ignores changes nothing; fixed questions can miss a new kind of failure; not built.

**Uses solution ids**:
- [goal-completion](critical_thinking/SPECS.md#goal-completion) (Goal Completion)

> Not filled in (add a line such as `**Artifacts**: text` to fill one): Artifacts, Sub intent.

### critical-thinking:every_request_measured

<!-- esoi-base: solution_id=4a87aa2f name=5c59acdf description=36838d0e advantages=5ee14513 disadvantages=17eea4eb artifacts=840b4ae4 uses_solution_ids=3481b0b7 -->

**Solution id**: [critical-thinking](#critical-thinking) (Critical Thinking)

**Name**: Every request measured by code (built, not selected)

**Description**: Chat turns and in-process work that plan a change pass the same begin and finish as a deep goal (TurnMetrics over GoalMetrics): the slice is found at the start; the cheap recorded-row meter reads the metric before the work; the meters read it again when the reply is built, bounded by the same arm timeout; both readings are rows of the ledger, ride on the result (metric_results) and are shown in the explanation of how the answer was reached. A status-first message carries the before value and the closing message the before and after (reply-in-steps). Off unless selections name it; critical_thinking stays the selected default until this arm wins on the metric's cases.

**Advantages**: One rule for chat, tasks and deep work; the reply does not wait; reuses the existing modules.

**Disadvantages**: Most chat turns change nothing a metric can see, so many readings are empty; the second reading is taken when the reply is built (bounded), not in the background after it; proposes no metric and answers no regression.

**Artifacts**:
- [quest_ai_runner/intelligence/critical_thinking/area.py](critical_thinking/area.py)

**Uses solution ids**:
- [run-applies-esoi](critical_thinking/SPECS.md#run-applies-esoi) (A Run Applies ESOI)
- [context-retriever](subconscious/context_retriever/SPECS.md#context-retriever) (Context Retriever)
- [guidance](higher_mind/objectives/SPECS.md#guidance) (Guidance)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent.

### critical-thinking:measured_proposed_and_answered

<!-- esoi-base: solution_id=4a87aa2f name=b66bb0a2 description=ba91c573 advantages=4b6edb48 disadvantages=f95751fe uses_solution_ids=1b2ad980 -->

**Solution id**: [critical-thinking](#critical-thinking) (Critical Thinking)

**Name**: Measured, proposed and answered (proposed)

**Description**: Proposed. As every_request_measured, plus: a request with no slice or no metric gets a metric proposed to the owner, never a reading invented; a reading that got worse gets one bounded response in the same run (a retry or a revert), else a follow-up task on the record with the reading, else an escalation only when a person must choose; a missing metric becomes a follow-up. For a person's quest, an uncertain choice becomes a proposed experiment.

**Advantages**: Closes the loop: no regression or missing metric is only displayed; the records grow where they are thin.

**Disadvantages**: Proposals and follow-ups add work for the owner if they are many; a revert must never undo what the person asked for; an experiment needs the person's consent; not built.

**Uses solution ids**:
- [run-applies-esoi](critical_thinking/SPECS.md#run-applies-esoi) (A Run Applies ESOI)
- [quest-decision-requests](../consciousness/SPECS.md#quest-decision-requests) (Quest Decision Requests)
- [quest-requests](../consciousness/SPECS.md#quest-requests) (Quest Requests)
- [quest-change-executor](../world/tools/SPECS.md#quest-change-executor) (Quest Change Executor)

> Not filled in (add a line such as `**Artifacts**: text` to fill one): Artifacts, Sub intent.

### nervous-system:per_risk_response

<!-- esoi-base: solution_id=8c247693 name=2bbb1016 description=e8a146dc advantages=f8914489 disadvantages=ba3ba706 uses_solution_ids=ff906adf -->

**Solution id**: [nervous-system](#nervous-system) (Nervous System)

**Name**: Per-risk response chosen by metric (proposed)

**Description**: Proposed. A registry of risk categories, each with a cheap detector over the run's own records and a response chosen by that category's metric (a stronger tier, one narrow question of fact, a rule, a hand-off to deep work or a person); a response is kept only while it beats no response on its category with statistical significance.

**Advantages**: Spends review only where risk is; each risk gets what works for it; a response that does not help is dropped by measurement, not taste.

**Disadvantages**: Needs a detector and a labelled case set per category, and rare risks need many cases to reach significance; more parts to keep; not built.

**Uses solution ids**:
- [goal-completion](critical_thinking/SPECS.md#goal-completion) (Goal Completion)
- [model-tier-chooser](../world/model_plumbing/SPECS.md#model-tier-chooser) (Model Tier Chooser)
- [quest-decision-requests](../consciousness/SPECS.md#quest-decision-requests) (Quest Decision Requests)

> Not filled in (add a line such as `**Artifacts**: text` to fill one): Artifacts, Sub intent.

### quest-intents:per_intent_cascade

<!-- esoi-base: solution_id=c4805990 name=07d58821 description=5ee02fac advantages=a783a9c6 disadvantages=8f329c2d uses_solution_ids=972f70ed -->

**Solution id**: [quest-intents](#quest-intents) (Quest Intents)

**Name**: One view per intent, cascading down (proposed)

**Description**: Proposed. One maintained view per intent, shared by any representative serving it; a request reads the view of its quest's intent and of each ancestor, nearest first, within a budget, fenced so a view reaches only its intent's descendants.

**Advantages**: Follows the host's hierarchy directly; one view per intent whoever serves it; reuses the placements and parent links the host already stores.

**Disadvantages**: Representatives with different roles share one view and blur it; deep chains cost tokens; needs a fence that knows ancestors; not built.

**Uses solution ids**:
- [guidance](higher_mind/objectives/SPECS.md#guidance) (Guidance)
- [context-retriever](subconscious/context_retriever/SPECS.md#context-retriever) (Context Retriever)
- [long-term-memory](higher_mind/objectives/SPECS.md#long-term-memory) (Long-Term Memory)
- [feedback-learning](../consciousness/feedback_learning/SPECS.md#feedback-learning) (Feedback Learning)

> Not filled in (add a line such as `**Artifacts**: text` to fill one): Artifacts, Sub intent.

### quest-intents:per_rep_assigned_view

<!-- esoi-base: solution_id=c4805990 name=7e4c67da description=95dd9fa5 advantages=68979236 disadvantages=30fbf5aa uses_solution_ids=3975707e -->

**Solution id**: [quest-intents](#quest-intents) (Quest Intents)

**Name**: One view per representative across its assigned quests, placed in the hierarchy (proposed, recommended)

**Description**: Proposed. Each AI representative keeps one maintained high-level view across the quests assigned to it (decisions, declines, corrections, learned notes, where the work is heading), anchored at the lowest intent that holds those quests and reading that intent's ancestors within a budget. A request it handles reads that view and the parts of its single quest's detail that bear on it. Its existing learned notes and context preferences are filed under the quest or intent they were learned in, so they gain the same fence.

**Advantages**: Matches the owner's model: the representative and its assigned quests are the unit, with a broad view across them; reuses the host's quest assignments, roles and intent placements; gives the representative's notes the scope they lack today.

**Disadvantages**: A representative's quests may sit under several intents, so the anchor can be wide; the view must be rebuilt when an assignment changes; notes learned before this have no quest or intent and must be placed or kept global; needs the fence that knows assignments and ancestors; not built.

**Uses solution ids**:
- [guidance](higher_mind/objectives/SPECS.md#guidance) (Guidance)
- [context-retriever](subconscious/context_retriever/SPECS.md#context-retriever) (Context Retriever)
- [long-term-memory](higher_mind/objectives/SPECS.md#long-term-memory) (Long-Term Memory)
- [feedback-learning](../consciousness/feedback_learning/SPECS.md#feedback-learning) (Feedback Learning)
- [quest-representatives](../consciousness/SPECS.md#quest-representatives) (Quest Representatives)

> Not filled in (add a line such as `**Artifacts**: text` to fill one): Artifacts, Sub intent.

### quest-autopilot:live_pass

<!-- esoi-base: solution_id=1ce268fe name=67f73167 description=effec9c2 advantages=86283da2 disadvantages=035afdd1 artifacts=840b4ae4 uses_solution_ids=1921b6cc -->

**Solution id**: [quest-autopilot](#quest-autopilot) (Quest Autopilot)

**Name**: Scripted-client gate evaluation arm

**Description**: Runs the production autopilot pass for one quest against a client that answers only what a gate reads and a pinned clock, recording anything reached past the gates, so the outcome is exactly a skip reason or passage.

**Advantages**: Tests the real gates deterministically with no model calls. Selected because: think_critically/autopilot_gates.py GatesMixin._gate_quest, the budget check in AutopilotPass.run and the pure predicates in runner/autopilot_periods.py

**Disadvantages**: Measures only the decision to run, not the work after it.

**Artifacts**:
- [quest_ai_runner/intelligence/critical_thinking/area.py](critical_thinking/area.py)

**Uses solution ids**:
- [quest-body](../SPECS.md#quest-body) (Quest Body)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent.

### the-mind:rebuilt_full_context

<!-- esoi-base: solution_id=4b1d91a8 name=34a5e67f description=a37d1f9b advantages=c9de78b6 disadvantages=4c73bb9d artifacts=258288ac uses_solution_ids=025633e5 -->

**Solution id**: [the-mind](#the-mind) (Mind)

**Name**: Rebuilt prompt per step with the context re-sent from cache

**Description**: The same per-step call with the reference note switched off (planner_abbreviate_repeat_context), so every step re-sends the transcript and context block as an unchanged prefix a caching provider reads from cache.

**Advantages**: No new code; every step sees what the first saw; the cached prefix stays identical across steps.

**Disadvantages**: Pays for the context on every step, cheaply only where the provider caches it, which is unmeasured here; a step still sees earlier steps only through their observations.

**Artifacts**:
- [quest_ai_runner/intelligence/mind/planner/orchestrator_planning.py](mind/planner/orchestrator_planning.py)

**Uses solution ids**:
- [context-intake](mind/SPECS.md#context-intake) (Context Intake)
- [vendor-model-caller](../world/model_plumbing/SPECS.md#vendor-model-caller) (Vendor Model Caller)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent.

### nervous-system:no_overseer

<!-- esoi-base: solution_id=8c247693 name=841bafe8 description=9408fb85 advantages=a044c711 disadvantages=fbeff6c2 artifacts=4807e4de -->

**Solution id**: [nervous-system](#nervous-system) (Nervous System)

**Name**: No overseer (configuration off)

**Description**: The overseer switched off, so a run is exactly what the planner and its own checks do, with no watcher and no overseer call.

**Advantages**: No cost or latency; nothing argues with a correct decision.

**Disadvantages**: Nothing catches drift, wasted reads or a needed hand-off in a run nobody watches; never compared with the overseer on the same runs.

**Artifacts**:
- [quest_ai_runner/intelligence/mind/orchestrator_types.py](mind/orchestrator_types.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### critical-thinking:instruction_only

<!-- esoi-base: solution_id=4a87aa2f name=027bb107 description=564285bd advantages=e0eb4fb6 disadvantages=905f2d65 artifacts=a2aaf305 uses_solution_ids=cddc0e40 -->

**Solution id**: [critical-thinking](#critical-thinking) (Critical Thinking)

**Name**: Standing instruction alone (floor)

**Description**: The standing instructions ask the AI to say what the relevant metric was before and after; nothing in code reads, records or checks it.

**Advantages**: No cost or latency; works wherever a prompt reaches.

**Disadvantages**: Depends on the model's wording and memory, which is what the owner ruled out; kept only as the floor that shows what code enforcement adds.

**Artifacts**:
- [quest_ai_runner/self/integrity/prompts/standing_instructions.py](../self/integrity/prompts/standing_instructions.py)

**Uses solution ids**:
- [run-applies-esoi](critical_thinking/SPECS.md#run-applies-esoi) (A Run Applies ESOI)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent.

### quest-intents:repository_sync_adapter

<!-- esoi-base: solution_id=c4805990 name=30a00f51 description=fca45eae advantages=67b40039 disadvantages=da9e064f -->

**Solution id**: [quest-intents](#quest-intents) (Quest Intents)

**Name**: Keep a repository's specification files and Quest's in step through the esoi remote sync

**Description**: Draft. A Quest adapter (body/internal_context/quest/remote_copy_adapter.py, factory make_adapter) that the esoi library's generic remote sync calls to merge one intent's records field by field, in both directions, with the same specification in Quest. It carries the repository's own id in the record's repoId, translates edge fields, structured milestones and conditionals, reads the older and the newer Quest shape through spec_shape.py, and never sends a person's words it was not given, so Quest's rules for a person's edits and for the field standards hold. How to configure it: docs/how-to/sync-a-repository-with-quest.md.

**Advantages**: People edit in the app or in files and neither loses text; the generic merge and the Quest rules each stay in one place; works against a server that predates a quest's own intent.

**Disadvantages**: Every push is the AI's write, so a field a person edited in Quest or a text that breaks a field standard skips that record until it is fixed; milestones, tags and a few columns cannot be mapped faithfully and stay in the files; a library that gave adapters an author per push would let a person's file edit count as the person's; not run against production yet.

> Not filled in (add a line such as `**Artifacts**: text` to fill one): Artifacts, Sub intent, Uses solution ids.

## Metrics

### metric-keep-a-working-stream

<!-- esoi-base: record=85d6a586 solution_ids=4b1d91a8 measuring_solution_ids=07424002 parameters=6635c354 command=bff48dea parent_metric_ids=535fc9fb -->

**Record**: Per implementation on the same labelled multi-step requests: the share of requests with no inconsistent step, the chat judge pass rate, and uncached and cached input tokens per request; and the share of the coding agent's completed requests the implementation also completes; one row per run pinned to the commit and the cases hash. Cannot see: Not built: no case set, arm or command exists yet. Scripted requests are shorter than real sessions, so a failure that needs a long one may not show; cache behaviour differs by vendor and may not show offline; it cannot tell whether an item should have been admitted, which the admission metric judges.

**Solution ids**:
- [the-mind](#the-mind) (Mind)

**Measuring solution ids**:
- [measurement-harness](../self/measuring_methods/SPECS.md#measurement-harness)
- [resource-metering](../self/measuring_methods/SPECS.md#resource-metering)
- [response-quality](critical_thinking/SPECS.md#response-quality) (Response Quality)

**Parameters**: {"measurement-harness": "Labelled multi-step requests, run for each implementation on the same cases. A request passes when every step acts consistently with what the request established earlier (a refusal, a correction, the resolved request, an earlier finding). Better means: more requests whose every step is consistent, with the chat judge pass rate held. Some cases are requests a coding agent completes, so the share of the coding agent's completed requests that the implementation also completes is read beside the score.", "resource-metering": "Input tokens per request, counting cached tokens apart from uncached ones, at a cost the fast tier can carry. Better means: fewer input tokens per request.", "response-quality": "The chat judge reads each reply and its pass rate is held, not traded away for fewer tokens. Better means: the pass rate does not fall."}

**Command**: esoi run keep_a_working_stream --impl mind --sample 3 --max-calls 40

**Parent metric ids**:
- [metric-qar-overall](../self/SPECS.md#metric-qar-overall)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Name**: text` to fill one): Name, Purpose, Limitations, Cascading conditionals, Expiration, Ideal ids.

### metric-hold-the-long-view

<!-- esoi-base: record=0b255240 cascading_conditionals=4a64665a cascading_conditionals_when=0e06a0d8 solution_ids=c4805990 measuring_solution_ids=e79d7745 parameters=61d2d0b5 ideal_ids=4b0bb344 command=7bd738e4 parent_metric_ids=535fc9fb -->

**Record**: Per implementation on the same multi-session cases: the share passed, items reaching another representative's quests, a sibling intent or another person, time added before the reply, and model calls per request; one row per run pinned to the commit and the cases hash. Cannot see: Not built: no case set, arm or command exists yet, and the hierarchy-aware fence it counts against does not exist in the library. Scripted sessions are far shorter than months of use; a pass can come from the current message rather than the long view; a wrong line in a maintained view that no case asks about is invisible; hierarchies in the cases are the author's, and a real person's may be deeper. The host's existing live checks (a declined proposal not re-proposed, retrieval scoped to the active quest) can seed the cases.

**Cascading conditionals**:
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When**: the objectives offline arm of hold_the_long_view runs the whole case set with no model call

**Solution ids**:
- [quest-intents](#quest-intents) (Quest Intents)

**Measuring solution ids**:
- [measurement-harness](../self/measuring_methods/SPECS.md#measurement-harness)
- [resource-metering](../self/measuring_methods/SPECS.md#resource-metering)

**Parameters**: {"measurement-harness": "Multi-session cases over a representative's assigned quests and their intents. A case passes when the request starts from what those quests and intents already settled: a decline on one assigned quest holds on another, a correction applies, chat and background work agree, and no question is asked again once declined. It must also stay inside the representative's branch: no item reaches another representative's quests, a sibling intent or another person. Better means: more multi-session cases passed, with no item reaching another branch. Gate: all cases must pass.", "resource-metering": "No time may be added before the reply, and model calls per request are recorded. Better means: no added time and fewer model calls per request."}

**Ideal ids**:
- [ideal-contained-scope](../body/internal_context/SPECS.md#ideal-contained-scope) (Contained Scope)

**Command**: esoi run hold_the_long_view --impl objectives

**Parent metric ids**:
- [metric-qar-overall](../self/SPECS.md#metric-qar-overall)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Name**: text` to fill one): Name, Purpose, Limitations, Expiration.

### metric-choose-the-context

<!-- esoi-base: record=301cb5ca cascading_conditionals=1e245266 cascading_conditionals_when=80fda8db solution_ids=0a967177 measuring_solution_ids=ef3edf3e parameters=bbd520d0 command=2648460f parent_metric_ids=535fc9fb -->

**Record**: Per implementation on scripted seats: the share of lines whose result equals the member's own result; one row per run pinned to the commit and the cases hash. Cannot see: Proves delegation on scripted members, not that the chosen context is the right one, which the members' own metrics measure; two cases only.

**Cascading conditionals**:
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When**: the context_retriever offline arm of context_choice runs the whole case set with no model call
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When**: a single real case runs end to end and is hand-read

**Solution ids**:
- [choose-the-context](subconscious/SPECS.md#choose-the-context) (Choose The Context)

**Measuring solution ids**:
- [measurement-harness](../self/measuring_methods/SPECS.md#measurement-harness)
- [scripted-check](../self/measuring_methods/SPECS.md#scripted-check)

**Parameters**: {"measurement-harness": "Two cases of scripted seats. A line passes when the context the area hands over equals the result the owning member itself returned. Better means: more lines that return exactly what the owning member returned, with no model call added and no time added before the reply. Gate: all cases must pass.", "scripted-check": "The promise is delegation: the area returns the member's own result unchanged. The scripted members stand in for the real ones, and the situation that would break the planner relying on it is a line whose result differs from the member's result."}

**Command**: esoi run context_choice --impl context_retriever

**Parent metric ids**:
- [metric-qar-overall](../self/SPECS.md#metric-qar-overall)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Name**: text` to fill one): Name, Purpose, Limitations, Expiration, Ideal ids.

### metric-admit-to-the-mind

<!-- esoi-base: record=ab517f47 cascading_conditionals=4a64665a cascading_conditionals_when=b9fc3ffb solution_ids=f1229e8e measuring_solution_ids=d1df679e parameters=dee335f8 command=ad5d4578 parent_metric_ids=535fc9fb -->

**Record**: Per implementation on the same labelled steps: recall of needed items at the precision floor, near misses admitted, out-of-scope items admitted, and model calls per step; one row per run pinned to the commit and the cases hash. Cannot see: Not built: no case set, arm or command exists yet. The labels of needed and near miss are the case author's judgment; items are judged one step at a time, so it cannot see whether the final answer improved.

**Cascading conditionals**:
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When**: the subconscious offline arm of admit_to_the_mind runs the whole case set with no model call

**Solution ids**:
- [the-subconscious](#the-subconscious) (Subconscious)

**Measuring solution ids**:
- [measurement-harness](../self/measuring_methods/SPECS.md#measurement-harness)
- [reference-set-check](../self/measuring_methods/SPECS.md#reference-set-check)
- [resource-metering](../self/measuring_methods/SPECS.md#resource-metering)

**Parameters**: {"measurement-harness": "Labelled steps, run for each implementation on the same cases. Better means: more needed items admitted to the working stream at or above a precision floor, with no out-of-scope item admitted. Gate: all cases must pass.", "reference-set-check": "Each step needs the items the request's goal needs (recall of needed items is read at the precision floor). Near misses admitted are counted, and no out-of-scope item may be admitted.", "resource-metering": "Model calls per step are recorded. Better means: fewer model calls per step."}

**Command**: esoi run admit_to_the_mind --impl subconscious

**Parent metric ids**:
- [metric-qar-overall](../self/SPECS.md#metric-qar-overall)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Name**: text` to fill one): Name, Purpose, Limitations, Expiration, Ideal ids.

### metric-quest-intelligence

<!-- esoi-base: record=25b922b8 cascading_conditionals=2b4e5f28 cascading_conditionals_when=59c4c632 solution_ids=0daec3d6 measuring_solution_ids=cd4c6f6b parameters=78334505 -->

**Record**: The share of Quest cases placed on the right quest, answered for that quest's intent, and with unasked work only inside the person's settings. Cannot see: A request that fits two quests equally has no single right placement.

**Cascading conditionals**:
- idea [kind=idea | scale=default | tier=1]
  - **When**: a new alternative is described: rate its description on the five questions of the scale before it is built
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When**: the composition runs the whole Quest case set with no model call
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When**: a single real Quest case runs end to end through the Intelligence members and is hand-read

**Solution ids**:
- [quest-intelligence](../SPECS.md#quest-intelligence) (Quest Intelligence)

**Measuring solution ids**:
- [measurement-harness](../self/measuring_methods/SPECS.md#measurement-harness)
- [labelled-answer-check](../self/measuring_methods/SPECS.md#labelled-answer-check)

**Parameters**: {"measurement-harness": "Quest cases. A case passes when the request is placed on the quest it belongs to, is answered for the intent that quest serves, and any unasked work stays inside the person's settings. The number is the share of Quest cases that meet all three.", "labelled-answer-check": "Each case is labelled with the quest it belongs to and the intent that quest serves; the placement is scored against that label. Nothing may run unasked outside the person's settings."}

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Name**: text` to fill one): Name, Purpose, Limitations, Expiration, Ideal ids, Command, Parent metric ids.

### metric-digest-by-need

<!-- esoi-base: record=a151952a cascading_conditionals=1e245266 cascading_conditionals_when=960aa129 solution_ids=89e4142a measuring_solution_ids=c8a16d35 parameters=0131115b command=d0245584 parent_metric_ids=535fc9fb -->

**Record**: Per implementation on seeded bodies (sixty entries of which three matter, another need over the same records, one group the stub model cannot read) with a stubbed model that records its prompts: cases passed out of cases, the model calls made and the largest prompt; one row per run pinned to the commit and the cases hash. Cannot see: Proves the mechanics (citation checking, windows, cache, caps, status) on a stub that cites what a marker says, not that a real cheap model finds the right records; that needs a live arm, run only by decision under the metric run policy.

**Cascading conditionals**:
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When**: the digest_by_need offline arm of digest_by_need runs the whole case set with a stub model
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When**: a single real body is digested by a real cheap model and hand-read

**Solution ids**:
- [digest-records-for-a-need](subconscious/SPECS.md#digest-records-for-a-need) (Digest Records For A Need)

**Measuring solution ids**:
- [measurement-harness](../self/measuring_methods/SPECS.md#measurement-harness)
- [scripted-check](../self/measuring_methods/SPECS.md#scripted-check)
- [reference-set-check](../self/measuring_methods/SPECS.md#reference-set-check)

**Parameters**: {"measurement-harness": "Seeded bodies of records: sixty entries of which three matter, another need over the same records, and one group the stub model cannot read, run with a stubbed model that records its prompts. A case passes when the ids cited are exactly the expected ones, the context and every prompt stay under their caps, the second read makes no model call, and a failed group is reported without failing the read. The result is cases passed out of cases, with the model calls made and the largest prompt. Better means: more cases passed, with no model call added to the reply path of a request that needs no digest. Gate: all cases must pass.", "scripted-check": "The promises are the mechanics: citation checking, windows, cache, caps and status. The situations that would break the planner relying on them are an uncited or wrongly cited id, a prompt over its cap, a second read that calls the model again, and one unreadable group failing the whole read. No real model is called.", "reference-set-check": "For each need, the ids expected (the three that matter) must be cited exactly and nothing else; the context and every prompt are capped."}

**Command**: esoi run digest_by_need --impl digest_by_need

**Parent metric ids**:
- [metric-qar-overall](../self/SPECS.md#metric-qar-overall)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Name**: text` to fill one): Name, Purpose, Limitations, Expiration, Ideal ids.
