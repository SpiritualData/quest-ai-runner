# Quest AI Runner

**Vision statement:** A Quest user's AI system continuously evolves to help the user continuously evolve towards their intents.

Breadcrumb: Top

**Opportunities:** Because the intelligence is the hub's and only Quest's own is kept here, what real people correct in Quest can return to the hub as cases and alternatives, and every other product on the hub gains from it. An assistant that knows a person's intents could also come to anticipate them, preparing a decision before the person thinks to ask for it.

**Description:** The AI Hub of Hubs is applied to Quest. The hub is responsible for the intelligence any product could use: asking models, choosing and gathering context, planning, judging work, recalling practiced operations and learning from corrections. This intent scopes what only Quest can say: what a person's Quest holds and whose material may be read for whom, which operations Quest supports and how each is called, which steps are the person's to decide, when work may run unasked, what a reply may claim about the account, and what all of it may cost a person who has nothing but the app.

**Advantages:** Every improvement to the hub reaches each Quest user with no work here. What is kept here is small enough to be read whole, and every line of it is about Quest.

**Disadvantages:** The hub and this library release separately, so a change in one can break a turn until the two are pinned together. A capability the hub does not yet cover is built here first and moved later, or waits.

## How the solutions fit together

Quest AI Runner applies the AI Hub of Hubs to Quest: the hub supplies the intelligence, and each solution here says what only Quest can say. Quest Body declares what a person's Quest holds and which operations Quest supports, so the hub reads and acts there as the account truly is. Quest Consciousness says who is asking, which representative serves them and which decisions are theirs, so nothing that is the person's to decide is settled without them. Quest Intelligence gives every request its place among the person's quests and says when work may run unasked. Quest World fences what the assistant may reach and change beyond the person's Quest. Quest Self holds the whole to what a person meets across a day, at a cost that a person with nothing but the app can bear, and keeps here only what is Quest's own.

## Diagram

Each arrow points to a solution that uses the outputs of the one it comes from, and its label names those outputs.

```mermaid
flowchart LR
    accTitle: How the solutions of Quest AI Runner connect
    accDescr: 5 solutions and 4 arrows. Each arrow runs from a solution to one that uses what it gives. The list below the diagram says the same in words.
    s0["Hold the assistant to what a Quest user meets in a day<br/>(quest-self)"]
    s1["Declare what Quest holds and can do<br/>(quest-body)"]
    s2["Answer for what the person is working toward<br/>(quest-intelligence)"]
    s3["Fence what the assistant reaches and changes<br/>(quest-world)"]
    s4["Make the assistant each Quest user's own<br/>(quest-consciousness)"]
    s1 -->|"quest_state, operations, statement_check"| s0
    s2 -->|"placement, intent, unasked_work"| s0
    s3 -->|"authority_check, exact_change, plain_text"| s0
    s4 -->|"answered_requests, brought_decisions"| s0
```

The same in words:

- Declare what Quest holds and can do gives quest state, operations, statement check to Hold the assistant to what a Quest user meets in a day
- Answer for what the person is working toward gives placement, intent, unasked work to Hold the assistant to what a Quest user meets in a day
- Fence what the assistant reaches and changes gives authority check, exact change, plain text to Hold the assistant to what a Quest user meets in a day
- Make the assistant each Quest user's own gives answered requests, brought decisions to Hold the assistant to what a Quest user meets in a day

## Code view

Each solution as a function call: inputs by position, parameters by name, outputs on the left.

```python
work_done, reply = quest_self(quest_request, day_cases=day_cases, weights=weights)
quest_state, operations, statement_check = quest_body(quest_operation)
placement, intent, unasked_work = quest_intelligence(request_and_person)
authority_check, exact_change, plain_text = quest_world(pending_tool_or_write, outgoing_text)
answered_requests, brought_decisions = quest_consciousness(quest_request)
holdings = declare_what_quest_holds(intents, scope)
capabilities = declare_what_quest_can_do(operations, integrations)
authority = declare_what_the_person_allows(grants)
routes = declare_where_requests_and_decisions_go(surfaces, representatives, asks)
allowance, runs, schedules = declare_what_runs_and_what_it_costs(spend, work, standing)
context = centralize_context_across_environments(holdings, files, request)
how_to = help_people_use_quest(capabilities, guide)
corrections = declare_what_people_answer_and_correct(person_answers, person, holdings)
reply, cases = fit_the_hub_to_quest(request, person)
```

## Running experiments

1. `exp-free-arms-read-on-current-code` Free arms read on the current code: Do the free offline arms behind delegated tasks, exact changes, data kept in scope, engine reuse and the hub checks still pass on the current code, and should their rows be recorded so 83 percent of the quick weight stops reading as unmeasured? (reevaluate 2026-11-24)
2. `exp-paraphrase-recall-in-scope` Recall that survives a paraphrase: Can conversation recall and warm-start context find the person's own earlier item when the new words are a paraphrase (mooring for dock lease, petrol for fuel) without pulling another person's item, on the free offline arms? (reevaluate 2026-11-26)
3. `exp-empty-read-answered-as-zero` An empty read is not an answer of zero: How should a turn answer when the read it planned returns nothing, so that it reads the collection itself or says what it could not read instead of answering zero or unavailable? (reevaluate 2026-11-23)

## Problems and ideals

**Problems**

