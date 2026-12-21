# Intelligence

**Vision statement:** Each request is understood against what the person is working toward.

Breadcrumb: [Top](../../esoi/README.md) > Intelligence

This sub-intent is an implementation of the solution `quest-intelligence` of its parent intent [`quest-ai-runner`](../../esoi/README.md).

Opportunities: Which request deserves which handling changes as models and the person's intents change, so each part of handling a request is a swappable solution with its own measure.

## How the solutions fit together

Intelligence turns one request into a response. Quest Intents says which of the person's quests the request serves and what the work is for, and in what order its goals come, each period goal being one milestone of a solution. Subconscious prepares what the request needs before it is asked for. Mind thinks the request through step by step. Nervous System watches the run and brings in a person only where only a person can decide. Critical Thinking holds the work to the measure that serves the person's goals, and hands work nobody asked for to Quest Autopilot, which starts it only when the person allows. Quest Autopilot asks Proactivity what standing work is due, from the schedule a quest states and the events Quest reports.

## Diagram

Each arrow points to a solution that uses the outputs of the one it comes from, and its label names those outputs.

```mermaid
flowchart LR
    s0["Prepare information for the Mind<br/>(prepare-information-for-the-mind)"]
    s1["Plan and respond to a request<br/>(plan-and-respond-to-a-request)"]
    s2["Work from the person's quests<br/>(quest-intents)"]
    s0 -->|"ready_context"| s1
    s2 -->|"intent_frame"| s0
```

## Code view

Each solution as a function call: inputs by position, parameters by name, outputs on the left.

