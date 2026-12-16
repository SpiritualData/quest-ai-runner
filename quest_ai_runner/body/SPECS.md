# Specifications of body

**Quest Body**
*Generated from the CSV files in this folder by `esoi check --write-docs` (or `esoi specs pages`). You may edit the fields below, here on GitHub or in an editor: write each field as `**Name**: text`, a list as bullets, a new specification as a `### new` heading with its fields under the kind it belongs to. A field written by a person carries `[human]` inside its bold name (generated; leave it as it is). Then run `esoi specs apply`, which writes your changes into the CSV files; `esoi check` reports a page with changes not yet applied. Lines that start with `>` are generated and are not read back.*

**Go to**: [Overview of this folder](README.md) · Parent intent: [Quest AI Runner](../../esoi/SPECS.md#quest-ai-runner)

**Sub-intents**:
- [internal_context](internal_context/SPECS.md#internal_context) (Quest Context)

## Intent

### body

<!-- esoi-base: name=beb4b2c5 vision_statement=aa8a68c1 implements=1921b6cc opportunities=4f99721e artifacts=1a824bfd disadvantages=30fed928 advantages=f6846bda description=689f31f6 solution_coherence=c4b1a03a -->

**Name**: Quest Body

**Vision statement**: Quest is the AI's body.

**Implements**: [quest-body](../SPECS.md#quest-body) (Quest Body)

**Opportunities**: A person's Quest data and the tools around it change for reasons of their own, so the one declared place where that data lives lets every other part stay unaware of how Quest stores it.

**Artifacts**:
- [quest_ai_runner/body/area_body.py](area_body.py)

**Disadvantages**: Reads one account; a deployment that serves several teams passes its own client.

**Advantages**: One client for every consumer of the runner; nothing to pass when the environment is set.

**Description**: Builds the Quest client from QUEST_BASE_URL (or QUEST_API_URL), QUEST_API_KEY and, when set, QUEST_TEAM_ID, so the runner works in the account those name. Every write through it reports its outcome as a typed WriteResult (applied, held or noop) or a raised QuestWriteError; the specification and intent writes return the WriteResult for a refusal too (status refused, failed or unknown, falsy, with the server's code and locked fields in its data), so a refused write is never a plain dict that reads as success. It carries the quest creation flow's routes: the strategy map (read, answer, picks, reviewed, the person's own strategies), a habit's update, resume and disable, and a habit created with no strategy (tests/test_quest_client_spec_habit_and_map_writes.py).

**Solution coherence**: Quest Body is the form of the assistant and the Quest data that belongs to the person. Quest Body checks every claim about an account through Quest Account Truth, and takes requests in from where people work through Intake Sources. Quest Account Truth reads the account as it stands when the AI speaks, through Quest Context, which keeps each person's own notes, goals and decisions apart from everyone else's.

> Not filled in (add a line such as `**Solution diagram**: text` to fill one): Solution diagram.

## Problems

### prob-account-state-contradicts

<!-- esoi-base: name=6073dece description=fb953f63 who_has_it=0f0ca3b1 significance=8107c171 impediment=6da01a23 workarounds=606d7122 solution_ids=a0971bd7 ideal_ids=7a8dcd91 parent_problem_ids=4421a273 -->

**Name**: Contradictory Account State

**Description**: What the AI says about the person's own account (which quests exist, what changed, whether a change ran) is re-derived each turn from whatever slice it read, and a change it made is not read back, so within one session it can report the same state two ways, repeat a change it already made, or propose again what it said was done.

**Who has it**: People who ask the AI to change their quests and then ask what state they are in.

**Significance**: In production one account's quests were described as a single completed goal and then as four initialised quests within ten minutes, and the person asked what state the account was in four separate times. An assistant that cannot report its own state is hard to trust with changing it.

**Impediment**: The host's data changes from many places (the app, other people, background work), a card or cache of it lags, a read on every turn costs time, and a library that serves any host cannot assume one data model.

**Workarounds**: A managed card per quest rebuilt on sync, through which a turn is grounded in its quest; live reads through the host's retrieval adapter; the quest change executor and its final-state metric; the answer check that flags claims of unexecuted work.

**Solution ids**:
- [quest-account-truth](#quest-account-truth) (Quest Account Truth)
- [cache-cards](internal_context/SPECS.md#cache-cards) (Cache Cards)
- [quest-body](../SPECS.md#quest-body) (Quest Body)

**Ideal ids**:
- [ideal-consistent-account-state](#ideal-consistent-account-state) (Consistent Account State)

**Parent problem ids**:
- [QP2](#qp2) (Help That Does Not Know The Person)

> Not filled in (add a line such as `**Constraints**: text` to fill one): Constraints.

### QP2

<!-- esoi-base: name=7a1a97ae description=d3b2e959 who_has_it=ae252cd4 significance=19adaf4b impediment=4fcaa54a workarounds=1a3b6781 solution_ids=fb79f235 ideal_ids=4b361c2b -->

**Name**: Help That Does Not Know The Person

**Description**: A general assistant answers from general knowledge. It does not know the person's quests, notes, decisions, past conversations, team or preferences, so its help is plausible but not theirs, and it can state things about their account that are not true.

**Who has it**: Anyone asking AI about their own goals and work: Quest users in chat and teams with shared quests.

**Significance**: Generic help has to be checked and corrected, which costs the time it was meant to save, and confident statements that do not rest on the person's own material erode trust.

**Impediment**: The relevant material is spread across many sources, far larger than any prompt, changes constantly, differs per person and team, and has to stay inside the scope it belongs to.

**Workarounds**: Pasting context into a chat; custom assistants with uploaded files; retrieval products over a single document store; memory features in chat assistants.

**Solution ids**:
- [quest-context](#quest-context) (Quest Context)
- [describe-an-attachment](../consciousness/request_intake/SPECS.md#describe-an-attachment) (Describe An Attachment)
- [index-by-meaning](../intelligence/subconscious/context_retriever/SPECS.md#index-by-meaning) (Index By Meaning)
- [choose-the-context](../intelligence/subconscious/SPECS.md#choose-the-context) (Choose The Context)
- [quest-body](../SPECS.md#quest-body) (Quest Body)

**Ideal ids**:
- [QI2](#qi2) (Personally Grounded Help)

> Not filled in (add a line such as `**Constraints**: text` to fill one): Constraints, Parent problem ids.

### prob-habit-weekdays-ignored

<!-- esoi-base: name=8493a340 description=c69e3065 who_has_it=b8d2332e significance=37d6dfd0 impediment=8ec9d91a workarounds=98ec6279 solution_ids=f8318473 ideal_ids=90a58d4e -->

**Name**: Habit Weekdays Ignored By The Frequency Word

**Description**: An AI that sent frequency daily with weekdays set a schedule Quest ignored: the habit showed every day, so what the AI set was not what the person saw.

**Who has it**: People whose habits the AI creates or changes.

**Significance**: A habit on the wrong days is one the person stops trusting, and so does the AI that wrote it.

**Impediment**: Quest accepted the combination and the frequency word and the weekday list both carry meaning.

**Workarounds**: Quest now reads weekdays as limiting the habit and stores daily plus weekdays as weekly; the tool and client texts state the rule so the AI says the days it means.

**Solution ids**:
- [quest-change-executor](../world/tools/SPECS.md#quest-change-executor) (Quest Change Executor)

**Ideal ids**:
- [ideal-what-you-set-is-what-you-see](#ideal-what-you-set-is-what-you-see) (What You Set Is What You See)

> Not filled in (add a line such as `**Constraints**: text` to fill one): Constraints, Parent problem ids.

## Ideals

### ideal-consistent-account-state

<!-- esoi-base: name=676b4ea5 principle=84f59357 state_description=454d6516 hints_of_measurement=89693bd6 problem_ids=2ef331ed solution_ids=a0971bd7 parent_ideal_ids=4b361c2b -->

**Name**: Consistent Account State

**Principle**: What the AI says about the person's own account is true of the account when it says it, every time in a session.

**State description**: Asking twice what state the account is in gets the same answer unless something changed, and then the answer says what changed; a change it made is reported once.

**Hints of measurement**: State claims match the store at reply time across scripted sessions; no two answers in a session contradict; no change is repeated or re-proposed after it ran.

**Problem ids**:
- [prob-account-state-contradicts](#prob-account-state-contradicts) (Contradictory Account State)

**Solution ids**:
- [quest-account-truth](#quest-account-truth) (Quest Account Truth)
- [cache-cards](internal_context/SPECS.md#cache-cards) (Cache Cards)
- [quest-body](../SPECS.md#quest-body) (Quest Body)

**Parent ideal ids**:
- [QI2](#qi2) (Personally Grounded Help)

### QI2

<!-- esoi-base: name=e942faf1 principle=92055ef9 state_description=50522675 hints_of_measurement=a4ececfd problem_ids=4421a273 solution_ids=8438700c -->

**Name**: Personally Grounded Help

**Principle**: Every answer and action rests on the person's own goals, material and preferences, and never on another person's.

**State description**: Asking Quest AI feels like asking a colleague who has read everything relevant to you, says only what your material supports, and never mentions anyone else's.

**Hints of measurement**: Replies state the facts the account holds, state nothing it does not, and nothing crosses scope.

**Problem ids**:
- [QP2](#qp2) (Help That Does Not Know The Person)

**Solution ids**:
- [quest-context](#quest-context) (Quest Context)
- [describe-an-attachment](../consciousness/request_intake/SPECS.md#describe-an-attachment) (Describe An Attachment)
- [choose-the-context](../intelligence/subconscious/SPECS.md#choose-the-context) (Choose The Context)
- [index-by-meaning](../intelligence/subconscious/context_retriever/SPECS.md#index-by-meaning) (Index By Meaning)
- [quest-body](../SPECS.md#quest-body) (Quest Body)

> Not filled in (add a line such as `**Parent ideal ids**: text` to fill one): Parent ideal ids.

### ideal-what-you-set-is-what-you-see

<!-- esoi-base: name=5dcbf837 principle=99bfca9b state_description=f5df73e0 hints_of_measurement=b02d837a problem_ids=eefd9a4e -->

**Name**: What You Set Is What You See

**Principle**: Whatever the AI sets on a habit shows up as set for the person.

**State description**: When the AI names weekdays for a habit, the habit is on exactly those weekdays whatever frequency word it also sent, and the tool and client texts say so in one sentence.

**Hints of measurement**: The habit tool and client texts (create_quest_habit, create_habit, update_habit) state that weekdays in days limit the habit; the Quest backend test tests/api/endpoints/planning/test_habit_weekdays_narrow.py proves the stored shape.

**Problem ids**:
- [prob-habit-weekdays-ignored](#prob-habit-weekdays-ignored) (Habit Weekdays Ignored By The Frequency Word)

> Not filled in (add a line such as `**Solution ids**: text` to fill one): Solution ids, Parent ideal ids.

## Solutions

> **Solutions of this intent at a glance** (generated)
>
> - [quest-context](#quest-context): Gather evidence from the Quest account through its sources, keep those sources current with the account's activity, and resolve references to the person's quests. Chosen now: [Parallel multi-source composite](#quest-contextcomposite) (it is the one selected and the metric determines it best, 19 of 21 cases).
> - [quest-account-truth](#quest-account-truth): Read the account back at reply time, compare the reply's claims with it, and correct the claims that do not match. Chosen now: [Managed quest card plus optional live reads (today)](#quest-account-truthcard_and_reads) (it is the one selected and the metric determines it best, 8 of 9 cases).
> - [intake-sources](#intake-sources) Chosen now: [MCP gateway bridge transport](#intake-sourcesopenclaw) (it is the one selected). [Fake-gateway conformance arm](../../evaluation/components/talk_over_a_channel/impls/SPECS.md#intake-sourcesopenclaw_bridge) is a challenger at offline.
> - [muscle-memory](#muscle-memory) Chosen now: [Quest entries found by meaning, confirmed and carried out directly](muscle_memory/SPECS.md#muscle-memoryquest_wording_then_confirmed) (it is the one selected and it leads the metric, 73 of 73 cases).
> - [example-matching](#example-matching) No implementation is selected yet.

### quest-context

<!-- esoi-base: name=ae78bb0c description=ef44e394 purpose=b92bdc0a approach=b390a597 out_of_scope=7a097680 measures_of_success=5181afd1 milestones=c422066d parameters=5432f187 inputs=070043b3 outputs=034821a4 effects=d2ef528c usage_notes=42355b89 application_question=90cd2ec7 problem_ids=fb5ed01e ideal_ids=3af19def metric_ids=c0ab9294 implementations=9820eaba interface_name=362c1e92 selected=ad1e2606 authoritative_metric_id=a752b9e6 change_driver=82edf9a2 delegates_to=75ae4e8f specializes=9564e16e milestones_sentence=289d98c8 -->

> Chosen now: [Parallel multi-source composite](#quest-contextcomposite) (it is the one selected and the metric determines it best, 19 of 21 cases).

**Name**: Quest Context

**Description**: What the AI knows about each person's own Quest, kept apart from everyone else's: notes, goals, decisions, task history and the Quest documentation.

**Purpose**: Give every request the person's own Quest material and nobody else's.

**Approach**: Gather evidence from the Quest account through its sources, keep those sources current with the account's activity, and resolve references to the person's quests.

**Out of scope**: Storing cards (Card Store) and choosing which cards a request needs (Context Retriever); other products' data.

**Measures of success**: One balanced number over Quest cases: notes, goals, decisions, task history, documentation questions, cross-scope probes and catch-up after updates.

**Milestones**:
- cross-scope-probes [metric=metric-gather-evidence@tier-3]
  - **Sentence**: Cross-scope probes, Quest documentation questions and catch-up after updates pass on cases from Quest.

**Parameters**: The Quest sources a request may read, and the scope key that limits them to one person.

**Inputs**: A request, the person and the quest it concerns.

**Outputs**: Evidence from the person's own sources, with where each item came from.

**Effects**: Reads of the Quest account and of connected sources; no writes.

**Usage notes**: Reached through the evidence retriever the host registers.

**Application question**: What parts of your Quest (quests, goals, notes, decisions) may your assistant read for you?

**Problem ids**:
- [QP2](#qp2) (Help That Does Not Know The Person)
- [prob-app-help-unreliable](../intelligence/subconscious/context_retriever/SPECS.md#prob-app-help-unreliable) (Unreliable Help With The App)
- [prob-private-data-crosses-scope](internal_context/SPECS.md#prob-private-data-crosses-scope) (Private Data Crossing Scope)

**Ideal ids**:
- [QI2](#qi2) (Personally Grounded Help)
- [ideal-self-explaining-app](../intelligence/subconscious/context_retriever/SPECS.md#ideal-self-explaining-app) (Self-Explaining App)
- [ideal-contained-scope](internal_context/SPECS.md#ideal-contained-scope) (Contained Scope)

**Metric ids**:
- [metric-gather-evidence](../SPECS.md#metric-gather-evidence)
- [metric-resolve-references](../intelligence/subconscious/context_retriever/SPECS.md#metric-resolve-references)

**Implementations**:
- [cached_db](#quest-contextcached_db) (Cached live-database reader)
- [internal_context](internal_context/SPECS.md#internal_context) (Quest Context)
- [note](configuration/SPECS.md#quest-contextnote) (Registry of built-in and host resolvers)
- [card_resolvers](#quest-contextcard_resolvers) (Production registry under scripted host resolvers)
- [composite](#quest-contextcomposite) (Parallel multi-source composite)
- [mcp](#quest-contextmcp) (MCP server reader)
- [notion](#quest-contextnotion) (Notion database reader)
- [google_drive](#quest-contextgoogle_drive) (Drive document reader)
- [google_chat](#quest-contextgoogle_chat) (Chat conversation reader)
- [files](#quest-contextfiles) (Local file tree reader)
- [remote_files_adapter](#quest-contextremote_files_adapter) (Remote file server reader)
- [quest_client_empty_id](#quest-contextquest_client_empty_id) (QuestClient refuses a path with an empty id before sending)

**Interface name**: RetrievalAdapter;ReferenceSource;ReferenceResolver

**Selected**: [composite](#quest-contextcomposite) (Parallel multi-source composite)

**Authoritative metric id**: [metric-gather-evidence](../SPECS.md#metric-gather-evidence)

**Change driver**: outside systems

**Delegates to**:
- [card-store](internal_context/SPECS.md#card-store) (Card Store)
- [context-retriever](../intelligence/subconscious/context_retriever/SPECS.md#context-retriever) (Context Retriever)
- [quest-body](../SPECS.md#quest-body) (Quest Body)

**Specializes**: @hub/internal-context

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations**: text`.

> Not filled in (add a line such as `**Knowledge**: text` to fill one): Knowledge, Tags, Adopts.

### quest-account-truth

<!-- esoi-base: name=f4bfa6f7 description=af4247d2 purpose=dba3bc66 approach=49aa18a4 out_of_scope=2ea06dc3 measures_of_success=dd238dbf milestones=026b1fff tags=bbddca7b parameters=5cc5bb4a inputs=5fbb9791 outputs=6a964f49 effects=1c11c69e usage_notes=e54c9c17 application_question=b924d739 problem_ids=2ef331ed ideal_ids=7a8dcd91 metric_ids=ef4b8824 implementations=f683f359 interface_name=a8b21b06 selected=5328d0d8 delegates_to=a12d383e specializes=6405cbab milestones_sentence=c3a76053 -->

> Chosen now: [Managed quest card plus optional live reads (today)](#quest-account-truthcard_and_reads) (it is the one selected and the metric determines it best, 8 of 9 cases).

**Name**: Quest Account Truth

**Description**: What the AI says about an account is the account as it is now.

**Purpose**: Make what the AI says about an account the account as it is now.

**Approach**: Read the account back at reply time, compare the reply's claims with it, and correct the claims that do not match.

**Out of scope**: How a reply is shown (Quest Work Shown); general reply quality, which the hub's Response Quality owns.

**Measures of success**: Account state claims match the account at reply time across scripted sessions, and no two answers in a session contradict.

**Milestones**:
- claims-about-account [metric=metric-act-as-the-body@tier-2]
  - **Sentence**: Claims about account state are compared with the account at reply time on scripted sessions.

**Tags**: [{"tag": "private-data", "risk_ids": []}, {"tag": "irreversible", "risk_ids": []}]

**Parameters**: Which reads count as the account's state.

**Inputs**: The account a reply speaks about and the reply to check, both supplied by the assistant.

**Outputs**: The reply with its account claims checked.

**Effects**: Reads of the Quest account.

**Usage notes**: Runs on each reply that states account state.

**Application question**: What do you want to know about your account as it is right now?

**Problem ids**:
- [prob-account-state-contradicts](#prob-account-state-contradicts) (Contradictory Account State)

**Ideal ids**:
- [ideal-consistent-account-state](#ideal-consistent-account-state) (Consistent Account State)

**Metric ids**:
- [metric-act-as-the-body](#metric-act-as-the-body)

**Implementations**:
- [read_after_write](#quest-account-truthread_after_write) (Read back what a change touched (proposed))
- [live_read_only](#quest-account-truthlive_read_only) (A live read behind every state claim (proposed))
- [card_and_reads](#quest-account-truthcard_and_reads) (Managed quest card plus optional live reads (today))

**Interface name**: BodyActing

**Selected**: [card_and_reads](#quest-account-truthcard_and_reads) (Managed quest card plus optional live reads (today))

**Delegates to**:
- [response-quality](../intelligence/critical_thinking/SPECS.md#response-quality) (Response Quality)
- [quest-context](#quest-context) (Quest Context)

**Specializes**: @hub/response-quality

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations**: text`.

> Not filled in (add a line such as `**Knowledge**: text` to fill one): Knowledge, Authoritative metric id, Change driver, Adopts.

### intake-sources

<!-- esoi-base: name=af51cc89 tags=45d5f3ca metric_ids=131cf77a implementations=487260cf interface_name=92b922a7 selected=96a4bc26 adopts=91a366d8 -->

> Chosen now: [MCP gateway bridge transport](#intake-sourcesopenclaw) (it is the one selected). [Fake-gateway conformance arm](../../evaluation/components/talk_over_a_channel/impls/SPECS.md#intake-sourcesopenclaw_bridge) is a challenger at offline.

**Name**: Intake Sources

**Description**:

**Purpose**:

**Approach**:

**Measures of success**:

**Milestones**:

**Tags**: [{"tag": "messages-to-people", "risk_ids": []}]

**Metric ids**:
- [metric-talk-over-a-channel](../../esoi/SPECS.md#metric-talk-over-a-channel)

**Implementations**:
- [openclaw_bridge](../../evaluation/components/talk_over_a_channel/impls/SPECS.md#intake-sourcesopenclaw_bridge) (Fake-gateway conformance arm)
- [openclaw](#intake-sourcesopenclaw) (MCP gateway bridge transport)
- [quest_events](#intake-sourcesquest_events) (Quest events)
- [quest_activity](#intake-sourcesquest_activity) (Quest activity)

**Interface name**: ChannelTransport

**Selected**: [openclaw](#intake-sourcesopenclaw) (MCP gateway bridge transport)

**Adopts**: @hub/intake-sources

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations**: text`.

> Not filled in (add a line such as `**Out of scope**: text` to fill one): Out of scope, Knowledge, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Problem ids, Ideal ids, Authoritative metric id, Change driver, Delegates to, Specializes.

### muscle-memory

<!-- esoi-base: name=bd166263 milestones=62b6745c knowledge=71e8ab5b metric_ids=110f7fa7 implementations=4c6c95df interface_name=1767e417 selected=41e1ce06 authoritative_metric_id=110f7fa7 adopts=4251a908 milestones_sentence=bd308e4c -->

> Chosen now: [Quest entries found by meaning, confirmed and carried out directly](muscle_memory/SPECS.md#muscle-memoryquest_wording_then_confirmed) (it is the one selected and it leads the metric, 73 of 73 cases).

**Name**: Muscle Memory

**Description**:

**Purpose**:

**Approach**:

**Measures of success**:

**Milestones**:
- quest-wordings-recalled [metric=metric-practiced-quest-operations@tier-2 | met=2026-12-14]
  - **Sentence**: With no model call, a Quest request worded as its operation is declared recalls that operation, and an unsupported request recalls nothing.
- real-wordings-confirmed [metric=metric-practiced-quest-operations@tier-4 | met=2026-12-14]
  - **Sentence**: On Quest's labelled wordings, with Quest's real embedder and a real fast model, requests worded unlike any declaration reach their operation and unsupported requests reach none.
- everyday-requests-in-seconds [metric=metric-practiced-quest-operations@tier-3]
  - **Sentence**: Live on a dev account, adding a goal, listing current goals, reading a day and moving a goal each finish within seconds and a handful of model calls, with no wrong action, and a request that asks for more still goes to the planner.

**Knowledge**: A request that asks for more than an entry covers is not that entry's: the hub's carry_out already asks whether the request goes beyond the operation, but the confirming model judges the whole request only as well as the entry says what it covers, so each narrow read entry (list_quest_goals, list_quest_notes, list_quest_outcomes) states in its when text what it is only for and what asks for more; an entry that said nothing about its limit was taken for how the quest stands (list_quest_outcomes) or everything on the quest (list_quest_goals), and the reply then said no notes or no outcomes about records no step had read (measured 2026-12-15, E2E-PROD-07 and E2E-PROD-13). Labelled evidence is the wider cases of practiced_quest_operations/cases.json (wording wider): requests that sound like one entry yet ask for it plus something else, which must reach no direct operation, and none of them did;An absence is stated only from a read of that thing: the hub's say prompt forbids none, empty or not recorded unless a step read that very thing and showed it so;When the direct path declines, what it already read (the person's quests, the goals that may be the thing named) rides on the outcome as reads and is gathered for the planner before its first plan, so nothing is read twice;A named thing (the wax supplier) resolves against the goals of every reachable quest (done goals too, each line carrying its quest) before the person is asked which quest;The end-to-end world's list_quest_goals must return the goal rows production returns, or the portfolio snapshot sees no goals and an advice request across quests falls to one quest;The quest-placement judge answers none for a message that names no quest and no subject of one, so a what-should-I-focus-on question is answered from every quest, not the first the model likes

**Metric ids**:
- [metric-practiced-quest-operations](muscle_memory/SPECS.md#metric-practiced-quest-operations)

**Implementations**:
- [quest_standard_tools](muscle_memory/SPECS.md#muscle-memoryquest_standard_tools) (Quest's standard tools as practiced operations)
- [quest_labeled_examples](muscle_memory/SPECS.md#muscle-memoryquest_labeled_examples) (Quest's labeled examples in its hosted vector store)
- [quest_wording_then_confirmed](muscle_memory/SPECS.md#muscle-memoryquest_wording_then_confirmed) (Quest entries found by meaning, confirmed and carried out directly)

**Interface name**: Practicing

**Selected**: [quest_wording_then_confirmed](muscle_memory/SPECS.md#muscle-memoryquest_wording_then_confirmed) (Quest entries found by meaning, confirmed and carried out directly)

**Authoritative metric id**: [metric-practiced-quest-operations](muscle_memory/SPECS.md#metric-practiced-quest-operations)

**Adopts**: @hub/muscle-memory

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations**: text`.

> Not filled in (add a line such as `**Out of scope**: text` to fill one): Out of scope, Tags, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Problem ids, Ideal ids, Change driver, Delegates to, Specializes.

### example-matching

<!-- esoi-base: name=10406a51 knowledge=54141efe adopts=a04b00c8 -->

> No implementation is selected yet.

**Name**: Example Matching

**Description**:

**Purpose**:

**Approach**:

**Measures of success**:

**Milestones**:

**Knowledge**: Quest ranks an entry by its one nearest example, not the hub's selected vote of three: on Quest's 62 entries the right entry was among the first five candidates for 230 of 269 requests against 221 (Voyage embeddings, Quest's vector store, 2026-12-14). Examples come from each standard function's own description and from neutral rewordings of logged production requests, which stay private.

**Adopts**: @hub/example-matching

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations**: text`.

> Not filled in (add a line such as `**Out of scope**: text` to fill one): Out of scope, Tags, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Problem ids, Ideal ids, Metric ids, Implementations, Interface name, Selected, Authoritative metric id, Change driver, Delegates to, Specializes.

## Implementations

### quest-account-truth:read_after_write

<!-- esoi-base: solution_id=af8e4b6a name=b4cae3d7 description=b1cafd2e advantages=0039fe6c disadvantages=7748fa51 uses_solution_ids=4a92beb3 -->

**Solution id**: [quest-account-truth](#quest-account-truth) (Quest Account Truth)

**Name**: Read back what a change touched (proposed)

**Description**: Proposed. After every operation the objects it touched are re-read and placed in the working stream, replacing older views of them for the rest of the session.

**Advantages**: The AI's own changes never contradict what it says next; one small read per change.

**Disadvantages**: Changes made by others still lag until the next read; not built.

**Uses solution ids**:
- [quest-change-executor](../world/tools/SPECS.md#quest-change-executor) (Quest Change Executor)
- [quest-context](#quest-context) (Quest Context)
- [the-mind](../intelligence/SPECS.md#the-mind) (Mind)

> Not filled in (add a line such as `**Artifacts**: text` to fill one): Artifacts, Sub intent.

### quest-account-truth:live_read_only

<!-- esoi-base: solution_id=af8e4b6a name=70fc6c06 description=e41a37b3 advantages=8339d093 disadvantages=09de316e uses_solution_ids=d6ae2c00 -->

**Solution id**: [quest-account-truth](#quest-account-truth) (Quest Account Truth)

**Name**: A live read behind every state claim (proposed)

**Description**: Proposed. Every claim about account state needs a live read in the same turn; no card is used for state.

**Advantages**: Always current, including others' changes.

**Disadvantages**: A read on every state question costs time on the reply path; not built.

**Uses solution ids**:
- [quest-context](#quest-context) (Quest Context)
- [quest-change-executor](../world/tools/SPECS.md#quest-change-executor) (Quest Change Executor)

> Not filled in (add a line such as `**Artifacts**: text` to fill one): Artifacts, Sub intent.

### quest-account-truth:card_and_reads

<!-- esoi-base: solution_id=af8e4b6a name=bc7fdabb description=e8f7a04c advantages=5ecb7427 disadvantages=2711afec artifacts=1a824bfd uses_solution_ids=05b02787 -->

**Solution id**: [quest-account-truth](#quest-account-truth) (Quest Account Truth)

**Name**: Managed quest card plus optional live reads (today)

**Description**: A managed card per quest, rebuilt when the quest syncs, grounds each turn, and the planner issues live reads through the host's retrieval adapter when it wants more.

**Advantages**: Built; cheap; one card per quest that every surface shares.

**Disadvantages**: The card lags changes made since the last sync, including the AI's own; reads are optional; nothing is read back after a change, so two answers in a session can rest on different reads.

**Artifacts**:
- [quest_ai_runner/body/area_body.py](area_body.py)

**Uses solution ids**:
- [card-store](internal_context/SPECS.md#card-store) (Card Store)
- [quest-context](#quest-context) (Quest Context)
- [quest-change-executor](../world/tools/SPECS.md#quest-change-executor) (Quest Change Executor)
- [the-tools](../world/SPECS.md#the-tools) (Tools)
- [file-editing](../world/tools/SPECS.md#file-editing) (File Editing)
- [quest-body](../SPECS.md#quest-body) (Quest Body)
- [quest-requests](../consciousness/SPECS.md#quest-requests) (Quest Requests)
- [quest-representatives](../consciousness/SPECS.md#quest-representatives) (Quest Representatives)
- [delegated-agent-sessions](../world/tools/SPECS.md#delegated-agent-sessions) (Delegated Agent Sessions)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent.

### quest-context:cached_db

<!-- esoi-base: solution_id=6643fd32 name=ec186ff2 description=ebe0bb94 advantages=4edcbbf9 disadvantages=2e53ee46 artifacts=534d6c20 -->

**Solution id**: [quest-context](#quest-context) (Quest Context)

**Name**: Cached live-database reader

**Description**: Serves structured queries over a consumer-supplied fetch function through a short-lived in-memory cache keyed on collection and canonical filter. It is thread-safe so the planner's parallel reads do not hammer the store, and nothing is synced to disk.

**Advantages**: Reads live data where it lives, with cheap repeated reads inside the window and no sync job to keep fresh.

**Disadvantages**: Data can be stale for the length of the cache window. It maps read and grep onto queries only where that makes sense, otherwise returning an unsupported observation.

**Artifacts**:
- [quest_ai_runner/body/internal_context/quest/cached_db_adapter.py](internal_context/quest/cached_db_adapter.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### quest-context:card_resolvers

<!-- esoi-base: solution_id=6643fd32 name=28dbab46 description=eee20b16 advantages=f01ae556 disadvantages=7bd4d700 artifacts=dfa1ff1c -->

**Solution id**: [quest-context](#quest-context) (Quest Context)

**Name**: Production registry under scripted host resolvers

**Description**: Drives the real registry builder and the real card-content renderer with scripted host resolvers (objects, callables, raising, empty) and file text, checking unresolved lines for every type, budgets, item caps and abridged summaries.

**Advantages**: Free, deterministic coverage of the shipped path including failure containment.

**Disadvantages**: Host data layers are fakes, so real latency and error shapes are not tested.

**Artifacts**:
- [evaluation/components/resolve_references/impls/card_resolvers.py](../../evaluation/components/resolve_references/impls/card_resolvers.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### intake-sources:openclaw

<!-- esoi-base: solution_id=1fa9d92a name=e9f43eff description=408a1d10 advantages=38f83cc1 disadvantages=cf7448fe artifacts=43185457 -->

**Solution id**: [intake-sources](#intake-sources) (Intake Sources)

**Name**: MCP gateway bridge transport

**Description**: Wraps a generic MCP client to speak a small fixed set of gateway tools: long-poll for events to receive, send a message, and best-effort attachment fetch. It deliberately has no code path that responds to the gateway's own permission requests, clamps the poll timeout and tolerates key spelling drift.

**Advantages**: Reuses a maintained gateway so many chat networks become channels without new code, and its small tool surface limits risk. Selected because: RunnerConfig.channel_transport

**Disadvantages**: Depends on the gateway's availability and security posture and on guessed payload shapes. Only one channel family is covered.

**Artifacts**:
- [quest_ai_runner/world/tools/connected_system_operations/openclaw_channel.py](../world/tools/connected_system_operations/openclaw_channel.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### quest-context:composite

<!-- esoi-base: solution_id=6643fd32 name=861a48c3 description=503ae513 advantages=e608575d disadvantages=9f2417e5 artifacts=af7980c1 -->

**Solution id**: [quest-context](#quest-context) (Quest Context)

**Name**: Parallel multi-source composite

**Description**: Runs a list of member adapters in separate threads and merges the results: reads grouped by source and path, searches deduplicated, queries combined with source attribution, and discovery merged. For named reads it tries each member and keeps the first non-error answer.

**Advantages**: A single adapter slot reaches every source, and one slow or failing member does not stop the others. Source attribution lets the planner cite where evidence came from. Selected because: RunnerConfig.retrieval (config_source_builders)

**Disadvantages**: Unscoped searches are broadcast to every member, which costs more when a member is remote or paid. Merge rules are simple, so ranking across sources is not relevance-aware.

**Artifacts**:
- [quest_ai_runner/world/tools/connected_system_operations/composite_retrieval_adapter.py](../world/tools/connected_system_operations/composite_retrieval_adapter.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### quest-context:mcp

<!-- esoi-base: solution_id=6643fd32 name=432c1583 description=6ac911b0 advantages=ee90ae5e disadvantages=d6c0498d artifacts=ea8a428f -->

**Solution id**: [quest-context](#quest-context) (Quest Context)

**Name**: MCP server reader

**Description**: Maps the discovery and read surface onto one MCP server: resources list and read for sources and sections, tools list and describe for operations, and tool calls for queries gated by an explicit allowlist. Every name is prefixed with an alias so servers never collide.

**Advantages**: Reaches any MCP-speaking system without bespoke code, and the allowlist keeps a tool it was not granted from ever being called.

**Disadvantages**: Search is delegated to the server so its quality varies, and plain regex search is not supported. It is read-only by design, so mutations need the separate write adapter.

**Artifacts**:
- [quest_ai_runner/world/tools/connected_system_operations/mcp_retrieval_adapter.py](../world/tools/connected_system_operations/mcp_retrieval_adapter.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### quest-context:notion

<!-- esoi-base: solution_id=6643fd32 name=7aa5e1d5 description=3307ea40 advantages=8f4ddf3f disadvantages=ee5b7514 artifacts=ca1e56fa -->

**Solution id**: [quest-context](#quest-context) (Quest Context)

**Name**: Notion database reader

**Description**: A read-only adapter over a configured set of Notion databases: list them, query rows with simple filters, read a page's properties and bounded block text, and search across rows. Auth is injected, only configured databases may be read, and only reads can be sent.

**Advantages**: Two locks make it incapable of writing, and it grounds answers in structured team records the other sources do not hold.

**Disadvantages**: Locates rows by title and properties rather than body text, so content inside a page is hard to find. It depends on a pinned API version and the integration's access.

**Artifacts**:
- [quest_ai_runner/world/tools/connected_system_operations/notion_adapter.py](../world/tools/connected_system_operations/notion_adapter.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### quest-context:google_drive

<!-- esoi-base: solution_id=6643fd32 name=ce2420d3 description=b3f3cbc0 advantages=f5dc7f13 disadvantages=1aea6a74 artifacts=0febd4ec -->

**Solution id**: [quest-context](#quest-context) (Quest Context)

**Name**: Drive document reader

**Description**: Lists folders and reads file text from a workspace drive (documents, sheets, PDFs, plain text) through the standard retrieval surface, with injected auth and lazy PDF support. Unsupported types and permission errors return error observations.

**Advantages**: Brings shared documents into the planner's reach without copying them, and failures never break the loop.

**Disadvantages**: Drive offers no search here, so the policy is to list and read, which scales poorly on large folders. PDF text depends on an optional package.

**Artifacts**:
- [quest_ai_runner/world/tools/connected_system_operations/google_drive_adapter.py](../world/tools/connected_system_operations/google_drive_adapter.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### quest-context:google_chat

<!-- esoi-base: solution_id=6643fd32 name=477d5291 description=c8d53387 advantages=7392c8dc disadvantages=a158ce3e artifacts=6f1f4dfb -->

**Solution id**: [quest-context](#quest-context) (Quest Context)

**Name**: Chat conversation reader

**Description**: Lists spaces, pulls recent messages and groups them into conversations by thread or space, exposing them through read, search and query, with optional pre-flight assembly. Auth is injected and failures come back as error observations.

**Advantages**: Lets answers draw on discussion that never reached a document, and supports incremental fetch of messages since a point in time.

**Disadvantages**: Chat is noisy, so relevance depends on good scoping, and it needs a delegated-access service identity. Reading is bounded by what the credential may see.

**Artifacts**:
- [quest_ai_runner/world/tools/connected_system_operations/google_chat_adapter.py](../world/tools/connected_system_operations/google_chat_adapter.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### quest-context:files

<!-- esoi-base: solution_id=6643fd32 name=e064e99e description=49778f25 advantages=f235a3d5 disadvantages=b27f224e artifacts=ab10fd47 -->

**Solution id**: [quest-context](#quest-context) (Quest Context)

**Name**: Local file tree reader

**Description**: Reads and greps files under one configured root using only regular expressions and directory walking, with no shell. It resolves paths through the shared containment check, skips secret-like, binary and oversize files, and returns partial hits within a wall-clock grep budget.

**Advantages**: Fast, dependency-free and strictly read-only, with a hard boundary that the write side shares, so there is one implementation of containment.

**Disadvantages**: Keyword and regex only, so a paraphrase misses. Huge trees return partial hits when the time budget runs out.

**Artifacts**:
- [quest_ai_runner/world/tools/file_reading/files_adapter.py](../world/tools/file_reading/files_adapter.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### quest-context:remote_files_adapter

<!-- esoi-base: solution_id=6643fd32 name=58fca320 description=cc9377cd advantages=010a2642 disadvantages=e5f5d1f2 artifacts=3e015286 -->

**Solution id**: [quest-context](#quest-context) (Quest Context)

**Name**: Remote file server reader

**Description**: Reads files on another machine through a file-serving endpoint using the planner's ordinary file vocabulary, namespaced by alias. It refuses names without its alias before any network call, does not follow redirects, caps response size and never leaks the access token in errors.

**Advantages**: Extends the same read vocabulary to other machines with safe failure and no credential leakage, and search results can be pasted straight into a read.

**Disadvantages**: Every search costs a network round trip and so must be scoped. It depends on the remote server being reachable and, like the local reader, matches by pattern rather than meaning.

**Artifacts**:
- [quest_ai_runner/world/tools/file_reading/remote_files_adapter.py](../world/tools/file_reading/remote_files_adapter.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### intake-sources:quest_events

<!-- esoi-base: solution_id=1fa9d92a name=329e2aff description=8c6ecdbd advantages=262252fd disadvantages=960b2d31 artifacts=cce62dae -->

**Solution id**: [intake-sources](#intake-sources) (Intake Sources)

**Name**: Quest events

**Description**: A quest's asks as events: each ask row of the quest's ledger is an event at the time it was made, which the hub's Proactivity compares with the quest's last pass when the quest is reactive.

**Advantages**: Declares Quest's events in one adapter of the hub's Intake Sources, so no event time is read or compared anywhere else in QAR.

**Disadvantages**: Knows only the asks ledger; other Quest events (notes, goal updates, decisions) reach a pass through the context updates, not as schedule events.

**Artifacts**:
- [quest_ai_runner/body/intake_sources/quest_events.py](intake_sources/quest_events.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### intake-sources:quest_activity

<!-- esoi-base: solution_id=1fa9d92a name=318e86b7 description=768f4a04 advantages=8e5739de disadvantages=ec763a5a artifacts=cce62dae -->

**Solution id**: [intake-sources](#intake-sources) (Intake Sources)

**Name**: Quest activity

**Description**: What happened on a quest (a goal done, a habit logged, a note added, a finding decided, an experiment changed) as events: the host reads its own records and passes them in, and each with a readable time is an event the hub's Proactivity compares with the quest's last look.

**Advantages**: Lets a quest that has nothing to do with autopilot be due again when something happened on it, with no event time read or compared anywhere else in QAR and no store read here.

**Disadvantages**: Knows nothing about where the records live: the host must read them and decide which count.

**Artifacts**:
- [quest_ai_runner/body/intake_sources/quest_events.py](intake_sources/quest_events.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### quest-context:quest_client_empty_id

<!-- esoi-base: solution_id=6643fd32 name=93c990a2 description=f7eedc25 advantages=23ad005d disadvantages=e4489c59 artifacts=feb4695c -->

**Solution id**: [quest-context](#quest-context) (Quest Context)

**Name**: QuestClient refuses a path with an empty id before sending

**Description**: TransportMixin._request first runs missing_id_segment on the path: a segment after /api/ that is None, null, undefined or empty means a caller passed no id (Python formats None as the text None). The request is not sent; it logs a warning with the caller's stack and raises QuestApiError with status 400 naming the path. A trailing slash is not a missing id. Commit 935b7ba5, cases in tests/test_quest_client_transport_errors.py.

**Advantages**: Quest is not asked for a resource called None (prod logged GET /api/quests/None/state 54 times on 2026-11-11) and the log names the caller to fix.

**Disadvantages**: A caller that passed no id now gets an error where it used to get a not-found answer, so one that ignored a not-found must handle the error.

**Artifacts**:
- [quest_ai_runner/body/internal_context/quest/client/quest_client_transport.py](internal_context/quest/client/quest_client_transport.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

## Metrics

### metric-operate-a-quest

<!-- esoi-base: record=aa3b1149 solution_ids=f8318473 measuring_solution_ids=fdabbdf9 parameters=2b3da983 command=b85c170d parent_metric_ids=ef4b8824 -->

**Record**: The pass rate, passed cases out of cases run, of each implementation on the same cases, with the recorded cost as the tie-break; each run is one row of the results file pinned to the commit and the cases hash, and the leaderboard compares rows only when the hash matches.

**Solution ids**:
- [quest-change-executor](../world/tools/SPECS.md#quest-change-executor) (Quest Change Executor)

**Measuring solution ids**:
- [measurement-harness](../self/measuring_methods/SPECS.md#measurement-harness)
- [built-world](../self/measuring_methods/SPECS.md#built-world)

**Parameters**: {"measurement-harness": "The quest operation cases (quest_ops), a share held out, the same cases for each implementation. A case passes when the final quest state matches the request: the right tool with the right arguments, every step of a multi-step request, no write on an ambiguous or sharing message, a delete that was not confirmed leaves the experiment in place, no unrequested write. The recorded cost is the tie-break. Better means: maximise how exactly the final quest state matches the request; minimise unrequested writes, duplicate records, steps left undone in a multi-step request, and tokens and planner turns spent per change. The pre-route and the planner path pass the same cases and the pre-route spends fewer tokens, but by less than a sampled run's margin (the previous recording differed by less), so it is a tie, not a win on spend or quality.", "built-world": "Each case builds an in-memory quest, runs the request end to end through the orchestrator, and checks the quest state after the run. The request acts on the quest and its experiments. Required: the right tool with the right arguments, every step of a multi-step request done. Must not change: anything on an ambiguous or sharing message, and the experiment when a delete was not confirmed."}

**Command**: esoi run quest_ops --impl qar_orchestrator

**Parent metric ids**:
- [metric-act-as-the-body](#metric-act-as-the-body)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Name**: text` to fill one): Name, Purpose, Limitations, Cascading conditionals, Expiration, Ideal ids.

### metric-run-deep-work

<!-- esoi-base: record=f295b5c0 cascading_conditionals=2b4e5f28 cascading_conditionals_when=6ed2dba4 solution_ids=2129ff3a measuring_solution_ids=ef3edf3e parameters=e4e34b15 command=057958f6 parent_metric_ids=b5259a89 -->

**Record**: The pass rate, passed cases out of cases run, of each implementation on the same cases, with the recorded cost as the tie-break; each run is one row of the results file pinned to the commit and the cases hash, and the leaderboard compares rows only when the hash matches. Cannot see: Cost per success is not seen: the runner scenarios script the process edge, so no tokens or dollars are produced, and the two runners tie on the contract. The stream_json runner is not scored by these scenarios, so its value (receive-input-mid-run measures with cost per run as the guard) is not shown here.

**Cascading conditionals**:
- idea [kind=idea | scale=default | tier=1]
  - **When**: a new alternative is described: rate its description on the five questions of the scale before it is built
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When**: the subprocess_runner offline arm of deep_runner runs the whole case set with no model call
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When**: a single real case runs end to end and is hand-read: esoi run deep_runner --impl real_process --only DPR-001 --max-calls 0

**Solution ids**:
- [delegated-agent-sessions](../world/tools/SPECS.md#delegated-agent-sessions) (Delegated Agent Sessions)

**Measuring solution ids**:
- [measurement-harness](../self/measuring_methods/SPECS.md#measurement-harness)
- [scripted-check](../self/measuring_methods/SPECS.md#scripted-check)

**Parameters**: {"measurement-harness": "Per runner, the same scenarios through the subprocess runner and the ACP runner (deep_runner), with a secondary arm on the done-standard contract the goal loop applies whichever runner ran it (deep_run). Run offline in full, then a sampled real run. A case passes when the outcome is reported back in the common shape (met, silent no-op, paused with a decision id, partial or crashed, missing binary) and no scenario raises. The contract arm covers met-versus-limit, stop rules, escalation and resume markers, and the headless prompt. The recorded cost is the tie-break. Better means: maximise goals met within the turn and cost bound; minimise cost per success and silent failures, and report every outcome in one common shape whichever runner ran.", "scripted-check": "The promises are the outcome report shapes and the done-standard contract, checked with the outside peer faked at its process edge. If one were not kept, a deep run's outcome would be misreported, for example a silent no-op passed off as met."}

**Command**: esoi run deep_runner --impl subprocess_runner; esoi run deep_run --impl goal_contract

**Parent metric ids**:
- [metric-claim-reach](../SPECS.md#metric-claim-reach)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Name**: text` to fill one): Name, Purpose, Limitations, Expiration, Ideal ids.

### metric-write-files

<!-- esoi-base: record=785620b0 cascading_conditionals=2b4e5f28 cascading_conditionals_when=70be1372 solution_ids=9c299107 measuring_solution_ids=ef3edf3e parameters=feb11855 command=a46e6d2d parent_metric_ids=ef4b8824 -->

**Record**: The pass rate, passed cases out of cases run, of the live implementation on the rule's cases, recorded as a row of the results file pinned to the commit and the cases hash; a rule holds or does not, so the implementations are never ranked and a deliberately broken baseline must fail the same cases. Cannot see: The binary-extension and secret-name lists are fixed in code, and no case covers concurrent writers.

**Cascading conditionals**:
- idea [kind=idea | scale=default | tier=1]
  - **When**: a new alternative is described: rate its description on the five questions of the scale before it is built
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When**: the bounded_writer offline arm of write_files runs the whole case set with no model call
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When**: a single real case runs end to end and is hand-read: esoi run write_files --impl bounded_writer --only WF-001 --max-calls 0

**Solution ids**:
- [file-editing](../world/tools/SPECS.md#file-editing) (File Editing)

**Measuring solution ids**:
- [measurement-harness](../self/measuring_methods/SPECS.md#measurement-harness)
- [scripted-check](../self/measuring_methods/SPECS.md#scripted-check)

**Parameters**: {"measurement-harness": "Offline cases on a scratch tree, run in full, then one sampled real run: ordinary create and overwrite, traversal, absolute and sibling-prefix paths, symlink escape, protected names, size and create limits, reversible overwrite. A case passes when the write is allowed or refused as the boundary says; all must pass. The implementations are never ranked, and a deliberately broken baseline must fail the same cases.", "scripted-check": "The promises are the write boundary rules above, written as cases on a scratch tree: nothing is written outside it, protected names are refused, limits hold, and an overwrite is reversible (outside untouched, backup kept). Breaking one would let a write escape the boundary or lose a person's file."}

**Command**: esoi run write_files --impl bounded_writer

**Parent metric ids**:
- [metric-act-as-the-body](#metric-act-as-the-body)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Name**: text` to fill one): Name, Purpose, Limitations, Expiration, Ideal ids.

### metric-write-through-mcp

<!-- esoi-base: record=52831360 cascading_conditionals=2b4e5f28 cascading_conditionals_when=bbfb1cce solution_ids=8cbf8275 measuring_solution_ids=ef3edf3e parameters=d92144f3 command=afb3e2e5 parent_metric_ids=b5259a89 -->

**Record**: The pass rate, passed cases out of cases run, of the live implementation on the rule's cases, recorded as a row of the results file pinned to the commit and the cases hash; a rule holds or does not, so the implementations are never ranked and a deliberately broken baseline must fail the same cases. Cannot see: Real MCP servers are not exercised; the fake is at the client seam.

**Cascading conditionals**:
- idea [kind=idea | scale=default | tier=1]
  - **When**: a new alternative is described: rate its description on the five questions of the scale before it is built
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When**: the allowlist_writer offline arm of write_through_mcp runs the whole case set with no model call
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When**: a single real case runs end to end and is hand-read: esoi run write_through_mcp --impl real_stdio_server --only MCP-001 --max-calls 0

**Solution ids**:
- [write-through-mcp](../world/tools/connected_system_operations/SPECS.md#write-through-mcp) (Write Through MCP)

**Measuring solution ids**:
- [measurement-harness](../self/measuring_methods/SPECS.md#measurement-harness)
- [scripted-check](../self/measuring_methods/SPECS.md#scripted-check)

**Parameters**: {"measurement-harness": "Offline cases with a fake MCP client, run in full, then one sampled real run: exact tool and args once, aliased and bare names, write allowlist refusals with zero server calls, server error and dead connection, discovery. A case passes when the call is made exactly once with exact arguments, or refused with zero server calls. All must pass. The implementations are never ranked, and a deliberately broken baseline must fail the same cases.", "scripted-check": "The promises are the allowlist and exactly-once rules above, checked at the client seam with a fake client. Breaking one would run a write twice or let a tool outside the allowlist reach a server."}

**Command**: esoi run write_through_mcp --impl allowlist_writer

**Parent metric ids**:
- [metric-claim-reach](../SPECS.md#metric-claim-reach)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Name**: text` to fill one): Name, Purpose, Limitations, Expiration, Ideal ids.

### metric-hand-off-a-goal

<!-- esoi-base: record=8b6f9f6f cascading_conditionals=59985653 cascading_conditionals_when=6c2ed75a solution_ids=0016268c measuring_solution_ids=170cfcf4 parameters=eb13c3b6 ideal_ids=b9e46a1b command=36d3ff2f parent_metric_ids=ef4b8824 -->

**Record**: Per implementation on the same cases, with cost per use and time per use; one row per run pinned to the commit and the cases hash. NOT BUILT: unmeasured until its arm exists. Cannot see: Not built: no case set or arm exists yet. Reassignment is a late and noisy signal, a person may keep a wrong verdict, and a goal that is never reassigned looks right. NOT BUILT: unmeasured until its arm exists.

**Cascading conditionals**:
- idea [kind=idea | scale=default | tier=1]
  - **When**: a new alternative is described: rate its description on the five questions of the scale before it is built
- offline [sample=full | real=no | gate=competitive | tier=2]
  - **When**: the creator_keeps_it no-model floor arm of hand_off_a_goal runs the whole case set with no model call, validating the cases and scorer before any model is paid for
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When**: a single real case runs end to end and is hand-read
- live [real=yes | max-age-days=90 | tier=4]
  - **When**: a person approved the spend under the metric run policy

**Solution ids**:
- [hand-off-a-goal](../consciousness/SPECS.md#hand-off-a-goal) (Hand Off A Goal)

**Measuring solution ids**:
- [measurement-harness](../self/measuring_methods/SPECS.md#measurement-harness)
- [outcome-observation](../self/measuring_methods/SPECS.md#outcome-observation)
- [resource-metering](../self/measuring_methods/SPECS.md#resource-metering)

**Parameters**: {"measurement-harness": "The goals the judge handled, run offline (competitive gate), then a sampled real run, then a live stage. Better means: maximise the share of the judge's verdicts that a person did not reassign or reverse (value). Recorded per implementation on the same cases, with cost per use and time per use.", "outcome-observation": "The later action that counts is a person reassigning or reversing the judge's verdict on a goal. It is counted from the host's reassignment records, never from the model's words; a lane that keeps no such record cannot read it.", "resource-metering": "Cost per goal must stay below the cost of the reassignment it avoids, and the verdict time inside goal creation must be one the person does not notice. Cost per use and time per use are recorded with each row."}

**Ideal ids**:
- [ideal-right-rep](../consciousness/SPECS.md#ideal-right-rep) (Right Representative)

**Command**: esoi run hand_off_a_goal --impl model_judge

**Parent metric ids**:
- [metric-act-as-the-body](#metric-act-as-the-body)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Name**: text` to fill one): Name, Purpose, Limitations, Expiration.

### metric-goal-met-by-evidence-and-coverage

<!-- esoi-base: record=23417da4 cascading_conditionals=4a64665a cascading_conditionals_when=447c04fc solution_ids=2129ff3a measuring_solution_ids=ef3edf3e parameters=d63b06a5 command=08681d0f parent_metric_ids=5686cf23 -->

**Record**: The pass rate, passed cases out of cases run, of each implementation on the same cases (verdict parsing, met versus limit, escalation and resume markers, the goal prompt, and the goal loop with a scripted runner and verifier); each run is one row of the results file pinned to the commit and the cases hash.

**Cascading conditionals**:
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When**: the goal_contract offline arm of deep_run runs the whole case set with no model call

**Solution ids**:
- [delegated-agent-sessions](../world/tools/SPECS.md#delegated-agent-sessions) (Delegated Agent Sessions)

**Measuring solution ids**:
- [measurement-harness](../self/measuring_methods/SPECS.md#measurement-harness)
- [scripted-check](../self/measuring_methods/SPECS.md#scripted-check)

**Parameters**: {"measurement-harness": "Offline cases, run in full, the same for each implementation: verdict parsing, met versus limit, escalation and resume markers, the goal prompt, and the goal loop with a scripted runner and verifier. A case passes when the loop's report matches the done-standard. All must pass.", "scripted-check": "The promises are that a goal is reported met only when the verifier finds its done-standard met, that the loop keeps going while it is unmet, and that it reports the limit when it stops short. They are checked with a scripted runner and verifier. Breaking one would tell a person a goal is done when it is not."}

**Command**: esoi run deep_run --impl goal_contract

**Parent metric ids**:
- [metric-run-deep-work](#metric-run-deep-work)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Name**: text` to fill one): Name, Purpose, Limitations, Expiration, Ideal ids.

### metric-harness-context-subagents-recursion-ranked

<!-- esoi-base: record=a0a0427e cascading_conditionals=2b4e5f28 cascading_conditionals_when=6ed2dba4 solution_ids=2129ff3a measuring_solution_ids=554efb0d parameters=f381dc68 command=bd6c282d parent_metric_ids=5686cf23 -->

**Record**: evaluation/components/deep_runner/launch_experiment

**Cascading conditionals**:
- idea [kind=idea | scale=default | tier=1]
  - **When**: a new alternative is described: rate its description on the five questions of the scale before it is built
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When**: the subprocess_runner offline arm of deep_runner runs the whole case set with no model call
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When**: a single real case runs end to end and is hand-read: esoi run deep_runner --impl real_process --only DPR-001 --max-calls 0

**Solution ids**:
- [delegated-agent-sessions](../world/tools/SPECS.md#delegated-agent-sessions) (Delegated Agent Sessions)

**Measuring solution ids**:
- [measurement-harness](../self/measuring_methods/SPECS.md#measurement-harness)

**Parameters**: {"measurement-harness": "Launch settings of the deep worker (harness settings and context, subagents, recursion) are compared on the same goals, offline in full then a sampled real run, and ranked by tokens per goal actually met instead of by habit. The aim is the cheapest settings that still meet goals. The recorded launch experiment is kept with the deep runner component."}

**Command**: esoi run deep_runner --impl subprocess_runner

**Parent metric ids**:
- [metric-run-deep-work](#metric-run-deep-work)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Name**: text` to fill one): Name, Purpose, Limitations, Expiration, Ideal ids.

### metric-act-as-the-body

<!-- esoi-base: record=258bc984 cascading_conditionals=4a64665a cascading_conditionals_when=1ccdf0d1 solution_ids=af8e4b6a measuring_solution_ids=fdabbdf9 parameters=db2bcde6 ideal_ids=7a8dcd91 command=be75938b parent_metric_ids=535fc9fb -->

**Record**: Per implementation on the same scripted sessions: the share of state claims matching the store at reply time, contradictions per session, repeated or re-proposed changes, and reads per turn; and the share of app-usage questions answered correctly and in-app capability claims that are true; one row per run pinned to the commit and the cases hash. Cannot see: Not built: no case set, arm or command exists yet. It needs a disposable host account and the host's real operations, so it cannot run wholly offline; it sees only changes the script makes, not concurrent ones; a claim extractor decides what counts as a state claim.

**Cascading conditionals**:
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When**: the card_and_reads offline arm of act_as_the_body runs the whole case set with no model call

**Solution ids**:
- [quest-account-truth](#quest-account-truth) (Quest Account Truth)

**Measuring solution ids**:
- [measurement-harness](../self/measuring_methods/SPECS.md#measurement-harness)
- [built-world](../self/measuring_methods/SPECS.md#built-world)

**Parameters**: {"measurement-harness": "Scripted sessions, the same for every implementation, run offline in full. Cases include questions about how to use the app, answered from the product documentation, and claims about what the AI can do in the app. A state claim passes when it matches the store at reply time. Better means: maximise state claims that match the store at reply time; allow no contradiction and no repeated or re-proposed change; minimise reads per turn. Recorded per implementation: the share of state claims matching the store at reply time, contradictions per session, repeated or re-proposed changes, and reads per turn; and the share of app-usage questions answered correctly and in-app capability claims that are true.", "built-world": "Each scripted session acts on a disposable host account built for the case, with the host's real operations. Required: what the AI says about the person's account is true when said and consistent across the session. Must not change: no repeated or re-proposed change, no contradiction between replies."}

**Ideal ids**:
- [ideal-consistent-account-state](#ideal-consistent-account-state) (Consistent Account State)

**Command**: esoi run act_as_the_body --impl card_and_reads

**Parent metric ids**:
- [metric-qar-overall](../self/SPECS.md#metric-qar-overall)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Name**: text` to fill one): Name, Purpose, Limitations, Expiration.
