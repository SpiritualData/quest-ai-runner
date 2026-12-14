# Intelligence

**Vision statement:** Each request is understood against what the person is working toward.

Breadcrumb: [Top](../../esoi/README.md) > Intelligence

This sub-intent is an implementation of the solution `quest-intelligence` of its parent intent [`quest-ai-runner`](../../esoi/README.md). Opportunities: Which request deserves which handling changes as models and the person's intents change, so each part of handling a request is a swappable solution with its own measure.

## How the solutions fit together

Intelligence turns one request into a response. Quest Intents says which of the person's quests the request serves and what the work is for, and in what order its goals come, each period goal being one milestone of a solution. Subconscious prepares what the request needs before it is asked for. Mind thinks the request through step by step. Nervous System watches the run and brings in a person only where only a person can decide. Critical Thinking holds the work to the measure that serves the person's goals, and hands work nobody asked for to Quest Autopilot, which starts it only when the person allows. Quest Autopilot asks Proactivity what standing work is due, from the schedule a quest states and the events Quest reports.

## Diagram

An arrow runs from the solution that provides to the solution that builds on it; its label is what the provider outputs.

```mermaid
flowchart LR
    s0["Subconscious<br/><i>the-subconscious</i>"]
    s1["Mind<br/><i>the-mind</i>"]
    s2["Critical Thinking<br/><i>critical-thinking</i>"]
    s3["Quest Autopilot<br/><i>quest-autopilot</i>"]
    s4["Quest Intents<br/><i>quest-intents</i>"]
    s5["proactivity"]
    s0 -->|"The cards and files a request needs, ready before it is asked for"| s1
    s3 -->|"Run or skip, with the reason"| s2
    s4 -->|"The intent frame for the work"| s0
    s5 -->|"The triggers that are due now, each with why it is due"| s3
```

## One level below

This intent is implemented by the sub-intents and solutions below it; each shows whether it goes deeper.

