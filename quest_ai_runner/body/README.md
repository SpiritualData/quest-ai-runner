# Quest Body

**Vision statement:** Quest is the AI's body.

Breadcrumb: [Top](../../esoi/README.md) > Quest Body

This sub-intent is an implementation of the solution `quest-body` of its parent intent [`quest-ai-runner`](../../esoi/README.md).

Opportunities: A person's Quest data and the tools around it change for reasons of their own, so the one declared place where that data lives lets every other part stay unaware of how Quest stores it.

## How the solutions fit together

Quest Body is the form of the assistant and the Quest data that belongs to the person. Quest Body checks every claim about an account through Quest Account Truth, and takes requests in from where people work through Intake Sources. Quest Account Truth reads the account as it stands when the AI speaks, through Quest Context, which keeps each person's own notes, goals and decisions apart from everyone else's.

## Diagram

Each arrow points to a solution that uses the outputs of the one it comes from, and its label names those outputs.

```mermaid
flowchart LR
    s0["Give each request the person's own Quest context<br/>(quest-context)"]
    s1["State an account as it is now<br/>(quest-account-truth)"]
    s0 -->|"evidence"| s1
```

## Code view

Each solution as a function call: inputs by position, parameters by name, outputs on the left.

```python
evidence = quest_context(request, person_and_quest, readable_sources=readable_sources, scope_key=scope_key)
checked_reply = quest_account_truth(account_and_reply, account_state_reads=account_state_reads)
declare_and_read_request_sources()
answer_requests_with_practiced_operations()
match_requests_to_labeled_examples()
```

## Problems and ideals

**Problems**

