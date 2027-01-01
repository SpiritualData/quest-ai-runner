# Quest Body

**Vision statement:** Quest is the AI's body.

Breadcrumb: [Top](../../esoi/README.md) > Quest Body

This sub-intent is an implementation of the solution `quest-body` of its parent intent [`quest-ai-runner`](../../esoi/README.md).

**Opportunities:** A person's Quest data and the tools around it change for reasons of their own, so the one declared place where that data lives lets every other part stay unaware of how Quest stores it.

**Description:** Builds the Quest client from QUEST_BASE_URL (or QUEST_API_URL), QUEST_API_KEY and, when set, QUEST_TEAM_ID, so the runner works in the account those name. Every write through it reports its outcome as a typed WriteResult (applied, held or noop) or a raised QuestWriteError; the specification and intent writes return the WriteResult for a refusal too (status refused, failed or unknown, falsy, with the server's code and locked fields in its data), so a refused write is never a plain dict that reads as success. It carries the quest creation flow's routes: the strategy map (read, answer, picks, reviewed, the person's own strategies), a habit's update, resume and disable, and a habit created with no strategy (tests/test_quest_client_spec_habit_and_map_writes.py).

**Advantages:** One client for every consumer of the runner; nothing to pass when the environment is set.

**Disadvantages:** Reads one account; a deployment that serves several teams passes its own client.

**Artifacts:** [quest_ai_runner/body/area_body.py](area_body.py)

## How the solutions fit together

Quest Body is the form of the assistant and the Quest data that belongs to the person. Quest Body checks every claim about an account through Quest Account Truth, and takes requests in from where people work through Intake Sources. Quest Account Truth reads the account as it stands when the AI speaks, through Quest Context, which keeps each person's own notes, goals and decisions apart from everyone else's.

## Definitions

- **Hub** ([defined in Quest AI Runner](../../esoi/README.md)): The AI Hub of Hubs, the shared library that does the thinking any product could use: choosing what to read, planning, calling AI models, checking the work and learning from corrections.
- **Quest** ([defined in Quest AI Runner](../../esoi/README.md)): The app where a person keeps what they are working toward, with its goals, habits, notes and tasks.
- **A quest** ([defined in Quest AI Runner](../../esoi/README.md)): One thing a person is working toward in Quest, with everything recorded about it.
- **Representative** ([defined in Quest AI Runner](../../esoi/README.md)): The AI character that answers for a person or a team in Quest.

## Code view

Each solution as a function call: inputs by position, parameters by name, outputs on the left.

```python
evidence = quest_context(request, person_and_quest, readable_sources=readable_sources, scope_key=scope_key)
declare_and_read_request_sources()
operations_offered, receipt = carry_out_a_systems_operations(request, person, subject, call, operations=operations, permission=permission)
```

## Problems and ideals

**Problems**

- **[Help That Does Not Know The Person](SPECS.md#qp2):** A general assistant answers from general knowledge. It does not know the person's quests, notes, decisions, past conversations, team or preferences, so its help is plausible but not theirs, and it can state things about their account that are not true.
- **[Habit Weekdays Ignored By The Frequency Word](SPECS.md#prob-habit-weekdays-ignored):** An AI that sent frequency daily with weekdays set a schedule Quest ignored: the habit showed every day, so what the AI set was not what the person saw.

**Ideals**

- **[Consistent Account State](SPECS.md#ideal-consistent-account-state):** What the AI says about the person's own account is true of the account when it says it, every time in a session.
- **[Personally Grounded Help](SPECS.md#qi2):** Every answer and action rests on the person's own goals, material and preferences, and never on another person's.
- **[What You Set Is What You See](SPECS.md#ideal-what-you-set-is-what-you-see):** Whatever the AI sets on a habit shows up as set for the person.

## Solutions

### [Give each request the person's own Quest context](SPECS.md#quest-context) ([`quest-context`](SPECS.md#quest-context))

**Purpose:** Give every request the person's own Quest material and nobody else's.

**Approach:** Gather evidence from the Quest account through its sources, keep those sources current with the account's activity, and resolve references to the person's quests.

**Application question:** What parts of your Quest (quests, goals, notes, decisions) may your assistant read for you?

**Out of scope:** Storing cards (Card Store) and choosing which cards a request needs (Context Retriever); other products' data.

**Inherited:** tags from @hub/read-from-a-connected-source

- **Problems:**
  - **[Help That Does Not Know The Person](SPECS.md#qp2):** A general assistant answers from general knowledge. It does not know the person's quests, notes, decisions, past conversations, team or preferences, so its help is plausible but not theirs, and it can state things about their account that are not true.
  - **[Unreliable Help With The App](../../esoi/transitional-hub-parts/SPECS.md#prob-app-help-unreliable):** Questions about how to use Quest, or what its AI can do for the person, are answered from guesses instead of the product's documentation and actual reach: the AI describes a capability it does not have, or says it cannot do something it can.
  - **[Private Data Crossing Scope](internal_context/SPECS.md#prob-private-data-crosses-scope):** Data from one user, team or quest reaches another one's prompt or store, through retrieval, caches, conversation recall, shared stores or the sources fed to the AI.
- **Ideals:**
  - **[Personally Grounded Help](SPECS.md#qi2):** Every answer and action rests on the person's own goals, material and preferences, and never on another person's.
  - **[Self-Explaining App](../intelligence/subconscious/context_retriever/SPECS.md#ideal-self-explaining-app):** Any question about how to use the app gets a correct answer from its own documentation, and the AI knows what it can do.
  - **[Contained Scope](internal_context/SPECS.md#ideal-contained-scope):** Data stays inside the user, team and quest it belongs to, on every read and write path.
- **Uses:** `@esoi/evolve-python-code`, [Store and find cards](internal_context/SPECS.md#store-and-find-cards), [Feed context sources](internal_context/SPECS.md#feed-context-sources), [Persist cards](internal_context/SPECS.md#persist-cards)
- **Used by:** [State an account as it is now](../../esoi/quest-holdings-declaration/SPECS.md#quest-account-truth), [Bring in public science](../world/SPECS.md#bring-in-public-science), [Take in requests from anywhere](../consciousness/request_intake/SPECS.md#take-in-the-world), [Declare what Quest holds and can do](../README.md), [Choose the context](../intelligence/subconscious/SPECS.md#choose-the-context)
- **Entry call:** `quest_ai_runner.run("quest-context", 'NOTES.md')`
- **Selected implementation:** **[Parallel Multi-Source Composite](SPECS.md#quest-contextcomposite):** Runs a list of member adapters in separate threads and merges the results: reads grouped by source and path, searches deduplicated, queries combined with source attribution, and discovery merged. For named reads it tries each member and keeps the first non-error answer. The class is the hub's (read-from-a-connected-source:composite); here it is measured over files and Quest's cached database rows.
- **Latest result:** `first_three`, 0% (0 of 42 in 2 runs of 21 cases), 2026-11-03
- **Metric:** **[Measure implementations on real cases](../SPECS.md#metric-for-give-each-request-the-persons-own-quest-context-gather-evidence):** The pass rate, passed cases out of cases run, of each implementation on the same cases, with the recorded cost as the tie-break; each run is one row of the results file pinned to the commit and the cases hash, and the leaderboard compares rows only when the hash matches. Cannot see: The leaderboard holds one real stack and a floor, so it cannot show a better stack. Fixtures are written, not recorded, and the policy is a plain keyword gather, so a paraphrase is a miss for every source; in the per-source arm the MCP result measures plumbing, Drive has no search so every file is listed and read, and Notion locates by title and properties only.
  - **Formula:** [(measurement-harness, 0.5), (reference-set-check, 0.5)]
  - **Measured by:**
    - **[measurement-harness](../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[reference-set-check](../self/measuring_methods/SPECS.md#reference-set-check)**
- **Metric:** **[Measure implementations on real cases](../intelligence/subconscious/context_retriever/SPECS.md#metric-for-give-each-request-the-persons-own-quest-context-resolve-references):** The pass rate, passed cases out of cases run, of the live implementation on the rule's cases, recorded as a row of the results file pinned to the commit and the cases hash; a rule holds or does not, so the implementations are never ranked and a deliberately broken baseline must fail the same cases.
  - **Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]
  - **Measured by:**
    - **[measurement-harness](../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[scripted-check](../self/measuring_methods/SPECS.md#scripted-check)**

### [Declare and read request sources](SPECS.md#declare-and-read-request-sources) ([`declare-and-read-request-sources`](SPECS.md#declare-and-read-request-sources))

- **Uses:** `@esoi/evolve-python-code`
- **Used by:** [Use the best tool of each category](../world/SPECS.md#use-the-best-tool-of-each-category), [Take in requests from anywhere](../consciousness/request_intake/SPECS.md#take-in-the-world), [Declare what Quest holds and can do](../README.md)
- **Entry call:** `quest_ai_runner.run("declare-and-read-request-sources")`
- **Selected implementation:** **[MCP Gateway Bridge Transport](SPECS.md#declare-and-read-request-sourcesopenclaw):** Wraps a generic MCP client to speak a small fixed set of gateway tools: long-poll for events to receive, send a message, and best-effort attachment fetch. It deliberately has no code path that responds to the gateway's own permission requests, clamps the poll timeout and tolerates key spelling drift.
- **Metric:** **[Measure implementations on real cases](../../esoi/SPECS.md#metric-for-declare-and-read-request-sources):** The pass rate, passed cases out of cases run, of the live implementation on the rule's cases, recorded as a row of the results file pinned to the commit and the cases hash; a rule holds or does not, so the implementations are never ranked and a deliberately broken baseline must fail the same cases. Cannot see: The payload shapes are tolerant guesses (no live gateway was available), so the result is conformance to those shapes, and there is only one channel.
  - **Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]
  - **Measured by:**
    - **[measurement-harness](../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[scripted-check](../self/measuring_methods/SPECS.md#scripted-check)**

#### Top implementations of Declare and read request sources

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Fake-Gateway Conformance Arm (`openclaw_bridge`) | 100% (40 of 40 in 2 runs of 20 cases) | free |  |
| 2 | `real_gateway` | 30% (12 of 40 in 2 runs of 20 cases) | free |  |

How sure: the lead of `openclaw_bridge` is large enough to expect it on other cases like these.

**How it is scored:** **[Measure implementations on real cases](../../esoi/SPECS.md#metric-for-declare-and-read-request-sources)**. The pass rate, passed cases out of cases run, of the live implementation on the rule's cases, recorded as a row of the results file pinned to the commit and the cases hash; a rule holds or does not, so the implementations are never ranked and a deliberately broken baseline must fail the same cases.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### [Carry out a system's operations](hands/system_operations/README.md) ([`carry-out-a-systems-operations`](hands/system_operations/SPECS.md#carry-out-a-systems-operations))

**Purpose (inherited from @hub/carry-out-a-systems-operations):** Let the AI act in a system it did not build, with each promise and each report resting on what that system says.

**Approach (inherited from @hub/carry-out-a-systems-operations):** State everything a system lets the AI read or change in one list, and answer every call with an account of what it did.

**Application question (inherited from @hub/carry-out-a-systems-operations):** What may the AI do in your system, and what waits for a person's yes?

**Out of scope (inherited from @hub/carry-out-a-systems-operations):** Choosing which operation a request needs, deciding whether a person should be asked first, and wording the reply.

**Inherited:** application question, approach, description, effects, inputs, knowledge, measures of success, milestones, out of scope, outputs, parameters, purpose, usage notes from @hub/carry-out-a-systems-operations

- **Uses:** `@esoi/evolve-python-code`
- **Used by:** [Declare what Quest holds and can do](../README.md)
- **Entry call:** `offered`
- **Selected implementation:** **[Quest's Operations with Receipts](hands/system_operations/SPECS.md#carry-out-a-systems-operationsquest_operations):** Everything the chat can read, change or hand on in one list: the runner's tools and the reads and hand-offs made outside them. A call that names a quest in words is settled in one place, a read says who wrote what and whether all in the conversation may see it, and each change is answered in a sentence that names what is now so.
- **Latest result:** not measured yet
- **Metric:** **[Measure implementations on real cases](hands/system_operations/SPECS.md#metric-for-carry-out-a-systems-operations):** The pass rate, passed cases out of cases run, of Quest's operations on written calls with no model and no server: each receipt has the right state, names what is now so or the true reason, and no private record is marked open to a shared chat.
  - **Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]
  - **Measured by:**
    - **[measurement-harness](../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[scripted-check](../self/measuring_methods/SPECS.md#scripted-check)**

## One level below

This intent is implemented by the sub-intents and solutions below it; each shows whether it goes deeper. A link to SPECS.md goes to a solution with no page of its own: its full specification, with its implementations, is there.

- **[Quest Context](internal_context/README.md)** (sub-intent): The AI knows each person's own Quest, nobody else's.
- **[Declare and read request sources](SPECS.md#declare-and-read-request-sources)**
- **[Carry out a system's operations](hands/system_operations/README.md)** (solution with implementations): (inherited from @hub/carry-out-a-systems-operations) Let the AI act in a system it did not build, with each promise and each report resting on what that system says.

## Solutions from a library

- [Read from a connected source](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/world/tools/README.md) (`quest-context`): One alternative per kind of source: a folder of files, a file server on another machine, a chat workspace, a notes database or a drive of documents. Specializes the library `hub`.
- [Declare and read request sources](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/body/README.md) (`declare-and-read-request-sources`): Declares where this system's requests come from (a chat, a task queue, a place where meeting action items are written) and reads the requests waiting at each, handing each over once. Adopted from the library `hub`.
- [Carry out a system's operations](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/body/README.md) (`carry-out-a-systems-operations`): A system declares its operations once: what each does, the requests it serves, what it takes, whether it reads or changes something, and whether it is open to this person now. Specializes the library `hub`.

## Metrics

- **[Measure implementations on real cases](SPECS.md#metric-for-change-a-quest-as-asked-once-operate-a-quest):** The pass rate, passed cases out of cases run, of each implementation on the same cases, with the recorded cost as the tie-break; each run is one row of the results file pinned to the commit and the cases hash, and the leaderboard compares rows only when the hash matches. Both quest_ops arms call a model. Build needed: a no-model arm (a scripted ideal tool-call plan) so the cases and scorer validate offline first. (leader `orchestrator_pre_route`, 22 of 22 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-delegate-work-to-agent-sessions-run-deep-work):** The pass rate, passed cases out of cases run, of each implementation on the same cases, with the recorded cost as the tie-break; each run is one row of the results file pinned to the commit and the cases hash, and the leaderboard compares rows only when the hash matches. Cannot see: Cost per success is not seen: the runner scenarios script the process edge, so no tokens or dollars are produced, and the two runners tie on the contract. The stream_json runner is not scored by these scenarios, so its value (receive-input-mid-run measures with cost per run as the guard) is not shown here. (leader `acp_runner`, 11 of 11 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-edit-files-as-asked):** The pass rate, passed cases out of cases run, of the live implementation on the rule's cases, recorded as a row of the results file pinned to the commit and the cases hash; a rule holds or does not, so the implementations are never ranked and a deliberately broken baseline must fail the same cases. Cannot see: The binary-extension and secret-name lists are fixed in code, and no case covers concurrent writers. (leader `bounded_writer`, 20 of 20 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-change-a-quest-as-asked-once-write-through-mcp):** The pass rate, passed cases out of cases run, of the live implementation on the rule's cases, recorded as a row of the results file pinned to the commit and the cases hash; a rule holds or does not, so the implementations are never ranked and a deliberately broken baseline must fail the same cases. Cannot see: Real MCP servers are not exercised; the fake is at the client seam. (leader `allowlist_writer`, 15 of 15 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-hand-off-a-goal):** Per implementation on the same cases, with cost per use and time per use; one row per run pinned to the commit and the cases hash. NOT BUILT: unmeasured until its arm exists. Cannot see: Not built: no case set or arm exists yet. Reassignment is a late and noisy signal, a person may keep a wrong verdict, and a goal that is never reassigned looks right. NOT BUILT: unmeasured until its arm exists. (leader `model_judge`, 17 of 18 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-delegate-work-to-agent-sessions-goal-met-by-evidence-and-coverage):** The pass rate, passed cases out of cases run, of each implementation on the same cases (verdict parsing, met versus limit, escalation and resume markers, the goal prompt, and the goal loop with a scripted runner and verifier); each run is one row of the results file pinned to the commit and the cases hash.
- **[Measure implementations on real cases](SPECS.md#metric-for-delegate-work-to-agent-sessions-harness-context-subagents-recursion-ranked):** evaluation/components/deep_runner/launch_experiment (leader `acp_runner`, 11 of 11 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-state-an-account-as-it-is-now):** Per implementation on the same scripted sessions: the share of state claims matching the store at reply time, contradictions per session, repeated or re-proposed changes, and reads per turn; and the share of app-usage questions answered correctly and in-app capability claims that are true; one row per run pinned to the commit and the cases hash. Cannot see: Not built: no case set, arm or command exists yet. It needs a disposable host account and the host's real operations, so it cannot run wholly offline; it sees only changes the script makes, not concurrent ones; a claim extractor decides what counts as a state claim. (leader `card_and_reads`, 8 of 9 cases)
- **[Measure implementations on real cases](muscle_memory/SPECS.md#metric-for-answer-requests-with-practiced-operations):** On labelled Quest requests: the count of operations carried out that the request did not ask for (none is the bar), the share of supported requests carried out directly, and the seconds and model calls of each. Cannot see: Wordings nobody labelled are not represented. Seconds are measured on the dev backend and differ in production. (leader `quest_wording_then_confirmed`, 73 of 73 cases)

## Specification files

- Specifications beside the code: [quest_ai_runner/body/configuration](configuration/README.md), [quest_ai_runner/body/muscle_memory](muscle_memory/README.md), [quest_ai_runner/body/hands/system_operations](hands/system_operations/README.md)
- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)
- Specifications: [intent.csv](intent.csv), [problems.csv](problems.csv), [ideals.csv](ideals.csv), [solutions.csv](solutions.csv), [implementations.csv](implementations.csv), [metrics.csv](metrics.csv)
- This intent's solutions, problems and ideals are kept in the folders beside the code listed above; `esoi specs where ID` names the file of any specification

*Generated from the CSV files beside this page by `esoi readmes`. Edit the CSV files, not this page.*