- [Critical Thinking](critical_thinking/README.md) (sub-intent): The AI checks its work against what success means for the person.
- [Mind](mind/README.md) (sub-intent): Each request is thought through step by step from everything its work has established so far.
- [Subconscious](subconscious/README.md) (sub-intent): The right part of a person's own knowledge is already in mind when they ask.
- [Quest Intents](higher_mind/objectives/README.md) (sub-intent): The AI works from the person's quests.
- Nervous System (solution with no page of its own, its implementations are in this intent's specifications)
- Quest Autopilot (solution with no page of its own, its implementations are in this intent's specifications): Run Quest work unasked only when the person allows it.
- Proactivity (solution with no page of its own, its implementations are in this intent's specifications)

## Solutions at a glance

| Solution | Handle | Entry call | Selected implementation | Metric |
|---|---|---|---|---|
| Subconscious | `the-subconscious` | `quest_ai_runner.run("the-subconscious", 'rust release')` | `subconscious` | Goal-relevant admission at a precision floor with nothing out of scope |
| Mind | `the-mind` | `quest_ai_runner.run("the-mind", ...)` | `mind` | Step continuity at cost over multi-step requests |
| Critical Thinking | `critical-thinking` | `quest_ai_runner.run("critical-thinking", ...)` | Critical Thinking (`critical_thinking`) | Requests held to their ESOI metric by code |
| Nervous System | `nervous-system` | `quest_ai_runner.run("nervous-system", 'delete the old backup folder')` | Digest-driven overseer (`overseer`) | Overseer digest evidence and signal correctness on labelled scenarios |
| Quest Autopilot: Ask the hub's Proactivity what is due, from the quest's own settings written as a schedule and the quest's asks pulled as events by a Quest events adapter of Intake Sources, ask the hub's Prioritization (through Quest's ordering arm, which calls the hub's arm for everything generic and adds only Quest's own rules) what matters first among the work waiting, then decide to run or skip before any goal is read or model called, from the grace of a scheduled run, the plan's cap, a pinned clock, backpressure per autopilot and holds. The work it orders is the asks to answer first, the goals of the periods running (period goals, by horizon then deadline) and the solution whose milestone is next; the day's goals are tasks and are not started by a pass. Whether a run happens is NOT decided here: the backend decides it once (quest-backend autopilot_decision.decide_run, for the schedule, an answered ask, an email reply and Run now; the once-per-window rule, the plan, the reactive_replies switch and the extra-runs budget live there only) and stores the decision on the task as run_decision, so a run that would be skipped is never created. This gate keeps only what is known at execution time: a scheduled run that waited past its grace because the lane was down, and opt-in backpressure and holds; a task with no run_decision is logged. | `quest-autopilot` | `quest_ai_runner.run("quest-autopilot", 'quest-id')` | Scripted-client gate evaluation arm (`live_pass`) | Autopilot run gate correctness, Autopilot goal routing correctness |
| Quest Intents: Hold the quests and their intents as the view each representative acts from, and frame work with the intent behind it. The goals under an intent are of three levels, each ordered by the hub's Prioritization (Quest's arm calls the hub's and adds only Quest's rules): a solution's milestones (the hub's concept), a quest's period goals (each for a particular solution or strategy on the quest) and the day's goals, which are tasks. One to one: a period goal is a milestone of the solution it is for, linked by Quest's spec_solution_id (a goal's spec_metric_id and metric_target_value are optional, so a goal with no metric value is still a milestone); its order is its milestone's, with no ranking of its own. A goal that names no solution yet is asked about once, never given a second milestone; the day's tasks sit under the period goal they serve. | `quest-intents` | `quest_ai_runner.run("quest-intents", ...)` | Quest Intents (`objectives`) | Representative long-view carry-through across assigned quests, with nothing outside its branch |
| Proactivity | `proactivity` | no entry declared | none selected | none yet |

### Top implementations of Nervous System

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | No-judgement digest probe (`digest_probe`) | 100% (16 of 16 cases) | free |  |
| 2 | Live overseer model arm (`live_model`) | 88% (14 of 16 cases) | $0.0010 |  |
| 3 | No overseer (configuration off) (`no_overseer`) | 38% (6 of 16 cases) | free |  |

The one in use is chosen at the deciding stage of the cascade (see the leaderboard), which can differ from the latest run ranked here.

**How it is scored:** Overseer digest evidence and signal correctness on labelled scenarios. digest evidence on hand-labelled scenarios (contrast pairs), offline; signal match in a live arm; signal parsing and degrade-to-proceed in judges The signal match itself needs a model and is not seen offline.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### Top implementations of Quest Autopilot

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Scripted-client gate evaluation arm (`live_pass`) | 100% (12 of 12 cases) | free | selected |

**How it is scored:** Autopilot run gate correctness. labelled run cases (scheduled runs, Run now, automatic extra runs against the per-autopilot and team allowance, per-autopilot backpressure, the plan's cap, a paused quest, a disabled autopilot) run through the production AutopilotPass for one quest with a scripted Quest client and a pinned clock, a share held out, zero model calls; a baseline that counts every run against the budget fails them Read in this direction: maximise correct run and skip decisions against the person's settings; eliminate runs that starve a later autopilot or that stack on an unfinished run of the same autopilot; minimise spend before the decision.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

## Solutions from a library

- [Subconscious](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/README.md) (`the-subconscious`): Finds and prepares information for the Mind. Adopted from the library `hub`.
- [Mind](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/README.md) (`the-mind`): What the planning and responding AI can see for one request and how it outputs plans, requests and communications. Adopted from the library `hub`.
- [Critical Thinking](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/README.md) (`critical-thinking`): Turns a request into a measurable target, and holds the result to it. Adopted from the library `hub`.
- [Nervous System](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/README.md) (`nervous-system`): Watches a run and raises the top risk signals for each step, most important first, each with a severity, a risk class and a reason, when a step cannot be undone or belongs to a person, and leaves ordinary work alone. Adopted from the library `hub`.
- [Proactivity](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/README.md) (`quest-autopilot`): Says which of the system's standing schedules are due, by calendar period in their own zone, on the days of the week and at the time of day a schedule keeps (with a grace window), by a requested run or by an event since the last run, so the system acts without being asked. Specializes the library `hub`.
- [Objectives](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/higher_mind/README.md) (`quest-intents`): The live hierarchy of intents and goals across requests. Specializes the library `hub`.
- [Proactivity](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/README.md) (`proactivity`): Says which of the system's standing schedules are due, by calendar period in their own zone, on the days of the week and at the time of day a schedule keeps (with a grace window), by a requested run or by an event since the last run, so the system acts without being asked. Adopted from the library `hub`.

## Problems and ideals

**Problems**

- Work Cut Off From Its Purpose (`prob-work-misses-its-why`): Replies, experiments and finished work are chosen and judged from the quest alone, not from the top intent and metrics the quest serves, so effort can drift from what the person cares about most and gaps under an intent can go unnoticed.
- Answers Not Tied To The Person's Goal (`prob-quest-answer-not-tied-to-my-goal`): Asked how Quest could help, what a feature is for, or whether it is worth it, Quest AI can answer with a list of everything Quest has, or with a generic description, instead of the few features that fit this person's goal and circumstance, or it can assume a circumstance the person did not give.
- Unwanted Background Work (`prob-autopilot-works-when-unwanted`): Recurring background passes can work when the person's settings say they should not: past the daily budget, on a day outside the roster, or without a cadence being due.

**Ideals**

- Purposeful Work (`ideal-purposeful-work`): Every piece of work names the ideal or gap it serves and is judged by that intent's metric.
- Goal-Fitted Answer (`ideal-quest-answer-fits-my-goal`): When a person asks what Quest can do for them, the answer picks the few features that fit their own goal and circumstance and says why each helps, instead of listing everything.
- Permitted Timing (`ideal-permitted-timing`): Background work happens exactly when the person's settings allow and never otherwise.

## Metrics and their leaders

- Step continuity at cost over multi-step requests (`metric-keep-a-working-stream`): Measures whether every step of a multi-step request acts consistently with what the request established earlier (a refusal, a correction, the resolved request, an earlier finding), at a cost the fast tier can carry. Read in this direction: maximise requests whose every step is consistent; hold the chat judge pass rate; minimise input tokens per request, counting cached tokens apart. Its cases include requests a coding agent completes, so the share the chat completes beside it is read too.: leader `rebuilt_full_context`, 14 of 14 cases
- Representative long-view carry-through across assigned quests, with nothing outside its branch (`metric-hold-the-long-view`): Measures whether each request a representative handles starts from what its assigned quests and their intents have already settled, and whether that stays inside the representative's branch. Read in this direction: maximise multi-session cases passed (a decline on one assigned quest holds on another, a correction applies, chat and background work agree, no question asked again once declined); allow no item to reach another representative's quests, a sibling intent or another person; add no time before the reply.: leader `objectives`, 13 of 15 cases
- Context handed to the planner (`metric-choose-the-context`): Measures whether the context the area hands over is the context its members chose. Read in this direction: maximise lines that return exactly what the owning member returned; add no model call and no time before the reply.: leader `context_retriever`, 2 of 2 cases
- Goal-relevant admission at a precision floor with nothing out of scope (`metric-admit-to-the-mind`): Measures whether the items admitted to the working stream are the ones the request's goal needs. Read in this direction: maximise needed items admitted at or above a precision floor; admit no out-of-scope item; minimise model calls per step.: leader `subconscious`, 4 of 9 cases
- Quest Intelligence on Quest cases (`metric-quest-intelligence`): One balanced number over Quest cases for the composition of the Intelligence members (Quest Intents, Subconscious, Mind, Nervous System, Critical Thinking, Quest Autopilot and Proactivity), run on Quest-only cases.
- Cited findings from a large body of records, bounded and cached (`metric-digest-by-need`): Measures whether a need over a large body of records reaches the planner as the few findings that bear on it. Read in this direction: maximise cases where the ids cited are exactly the ones expected, the context and every prompt stay under their caps, the second read makes no model call, and a failed group is reported without failing the read; add no model call to the reply path of a request that needs no digest.: leader `digest_by_need`, 3 of 3 cases
- Escalation delivery and detail completeness (`metric-escalate-to-a-human`): offline cases with a fake Quest client: assignee fallback chain and never an unaddressed ask, kind, hold or proceed default, deadline, review link, team routing, duplicate open asks, backend failure Read in this direction: maximise the share of escalations that reach a named person with the detail needed to decide; minimise unaddressed and duplicate asks, and default safely to hold when no one answers. Measures delivery and detail, not whether the brain chose to confirm instead of act (that is route-a-message).: leader `quest_decision_sink`, 15 of 15 cases

## Where to go next

- Sub-intent: [Critical Thinking](critical_thinking/README.md): The AI checks its work against what success means for the person.
- Sub-intent: [Mind](mind/README.md): Each request is thought through step by step from everything its work has established so far.
- Sub-intent: [Subconscious](subconscious/README.md): The right part of a person's own knowledge is already in mind when they ask.
- Sub-intent: [Quest Intents](higher_mind/objectives/README.md): The AI works from the person's quests.
- Parent intent: [Quest AI Runner](../../esoi/README.md)
- Repository: [top README](../../README.md)
- Specifications beside the code: [quest_ai_runner/intelligence/nervous_system](nervous_system/README.md), [quest_ai_runner/intelligence/proactivity](proactivity/README.md)
- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)
- Specifications: [intent.csv](intent.csv), [problems.csv](problems.csv), [ideals.csv](ideals.csv), [solutions.csv](solutions.csv), [implementations.csv](implementations.csv), [metrics.csv](metrics.csv)
- This intent's solutions, problems and ideals are kept in the folders beside the code listed above; `esoi specs where ID` names the file of any specification
- Diagram page: [diagram.md](diagram.md)

---

## The full specifications

### Problems

- Work Cut Off From Its Purpose (`prob-work-misses-its-why`): Replies, experiments and finished work are chosen and judged from the quest alone, not from the top intent and metrics the quest serves, so effort can drift from what the person cares about most and gaps under an intent can go unnoticed.
- Answers Not Tied To The Person's Goal (`prob-quest-answer-not-tied-to-my-goal`): Asked how Quest could help, what a feature is for, or whether it is worth it, Quest AI can answer with a list of everything Quest has, or with a generic description, instead of the few features that fit this person's goal and circumstance, or it can assume a circumstance the person did not give.
- Unwanted Background Work (`prob-autopilot-works-when-unwanted`): Recurring background passes can work when the person's settings say they should not: past the daily budget, on a day outside the roster, or without a cadence being due.

### Ideals

- Purposeful Work (`ideal-purposeful-work`): Every piece of work names the ideal or gap it serves and is judged by that intent's metric.
- Goal-Fitted Answer (`ideal-quest-answer-fits-my-goal`): When a person asks what Quest can do for them, the answer picks the few features that fit their own goal and circumstance and says why each helps, instead of listing everything.
- Permitted Timing (`ideal-permitted-timing`): Background work happens exactly when the person's settings allow and never otherwise.

### Solutions

| Solution | Handle | Selected | Metric |
|---|---|---|---|
| Subconscious | `the-subconscious` | `subconscious` | Goal-relevant admission at a precision floor with nothing out of scope |
| Mind | `the-mind` | `mind` | Step continuity at cost over multi-step requests |
| Critical Thinking | `critical-thinking` | Critical Thinking (`critical_thinking`) | Requests held to their ESOI metric by code |
| Nervous System | `nervous-system` | Digest-driven overseer (`overseer`) | Overseer digest evidence and signal correctness on labelled scenarios |
| Quest Autopilot: Ask the hub's Proactivity what is due, from the quest's own settings written as a schedule and the quest's asks pulled as events by a Quest events adapter of Intake Sources, ask the hub's Prioritization (through Quest's ordering arm, which calls the hub's arm for everything generic and adds only Quest's own rules) what matters first among the work waiting, then decide to run or skip before any goal is read or model called, from the grace of a scheduled run, the plan's cap, a pinned clock, backpressure per autopilot and holds. The work it orders is the asks to answer first, the goals of the periods running (period goals, by horizon then deadline) and the solution whose milestone is next; the day's goals are tasks and are not started by a pass. Whether a run happens is NOT decided here: the backend decides it once (quest-backend autopilot_decision.decide_run, for the schedule, an answered ask, an email reply and Run now; the once-per-window rule, the plan, the reactive_replies switch and the extra-runs budget live there only) and stores the decision on the task as run_decision, so a run that would be skipped is never created. This gate keeps only what is known at execution time: a scheduled run that waited past its grace because the lane was down, and opt-in backpressure and holds; a task with no run_decision is logged. | `quest-autopilot` | Scripted-client gate evaluation arm (`live_pass`) | Autopilot run gate correctness, Autopilot goal routing correctness |
| Quest Intents: Hold the quests and their intents as the view each representative acts from, and frame work with the intent behind it. The goals under an intent are of three levels, each ordered by the hub's Prioritization (Quest's arm calls the hub's and adds only Quest's rules): a solution's milestones (the hub's concept), a quest's period goals (each for a particular solution or strategy on the quest) and the day's goals, which are tasks. One to one: a period goal is a milestone of the solution it is for, linked by Quest's spec_solution_id (a goal's spec_metric_id and metric_target_value are optional, so a goal with no metric value is still a milestone); its order is its milestone's, with no ranking of its own. A goal that names no solution yet is asked about once, never given a second milestone; the day's tasks sit under the period goal they serve. | `quest-intents` | Quest Intents (`objectives`) | Representative long-view carry-through across assigned quests, with nothing outside its branch |
| Proactivity | `proactivity` | none selected | none yet |

