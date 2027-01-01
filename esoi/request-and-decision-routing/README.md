# Request and Decision Routing

**Vision statement:** Quest tells the hub where each request comes from, who answers for the person and whose each decision is.

Breadcrumb: [Top](../README.md) > Request and Decision Routing

This sub-intent is an implementation of the solution `declare-where-requests-and-decisions-go` of its parent intent [`quest-ai-runner`](../README.md).

**Description [human]:** Spec-only intent: the surfaces that take requests, the representatives who answer on them and the decisions waiting with their owners; its artifacts name the code folders.

**Advantages [human]:** A request and a decision each reach the person they belong to.

**Disadvantages [human]:** A spec-only intent: its code stays in the folders its artifacts name until the declarations move into one folder.

**Artifacts:** [quest_ai_runner/consciousness](../../quest_ai_runner/consciousness); [quest_ai_runner/consciousness/request_intake](../../quest_ai_runner/consciousness/request_intake); [quest_ai_runner/body/intake_sources](../../quest_ai_runner/body/intake_sources)

## Definitions

- **Hub** ([defined in Quest AI Runner](../README.md)): The AI Hub of Hubs, the shared library that does the thinking any product could use: choosing what to read, planning, calling AI models, checking the work and learning from corrections.
- **Quest** ([defined in Quest AI Runner](../README.md)): The app where a person keeps what they are working toward, with its goals, habits, notes and tasks.
- **A quest** ([defined in Quest AI Runner](../README.md)): One thing a person is working toward in Quest, with everything recorded about it.
- **Representative** ([defined in Quest AI Runner](../README.md)): The AI character that answers for a person or a team in Quest.

## Diagram

Each arrow points to a solution that uses the outputs of the one it comes from, and its label names those outputs.

```mermaid
flowchart LR
    accTitle: How the solutions of Request and Decision Routing connect
    accDescr: 2 solutions and 1 arrow. Each arrow runs from a solution to one that uses what it gives. The list below the diagram says the same in words.
    s0["Put each request with its fitting representative<br/>(quest-representatives)"]
    s1["Send a decision to the person it belongs to<br/>(quest-decision-requests)"]
    s1 -->|"decision_request"| s0
```

The same in words:

- Send a decision to the person it belongs to gives decision request to Put each request with its fitting representative

## Code view

Each solution as a function call: inputs by position, parameters by name, outputs on the left.

```python
holding_representative = quest_representatives(work_trigger, representative_setup=representative_setup)
decision_request = quest_decision_requests(step_needing_person, fallback_order=fallback_order, decider=decider)
assignee, ai_can_do = hand_off_a_goal(new_goal, model_tier=model_tier, module_cap=module_cap)
```

## Problems and ideals

**Problems**