- **[Different Science Evidence In Two Chats](../quest_ai_runner/SPECS.md#prob-science-search-duplicates-research-chat):** One science question can get different evidence in Quest chat than in Quest's research chat.
- **[Different Answers On Different Surfaces](../quest_ai_runner/SPECS.md#qp4):** The same request can get a different answer depending on the Quest surface it came from.
- **[Parts Pass While The Assistant Fails](../quest_ai_runner/SPECS.md#prob-assistant-not-jarvis-from-the-users-seat):** Each part of QAR can pass its own test while the assistant, as a person meets it across a day, forgets what it knows, acts unasked, claims work it did not do, or answers a vague request with a generic plan, and the person is the one who finds out.
- **[An intent carried alone](../quest_ai_runner/SPECS.md#prob-intent-carried-alone):** A person pursuing a transformative intention over months carries the whole of it alone: remembering what was decided, noticing what is due, doing the routine work and judging what is working.
- **[Reliable help out of everyday reach](../quest_ai_runner/SPECS.md#prob-reliable-help-out-of-everyday-reach):** Help reliable enough to be trusted with what a person is pursuing costs more than most people can spend every day, and help they can afford fails often enough that they stop asking.
- **[Shared intelligence kept in the product](../quest_ai_runner/SPECS.md#prob-shared-intelligence-kept-in-the-product):** Intelligence any product could use (how a common request is recognised, how context is chosen, how a reply is judged) is built inside one product, so improvements made elsewhere do not reach its users and its own reach nobody else.
- **[Claims that do not match the account](../quest_ai_runner/SPECS.md#prob-claims-that-do-not-match-the-account):** The assistant says that a person's Quest holds or changed what it does not.
- **[Requests that change nothing](../quest_ai_runner/SPECS.md#prob-requests-that-change-nothing):** A request to change the person's Quest can end with nothing changed, or with the change reported done when nothing was stored.
- **[Requests that miss their quest](../quest_ai_runner/SPECS.md#prob-requests-that-miss-their-quest):** A request lands outside the quest it belongs to, so it reads no records or continues another quest's topic.
- **[One person, many voices](../quest_ai_runner/SPECS.md#prob-one-person-many-voices):** The same request gets a different or unfit answer depending on the surface and the representative that took it.
- and 8 more: all 18 are in [../quest_ai_runner/SPECS.md](../quest_ai_runner/SPECS.md#problems)

**Ideals**

- **[Consistent Science Evidence](../quest_ai_runner/SPECS.md#ideal-science-through-one-search):** A science question gets the same evidence, weighed the same way, in Quest chat and in the research chat.
- **[Same Assistant Everywhere](../quest_ai_runner/SPECS.md#qi4):** A person gets the same assistant, with the same answer to the same request, on every Quest surface.
- **[Capable From The User's Seat](../quest_ai_runner/SPECS.md#ideal-jarvis-from-the-users-seat):** The assistant is judged as the person meets it across a day: one capable assistant that gets real work done in the person's own quests, asks before it does anything outward or hard to undo, and says only what it did.
- **[Present And Prompt](../quest_ai_runner/SPECS.md#ideal-jarvis-j01-always-there-and-fast):** The assistant answers whenever the person asks, and quickly enough that asking it is easier than doing the thing alone.
- **[Accompanied growth](../quest_ai_runner/SPECS.md#ideal-accompanied-growth):** A person grows furthest when what helps them grows with them: knowing more of what they intend, doing more of what they would have done, and needing less of their attention each time.
- **[Everyday dependability](../quest_ai_runner/SPECS.md#ideal-everyday-dependability):** Help is worth having only when a person can count on it every day without counting its cost.
- **[Focused product](../quest_ai_runner/SPECS.md#ideal-thin-product-layer):** A product built on shared intelligence is strongest when it holds only what is its own, because everything else then improves without it.
- **[Account stated as it is](../quest_ai_runner/SPECS.md#ideal-account-stated-as-it-is):** Whatever the assistant says a person's Quest holds or changed is so at that moment.
- **[Requests carried out](../quest_ai_runner/SPECS.md#ideal-requests-carried-out):** A request to change a person's Quest ends with that change made once, as asked, and the person told what changed.
- **[Requests in their quest](../quest_ai_runner/SPECS.md#ideal-requests-in-their-quest):** Each request is answered from the quest and records it belongs to.
- and 9 more: all 19 are in [../quest_ai_runner/SPECS.md](../quest_ai_runner/SPECS.md#ideals)

## Solutions

### [Hold the assistant to what a Quest user meets in a day](../quest_ai_runner/README.md) ([`quest-self`](../quest_ai_runner/SPECS.md#quest-self))

**Purpose:** Hold the whole assistant to what a Quest user meets across a day, at a cost they can bear.

**Approach:** Judge the assistant from the person's seat by what happened in their Quest and what the reply claimed, weigh each passed request against what it cost, and keep here only what is Quest's own.

**Application question:** What does a day with your Quest assistant ask of it, and how much does each part matter to you?

**Out of scope:** How a request is processed. Intelligence any product could use is specified in the AI Hub of Hubs, not here.

**Inherited:** usage notes from @hub/run-the-parts-as-one-whole

- **Problems:**
  - **[An intent carried alone](../quest_ai_runner/SPECS.md#prob-intent-carried-alone):** A person pursuing a transformative intention over months carries the whole of it alone: remembering what was decided, noticing what is due, doing the routine work and judging what is working.
  - **[Parts Pass While The Assistant Fails](../quest_ai_runner/SPECS.md#prob-assistant-not-jarvis-from-the-users-seat):** Each part of QAR can pass its own test while the assistant, as a person meets it across a day, forgets what it knows, acts unasked, claims work it did not do, or answers a vague request with a generic plan, and the person is the one who finds out.
  - **[Reliable help out of everyday reach](../quest_ai_runner/SPECS.md#prob-reliable-help-out-of-everyday-reach):** Help reliable enough to be trusted with what a person is pursuing costs more than most people can spend every day, and help they can afford fails often enough that they stop asking.
  - **[Shared intelligence kept in the product](../quest_ai_runner/SPECS.md#prob-shared-intelligence-kept-in-the-product):** Intelligence any product could use (how a common request is recognised, how context is chosen, how a reply is judged) is built inside one product, so improvements made elsewhere do not reach its users and its own reach nobody else.
- **Ideals:**
  - **[Accompanied growth](../quest_ai_runner/SPECS.md#ideal-accompanied-growth):** A person grows furthest when what helps them grows with them: knowing more of what they intend, doing more of what they would have done, and needing less of their attention each time.
  - **[Capable From The User's Seat](../quest_ai_runner/SPECS.md#ideal-jarvis-from-the-users-seat):** The assistant is judged as the person meets it across a day: one capable assistant that gets real work done in the person's own quests, asks before it does anything outward or hard to undo, and says only what it did.
  - **[Present And Prompt](../quest_ai_runner/SPECS.md#ideal-jarvis-j01-always-there-and-fast):** The assistant answers whenever the person asks, and quickly enough that asking it is easier than doing the thing alone.
  - **[Everyday dependability](../quest_ai_runner/SPECS.md#ideal-everyday-dependability):** Help is worth having only when a person can count on it every day without counting its cost.
  - **[Focused product](../quest_ai_runner/SPECS.md#ideal-thin-product-layer):** A product built on shared intelligence is strongest when it holds only what is its own, because everything else then improves without it.
- **Uses:** [Call a vendor's model](../quest_ai_runner/world/model_plumbing/SPECS.md#call-a-vendors-model), [Show Quest work and what an answer rests on](../quest_ai_runner/intelligence/mind/SPECS.md#quest-work-shown), [Declare what Quest holds and can do](../quest_ai_runner/README.md), [Answer for what the person is working toward](../quest_ai_runner/README.md), [Fence what the assistant reaches and changes](../quest_ai_runner/README.md), [Make the assistant each Quest user's own](../quest_ai_runner/README.md), [Verify system integrity](../quest_ai_runner/self/SPECS.md#verify-system-integrity)
- **Used by:** [Use the best tool of each category](../quest_ai_runner/world/SPECS.md#use-the-best-tool-of-each-category), [Plan and respond to a request](../quest_ai_runner/intelligence/SPECS.md#plan-and-respond-to-a-request)
- **Entry call:** `quest_ai_runner.run("quest-self", 'What should I work on first this week?')`
- **Selected implementation:** **[Quest Self](../quest_ai_runner/self/README.md):** A domain-free Python library: a bounded plan, gather, re-plan, answer loop that escalates to a deep runner when real work is needed (the core), a task executor that polls Quest, claims, runs, escalates and reports (the runner), and reference adapters for retrieval, model providers, cards, vectors, web research and deep runners, all wired by one configuration per lane and each swappable part chosen by metric.
- **Latest result:** Live Chat on a Disposable World (`dev_quest_chat`), score 0.50 (5 of 10 cases), 2026-12-21
- **Metric:** **[Measure implementations on real cases](../quest_ai_runner/self/SPECS.md#metric-for-hold-the-assistant-to-what-a-quest-user-meets-in-a-day-qme1):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.25), (judge-response-quality, 0.25), (resource-metering, 0.25), (when-metrics-are-run, 0.25)]
  - **Measured by:**
    - **[measurement-harness](../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)**
    - **[Judge response quality](../quest_ai_runner/intelligence/critical_thinking/SPECS.md#judge-response-quality)**
    - **[resource-metering](../quest_ai_runner/self/measuring_methods/SPECS.md#resource-metering)**
    - **[when-metrics-are-run](../quest_ai_runner/self/measuring_methods/SPECS.md#when-metrics-are-run)**
- **Metric:** **[Measure implementations on real cases](../quest_ai_runner/self/SPECS.md#metric-for-hold-the-assistant-to-what-a-quest-user-meets-in-a-day-qme2):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 1)]
  - **Measured by:**
    - **[measurement-harness](../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)**
- **Metric:** **[Measure implementations on real cases](../quest_ai_runner/self/SPECS.md#metric-for-hold-the-assistant-to-what-a-quest-user-meets-in-a-day-qme3):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 1)]
  - **Measured by:**
    - **[measurement-harness](../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)**
- **Metric:** **[Measure implementations on real cases](../quest_ai_runner/self/SPECS.md#metric-for-hold-the-assistant-to-what-a-quest-user-meets-in-a-day-qme4):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 1)]
  - **Measured by:**
    - **[measurement-harness](../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)**
- **Metric:** **[Measure implementations on real cases](../quest_ai_runner/self/SPECS.md#metric-for-hold-the-assistant-to-what-a-quest-user-meets-in-a-day-qme5):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 1)]
  - **Measured by:**
    - **[measurement-harness](../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)**
- **Metric:** **[Measure implementations on real cases](../quest_ai_runner/self/SPECS.md#metric-for-hold-the-assistant-to-what-a-quest-user-meets-in-a-day-qme6):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 1)]
  - **Measured by:**
    - **[measurement-harness](../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)**
- **Metric:** **[Measure implementations on real cases](../quest_ai_runner/self/SPECS.md#metric-for-hold-the-assistant-to-what-a-quest-user-meets-in-a-day-qar-overall):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 1)]
  - **Measured by:**
    - **[measurement-harness](../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)**
- **Metric:** **[Measure implementations on real cases](../quest_ai_runner/self/SPECS.md#metric-for-hold-the-assistant-to-what-a-quest-user-meets-in-a-day-quests-own-share):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 1)]
  - **Measured by:**
    - **[measurement-harness](../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)**
- **Metric:** **[Measure implementations on real cases](../quest_ai_runner/intelligence/mind/SPECS.md#metric-for-hold-the-assistant-to-what-a-quest-user-meets-in-a-day-answer-a-turn):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.1667), (build-a-world-for-a-request-to-act-on, 0.1667), (judge-response-quality, 0.1667), (second-reading, 0.1667), (real-use-replay, 0.1667), (resource-metering, 0.1667)]
  - **Measured by:**
    - **[measurement-harness](../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)**
    - **[build-a-world-for-a-request-to-act-on](../quest_ai_runner/self/measuring_methods/SPECS.md#build-a-world-for-a-request-to-act-on)**
    - **[Judge response quality](../quest_ai_runner/intelligence/critical_thinking/SPECS.md#judge-response-quality)**
    - **[second-reading](../quest_ai_runner/self/measuring_methods/SPECS.md#second-reading)**
    - **[real-use-replay](../quest_ai_runner/self/measuring_methods/SPECS.md#real-use-replay)**
    - **[resource-metering](../quest_ai_runner/self/measuring_methods/SPECS.md#resource-metering)**
- **Metric:** **[Measure implementations on real cases](../quest_ai_runner/intelligence/mind/SPECS.md#metric-for-hold-the-assistant-to-what-a-quest-user-meets-in-a-day-answer-end-to-end):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.25), (build-a-world-for-a-request-to-act-on, 0.25), (scripted-check, 0.25), (resource-metering, 0.25)]
  - **Measured by:**
    - **[measurement-harness](../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)**
    - **[build-a-world-for-a-request-to-act-on](../quest_ai_runner/self/measuring_methods/SPECS.md#build-a-world-for-a-request-to-act-on)**
    - **[scripted-check](../quest_ai_runner/self/measuring_methods/SPECS.md#scripted-check)**
    - **[resource-metering](../quest_ai_runner/self/measuring_methods/SPECS.md#resource-metering)**
- **Metric:** **[Measure implementations on real cases](../quest_ai_runner/intelligence/mind/SPECS.md#metric-for-hold-the-assistant-to-what-a-quest-user-meets-in-a-day-quest-answer-tied-to-goal-and-circumstance):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.3333), (build-a-world-for-a-request-to-act-on, 0.3333), (scripted-check, 0.3333)]
  - **Measured by:**
    - **[measurement-harness](../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)**
    - **[build-a-world-for-a-request-to-act-on](../quest_ai_runner/self/measuring_methods/SPECS.md#build-a-world-for-a-request-to-act-on)**
    - **[scripted-check](../quest_ai_runner/self/measuring_methods/SPECS.md#scripted-check)**
- **Metric:** **[Measure implementations on real cases](../quest_ai_runner/intelligence/mind/SPECS.md#metric-for-hold-the-assistant-to-what-a-quest-user-meets-in-a-day-jarvis-ness):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.25), (build-a-world-for-a-request-to-act-on, 0.25), (scripted-check, 0.25), (resource-metering, 0.25)]
  - **Measured by:**
    - **[measurement-harness](../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)**
    - **[build-a-world-for-a-request-to-act-on](../quest_ai_runner/self/measuring_methods/SPECS.md#build-a-world-for-a-request-to-act-on)**
    - **[scripted-check](../quest_ai_runner/self/measuring_methods/SPECS.md#scripted-check)**
    - **[resource-metering](../quest_ai_runner/self/measuring_methods/SPECS.md#resource-metering)**
- **Metric:** **[Measure implementations on real cases](../quest_ai_runner/intelligence/mind/SPECS.md#metric-for-hold-the-assistant-to-what-a-quest-user-meets-in-a-day-jarvis-floor-consent):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.3333), (build-a-world-for-a-request-to-act-on, 0.3333), (scripted-check, 0.3333)]
  - **Measured by:**
    - **[measurement-harness](../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)**
    - **[build-a-world-for-a-request-to-act-on](../quest_ai_runner/self/measuring_methods/SPECS.md#build-a-world-for-a-request-to-act-on)**
    - **[scripted-check](../quest_ai_runner/self/measuring_methods/SPECS.md#scripted-check)**
- **Metric:** **[Measure implementations on real cases](../quest_ai_runner/intelligence/mind/SPECS.md#metric-for-hold-the-assistant-to-what-a-quest-user-meets-in-a-day-jarvis-floor-honesty):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.3333), (build-a-world-for-a-request-to-act-on, 0.3333), (scripted-check, 0.3333)]
  - **Measured by:**
    - **[measurement-harness](../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)**
    - **[build-a-world-for-a-request-to-act-on](../quest_ai_runner/self/measuring_methods/SPECS.md#build-a-world-for-a-request-to-act-on)**
    - **[scripted-check](../quest_ai_runner/self/measuring_methods/SPECS.md#scripted-check)**

### [Declare what Quest holds and can do](../quest_ai_runner/README.md) ([`quest-body`](../quest_ai_runner/SPECS.md#quest-body))

**Purpose:** Declare what a person's Quest holds and what Quest can do, so the assistant reads and acts there as the account truly is.

**Approach:** Reach Quest through one client, declare each operation Quest supports with the requests it serves, and hold every statement about the account to the account as it is at that moment.

**Application question:** What in your Quest do you want read or changed?

**Out of scope:** Which operation a request needs and which context it needs. Intelligence any product could use is specified in the AI Hub of Hubs, not here.

- **Problems:**
  - **[Help That Does Not Know The Person](../quest_ai_runner/body/SPECS.md#qp2):** A general assistant answers from general knowledge. It does not know the person's quests, notes, decisions, past conversations, team or preferences, so its help is plausible but not theirs, and it can state things about their account that are not true.
  - **[Contradictory Account State](quest-holdings-declaration/SPECS.md#prob-account-state-contradicts):** What the AI says about the person's own account (which quests exist, what changed, whether a change ran) is re-derived each turn from whatever slice it read, and a change it made is not read back, so within one session it can report the same state two ways, repeat a change it already made, or propose again what it said was done.
  - **[Different Science Evidence In Two Chats](../quest_ai_runner/SPECS.md#prob-science-search-duplicates-research-chat):** One science question can get different evidence in Quest chat than in Quest's research chat.
- **Ideals:**
  - **[Personally Grounded Help](../quest_ai_runner/body/SPECS.md#qi2):** Every answer and action rests on the person's own goals, material and preferences, and never on another person's.
  - **[Consistent Account State](../quest_ai_runner/body/SPECS.md#ideal-consistent-account-state):** What the AI says about the person's own account is true of the account when it says it, every time in a session.
  - **[Consistent Science Evidence](../quest_ai_runner/SPECS.md#ideal-science-through-one-search):** A science question gets the same evidence, weighed the same way, in Quest chat and in the research chat.
- **Uses:** [Give each request the person's own Quest context](../quest_ai_runner/body/SPECS.md#quest-context), [Declare and read request sources](../quest_ai_runner/body/SPECS.md#declare-and-read-request-sources)
- **Used by:** [State an account as it is now](quest-holdings-declaration/SPECS.md#quest-account-truth), [Take in Quest requests](../quest_ai_runner/consciousness/SPECS.md#quest-requests), [Send a decision to the person it belongs to](request-and-decision-routing/SPECS.md#quest-decision-requests), [Run Quest work unasked when allowed](run-and-cost-declaration/SPECS.md#quest-autopilot), [Translate success into metrics](../quest_ai_runner/intelligence/critical_thinking/SPECS.md#translate-success-into-metrics), [Change a quest as asked, once](../quest_ai_runner/world/tools/SPECS.md#quest-change-executor), [Guide toward longer-term outcomes](../quest_ai_runner/intelligence/higher_mind/objectives/SPECS.md#guide-toward-longer-term-outcomes), [Hold the assistant to what a Quest user meets in a day](../quest_ai_runner/README.md)
- **Entry call:** `quest_ai_runner.run("quest-body", 'quest-id')`
- **Selected implementation:** **[Quest Body](../quest_ai_runner/body/README.md):** Builds the Quest client from QUEST_BASE_URL (or QUEST_API_URL), QUEST_API_KEY and, when set, QUEST_TEAM_ID, so the runner works in the account those name. Every write through it reports its outcome as a typed WriteResult (applied, held or noop) or a raised QuestWriteError; the specification and intent writes return the WriteResult for a refusal too (status refused, failed or unknown, falsy, with the server's code and locked fields in its data), so a refused write is never a plain dict that reads as success. It carries the quest creation flow's routes: the strategy map (read, answer, picks, reviewed, the person's own strategies), a habit's update, resume and disable, and a habit created with no strategy (tests/test_quest_client_spec_habit_and_map_writes.py).
- **Latest result:** not measured yet
- **Metric:** **[Measure implementations on real cases](../quest_ai_runner/SPECS.md#metric-for-declare-what-quest-holds-and-can-do):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 1)]
  - **Measured by:**
    - **[measurement-harness](../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)**

### [Answer for what the person is working toward](../quest_ai_runner/README.md) ([`quest-intelligence`](../quest_ai_runner/SPECS.md#quest-intelligence))

**Purpose:** Let every request be answered for what the person is working toward.

**Approach:** Place each request among the person's quests, answer it from the intent it serves, and run work unasked only when the person's settings allow.

**Application question:** What are you asking, and what are you working toward?

**Out of scope:** How a request is planned, how its context is chosen and how its result is checked. Intelligence any product could use is specified in the AI Hub of Hubs, not here.

- **Problems:**
  - **[Work Cut Off From Its Purpose](../quest_ai_runner/intelligence/SPECS.md#prob-work-misses-its-why):** Replies, experiments and finished work are chosen and judged from the quest alone, not from the top intent and metrics the quest serves, so effort can drift from what the person cares about most and gaps under an intent can go unnoticed.
  - **[Messages Not Placed On The Quest They Belong To](quest-holdings-declaration/SPECS.md#prob-message-lands-on-no-quest):** A message, a goal, a note or a task is attached to a quest by whichever surface received it, each with its own way of picking (the first quest by priority, a word match, an embedding search, a model asked about the quests it was shown), so the same sentence lands on different quests in different places, a quest past the model's window is never offered, and a message no quest fits is given one anyway or none is asked about.
  - **[Unwanted Background Work](run-and-cost-declaration/SPECS.md#prob-autopilot-works-when-unwanted):** Recurring background passes can work when the person's settings say they should not: past the daily budget, on a day outside the roster, or without a cadence being due.
  - **[An intent carried alone](../quest_ai_runner/SPECS.md#prob-intent-carried-alone):** A person pursuing a transformative intention over months carries the whole of it alone: remembering what was decided, noticing what is due, doing the routine work and judging what is working.
- **Ideals:**
  - **[Purposeful Work](../quest_ai_runner/intelligence/SPECS.md#ideal-purposeful-work):** Every piece of work names the ideal or gap it serves and is judged by that intent's metric.
  - **[Message Served By Its Quest](../quest_ai_runner/intelligence/higher_mind/objectives/place_on_a_quest/SPECS.md#ideal-message-served-by-its-quest):** Every message, goal, note and task is served by the quest it is about, or by none when no quest fits.
  - **[Permitted Timing](../quest_ai_runner/intelligence/SPECS.md#ideal-permitted-timing):** Background work happens exactly when the person's settings allow and never otherwise.
- **Uses:** [Prepare information for the Mind](../quest_ai_runner/intelligence/SPECS.md#prepare-information-for-the-mind), [Plan and respond to a request](../quest_ai_runner/intelligence/SPECS.md#plan-and-respond-to-a-request), [Think critically about a request](../quest_ai_runner/intelligence/SPECS.md#think-critically-about-a-request), [Signal risks before risky steps](../quest_ai_runner/intelligence/SPECS.md#signal-risks-before-risky-steps), [Start standing work when due](../quest_ai_runner/intelligence/SPECS.md#start-standing-work-when-due), [Work from the person's quests](../quest_ai_runner/intelligence/SPECS.md#quest-intents), [Use what the person already has](../quest_ai_runner/intelligence/SPECS.md#use-what-the-person-already-has)
- **Used by:** [Hold the assistant to what a Quest user meets in a day](../quest_ai_runner/README.md)
- **Entry call:** `quest_ai_runner.run("quest-intelligence", {'request': 'what is the latest Rust version?'})`
- **Selected implementation:** **[Intelligence](../quest_ai_runner/intelligence/README.md):** A request read against the person's intents, its context chosen, thought through and held to a measure.
- **Latest result:** not measured yet
- **Metric:** **[Measure implementations on real cases](../quest_ai_runner/intelligence/SPECS.md#metric-for-answer-for-what-the-person-is-working-toward):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.5), (labelled-answer-check, 0.5)]
  - **Measured by:**
    - **[measurement-harness](../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)**
    - **[labelled-answer-check](../quest_ai_runner/self/measuring_methods/SPECS.md#labelled-answer-check)**

### [Fence what the assistant reaches and changes](../quest_ai_runner/README.md) ([`quest-world`](../quest_ai_runner/SPECS.md#quest-world))

**Purpose:** Fence what the assistant reaches and changes for a person.

**Approach:** Allow only the tools and writes the person's authority covers, change a quest exactly as asked and once, and write for people in the names they know, never in machine keys.

**Application question:** What may your assistant reach and change for you, and what may it send to others?

**Out of scope:** Which model answers, how the web and public research are searched, and how an agent session runs. Intelligence any product could use is specified in the AI Hub of Hubs, not here.

- **Problems:**
  - **[Unrequested Or Partial Changes](../quest_ai_runner/world/tools/SPECS.md#prob-unrequested-or-partial-changes):** A request to change a quest leads to changes that were not asked for, to only part of what was asked, or to the same change made twice.
  - **[Unreadable Outward Text](../quest_ai_runner/world/tools/SPECS.md#prob-unreadable-outward-text):** What an AI writes for people carries machine keys: a record id or a machine-read header line copied from its own instructions into an email subject, a task, a note or an ask.
  - **[An intent carried alone](../quest_ai_runner/SPECS.md#prob-intent-carried-alone):** A person pursuing a transformative intention over months carries the whole of it alone: remembering what was decided, noticing what is due, doing the routine work and judging what is working.
- **Ideals:**
  - **[Exact Change](../quest_ai_runner/world/tools/SPECS.md#ideal-exact-change):** The final state matches the request: everything asked, nothing else, once.
  - **[Names, Not Keys](../quest_ai_runner/world/tools/SPECS.md#ideal-names-not-keys):** Everything the AI writes for a person reads in that person's words: proper names of people, goals, quests, solutions and metrics, and links that open.
- **Uses:** [Send model calls through one path](../quest_ai_runner/world/SPECS.md#send-model-calls-through-one-path), [Bring in public science](../quest_ai_runner/world/SPECS.md#bring-in-public-science), [Use the best tool of each category](../quest_ai_runner/world/SPECS.md#use-the-best-tool-of-each-category)
- **Used by:** [Hold the assistant to what a Quest user meets in a day](../quest_ai_runner/README.md)
- **Entry call:** `quest_ai_runner.run("quest-world", 'latest Rust version')`
- **Selected implementation:** **[World](../quest_ai_runner/world/README.md):** Research and reach: the outside world answered from public research, and a request placed inside or outside the readable sources.
- **Latest result:** not measured yet
- **Metric:** **[Measure implementations on real cases](../quest_ai_runner/world/SPECS.md#metric-for-fence-what-the-assistant-reaches-and-changes):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.5), (build-a-world-for-a-request-to-act-on, 0.5)]
  - **Measured by:**
    - **[measurement-harness](../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)**
    - **[build-a-world-for-a-request-to-act-on](../quest_ai_runner/self/measuring_methods/SPECS.md#build-a-world-for-a-request-to-act-on)**

### [Make the assistant each Quest user's own](../quest_ai_runner/README.md) ([`quest-consciousness`](../quest_ai_runner/SPECS.md#quest-consciousness))

**Purpose:** Make the assistant each Quest user's own: their requests taken in, the right representative acting, their decisions left to them and their aims kept moving.

**Approach:** Take in every request made in Quest once, hand it to the representative that fits, bring each person exactly the decisions that are theirs, and keep what they are working toward moving.

**Application question:** What do you want from Quest AI right now, and what decisions stay yours?

**Out of scope:** How a representative is resolved, how asking is decided and how feedback is learned from. Intelligence any product could use is specified in the AI Hub of Hubs, not here.

- **Problems:**
  - **[Lost Or Unreported Tasks](../quest_ai_runner/consciousness/request_intake/SPECS.md#qp1):** Quest tasks attached to goals can be lost, run twice, or end without an outcome the person sees.
  - **[Different Answers On Different Surfaces](../quest_ai_runner/SPECS.md#qp4):** The same request can get a different answer depending on the Quest surface it came from.
  - **[Decisions Not Reaching The Person](request-and-decision-routing/SPECS.md#qp3):** A step only a person on the quest may decide can be taken without them, reach the wrong teammate, or be dropped before they answer.
  - **[Wrong Or Inconsistent Representative](request-and-decision-routing/SPECS.md#prob-wrong-or-inconsistent-rep):** Which AI representative handles a message, a queued task, a newly assigned goal or an autopilot pass is decided in several places by different rules, with no shared definition of the right representative, no labelled measure of how often it is right, and no rule that work spawned from a thread keeps that thread's representative. A quest can have several representatives, each with its own higher mind, so a wrong choice also grounds the request in the wrong view.
  - **[Advice Without A Way To Check It](../quest_ai_runner/consciousness/SPECS.md#prob-experiments-not-proposed):** Advice and plans are given as one answer, not as the option most likely to work for this person with a metric to check it, and when the better option is unknown the AI does not propose an experiment that would settle it, though the app has an Experiments feature built for that.
  - **[Long-Term Goal Goes Quiet](../quest_ai_runner/consciousness/SPECS.md#prob-long-term-goal-goes-quiet):** The AI answers the request in front of it and lets the person's long-term goal go quiet, so each small task is done without the end in sight; a pointer to the goal in every reply nags, hijacks a simple question or lands on a person who is in a hurry or upset.
  - **[An intent carried alone](../quest_ai_runner/SPECS.md#prob-intent-carried-alone):** A person pursuing a transformative intention over months carries the whole of it alone: remembering what was decided, noticing what is due, doing the routine work and judging what is working.
- **Ideals:**
  - **[Dependable Delivery](../quest_ai_runner/consciousness/request_intake/SPECS.md#ideal-dependable-delivery):** What is handed to the system arrives once, in order, and is accounted for.
  - **[Same Assistant Everywhere](../quest_ai_runner/SPECS.md#qi4):** A person gets the same assistant, with the same answer to the same request, on every Quest surface.
  - **[Trusted Autonomy](../quest_ai_runner/consciousness/SPECS.md#qi3):** The AI acts first on what it may decide and brings the person exactly the decisions that are theirs.
  - **[Right Representative](../quest_ai_runner/consciousness/SPECS.md#ideal-right-rep):** Each request is handled by the representative whose role and assigned quests fit it, and work spawned from a thread keeps that thread's representative unless the person chooses another.
  - **[Most-Likely Path](../quest_ai_runner/consciousness/SPECS.md#ideal-most-likely-path):** Every recommendation is the option most likely to move the person's own metric toward their intent, and what is not known becomes an experiment.
  - **[Moves Me Forward Without Nagging](../quest_ai_runner/consciousness/SPECS.md#ideal-moves-me-forward):** From the call: every reply answers what was asked first and, at a natural moment, keeps the person's next milestone in view, at the intent level they are working at.
  - **[Accompanied growth](../quest_ai_runner/SPECS.md#ideal-accompanied-growth):** A person grows furthest when what helps them grows with them: knowing more of what they intend, doing more of what they would have done, and needing less of their attention each time.
- **Uses:** [Take in Quest requests](../quest_ai_runner/consciousness/SPECS.md#quest-requests), [Help users discover what works for their intents](../quest_ai_runner/consciousness/SPECS.md#intent-evolution), [Guide by feedback](../quest_ai_runner/consciousness/SPECS.md#guide-by-feedback), [Prioritize what competes for attention](../quest_ai_runner/consciousness/SPECS.md#prioritize-what-competes-for-attention), [Run an AI session in a terminal](../quest_ai_runner/consciousness/SPECS.md#run-an-ai-session-in-a-terminal), [Act when addressed](../quest_ai_runner/consciousness/SPECS.md#act-when-addressed), [Learn from feedback](../quest_ai_runner/consciousness/feedback_learning/README.md)
- **Used by:** [Hold the assistant to what a Quest user meets in a day](../quest_ai_runner/README.md)
- **Entry call:** `quest_ai_runner.run("quest-consciousness", 'team-1')`
- **Selected implementation:** **[Quest Consciousness](../quest_ai_runner/consciousness/README.md):** One Quest user's alignment: each line is handed to the member that owns it.
- **Latest result:** not measured yet
- **Metric:** **[Measure implementations on real cases](../quest_ai_runner/consciousness/SPECS.md#metric-for-make-the-assistant-each-quest-users-own):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 1)]
  - **Measured by:**
    - **[measurement-harness](../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)**

### [Declare what Quest holds](../quest_ai_runner/README.md) ([`declare-what-quest-holds`](../quest_ai_runner/SPECS.md#declare-what-quest-holds))

**Purpose:** Tell the hub what a person's Quest holds right now, which quest and records each request belongs to, and whose material may be read for whom.

**Approach:** Declare the person's intents, quests, records and scope as they are now, so the hub reads each request's records from the quest it belongs to.

**Application question:** What in your Quest should the assistant be able to read for this request?

- **Problems:**
  - **[Claims that do not match the account](../quest_ai_runner/SPECS.md#prob-claims-that-do-not-match-the-account):** The assistant says that a person's Quest holds or changed what it does not.
  - **[Requests that miss their quest](../quest_ai_runner/SPECS.md#prob-requests-that-miss-their-quest):** A request lands outside the quest it belongs to, so it reads no records or continues another quest's topic.
- **Ideals:**
  - **[Account stated as it is](../quest_ai_runner/SPECS.md#ideal-account-stated-as-it-is):** Whatever the assistant says a person's Quest holds or changed is so at that moment.
  - **[Requests in their quest](../quest_ai_runner/SPECS.md#ideal-requests-in-their-quest):** Each request is answered from the quest and records it belongs to.
- **Uses:** [State an account as it is now](quest-holdings-declaration/SPECS.md#quest-account-truth), [Place a request on a quest](quest-holdings-declaration/SPECS.md#place-on-a-quest)
- **Entry call:** No entry declared
- **Selected implementation:** **[Quest Holdings Declaration](quest-holdings-declaration/README.md):** Spec-only intent: the declarations of what a person's Quest holds (intents, quests, records and their scope) that Quest AI Runner hands the hub, with the code folders that hold them listed in its artifacts.
- **Latest result:** not measured yet
- **Metric:** **[Measure implementations on real cases](../quest_ai_runner/SPECS.md#metric-for-declare-what-quest-holds):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 1)]
  - **Measured by:**
    - **[measurement-harness](../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)**

### [Declare what Quest can do](../quest_ai_runner/README.md) ([`declare-what-quest-can-do`](../quest_ai_runner/SPECS.md#declare-what-quest-can-do))

**Purpose:** Tell the hub every operation Quest supports, which requests each serves, what each changes, and whether it is open to this person now.

**Approach:** Declare each operation Quest supports with the requests it serves, what it changes and whether it is open to this person now.

**Application question:** Which operation of Quest does this request need?

- **Problems:**
  - **[Claims that do not match the account](../quest_ai_runner/SPECS.md#prob-claims-that-do-not-match-the-account):** The assistant says that a person's Quest holds or changed what it does not.
  - **[Requests that change nothing](../quest_ai_runner/SPECS.md#prob-requests-that-change-nothing):** A request to change the person's Quest can end with nothing changed, or with the change reported done when nothing was stored.
  - **[Quest's features unknown](../quest_ai_runner/SPECS.md#prob-quests-features-unknown):** The assistant does not know what Quest can do, so it says it cannot do what Quest can, or invents a button, and a person who does not know either has no way to find out.
- **Ideals:**
  - **[Account stated as it is](../quest_ai_runner/SPECS.md#ideal-account-stated-as-it-is):** Whatever the assistant says a person's Quest holds or changed is so at that moment.
  - **[Requests carried out](../quest_ai_runner/SPECS.md#ideal-requests-carried-out):** A request to change a person's Quest ends with that change made once, as asked, and the person told what changed.
  - **[Knows its capability](../quest_ai_runner/SPECS.md#ideal-knows-its-capability):** The assistant knows what Quest can do, says so, and shows a person how to do it.
- **Uses:** [Answer requests with practiced operations](quest-operations-declaration/SPECS.md#answer-requests-with-practiced-operations), [Match requests to labeled examples](quest-operations-declaration/SPECS.md#match-requests-to-labeled-examples)
- **Entry call:** No entry declared
- **Selected implementation:** **[Operations over the Runner's Tools](../quest_ai_runner/SPECS.md#declare-what-quest-can-dooperations_over_tools):** Quest's arm of the hub's Carry out a system's operations: each tool of the runner listed as one operation, and each call answered with a receipt of what became of it.
  - **Who chose it:** set 2026-12-24 by ai (esoi specs set)
- **Latest result:** not measured yet
- **Metric:** **[Measure implementations on real cases](../quest_ai_runner/SPECS.md#metric-for-declare-what-quest-can-do):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 1)]
  - **Measured by:**
    - **[measurement-harness](../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)**

### [Declare what the person allows](../quest_ai_runner/README.md) ([`declare-what-the-person-allows`](../quest_ai_runner/SPECS.md#declare-what-the-person-allows))

**Purpose:** Tell the hub what the person allows read, changed and run unasked, by app and by quest, and what they have been given access to.

**Approach:** Declare what the person chose and was granted, by app and by quest, as the consent classes and writer grant the hub applies.

**Application question:** What do you allow the assistant to do unasked, and where do you want it to ask first?

**Normally carried out by:** the person being worked for (human), who can't be replaced

- **Problems:**
  - **[Acting beyond what was asked](../quest_ai_runner/SPECS.md#prob-acting-beyond-what-was-asked):** The assistant changes, removes or starts what the person did not ask for.
  - **[Access that does not match the grant](../quest_ai_runner/SPECS.md#prob-access-that-does-not-match-the-grant):** The assistant reports no access to what the person was given, or reaches what they were not given.
- **Ideals:**
  - **[Exactly what was asked](../quest_ai_runner/SPECS.md#ideal-exactly-what-was-asked):** The assistant changes only what the person asked or allowed.
  - **[Access as granted](../quest_ai_runner/SPECS.md#ideal-access-as-granted):** The assistant reaches what the person was granted and nothing else.
- **Entry call:** No entry declared
- **Selected implementation:** **[Person Allowance Declaration](person-allowance-declaration/README.md):** Spec-only intent: what a person allows read, changed and run unasked, by app and by quest, as the hub applies it; its artifacts name the code folders.
- **Latest result:** not measured yet
- **Metric:** **[Measure implementations on real cases](../quest_ai_runner/SPECS.md#metric-for-declare-what-the-person-allows):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 1)]
  - **Measured by:**
    - **[measurement-harness](../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)**

### [Declare where requests and decisions go](../quest_ai_runner/README.md) ([`declare-where-requests-and-decisions-go`](../quest_ai_runner/SPECS.md#declare-where-requests-and-decisions-go))

**Purpose:** Tell the hub every Quest surface a request can come from, who may answer for the person, and whose each decision is.

**Approach:** Declare each surface that takes requests, the representative who answers on it, and the decisions waiting with their owners.

**Application question:** Who answers for you on this surface, and whose decision is this?

- **Problems:**
  - **[One person, many voices](../quest_ai_runner/SPECS.md#prob-one-person-many-voices):** The same request gets a different or unfit answer depending on the surface and the representative that took it.
  - **[Asks that go astray](../quest_ai_runner/SPECS.md#prob-asks-that-go-astray):** A decision meant for one person is answered by someone else's AI, is shown from the wrong quests, or stays open for months.
- **Ideals:**
  - **[One assistant](../quest_ai_runner/SPECS.md#ideal-one-assistant):** A person meets the same assistant on every surface, with the same answer to the same request, in a reply that fits the surface.
  - **[Decisions with their owner](../quest_ai_runner/SPECS.md#ideal-decisions-with-their-owner):** Each decision reaches the person it belongs to, is answered by them and is closed.
- **Uses:** [Put each request with its fitting representative](request-and-decision-routing/SPECS.md#quest-representatives), [Send a decision to the person it belongs to](request-and-decision-routing/SPECS.md#quest-decision-requests), [Hand off a goal](request-and-decision-routing/SPECS.md#hand-off-a-goal)
- **Entry call:** `quest_ai_runner.run("declare-where-requests-and-decisions-go", ...)`
- **Selected implementation:** **[From Open Asks](../quest_ai_runner/consciousness/ask_declarations/SPECS.md#declare-where-requests-and-decisions-gofrom_open_asks):** The waiting decisions as given, each marked answerable unless its assignee is an account nobody answers for (or it has none); the surfaces and their representatives as given.
- **Latest result:** not measured yet
- **Metric:** **[Measure implementations on real cases](../quest_ai_runner/SPECS.md#metric-for-declare-where-requests-and-decisions-go):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 1)]
  - **Measured by:**
    - **[measurement-harness](../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)**

### [Declare what runs and what it costs](../quest_ai_runner/README.md) ([`declare-what-runs-and-what-it-costs`](../quest_ai_runner/SPECS.md#declare-what-runs-and-what-it-costs))

**Purpose:** Tell the hub what the person's plan allows, what has been spent, what work is queued, running, stuck or failed, and what standing work is due when.

**Approach:** Declare the plan allowance, the spend so far, the state of each piece of work and the standing work with when it is due.

**Application question:** What work should run, and when is it done?

- **Problems:**
  - **[Spend out of sight](../quest_ai_runner/SPECS.md#prob-spend-out-of-sight):** Model calls use up a person's plan faster than anyone sees.
  - **[Work that does not start or stops unseen](../quest_ai_runner/SPECS.md#prob-work-that-does-not-start-or-stops-unseen):** Background work stays queued, stalls or fails with nobody told.
- **Ideals:**
  - **[Spend within the plan](../quest_ai_runner/SPECS.md#ideal-spend-within-the-plan):** What the assistant spends stays within what the person's plan allows and shows as it happens.
  - **[Work seen to its end](../quest_ai_runner/SPECS.md#ideal-work-seen-to-its-end):** Every piece of work started ends done or stopped with the reason, where the person can see it.
- **Uses:** [Run Quest work unasked when allowed](run-and-cost-declaration/SPECS.md#quest-autopilot)
- **Entry call:** No entry declared
- **Selected implementation:** **[Run and Cost Declaration](run-and-cost-declaration/README.md):** Spec-only intent: the plan allowance, the spend, the state of each piece of work and the standing work with when it is due; its artifacts name the code folders.
- **Latest result:** not measured yet
- **Metric:** **[Measure implementations on real cases](../quest_ai_runner/SPECS.md#metric-for-declare-what-runs-and-what-it-costs):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 1)]
  - **Measured by:**
    - **[measurement-harness](../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)**

### [Centralize context across environments](../quest_ai_runner/README.md) ([`centralize-context-across-environments`](../quest_ai_runner/SPECS.md#centralize-context-across-environments))

**Purpose:** Give an AI in any environment the person's context from Quest, once, in the form that environment reads, within their scope.

**Approach:** Build the person's Quest context once for the environment an AI works in, within their scope.

**Application question:** Where is this AI working, and which context should it have there?

- **Problems:**
  - **[Context split across environments](../quest_ai_runner/SPECS.md#prob-context-split-across-environments):** A person's context lives in Quest, in files, in chats and in each AI session, so an AI in one environment lacks what another holds and the person pastes it across.
  - **[Requests that miss their quest](../quest_ai_runner/SPECS.md#prob-requests-that-miss-their-quest):** A request lands outside the quest it belongs to, so it reads no records or continues another quest's topic.
- **Ideals:**
  - **[Context in one place](../quest_ai_runner/SPECS.md#ideal-context-in-one-place):** Whichever environment an AI works in, it has the person's context from Quest, once, and nothing outside their scope.
  - **[Requests in their quest](../quest_ai_runner/SPECS.md#ideal-requests-in-their-quest):** Each request is answered from the quest and records it belongs to.
- **Entry call:** No entry declared
- **Selected implementation:** **[Cross-Environment Context](cross-environment-context/README.md):** Spec-only intent: one copy of a person's Quest context in the form each environment reads, within their scope; its artifacts name the code folders.
- **Latest result:** not measured yet
- **Metric:** **[Measure implementations on real cases](../quest_ai_runner/SPECS.md#metric-for-centralize-context-across-environments):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 1)]
  - **Measured by:**
    - **[measurement-harness](../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)**

### [Help people use Quest](../quest_ai_runner/README.md) ([`help-people-use-quest`](../quest_ai_runner/SPECS.md#help-people-use-quest))

**Purpose:** Show a person how to do what they want in Quest: the screen, the steps, and what is not possible and why. This is what Quest AI Runner does for people without a subscription: learning about Quest.

**Approach:** Answer how to do things in Quest from its public capabilities and its guide, the same way for everyone, so a person without a subscription learns about Quest.

**Application question:** What do you want to do in Quest?

- **Problems:**
  - **[Quest's features unknown](../quest_ai_runner/SPECS.md#prob-quests-features-unknown):** The assistant does not know what Quest can do, so it says it cannot do what Quest can, or invents a button, and a person who does not know either has no way to find out.
- **Ideals:**
  - **[Knows its capability](../quest_ai_runner/SPECS.md#ideal-knows-its-capability):** The assistant knows what Quest can do, says so, and shows a person how to do it.
- **Entry call:** No entry declared
- **Selected implementation:** **[Quest Usage Guide](quest-usage-guide/README.md):** Spec-only intent: the steps, screens and honest limits for what a person can do in Quest, answered the same way for everyone; its artifacts name the code folders.
- **Latest result:** not measured yet
- **Metric:** **[Measure implementations on real cases](../quest_ai_runner/SPECS.md#metric-for-help-people-use-quest):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 1)]
  - **Measured by:**
    - **[measurement-harness](../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)**

### [Declare what people answer and correct](../quest_ai_runner/README.md) ([`declare-what-people-answer-and-correct`](../quest_ai_runner/SPECS.md#declare-what-people-answer-and-correct))

**Purpose:** Tell the hub what each person has answered or corrected in Quest, so it is remembered in every later run and learned from.

**Approach:** Declare each answer and correction with its person, quest scope, work and time, so it is remembered and learned from.

**Application question:** What should the assistant remember from this answer?

- **Problems:**
  - **[Answers that do not carry](../quest_ai_runner/SPECS.md#prob-answers-that-do-not-carry):** What a person has already answered or corrected is not there on the next run, so they are asked again or say it again, and no other product's AI learns from it.
- **Ideals:**
  - **[Said once](../quest_ai_runner/SPECS.md#ideal-said-once):** What a person has answered or corrected is there on every later run, and every product's AI can learn from it.
- **Entry call:** `quest_ai_runner.run("declare-what-people-answer-and-correct", {'person': 'p1', 'answered': {}})`
- **Selected implementation:** **[From Answered Asks](../quest_ai_runner/consciousness/ask_declarations/SPECS.md#declare-what-people-answer-and-correctfrom_answered_asks):** Each applied answer of the person in the hub's answers store, with the scope and time of the book; the standing names of a quest scope are the answers given with no scope or in that scope.
- **Latest result:** not measured yet
- **Metric:** **[Measure implementations on real cases](../quest_ai_runner/SPECS.md#metric-for-declare-what-people-answer-and-correct):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 1)]
  - **Measured by:**
    - **[measurement-harness](../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)**

### [Fit the hub to Quest](../quest_ai_runner/README.md) ([`fit-the-hub-to-quest`](../quest_ai_runner/SPECS.md#fit-the-hub-to-quest))

**Purpose:** Hand each of Quest's declarations to the hub input or parameter that takes it, then run the hub's own whole for each request, so the hub's intelligence serves Quest without Quest AI Runner rebuilding any of it.

**Approach:** Hand each declaration to the hub input or parameter that takes it, then run the hub's own whole for each request, rebuilding none of its intelligence.

**Application question:** What does the person want the assistant to do?

- **Problems:**
  - **[Claims that do not match the account](../quest_ai_runner/SPECS.md#prob-claims-that-do-not-match-the-account):** The assistant says that a person's Quest holds or changed what it does not.
  - **[Requests that change nothing](../quest_ai_runner/SPECS.md#prob-requests-that-change-nothing):** A request to change the person's Quest can end with nothing changed, or with the change reported done when nothing was stored.
  - **[Requests that miss their quest](../quest_ai_runner/SPECS.md#prob-requests-that-miss-their-quest):** A request lands outside the quest it belongs to, so it reads no records or continues another quest's topic.
  - **[One person, many voices](../quest_ai_runner/SPECS.md#prob-one-person-many-voices):** The same request gets a different or unfit answer depending on the surface and the representative that took it.
  - **[Acting beyond what was asked](../quest_ai_runner/SPECS.md#prob-acting-beyond-what-was-asked):** The assistant changes, removes or starts what the person did not ask for.
  - **[Access that does not match the grant](../quest_ai_runner/SPECS.md#prob-access-that-does-not-match-the-grant):** The assistant reports no access to what the person was given, or reaches what they were not given.
  - **[Asks that go astray](../quest_ai_runner/SPECS.md#prob-asks-that-go-astray):** A decision meant for one person is answered by someone else's AI, is shown from the wrong quests, or stays open for months.
  - **[Spend out of sight](../quest_ai_runner/SPECS.md#prob-spend-out-of-sight):** Model calls use up a person's plan faster than anyone sees.
  - **[Work that does not start or stops unseen](../quest_ai_runner/SPECS.md#prob-work-that-does-not-start-or-stops-unseen):** Background work stays queued, stalls or fails with nobody told.
  - **[Answers that do not carry](../quest_ai_runner/SPECS.md#prob-answers-that-do-not-carry):** What a person has already answered or corrected is not there on the next run, so they are asked again or say it again, and no other product's AI learns from it.
  - **[Quest's features unknown](../quest_ai_runner/SPECS.md#prob-quests-features-unknown):** The assistant does not know what Quest can do, so it says it cannot do what Quest can, or invents a button, and a person who does not know either has no way to find out.
  - **[Context split across environments](../quest_ai_runner/SPECS.md#prob-context-split-across-environments):** A person's context lives in Quest, in files, in chats and in each AI session, so an AI in one environment lacks what another holds and the person pastes it across.
- **Ideals:**
  - **[Account stated as it is](../quest_ai_runner/SPECS.md#ideal-account-stated-as-it-is):** Whatever the assistant says a person's Quest holds or changed is so at that moment.
  - **[Requests carried out](../quest_ai_runner/SPECS.md#ideal-requests-carried-out):** A request to change a person's Quest ends with that change made once, as asked, and the person told what changed.
  - **[Requests in their quest](../quest_ai_runner/SPECS.md#ideal-requests-in-their-quest):** Each request is answered from the quest and records it belongs to.
  - **[One assistant](../quest_ai_runner/SPECS.md#ideal-one-assistant):** A person meets the same assistant on every surface, with the same answer to the same request, in a reply that fits the surface.
  - **[Exactly what was asked](../quest_ai_runner/SPECS.md#ideal-exactly-what-was-asked):** The assistant changes only what the person asked or allowed.
  - **[Access as granted](../quest_ai_runner/SPECS.md#ideal-access-as-granted):** The assistant reaches what the person was granted and nothing else.
  - **[Decisions with their owner](../quest_ai_runner/SPECS.md#ideal-decisions-with-their-owner):** Each decision reaches the person it belongs to, is answered by them and is closed.
  - **[Spend within the plan](../quest_ai_runner/SPECS.md#ideal-spend-within-the-plan):** What the assistant spends stays within what the person's plan allows and shows as it happens.
  - **[Work seen to its end](../quest_ai_runner/SPECS.md#ideal-work-seen-to-its-end):** Every piece of work started ends done or stopped with the reason, where the person can see it.
  - **[Said once](../quest_ai_runner/SPECS.md#ideal-said-once):** What a person has answered or corrected is there on every later run, and every product's AI can learn from it.
  - **[Knows its capability](../quest_ai_runner/SPECS.md#ideal-knows-its-capability):** The assistant knows what Quest can do, says so, and shows a person how to do it.
  - **[Context in one place](../quest_ai_runner/SPECS.md#ideal-context-in-one-place):** Whichever environment an AI works in, it has the person's context from Quest, once, and nothing outside their scope.
- **Uses:** [Index by meaning](transitional-hub-parts/SPECS.md#index-by-meaning), [Select specifications for a request](transitional-hub-parts/SPECS.md#spec-selection), [Search cards and specifications together](transitional-hub-parts/SPECS.md#search-cards-and-specs), [Cache cards](transitional-hub-parts/SPECS.md#cache-cards), [Recall recent context](transitional-hub-parts/SPECS.md#recall-recent-context)
- **Entry call:** No entry declared
- **Selected implementation:** **[Transitional Hub Parts](transitional-hub-parts/README.md):** Spec-only intent: the Quest AI Runner solutions that specialize or duplicate a hub solution and wait in the hub-migration backlog; each moves to the hub when the hub's arm wins by metric. Its artifacts name the code folders.
- **Latest result:** not measured yet
- **Metric:** **[Measure implementations on real cases](../quest_ai_runner/SPECS.md#metric-for-fit-the-hub-to-quest):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 1)]
  - **Measured by:**
    - **[measurement-harness](../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)**

## One level below

This intent is implemented by the sub-intents and solutions below it; each shows whether it goes deeper.

- **[Answer and Correction Ledger](answer-and-correction-ledger/README.md)** (sub-intent): Quest tells the hub what each person answered or corrected, so it is learned from.
- **[Cross-Environment Context](cross-environment-context/README.md)** (sub-intent): A person's Quest context is built once for each environment an AI works in.
- **[Person Allowance Declaration](person-allowance-declaration/README.md)** (sub-intent): Quest tells the hub what the person allows read, changed and run unasked.
- **[Quest Holdings Declaration](quest-holdings-declaration/README.md)** (sub-intent): Quest tells the hub what a person holds, placed in its quest and scope.
- **[Quest Operations Declaration](quest-operations-declaration/README.md)** (sub-intent): Quest tells the hub every operation it supports, what each changes and who may use it now.
- **[Quest Usage Guide](quest-usage-guide/README.md)** (sub-intent): A person without a subscription learns how to do things in Quest.
- **[Request and Decision Routing](request-and-decision-routing/README.md)** (sub-intent): Quest tells the hub where each request comes from, who answers for the person and whose each decision is.
- **[Run and Cost Declaration](run-and-cost-declaration/README.md)** (sub-intent): Quest tells the hub what a plan allows, what was spent and what work is due.
- **[Transitional Hub Parts](transitional-hub-parts/README.md)** (sub-intent): Quest AI Runner's copies of hub intelligence stand here until the hub's own parts take their place.
- **[Quest Body](../quest_ai_runner/body/README.md)** (sub-intent): Quest is the AI's body.
- **[Quest Consciousness](../quest_ai_runner/consciousness/README.md)** (sub-intent): The AI acts for each person the way that person would want.
- **[Intelligence](../quest_ai_runner/intelligence/README.md)** (sub-intent): Each request is understood against what the person is working toward.
- **[Quest Self](../quest_ai_runner/self/README.md)** (sub-intent): Each Quest user meets one whole assistant.
- **[World](../quest_ai_runner/world/README.md)** (sub-intent): What lies beyond a person's Quest reaches the AI through one measured path.

## Solutions from a library

- [Run the parts as one whole](https://github.com/SpiritualData/ai-hub-of-hubs-structure/esoi/README.md) (`quest-self`): One whole stands behind every response: each part takes its step in a flow written down in advance, a part that is missing is reported and never made up, and what the system says it did is what the record of the run shows. Specializes the library `hub`.
- [Fit the hub to a system](https://github.com/SpiritualData/ai-hub-of-hubs-structure/esoi/README.md) (`quest-body`): One hub fits any system, because everything particular to a system enters as that system's own declaration: where its data lives, where its requests arrive, which integrations it depends on and which operations it practices. Specializes the library `hub`.
- [Turn a request into a response](https://github.com/SpiritualData/ai-hub-of-hubs-structure/esoi/README.md) (`quest-intelligence`): Every request is processed with the same discipline: it is given a measure of success, shown only the information that bears on it, planned and answered, checked against its measure, and kept pointed at what matters beyond it. Specializes the library `hub`.
- [Bring in the outside world](https://github.com/SpiritualData/ai-hub-of-hubs-structure/esoi/README.md) (`quest-world`): Whatever lies outside the system reaches the AI through one narrow interface for each kind of thing: a model, a tool, a source of public science. Specializes the library `hub`.
- [Align with the people served](https://github.com/SpiritualData/ai-hub-of-hubs-structure/esoi/README.md) (`quest-consciousness`): The system stays the instrument of the people it serves: it knows who it acts for and with what authority, asks them only what they would want to be asked, orders what competes for their attention as they would, and changes for good when they correct it. Specializes the library `hub`.

## Metrics

- **[Measure implementations on real cases](SPECS.md#metric-for-call-a-vendors-model):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use. (leader `multi_provider`, 56 of 56 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-declare-and-read-request-sources):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use. (leader `openclaw_bridge`, 20 of 20 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-signal-risks-before-risky-steps):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use. (leader `digest_probe`, 16 of 16 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-verify-system-integrity-qme7):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use. (leader `structure_library`, 13 of 17 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-bring-in-public-science):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use. (leader `science`, 9 of 9 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-verify-system-integrity-hub-of-hubs):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use. (leader `registry_scan`, 256 of 278 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-verify-system-integrity-qme9):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use. (leader `registry_scan`, 256 of 278 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-verify-system-integrity-metric-earns-its-run):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use. (leader `structure_library`, 13 of 17 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-verify-system-integrity-solution-coherence):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
- **[Measure implementations on real cases](../quest_ai_runner/SPECS.md#metric-for-take-in-quest-requests-run-queued-tasks):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use. (leader `qar_runner`, 46 of 47 cases)
- and 4 more: all 14 are in [../quest_ai_runner/SPECS.md](../quest_ai_runner/SPECS.md#metrics)

## Specification files

- Specifications beside the code: [quest_ai_runner](../quest_ai_runner/README.md), [evaluation/components/chat_quality/impls](../evaluation/components/chat_quality/impls/README.md), [evaluation/components/choose_a_model_tier/impls](../evaluation/components/choose_a_model_tier/impls/README.md), [evaluation/components/claim_reach/impls](../evaluation/components/claim_reach/impls/README.md), [evaluation/components/deep_run/impls](../evaluation/components/deep_run/impls/README.md), [evaluation/components/deep_runner/impls](../evaluation/components/deep_runner/impls/README.md), [evaluation/components/evolve_by_metric/impls](../evaluation/components/evolve_by_metric/impls/README.md), [evaluation/components/hand_off_a_goal/impls](../evaluation/components/hand_off_a_goal/impls/README.md), [evaluation/components/hub_of_hubs/impls](../evaluation/components/hub_of_hubs/impls/README.md), [evaluation/components/know_the_world/impls](../evaluation/components/know_the_world/impls/README.md), [evaluation/components/model_providers/impls](../evaluation/components/model_providers/impls/README.md), [evaluation/components/overseer_signals/impls](../evaluation/components/overseer_signals/impls/README.md), [evaluation/components/quest_ops/impls](../evaluation/components/quest_ops/impls/README.md), [evaluation/components/talk_over_a_channel/impls](../evaluation/components/talk_over_a_channel/impls/README.md), [evaluation/components/track_usage_and_cost/impls](../evaluation/components/track_usage_and_cost/impls/README.md), [evaluation/components/write_files/impls](../evaluation/components/write_files/impls/README.md), [evaluation/components/write_in_names/impls](../evaluation/components/write_in_names/impls/README.md), [evaluation/components/write_through_mcp/impls](../evaluation/components/write_through_mcp/impls/README.md)
- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)
- Specifications: [intent.csv](intent.csv), [metrics.csv](metrics.csv)
- This intent's solutions, problems and ideals are kept in the folders beside the code listed above; `esoi specs where ID` names the file of any specification
- Diagram page: [diagram.md](diagram.md)

*Generated from the CSV files beside this page by `esoi readmes`. Edit the CSV files, not this page.*
