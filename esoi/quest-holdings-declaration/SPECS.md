# Specifications of quest-holdings-declaration

**Quest Holdings Declaration**
*Generated from the CSV files in this folder by `esoi check --write-docs` (or `esoi specs pages`). You may edit the fields below, here on GitHub or in an editor: write each field as `**Name**: text`, a list as bullets, a new specification as a `### new` heading with its fields under the kind it belongs to. A field written by a person carries `[human]` inside its bold name (generated; leave it as it is). Then run `esoi specs apply`, which writes your changes into the CSV files; `esoi check` reports a page with changes not yet applied. Lines that start with `>` are generated and are not read back.*

**Go to**: [Overview of this folder](README.md) · Parent intent: [Quest AI Runner](../SPECS.md#quest-ai-runner)

## Intent

### quest-holdings-declaration

<!-- esoi-base: name=7333cb30 vision_statement=23703953 implements=0736ab4b artifacts=823296fb description=b0dffb30 advantages=0ee8409e disadvantages=eb1c8f28 -->

**Name:** Quest Holdings Declaration

**Vision statement:** Quest tells the hub what a person holds, placed in its quest and scope.

**Implements:** [declare-what-quest-holds](../../quest_ai_runner/SPECS.md#declare-what-quest-holds) (Declare what Quest holds)

**Artifacts:**
- [quest_ai_runner/body/internal_context](../../quest_ai_runner/body/internal_context)
- [quest_ai_runner/intelligence/higher_mind/objectives](../../quest_ai_runner/intelligence/higher_mind/objectives)

**Description [human]:** Spec-only intent: the declarations of what a person's Quest holds (intents, quests, records and their scope) that Quest AI Runner hands the hub, with the code folders that hold them listed in its artifacts.

**Advantages [human]:** The hub reads each request's records from the quest it belongs to without Quest AI Runner knowing how Quest stores them.

**Disadvantages [human]:** A spec-only intent: its code stays in the folders its artifacts name until the declarations move into one folder.

> Not filled in (add a line such as `**Opportunities:** text` to fill one): Opportunities, Solution coherence, Solution diagram, Definitions, Uses solution ids.

> **Definitions inherited from the intents above** (generated)
>
> - **Hub** ([defined in Quest AI Runner](../SPECS.md#quest-ai-runner)): The AI Hub of Hubs, the shared library that does the thinking any product could use: choosing what to read, planning, calling AI models, checking the work and learning from corrections.
> - **Quest** ([defined in Quest AI Runner](../SPECS.md#quest-ai-runner)): The app where a person keeps what they are working toward, with its goals, habits, notes and tasks.
> - **A quest** ([defined in Quest AI Runner](../SPECS.md#quest-ai-runner)): One thing a person is working toward in Quest, with everything recorded about it.
> - **Representative** ([defined in Quest AI Runner](../SPECS.md#quest-ai-runner)): The AI character that answers for a person or a team in Quest.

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
- [cache-cards](../transitional-hub-parts/SPECS.md#cache-cards) (Cache cards)
- [quest-body](../../quest_ai_runner/SPECS.md#quest-body) (Declare what Quest holds and can do)

**Ideal ids:**
- [ideal-consistent-account-state](../../quest_ai_runner/body/SPECS.md#ideal-consistent-account-state) (Consistent Account State)

**Parent problem ids:**
- [QP2](../../quest_ai_runner/body/SPECS.md#qp2) (Help That Does Not Know The Person)

> Not filled in (add a line such as `**Context:** text` to fill one): Context, Constraints.

### prob-message-lands-on-no-quest

<!-- esoi-base: name=1c6d4e08 description=decaeec5 who_has_it=60f38346 significance=28a96aea impediment=dd83b0da workarounds=d7a5c7d1 solution_ids=b03ffba5 ideal_ids=010bccfe -->

**Name:** Messages Not Placed On The Quest They Belong To

**Description:** A message, a goal, a note or a task is attached to a quest by whichever surface received it, each with its own way of picking (the first quest by priority, a word match, an embedding search, a model asked about the quests it was shown), so the same sentence lands on different quests in different places, a quest past the model's window is never offered, and a message no quest fits is given one anyway or none is asked about.

**Who has it:** Anyone with more than a handful of quests, which is anyone who uses Quest for more than one goal.

**Significance:** Work placed on the wrong quest puts unrelated state in front of the AI and unrelated work on the person's plan; a vague nudge such as 'get the store release moving' is only useful if it reaches the quest whose milestones hold it.

**Impediment:** The words of the message rarely name the quest: the quest is named by its milestones, state and notes, a cue names none of them, two quests share vocabulary, and 'none' is a right answer that a ranker never volunteers.

**Workarounds:** A model ordering the quests, each surface prompting its own pick, the first-priority quest as the fallback (each replaced without a measured comparison), then a shared embedding-led ranker and a word-and-meaning ranker with evidence, kept apart.

**Solution ids:**
- [place-on-a-quest](#place-on-a-quest) (Place a request on a quest)
- [quest-intelligence](../../quest_ai_runner/SPECS.md#quest-intelligence) (Answer for what the person is working toward)

**Ideal ids:**
- [ideal-message-served-by-its-quest](../../quest_ai_runner/intelligence/higher_mind/objectives/place_on_a_quest/SPECS.md#ideal-message-served-by-its-quest) (Message Served By Its Quest)

> Not filled in (add a line such as `**Context:** text` to fill one): Context, Constraints, Parent problem ids.

## Solutions

> **Solutions of this intent at a glance** (generated)
>
> - [quest-account-truth](#quest-account-truth): Read the account back at reply time, compare the reply's claims with it, and correct the claims that do not match. Chosen now: [Managed Quest Card Plus Optional Live Reads (Today)](../../quest_ai_runner/body/SPECS.md#quest-account-truthcard_and_reads) (it is the one selected and it leads the metric, 8 of 9 cases).
> - [place-on-a-quest](#place-on-a-quest): Rank the person's quests for the text by what each quest holds (its words) and what it means (its embedding), both reading what the quest is for (its vision statement and purpose, one shared text) beside the owner's scope, which stays the binding routing rule, show the model the best candidates first by number, and let the model pick which are about the text, or none; the user's priority orders what is left. The host (the Quest backend) owns the quests and supplies the function; the runner calls it through this port and never guesses a quest by its own heuristics when it is present. Chosen now: [Words and Meaning Candidates, the Model Picks](../../quest_ai_runner/intelligence/higher_mind/objectives/place_on_a_quest/SPECS.md#place-on-a-questhybrid-candidate-ranker) (it is the one selected).

### quest-account-truth

<!-- esoi-base: name=5018abfa approach=49aa18a4 purpose=dba3bc66 description=af4247d2 out_of_scope=2ea06dc3 measures_of_success=dd238dbf milestones=026b1fff knowledge=52e89a88 tags=bbddca7b parameters=06f8afc5 inputs=f3e41859 outputs=eefedd35 effects=22342d06 usage_notes=e54c9c17 problem_ids=2ef331ed ideal_ids=7a8dcd91 metric_ids=ef4b8824 implementations=f683f359 selected=5328d0d8 interface_name=a8b21b06 milestones_sentence=c3a76053 -->

> Chosen now: [Managed Quest Card Plus Optional Live Reads (Today)](../../quest_ai_runner/body/SPECS.md#quest-account-truthcard_and_reads) (it is the one selected and it leads the metric, 8 of 9 cases).

**Name:** State an account as it is now

**Approach:** Read the account back at reply time, compare the reply's claims with it, and correct the claims that do not match.

**Purpose:** Make what the AI says about an account the account as it is now.

**Description:** What the AI says about an account is the account as it is now.

**Out of scope:** How a reply is shown (Quest Work Shown); general reply quality, which the hub's Response Quality owns.

**Measures of success:** Account state claims match the account at reply time across scripted sessions, and no two answers in a session contradict.

**Milestones:**
- claims-about-account [metric=metric-act-as-the-body@tier-2]
  - **Sentence:** Claims about account state are compared with the account at reply time on scripted sessions.

**Knowledge:** A reply that states account state is also a reply to judge: the knowledge of @hub/judge-response-quality (k-response-quality-1 to k-response-quality-6 and its standing rule that there is no built-in length limit) holds here too.

**Tags:** [{"tag": "private-data", "risk_ids": []}, {"tag": "irreversible", "risk_ids": []}]

**Parameters:** account_state_reads (which reads count as the account's state)

**Inputs:** account_and_reply (the account a reply speaks about and the reply to check, both supplied by the assistant)

**Outputs:** checked_reply (the reply with its account claims checked)

**Effects:** account_reads (reads of the Quest account)

**Usage notes:** Runs on each reply that states account state.

**Problem ids:**
- [prob-account-state-contradicts](#prob-account-state-contradicts) (Contradictory Account State)

**Ideal ids:**
- [ideal-consistent-account-state](../../quest_ai_runner/body/SPECS.md#ideal-consistent-account-state) (Consistent Account State)

**Metric ids:**
- [metric-act-as-the-body](../../quest_ai_runner/body/SPECS.md#metric-for-state-an-account-as-it-is-now)

**Implementations:**
- [read_after_write](../../quest_ai_runner/body/SPECS.md#quest-account-truthread_after_write) (Read Back What a Change Touched (Proposed))
- [live_read_only](../../quest_ai_runner/body/SPECS.md#quest-account-truthlive_read_only) (A Live Read Behind Every State Claim (Proposed))
- [card_and_reads](../../quest_ai_runner/body/SPECS.md#quest-account-truthcard_and_reads) (Managed Quest Card Plus Optional Live Reads (Today))

**Selected:** [card_and_reads](../../quest_ai_runner/body/SPECS.md#quest-account-truthcard_and_reads) (Managed Quest Card Plus Optional Live Reads (Today))

**Interface name:** BodyActing

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Limitations:** text` to fill one): Limitations, Application question, Specializes, Authoritative metric id, Adopts.

### place-on-a-quest

<!-- esoi-base: name=55e55c41 approach=206b380a purpose=56cc63a2 description=085b5cd4 out_of_scope=7897a69e measures_of_success=cf7104bc milestones=c66a96c0 knowledge=37da7511 tags=98f47878 parameters=1f480a1d inputs=06d8c85e outputs=6092834a effects=051d1ce0 usage_notes=1ecbdfec application_question=dc239c77 problem_ids=1c6fe568 ideal_ids=010bccfe metric_ids=c3c3e07b implementations=28bca719 selected=35685451 interface_name=f2975019 authoritative_metric_id=c3c3e07b milestones_sentence=ecfe54cb -->

> Chosen now: [Words and Meaning Candidates, the Model Picks](../../quest_ai_runner/intelligence/higher_mind/objectives/place_on_a_quest/SPECS.md#place-on-a-questhybrid-candidate-ranker) (it is the one selected).

**Name:** Place a request on a quest

**Approach:** Rank the person's quests for the text by what each quest holds (its words) and what it means (its embedding), both reading what the quest is for (its vision statement and purpose, one shared text) beside the owner's scope, which stays the binding routing rule, show the model the best candidates first by number, and let the model pick which are about the text, or none; the user's priority orders what is left. The host (the Quest backend) owns the quests and supplies the function; the runner calls it through this port and never guesses a quest by its own heuristics when it is present.

**Purpose:** Say which of the person's quests a message, goal, note or task belongs to, or none, the same way on every surface that picks one.

**Description:** Every message is served by the quest it is about.

**Out of scope:** Holding the quests and their intents as the standing view and framing work with them (Quest Intents). A quest the person chose explicitly, such as the Quest chat of one quest: an explicit choice is not classification, so the pin stays. Whether a write may bind to a quest unasked, which is the host's write guard over the placement.

**Measures of success:** The share of labelled messages placed on exactly the labelled quests (none included), balanced with cost and time, on public invented cases and on real labelled ones.

**Milestones:**
- placement-scored-labelled [metric=metric-place-on-a-quest@tier-7]
  - **Sentence:** Placement is scored on labelled messages over an account of many quests, none included, and on real labelled messages where a machine holds them.

**Knowledge:** The model alone, shown a long list of quests, reads only the first of them and picks by topic words; embeddings of a quest's title do not see its milestones, and a cue like 'get the store release moving' is only resolved by them; 'none' is a right answer that a ranker with no model never gives.;Owner feedback, said 3 times (2026-01-26, 2026-06-11, 2026-06-12): quests are ranked by vector search over what each is about without a model generating text, only the first few shown by default, and the AI chooses the quest from what the person says in the same request so they do not repeat themselves;Owner feedback, said once (2026-10-13): when the AI does not pick a quest, the top ranked one is selected automatically;Owner feedback, said once (2026-11-22): when the full list cannot be sent, quests are ordered by relevance first and priority only after that;Owner feedback, said once (2026-05-15): complete and archived quests are left out of recommended quests when creating or parsing a goal;Owner feedback, said once (2026-05-15): the person can select no quest, and then the conversation is saved without a quest and shows again when no quest is selected;Owner feedback, said once (2026-10-27): the classification prompt is evaluated on real quest names and scope texts as examples

**Tags:** [{"tag": "private-data", "risk_ids": []}]

**Parameters:** max_quests (how many quests a text may be placed on, default one)

**Inputs:** message (a message), previous_message (the previous message), person_quests (the person's quests: title, vision statement, purpose, category, state, scope, open outcomes), current_quest (the quest the person is working in, if any)

**Outputs:** matching_quests (the quests the message is about, empty when none fits), ranked_quests (every quest ranked best first)

**Effects:** model_call_and_reads (one model call per message; reads the person's quests)

**Usage notes:** Every surface that picks a quest from text calls the host function: the daily plan, reflection notes, insights, the AI task form, chat task pickup, task delegation and the runner's own turns. When the answer is none, ask one short question rather than guess.

**Application question:** Can one message belong to several of your quests, or only to one?

**Problem ids:**
- [prob-message-lands-on-no-quest](#prob-message-lands-on-no-quest) (Messages Not Placed On The Quest They Belong To)

**Ideal ids:**
- [ideal-message-served-by-its-quest](../../quest_ai_runner/intelligence/higher_mind/objectives/place_on_a_quest/SPECS.md#ideal-message-served-by-its-quest) (Message Served By Its Quest)

**Metric ids:**
- [metric-place-on-a-quest](../../quest_ai_runner/intelligence/higher_mind/objectives/place_on_a_quest/SPECS.md#metric-for-place-a-request-on-a-quest)

**Implementations:**
- [shared-quest-ranker](../../quest_ai_runner/intelligence/higher_mind/objectives/place_on_a_quest/SPECS.md#place-on-a-questshared-quest-ranker) (Embedding-Led Candidates, the Model Picks)
- [hybrid-candidate-ranker](../../quest_ai_runner/intelligence/higher_mind/objectives/place_on_a_quest/SPECS.md#place-on-a-questhybrid-candidate-ranker) (Words and Meaning Candidates, the Model Picks)
- [library-quest-judge](../../quest_ai_runner/intelligence/higher_mind/objectives/place_on_a_quest/SPECS.md#place-on-a-questlibrary-quest-judge) (The Library Judge over the Quests It Is Given)
- [example-vote-ranker](../../quest_ai_runner/intelligence/higher_mind/objectives/place_on_a_quest/SPECS.md#place-on-a-questexample-vote-ranker) (Learn from What Is Already Placed, the Model Picks)
- [learned-quest-prior](../../quest_ai_runner/intelligence/higher_mind/objectives/place_on_a_quest/SPECS.md#place-on-a-questlearned-quest-prior) (A Small Learned Prior over Generic Signals)
- [scope-verify](../../quest_ai_runner/intelligence/higher_mind/objectives/place_on_a_quest/SPECS.md#place-on-a-questscope-verify) (Check the Pick against the Picked Quest's Own Scope)

**Selected:** [hybrid-candidate-ranker](../../quest_ai_runner/intelligence/higher_mind/objectives/place_on_a_quest/SPECS.md#place-on-a-questhybrid-candidate-ranker) (Words and Meaning Candidates, the Model Picks)

**Interface name:** QuestPlacing

**Authoritative metric id:** [metric-place-on-a-quest](../../quest_ai_runner/intelligence/higher_mind/objectives/place_on_a_quest/SPECS.md#metric-for-place-a-request-on-a-quest)

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Limitations:** text` to fill one): Limitations, Specializes, Adopts.
