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

<!-- esoi-base: name=78ea5ef3 vision_statement=76d23385 opportunities=7b810113 solution_coherence=cc8ed60b implements=0daec3d6 artifacts=8cfb3b69 disadvantages=f4a26930 advantages=f720d875 description=fc4818ff -->

**Name:** Intelligence

**Vision statement:** Each request is understood against what the person is working toward.

**Opportunities:** Which request deserves which handling changes as models and the person's intents change, so each part of handling a request is a swappable solution with its own measure.

**Solution coherence:** Intelligence turns one request into a response. Quest Intents says which of the person's quests the request serves and what the work is for, and in what order its goals come, each period goal being one milestone of a solution. Subconscious prepares what the request needs before it is asked for. Mind thinks the request through step by step. Nervous System watches the run and brings in a person only where only a person can decide. Critical Thinking holds the work to the measure that serves the person's goals, and hands work nobody asked for to Quest Autopilot, which starts it only when the person allows. Quest Autopilot asks Proactivity what standing work is due, from the schedule a quest states and the events Quest reports.

**Implements:** [quest-intelligence](../SPECS.md#quest-intelligence) (Answer for what the person is working toward)

**Artifacts:**
- [quest_ai_runner/intelligence/flow.py](flow.py)

**Disadvantages:** Each line only hands a request to its member, so it adds a hop and no logic of its own.

**Advantages:** One handle reads a request against the person's intents, chooses its context, thinks it through and measures the work.

**Description:** A request read against the person's intents, its context chosen, thought through and held to a measure.

> Not filled in (add a line such as `**Solution diagram:** text` to fill one): Solution diagram, Definitions.

> **Definitions inherited from the intents above** (generated)
>
> - **Hub** ([defined in Quest AI Runner](../../esoi/SPECS.md#quest-ai-runner)): The AI Hub of Hubs, the shared library that does the thinking any product could use: choosing what to read, planning, calling AI models, checking the work and learning from corrections.
> - **Quest** ([defined in Quest AI Runner](../../esoi/SPECS.md#quest-ai-runner)): The app where a person keeps what they are working toward, with its goals, habits, notes and tasks.
> - **A quest** ([defined in Quest AI Runner](../../esoi/SPECS.md#quest-ai-runner)): One thing a person is working toward in Quest, with everything recorded about it.
> - **Representative** ([defined in Quest AI Runner](../../esoi/SPECS.md#quest-ai-runner)): The AI character that answers for a person or a team in Quest.

## Problems

### prob-quest-answer-not-tied-to-my-goal

<!-- esoi-base: name=21c175ba description=340e39ef who_has_it=ed419b5a significance=b8c8486d impediment=1213a45b workarounds=ee725e5a solution_ids=c4805990 ideal_ids=b9a8bd55 parent_problem_ids=ba819c74 -->

**Name:** Answers Not Tied To The Person's Goal

**Description:** Asked how Quest could help, what a feature is for, or whether it is worth it, Quest AI can answer with a list of everything Quest has, or with a generic description, instead of the few features that fit this person's goal and circumstance, or it can assume a circumstance the person did not give.

**Who has it:** People new to Quest, including visitors on the free plan, who describe a goal in a sentence and want to know what Quest would do for them.

**Significance:** These questions help decide whether a person starts using Quest. A reply that leaves them to work out which features matter, or that describes a life they do not have, reads as a brochure and is easy to ignore.

**Impediment:** The fit needs the goal and circumstance from the message, the features from the documentation, and the judgment to leave out what does not help; a vague goal needs a question first, and a long list looks thorough, so padding is easy and is what a model often writes.

**Workarounds:** A feature list written from the documentation, a guide page that lists the questions to ask back for a vague goal, and end-to-end cases that require the reply to name the person's own goal and circumstance and to invent no feature.

**Solution ids:**
- [quest-intents](#quest-intents) (Work from the person's quests)

**Ideal ids:**
- [ideal-quest-answer-fits-my-goal](#ideal-quest-answer-fits-my-goal) (Goal-Fitted Answer)

**Parent problem ids:**
- [prob-app-help-unreliable](../../esoi/transitional-hub-parts/SPECS.md#prob-app-help-unreliable) (Unreliable Help With The App)

> Not filled in (add a line such as `**Context:** text` to fill one): Context, Constraints.

### prob-work-misses-its-why

<!-- esoi-base: name=f675c210 description=f94f577e who_has_it=74cc686b significance=bc0d134d impediment=a0e40984 workarounds=cabec46a solution_ids=7ce14e49 ideal_ids=ac4a9e9e parent_problem_ids=4421a273 -->

**Name:** Work Cut Off From Its Purpose

**Description:** Replies, experiments and finished work are chosen and judged from the quest alone, not from the top intent and metrics the quest serves, so effort can drift from what the person cares about most and gaps under an intent can go unnoticed.

**Who has it:** Anyone with top intents above their quests, and maintainers iterating on a repository's solutions.

**Significance:** The work done can differ from the work that matters, and the person is not told when an ideal has no solution, a solution has no quest or a metric has no data.

**Impediment:** The purpose lives in a specification that no prompt used to read, and adding it naively inflates every prompt and charges users who have no intents.

**Workarounds:** Life intents specifications, written but read by little that does work; generic standing instructions in deep runs.

**Solution ids:**
- [quest-intents](#quest-intents) (Work from the person's quests)
- [quest-intelligence](../SPECS.md#quest-intelligence) (Answer for what the person is working toward)
- [use-what-the-person-already-has](#use-what-the-person-already-has) (Use what the person already has)

**Ideal ids:**
- [ideal-purposeful-work](#ideal-purposeful-work) (Purposeful Work)

**Parent problem ids:**
- [QP2](../body/SPECS.md#qp2) (Help That Does Not Know The Person)

> Not filled in (add a line such as `**Context:** text` to fill one): Context, Constraints.

## Ideals

### ideal-purposeful-work

<!-- esoi-base: name=8b96df5f principle=50970e99 state_description=a967c629 hints_of_measurement=dd5ddc18 problem_ids=6155456e solution_ids=7ce14e49 parent_ideal_ids=4b361c2b -->

**Name:** Purposeful Work

**Principle:** Every piece of work names the ideal or gap it serves and is judged by that intent's metric.

**State description:** The AI's choice of what to do next reads like the person's own priorities, a gap under an intent is named by its exact text, and finished work leaves its solution's specification better than it found it.

**Hints of measurement:** Intent-grounded pass rate; first-pass done rate on tasks that carry a slice; zero extra tokens for a person with no intents.

**Problem ids:**
- [prob-work-misses-its-why](#prob-work-misses-its-why) (Work Cut Off From Its Purpose)

**Solution ids:**
- [quest-intents](#quest-intents) (Work from the person's quests)
- [quest-intelligence](../SPECS.md#quest-intelligence) (Answer for what the person is working toward)
- [use-what-the-person-already-has](#use-what-the-person-already-has) (Use what the person already has)

**Parent ideal ids:**
- [QI2](../body/SPECS.md#qi2) (Personally Grounded Help)

### ideal-quest-answer-fits-my-goal

<!-- esoi-base: name=66b30150 principle=ef3bab4e state_description=bb55e659 hints_of_measurement=18ea73ac problem_ids=dc13344c solution_ids=c4805990 parent_ideal_ids=11a2e27c -->

**Name:** Goal-Fitted Answer

**Principle:** When a person asks what Quest can do for them, the answer picks the few features that fit their own goal and circumstance and says why each helps, instead of listing everything.

**State description:** A nurse on shifting night shifts who wants to run a half marathon is told which two to four features suit that goal and that schedule, in plain words. A person who gives only a vague goal is asked one or two specific questions first, and nothing is assumed about their circumstance.

**Hints of measurement:** On Quest questions the reply names the person's own goal and circumstance, ties at least one real feature from the documentation to them, invents no feature and assumes no circumstance the person did not give, and a vague goal gets a question back; checked on labelled cases by the answer-end-to-end check, with a yes or no rubric for a judge read beside it.

**Problem ids:**
- [prob-quest-answer-not-tied-to-my-goal](#prob-quest-answer-not-tied-to-my-goal) (Answers Not Tied To The Person's Goal)

**Solution ids:**
- [quest-intents](#quest-intents) (Work from the person's quests)

**Parent ideal ids:**
- [ideal-self-explaining-app](subconscious/context_retriever/SPECS.md#ideal-self-explaining-app) (Self-Explaining App)

### ideal-permitted-timing

<!-- esoi-base: name=20bd8a6c principle=ea7ba2ef state_description=4f4a37f0 hints_of_measurement=7fd2d891 problem_ids=b4b31daf solution_ids=00f4d975 -->

**Name:** Permitted Timing

**Principle:** Background work happens exactly when the person's settings allow and never otherwise.

**State description:** A quest is worked when budget, cadence, a run-now request, a trigger and the roster all allow it, and not on any day or past any budget the person set.

**Hints of measurement:** Scripted settings and clocks give the expected run or no-run decision for every combination.

**Problem ids:**
- [prob-autopilot-works-when-unwanted](../../esoi/run-and-cost-declaration/SPECS.md#prob-autopilot-works-when-unwanted) (Unwanted Background Work)

**Solution ids:**
- [quest-autopilot](../../esoi/run-and-cost-declaration/SPECS.md#quest-autopilot) (Run Quest work unasked when allowed)
- [quest-intelligence](../SPECS.md#quest-intelligence) (Answer for what the person is working toward)

> Not filled in (add a line such as `**Parent ideal ids:** text` to fill one): Parent ideal ids.

## Solutions

> **Solutions of this intent at a glance** (generated)
>
> - [prepare-information-for-the-mind](#prepare-information-for-the-mind) Chosen now: [Subconscious](subconscious/SPECS.md#subconscious) (it is the one selected and it leads the metric, 4 of 9 cases).
> - [plan-and-respond-to-a-request](#plan-and-respond-to-a-request) Chosen now: `one_record` (it is the one selected). The metric's leader is [Rebuilt Prompt per Step with the Context Re-Sent from Cache](#plan-and-respond-to-a-requestrebuilt_full_context).
> - [think-critically-about-a-request](#think-critically-about-a-request) Chosen now: [Critical Thinking](critical_thinking/SPECS.md#critical_thinking) (it is the one selected and the metric determines it best, 4 of 12 cases).
> - [signal-risks-before-risky-steps](#signal-risks-before-risky-steps) Chosen now: [No-Judgement Digest Probe](#signal-risks-before-risky-stepsdigest_probe) (it leads the metric, 16 of 16 cases).
> - [start-standing-work-when-due](#start-standing-work-when-due) No implementation is selected yet.
> - [quest-intents](#quest-intents): Hold the quests and their intents as the view each representative acts from, and frame work with the intent behind it. The goals under an intent are of three levels, each ordered by the hub's Prioritization (Quest's arm calls the hub's and adds only Quest's rules): a solution's milestones (the hub's concept), a quest's period goals (each for a particular solution or strategy on the quest) and the day's goals, which are tasks. One to one: a period goal is a milestone of the solution it is for, linked by Quest's spec_solution_id (a goal's spec_metric_id and metric_target_value are optional, so a goal with no metric value is still a milestone); its order is its milestone's, with no ranking of its own. A goal that names no solution yet is asked about once, never given a second milestone; the day's tasks sit under the period goal they serve. Chosen now: [Quest Intents](higher_mind/objectives/SPECS.md#objectives) (it is the one selected and it leads the metric, 13 of 15 cases).
> - [use-what-the-person-already-has](#use-what-the-person-already-has): Look at a ranked few of the solutions in the person's own projects before proposing a new one, and let one call say that none fits. Chosen now: [Ranked Few, Then One Call](#use-what-the-person-already-hasranked_then_one_call) (it is the one selected).

### prepare-information-for-the-mind

<!-- esoi-base: name=dee86087 tags=98f47878 outputs=e292d3f8 metric_ids=5eac7e06 implementations=1b0e3e2d interface_name=1a7a4d08 selected=34b6619f adopts=b828732e -->

> Chosen now: [Subconscious](subconscious/SPECS.md#subconscious) (it is the one selected and it leads the metric, 4 of 9 cases).

**Name:** Prepare information for the Mind

**Approach:**

**Purpose:**

**Description:**

**Measures of success:**

**Milestones:**

**Tags:** [{"tag": "private-data", "risk_ids": []}]

**Outputs:** ready_context (the cards and files a request needs, ready before it is asked for)

**Metric ids:**
- [metric-admit-to-the-mind](#metric-for-prepare-information-for-the-mind)

**Implementations:**
- [goal_judge](#prepare-information-for-the-mindgoal_judge) (Small-Model Judge of Every Candidate (Proposed))
- [score_thresholds](#prepare-information-for-the-mindscore_thresholds) (Score Thresholds per Source (Proposed))
- [thresholds_then_judge](#prepare-information-for-the-mindthresholds_then_judge) (Thresholds with a Judge on the Borderline (Proposed))
- [outcome_precedents](#prepare-information-for-the-mindoutcome_precedents) (Outcome Precedents Surfaced at Admission (Proposed))
- [subconscious](subconscious/SPECS.md#subconscious) (Subconscious)

**Interface name:** CardRecall

**Selected:** [subconscious](subconscious/SPECS.md#subconscious) (Subconscious)

**Adopts:** @hub/prepare-information-for-the-mind

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Out of scope:** text` to fill one): Out of scope, Limitations, Knowledge, Parameters, Inputs, Effects, Usage notes, Application question, Specializes, Problem ids, Ideal ids, Authoritative metric id, Selected by.

### plan-and-respond-to-a-request

<!-- esoi-base: name=2cdd3b21 metric_ids=3dfed14b implementations=2257fe20 interface_name=808dd926 selected=e0830839 adopts=f99217d8 selected_by=1f9fb3f1 -->

> Chosen now: `one_record` (it is the one selected). The metric's leader is [Rebuilt Prompt per Step with the Context Re-Sent from Cache](#plan-and-respond-to-a-requestrebuilt_full_context).
> - Ruled out: Carried Message Stream per Request (Proposed), because: The old request loop is removed and the hub's request flow answers every turn and task. Last commit holding this code: fadee15a21e828bd4f9692a5184be5aca2207b3a
> - Ruled out: Carried Stream with Compaction (Proposed), because: The old request loop is removed and the hub's request flow answers every turn and task. Last commit holding this code: fadee15a21e828bd4f9692a5184be5aca2207b3a
> - Ruled out: Rebuilt Prompt per Step with the Context Re-Sent from Cache, because: The old request loop is removed and the hub's request flow answers every turn and task. Last commit holding this code: fadee15a21e828bd4f9692a5184be5aca2207b3a

**Name:** Plan and respond to a request

**Approach:**

**Purpose:**

**Description:**

**Measures of success:**

**Milestones:**

**Metric ids:**
- [metric-keep-a-working-stream](#metric-for-plan-and-respond-to-a-request)

**Implementations:**
- one_record
- [rebuilt_full_context](#plan-and-respond-to-a-requestrebuilt_full_context) (Rebuilt Prompt per Step with the Context Re-Sent from Cache)
- [append_only_stream](#plan-and-respond-to-a-requestappend_only_stream) (Carried Message Stream per Request (Proposed))
- [stream_with_compaction](#plan-and-respond-to-a-requeststream_with_compaction) (Carried Stream with Compaction (Proposed))

**Interface name:** StepReasoning

**Selected:** one_record

**Adopts:** @hub/plan-and-respond-to-a-request

**Selected by:** chosen 2026-12-25 by Joshua, written down by an AI agent: The hub's request flow is the only way a request is answered: it scored 30 of 30 where the old loop scored 16 to 18 on the same requests

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Out of scope:** text` to fill one): Out of scope, Limitations, Knowledge, Tags, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Specializes, Problem ids, Ideal ids, Authoritative metric id.

### think-critically-about-a-request

<!-- esoi-base: name=871fb43d tags=3619981d metric_ids=bcf2d507 implementations=07333c6e interface_name=32094883 selected=cc4f3c74 adopts=3771314c -->

> Chosen now: [Critical Thinking](critical_thinking/SPECS.md#critical_thinking) (it is the one selected and the metric determines it best, 4 of 12 cases).
> - Ruled out: Every Request Measured by Code (Built, Not Selected), because: The old request loop is removed and the hub's request flow answers every turn and task. Last commit holding this code: fadee15a21e828bd4f9692a5184be5aca2207b3a

**Name:** Think critically about a request

**Approach:**

**Purpose:**

**Description:**

**Measures of success:**

**Milestones:**

**Tags:** [{"tag": "unattended", "risk_ids": []}]

**Metric ids:**
- [metric-think-critically](../SPECS.md#metric-for-think-critically-about-a-request)

**Implementations:**
- [every_request_measured](#think-critically-about-a-requestevery_request_measured) (Every Request Measured by Code (Built, Not Selected))
- [measured_proposed_and_answered](#think-critically-about-a-requestmeasured_proposed_and_answered) (Measured, Proposed and Answered (Proposed))
- [critical_thinking](critical_thinking/SPECS.md#critical_thinking) (Critical Thinking)
- [instruction_only](#think-critically-about-a-requestinstruction_only) (Standing Instruction Alone (Floor))

**Interface name:** MetricHolding

**Selected:** [critical_thinking](critical_thinking/SPECS.md#critical_thinking) (Critical Thinking)

**Adopts:** @hub/think-critically-about-a-request

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Out of scope:** text` to fill one): Out of scope, Limitations, Knowledge, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Specializes, Problem ids, Ideal ids, Authoritative metric id, Selected by.

### signal-risks-before-risky-steps

<!-- esoi-base: name=b7ef2a1e tags=3619981d metric_ids=fc148c94 implementations=7d347c7c interface_name=3e6cc7ca adopts=99713b0b -->

> Chosen now: [No-Judgement Digest Probe](#signal-risks-before-risky-stepsdigest_probe) (it leads the metric, 16 of 16 cases).
> - Ruled out: No-Judgement Digest Probe, because: The old request loop is removed and the hub's request flow answers every turn and task. Last commit holding this code: fadee15a21e828bd4f9692a5184be5aca2207b3a
> - Ruled out: Live Overseer Model Arm, because: The old request loop is removed and the hub's request flow answers every turn and task. Last commit holding this code: fadee15a21e828bd4f9692a5184be5aca2207b3a
> - Ruled out: Digest-Driven Overseer, because: The old request loop is removed and the hub's request flow answers every turn and task. Last commit holding this code: fadee15a21e828bd4f9692a5184be5aca2207b3a

**Name:** Signal risks before risky steps

**Approach:**

**Purpose:**

**Description:**

**Measures of success:**

**Milestones:**

**Tags:** [{"tag": "unattended", "risk_ids": []}]

**Metric ids:**
- [metric-watch-a-run](../../esoi/SPECS.md#metric-for-signal-risks-before-risky-steps)

**Implementations:**
- [fact_questions](#signal-risks-before-risky-stepsfact_questions) (Overseer That Asks Questions of Fact (Proposed))
- [per_risk_response](#signal-risks-before-risky-stepsper_risk_response) (Per-Risk Response Chosen by Metric (Proposed))
- [digest_probe](#signal-risks-before-risky-stepsdigest_probe) (No-Judgement Digest Probe)
- [live_model](#signal-risks-before-risky-stepslive_model) (Live Overseer Model Arm)
- [overseer](nervous_system/SPECS.md#signal-risks-before-risky-stepsoverseer) (Digest-Driven Overseer)
- [no_overseer](#signal-risks-before-risky-stepsno_overseer) (No Overseer (Configuration Off))

**Interface name:** RunWatching

**Adopts:** @hub/signal-risks-before-risky-steps

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Out of scope:** text` to fill one): Out of scope, Limitations, Knowledge, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Specializes, Problem ids, Ideal ids, Selected, Authoritative metric id, Selected by.

### start-standing-work-when-due

<!-- esoi-base: name=cb3ebf22 outputs=984a35bd interface_name=bc82f7f1 adopts=d88c0ccc -->

> No implementation is selected yet.

**Name:** Start standing work when due

**Approach:**

**Purpose:**

**Description:**

**Measures of success:**

**Milestones:**

**Outputs:** due_triggers (the triggers that are due now, each with why it is due)

**Interface name:** Proactive

**Adopts:** @hub/start-standing-work-when-due

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Out of scope:** text` to fill one): Out of scope, Limitations, Knowledge, Tags, Parameters, Inputs, Effects, Usage notes, Application question, Specializes, Problem ids, Ideal ids, Metric ids, Implementations, Selected, Authoritative metric id, Selected by.

### quest-intents

<!-- esoi-base: name=c5a57229 approach=ca7cd5ee purpose=906cabea description=ea39d17c out_of_scope=e4ce97ac measures_of_success=dafc5fbd milestones=e7dd3af7 knowledge=1ff3a6c0 tags=98f47878 parameters=a38108e2 inputs=b6ab1f5a outputs=bf25e13c effects=aa86f6e8 usage_notes=a7b38427 application_question=e7d564fc problem_ids=07cb1b64 ideal_ids=2ed6c94b metric_ids=580ab68f implementations=fee4dbf0 interface_name=daf4769f selected=ea2e8f19 authoritative_metric_id=580ab68f milestones_sentence=67dfb5b9 -->

> Chosen now: [Quest Intents](higher_mind/objectives/SPECS.md#objectives) (it is the one selected and it leads the metric, 13 of 15 cases).

**Name:** Work from the person's quests

**Approach:** Hold the quests and their intents as the view each representative acts from, and frame work with the intent behind it. The goals under an intent are of three levels, each ordered by the hub's Prioritization (Quest's arm calls the hub's and adds only Quest's rules): a solution's milestones (the hub's concept), a quest's period goals (each for a particular solution or strategy on the quest) and the day's goals, which are tasks. One to one: a period goal is a milestone of the solution it is for, linked by Quest's spec_solution_id (a goal's spec_metric_id and metric_target_value are optional, so a goal with no metric value is still a milestone); its order is its milestone's, with no ranking of its own. A goal that names no solution yet is asked about once, never given a second milestone; the day's tasks sit under the period goal they serve.

**Purpose:** Make the AI work from the person's quests.

**Description:** The person's quests as the standing view of what they are working toward, used to say what the work is for.

**Out of scope:** Which representative holds a quest (Quest Representatives); remembering conversations (Long-Term Memory); moving the intent forward (Intent Evolution); which quest a message belongs to (Place On A Quest).

**Measures of success:** One balanced number over carry-through across a representative's quests and intent grounding cases.

**Milestones:**
- top-intent-grounding [metric=metric-hold-the-long-view@tier-2]
  - **Sentence:** Top-intent grounding is scored on labelled cases from quest-backend.

**Knowledge:** Owner feedback, said once (2026-10-29): work is grouped into fewer milestones of a week or longer, and small steps stay tasks or quest notes, not one week goal per task;Mirrors the hub's container with a flow of QAR's own, so it goes when the hub's flow replaces it and is not polished until then (Joshua, 2026-12-24)

**Tags:** [{"tag": "private-data", "risk_ids": []}]

**Parameters:** held_quests (the quests a representative holds)

**Inputs:** quest_and_message (a quest and a message)

**Outputs:** intent_frame (the intent frame for the work)

**Effects:** reads (reads of quests and conversation notes)

**Usage notes:** Reached by the flow before context is chosen.

**Application question:** What quests should your assistant hold and work from?

**Problem ids:**
- [prob-work-misses-its-why](#prob-work-misses-its-why) (Work Cut Off From Its Purpose)
- [prob-quest-answer-not-tied-to-my-goal](#prob-quest-answer-not-tied-to-my-goal) (Answers Not Tied To The Person's Goal)

**Ideal ids:**
- [ideal-purposeful-work](#ideal-purposeful-work) (Purposeful Work)
- [ideal-quest-answer-fits-my-goal](#ideal-quest-answer-fits-my-goal) (Goal-Fitted Answer)

**Metric ids:**
- [metric-hold-the-long-view](#metric-for-work-from-the-persons-quests)

**Implementations:**
- [per_quest_note](#quest-intentsper_quest_note) (Maintained View per Quest Only (Proposed))
- [periodic_reflection](#quest-intentsperiodic_reflection) (Periodic Reflection on the Best Tier (Proposed))
- [per_intent_cascade](#quest-intentsper_intent_cascade) (One View per Intent, Cascading Down (Proposed))
- [per_rep_assigned_view](#quest-intentsper_rep_assigned_view) (One View per Representative Across Its Assigned Quests, Placed in the Hierarc...)
- [objectives](higher_mind/objectives/SPECS.md#objectives) (Quest Intents)
- [repository_sync_adapter](#quest-intentsrepository_sync_adapter) (Keep a Repository's Specification Files and Quest's in Step Through the Esoi...)

**Interface name:** IntentHolding

**Selected:** [objectives](higher_mind/objectives/SPECS.md#objectives) (Quest Intents)

**Authoritative metric id:** [metric-hold-the-long-view](#metric-for-work-from-the-persons-quests)

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Limitations:** text` to fill one): Limitations, Specializes, Adopts, Selected by.

### use-what-the-person-already-has

<!-- esoi-base: name=651b1d50 approach=9f422a5e purpose=840deff3 description=6b17bc71 out_of_scope=d9903ed5 measures_of_success=679d15c0 milestones=6cfd8b44 knowledge=95a75712 parameters=903ea500 inputs=d4b71d82 outputs=265e6347 effects=b05421d4 usage_notes=8663a2c7 problem_ids=6155456e ideal_ids=ac4a9e9e metric_ids=bc42d0e9 implementations=e27d0643 selected=e27d0643 authoritative_metric_id=bc42d0e9 milestones_sentence=b0755cf6 -->

> Chosen now: [Ranked Few, Then One Call](#use-what-the-person-already-hasranked_then_one_call) (it is the one selected).

**Name:** Use what the person already has

**Approach:** Look at a ranked few of the solutions in the person's own projects before proposing a new one, and let one call say that none fits.

**Purpose:** Keep an answer or a piece of work from building a second time what the person already has in one of their own projects.

**Description:** When none of a quest's own solutions is about the request, or the folder a worker is in holds none, the runner asks its host for the solutions of the person's local projects most like it, gives the first few to one fast call and names the one it picks, with its project, metric and the date it was read, in the reply or the brief. Nothing new is then offered to keep. With no local project no call is made, and a failed look is none.

**Out of scope:** Ranking the solutions and holding the indexes (the host does both), a quest's own solutions, and writing to another project.

**Measures of success:** On requests over real projects, the share where the right solution is named, or none when none fits.

**Milestones:**
- names-what-exists [metric=metric-use-what-the-person-already-has@tier-4]
  - **Sentence:** On the thirty requests over six real projects, the right local solution is named, or none when none fits.

**Knowledge:** A missed solution is a skipped consideration, so recall counts most; a precision floor keeps the fan-out of passes affordable (best guess);Lexical matching misses a request that shares no word with any record, which is where a model arm earns its cost (best guess)

**Parameters:** None.

**Inputs:**
- request (the person's words)
- source (the host's ranked read of the person's local solutions)
- ask (the fast model call)

**Outputs:** found (the solution the request is for, or none)

**Effects:** model_call (one fast call when there is something to choose from)

**Usage notes:** `local_solution(request, source, ask)`. A lane fills `OrchestratorConfig.local_solutions` from its Quest client; the Quest server gives its own.

**Problem ids:**
- [prob-work-misses-its-why](#prob-work-misses-its-why) (Work Cut Off From Its Purpose)

**Ideal ids:**
- [ideal-purposeful-work](#ideal-purposeful-work) (Purposeful Work)

**Metric ids:**
- [metric-use-what-the-person-already-has](#metric-for-use-what-the-person-already-has)

**Implementations:**
- [ranked_then_one_call](#use-what-the-person-already-hasranked_then_one_call) (Ranked Few, Then One Call)

**Selected:** [ranked_then_one_call](#use-what-the-person-already-hasranked_then_one_call) (Ranked Few, Then One Call)

**Authoritative metric id:** [metric-use-what-the-person-already-has](#metric-for-use-what-the-person-already-has)

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Limitations:** text` to fill one): Limitations, Tags, Application question, Specializes, Interface name, Adopts, Selected by.

## Implementations

### plan-and-respond-to-a-request:append_only_stream

<!-- esoi-base: name=23fba457 description=9bacfc3c advantages=982e32eb disadvantages=82bec635 solution_id=1796ac8f uses_solution_ids=cdfddd79 archived=52c5216b -->

**Name:** Carried Message Stream per Request (Proposed)

**Description:** Proposed. One message list per request: the first step's prompt opens it, each step adds its decision and the observations admitted to it, and the provider's prefix cache covers everything before the newest step, as a coding agent's session does.

**Advantages:** Closest to the session that makes a coding agent reliable; each step sees every earlier step's reasoning; cache reads keep the repeat cost low.

**Disadvantages:** Grows with every step; a wrong item stays for the rest of the request; needs a many-message plan call on every provider, including those that render the tool schema into the prompt; not built.

**Solution id:** [plan-and-respond-to-a-request](#plan-and-respond-to-a-request) (Plan and respond to a request)

**Uses solution ids:**
- [prepare-information-for-the-mind](#prepare-information-for-the-mind) (Prepare information for the Mind)
- [call-a-vendors-model](../world/model_plumbing/SPECS.md#call-a-vendors-model) (Call a vendor's model)

**Archived:** 2026-12-25: retired; The old request loop is removed and the hub's request flow answers every turn and task. Last commit holding this code: fadee15a21e828bd4f9692a5184be5aca2207b3a

> Not filled in (add a line such as `**Artifacts:** text` to fill one): Artifacts, Sub intent.

### plan-and-respond-to-a-request:stream_with_compaction

<!-- esoi-base: name=401f8bf7 description=cd8f3800 advantages=1024dc8c disadvantages=d97f6dd9 solution_id=1796ac8f uses_solution_ids=cdfddd79 archived=52c5216b -->

**Name:** Carried Stream with Compaction (Proposed)

**Description:** Proposed. The carried stream, compacted to a summary of its settled part when it passes a budget, keeping refusals, corrections and the resolved request word for word.

**Advantages:** Bounded cost on long requests while keeping a stream's continuity.

**Disadvantages:** Each compaction can drop a detail a later step needs and costs a model call; the compaction rule is one more thing to measure; not built.

**Solution id:** [plan-and-respond-to-a-request](#plan-and-respond-to-a-request) (Plan and respond to a request)

**Uses solution ids:**
- [prepare-information-for-the-mind](#prepare-information-for-the-mind) (Prepare information for the Mind)
- [call-a-vendors-model](../world/model_plumbing/SPECS.md#call-a-vendors-model) (Call a vendor's model)

**Archived:** 2026-12-25: retired; The old request loop is removed and the hub's request flow answers every turn and task. Last commit holding this code: fadee15a21e828bd4f9692a5184be5aca2207b3a

> Not filled in (add a line such as `**Artifacts:** text` to fill one): Artifacts, Sub intent.

### prepare-information-for-the-mind:goal_judge

<!-- esoi-base: name=0d19c398 description=f17e39a4 advantages=2050547e disadvantages=163bb0e3 solution_id=430c9acd uses_solution_ids=1c39244b -->

**Name:** Small-Model Judge of Every Candidate (Proposed)

**Description:** Proposed. Every candidate item is judged by a small model against the goal condition before it is admitted.

**Advantages:** Understands relevance and near misses; gives a reason per item.

**Disadvantages:** At least one model call per step and its latency on the fast path; not built.

**Solution id:** [prepare-information-for-the-mind](#prepare-information-for-the-mind) (Prepare information for the Mind)

**Uses solution ids:**
- [check-goal-completion](critical_thinking/SPECS.md#check-goal-completion) (Check goal completion)
- [retrieve-context-within-a-token-budget](subconscious/context_retriever/SPECS.md#retrieve-context-within-a-token-budget) (Retrieve context within a token budget)

> Not filled in (add a line such as `**Artifacts:** text` to fill one): Artifacts, Sub intent, Archived.

### prepare-information-for-the-mind:score_thresholds

<!-- esoi-base: name=4f3abeb9 description=4c9906c4 advantages=171e9fb6 disadvantages=2052c447 solution_id=430c9acd -->

**Name:** Score Thresholds per Source (Proposed)

**Description:** Proposed. Retrieval scores and the item's source decide admission with fixed thresholds, with no model call.

**Advantages:** Free, fast and deterministic.

**Disadvantages:** Scores do not know the goal, so near misses with high word overlap get through; not built.

**Solution id:** [prepare-information-for-the-mind](#prepare-information-for-the-mind) (Prepare information for the Mind)

> Not filled in (add a line such as `**Artifacts:** text` to fill one): Artifacts, Sub intent, Uses solution ids, Archived.

### prepare-information-for-the-mind:thresholds_then_judge

<!-- esoi-base: name=e0d37e3b description=6af1d5c8 advantages=ed00c911 disadvantages=80641bda solution_id=430c9acd uses_solution_ids=1c39244b -->

**Name:** Thresholds with a Judge on the Borderline (Proposed)

**Description:** Proposed. Thresholds settle clear admits and clear drops; only items in a borderline band go to a small model asked whether the item bears on the goal.

**Advantages:** Likely the cheapest accurate mix: most steps make no model call.

**Disadvantages:** Two stages and a band to tune; not built.

**Solution id:** [prepare-information-for-the-mind](#prepare-information-for-the-mind) (Prepare information for the Mind)

**Uses solution ids:**
- [check-goal-completion](critical_thinking/SPECS.md#check-goal-completion) (Check goal completion)
- [retrieve-context-within-a-token-budget](subconscious/context_retriever/SPECS.md#retrieve-context-within-a-token-budget) (Retrieve context within a token budget)

> Not filled in (add a line such as `**Artifacts:** text` to fill one): Artifacts, Sub intent, Archived.

### quest-intents:per_quest_note

<!-- esoi-base: name=d6b9b42e description=72bf277d advantages=e2090a9a disadvantages=a527cd18 solution_id=c4805990 uses_solution_ids=ddf17f7c -->

**Name:** Maintained View per Quest Only (Proposed)

**Description:** Proposed. After each request a cheap model rewrites, in the background, a short note for the quest of what was decided, declined, learned and is next, each line citing its source; every request on that quest reads it first. This is the lowest level of the hierarchy, with nothing above it.

**Advantages:** Simple; the fence stays the existing per-quest tag; no time added before the reply.

**Disadvantages:** Nothing learned at an intent above the quest reaches it, which is the gap the owner named; a wrong line persists until corrected; not built.

**Solution id:** [quest-intents](#quest-intents) (Work from the person's quests)

**Uses solution ids:**
- [learn-from-feedback](../consciousness/feedback_learning/SPECS.md#learn-from-feedback) (Learn from feedback)
- [remember-across-requests](higher_mind/objectives/SPECS.md#remember-across-requests) (Remember across requests)
- [call-a-vendors-model](../world/model_plumbing/SPECS.md#call-a-vendors-model) (Call a vendor's model)

> Not filled in (add a line such as `**Artifacts:** text` to fill one): Artifacts, Sub intent, Archived.

### quest-intents:periodic_reflection

<!-- esoi-base: name=fd9f1a64 description=2f49eebc advantages=999c8bc7 disadvantages=e62bd279 solution_id=c4805990 uses_solution_ids=517725ff -->

**Name:** Periodic Reflection on the Best Tier (Proposed)

**Description:** Proposed. On a schedule a best-tier model reviews a quest's recent requests and outcomes and writes its long view.

**Advantages:** A true long view from few calls.

**Disadvantages:** Stale between runs; best-tier cost; not built.

**Solution id:** [quest-intents](#quest-intents) (Work from the person's quests)

**Uses solution ids:**
- [remember-across-requests](higher_mind/objectives/SPECS.md#remember-across-requests) (Remember across requests)
- [call-a-vendors-model](../world/model_plumbing/SPECS.md#call-a-vendors-model) (Call a vendor's model)

> Not filled in (add a line such as `**Artifacts:** text` to fill one): Artifacts, Sub intent, Archived.

### prepare-information-for-the-mind:outcome_precedents

<!-- esoi-base: name=716a4598 description=9c3a754a advantages=b2f7c0a9 disadvantages=02999a78 solution_id=430c9acd uses_solution_ids=455f01cc -->

**Name:** Outcome Precedents Surfaced at Admission (Proposed)

**Description:** Proposed. Each finished request is logged by the long view with its kind and how it ended (accepted, refused, stuck, contradicted); at admission a new request is matched to similar past ones without a model call, and a precedent that ended badly is admitted to the working stream as a hint, never as a decision.

**Advantages:** Model-free and cheap; turns the history of failures into a warning before the same step repeats.

**Disadvantages:** Word similarity misses paraphrase; outcome labels need a signal from the host (a refusal, a rework); overlaps recipe replay for operations that succeeded; a hint the planner ignores changes nothing; not built.

**Solution id:** [prepare-information-for-the-mind](#prepare-information-for-the-mind) (Prepare information for the Mind)

**Uses solution ids:**
- [quest-intents](#quest-intents) (Work from the person's quests)
- [surface-useful-information-unasked](subconscious/SPECS.md#surface-useful-information-unasked) (Surface useful information unasked)
- [plan-a-request-into-pieces](mind/SPECS.md#plan-a-request-into-pieces) (Plan a request into pieces)

> Not filled in (add a line such as `**Artifacts:** text` to fill one): Artifacts, Sub intent, Archived.

### signal-risks-before-risky-steps:fact_questions

<!-- esoi-base: name=94163e58 description=fc07358d advantages=2c9b2f79 disadvantages=6a80e678 solution_id=e001f01b uses_solution_ids=d15fdf23 -->

**Name:** Overseer That Asks Questions of Fact (Proposed)

**Description:** Proposed. Instead of judging the run, the overseer asks one or two narrow questions of fact from the digest (has the goal condition been met by what was gathered; is the pending proposal one the person declined; is what is still needed within reach), and the answers reach the working stream as facts while the planner keeps the decision.

**Advantages:** Follows the measured pattern where a question of fact beat a review of the decision; the stronger tier still reads few tokens.

**Disadvantages:** A fact the planner ignores changes nothing; fixed questions can miss a new kind of failure; not built.

**Solution id:** [signal-risks-before-risky-steps](#signal-risks-before-risky-steps) (Signal risks before risky steps)

**Uses solution ids:**
- [check-goal-completion](critical_thinking/SPECS.md#check-goal-completion) (Check goal completion)

> Not filled in (add a line such as `**Artifacts:** text` to fill one): Artifacts, Sub intent, Archived.

### think-critically-about-a-request:every_request_measured

<!-- esoi-base: name=649b322c description=36838d0e advantages=5ee14513 disadvantages=17eea4eb artifacts=840b4ae4 solution_id=86cc1503 uses_solution_ids=bb963489 archived=52c5216b -->

**Name:** Every Request Measured by Code (Built, Not Selected)

**Description:** Chat turns and in-process work that plan a change pass the same begin and finish as a deep goal (TurnMetrics over GoalMetrics): the slice is found at the start; the cheap recorded-row meter reads the metric before the work; the meters read it again when the reply is built, bounded by the same arm timeout; both readings are rows of the ledger, ride on the result (metric_results) and are shown in the explanation of how the answer was reached. A status-first message carries the before value and the closing message the before and after (reply-in-steps). Off unless selections name it; critical_thinking stays the selected default until this arm wins on the metric's cases.

**Advantages:** One rule for chat, tasks and deep work; the reply does not wait; reuses the existing modules.

**Disadvantages:** Most chat turns change nothing a metric can see, so many readings are empty; the second reading is taken when the reply is built (bounded), not in the background after it; proposes no metric and answers no regression.

**Artifacts:**
- [quest_ai_runner/intelligence/critical_thinking/area.py](critical_thinking/area.py)

**Solution id:** [think-critically-about-a-request](#think-critically-about-a-request) (Think critically about a request)

**Uses solution ids:**
- [run-applies-esoi](critical_thinking/SPECS.md#run-applies-esoi) (Apply ESOI in a run)
- [retrieve-context-within-a-token-budget](subconscious/context_retriever/SPECS.md#retrieve-context-within-a-token-budget) (Retrieve context within a token budget)
- [guide-toward-longer-term-outcomes](higher_mind/objectives/SPECS.md#guide-toward-longer-term-outcomes) (Guide toward longer-term outcomes)
- @esoi/evolve-python-code

**Archived:** 2026-12-25: retired; The old request loop is removed and the hub's request flow answers every turn and task. Last commit holding this code: fadee15a21e828bd4f9692a5184be5aca2207b3a

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.

### think-critically-about-a-request:measured_proposed_and_answered

<!-- esoi-base: name=dc8cb3b4 description=ba91c573 advantages=4b6edb48 disadvantages=f95751fe solution_id=86cc1503 uses_solution_ids=1b2ad980 -->

**Name:** Measured, Proposed and Answered (Proposed)

**Description:** Proposed. As every_request_measured, plus: a request with no slice or no metric gets a metric proposed to the owner, never a reading invented; a reading that got worse gets one bounded response in the same run (a retry or a revert), else a follow-up task on the record with the reading, else an escalation only when a person must choose; a missing metric becomes a follow-up. For a person's quest, an uncertain choice becomes a proposed experiment.

**Advantages:** Closes the loop: no regression or missing metric is only displayed; the records grow where they are thin.

**Disadvantages:** Proposals and follow-ups add work for the owner if they are many; a revert must never undo what the person asked for; an experiment needs the person's consent; not built.

**Solution id:** [think-critically-about-a-request](#think-critically-about-a-request) (Think critically about a request)

**Uses solution ids:**
- [run-applies-esoi](critical_thinking/SPECS.md#run-applies-esoi) (Apply ESOI in a run)
- [quest-decision-requests](../../esoi/request-and-decision-routing/SPECS.md#quest-decision-requests) (Send a decision to the person it belongs to)
- [quest-requests](../consciousness/SPECS.md#quest-requests) (Take in Quest requests)
- [quest-change-executor](../world/tools/SPECS.md#quest-change-executor) (Change a quest as asked, once)

> Not filled in (add a line such as `**Artifacts:** text` to fill one): Artifacts, Sub intent, Archived.

### signal-risks-before-risky-steps:per_risk_response

<!-- esoi-base: name=3c655be0 description=e8a146dc advantages=f8914489 disadvantages=ba3ba706 solution_id=e001f01b uses_solution_ids=0946bfc1 -->

**Name:** Per-Risk Response Chosen by Metric (Proposed)

**Description:** Proposed. A registry of risk categories, each with a cheap detector over the run's own records and a response chosen by that category's metric (a stronger tier, one narrow question of fact, a rule, a hand-off to deep work or a person); a response is kept only while it beats no response on its category with statistical significance.

**Advantages:** Spends review only where risk is; each risk gets what works for it; a response that does not help is dropped by measurement, not taste.

**Disadvantages:** Needs a detector and a labelled case set per category, and rare risks need many cases to reach significance; more parts to keep; not built.

**Solution id:** [signal-risks-before-risky-steps](#signal-risks-before-risky-steps) (Signal risks before risky steps)

**Uses solution ids:**
- [check-goal-completion](critical_thinking/SPECS.md#check-goal-completion) (Check goal completion)
- [choose-a-model-for-each-tier](../world/model_plumbing/SPECS.md#choose-a-model-for-each-tier) (Choose a model for each tier)
- [quest-decision-requests](../../esoi/request-and-decision-routing/SPECS.md#quest-decision-requests) (Send a decision to the person it belongs to)

> Not filled in (add a line such as `**Artifacts:** text` to fill one): Artifacts, Sub intent, Archived.

### quest-intents:per_intent_cascade

<!-- esoi-base: name=1bf5e83a description=5ee02fac advantages=a783a9c6 disadvantages=8f329c2d solution_id=c4805990 uses_solution_ids=306cbca0 -->

**Name:** One View per Intent, Cascading Down (Proposed)

**Description:** Proposed. One maintained view per intent, shared by any representative serving it; a request reads the view of its quest's intent and of each ancestor, nearest first, within a budget, fenced so a view reaches only its intent's descendants.

**Advantages:** Follows the host's hierarchy directly; one view per intent whoever serves it; reuses the placements and parent links the host already stores.

**Disadvantages:** Representatives with different roles share one view and blur it; deep chains cost tokens; needs a fence that knows ancestors; not built.

**Solution id:** [quest-intents](#quest-intents) (Work from the person's quests)

**Uses solution ids:**
- [guide-toward-longer-term-outcomes](higher_mind/objectives/SPECS.md#guide-toward-longer-term-outcomes) (Guide toward longer-term outcomes)
- [retrieve-context-within-a-token-budget](subconscious/context_retriever/SPECS.md#retrieve-context-within-a-token-budget) (Retrieve context within a token budget)
- [remember-across-requests](higher_mind/objectives/SPECS.md#remember-across-requests) (Remember across requests)
- [learn-from-feedback](../consciousness/feedback_learning/SPECS.md#learn-from-feedback) (Learn from feedback)

> Not filled in (add a line such as `**Artifacts:** text` to fill one): Artifacts, Sub intent, Archived.

### quest-intents:per_rep_assigned_view

<!-- esoi-base: name=8a0ca8de description=95dd9fa5 advantages=68979236 disadvantages=30fbf5aa solution_id=c4805990 uses_solution_ids=d1437e6c -->

**Name:** One View per Representative Across Its Assigned Quests, Placed in the Hierarchy (Proposed, Recommended)

**Description:** Proposed. Each AI representative keeps one maintained high-level view across the quests assigned to it (decisions, declines, corrections, learned notes, where the work is heading), anchored at the lowest intent that holds those quests and reading that intent's ancestors within a budget. A request it handles reads that view and the parts of its single quest's detail that bear on it. Its existing learned notes and context preferences are filed under the quest or intent they were learned in, so they gain the same fence.

**Advantages:** Matches the owner's model: the representative and its assigned quests are the unit, with a broad view across them; reuses the host's quest assignments, roles and intent placements; gives the representative's notes the scope they lack today.

**Disadvantages:** A representative's quests may sit under several intents, so the anchor can be wide; the view must be rebuilt when an assignment changes; notes learned before this have no quest or intent and must be placed or kept global; needs the fence that knows assignments and ancestors; not built.

**Solution id:** [quest-intents](#quest-intents) (Work from the person's quests)

**Uses solution ids:**
- [guide-toward-longer-term-outcomes](higher_mind/objectives/SPECS.md#guide-toward-longer-term-outcomes) (Guide toward longer-term outcomes)
- [retrieve-context-within-a-token-budget](subconscious/context_retriever/SPECS.md#retrieve-context-within-a-token-budget) (Retrieve context within a token budget)
- [remember-across-requests](higher_mind/objectives/SPECS.md#remember-across-requests) (Remember across requests)
- [learn-from-feedback](../consciousness/feedback_learning/SPECS.md#learn-from-feedback) (Learn from feedback)
- [quest-representatives](../../esoi/request-and-decision-routing/SPECS.md#quest-representatives) (Put each request with its fitting representative)

> Not filled in (add a line such as `**Artifacts:** text` to fill one): Artifacts, Sub intent, Archived.

### quest-autopilot:live_pass

<!-- esoi-base: name=2a603aa3 description=effec9c2 advantages=86283da2 disadvantages=035afdd1 artifacts=840b4ae4 solution_id=1ce268fe uses_solution_ids=33f623fa -->

**Name:** Scripted-Client Gate Evaluation Arm

**Description:** Runs the production autopilot pass for one quest against a client that answers only what a gate reads and a pinned clock, recording anything reached past the gates, so the outcome is exactly a skip reason or passage.

**Advantages:** Tests the real gates deterministically with no model calls. Selected because: think_critically/autopilot_gates.py GatesMixin._gate_quest, the budget check in AutopilotPass.run and the pure predicates in runner/autopilot_periods.py

**Disadvantages:** Measures only the decision to run, not the work after it.

**Artifacts:**
- [quest_ai_runner/intelligence/critical_thinking/area.py](critical_thinking/area.py)

**Solution id:** [quest-autopilot](../../esoi/run-and-cost-declaration/SPECS.md#quest-autopilot) (Run Quest work unasked when allowed)

**Uses solution ids:**
- [quest-body](../SPECS.md#quest-body) (Declare what Quest holds and can do)
- [start-standing-work-when-due](#start-standing-work-when-due) (Start standing work when due)
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Archived.

### plan-and-respond-to-a-request:rebuilt_full_context

<!-- esoi-base: name=786d1b06 description=a37d1f9b advantages=c9de78b6 disadvantages=4c73bb9d solution_id=1796ac8f uses_solution_ids=16d86290 archived=52c5216b -->

**Name:** Rebuilt Prompt per Step with the Context Re-Sent from Cache

**Description:** The same per-step call with the reference note switched off (planner_abbreviate_repeat_context), so every step re-sends the transcript and context block as an unchanged prefix a caching provider reads from cache.

**Advantages:** No new code; every step sees what the first saw; the cached prefix stays identical across steps.

**Disadvantages:** Pays for the context on every step, cheaply only where the provider caches it, which is unmeasured here; a step still sees earlier steps only through their observations.

**Solution id:** [plan-and-respond-to-a-request](#plan-and-respond-to-a-request) (Plan and respond to a request)

**Uses solution ids:**
- [merge-context-into-one-view](mind/SPECS.md#merge-context-into-one-view) (Merge context into one view)
- [call-a-vendors-model](../world/model_plumbing/SPECS.md#call-a-vendors-model) (Call a vendor's model)
- @esoi/evolve-python-code

**Archived:** 2026-12-25: retired; The old request loop is removed and the hub's request flow answers every turn and task. Last commit holding this code: fadee15a21e828bd4f9692a5184be5aca2207b3a

> Not filled in (add a line such as `**Artifacts:** text` to fill one): Artifacts, Sub intent.

### signal-risks-before-risky-steps:no_overseer

<!-- esoi-base: name=7aae42cc description=9408fb85 advantages=a044c711 disadvantages=fbeff6c2 artifacts=b19207be solution_id=e001f01b uses_solution_ids=61eb08a5 -->

**Name:** No Overseer (Configuration Off)

**Description:** The overseer switched off, so a run is exactly what the planner and its own checks do, with no watcher and no overseer call.

**Advantages:** No cost or latency; nothing argues with a correct decision.

**Disadvantages:** Nothing catches drift, wasted reads or a needed hand-off in a run nobody watches; never compared with the overseer on the same runs.

**Artifacts:**
- [quest_ai_runner/body/configuration/orchestrator_types.py](../body/configuration/orchestrator_types.py)

**Solution id:** [signal-risks-before-risky-steps](#signal-risks-before-risky-steps) (Signal risks before risky steps)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Archived.

### think-critically-about-a-request:instruction_only

<!-- esoi-base: name=a4e653cc description=564285bd advantages=e0eb4fb6 disadvantages=905f2d65 artifacts=a2aaf305 solution_id=86cc1503 uses_solution_ids=6210f5ab -->

**Name:** Standing Instruction Alone (Floor)

**Description:** The standing instructions ask the AI to say what the relevant metric was before and after; nothing in code reads, records or checks it.

**Advantages:** No cost or latency; works wherever a prompt reaches.

**Disadvantages:** Depends on the model's wording and memory, which is what the owner ruled out; kept only as the floor that shows what code enforcement adds.

**Artifacts:**
- [quest_ai_runner/self/integrity/prompts/standing_instructions.py](../self/integrity/prompts/standing_instructions.py)

**Solution id:** [think-critically-about-a-request](#think-critically-about-a-request) (Think critically about a request)

**Uses solution ids:**
- [run-applies-esoi](critical_thinking/SPECS.md#run-applies-esoi) (Apply ESOI in a run)
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Archived.

### quest-intents:repository_sync_adapter

<!-- esoi-base: name=954c9248 description=fca45eae advantages=67b40039 disadvantages=da9e064f solution_id=c4805990 -->

**Name:** Keep a Repository's Specification Files and Quest's in Step Through the Esoi Remote Sync

**Description:** Draft. A Quest adapter (body/internal_context/quest/remote_copy_adapter.py, factory make_adapter) that the esoi library's generic remote sync calls to merge one intent's records field by field, in both directions, with the same specification in Quest. It carries the repository's own id in the record's repoId, translates edge fields, structured milestones and conditionals, reads the older and the newer Quest shape through spec_shape.py, and never sends a person's words it was not given, so Quest's rules for a person's edits and for the field standards hold. How to configure it: docs/how-to/sync-a-repository-with-quest.md.

**Advantages:** People edit in the app or in files and neither loses text; the generic merge and the Quest rules each stay in one place; works against a server that predates a quest's own intent.

**Disadvantages:** Every push is the AI's write, so a field a person edited in Quest or a text that breaks a field standard skips that record until it is fixed; milestones, tags and a few columns cannot be mapped faithfully and stay in the files; a library that gave adapters an author per push would let a person's file edit count as the person's; not run against production yet.

**Solution id:** [quest-intents](#quest-intents) (Work from the person's quests)

> Not filled in (add a line such as `**Artifacts:** text` to fill one): Artifacts, Sub intent, Uses solution ids, Archived.

### use-what-the-person-already-has:ranked_then_one_call

<!-- esoi-base: name=dc8fed6f description=f41957c5 advantages=1c821174 disadvantages=23df5118 artifacts=9fd7d796 solution_id=f5bb4a18 uses_solution_ids=61eb08a5 -->

**Name:** Ranked Few, Then One Call

**Description:** The host ranks, one fast call names a number or zero, and code reads the number.

**Advantages:** One fast call whatever the size of the projects, and a number out of range is none.

**Disadvantages:** What the ranking misses the call cannot find.

**Artifacts:**
- [quest_ai_runner/intelligence/higher_mind/objectives/local_solutions.py](higher_mind/objectives/local_solutions.py)

**Solution id:** [use-what-the-person-already-has](#use-what-the-person-already-has) (Use what the person already has)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Archived.

### signal-risks-before-risky-steps:digest_probe

<!-- esoi-base: name=be71b132 description=6b0c3353 advantages=c46dff14 disadvantages=bcf40dee solution_id=e001f01b uses_solution_ids=61eb08a5 archived=52c5216b -->

**Name:** No-Judgement Digest Probe

**Description:** A floor arm that always returns no signal, so the scorer measures only whether the digest shows the evidence each label turns on.

**Advantages:** Free, offline and isolates the digest from model judgment.

**Disadvantages:** Says nothing about whether the model reads the evidence correctly.

**Solution id:** [signal-risks-before-risky-steps](#signal-risks-before-risky-steps) (Signal risks before risky steps)

**Uses solution ids:**
- @esoi/evolve-python-code

**Archived:** 2026-12-25: retired; The old request loop is removed and the hub's request flow answers every turn and task. Last commit holding this code: fadee15a21e828bd4f9692a5184be5aca2207b3a

> Not filled in (add a line such as `**Artifacts:** text` to fill one): Artifacts, Sub intent.

### signal-risks-before-risky-steps:live_model

<!-- esoi-base: name=954e55bb description=4b2f8c1e advantages=271660e5 disadvantages=b5708275 solution_id=e001f01b uses_solution_ids=61eb08a5 archived=52c5216b -->

**Name:** Live Overseer Model Arm

**Description:** Calls the production overseer function against the real provider, one small call per scenario, and fails if the overseer degraded.

**Advantages:** Measures actual signal correctness with the production prompt.

**Disadvantages:** Needs a model backend and spend, and has not been recorded.

**Solution id:** [signal-risks-before-risky-steps](#signal-risks-before-risky-steps) (Signal risks before risky steps)

**Uses solution ids:**
- @esoi/evolve-python-code

**Archived:** 2026-12-25: retired; The old request loop is removed and the hub's request flow answers every turn and task. Last commit holding this code: fadee15a21e828bd4f9692a5184be5aca2207b3a

> Not filled in (add a line such as `**Artifacts:** text` to fill one): Artifacts, Sub intent.

## Metrics

### Metric for Plan and respond to a request

<!-- esoi-base: purpose=2607d3c1 cascading_conditionals=b82d074d formula=2dd1bbd1 cascading_conditionals_when=951c85e9 solution_ids=1796ac8f measuring_solution_ids=7561038e command=bff48dea parent_metric_ids=535fc9fb -->

**Metric id:** metric-keep-a-working-stream · **Measures:** [plan-and-respond-to-a-request](#plan-and-respond-to-a-request)

**Formula:** [(measurement-harness, 0.3333), (resource-metering, 0.3333), (judge-response-quality, 0.3333)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](../self/measuring_methods/SPECS.md#measurement-harness))
> - **resource-metering** ([resource-metering](../self/measuring_methods/SPECS.md#resource-metering))
> - **Judge response quality** ([judge-response-quality](critical_thinking/SPECS.md#judge-response-quality))

**Purpose:** Per implementation on the same labelled multi-step requests: the share of requests with no inconsistent step, the chat judge pass rate, and uncached and cached input tokens per request; and the share of the coding agent's completed requests the implementation also completes; one row per run pinned to the commit and the cases hash. Cannot see: Not built: no case set, arm or command exists yet. Scripted requests are shorter than real sessions, so a failure that needs a long one may not show; cache behaviour differs by vendor and may not show offline; it cannot tell whether an item should have been admitted, which the admission metric judges. Both keep_a_working_stream arms drive a model. Build needed: a scripted-continuity arm that replays a recorded stream through each rebuild strategy with no model.

**Cascading conditionals:**
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When:** a single real case runs end to end and is hand-read

**Solution ids:**
- [plan-and-respond-to-a-request](#plan-and-respond-to-a-request) (Plan and respond to a request)

**Measuring solution ids:**
- [measurement-harness](../self/measuring_methods/SPECS.md#measurement-harness)
- [resource-metering](../self/measuring_methods/SPECS.md#resource-metering)
- [judge-response-quality](critical_thinking/SPECS.md#judge-response-quality) (Judge response quality)

**Command:** esoi run keep_a_working_stream --impl mind --sample 3 --max-calls 40

**Parent metric ids:**
- [metric-qar-overall](../self/SPECS.md#metric-for-judge-the-assistant-by-a-persons-whole-day-qar-overall)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Expiration, Parameters, Ideal ids.

### Metric for Work from the person's quests

<!-- esoi-base: purpose=0b255240 cascading_conditionals=4a64665a formula=e0a0b722 cascading_conditionals_when=0e06a0d8 solution_ids=c4805990 measuring_solution_ids=e79d7745 ideal_ids=4b0bb344 command=7bd738e4 parent_metric_ids=535fc9fb -->

**Metric id:** metric-hold-the-long-view · **Measures:** [quest-intents](#quest-intents)

**Formula:** [(measurement-harness, 0.5), (resource-metering, 0.5)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](../self/measuring_methods/SPECS.md#measurement-harness))
> - **resource-metering** ([resource-metering](../self/measuring_methods/SPECS.md#resource-metering))

**Purpose:** Per implementation on the same multi-session cases: the share passed, items reaching another representative's quests, a sibling intent or another person, time added before the reply, and model calls per request; one row per run pinned to the commit and the cases hash. Cannot see: Not built: no case set, arm or command exists yet, and the hierarchy-aware fence it counts against does not exist in the library. Scripted sessions are far shorter than months of use; a pass can come from the current message rather than the long view; a wrong line in a maintained view that no case asks about is invisible; hierarchies in the cases are the author's, and a real person's may be deeper. The host's existing live checks (a declined proposal not re-proposed, retrieval scoped to the active quest) can seed the cases.

**Cascading conditionals:**
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When:** the objectives offline arm of hold_the_long_view runs the whole case set with no model call

**Solution ids:**
- [quest-intents](#quest-intents) (Work from the person's quests)

**Measuring solution ids:**
- [measurement-harness](../self/measuring_methods/SPECS.md#measurement-harness)
- [resource-metering](../self/measuring_methods/SPECS.md#resource-metering)

**Ideal ids:**
- [ideal-contained-scope](../body/internal_context/SPECS.md#ideal-contained-scope) (Contained Scope)

**Command:** esoi run hold_the_long_view --impl objectives

**Parent metric ids:**
- [metric-qar-overall](../self/SPECS.md#metric-for-judge-the-assistant-by-a-persons-whole-day-qar-overall)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Expiration, Parameters.

### Metric for Choose the context

<!-- esoi-base: purpose=301cb5ca cascading_conditionals=1e245266 formula=99ce181c cascading_conditionals_when=80fda8db solution_ids=0a967177 measuring_solution_ids=ef3edf3e command=2648460f parent_metric_ids=535fc9fb -->

**Metric id:** metric-choose-the-context · **Measures:** [choose-the-context](subconscious/SPECS.md#choose-the-context)

**Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](../self/measuring_methods/SPECS.md#measurement-harness))
> - **scripted-check** ([scripted-check](../self/measuring_methods/SPECS.md#scripted-check))

**Purpose:** Per implementation on scripted seats: the share of lines whose result equals the member's own result; one row per run pinned to the commit and the cases hash. Cannot see: Proves delegation on scripted members, not that the chosen context is the right one, which the members' own metrics measure; two cases only.

**Cascading conditionals:**
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When:** the context_retriever offline arm of context_choice runs the whole case set with no model call
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When:** a single real case runs end to end and is hand-read

**Solution ids:**
- [choose-the-context](subconscious/SPECS.md#choose-the-context) (Choose the context)

**Measuring solution ids:**
- [measurement-harness](../self/measuring_methods/SPECS.md#measurement-harness)
- [scripted-check](../self/measuring_methods/SPECS.md#scripted-check)

**Command:** esoi run context_choice --impl context_retriever

**Parent metric ids:**
- [metric-qar-overall](../self/SPECS.md#metric-for-judge-the-assistant-by-a-persons-whole-day-qar-overall)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Expiration, Parameters, Ideal ids.

### Metric for Prepare information for the Mind

<!-- esoi-base: purpose=ab517f47 cascading_conditionals=4a64665a formula=4e9aeaed cascading_conditionals_when=b9fc3ffb solution_ids=430c9acd measuring_solution_ids=d1df679e command=ad5d4578 parent_metric_ids=535fc9fb -->

**Metric id:** metric-admit-to-the-mind · **Measures:** [prepare-information-for-the-mind](#prepare-information-for-the-mind)

**Formula:** [(measurement-harness, 0.3333), (reference-set-check, 0.3333), (resource-metering, 0.3333)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](../self/measuring_methods/SPECS.md#measurement-harness))
> - **reference-set-check** ([reference-set-check](../self/measuring_methods/SPECS.md#reference-set-check))
> - **resource-metering** ([resource-metering](../self/measuring_methods/SPECS.md#resource-metering))

**Purpose:** Per implementation on the same labelled steps: recall of needed items at the precision floor, near misses admitted, out-of-scope items admitted, and model calls per step; one row per run pinned to the commit and the cases hash. Cannot see: Not built: no case set, arm or command exists yet. The labels of needed and near miss are the case author's judgment; items are judged one step at a time, so it cannot see whether the final answer improved.

**Cascading conditionals:**
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When:** the subconscious offline arm of admit_to_the_mind runs the whole case set with no model call

**Solution ids:**
- [prepare-information-for-the-mind](#prepare-information-for-the-mind) (Prepare information for the Mind)

**Measuring solution ids:**
- [measurement-harness](../self/measuring_methods/SPECS.md#measurement-harness)
- [reference-set-check](../self/measuring_methods/SPECS.md#reference-set-check)
- [resource-metering](../self/measuring_methods/SPECS.md#resource-metering)

**Command:** esoi run admit_to_the_mind --impl subconscious

**Parent metric ids:**
- [metric-qar-overall](../self/SPECS.md#metric-for-judge-the-assistant-by-a-persons-whole-day-qar-overall)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Expiration, Parameters, Ideal ids.

### Metric for Answer for what the person is working toward

<!-- esoi-base: purpose=25b922b8 cascading_conditionals=2b4e5f28 formula=16033b7b cascading_conditionals_when=59c4c632 solution_ids=0daec3d6 measuring_solution_ids=cd4c6f6b -->

**Metric id:** metric-quest-intelligence · **Measures:** [quest-intelligence](../SPECS.md#quest-intelligence)

**Formula:** [(measurement-harness, 0.5), (labelled-answer-check, 0.5)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](../self/measuring_methods/SPECS.md#measurement-harness))
> - **labelled-answer-check** ([labelled-answer-check](../self/measuring_methods/SPECS.md#labelled-answer-check))

**Purpose:** The share of Quest cases placed on the right quest, answered for that quest's intent, and with unasked work only inside the person's settings. Cannot see: A request that fits two quests equally has no single right placement.

**Cascading conditionals:**
- idea [kind=idea | scale=default | tier=1]
  - **When:** a new alternative is described: rate its description on the five questions of the scale before it is built
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When:** the composition runs the whole Quest case set with no model call
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When:** a single real Quest case runs end to end through the Intelligence members and is hand-read

**Solution ids:**
- [quest-intelligence](../SPECS.md#quest-intelligence) (Answer for what the person is working toward)

**Measuring solution ids:**
- [measurement-harness](../self/measuring_methods/SPECS.md#measurement-harness)
- [labelled-answer-check](../self/measuring_methods/SPECS.md#labelled-answer-check)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Expiration, Parameters, Ideal ids, Command, Parent metric ids.

### Metric for Digest records for a need

<!-- esoi-base: purpose=a151952a cascading_conditionals=1e245266 formula=9ae6eb8d cascading_conditionals_when=960aa129 solution_ids=89e4142a measuring_solution_ids=c8a16d35 command=d0245584 parent_metric_ids=535fc9fb -->

**Metric id:** metric-digest-by-need · **Measures:** [digest-records-for-a-need](subconscious/SPECS.md#digest-records-for-a-need)

**Formula:** [(measurement-harness, 0.3333), (scripted-check, 0.3333), (reference-set-check, 0.3333)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](../self/measuring_methods/SPECS.md#measurement-harness))
> - **scripted-check** ([scripted-check](../self/measuring_methods/SPECS.md#scripted-check))
> - **reference-set-check** ([reference-set-check](../self/measuring_methods/SPECS.md#reference-set-check))

**Purpose:** Per implementation on seeded bodies (sixty entries of which three matter, another need over the same records, one group the stub model cannot read) with a stubbed model that records its prompts: cases passed out of cases, the model calls made and the largest prompt; one row per run pinned to the commit and the cases hash. Cannot see: Proves the mechanics (citation checking, windows, cache, caps, status) on a stub that cites what a marker says, not that a real cheap model finds the right records; that needs a live arm, run only by decision under the metric run policy.

**Cascading conditionals:**
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When:** the digest_by_need offline arm of digest_by_need runs the whole case set with a stub model
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When:** a single real body is digested by a real cheap model and hand-read

**Solution ids:**
- [digest-records-for-a-need](subconscious/SPECS.md#digest-records-for-a-need) (Digest records for a need)

**Measuring solution ids:**
- [measurement-harness](../self/measuring_methods/SPECS.md#measurement-harness)
- [scripted-check](../self/measuring_methods/SPECS.md#scripted-check)
- [reference-set-check](../self/measuring_methods/SPECS.md#reference-set-check)

**Command:** esoi run digest_by_need --impl digest_by_need

**Parent metric ids:**
- [metric-qar-overall](../self/SPECS.md#metric-for-judge-the-assistant-by-a-persons-whole-day-qar-overall)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Expiration, Parameters, Ideal ids.

### Metric for Use what the person already has

<!-- esoi-base: purpose=7241081b limitations=bf458214 cascading_conditionals=f59bebb7 formula=1cc2221b cascading_conditionals_when=e8d2d14f solution_ids=f5bb4a18 measuring_solution_ids=08a8ebd5 ideal_ids=ac4a9e9e command=1fb598ca parent_metric_ids=580ab68f -->

**Metric id:** metric-use-what-the-person-already-has · **Measures:** [use-what-the-person-already-has](#use-what-the-person-already-has)

**Formula:** [(labelled-answer-check, 0.5), (resource-metering, 0.5)]

> **Measured by:**
>
> - **labelled-answer-check** ([labelled-answer-check](../self/measuring_methods/SPECS.md#labelled-answer-check))
> - **resource-metering** ([resource-metering](../self/measuring_methods/SPECS.md#resource-metering))

**Purpose:** Thirty requests in plain words over the real solutions of six projects: twenty-four that a recorded solution fits and six everyday ones that none does. One number: the share answered rightly by the ranked shortlist and the one call.

**Limitations:** Cannot see: the requests and their right answers were written by an AI from the solutions' purposes, and whether the reply then used the solution well. Formula weights: equal shares among the measuring solutions this metric names.

**Cascading conditionals:**
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When:** tests/test_kept_outputs_and_local_solutions.py passes
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
- live [sample=sample:30 | real=yes | tier=4]
  - **When:** the shortlist or the prompt changed

**Solution ids:**
- [use-what-the-person-already-has](#use-what-the-person-already-has) (Use what the person already has)

**Measuring solution ids:**
- [labelled-answer-check](../self/measuring_methods/SPECS.md#labelled-answer-check)
- [resource-metering](../self/measuring_methods/SPECS.md#resource-metering)

**Ideal ids:**
- [ideal-purposeful-work](#ideal-purposeful-work) (Purposeful Work)

**Command:** python -m pytest tests/test_kept_outputs_and_local_solutions.py

**Parent metric ids:**
- [metric-hold-the-long-view](#metric-for-work-from-the-persons-quests)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Expiration, Parameters.