```python
ready_context = prepare_information_for_the_mind()
plan_and_respond_to_a_request()
think_critically_about_a_request()
intent_frame = quest_intents(quest_and_message, held_quests=held_quests)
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

### [Prepare information for the Mind](SPECS.md#prepare-information-for-the-mind) (`prepare-information-for-the-mind`)

- **Uses:** [Check goal completion](../../esoi/transitional-hub-parts/SPECS.md#check-goal-completion), [Retrieve context within a token budget](../../esoi/transitional-hub-parts/SPECS.md#retrieve-context-within-a-token-budget), [Work from the person's quests](SPECS.md#quest-intents), [Surface useful information unasked](../../esoi/transitional-hub-parts/SPECS.md#surface-useful-information-unasked), [Plan a request into pieces](../../esoi/transitional-hub-parts/SPECS.md#plan-a-request-into-pieces), [Store and find cards](../../esoi/transitional-hub-parts/SPECS.md#store-and-find-cards), [Choose the context](subconscious/SPECS.md#choose-the-context), [Digest records for a need](subconscious/SPECS.md#digest-records-for-a-need)
- **Used by:** [Plan and respond to a request](SPECS.md#plan-and-respond-to-a-request), [Answer for what the person is working toward](../README.md)
- **Entry call:** `quest_ai_runner.run("prepare-information-for-the-mind", 'rust release')`
- **Selected implementation:** **Subconscious:** Cards are filtered once from the request text at the start of the run; afterwards every observation is admitted, the newest few in full and older ones in one line.
- **Metric:** **[Measure implementations on real cases](SPECS.md#metric-for-prepare-information-for-the-mind):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.3333), (reference-set-check, 0.3333), (resource-metering, 0.3333)]
  - **Measured by:**
    - **[measurement-harness](../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[reference-set-check](../self/measuring_methods/SPECS.md#reference-set-check)**
    - **[resource-metering](../self/measuring_methods/SPECS.md#resource-metering)**

### [Plan and respond to a request](SPECS.md#plan-and-respond-to-a-request) (`plan-and-respond-to-a-request`)

- **Uses:** [Prepare information for the Mind](SPECS.md#prepare-information-for-the-mind), [Call a vendor's model](../../esoi/transitional-hub-parts/SPECS.md#call-a-vendors-model), [Merge context into one view](../../esoi/transitional-hub-parts/SPECS.md#merge-context-into-one-view), [Choose a model for each tier](../../esoi/transitional-hub-parts/SPECS.md#choose-a-model-for-each-tier), [Hold the assistant to what a Quest user meets in a day](../README.md), [Show Quest work and what an answer rests on](mind/SPECS.md#quest-work-shown), [Reply in steps](mind/SPECS.md#reply-in-steps), [Show progress](mind/SPECS.md#show-progress)
- **Used by:** [State an account as it is now](../../esoi/quest-holdings-declaration/SPECS.md#quest-account-truth), [Answer for what the person is working toward](../README.md)
- **Entry call:** `quest_ai_runner.run("plan-and-respond-to-a-request", ...)`
- **Selected implementation:** **Mind:** Each step is a fresh planner call built from the template, the cached head and context layers, the newest observations in full and older ones in one line; from the second step the transcript and the context block are replaced by a short note that refers to step one.
- **Metric:** **[Measure implementations on real cases](SPECS.md#metric-for-plan-and-respond-to-a-request):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.3333), (resource-metering, 0.3333), (judge-response-quality, 0.3333)]
  - **Measured by:**
    - **[measurement-harness](../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[resource-metering](../self/measuring_methods/SPECS.md#resource-metering)**
    - **[Judge response quality](../../esoi/transitional-hub-parts/SPECS.md#judge-response-quality)**

### [Think critically about a request](SPECS.md#think-critically-about-a-request) (`think-critically-about-a-request`)

- **Uses:** [Apply ESOI in a run](critical_thinking/SPECS.md#run-applies-esoi), [Retrieve context within a token budget](../../esoi/transitional-hub-parts/SPECS.md#retrieve-context-within-a-token-budget), [Guide toward longer-term outcomes](../../esoi/transitional-hub-parts/SPECS.md#guide-toward-longer-term-outcomes), [Send a decision to the person it belongs to](../../esoi/request-and-decision-routing/SPECS.md#quest-decision-requests), [Take in Quest requests](../consciousness/SPECS.md#quest-requests), [Change a quest as asked, once](../world/tools/SPECS.md#quest-change-executor), [Delegate work to agent sessions](../../esoi/transitional-hub-parts/SPECS.md#delegate-work-to-agent-sessions), [Run Quest work unasked when allowed](../../esoi/run-and-cost-declaration/SPECS.md#quest-autopilot)
- **Used by:** [Answer for what the person is working toward](../README.md)
- **Entry call:** `quest_ai_runner.run("think-critically-about-a-request", ...)`
- **Selected implementation:** **Critical Thinking:** Around every deep goal the slice is found, the metric is read before and after by the runner's meters, rows go to the ledger, and a changed run with nothing on record is asked once and otherwise marked missing; chat turns and in-process work are not covered.
- **Metric:** **[Measure implementations on real cases](../SPECS.md#metric-for-think-critically-about-a-request):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 1)]
  - **Measured by:**
    - **[measurement-harness](../self/measuring_methods/SPECS.md#measurement-harness)**

### [Work from the person's quests](SPECS.md#quest-intents) (`quest-intents`)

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
- **Uses:** [Learn from feedback](../consciousness/feedback_learning/README.md), [Remember across requests](../../esoi/transitional-hub-parts/SPECS.md#remember-across-requests), [Call a vendor's model](../../esoi/transitional-hub-parts/SPECS.md#call-a-vendors-model), [Guide toward longer-term outcomes](../../esoi/transitional-hub-parts/SPECS.md#guide-toward-longer-term-outcomes), [Retrieve context within a token budget](../../esoi/transitional-hub-parts/SPECS.md#retrieve-context-within-a-token-budget), [Put each request with its fitting representative](../../esoi/request-and-decision-routing/SPECS.md#quest-representatives), [Surface useful information unasked](../../esoi/transitional-hub-parts/SPECS.md#surface-useful-information-unasked), [Store and find cards](../../esoi/transitional-hub-parts/SPECS.md#store-and-find-cards), [Prioritize what competes for attention](../../esoi/transitional-hub-parts/SPECS.md#prioritize-what-competes-for-attention)
- **Used by:** [Put each request with its fitting representative](../../esoi/request-and-decision-routing/SPECS.md#quest-representatives), [Prepare information for the Mind](SPECS.md#prepare-information-for-the-mind), [Answer for what the person is working toward](../README.md)
- **Entry call:** `quest_ai_runner.run("quest-intents", ...)`
- **Selected implementation:** **Quest Intents:** Conversation recall, recent context, feedback guidance, predictions, reflections and quest cards are each read separately at the start of a request and prepended to the context block, fenced per quest or global; a representative's learned notes and context preferences are read with no scope; declined proposals arrive from the host's escalation history.
- **Metric:** **[Measure implementations on real cases](SPECS.md#metric-for-work-from-the-persons-quests):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.5), (resource-metering, 0.5)]
  - **Measured by:**
    - **[measurement-harness](../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[resource-metering](../self/measuring_methods/SPECS.md#resource-metering)**

## One level below

This intent is implemented by the sub-intents and solutions below it; each shows whether it goes deeper.

- **[Critical Thinking](critical_thinking/README.md)** (sub-intent): The AI checks its work against what success means for the person.
- **[Mind](mind/README.md)** (sub-intent): Each request is thought through step by step from everything its work has established so far.
- **[Subconscious](subconscious/README.md)** (sub-intent): The right part of a person's own knowledge is already in mind when they ask.
- **[Quest Intents](higher_mind/objectives/README.md)** (sub-intent): The AI works from the person's quests.

## Solutions from a library

- [Prepare information for the Mind](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/README.md) (`prepare-information-for-the-mind`): Finds and prepares information for the Mind. Adopted from the library `hub`.
- [Plan and respond to a request](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/README.md) (`plan-and-respond-to-a-request`): What the planning and responding AI can see for one request and how it outputs plans, requests and communications. Adopted from the library `hub`.
- [Think critically about a request](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/README.md) (`think-critically-about-a-request`): Applies ESOI to a request as the work runs: it says what success means and holds the result to it, and it weighs each judgement made on the way (the target set, the approach taken, the decision kept, the goal called met) by how likely it is to hold, on the evidence behind it, read in this request's context, and the perspectives considered, so recorded outcomes can test the reasoning. Adopted from the library `hub`.
- [Track live objectives](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/higher_mind/README.md) (`quest-intents`): The live hierarchy of intents and goals across requests. Specializes the library `hub`.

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