### Implementations

| Implementation | Handle | Where | Sub-intent |
|---|---|---|---|
| Carried message stream per request (proposed) | `the-mind:append_only_stream` |  |  |
| Carried stream with compaction (proposed) | `the-mind:stream_with_compaction` |  |  |
| Small-model judge of every candidate (proposed) | `the-subconscious:goal_judge` |  |  |
| Score thresholds per source (proposed) | `the-subconscious:score_thresholds` |  |  |
| Thresholds with a judge on the borderline (proposed) | `the-subconscious:thresholds_then_judge` |  |  |
| Maintained view per quest only (proposed) | `quest-intents:per_quest_note` |  |  |
| Periodic reflection on the best tier (proposed) | `quest-intents:periodic_reflection` |  |  |
| Outcome precedents surfaced at admission (proposed) | `the-subconscious:outcome_precedents` |  |  |
| Overseer that asks questions of fact (proposed) | `nervous-system:fact_questions` |  |  |
| Every request measured by code (built, not selected) | `critical-thinking:every_request_measured` | [quest_ai_runner/intelligence/critical_thinking/area.py](critical_thinking/area.py) |  |
| Measured, proposed and answered (proposed) | `critical-thinking:measured_proposed_and_answered` |  |  |
| Per-risk response chosen by metric (proposed) | `nervous-system:per_risk_response` |  |  |
| One view per intent, cascading down (proposed) | `quest-intents:per_intent_cascade` |  |  |
| One view per representative across its assigned quests, placed in the hierarchy (proposed, recommended) | `quest-intents:per_rep_assigned_view` |  |  |
| Scripted-client gate evaluation arm | `quest-autopilot:live_pass` | [quest_ai_runner/intelligence/critical_thinking/area.py](critical_thinking/area.py) |  |
| Rebuilt prompt per step with the context re-sent from cache | `the-mind:rebuilt_full_context` | [quest_ai_runner/intelligence/mind/planner/orchestrator_planning.py](mind/planner/orchestrator_planning.py) |  |
| No overseer (configuration off) | `nervous-system:no_overseer` | [quest_ai_runner/intelligence/mind/orchestrator_types.py](mind/orchestrator_types.py) |  |
| Standing instruction alone (floor) | `critical-thinking:instruction_only` | [quest_ai_runner/self/integrity/prompts/standing_instructions.py](../self/integrity/prompts/standing_instructions.py) |  |
| Keep a repository's specification files and Quest's in step through the esoi remote sync | `quest-intents:repository_sync_adapter` |  |  |
| Digest-driven overseer | `nervous-system:overseer` | [quest_ai_runner/intelligence/nervous_system/area.py](nervous_system/area.py) |  |
| Eligibility gate mixin | `quest-autopilot:autopilot_gates` | [quest_ai_runner/intelligence/proactivity/autopilot_gates.py](proactivity/autopilot_gates.py) |  |
| Work sources | `quest-autopilot:autopilot_sources` | [quest_ai_runner/intelligence/proactivity/autopilot_sources.py](proactivity/autopilot_sources.py) |  |
| Goal routing by scope | `quest-autopilot:autopilot_routing` | [quest_ai_runner/intelligence/proactivity/autopilot_routing.py](proactivity/autopilot_routing.py) |  |
| Structure watch binding | `quest-autopilot:structure_watch_binding` | [quest_ai_runner/intelligence/proactivity/autopilot_structure_watch.py](proactivity/autopilot_structure_watch.py) |  |
| Quest AI latest look (no autopilot) | `quest-autopilot:quest_ai_latest` | [quest_ai_runner/intelligence/proactivity/quest_ai_latest.py](proactivity/quest_ai_latest.py) |  |
| Critical Thinking | `critical-thinking:critical_thinking` | [quest_ai_runner/intelligence/critical_thinking/area.py](critical_thinking/area.py) | [critical_thinking](critical_thinking/README.md) |
| Mind | `the-mind:mind` | [quest_ai_runner/intelligence/mind/area_mind.py](mind/area_mind.py) | [mind](mind/README.md) |
| Subconscious | `the-subconscious:subconscious` | [quest_ai_runner/intelligence/mind/context_intake/planner_context.py](mind/context_intake/planner_context.py) | [subconscious](subconscious/README.md) |
| Quest Intents | `quest-intents:objectives` | [quest_ai_runner/intelligence/higher_mind/objectives/area.py](higher_mind/objectives/area.py) | [objectives](higher_mind/objectives/README.md) |