- **[Decisions Not Reaching The Person](SPECS.md#qp3):** A step only a person on the quest may decide can be taken without them, reach the wrong teammate, or be dropped before they answer.
- **[Wrong Or Inconsistent Representative](SPECS.md#prob-wrong-or-inconsistent-rep):** Which AI representative handles a message, a queued task, a newly assigned goal or an autopilot pass is decided in several places by different rules, with no shared definition of the right representative, no labelled measure of how often it is right, and no rule that work spawned from a thread keeps that thread's representative. A quest can have several representatives, each with its own higher mind, so a wrong choice also grounds the request in the wrong view.

## Solutions

### [Put each request with its fitting representative](SPECS.md#quest-representatives) ([`quest-representatives`](SPECS.md#quest-representatives))

**Purpose:** Put each request in the hands of the representative that fits it.

**Approach:** Choose by assignment, role, thread and the quests each representative holds, keep a thread's representative for the work it spawns, and ask the person only when two fit equally.

**Application question:** What should each of your AI representatives be responsible for, and who may see their work?

**Out of scope:** What the representative does with the request; the hub's The Representatives owns the general seat.

- **Problems:**
  - **[Wrong Or Inconsistent Representative](SPECS.md#prob-wrong-or-inconsistent-rep):** Which AI representative handles a message, a queued task, a newly assigned goal or an autopilot pass is decided in several places by different rules, with no shared definition of the right representative, no labelled measure of how often it is right, and no rule that work spawned from a thread keeps that thread's representative. A quest can have several representatives, each with its own higher mind, so a wrong choice also grounds the request in the wrong view.
- **Ideals:**
  - **[Right Representative](../../quest_ai_runner/consciousness/SPECS.md#ideal-right-rep):** Each request is handled by the representative whose role and assigned quests fit it, and work spawned from a thread keeps that thread's representative unless the person chooses another.
- **Uses:** [Take in Quest requests](../../quest_ai_runner/consciousness/SPECS.md#quest-requests), [Work from the person's quests](../../quest_ai_runner/intelligence/SPECS.md#quest-intents), [Check goal completion](../../quest_ai_runner/intelligence/critical_thinking/SPECS.md#check-goal-completion), [Send a decision to the person it belongs to](SPECS.md#quest-decision-requests), [Learn from feedback](../../quest_ai_runner/consciousness/feedback_learning/README.md), `@esoi/evolve-python-code`
- **Used by:** [State an account as it is now](../quest-holdings-declaration/SPECS.md#quest-account-truth), [Work from the person's quests](../../quest_ai_runner/intelligence/SPECS.md#quest-intents), [Remember across requests](../../quest_ai_runner/intelligence/higher_mind/objectives/SPECS.md#remember-across-requests), [Declare where requests and decisions go](../../quest_ai_runner/README.md)
- **Entry call:** `quest_ai_runner.run("quest-representatives", {'assignee_rep_id': 'rep-1'})`
- **Selected implementation:** **[Persona Resolver Precedence for Queued Tasks (Today)](../../quest_ai_runner/consciousness/representatives/SPECS.md#quest-representativespersona_resolver_precedence):** A structured assignment field first, then a model-judged explicit ask, then domain-card dominance with names excluded, then a structural fallback; a bare mention never selects.
- **Metric:** **[Measure implementations on real cases](../../quest_ai_runner/intelligence/higher_mind/objectives/SPECS.md#metric-for-put-each-request-with-its-fitting-representative):** Per implementation on the same labelled requests: the share matching the label, the share of spawned work keeping its thread's representative, selections by bare mention or of a hidden representative, questions asked, and model calls per choice; one row per run pinned to the commit and the cases hash. Cannot see: Not built: no case set, arm or command exists yet. The label of the right representative is the case author's judgment of fit; it cannot see whether the person would have preferred another; the host's chat classifier runs in the host, so its arm needs the host.
  - **Formula:** [(measurement-harness, 0.3333), (labelled-answer-check, 0.3333), (resource-metering, 0.3333)]
  - **Measured by:**
    - **[measurement-harness](../../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)**
    - **[labelled-answer-check](../../quest_ai_runner/self/measuring_methods/SPECS.md#labelled-answer-check)**
    - **[resource-metering](../../quest_ai_runner/self/measuring_methods/SPECS.md#resource-metering)**

#### Top implementations of Put each request with its fitting representative

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Persona Resolver Precedence for Queued Tasks (Today) (`persona_resolver_precedence`) | 88% (28 of 32 in 2 runs of 16 cases) | free | selected |
| 2 | `first_registered` | 25% (8 of 32 in 2 runs of 16 cases) | free |  |

How sure: the lead of `persona_resolver_precedence` is large enough to expect it on other cases like these.

**How it is scored:** **[Measure implementations on real cases](../../quest_ai_runner/intelligence/higher_mind/objectives/SPECS.md#metric-for-put-each-request-with-its-fitting-representative)**. Per implementation on the same labelled requests: the share matching the label, the share of spawned work keeping its thread's representative, selections by bare mention or of a hidden representative, questions asked, and model calls per choice; one row per run pinned to the commit and the cases hash.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### [Send a decision to the person it belongs to](SPECS.md#quest-decision-requests) ([`quest-decision-requests`](SPECS.md#quest-decision-requests))

**Purpose:** Make a decision reach the person it belongs to.

**Approach:** Put the ask to the assignee on the quest, fall back to a teammate with the right role, hold it on the quest until answered, and never open a duplicate. A finished task needs a person only when the run's own record says so or the hub's Judgment Calls (a finished piece of work, small cross-checked structured calls at the fast tier, role judge-needs-person.view) says so from the output, the brief, the person's standing answers and the asks already made; Quest adds only where those are read from (the sink) and the filing through ask_policy.file_ask. The asks a run raised are found by the run's own create_decision record (consciousness/judgment_calls/run_asks.py), never by a marker line, a placeholder word, a question mark or word overlap, and a new ask on the quest is never guessed to be the run's. A needs_you result requires an ask that exists (real_decision_id).

**Application question:** Who should decide when your assistant needs a person, and who comes next if they do not answer?

**Out of scope:** Whether and how to ask in general (the hub's Judgment Calls); acting once the person answers.

**Normally carried out by:** the decision sink (automation)

- **Problems:**
  - **[Decisions Not Reaching The Person](SPECS.md#qp3):** A step only a person on the quest may decide can be taken without them, reach the wrong teammate, or be dropped before they answer.
- **Ideals:**
  - **[Trusted Autonomy](../../quest_ai_runner/consciousness/SPECS.md#qi3):** The AI acts first on what it may decide and brings the person exactly the decisions that are theirs.
- **Uses:** [Declare what Quest holds and can do](../../quest_ai_runner/README.md), `@hub/decide-when-to-ask-a-person`, `@esoi/evolve-python-code`
- **Used by:** [Put each request with its fitting representative](SPECS.md#quest-representatives), [Think critically about a request](../../quest_ai_runner/intelligence/SPECS.md#think-critically-about-a-request), [Signal risks before risky steps](../../quest_ai_runner/intelligence/SPECS.md#signal-risks-before-risky-steps), [Declare where requests and decisions go](../../quest_ai_runner/README.md)
- **Entry call:** `quest_ai_runner.run("quest-decision-requests")`
- **Selected implementation:** **[Decision-Request Sink](../../quest_ai_runner/consciousness/SPECS.md#quest-decision-requestsquest_decision):** Adapts the Quest client into the escalation port: it resolves an assignee (explicit, then default, then the quest owner), refuses to file an unaddressed ask, applies a deadline default, and creates a hold-default team decision request whose identifier it returns. Before it files, it puts the ask to the hub's Judgment Calls (hubofhubs.run, the selected arm; signal: the ask's severity and summary, person: the resolved assignee, context: needs a person): on ask it files and keeps the timing for the caller (a high severity blocks the run, anything else waits while the work that does not depend on the answer continues), on proceed or decline under a person's own policy it files nothing and says so, and a judgment that fails never loses the ask. The create_decision operation a worker calls makes the same call and tells the worker what the timing means. Standing work (a run the autopilot composed) raises its own ask through that operation and keeps working; in a thread turn with a person waiting the runner raises the one ask. A person's open words go the same way in the other direction (take_in_words): the hub reads them on the quest's ESOI folder, the person sees once what was understood, and each step goes to whoever does it (an AI task, an automation, or an ask to a person that has no default and no deadline).
- **Metric:** **[Measure implementations on real cases](../../quest_ai_runner/intelligence/nervous_system/SPECS.md#metric-for-send-a-decision-to-the-person-it-belongs-to):** The pass rate, passed cases out of cases run, of the live implementation on the rule's cases, recorded as a row of the results file pinned to the commit and the cases hash; a rule holds or does not, so the implementations are never ranked and a deliberately broken baseline must fail the same cases. Cannot see: Measures delivery and detail, not whether the brain chose to confirm instead of act (that is route-a-message).
  - **Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]
  - **Measured by:**
    - **[measurement-harness](../../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)**
    - **[scripted-check](../../quest_ai_runner/self/measuring_methods/SPECS.md#scripted-check)**

#### Top implementations of Send a decision to the person it belongs to

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Fake-Backend Delivery Check (`quest_decision_sink`) | 100% (15 of 15 cases) | free |  |

**How it is scored:** **[Measure implementations on real cases](../../quest_ai_runner/intelligence/nervous_system/SPECS.md#metric-for-send-a-decision-to-the-person-it-belongs-to)**. The pass rate, passed cases out of cases run, of the live implementation on the rule's cases, recorded as a row of the results file pinned to the commit and the cases hash; a rule holds or does not, so the implementations are never ranked and a deliberately broken baseline must fail the same cases.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### [Hand off a goal](SPECS.md#hand-off-a-goal) ([`hand-off-a-goal`](SPECS.md#hand-off-a-goal))

**Purpose:** Gives a person the verdicts on who a new goal belongs to and whether an AI representative can take it over at a cost and delay that its metric accepts.

**Approach:** A prompt declared as a prompt spec makes one model call to decide who a new goal belongs to and whether an AI can take it over.

**Out of scope:** Choosing the model tier (choose-a-model-for-each-tier does that) and the surrounding turn or run.

- **Problems:**
  - **[Wrong Or Inconsistent Representative](SPECS.md#prob-wrong-or-inconsistent-rep):** Which AI representative handles a message, a queued task, a newly assigned goal or an autopilot pass is decided in several places by different rules, with no shared definition of the right representative, no labelled measure of how often it is right, and no rule that work spawned from a thread keeps that thread's representative. A quest can have several representatives, each with its own higher mind, so a wrong choice also grounds the request in the wrong view.
- **Ideals:**
  - **[Right Representative](../../quest_ai_runner/consciousness/SPECS.md#ideal-right-rep):** Each request is handled by the representative whose role and assigned quests fit it, and work spawned from a thread keeps that thread's representative unless the person chooses another.
- **Uses:** [Call a vendor's model](../../quest_ai_runner/world/model_plumbing/SPECS.md#call-a-vendors-model), `@esoi/evolve-python-code`
- **Used by:** [Declare where requests and decisions go](../../quest_ai_runner/README.md)
- **Entry call:** `quest_ai_runner.run("hand-off-a-goal", ...)`
- **Selected implementation:** **[Two Small Model Verdicts When a Goal Is Created (Today)](../../quest_ai_runner/consciousness/SPECS.md#hand-off-a-goalmodel_judge):** On a shared quest, a small model names the likely assignee and judges doability for an AI representative.
- **Metric:** **[Measure implementations on real cases](../../quest_ai_runner/body/SPECS.md#metric-for-hand-off-a-goal):** Per implementation on the same cases, with cost per use and time per use; one row per run pinned to the commit and the cases hash. NOT BUILT: unmeasured until its arm exists. Cannot see: Not built: no case set or arm exists yet. Reassignment is a late and noisy signal, a person may keep a wrong verdict, and a goal that is never reassigned looks right. NOT BUILT: unmeasured until its arm exists.
  - **Formula:** [(measurement-harness, 0.3333), (outcome-observation, 0.3333), (resource-metering, 0.3333)]
  - **Measured by:**
    - **[measurement-harness](../../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)**
    - **[outcome-observation](../../quest_ai_runner/self/measuring_methods/SPECS.md#outcome-observation)**
    - **[resource-metering](../../quest_ai_runner/self/measuring_methods/SPECS.md#resource-metering)**

#### Top implementations of Hand off a goal

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Two Small Model Verdicts When a Goal Is Created (Today) (`model_judge`) | 94% (17 of 18 cases) | $0.0003 | selected |
| 2 | `model_judge_fast` | 78% (14 of 18 cases) | $0.00006779 |  |
| 3 | `creator_keeps_it` | 44% (8 of 18 cases) | free |  |

How sure: not yet. The lead of `model_judge` over `model_judge_fast` isn't enough to expect the same on other cases, and more would settle it.

**How it is scored:** **[Measure implementations on real cases](../../quest_ai_runner/body/SPECS.md#metric-for-hand-off-a-goal)**. Per implementation on the same cases, with cost per use and time per use; one row per run pinned to the commit and the cases hash.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

## One level below

This intent is implemented by the sub-intents and solutions below it; each shows whether it goes deeper. A link to SPECS.md goes to a solution with no page of its own: its full specification, with its implementations, is there.

- **[Put each request with its fitting representative](SPECS.md#quest-representatives)**: Put each request in the hands of the representative that fits it.
- **[Send a decision to the person it belongs to](SPECS.md#quest-decision-requests)**: Make a decision reach the person it belongs to.
- **[Hand off a goal](SPECS.md#hand-off-a-goal)**: Gives a person the verdicts on who a new goal belongs to and whether an AI representative can take it over at a cost and delay that its metric accepts.

## Specification files

- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)
- Specifications: [intent.csv](intent.csv), [problems.csv](problems.csv), [ideals.csv](ideals.csv), [solutions.csv](solutions.csv), [implementations.csv](implementations.csv), [metrics.csv](metrics.csv)
- Diagram page: [diagram.md](diagram.md)

*Generated from the CSV files beside this page by `esoi readmes`. Edit the CSV files, not this page.*