- **[Contradictory Account State](SPECS.md#prob-account-state-contradicts):** What the AI says about the person's own account (which quests exist, what changed, whether a change ran) is re-derived each turn from whatever slice it read, and a change it made is not read back, so within one session it can report the same state two ways, repeat a change it already made, or propose again what it said was done.
- **[Help That Does Not Know The Person](SPECS.md#qp2):** A general assistant answers from general knowledge. It does not know the person's quests, notes, decisions, past conversations, team or preferences, so its help is plausible but not theirs, and it can state things about their account that are not true.
- **[Habit Weekdays Ignored By The Frequency Word](SPECS.md#prob-habit-weekdays-ignored):** An AI that sent frequency daily with weekdays set a schedule Quest ignored: the habit showed every day, so what the AI set was not what the person saw.

**Ideals**

- **[Consistent Account State](SPECS.md#ideal-consistent-account-state):** What the AI says about the person's own account is true of the account when it says it, every time in a session.
- **[Personally Grounded Help](SPECS.md#qi2):** Every answer and action rests on the person's own goals, material and preferences, and never on another person's.
- **[What You Set Is What You See](SPECS.md#ideal-what-you-set-is-what-you-see):** Whatever the AI sets on a habit shows up as set for the person.

## Solutions

### [Give each request the person's own Quest context](SPECS.md#quest-context) (`quest-context`)

**Purpose:** Give every request the person's own Quest material and nobody else's.

**Approach:** Gather evidence from the Quest account through its sources, keep those sources current with the account's activity, and resolve references to the person's quests.

**Application question:** What parts of your Quest (quests, goals, notes, decisions) may your assistant read for you?

**Out of scope:** Storing cards (Card Store) and choosing which cards a request needs (Context Retriever); other products' data.

- **Problems:**
  - **[Help That Does Not Know The Person](SPECS.md#qp2):** A general assistant answers from general knowledge. It does not know the person's quests, notes, decisions, past conversations, team or preferences, so its help is plausible but not theirs, and it can state things about their account that are not true.
  - **[Unreliable Help With The App](../intelligence/subconscious/context_retriever/SPECS.md#prob-app-help-unreliable):** Questions about how to use Quest, or what its AI can do for the person, are answered from guesses instead of the product's documentation and actual reach: the AI describes a capability it does not have, or says it cannot do something it can.
  - **[Private Data Crossing Scope](internal_context/SPECS.md#prob-private-data-crosses-scope):** Data from one user, team or quest reaches another one's prompt or store, through retrieval, caches, conversation recall, shared stores or the sources fed to the AI.
- **Ideals:**
  - **[Personally Grounded Help](SPECS.md#qi2):** Every answer and action rests on the person's own goals, material and preferences, and never on another person's.
  - **[Self-Explaining App](../intelligence/subconscious/context_retriever/SPECS.md#ideal-self-explaining-app):** Any question about how to use the app gets a correct answer from its own documentation, and the AI knows what it can do.
  - **[Contained Scope](internal_context/SPECS.md#ideal-contained-scope):** Data stays inside the user, team and quest it belongs to, on every read and write path.
- **Uses:** [Store and find cards](internal_context/SPECS.md#store-and-find-cards), [Feed context sources](internal_context/SPECS.md#feed-context-sources), [Cache cards](internal_context/SPECS.md#cache-cards), [Persist cards](internal_context/SPECS.md#persist-cards)
- **Used by:** [State an account as it is now](SPECS.md#quest-account-truth), [Bring in public science](../world/SPECS.md#bring-in-public-science), [Take in requests from anywhere](../consciousness/request_intake/SPECS.md#take-in-the-world), [Declare what Quest holds and can do](../README.md), [Choose the context](../intelligence/subconscious/SPECS.md#choose-the-context)
- **Entry call:** `quest_ai_runner.run("quest-context", 'NOTES.md')`
- **Selected implementation:** **[Parallel Multi-Source Composite](SPECS.md#quest-contextcomposite):** Runs a list of member adapters in separate threads and merges the results: reads grouped by source and path, searches deduplicated, queries combined with source attribution, and discovery merged. For named reads it tries each member and keeps the first non-error answer.
- **Metric:** **[Measure implementations on real cases](../SPECS.md#metric-for-give-each-request-the-persons-own-quest-context-gather-evidence):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.5), (reference-set-check, 0.5)]
  - **Measured by:**
    - **[measurement-harness](../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[reference-set-check](../self/measuring_methods/SPECS.md#reference-set-check)**
- **Metric:** **[Measure implementations on real cases](../intelligence/subconscious/context_retriever/SPECS.md#metric-for-give-each-request-the-persons-own-quest-context-resolve-references):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]
  - **Measured by:**
    - **[measurement-harness](../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[scripted-check](../self/measuring_methods/SPECS.md#scripted-check)**

### [State an account as it is now](SPECS.md#quest-account-truth) (`quest-account-truth`)

**Purpose:** Make what the AI says about an account the account as it is now.

**Approach:** Read the account back at reply time, compare the reply's claims with it, and correct the claims that do not match.

**Application question:** What do you want to know about your account as it is right now?

**Out of scope:** How a reply is shown (Quest Work Shown); general reply quality, which the hub's Response Quality owns.

- **Problems:**
  - **[Contradictory Account State](SPECS.md#prob-account-state-contradicts):** What the AI says about the person's own account (which quests exist, what changed, whether a change ran) is re-derived each turn from whatever slice it read, and a change it made is not read back, so within one session it can report the same state two ways, repeat a change it already made, or propose again what it said was done.
- **Ideals:**
  - **[Consistent Account State](SPECS.md#ideal-consistent-account-state):** What the AI says about the person's own account is true of the account when it says it, every time in a session.
- **Uses:** [Change a quest as asked, once](../world/tools/SPECS.md#quest-change-executor), [Give each request the person's own Quest context](SPECS.md#quest-context), [Plan and respond to a request](../intelligence/SPECS.md#plan-and-respond-to-a-request), [Store and find cards](internal_context/SPECS.md#store-and-find-cards), [Use the best tool of each category](../world/SPECS.md#use-the-best-tool-of-each-category), [Edit files as asked](../world/tools/SPECS.md#edit-files-as-asked), [Declare what Quest holds and can do](../README.md), [Take in Quest requests](../consciousness/SPECS.md#quest-requests), [Put each request with its fitting representative](../consciousness/SPECS.md#quest-representatives), [Delegate work to agent sessions](../world/tools/SPECS.md#delegate-work-to-agent-sessions)
- **Used by:** [Declare what Quest holds and can do](../README.md)
- **Entry call:** `quest_ai_runner.run("quest-account-truth", '')`
- **Selected implementation:** **[Managed Quest Card Plus Optional Live Reads (Today)](SPECS.md#quest-account-truthcard_and_reads):** A managed card per quest, rebuilt when the quest syncs, grounds each turn, and the planner issues live reads through the host's retrieval adapter when it wants more.
- **Metric:** **[Measure implementations on real cases](SPECS.md#metric-for-state-an-account-as-it-is-now):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.5), (build-a-world-for-a-request-to-act-on, 0.5)]
  - **Measured by:**
    - **[measurement-harness](../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[build-a-world-for-a-request-to-act-on](../self/measuring_methods/SPECS.md#build-a-world-for-a-request-to-act-on)**

#### Top implementations of State an account as it is now

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Managed Quest Card Plus Optional Live Reads (Today) (`card_and_reads`) | 89% (8 of 9 cases) | free | selected |

**How it is scored:** **[Measure implementations on real cases](SPECS.md#metric-for-state-an-account-as-it-is-now)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### [Declare and read request sources](SPECS.md#declare-and-read-request-sources) (`declare-and-read-request-sources`)

- **Used by:** [Use the best tool of each category](../world/SPECS.md#use-the-best-tool-of-each-category), [Take in requests from anywhere](../consciousness/request_intake/SPECS.md#take-in-the-world), [Declare what Quest holds and can do](../README.md)
- **Entry call:** `quest_ai_runner.run("declare-and-read-request-sources")`
- **Selected implementation:** **[MCP Gateway Bridge Transport](SPECS.md#declare-and-read-request-sourcesopenclaw):** Wraps a generic MCP client to speak a small fixed set of gateway tools: long-poll for events to receive, send a message, and best-effort attachment fetch. It deliberately has no code path that responds to the gateway's own permission requests, clamps the poll timeout and tolerates key spelling drift.
- **Metric:** **[Measure implementations on real cases](../../esoi/SPECS.md#metric-for-declare-and-read-request-sources):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]
  - **Measured by:**
    - **[measurement-harness](../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[scripted-check](../self/measuring_methods/SPECS.md#scripted-check)**

#### Top implementations of Declare and read request sources

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Fake-Gateway Conformance Arm (`openclaw_bridge`) | 100% (20 of 20 cases) | free |  |
| 2 | `real_gateway` | 30% (6 of 20 cases) | free |  |

The one in use is chosen at the deciding stage of the cascade (see the leaderboard), which can differ from the latest run ranked here.

**How it is scored:** **[Measure implementations on real cases](../../esoi/SPECS.md#metric-for-declare-and-read-request-sources)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### [Answer requests with practiced operations](SPECS.md#answer-requests-with-practiced-operations) (`answer-requests-with-practiced-operations`)

- **Used by:** [Declare what Quest holds and can do](../README.md)
- **Entry call:** No entry declared
- **Selected implementation:** **[Quest Entries Found by Meaning, Confirmed and Carried Out Directly](muscle_memory/SPECS.md#answer-requests-with-practiced-operationsquest_wording_then_confirmed):** The entries nearest the request in meaning (Quest's vector store) and by wording are the candidates; one fast model call confirms which the request asks for and fills its values; reads and stated changes are then carried out directly with the declared reply, held for approval when the conversation requires it, asked about when a value is missing, and correctable or undoable afterwards by a form or a follow-up message. Everything else goes to the planner.
- **Metric:** **[Measure implementations on real cases](muscle_memory/SPECS.md#metric-for-answer-requests-with-practiced-operations):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.3333), (labelled-answer-check, 0.3333), (resource-metering, 0.3333)]
  - **Measured by:**
    - **[measurement-harness](../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[labelled-answer-check](../self/measuring_methods/SPECS.md#labelled-answer-check)**
    - **[resource-metering](../self/measuring_methods/SPECS.md#resource-metering)**

#### Top implementations of Answer requests with practiced operations

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Quest Entries Found by Meaning, Confirmed and Carried Out Directly (`quest_wording_then_confirmed`) | 100% (73 of 73 cases) | $0.0001 | selected |
| 2 | Quest's Labeled Examples in Its Hosted Vector Store (`quest_labeled_examples`) | 70% (28 of 40 cases) | free |  |
| 3 | Quest's Standard Tools as Practiced Operations (`quest_standard_tools`) | 55% (40 of 73 cases) | free |  |

**How it is scored:** **[Measure implementations on real cases](muscle_memory/SPECS.md#metric-for-answer-requests-with-practiced-operations)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### [Match requests to labeled examples](SPECS.md#match-requests-to-labeled-examples) (`match-requests-to-labeled-examples`)

- **Used by:** [Declare what Quest holds and can do](../README.md)
- **Entry call:** No entry declared
- **Selected implementation:** None selected

## One level below

This intent is implemented by the sub-intents and solutions below it; each shows whether it goes deeper. A link to SPECS.md goes to a solution with no page of its own: its full specification, with its implementations, is there.

- **[Quest Context](internal_context/README.md)** (sub-intent): The AI knows each person's own Quest, nobody else's.
- **[State an account as it is now](SPECS.md#quest-account-truth)**: Make what the AI says about an account the account as it is now.
- **[Declare and read request sources](SPECS.md#declare-and-read-request-sources)**
- **[Answer requests with practiced operations](SPECS.md#answer-requests-with-practiced-operations)**
- **[Match requests to labeled examples](SPECS.md#match-requests-to-labeled-examples)**

## Solutions from a library

- [Give the AI a system's internal context](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/body/README.md) (`quest-context`): Declares where the system's data lives and which World tool reads it. Specializes the library `hub`.
- [Judge response quality](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/critical_thinking/README.md) (`quest-account-truth`): Whatever is to be judged is judged by the asker's own criteria, never by a standard built into the judge: a person's own standard for a reply, or a metric's own questions and scale for a rating. Specializes the library `hub`.
- [Declare and read request sources](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/body/README.md) (`declare-and-read-request-sources`): Declares where this system's requests come from (a chat, a task queue, a place where meeting action items are written) and reads the requests waiting at each, handing each over once. Adopted from the library `hub`.
- [Answer requests with practiced operations](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/body/README.md) (`answer-requests-with-practiced-operations`): A request a system handles every day is carried out by the operation the system already practices for it, in seconds and with one or two small model calls, without the planning, reading and checking a new request needs. Adopted from the library `hub`.
- [Match requests to labeled examples](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/body/README.md) (`match-requests-to-labeled-examples`): A person's request finds the few labels it most likely asks for by nearness in meaning to labeled example requests. Adopted from the library `hub`.

## Metrics

- **[Measure implementations on real cases](SPECS.md#metric-for-change-a-quest-as-asked-once):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use. (leader `orchestrator_pre_route`, 22 of 22 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-delegate-work-to-agent-sessions-run-deep-work):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use. (leader `acp_runner`, 11 of 11 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-edit-files-as-asked):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use. (leader `bounded_writer`, 20 of 20 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-write-through-mcp):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use. (leader `allowlist_writer`, 15 of 15 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-hand-off-a-goal):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use. (leader `model_judge`, 17 of 18 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-delegate-work-to-agent-sessions-goal-met-by-evidence-and-coverage):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use. (leader `goal_contract`, 53 of 53 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-delegate-work-to-agent-sessions-harness-context-subagents-recursion-ranked):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use. (leader `acp_runner`, 11 of 11 cases)

## Specification files

- Specifications beside the code: [quest_ai_runner/body/configuration](configuration/README.md), [quest_ai_runner/body/muscle_memory](muscle_memory/README.md)
- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)
- Specifications: [intent.csv](intent.csv), [problems.csv](problems.csv), [ideals.csv](ideals.csv), [solutions.csv](solutions.csv), [implementations.csv](implementations.csv), [metrics.csv](metrics.csv)
- This intent's solutions, problems and ideals are kept in the folders beside the code listed above; `esoi specs where ID` names the file of any specification
- Diagram page: [diagram.md](diagram.md)

*Generated from the CSV files beside this page by `esoi readmes`. Edit the CSV files, not this page.*
