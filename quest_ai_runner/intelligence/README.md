# Intelligence

**Vision statement:** Each request is understood against what the person is working toward.

Breadcrumb: [Top](../../esoi/README.md) > Intelligence

This sub-intent is an implementation of the solution `quest-intelligence` of its parent intent [`quest-ai-runner`](../../esoi/README.md).

**Opportunities:** Which request deserves which handling changes as models and the person's intents change, so each part of handling a request is a swappable solution with its own measure.

**Description:** A request read against the person's intents, its context chosen, thought through and held to a measure.

**Advantages:** One handle reads a request against the person's intents, chooses its context, thinks it through and measures the work.

**Disadvantages:** Each line only hands a request to its member, so it adds a hop and no logic of its own.

**Artifacts:** [quest_ai_runner/intelligence/flow.py](flow.py)

## Already decided

These hold until whoever decided changes them (`esoi override`). Don't start on what was ruled out: ask them first.

- **[Plan and respond to a request](SPECS.md#plan-and-respond-to-a-request):** one_record, because: The hub's request flow is the only way a request is answered: it scored 30 of 30 where the old loop scored 16 to 18 on the same requests (2026-12-25 by Joshua)
  - Ruled out: Carried Message Stream per Request (Proposed), because: The old request loop is removed and the hub's request flow answers every turn and task. Last commit holding this code: fadee15a21e828bd4f9692a5184be5aca2207b3a
  - Ruled out: Carried Stream with Compaction (Proposed), because: The old request loop is removed and the hub's request flow answers every turn and task. Last commit holding this code: fadee15a21e828bd4f9692a5184be5aca2207b3a
  - Ruled out: Rebuilt Prompt per Step with the Context Re-Sent from Cache, because: The old request loop is removed and the hub's request flow answers every turn and task. Last commit holding this code: fadee15a21e828bd4f9692a5184be5aca2207b3a
- **[Think critically about a request](SPECS.md#think-critically-about-a-request):** In use: Critical Thinking
  - Ruled out: Every Request Measured by Code (Built, Not Selected), because: The old request loop is removed and the hub's request flow answers every turn and task. Last commit holding this code: fadee15a21e828bd4f9692a5184be5aca2207b3a
- **[Signal risks before risky steps](SPECS.md#signal-risks-before-risky-steps):** Ruled out: No-Judgement Digest Probe, because: The old request loop is removed and the hub's request flow answers every turn and task. Last commit holding this code: fadee15a21e828bd4f9692a5184be5aca2207b3a
  - Ruled out: Live Overseer Model Arm, because: The old request loop is removed and the hub's request flow answers every turn and task. Last commit holding this code: fadee15a21e828bd4f9692a5184be5aca2207b3a
  - Ruled out: Digest-Driven Overseer, because: The old request loop is removed and the hub's request flow answers every turn and task. Last commit holding this code: fadee15a21e828bd4f9692a5184be5aca2207b3a

## How the solutions fit together

Intelligence turns one request into a response. Quest Intents says which of the person's quests the request serves and what the work is for, and in what order its goals come, each period goal being one milestone of a solution. Subconscious prepares what the request needs before it is asked for. Mind thinks the request through step by step. Nervous System watches the run and brings in a person only where only a person can decide. Critical Thinking holds the work to the measure that serves the person's goals, and hands work nobody asked for to Quest Autopilot, which starts it only when the person allows. Quest Autopilot asks Proactivity what standing work is due, from the schedule a quest states and the events Quest reports.

## Definitions

- **Hub** ([defined in Quest AI Runner](../../esoi/README.md)): The AI Hub of Hubs, the shared library that does the thinking any product could use: choosing what to read, planning, calling AI models, checking the work and learning from corrections.
- **Quest** ([defined in Quest AI Runner](../../esoi/README.md)): The app where a person keeps what they are working toward, with its goals, habits, notes and tasks.
- **A quest** ([defined in Quest AI Runner](../../esoi/README.md)): One thing a person is working toward in Quest, with everything recorded about it.
- **Representative** ([defined in Quest AI Runner](../../esoi/README.md)): The AI character that answers for a person or a team in Quest.

## Diagram

Each arrow points to a solution that uses the outputs of the one it comes from, and its label names those outputs.

```mermaid
flowchart LR
    accTitle: How the solutions of Intelligence connect
    accDescr: 3 solutions and 2 arrows. Each arrow runs from a solution to one that uses what it gives. The list below the diagram says the same in words.
    s0["Prepare information for the Mind<br/>(prepare-information-for-the-mind)"]
    s1["Plan and respond to a request<br/>(plan-and-respond-to-a-request)"]
    s2["Work from the person's quests<br/>(quest-intents)"]
    s0 -->|"ready_context"| s1
    s2 -->|"intent_frame"| s0
```

The same in words:

- Prepare information for the Mind gives ready context to Plan and respond to a request
- Work from the person's quests gives intent frame to Prepare information for the Mind

## Code view

Each solution as a function call: inputs by position, parameters by name, outputs on the left.

```python
ready_context = prepare_information_for_the_mind()
plan_and_respond_to_a_request()
think_critically_about_a_request()
signal_risks_before_risky_steps()
due_triggers = start_standing_work_when_due()
intent_frame = quest_intents(quest_and_message, held_quests=held_quests)
found = use_what_the_person_already_has(request, source, ask)
```

## Problems and ideals

**Problems**

- **[Answers Not Tied To The Person's Goal](SPECS.md#prob-quest-answer-not-tied-to-my-goal):** Asked how Quest could help, what a feature is for, or whether it is worth it, Quest AI can answer with a list of everything Quest has, or with a generic description, instead of the few features that fit this person's goal and circumstance, or it can assume a circumstance the person did not give.
- **[Work Cut Off From Its Purpose](SPECS.md#prob-work-misses-its-why):** Replies, experiments and finished work are chosen and judged from the quest alone, not from the top intent and metrics the quest serves, so effort can drift from what the person cares about most and gaps under an intent can go unnoticed.

**Ideals**

- **[Purposeful Work](SPECS.md#ideal-purposeful-work):** Every piece of work names the ideal or gap it serves and is judged by that intent's metric.
- **[Goal-Fitted Answer](SPECS.md#ideal-quest-answer-fits-my-goal):** When a person asks what Quest can do for them, the answer picks the few features that fit their own goal and circumstance and says why each helps, instead of listing everything.
- **[Permitted Timing](SPECS.md#ideal-permitted-timing):** Background work happens exactly when the person's settings allow and never otherwise.

## Solutions

### [Prepare information for the Mind](SPECS.md#prepare-information-for-the-mind) ([`prepare-information-for-the-mind`](SPECS.md#prepare-information-for-the-mind))

- **Uses:** [Check goal completion](critical_thinking/SPECS.md#check-goal-completion), [Retrieve context within a token budget](subconscious/context_retriever/SPECS.md#retrieve-context-within-a-token-budget), [Work from the person's quests](SPECS.md#quest-intents), [Surface useful information unasked](subconscious/SPECS.md#surface-useful-information-unasked), [Plan a request into pieces](mind/SPECS.md#plan-a-request-into-pieces), [Store and find cards](../body/internal_context/SPECS.md#store-and-find-cards), `@esoi/evolve-python-code`, [Propose cards from files](subconscious/SPECS.md#propose-cards-from-files), [Choose the context](subconscious/SPECS.md#choose-the-context), [Digest records for a need](subconscious/SPECS.md#digest-records-for-a-need), [Offer steps that similar requests needed](subconscious/SPECS.md#offer-steps-that-similar-requests-needed)
- **Used by:** [Plan and respond to a request](SPECS.md#plan-and-respond-to-a-request), [Answer for what the person is working toward](../README.md)
- **Entry call:** `quest_ai_runner.run("prepare-information-for-the-mind", 'rust release')`
- **Selected implementation:** **[Subconscious](subconscious/README.md):** Cards are filtered once from the request text at the start of the run; afterwards every observation is admitted, the newest few in full and older ones in one line.
- **Latest result:** `subconscious`, 44% (4 of 9 cases), 2026-11-03
- **Metric:** **[Measure implementations on real cases](SPECS.md#metric-for-prepare-information-for-the-mind):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.3333), (reference-set-check, 0.3333), (resource-metering, 0.3333)]
  - **Measured by:**
    - **[measurement-harness](../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[reference-set-check](../self/measuring_methods/SPECS.md#reference-set-check)**
    - **[resource-metering](../self/measuring_methods/SPECS.md#resource-metering)**

### [Plan and respond to a request](SPECS.md#plan-and-respond-to-a-request) ([`plan-and-respond-to-a-request`](SPECS.md#plan-and-respond-to-a-request))

- **Uses:** [Prepare information for the Mind](SPECS.md#prepare-information-for-the-mind), [Call a vendor's model](../world/model_plumbing/SPECS.md#call-a-vendors-model), [Merge context into one view](mind/SPECS.md#merge-context-into-one-view), `@esoi/evolve-python-code`
- **Used by:** [State an account as it is now](../../esoi/quest-holdings-declaration/SPECS.md#quest-account-truth), [Answer for what the person is working toward](../README.md)
- **Entry call:** No entry declared
- **Selected implementation:** `one_record`
  - **Who chose it:** chosen 2026-12-25 by Joshua, written down by an AI agent: The hub's request flow is the only way a request is answered: it scored 30 of 30 where the old loop scored 16 to 18 on the same requests
- **Metric:** **[Measure implementations on real cases](SPECS.md#metric-for-plan-and-respond-to-a-request):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.3333), (resource-metering, 0.3333), (judge-response-quality, 0.3333)]
  - **Measured by:**
    - **[measurement-harness](../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[resource-metering](../self/measuring_methods/SPECS.md#resource-metering)**
    - **[Judge response quality](critical_thinking/SPECS.md#judge-response-quality)**

#### Top implementations of Plan and respond to a request

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Rebuilt Prompt per Step with the Context Re-Sent from Cache (`rebuilt_full_context`, retired) | 100% (14 of 14 cases) | $0.0689 |  |
| 2 | `mind` | 86% (12 of 14 cases) | $0.0778 |  |

How sure: not yet. The lead of `rebuilt_full_context` over `mind` could be chance, and more cases would settle it.

The one in use is chosen at the deciding stage of the cascade (see the leaderboard), which can differ from the latest run ranked here.

**How it is scored:** **[Measure implementations on real cases](SPECS.md#metric-for-plan-and-respond-to-a-request)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### [Think critically about a request](SPECS.md#think-critically-about-a-request) ([`think-critically-about-a-request`](SPECS.md#think-critically-about-a-request))

- **Uses:** [Apply ESOI in a run](critical_thinking/SPECS.md#run-applies-esoi), [Retrieve context within a token budget](subconscious/context_retriever/SPECS.md#retrieve-context-within-a-token-budget), [Guide toward longer-term outcomes](higher_mind/objectives/SPECS.md#guide-toward-longer-term-outcomes), `@esoi/evolve-python-code`, [Send a decision to the person it belongs to](../../esoi/request-and-decision-routing/SPECS.md#quest-decision-requests), [Take in Quest requests](../consciousness/SPECS.md#quest-requests), [Change a quest as asked, once](../world/tools/SPECS.md#quest-change-executor), [Delegate work to agent sessions](../world/tools/SPECS.md#delegate-work-to-agent-sessions), [Run Quest work unasked when allowed](../../esoi/run-and-cost-declaration/SPECS.md#quest-autopilot), [Apply changes to ESOI specifications](critical_thinking/SPECS.md#apply-changes-to-esoi-specifications), [Translate success into metrics](critical_thinking/SPECS.md#translate-success-into-metrics), [Check goal completion](critical_thinking/SPECS.md#check-goal-completion), [Judge response quality](critical_thinking/SPECS.md#judge-response-quality), [Check a decision with independent views](critical_thinking/SPECS.md#check-a-decision-with-independent-views)
- **Used by:** [Answer for what the person is working toward](../README.md)
- **Entry call:** `quest_ai_runner.run("think-critically-about-a-request", ...)`
- **Selected implementation:** **[Critical Thinking](critical_thinking/README.md):** Around every deep goal the slice is found, the metric is read before and after by the runner's meters, rows go to the ledger, and a changed run with nothing on record is asked once and otherwise marked missing; chat turns and in-process work are not covered.
- **Latest result:** Critical Thinking (`critical_thinking`), 33% (4 of 12 cases), 2026-11-06
- **Metric:** **[Measure implementations on real cases](../SPECS.md#metric-for-think-critically-about-a-request):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 1)]
  - **Measured by:**
    - **[measurement-harness](../self/measuring_methods/SPECS.md#measurement-harness)**

### [Signal risks before risky steps](SPECS.md#signal-risks-before-risky-steps) ([`signal-risks-before-risky-steps`](SPECS.md#signal-risks-before-risky-steps))

- **Uses:** [Check goal completion](critical_thinking/SPECS.md#check-goal-completion), [Choose a model for each tier](../world/model_plumbing/SPECS.md#choose-a-model-for-each-tier), [Send a decision to the person it belongs to](../../esoi/request-and-decision-routing/SPECS.md#quest-decision-requests), `@esoi/evolve-python-code`, [Call a vendor's model](../world/model_plumbing/SPECS.md#call-a-vendors-model)
- **Used by:** [Answer for what the person is working toward](../README.md)
- **Entry call:** `quest_ai_runner.run("signal-risks-before-risky-steps", 'delete the old backup folder')`
- **Selected implementation:** None selected
- **Metric:** **[Measure implementations on real cases](../../esoi/SPECS.md#metric-for-signal-risks-before-risky-steps):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.3333), (labelled-answer-check, 0.3333), (scripted-check, 0.3333)]
  - **Measured by:**
    - **[measurement-harness](../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[labelled-answer-check](../self/measuring_methods/SPECS.md#labelled-answer-check)**
    - **[scripted-check](../self/measuring_methods/SPECS.md#scripted-check)**

#### Top implementations of Signal risks before risky steps

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | No-Judgement Digest Probe (`digest_probe`, retired) | 100% (16 of 16 cases) | free |  |
| 2 | Live Overseer Model Arm (`live_model`, retired) | 88% (14 of 16 cases) | $0.0010 |  |
| 3 | No Overseer (Configuration Off) (`no_overseer`) | 38% (6 of 16 cases) | free |  |

How sure: not yet. The lead of `digest_probe` over `live_model` could be chance, and more cases would settle it.

**How it is scored:** **[Measure implementations on real cases](../../esoi/SPECS.md#metric-for-signal-risks-before-risky-steps)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### [Start standing work when due](SPECS.md#start-standing-work-when-due) ([`start-standing-work-when-due`](SPECS.md#start-standing-work-when-due))

- **Used by:** [Run Quest work unasked when allowed](../../esoi/run-and-cost-declaration/SPECS.md#quest-autopilot), [Answer for what the person is working toward](../README.md)
- **Entry call:** No entry declared
- **Selected implementation:** None selected

### [Work from the person's quests](SPECS.md#quest-intents) ([`quest-intents`](SPECS.md#quest-intents))

**Purpose:** Make the AI work from the person's quests.

**Approach:** Hold the quests and their intents as the view each representative acts from, and frame work with the intent behind it. The goals under an intent are of three levels, each ordered by the hub's Prioritization (Quest's arm calls the hub's and adds only Quest's rules): a solution's milestones (the hub's concept), a quest's period goals (each for a particular solution or strategy on the quest) and the day's goals, which are tasks. One to one: a period goal is a milestone of the solution it is for, linked by Quest's spec_solution_id (a goal's spec_metric_id and metric_target_value are optional, so a goal with no metric value is still a milestone); its order is its milestone's, with no ranking of its own. A goal that names no solution yet is asked about once, never given a second milestone; the day's tasks sit under the period goal they serve.

**Application question:** What quests should your assistant hold and work from?

**Out of scope:** Which representative holds a quest (Quest Representatives); remembering conversations (Long-Term Memory); moving the intent forward (Intent Evolution); which quest a message belongs to (Place On A Quest).

- **Problems:**
  - **[Work Cut Off From Its Purpose](SPECS.md#prob-work-misses-its-why):** Replies, experiments and finished work are chosen and judged from the quest alone, not from the top intent and metrics the quest serves, so effort can drift from what the person cares about most and gaps under an intent can go unnoticed.
  - **[Answers Not Tied To The Person's Goal](SPECS.md#prob-quest-answer-not-tied-to-my-goal):** Asked how Quest could help, what a feature is for, or whether it is worth it, Quest AI can answer with a list of everything Quest has, or with a generic description, instead of the few features that fit this person's goal and circumstance, or it can assume a circumstance the person did not give.
- **Ideals:**
  - **[Purposeful Work](SPECS.md#ideal-purposeful-work):** Every piece of work names the ideal or gap it serves and is judged by that intent's metric.
  - **[Goal-Fitted Answer](SPECS.md#ideal-quest-answer-fits-my-goal):** When a person asks what Quest can do for them, the answer picks the few features that fit their own goal and circumstance and says why each helps, instead of listing everything.
- **Uses:** [Learn from feedback](../consciousness/feedback_learning/README.md), [Remember across requests](higher_mind/objectives/SPECS.md#remember-across-requests), [Call a vendor's model](../world/model_plumbing/SPECS.md#call-a-vendors-model), [Guide toward longer-term outcomes](higher_mind/objectives/SPECS.md#guide-toward-longer-term-outcomes), [Retrieve context within a token budget](subconscious/context_retriever/SPECS.md#retrieve-context-within-a-token-budget), [Put each request with its fitting representative](../../esoi/request-and-decision-routing/SPECS.md#quest-representatives), [Surface useful information unasked](subconscious/SPECS.md#surface-useful-information-unasked), [Store and find cards](../body/internal_context/SPECS.md#store-and-find-cards), [Prioritize what competes for attention](../consciousness/SPECS.md#prioritize-what-competes-for-attention), `@esoi/evolve-python-code`, [Guide toward the long-term goal](higher_mind/objectives/SPECS.md#guide-toward-the-long-term-goal), [Know what is next on a person's quests](higher_mind/objectives/next_on_quests/README.md)
- **Used by:** [Put each request with its fitting representative](../../esoi/request-and-decision-routing/SPECS.md#quest-representatives), [Prepare information for the Mind](SPECS.md#prepare-information-for-the-mind), [Answer for what the person is working toward](../README.md)
- **Entry call:** `quest_ai_runner.run("quest-intents", ...)`
- **Selected implementation:** **[Quest Intents](higher_mind/objectives/README.md):** Conversation recall, recent context, feedback guidance, predictions, reflections and quest cards are each read separately at the start of a request and prepended to the context block, fenced per quest or global; a representative's learned notes and context preferences are read with no scope; declined proposals arrive from the host's escalation history.
- **Latest result:** Quest Intents (`objectives`), 87% (13 of 15 cases), 2026-11-03
- **Metric:** **[Measure implementations on real cases](SPECS.md#metric-for-work-from-the-persons-quests):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.5), (resource-metering, 0.5)]
  - **Measured by:**
    - **[measurement-harness](../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[resource-metering](../self/measuring_methods/SPECS.md#resource-metering)**

### [Use what the person already has](SPECS.md#use-what-the-person-already-has) ([`use-what-the-person-already-has`](SPECS.md#use-what-the-person-already-has))

**Purpose:** Keep an answer or a piece of work from building a second time what the person already has in one of their own projects.

**Approach:** Look at a ranked few of the solutions in the person's own projects before proposing a new one, and let one call say that none fits.

**Out of scope:** Ranking the solutions and holding the indexes (the host does both), a quest's own solutions, and writing to another project.

- **Problems:**
  - **[Work Cut Off From Its Purpose](SPECS.md#prob-work-misses-its-why):** Replies, experiments and finished work are chosen and judged from the quest alone, not from the top intent and metrics the quest serves, so effort can drift from what the person cares about most and gaps under an intent can go unnoticed.
- **Ideals:**
  - **[Purposeful Work](SPECS.md#ideal-purposeful-work):** Every piece of work names the ideal or gap it serves and is judged by that intent's metric.
- **Uses:** `@esoi/evolve-python-code`
- **Used by:** [Answer for what the person is working toward](../README.md)
- **Entry call:** `local_solution(request, source, ask)`
- **Selected implementation:** **[Ranked Few, Then One Call](SPECS.md#use-what-the-person-already-hasranked_then_one_call):** The host ranks, one fast call names a number or zero, and code reads the number.
- **Metric:** **[Check answers against labels](SPECS.md#metric-for-use-what-the-person-already-has):** Show the people who rely on an implementation's answers how well it does on cases it has not seen.
  - **Formula:** [(labelled-answer-check, 0.5), (resource-metering, 0.5)]
  - **Measured by:**
    - **[labelled-answer-check](../self/measuring_methods/SPECS.md#labelled-answer-check)**
    - **[resource-metering](../self/measuring_methods/SPECS.md#resource-metering)**

#### Top implementations of Use what the person already has

| Implementation | Result | In use |
|---|---|---|
| Ranked Few, Then One Call (`ranked_then_one_call`) | not measured | selected |

*No implementation has a recorded result yet, so the choice is not backed by a measurement.*

**How it is scored:** **[Check answers against labels](SPECS.md#metric-for-use-what-the-person-already-has)**. Show the people who rely on an implementation's answers how well it does on cases it has not seen.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

## One level below

This intent is implemented by the sub-intents and solutions below it; each shows whether it goes deeper. A link to SPECS.md goes to a solution with no page of its own: its full specification, with its implementations, is there.

- **[Critical Thinking](critical_thinking/README.md)** (sub-intent): The AI checks its work against what success means for the person.
- **[Mind](mind/README.md)** (sub-intent): Each request is thought through step by step from everything its work has established so far.
- **[Subconscious](subconscious/README.md)** (sub-intent): The right part of a person's own knowledge is already in mind when they ask.
- **[Quest Intents](higher_mind/objectives/README.md)** (sub-intent): The AI works from the person's quests.
- **[Plan and respond to a request](SPECS.md#plan-and-respond-to-a-request)**
- **[Signal risks before risky steps](SPECS.md#signal-risks-before-risky-steps)**
- **[Start standing work when due](SPECS.md#start-standing-work-when-due)**
- **[Use what the person already has](SPECS.md#use-what-the-person-already-has)**: Keep an answer or a piece of work from building a second time what the person already has in one of their own projects.

## Solutions from a library

- [Prepare information for the Mind](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/README.md) (`prepare-information-for-the-mind`): Finds and prepares information for the Mind. Adopted from the library `hub`.
- [Plan and respond to a request](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/README.md) (`plan-and-respond-to-a-request`): What the planning and responding AI can see for one request and how it outputs plans, requests and communications. Adopted from the library `hub`.
- [Think critically about a request](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/README.md) (`think-critically-about-a-request`): Applies ESOI to a request as the work runs: it says what success means and holds the result to it, and it weighs each judgement made on the way (the target set, the approach taken, the decision kept, the goal called met) by how likely it is to hold, on the evidence behind it, read in this request's context, and the perspectives considered, so recorded outcomes can test the reasoning. Adopted from the library `hub`.
- [Signal risks before risky steps](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/README.md) (`signal-risks-before-risky-steps`): Watches a run and raises the top risk signals for each step, most important first, each with a severity, a risk class and a reason, when a step cannot be undone or belongs to a person, and leaves ordinary work alone. Adopted from the library `hub`.
- [Start standing work when due](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/README.md) (`start-standing-work-when-due`): Says which of the system's standing schedules are due, by calendar period in their own zone, on the days of the week and at the time of day a schedule keeps (with a grace window), by a requested run or by an event since the last run, so the system acts without being asked. Adopted from the library `hub`.

## Metrics

- **[Measure implementations on real cases](SPECS.md#metric-for-choose-the-context):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use. (leader `context_retriever`, 2 of 2 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-answer-for-what-the-person-is-working-toward):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
- **[Measure implementations on real cases](SPECS.md#metric-for-digest-records-for-a-need):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use. (leader `digest_by_need`, 3 of 3 cases)
- **[Measure implementations on real cases](nervous_system/SPECS.md#metric-for-send-a-decision-to-the-person-it-belongs-to):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use. (leader `quest_decision_sink`, 15 of 15 cases)

## Specification files

- Specifications beside the code: [quest_ai_runner/intelligence/nervous_system](nervous_system/README.md), [quest_ai_runner/intelligence/proactivity](proactivity/README.md)
- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)
- Specifications: [intent.csv](intent.csv), [problems.csv](problems.csv), [ideals.csv](ideals.csv), [solutions.csv](solutions.csv), [implementations.csv](implementations.csv), [metrics.csv](metrics.csv)
- This intent's solutions, problems and ideals are kept in the folders beside the code listed above; `esoi specs where ID` names the file of any specification
- Diagram page: [diagram.md](diagram.md)

*Generated from the CSV files beside this page by `esoi readmes`. Edit the CSV files, not this page.*
