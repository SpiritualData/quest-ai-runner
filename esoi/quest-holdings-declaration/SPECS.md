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

> Not filled in (add a line such as `**Opportunities:** text` to fill one): Opportunities, Solution coherence, Solution diagram, Uses solution ids.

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
- [cache-cards](../../quest_ai_runner/body/internal_context/SPECS.md#cache-cards) (Cache cards)
- [quest-body](../../quest_ai_runner/SPECS.md#quest-body) (Declare what Quest holds and can do)

**Ideal ids:**
- [ideal-consistent-account-state](../../quest_ai_runner/body/SPECS.md#ideal-consistent-account-state) (Consistent Account State)

**Parent problem ids:**
- [QP2](../../quest_ai_runner/body/SPECS.md#qp2) (Help That Does Not Know The Person)

> Not filled in (add a line such as `**Constraints:** text` to fill one): Constraints.

## Solutions

> **Solutions of this intent at a glance** (generated)
>
> - [quest-account-truth](#quest-account-truth): Read the account back at reply time, compare the reply's claims with it, and correct the claims that do not match. Chosen now: [Managed Quest Card Plus Optional Live Reads (Today)](../../quest_ai_runner/body/SPECS.md#quest-account-truthcard_and_reads) (it is the one selected and the metric determines it best, 8 of 9 cases).

### quest-account-truth

<!-- esoi-base: name=5018abfa approach=49aa18a4 purpose=dba3bc66 description=af4247d2 out_of_scope=2ea06dc3 measures_of_success=dd238dbf milestones=026b1fff tags=bbddca7b parameters=06f8afc5 inputs=f3e41859 outputs=eefedd35 effects=22342d06 usage_notes=e54c9c17 application_question=b924d739 problem_ids=2ef331ed ideal_ids=7a8dcd91 metric_ids=ef4b8824 implementations=f683f359 selected=5328d0d8 interface_name=a8b21b06 specializes=91c86fad milestones_sentence=c3a76053 -->

> Chosen now: [Managed Quest Card Plus Optional Live Reads (Today)](../../quest_ai_runner/body/SPECS.md#quest-account-truthcard_and_reads) (it is the one selected and the metric determines it best, 8 of 9 cases).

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
- [ideal-consistent-account-state](../../quest_ai_runner/body/SPECS.md#ideal-consistent-account-state) (Consistent Account State)

**Metric ids:**
- [metric-act-as-the-body](../../quest_ai_runner/body/SPECS.md#metric-for-state-an-account-as-it-is-now)

**Implementations:**
- [read_after_write](../../quest_ai_runner/body/SPECS.md#quest-account-truthread_after_write) (Read Back What a Change Touched (Proposed))
- [live_read_only](../../quest_ai_runner/body/SPECS.md#quest-account-truthlive_read_only) (A Live Read Behind Every State Claim (Proposed))
- [card_and_reads](../../quest_ai_runner/body/SPECS.md#quest-account-truthcard_and_reads) (Managed Quest Card Plus Optional Live Reads (Today))

**Selected:** [card_and_reads](../../quest_ai_runner/body/SPECS.md#quest-account-truthcard_and_reads) (Managed Quest Card Plus Optional Live Reads (Today))

**Interface name:** BodyActing

**Specializes:** @hub/judge-response-quality

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Limitations:** text` to fill one): Limitations, Knowledge, Authoritative metric id, Adopts.