### Metrics

- Step continuity at cost over multi-step requests (`metric-keep-a-working-stream`): Measures whether every step of a multi-step request acts consistently with what the request established earlier (a refusal, a correction, the resolved request, an earlier finding), at a cost the fast tier can carry. Read in this direction: maximise requests whose every step is consistent; hold the chat judge pass rate; minimise input tokens per request, counting cached tokens apart. Its cases include requests a coding agent completes, so the share the chat completes beside it is read too.; `esoi run keep_a_working_stream --impl mind --sample 3 --max-calls 40`
- Representative long-view carry-through across assigned quests, with nothing outside its branch (`metric-hold-the-long-view`): Measures whether each request a representative handles starts from what its assigned quests and their intents have already settled, and whether that stays inside the representative's branch. Read in this direction: maximise multi-session cases passed (a decline on one assigned quest holds on another, a correction applies, chat and background work agree, no question asked again once declined); allow no item to reach another representative's quests, a sibling intent or another person; add no time before the reply.; `esoi run hold_the_long_view --impl objectives`
- Context handed to the planner (`metric-choose-the-context`): Measures whether the context the area hands over is the context its members chose. Read in this direction: maximise lines that return exactly what the owning member returned; add no model call and no time before the reply.; `esoi run context_choice --impl context_retriever`
- Goal-relevant admission at a precision floor with nothing out of scope (`metric-admit-to-the-mind`): Measures whether the items admitted to the working stream are the ones the request's goal needs. Read in this direction: maximise needed items admitted at or above a precision floor; admit no out-of-scope item; minimise model calls per step.; `esoi run admit_to_the_mind --impl subconscious`
- Quest Intelligence on Quest cases (`metric-quest-intelligence`): One balanced number over Quest cases for the composition of the Intelligence members (Quest Intents, Subconscious, Mind, Nervous System, Critical Thinking, Quest Autopilot and Proactivity), run on Quest-only cases.; `none`
- Cited findings from a large body of records, bounded and cached (`metric-digest-by-need`): Measures whether a need over a large body of records reaches the planner as the few findings that bear on it. Read in this direction: maximise cases where the ids cited are exactly the ones expected, the context and every prompt stay under their caps, the second read makes no model call, and a failed group is reported without failing the read; add no model call to the reply path of a request that needs no digest.; `esoi run digest_by_need --impl digest_by_need`
- Escalation delivery and detail completeness (`metric-escalate-to-a-human`): offline cases with a fake Quest client: assignee fallback chain and never an unaddressed ask, kind, hold or proceed default, deadline, review link, team routing, duplicate open asks, backend failure Read in this direction: maximise the share of escalations that reach a named person with the detail needed to decide; minimise unaddressed and duplicate asks, and default safely to hold when no one answers. Measures delivery and detail, not whether the brain chose to confirm instead of act (that is route-a-message).; `esoi run escalate_to_a_human --impl quest_decision_sink`


*Generated from the CSV files beside this page by `esoi readmes`. Edit the CSV files, not this page.*
