# Specifications of body

**Quest Body**
*Generated from the CSV files in this folder by `esoi check --write-docs` (or `esoi specs pages`). You may edit the fields below, here on GitHub or in an editor: write each field as `**Name**: text`, a list as bullets, a new specification as a `### new` heading with its fields under the kind it belongs to. A field written by a person carries `[human]` inside its bold name (generated; leave it as it is). Then run `esoi specs apply`, which writes your changes into the CSV files; `esoi check` reports a page with changes not yet applied. Lines that start with `>` are generated and are not read back.*

**Go to**: [Overview of this folder](README.md) · Parent intent: [Quest AI Runner](../../esoi/SPECS.md#quest-ai-runner)

**Sub-intents**:
- [internal_context](internal_context/SPECS.md#internal_context) (Quest Context)

## Intent

### body

<!-- esoi-base: name=beb4b2c5 vision_statement=aa8a68c1 opportunities=4f99721e solution_coherence=c4b1a03a implements=1921b6cc artifacts=1a824bfd disadvantages=30fed928 advantages=f6846bda description=689f31f6 -->

**Name:** Quest Body

**Vision statement:** Quest is the AI's body.

**Opportunities:** A person's Quest data and the tools around it change for reasons of their own, so the one declared place where that data lives lets every other part stay unaware of how Quest stores it.

**Solution coherence:** Quest Body is the form of the assistant and the Quest data that belongs to the person. Quest Body checks every claim about an account through Quest Account Truth, and takes requests in from where people work through Intake Sources. Quest Account Truth reads the account as it stands when the AI speaks, through Quest Context, which keeps each person's own notes, goals and decisions apart from everyone else's.

**Implements:** [quest-body](../SPECS.md#quest-body) (Declare what Quest holds and can do)

**Artifacts:**
- [quest_ai_runner/body/area_body.py](area_body.py)

**Disadvantages:** Reads one account; a deployment that serves several teams passes its own client.

**Advantages:** One client for every consumer of the runner; nothing to pass when the environment is set.

**Description:** Builds the Quest client from QUEST_BASE_URL (or QUEST_API_URL), QUEST_API_KEY and, when set, QUEST_TEAM_ID, so the runner works in the account those name. Every write through it reports its outcome as a typed WriteResult (applied, held or noop) or a raised QuestWriteError; the specification and intent writes return the WriteResult for a refusal too (status refused, failed or unknown, falsy, with the server's code and locked fields in its data), so a refused write is never a plain dict that reads as success. It carries the quest creation flow's routes: the strategy map (read, answer, picks, reviewed, the person's own strategies), a habit's update, resume and disable, and a habit created with no strategy (tests/test_quest_client_spec_habit_and_map_writes.py).

> Not filled in (add a line such as `**Solution diagram:** text` to fill one): Solution diagram.

## Problems

### prob-account-state-contradicts

<!-- esoi-base: name=6073dece description=fb953f63 who_has_it=0f0ca3b1 significance=8107c171 impediment=6da01a23 workarounds=606d7122 solution_ids=a0971bd7 ideal_ids=7a8dcd91 parent_problem_ids=4421a273 -->

**Name:** Contradictory Account State

**Description:** What the AI says about the person's own account (which quests exist, what changed, whether a change ran) is re-derived each turn from whatever slice it read, and a change it made is not read back, so within one session it can report the same state two ways, repeat a change it already made, or propose again what it said was done.

**Who has it:** People who ask the AI to change their quests and then ask what state they are in.

**Significance:** In production one account's quests were described as a single completed goal and then as four initialised quests within ten minutes, and the person asked what state the account was in four separate times. An assistant that cannot report its own state is hard to trust with changing it.

**Impediment:** The host's data changes from many places (the app, other people, background work), a card or cache of it lags, a read on every turn costs time, and a library that serves any host cannot assume one data model.

**Workarounds:** A managed card per quest rebuilt on sync, through which a turn is grounded in its quest; live reads through the host's retrieval adapter; the quest change executor and its final-state metric; the answer check that flags claims of unexecuted work.

**Solution ids:**
- [quest-account-truth](#quest-account-truth) (State an account as it is now)
- [cache-cards](internal_context/SPECS.md#cache-cards) (Cache cards)
- [quest-body](../SPECS.md#quest-body) (Declare what Quest holds and can do)

**Ideal ids:**
- [ideal-consistent-account-state](#ideal-consistent-account-state) (Consistent Account State)

**Parent problem ids:**
- [QP2](#qp2) (Help That Does Not Know The Person)

> Not filled in (add a line such as `**Constraints:** text` to fill one): Constraints.

### QP2

<!-- esoi-base: name=7a1a97ae description=d3b2e959 who_has_it=ae252cd4 significance=19adaf4b impediment=4fcaa54a workarounds=1a3b6781 solution_ids=fb79f235 ideal_ids=4b361c2b -->

**Name:** Help That Does Not Know The Person

**Description:** A general assistant answers from general knowledge. It does not know the person's quests, notes, decisions, past conversations, team or preferences, so its help is plausible but not theirs, and it can state things about their account that are not true.

**Who has it:** Anyone asking AI about their own goals and work: Quest users in chat and teams with shared quests.

**Significance:** Generic help has to be checked and corrected, which costs the time it was meant to save, and confident statements that do not rest on the person's own material erode trust.

**Impediment:** The relevant material is spread across many sources, far larger than any prompt, changes constantly, differs per person and team, and has to stay inside the scope it belongs to.

**Workarounds:** Pasting context into a chat; custom assistants with uploaded files; retrieval products over a single document store; memory features in chat assistants.

**Solution ids:**
- [quest-context](#quest-context) (Give each request the person's own Quest context)
- [describe-an-attachment](../consciousness/request_intake/SPECS.md#describe-an-attachment) (Describe an attachment)
- [index-by-meaning](../intelligence/subconscious/context_retriever/SPECS.md#index-by-meaning) (Index by meaning)
- [choose-the-context](../intelligence/subconscious/SPECS.md#choose-the-context) (Choose the context)
- [quest-body](../SPECS.md#quest-body) (Declare what Quest holds and can do)

**Ideal ids:**
- [QI2](#qi2) (Personally Grounded Help)

> Not filled in (add a line such as `**Constraints:** text` to fill one): Constraints, Parent problem ids.

### prob-habit-weekdays-ignored

<!-- esoi-base: name=8493a340 description=c69e3065 who_has_it=b8d2332e significance=37d6dfd0 impediment=8ec9d91a workarounds=98ec6279 solution_ids=f8318473 ideal_ids=90a58d4e -->

**Name:** Habit Weekdays Ignored By The Frequency Word

**Description:** An AI that sent frequency daily with weekdays set a schedule Quest ignored: the habit showed every day, so what the AI set was not what the person saw.

**Who has it:** People whose habits the AI creates or changes.

**Significance:** A habit on the wrong days is one the person stops trusting, and so does the AI that wrote it.

**Impediment:** Quest accepted the combination and the frequency word and the weekday list both carry meaning.

**Workarounds:** Quest now reads weekdays as limiting the habit and stores daily plus weekdays as weekly; the tool and client texts state the rule so the AI says the days it means.

**Solution ids:**
- [quest-change-executor](../world/tools/SPECS.md#quest-change-executor) (Change a quest as asked, once)

**Ideal ids:**
- [ideal-what-you-set-is-what-you-see](#ideal-what-you-set-is-what-you-see) (What You Set Is What You See)

> Not filled in (add a line such as `**Constraints:** text` to fill one): Constraints, Parent problem ids.

## Ideals

### ideal-consistent-account-state

<!-- esoi-base: name=676b4ea5 principle=84f59357 state_description=454d6516 hints_of_measurement=89693bd6 problem_ids=2ef331ed solution_ids=a0971bd7 parent_ideal_ids=4b361c2b -->

**Name:** Consistent Account State

**Principle:** What the AI says about the person's own account is true of the account when it says it, every time in a session.

**State description:** Asking twice what state the account is in gets the same answer unless something changed, and then the answer says what changed; a change it made is reported once.

**Hints of measurement:** State claims match the store at reply time across scripted sessions; no two answers in a session contradict; no change is repeated or re-proposed after it ran.

**Problem ids:**
- [prob-account-state-contradicts](#prob-account-state-contradicts) (Contradictory Account State)

**Solution ids:**
- [quest-account-truth](#quest-account-truth) (State an account as it is now)
- [cache-cards](internal_context/SPECS.md#cache-cards) (Cache cards)
- [quest-body](../SPECS.md#quest-body) (Declare what Quest holds and can do)

**Parent ideal ids:**
- [QI2](#qi2) (Personally Grounded Help)

### QI2

<!-- esoi-base: name=e942faf1 principle=92055ef9 state_description=50522675 hints_of_measurement=a4ececfd problem_ids=4421a273 solution_ids=8438700c -->

**Name:** Personally Grounded Help

**Principle:** Every answer and action rests on the person's own goals, material and preferences, and never on another person's.

**State description:** Asking Quest AI feels like asking a colleague who has read everything relevant to you, says only what your material supports, and never mentions anyone else's.

**Hints of measurement:** Replies state the facts the account holds, state nothing it does not, and nothing crosses scope.

**Problem ids:**
- [QP2](#qp2) (Help That Does Not Know The Person)

**Solution ids:**
- [quest-context](#quest-context) (Give each request the person's own Quest context)
- [describe-an-attachment](../consciousness/request_intake/SPECS.md#describe-an-attachment) (Describe an attachment)
- [choose-the-context](../intelligence/subconscious/SPECS.md#choose-the-context) (Choose the context)
- [index-by-meaning](../intelligence/subconscious/context_retriever/SPECS.md#index-by-meaning) (Index by meaning)
- [quest-body](../SPECS.md#quest-body) (Declare what Quest holds and can do)

> Not filled in (add a line such as `**Parent ideal ids:** text` to fill one): Parent ideal ids.

### ideal-what-you-set-is-what-you-see

<!-- esoi-base: name=5dcbf837 principle=99bfca9b state_description=f5df73e0 hints_of_measurement=b02d837a problem_ids=eefd9a4e -->

**Name:** What You Set Is What You See

**Principle:** Whatever the AI sets on a habit shows up as set for the person.

**State description:** When the AI names weekdays for a habit, the habit is on exactly those weekdays whatever frequency word it also sent, and the tool and client texts say so in one sentence.

**Hints of measurement:** The habit tool and client texts (create_quest_habit, create_habit, update_habit) state that weekdays in days limit the habit; the Quest backend test tests/api/endpoints/planning/test_habit_weekdays_narrow.py proves the stored shape.

**Problem ids:**
- [prob-habit-weekdays-ignored](#prob-habit-weekdays-ignored) (Habit Weekdays Ignored By The Frequency Word)

> Not filled in (add a line such as `**Solution ids:** text` to fill one): Solution ids, Parent ideal ids.

## Solutions

> **Solutions of this intent at a glance** (generated)
>
> - [quest-context](#quest-context): Gather evidence from the Quest account through its sources, keep those sources current with the account's activity, and resolve references to the person's quests. Chosen now: [Parallel Multi-Source Composite](#quest-contextcomposite) (it is the one selected and the metric determines it best, 19 of 21 cases).
> - [quest-account-truth](#quest-account-truth): Read the account back at reply time, compare the reply's claims with it, and correct the claims that do not match. Chosen now: [Managed Quest Card Plus Optional Live Reads (Today)](#quest-account-truthcard_and_reads) (it is the one selected and the metric determines it best, 8 of 9 cases).
> - [declare-and-read-request-sources](#declare-and-read-request-sources) Chosen now: [MCP Gateway Bridge Transport](#declare-and-read-request-sourcesopenclaw) (it is the one selected). [Fake-Gateway Conformance Arm](../../evaluation/components/talk_over_a_channel/impls/SPECS.md#declare-and-read-request-sourcesopenclaw_bridge) is a challenger at offline.
> - [answer-requests-with-practiced-operations](#answer-requests-with-practiced-operations) Chosen now: [Quest Entries Found by Meaning, Confirmed and Carried Out Directly](muscle_memory/SPECS.md#answer-requests-with-practiced-operationsquest_wording_then_confirmed) (it is the one selected and it leads the metric, 73 of 73 cases).
> - [match-requests-to-labeled-examples](#match-requests-to-labeled-examples) No implementation is selected yet.

### quest-context

<!-- esoi-base: name=64e250b9 approach=b390a597 purpose=b92bdc0a description=ef44e394 out_of_scope=7a097680 measures_of_success=5181afd1 milestones=c422066d knowledge=0862d3d3 parameters=da00f652 inputs=8511d889 outputs=78fc9eb3 effects=623c4f8f usage_notes=42355b89 application_question=90cd2ec7 problem_ids=fb5ed01e ideal_ids=3af19def metric_ids=c0ab9294 implementations=9820eaba interface_name=362c1e92 selected=ad1e2606 authoritative_metric_id=a752b9e6 specializes=da9da8ad milestones_sentence=289d98c8 -->

> Chosen now: [Parallel Multi-Source Composite](#quest-contextcomposite) (it is the one selected and the metric determines it best, 19 of 21 cases).

**Name:** Give each request the person's own Quest context

**Approach:** Gather evidence from the Quest account through its sources, keep those sources current with the account's activity, and resolve references to the person's quests.

**Purpose:** Give every request the person's own Quest material and nobody else's.

**Description:** What the AI knows about each person's own Quest, kept apart from everyone else's: notes, goals, decisions, task history and the Quest documentation.

**Out of scope:** Storing cards (Card Store) and choosing which cards a request needs (Context Retriever); other products' data.

**Measures of success:** One balanced number over Quest cases: notes, goals, decisions, task history, documentation questions, cross-scope probes and catch-up after updates.

**Milestones:**
- cross-scope-probes [metric=metric-gather-evidence@tier-3]
  - **Sentence:** Cross-scope probes, Quest documentation questions and catch-up after updates pass on cases from Quest.

**Knowledge:** Owner feedback, said once (2026-05-15, strengthens the selected-quest rule): when a quest is selected, its context fields are in every prompt, so the AI knows the quest without running code;Owner feedback, said once (2026-09-29): a quest's AI, or an autopilot, does not see another area's material such as a whole daily reflection, so what it knows stays within its own area;Owner feedback, said once (2026-10-05): before acting on any entity the AI has the latest context on that entity, including a follow-up message in the same conversation;Owner feedback, said once (2026-10-09): insights carry the quest they were made for as a field at creation, and context assembly queries the latest insights of the relevant quest;Owner feedback, said once (2026-10-21): a person may ask about any of their collections directly, with no quest associated with the collection;Owner feedback, said once (2026-12-18): quest creation takes current state and preferences from the person's wider life design and assumptions as well as from what they say about the one quest

**Parameters:** readable_sources (the Quest sources a request may read), scope_key (the scope key that limits them to one person)

**Inputs:** request (a request), person_and_quest (the person and the quest it concerns)

**Outputs:** evidence (evidence from the person's own sources, with where each item came from)

**Effects:** reads_only (reads of the Quest account and of connected sources; no writes)

**Usage notes:** Reached through the evidence retriever the host registers.

**Application question:** What parts of your Quest (quests, goals, notes, decisions) may your assistant read for you?

**Problem ids:**
- [QP2](#qp2) (Help That Does Not Know The Person)
- [prob-app-help-unreliable](../intelligence/subconscious/context_retriever/SPECS.md#prob-app-help-unreliable) (Unreliable Help With The App)
- [prob-private-data-crosses-scope](internal_context/SPECS.md#prob-private-data-crosses-scope) (Private Data Crossing Scope)

**Ideal ids:**
- [QI2](#qi2) (Personally Grounded Help)
- [ideal-self-explaining-app](../intelligence/subconscious/context_retriever/SPECS.md#ideal-self-explaining-app) (Self-Explaining App)
- [ideal-contained-scope](internal_context/SPECS.md#ideal-contained-scope) (Contained Scope)

**Metric ids:**
- [metric-gather-evidence](../SPECS.md#metric-for-give-each-request-the-persons-own-quest-context-gather-evidence)
- [metric-resolve-references](../intelligence/subconscious/context_retriever/SPECS.md#metric-for-give-each-request-the-persons-own-quest-context-resolve-references)

**Implementations:**
- [cached_db](#quest-contextcached_db) (Cached Live-Database Reader)
- [internal_context](internal_context/SPECS.md#internal_context) (Quest Context)
- [note](configuration/SPECS.md#quest-contextnote) (Registry of Built-in and Host Resolvers)
- [card_resolvers](#quest-contextcard_resolvers) (Production Registry Under Scripted Host Resolvers)
- [composite](#quest-contextcomposite) (Parallel Multi-Source Composite)
- [mcp](#quest-contextmcp) (MCP Server Reader)
- [notion](#quest-contextnotion) (Notion Database Reader)
- [google_drive](#quest-contextgoogle_drive) (Drive Document Reader)
- [google_chat](#quest-contextgoogle_chat) (Chat Conversation Reader)
- [files](#quest-contextfiles) (Local File Tree Reader)
- [remote_files_adapter](#quest-contextremote_files_adapter) (Remote File Server Reader)
- [quest_client_empty_id](#quest-contextquest_client_empty_id) (QuestClient Refuses a Path with an Empty Id Before Sending)

**Interface name:** RetrievalAdapter;ReferenceSource;ReferenceResolver

**Selected:** [composite](#quest-contextcomposite) (Parallel Multi-Source Composite)

**Authoritative metric id:** [metric-gather-evidence](../SPECS.md#metric-for-give-each-request-the-persons-own-quest-context-gather-evidence)

**Specializes:** @hub/give-the-ai-a-systems-internal-context

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Tags:** text` to fill one): Tags, Adopts.

### quest-account-truth

<!-- esoi-base: name=5018abfa approach=49aa18a4 purpose=dba3bc66 description=af4247d2 out_of_scope=2ea06dc3 measures_of_success=dd238dbf milestones=026b1fff tags=bbddca7b parameters=06f8afc5 inputs=f3e41859 outputs=eefedd35 effects=22342d06 usage_notes=e54c9c17 application_question=b924d739 problem_ids=2ef331ed ideal_ids=7a8dcd91 metric_ids=ef4b8824 implementations=f683f359 interface_name=a8b21b06 selected=5328d0d8 specializes=91c86fad milestones_sentence=c3a76053 -->

> Chosen now: [Managed Quest Card Plus Optional Live Reads (Today)](#quest-account-truthcard_and_reads) (it is the one selected and the metric determines it best, 8 of 9 cases).

**Name:** State an account as it is now

**Approach:** Read the account back at reply time, compare the reply's claims with it, and correct the claims that do not match.

**Purpose:** Make what the AI says about an account the account as it is now.

**Description:** What the AI says about an account is the account as it is now.

**Out of scope:** How a reply is shown (Quest Work Shown); general reply quality, which the hub's Response Quality owns.

**Measures of success:** Account state claims match the account at reply time across scripted sessions, and no two answers in a session contradict.

**Milestones:**
- claims-about-account [metric=metric-act-as-the-body@tier-2]
  - **Sentence:** Claims about account state are compared with the account at reply time on scripted sessions.

**Tags:** [{"tag": "private-data", "risk_ids": []}, {"tag": "irreversible", "risk_ids": []}]

**Parameters:** account_state_reads (which reads count as the account's state)

**Inputs:** account_and_reply (the account a reply speaks about and the reply to check, both supplied by the assistant)

**Outputs:** checked_reply (the reply with its account claims checked)

**Effects:** account_reads (reads of the Quest account)

**Usage notes:** Runs on each reply that states account state.

**Application question:** What do you want to know about your account as it is right now?

**Problem ids:**
- [prob-account-state-contradicts](#prob-account-state-contradicts) (Contradictory Account State)

**Ideal ids:**
- [ideal-consistent-account-state](#ideal-consistent-account-state) (Consistent Account State)

**Metric ids:**
- [metric-act-as-the-body](#metric-for-state-an-account-as-it-is-now)

**Implementations:**
- [read_after_write](#quest-account-truthread_after_write) (Read Back What a Change Touched (Proposed))
- [live_read_only](#quest-account-truthlive_read_only) (A Live Read Behind Every State Claim (Proposed))
- [card_and_reads](#quest-account-truthcard_and_reads) (Managed Quest Card Plus Optional Live Reads (Today))

**Interface name:** BodyActing

**Selected:** [card_and_reads](#quest-account-truthcard_and_reads) (Managed Quest Card Plus Optional Live Reads (Today))

**Specializes:** @hub/judge-response-quality

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Knowledge:** text` to fill one): Knowledge, Authoritative metric id, Adopts.

### declare-and-read-request-sources

<!-- esoi-base: name=9204acfc tags=45d5f3ca metric_ids=131cf77a implementations=487260cf interface_name=92b922a7 selected=96a4bc26 adopts=4e9754f5 -->

> Chosen now: [MCP Gateway Bridge Transport](#declare-and-read-request-sourcesopenclaw) (it is the one selected). [Fake-Gateway Conformance Arm](../../evaluation/components/talk_over_a_channel/impls/SPECS.md#declare-and-read-request-sourcesopenclaw_bridge) is a challenger at offline.

**Name:** Declare and read request sources

**Approach:**

**Purpose:**

**Description:**

**Measures of success:**

**Milestones:**

**Tags:** [{"tag": "messages-to-people", "risk_ids": []}]

**Metric ids:**
- [metric-talk-over-a-channel](../../esoi/SPECS.md#metric-for-declare-and-read-request-sources)

**Implementations:**
- [openclaw_bridge](../../evaluation/components/talk_over_a_channel/impls/SPECS.md#declare-and-read-request-sourcesopenclaw_bridge) (Fake-Gateway Conformance Arm)
- [openclaw](#declare-and-read-request-sourcesopenclaw) (MCP Gateway Bridge Transport)
- [quest_events](#declare-and-read-request-sourcesquest_events) (Quest Events)
- [quest_activity](#declare-and-read-request-sourcesquest_activity) (Quest Activity)

**Interface name:** ChannelTransport

**Selected:** [openclaw](#declare-and-read-request-sourcesopenclaw) (MCP Gateway Bridge Transport)

**Adopts:** @hub/declare-and-read-request-sources

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Out of scope:** text` to fill one): Out of scope, Knowledge, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Problem ids, Ideal ids, Authoritative metric id, Specializes.

### answer-requests-with-practiced-operations

<!-- esoi-base: name=0cd845e7 milestones=62b6745c knowledge=71e8ab5b metric_ids=110f7fa7 implementations=4c6c95df interface_name=1767e417 selected=41e1ce06 authoritative_metric_id=110f7fa7 adopts=dfa20edc milestones_sentence=bd308e4c -->

> Chosen now: [Quest Entries Found by Meaning, Confirmed and Carried Out Directly](muscle_memory/SPECS.md#answer-requests-with-practiced-operationsquest_wording_then_confirmed) (it is the one selected and it leads the metric, 73 of 73 cases).

**Name:** Answer requests with practiced operations

**Approach:**

**Purpose:**

**Description:**

**Measures of success:**

**Milestones:**
- quest-wordings-recalled [metric=metric-practiced-quest-operations@tier-2 | met=2026-12-14]
  - **Sentence:** With no model call, a Quest request worded as its operation is declared recalls that operation, and an unsupported request recalls nothing.
- real-wordings-confirmed [metric=metric-practiced-quest-operations@tier-4 | met=2026-12-14]
  - **Sentence:** On Quest's labelled wordings, with Quest's real embedder and a real fast model, requests worded unlike any declaration reach their operation and unsupported requests reach none.
- everyday-requests-in-seconds [metric=metric-practiced-quest-operations@tier-3]
  - **Sentence:** Live on a dev account, adding a goal, listing current goals, reading a day and moving a goal each finish within seconds and a handful of model calls, with no wrong action, and a request that asks for more still goes to the planner.

**Knowledge:** A request that asks for more than an entry covers is not that entry's: the hub's carry_out already asks whether the request goes beyond the operation, but the confirming model judges the whole request only as well as the entry says what it covers, so each narrow read entry (list_quest_goals, list_quest_notes, list_quest_outcomes) states in its when text what it is only for and what asks for more; an entry that said nothing about its limit was taken for how the quest stands (list_quest_outcomes) or everything on the quest (list_quest_goals), and the reply then said no notes or no outcomes about records no step had read (measured 2026-12-15, E2E-PROD-07 and E2E-PROD-13). Labelled evidence is the wider cases of practiced_quest_operations/cases.json (wording wider): requests that sound like one entry yet ask for it plus something else, which must reach no direct operation, and none of them did;An absence is stated only from a read of that thing: the hub's say prompt forbids none, empty or not recorded unless a step read that very thing and showed it so;When the direct path declines, what it already read (the person's quests, the goals that may be the thing named) rides on the outcome as reads and is gathered for the planner before its first plan, so nothing is read twice;A named thing (the wax supplier) resolves against the goals of every reachable quest (done goals too, each line carrying its quest) before the person is asked which quest;The end-to-end world's list_quest_goals must return the goal rows production returns, or the portfolio snapshot sees no goals and an advice request across quests falls to one quest;The quest-placement judge answers none for a message that names no quest and no subject of one, so a what-should-I-focus-on question is answered from every quest, not the first the model likes

**Metric ids:**
- [metric-practiced-quest-operations](muscle_memory/SPECS.md#metric-for-answer-requests-with-practiced-operations)

**Implementations:**
- [quest_standard_tools](muscle_memory/SPECS.md#answer-requests-with-practiced-operationsquest_standard_tools) (Quest's Standard Tools as Practiced Operations)
- [quest_labeled_examples](muscle_memory/SPECS.md#answer-requests-with-practiced-operationsquest_labeled_examples) (Quest's Labeled Examples in Its Hosted Vector Store)
- [quest_wording_then_confirmed](muscle_memory/SPECS.md#answer-requests-with-practiced-operationsquest_wording_then_confirmed) (Quest Entries Found by Meaning, Confirmed and Carried Out Directly)

**Interface name:** Practicing

**Selected:** [quest_wording_then_confirmed](muscle_memory/SPECS.md#answer-requests-with-practiced-operationsquest_wording_then_confirmed) (Quest Entries Found by Meaning, Confirmed and Carried Out Directly)

**Authoritative metric id:** [metric-practiced-quest-operations](muscle_memory/SPECS.md#metric-for-answer-requests-with-practiced-operations)

**Adopts:** @hub/answer-requests-with-practiced-operations

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Out of scope:** text` to fill one): Out of scope, Tags, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Problem ids, Ideal ids, Specializes.

### match-requests-to-labeled-examples

<!-- esoi-base: name=49d315bc knowledge=54141efe adopts=e5bddd2c -->

> No implementation is selected yet.

**Name:** Match requests to labeled examples

**Approach:**

**Purpose:**

**Description:**

**Measures of success:**

**Milestones:**

**Knowledge:** Quest ranks an entry by its one nearest example, not the hub's selected vote of three: on Quest's 62 entries the right entry was among the first five candidates for 230 of 269 requests against 221 (Voyage embeddings, Quest's vector store, 2026-12-14). Examples come from each standard function's own description and from neutral rewordings of logged production requests, which stay private.

**Adopts:** @hub/match-requests-to-labeled-examples

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Out of scope:** text` to fill one): Out of scope, Tags, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Problem ids, Ideal ids, Metric ids, Implementations, Interface name, Selected, Authoritative metric id, Specializes.

## Implementations

### quest-account-truth:read_after_write

<!-- esoi-base: name=5b074a2c description=b1cafd2e advantages=0039fe6c disadvantages=7748fa51 solution_id=af8e4b6a uses_solution_ids=a281b6f0 -->

**Name:** Read Back What a Change Touched (Proposed)

**Description:** Proposed. After every operation the objects it touched are re-read and placed in the working stream, replacing older views of them for the rest of the session.

**Advantages:** The AI's own changes never contradict what it says next; one small read per change.

**Disadvantages:** Changes made by others still lag until the next read; not built.

**Solution id:** [quest-account-truth](#quest-account-truth) (State an account as it is now)

**Uses solution ids:**
- [quest-change-executor](../world/tools/SPECS.md#quest-change-executor) (Change a quest as asked, once)
- [quest-context](#quest-context) (Give each request the person's own Quest context)
- [plan-and-respond-to-a-request](../intelligence/SPECS.md#plan-and-respond-to-a-request) (Plan and respond to a request)

> Not filled in (add a line such as `**Artifacts:** text` to fill one): Artifacts, Sub intent.

### quest-account-truth:live_read_only

<!-- esoi-base: name=6fea7230 description=e41a37b3 advantages=8339d093 disadvantages=09de316e solution_id=af8e4b6a uses_solution_ids=d6ae2c00 -->

**Name:** A Live Read Behind Every State Claim (Proposed)

**Description:** Proposed. Every claim about account state needs a live read in the same turn; no card is used for state.

**Advantages:** Always current, including others' changes.

**Disadvantages:** A read on every state question costs time on the reply path; not built.

**Solution id:** [quest-account-truth](#quest-account-truth) (State an account as it is now)

**Uses solution ids:**
- [quest-context](#quest-context) (Give each request the person's own Quest context)
- [quest-change-executor](../world/tools/SPECS.md#quest-change-executor) (Change a quest as asked, once)

> Not filled in (add a line such as `**Artifacts:** text` to fill one): Artifacts, Sub intent.

### quest-account-truth:card_and_reads

<!-- esoi-base: name=33548dc6 description=e8f7a04c advantages=5ecb7427 disadvantages=2711afec artifacts=1a824bfd solution_id=af8e4b6a uses_solution_ids=3ed9dd0b -->

**Name:** Managed Quest Card Plus Optional Live Reads (Today)

**Description:** A managed card per quest, rebuilt when the quest syncs, grounds each turn, and the planner issues live reads through the host's retrieval adapter when it wants more.

**Advantages:** Built; cheap; one card per quest that every surface shares.

**Disadvantages:** The card lags changes made since the last sync, including the AI's own; reads are optional; nothing is read back after a change, so two answers in a session can rest on different reads.

**Artifacts:**
- [quest_ai_runner/body/area_body.py](area_body.py)

**Solution id:** [quest-account-truth](#quest-account-truth) (State an account as it is now)

**Uses solution ids:**
- [store-and-find-cards](internal_context/SPECS.md#store-and-find-cards) (Store and find cards)
- [quest-context](#quest-context) (Give each request the person's own Quest context)
- [quest-change-executor](../world/tools/SPECS.md#quest-change-executor) (Change a quest as asked, once)
- [use-the-best-tool-of-each-category](../world/SPECS.md#use-the-best-tool-of-each-category) (Use the best tool of each category)
- [edit-files-as-asked](../world/tools/SPECS.md#edit-files-as-asked) (Edit files as asked)
- [quest-body](../SPECS.md#quest-body) (Declare what Quest holds and can do)
- [quest-requests](../consciousness/SPECS.md#quest-requests) (Take in Quest requests)
- [quest-representatives](../consciousness/SPECS.md#quest-representatives) (Put each request with its fitting representative)
- [delegate-work-to-agent-sessions](../world/tools/SPECS.md#delegate-work-to-agent-sessions) (Delegate work to agent sessions)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.

### quest-context:cached_db

<!-- esoi-base: name=e65f123b description=ebe0bb94 advantages=4edcbbf9 disadvantages=2e53ee46 artifacts=534d6c20 solution_id=6643fd32 -->

**Name:** Cached Live-Database Reader

**Description:** Serves structured queries over a consumer-supplied fetch function through a short-lived in-memory cache keyed on collection and canonical filter. It is thread-safe so the planner's parallel reads do not hammer the store, and nothing is synced to disk.

**Advantages:** Reads live data where it lives, with cheap repeated reads inside the window and no sync job to keep fresh.

**Disadvantages:** Data can be stale for the length of the cache window. It maps read and grep onto queries only where that makes sense, otherwise returning an unsupported observation.

**Artifacts:**
- [quest_ai_runner/body/internal_context/quest/cached_db_adapter.py](internal_context/quest/cached_db_adapter.py)

**Solution id:** [quest-context](#quest-context) (Give each request the person's own Quest context)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### quest-context:card_resolvers

<!-- esoi-base: name=6e7cb29f description=eee20b16 advantages=f01ae556 disadvantages=7bd4d700 artifacts=dfa1ff1c solution_id=6643fd32 -->

**Name:** Production Registry Under Scripted Host Resolvers

**Description:** Drives the real registry builder and the real card-content renderer with scripted host resolvers (objects, callables, raising, empty) and file text, checking unresolved lines for every type, budgets, item caps and abridged summaries.

**Advantages:** Free, deterministic coverage of the shipped path including failure containment.

**Disadvantages:** Host data layers are fakes, so real latency and error shapes are not tested.

**Artifacts:**
- [evaluation/components/resolve_references/impls/card_resolvers.py](../../evaluation/components/resolve_references/impls/card_resolvers.py)

**Solution id:** [quest-context](#quest-context) (Give each request the person's own Quest context)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### declare-and-read-request-sources:openclaw

<!-- esoi-base: name=1ae1d2e6 description=408a1d10 advantages=38f83cc1 disadvantages=cf7448fe artifacts=43185457 solution_id=5f2dab88 -->

**Name:** MCP Gateway Bridge Transport

**Description:** Wraps a generic MCP client to speak a small fixed set of gateway tools: long-poll for events to receive, send a message, and best-effort attachment fetch. It deliberately has no code path that responds to the gateway's own permission requests, clamps the poll timeout and tolerates key spelling drift.

**Advantages:** Reuses a maintained gateway so many chat networks become channels without new code, and its small tool surface limits risk. Selected because: RunnerConfig.channel_transport

**Disadvantages:** Depends on the gateway's availability and security posture and on guessed payload shapes. Only one channel family is covered.

**Artifacts:**
- [quest_ai_runner/world/tools/connected_system_operations/openclaw_channel.py](../world/tools/connected_system_operations/openclaw_channel.py)

**Solution id:** [declare-and-read-request-sources](#declare-and-read-request-sources) (Declare and read request sources)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### quest-context:composite

<!-- esoi-base: name=10276dd1 description=503ae513 advantages=e608575d disadvantages=9f2417e5 artifacts=af7980c1 solution_id=6643fd32 -->

**Name:** Parallel Multi-Source Composite

**Description:** Runs a list of member adapters in separate threads and merges the results: reads grouped by source and path, searches deduplicated, queries combined with source attribution, and discovery merged. For named reads it tries each member and keeps the first non-error answer.

**Advantages:** A single adapter slot reaches every source, and one slow or failing member does not stop the others. Source attribution lets the planner cite where evidence came from. Selected because: RunnerConfig.retrieval (config_source_builders)

**Disadvantages:** Unscoped searches are broadcast to every member, which costs more when a member is remote or paid. Merge rules are simple, so ranking across sources is not relevance-aware.

**Artifacts:**
- [quest_ai_runner/world/tools/connected_system_operations/composite_retrieval_adapter.py](../world/tools/connected_system_operations/composite_retrieval_adapter.py)

**Solution id:** [quest-context](#quest-context) (Give each request the person's own Quest context)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### quest-context:mcp

<!-- esoi-base: name=e1440c41 description=6ac911b0 advantages=ee90ae5e disadvantages=d6c0498d artifacts=ea8a428f solution_id=6643fd32 -->

**Name:** MCP Server Reader

**Description:** Maps the discovery and read surface onto one MCP server: resources list and read for sources and sections, tools list and describe for operations, and tool calls for queries gated by an explicit allowlist. Every name is prefixed with an alias so servers never collide.

**Advantages:** Reaches any MCP-speaking system without bespoke code, and the allowlist keeps a tool it was not granted from ever being called.

**Disadvantages:** Search is delegated to the server so its quality varies, and plain regex search is not supported. It is read-only by design, so mutations need the separate write adapter.

**Artifacts:**
- [quest_ai_runner/world/tools/connected_system_operations/mcp_retrieval_adapter.py](../world/tools/connected_system_operations/mcp_retrieval_adapter.py)

**Solution id:** [quest-context](#quest-context) (Give each request the person's own Quest context)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### quest-context:notion

<!-- esoi-base: name=6efb4e38 description=3307ea40 advantages=8f4ddf3f disadvantages=ee5b7514 artifacts=ca1e56fa solution_id=6643fd32 -->

**Name:** Notion Database Reader

**Description:** A read-only adapter over a configured set of Notion databases: list them, query rows with simple filters, read a page's properties and bounded block text, and search across rows. Auth is injected, only configured databases may be read, and only reads can be sent.

**Advantages:** Two locks make it incapable of writing, and it grounds answers in structured team records the other sources do not hold.

**Disadvantages:** Locates rows by title and properties rather than body text, so content inside a page is hard to find. It depends on a pinned API version and the integration's access.

**Artifacts:**
- [quest_ai_runner/world/tools/connected_system_operations/notion_adapter.py](../world/tools/connected_system_operations/notion_adapter.py)

**Solution id:** [quest-context](#quest-context) (Give each request the person's own Quest context)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### quest-context:google_drive

<!-- esoi-base: name=c1bd15fd description=b3f3cbc0 advantages=f5dc7f13 disadvantages=1aea6a74 artifacts=0febd4ec solution_id=6643fd32 -->

**Name:** Drive Document Reader

**Description:** Lists folders and reads file text from a workspace drive (documents, sheets, PDFs, plain text) through the standard retrieval surface, with injected auth and lazy PDF support. Unsupported types and permission errors return error observations.

**Advantages:** Brings shared documents into the planner's reach without copying them, and failures never break the loop.

**Disadvantages:** Drive offers no search here, so the policy is to list and read, which scales poorly on large folders. PDF text depends on an optional package.

**Artifacts:**
- [quest_ai_runner/world/tools/connected_system_operations/google_drive_adapter.py](../world/tools/connected_system_operations/google_drive_adapter.py)

**Solution id:** [quest-context](#quest-context) (Give each request the person's own Quest context)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### quest-context:google_chat

<!-- esoi-base: name=cca0e7ba description=c8d53387 advantages=7392c8dc disadvantages=a158ce3e artifacts=6f1f4dfb solution_id=6643fd32 -->

**Name:** Chat Conversation Reader

**Description:** Lists spaces, pulls recent messages and groups them into conversations by thread or space, exposing them through read, search and query, with optional pre-flight assembly. Auth is injected and failures come back as error observations.

**Advantages:** Lets answers draw on discussion that never reached a document, and supports incremental fetch of messages since a point in time.

**Disadvantages:** Chat is noisy, so relevance depends on good scoping, and it needs a delegated-access service identity. Reading is bounded by what the credential may see.

**Artifacts:**
- [quest_ai_runner/world/tools/connected_system_operations/google_chat_adapter.py](../world/tools/connected_system_operations/google_chat_adapter.py)

**Solution id:** [quest-context](#quest-context) (Give each request the person's own Quest context)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### quest-context:files

<!-- esoi-base: name=4e825896 description=49778f25 advantages=f235a3d5 disadvantages=b27f224e artifacts=ab10fd47 solution_id=6643fd32 -->

**Name:** Local File Tree Reader

**Description:** Reads and greps files under one configured root using only regular expressions and directory walking, with no shell. It resolves paths through the shared containment check, skips secret-like, binary and oversize files, and returns partial hits within a wall-clock grep budget.

**Advantages:** Fast, dependency-free and strictly read-only, with a hard boundary that the write side shares, so there is one implementation of containment.

**Disadvantages:** Keyword and regex only, so a paraphrase misses. Huge trees return partial hits when the time budget runs out.

**Artifacts:**
- [quest_ai_runner/world/tools/file_reading/files_adapter.py](../world/tools/file_reading/files_adapter.py)

**Solution id:** [quest-context](#quest-context) (Give each request the person's own Quest context)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### quest-context:remote_files_adapter

<!-- esoi-base: name=7c29fb96 description=cc9377cd advantages=010a2642 disadvantages=e5f5d1f2 artifacts=3e015286 solution_id=6643fd32 -->

**Name:** Remote File Server Reader

**Description:** Reads files on another machine through a file-serving endpoint using the planner's ordinary file vocabulary, namespaced by alias. It refuses names without its alias before any network call, does not follow redirects, caps response size and never leaks the access token in errors.

**Advantages:** Extends the same read vocabulary to other machines with safe failure and no credential leakage, and search results can be pasted straight into a read.

**Disadvantages:** Every search costs a network round trip and so must be scoped. It depends on the remote server being reachable and, like the local reader, matches by pattern rather than meaning.

**Artifacts:**
- [quest_ai_runner/world/tools/file_reading/remote_files_adapter.py](../world/tools/file_reading/remote_files_adapter.py)

**Solution id:** [quest-context](#quest-context) (Give each request the person's own Quest context)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### declare-and-read-request-sources:quest_events

<!-- esoi-base: name=126f1917 description=8c6ecdbd advantages=262252fd disadvantages=960b2d31 artifacts=cce62dae solution_id=5f2dab88 -->

**Name:** Quest Events

**Description:** A quest's asks as events: each ask row of the quest's ledger is an event at the time it was made, which the hub's Proactivity compares with the quest's last pass when the quest is reactive.

**Advantages:** Declares Quest's events in one adapter of the hub's Intake Sources, so no event time is read or compared anywhere else in QAR.

**Disadvantages:** Knows only the asks ledger; other Quest events (notes, goal updates, decisions) reach a pass through the context updates, not as schedule events.

**Artifacts:**
- [quest_ai_runner/body/intake_sources/quest_events.py](intake_sources/quest_events.py)

**Solution id:** [declare-and-read-request-sources](#declare-and-read-request-sources) (Declare and read request sources)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### declare-and-read-request-sources:quest_activity

<!-- esoi-base: name=0eef4290 description=768f4a04 advantages=8e5739de disadvantages=ec763a5a artifacts=cce62dae solution_id=5f2dab88 -->

**Name:** Quest Activity

**Description:** What happened on a quest (a goal done, a habit logged, a note added, a finding decided, an experiment changed) as events: the host reads its own records and passes them in, and each with a readable time is an event the hub's Proactivity compares with the quest's last look.

**Advantages:** Lets a quest that has nothing to do with autopilot be due again when something happened on it, with no event time read or compared anywhere else in QAR and no store read here.

**Disadvantages:** Knows nothing about where the records live: the host must read them and decide which count.

**Artifacts:**
- [quest_ai_runner/body/intake_sources/quest_events.py](intake_sources/quest_events.py)

**Solution id:** [declare-and-read-request-sources](#declare-and-read-request-sources) (Declare and read request sources)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### quest-context:quest_client_empty_id

<!-- esoi-base: name=2ceaf640 description=f7eedc25 advantages=23ad005d disadvantages=e4489c59 artifacts=feb4695c solution_id=6643fd32 -->

**Name:** QuestClient Refuses a Path with an Empty Id Before Sending

**Description:** TransportMixin._request first runs missing_id_segment on the path: a segment after /api/ that is None, null, undefined or empty means a caller passed no id (Python formats None as the text None). The request is not sent; it logs a warning with the caller's stack and raises QuestApiError with status 400 naming the path. A trailing slash is not a missing id. Commit 935b7ba5, cases in tests/test_quest_client_transport_errors.py.

**Advantages:** Quest is not asked for a resource called None (prod logged GET /api/quests/None/state 54 times on 2026-11-11) and the log names the caller to fix.

**Disadvantages:** A caller that passed no id now gets an error where it used to get a not-found answer, so one that ignored a not-found must handle the error.

**Artifacts:**
- [quest_ai_runner/body/internal_context/quest/client/quest_client_transport.py](internal_context/quest/client/quest_client_transport.py)

**Solution id:** [quest-context](#quest-context) (Give each request the person's own Quest context)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

## Metrics

### Metric for Change a quest as asked, once

<!-- esoi-base: purpose=574cc0bd cascading_conditionals=b82d074d formula=392bb512 cascading_conditionals_when=951c85e9 solution_ids=f8318473 measuring_solution_ids=dff9f50a command=b85c170d parent_metric_ids=ef4b8824 -->

**Metric id:** metric-operate-a-quest · **Measures:** [quest-change-executor](../world/tools/SPECS.md#quest-change-executor)

**Formula:** [(measurement-harness, 0.5), (build-a-world-for-a-request-to-act-on, 0.5)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](../self/measuring_methods/SPECS.md#measurement-harness))
> - **build-a-world-for-a-request-to-act-on** ([build-a-world-for-a-request-to-act-on](../self/measuring_methods/SPECS.md#build-a-world-for-a-request-to-act-on))

**Purpose:** The pass rate, passed cases out of cases run, of each implementation on the same cases, with the recorded cost as the tie-break; each run is one row of the results file pinned to the commit and the cases hash, and the leaderboard compares rows only when the hash matches. Both quest_ops arms call a model. Build needed: a no-model arm (a scripted ideal tool-call plan) so the cases and scorer validate offline first.

**Cascading conditionals:**
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When:** a single real case runs end to end and is hand-read

**Solution ids:**
- [quest-change-executor](../world/tools/SPECS.md#quest-change-executor) (Change a quest as asked, once)

**Measuring solution ids:**
- [measurement-harness](../self/measuring_methods/SPECS.md#measurement-harness)
- [build-a-world-for-a-request-to-act-on](../self/measuring_methods/SPECS.md#build-a-world-for-a-request-to-act-on)

**Command:** esoi run quest_ops --impl qar_orchestrator

**Parent metric ids:**
- [metric-act-as-the-body](#metric-for-state-an-account-as-it-is-now)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Expiration, Parameters, Ideal ids.

### Metric for Delegate work to agent sessions (run-deep-work)

<!-- esoi-base: purpose=f295b5c0 cascading_conditionals=2b4e5f28 formula=99ce181c cascading_conditionals_when=6ed2dba4 solution_ids=c8049d22 measuring_solution_ids=ef3edf3e command=057958f6 parent_metric_ids=b5259a89 -->

**Metric id:** metric-run-deep-work · **Measures:** [delegate-work-to-agent-sessions](../world/tools/SPECS.md#delegate-work-to-agent-sessions)

**Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](../self/measuring_methods/SPECS.md#measurement-harness))
> - **scripted-check** ([scripted-check](../self/measuring_methods/SPECS.md#scripted-check))

**Purpose:** The pass rate, passed cases out of cases run, of each implementation on the same cases, with the recorded cost as the tie-break; each run is one row of the results file pinned to the commit and the cases hash, and the leaderboard compares rows only when the hash matches. Cannot see: Cost per success is not seen: the runner scenarios script the process edge, so no tokens or dollars are produced, and the two runners tie on the contract. The stream_json runner is not scored by these scenarios, so its value (receive-input-mid-run measures with cost per run as the guard) is not shown here.

**Cascading conditionals:**
- idea [kind=idea | scale=default | tier=1]
  - **When:** a new alternative is described: rate its description on the five questions of the scale before it is built
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When:** the subprocess_runner offline arm of deep_runner runs the whole case set with no model call
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When:** a single real case runs end to end and is hand-read: esoi run deep_runner --impl real_process --only DPR-001 --max-calls 0

**Solution ids:**
- [delegate-work-to-agent-sessions](../world/tools/SPECS.md#delegate-work-to-agent-sessions) (Delegate work to agent sessions)

**Measuring solution ids:**
- [measurement-harness](../self/measuring_methods/SPECS.md#measurement-harness)
- [scripted-check](../self/measuring_methods/SPECS.md#scripted-check)

**Command:** esoi run deep_runner --impl subprocess_runner; esoi run deep_run --impl goal_contract

**Parent metric ids:**
- [metric-claim-reach](../SPECS.md#metric-for-use-the-best-tool-of-each-category)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Expiration, Parameters, Ideal ids.

### Metric for Edit files as asked

<!-- esoi-base: purpose=785620b0 cascading_conditionals=2b4e5f28 formula=99ce181c cascading_conditionals_when=70be1372 solution_ids=ce8b3228 measuring_solution_ids=ef3edf3e command=a46e6d2d parent_metric_ids=ef4b8824 -->

**Metric id:** metric-write-files · **Measures:** [edit-files-as-asked](../world/tools/SPECS.md#edit-files-as-asked)

**Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](../self/measuring_methods/SPECS.md#measurement-harness))
> - **scripted-check** ([scripted-check](../self/measuring_methods/SPECS.md#scripted-check))

**Purpose:** The pass rate, passed cases out of cases run, of the live implementation on the rule's cases, recorded as a row of the results file pinned to the commit and the cases hash; a rule holds or does not, so the implementations are never ranked and a deliberately broken baseline must fail the same cases. Cannot see: The binary-extension and secret-name lists are fixed in code, and no case covers concurrent writers.

**Cascading conditionals:**
- idea [kind=idea | scale=default | tier=1]
  - **When:** a new alternative is described: rate its description on the five questions of the scale before it is built
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When:** the bounded_writer offline arm of write_files runs the whole case set with no model call
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When:** a single real case runs end to end and is hand-read: esoi run write_files --impl bounded_writer --only WF-001 --max-calls 0

**Solution ids:**
- [edit-files-as-asked](../world/tools/SPECS.md#edit-files-as-asked) (Edit files as asked)

**Measuring solution ids:**
- [measurement-harness](../self/measuring_methods/SPECS.md#measurement-harness)
- [scripted-check](../self/measuring_methods/SPECS.md#scripted-check)

**Command:** esoi run write_files --impl bounded_writer

**Parent metric ids:**
- [metric-act-as-the-body](#metric-for-state-an-account-as-it-is-now)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Expiration, Parameters, Ideal ids.

### Metric for Write through MCP

<!-- esoi-base: purpose=52831360 cascading_conditionals=2b4e5f28 formula=99ce181c cascading_conditionals_when=bbfb1cce solution_ids=8cbf8275 measuring_solution_ids=ef3edf3e command=afb3e2e5 parent_metric_ids=b5259a89 -->

**Metric id:** metric-write-through-mcp · **Measures:** [write-through-mcp](../world/tools/connected_system_operations/SPECS.md#write-through-mcp)

**Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](../self/measuring_methods/SPECS.md#measurement-harness))
> - **scripted-check** ([scripted-check](../self/measuring_methods/SPECS.md#scripted-check))

**Purpose:** The pass rate, passed cases out of cases run, of the live implementation on the rule's cases, recorded as a row of the results file pinned to the commit and the cases hash; a rule holds or does not, so the implementations are never ranked and a deliberately broken baseline must fail the same cases. Cannot see: Real MCP servers are not exercised; the fake is at the client seam.

**Cascading conditionals:**
- idea [kind=idea | scale=default | tier=1]
  - **When:** a new alternative is described: rate its description on the five questions of the scale before it is built
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When:** the allowlist_writer offline arm of write_through_mcp runs the whole case set with no model call
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When:** a single real case runs end to end and is hand-read: esoi run write_through_mcp --impl real_stdio_server --only MCP-001 --max-calls 0

**Solution ids:**
- [write-through-mcp](../world/tools/connected_system_operations/SPECS.md#write-through-mcp) (Write through MCP)

**Measuring solution ids:**
- [measurement-harness](../self/measuring_methods/SPECS.md#measurement-harness)
- [scripted-check](../self/measuring_methods/SPECS.md#scripted-check)

**Command:** esoi run write_through_mcp --impl allowlist_writer

**Parent metric ids:**
- [metric-claim-reach](../SPECS.md#metric-for-use-the-best-tool-of-each-category)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Expiration, Parameters, Ideal ids.

### Metric for Hand off a goal

<!-- esoi-base: purpose=8b6f9f6f cascading_conditionals=59985653 formula=5202b0c8 cascading_conditionals_when=6c2ed75a solution_ids=0016268c measuring_solution_ids=170cfcf4 ideal_ids=b9e46a1b command=36d3ff2f parent_metric_ids=ef4b8824 -->

**Metric id:** metric-hand-off-a-goal · **Measures:** [hand-off-a-goal](../consciousness/SPECS.md#hand-off-a-goal)

**Formula:** [(measurement-harness, 0.3333), (outcome-observation, 0.3333), (resource-metering, 0.3333)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](../self/measuring_methods/SPECS.md#measurement-harness))
> - **outcome-observation** ([outcome-observation](../self/measuring_methods/SPECS.md#outcome-observation))
> - **resource-metering** ([resource-metering](../self/measuring_methods/SPECS.md#resource-metering))

**Purpose:** Per implementation on the same cases, with cost per use and time per use; one row per run pinned to the commit and the cases hash. NOT BUILT: unmeasured until its arm exists. Cannot see: Not built: no case set or arm exists yet. Reassignment is a late and noisy signal, a person may keep a wrong verdict, and a goal that is never reassigned looks right. NOT BUILT: unmeasured until its arm exists.

**Cascading conditionals:**
- idea [kind=idea | scale=default | tier=1]
  - **When:** a new alternative is described: rate its description on the five questions of the scale before it is built
- offline [sample=full | real=no | gate=competitive | tier=2]
  - **When:** the creator_keeps_it no-model floor arm of hand_off_a_goal runs the whole case set with no model call, validating the cases and scorer before any model is paid for
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When:** a single real case runs end to end and is hand-read
- live [real=yes | max-age-days=90 | tier=4]
  - **When:** a person approved the spend under the metric run policy

**Solution ids:**
- [hand-off-a-goal](../consciousness/SPECS.md#hand-off-a-goal) (Hand off a goal)

**Measuring solution ids:**
- [measurement-harness](../self/measuring_methods/SPECS.md#measurement-harness)
- [outcome-observation](../self/measuring_methods/SPECS.md#outcome-observation)
- [resource-metering](../self/measuring_methods/SPECS.md#resource-metering)

**Ideal ids:**
- [ideal-right-rep](../consciousness/SPECS.md#ideal-right-rep) (Right Representative)

**Command:** esoi run hand_off_a_goal --impl model_judge

**Parent metric ids:**
- [metric-act-as-the-body](#metric-for-state-an-account-as-it-is-now)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Expiration, Parameters.

### Metric for Delegate work to agent sessions (goal-met-by-evidence-and-coverage)

<!-- esoi-base: purpose=23417da4 cascading_conditionals=4a64665a formula=99ce181c cascading_conditionals_when=447c04fc solution_ids=c8049d22 measuring_solution_ids=ef3edf3e command=08681d0f parent_metric_ids=5686cf23 -->

**Metric id:** metric-goal-met-by-evidence-and-coverage · **Measures:** [delegate-work-to-agent-sessions](../world/tools/SPECS.md#delegate-work-to-agent-sessions)

**Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](../self/measuring_methods/SPECS.md#measurement-harness))
> - **scripted-check** ([scripted-check](../self/measuring_methods/SPECS.md#scripted-check))

**Purpose:** The pass rate, passed cases out of cases run, of each implementation on the same cases (verdict parsing, met versus limit, escalation and resume markers, the goal prompt, and the goal loop with a scripted runner and verifier); each run is one row of the results file pinned to the commit and the cases hash.

**Cascading conditionals:**
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When:** the goal_contract offline arm of deep_run runs the whole case set with no model call

**Solution ids:**
- [delegate-work-to-agent-sessions](../world/tools/SPECS.md#delegate-work-to-agent-sessions) (Delegate work to agent sessions)

**Measuring solution ids:**
- [measurement-harness](../self/measuring_methods/SPECS.md#measurement-harness)
- [scripted-check](../self/measuring_methods/SPECS.md#scripted-check)

**Command:** esoi run deep_run --impl goal_contract

**Parent metric ids:**
- [metric-run-deep-work](#metric-for-delegate-work-to-agent-sessions-run-deep-work)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Expiration, Parameters, Ideal ids.

### Metric for Delegate work to agent sessions (harness-context-subagents-recursion-ranked)

<!-- esoi-base: purpose=a0a0427e cascading_conditionals=2b4e5f28 formula=0099c5fa cascading_conditionals_when=6ed2dba4 solution_ids=c8049d22 measuring_solution_ids=554efb0d command=bd6c282d parent_metric_ids=5686cf23 -->

**Metric id:** metric-harness-context-subagents-recursion-ranked · **Measures:** [delegate-work-to-agent-sessions](../world/tools/SPECS.md#delegate-work-to-agent-sessions)

**Formula:** [(measurement-harness, 1)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](../self/measuring_methods/SPECS.md#measurement-harness))

**Purpose:** evaluation/components/deep_runner/launch_experiment

**Cascading conditionals:**
- idea [kind=idea | scale=default | tier=1]
  - **When:** a new alternative is described: rate its description on the five questions of the scale before it is built
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When:** the subprocess_runner offline arm of deep_runner runs the whole case set with no model call
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When:** a single real case runs end to end and is hand-read: esoi run deep_runner --impl real_process --only DPR-001 --max-calls 0

**Solution ids:**
- [delegate-work-to-agent-sessions](../world/tools/SPECS.md#delegate-work-to-agent-sessions) (Delegate work to agent sessions)

**Measuring solution ids:**
- [measurement-harness](../self/measuring_methods/SPECS.md#measurement-harness)

**Command:** esoi run deep_runner --impl subprocess_runner

**Parent metric ids:**
- [metric-run-deep-work](#metric-for-delegate-work-to-agent-sessions-run-deep-work)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Expiration, Parameters, Ideal ids.

### Metric for State an account as it is now

<!-- esoi-base: purpose=258bc984 cascading_conditionals=4a64665a formula=392bb512 cascading_conditionals_when=1ccdf0d1 solution_ids=af8e4b6a measuring_solution_ids=dff9f50a ideal_ids=7a8dcd91 command=be75938b parent_metric_ids=535fc9fb -->

**Metric id:** metric-act-as-the-body · **Measures:** [quest-account-truth](#quest-account-truth)

**Formula:** [(measurement-harness, 0.5), (build-a-world-for-a-request-to-act-on, 0.5)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](../self/measuring_methods/SPECS.md#measurement-harness))
> - **build-a-world-for-a-request-to-act-on** ([build-a-world-for-a-request-to-act-on](../self/measuring_methods/SPECS.md#build-a-world-for-a-request-to-act-on))

**Purpose:** Per implementation on the same scripted sessions: the share of state claims matching the store at reply time, contradictions per session, repeated or re-proposed changes, and reads per turn; and the share of app-usage questions answered correctly and in-app capability claims that are true; one row per run pinned to the commit and the cases hash. Cannot see: Not built: no case set, arm or command exists yet. It needs a disposable host account and the host's real operations, so it cannot run wholly offline; it sees only changes the script makes, not concurrent ones; a claim extractor decides what counts as a state claim.

**Cascading conditionals:**
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When:** the card_and_reads offline arm of act_as_the_body runs the whole case set with no model call

**Solution ids:**
- [quest-account-truth](#quest-account-truth) (State an account as it is now)

**Measuring solution ids:**
- [measurement-harness](../self/measuring_methods/SPECS.md#measurement-harness)
- [build-a-world-for-a-request-to-act-on](../self/measuring_methods/SPECS.md#build-a-world-for-a-request-to-act-on)

**Ideal ids:**
- [ideal-consistent-account-state](#ideal-consistent-account-state) (Consistent Account State)

**Command:** esoi run act_as_the_body --impl card_and_reads

**Parent metric ids:**
- [metric-qar-overall](../self/SPECS.md#metric-for-hold-the-assistant-to-what-a-quest-user-meets-in-a-day-qar-overall)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Expiration, Parameters.
