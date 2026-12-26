# Specifications of quest-operations-declaration

**Quest Operations Declaration**
*Generated from the CSV files in this folder by `esoi check --write-docs` (or `esoi specs pages`). You may edit the fields below, here on GitHub or in an editor: write each field as `**Name**: text`, a list as bullets, a new specification as a `### new` heading with its fields under the kind it belongs to. A field written by a person carries `[human]` inside its bold name (generated; leave it as it is). Then run `esoi specs apply`, which writes your changes into the CSV files; `esoi check` reports a page with changes not yet applied. Lines that start with `>` are generated and are not read back.*

**Go to**: [Overview of this folder](README.md) · Parent intent: [Quest AI Runner](../SPECS.md#quest-ai-runner)

## Intent

### quest-operations-declaration

<!-- esoi-base: name=ed37995e vision_statement=199b1e07 implements=ffb1c185 artifacts=6cc90df0 description=1520e135 advantages=5091c6fd disadvantages=eb1c8f28 -->

**Name:** Quest Operations Declaration

**Vision statement:** Quest tells the hub every operation it supports, what each changes and who may use it now.

**Implements:** [declare-what-quest-can-do](../../quest_ai_runner/SPECS.md#declare-what-quest-can-do) (Declare what Quest can do)

**Artifacts:**
- [quest_ai_runner/body/hands/quest_operations](../../quest_ai_runner/body/hands/quest_operations)
- [quest_ai_runner/body/muscle_memory](../../quest_ai_runner/body/muscle_memory)

**Description [human]:** Spec-only intent: the operations Quest supports as the hub is told them, with the requests each serves, what each changes and who may use it now; its artifacts name the code folders.

**Advantages [human]:** The hub plans from the operations Quest declares instead of operations Quest AI Runner guesses.

**Disadvantages [human]:** A spec-only intent: its code stays in the folders its artifacts name until the declarations move into one folder.

> Not filled in (add a line such as `**Opportunities:** text` to fill one): Opportunities, Solution coherence, Solution diagram, Definitions, Uses solution ids.

> **Definitions inherited from the intents above** (generated)
>
> - **Hub** ([defined in Quest AI Runner](../SPECS.md#quest-ai-runner)): The AI Hub of Hubs, the shared library that does the thinking any product could use: choosing what to read, planning, calling AI models, checking the work and learning from corrections.
> - **Quest** ([defined in Quest AI Runner](../SPECS.md#quest-ai-runner)): The app where a person keeps what they are working toward, with its goals, habits, notes and tasks.
> - **A quest** ([defined in Quest AI Runner](../SPECS.md#quest-ai-runner)): One thing a person is working toward in Quest, with everything recorded about it.
> - **Representative** ([defined in Quest AI Runner](../SPECS.md#quest-ai-runner)): The AI character that answers for a person or a team in Quest.

## Solutions

> **Solutions of this intent at a glance** (generated)
>
> - [answer-requests-with-practiced-operations](#answer-requests-with-practiced-operations) Chosen now: [Quest Entries Found by Meaning, Confirmed and Carried Out Directly](../../quest_ai_runner/body/muscle_memory/SPECS.md#answer-requests-with-practiced-operationsquest_wording_then_confirmed) (it is the one selected and it leads the metric, 73 of 73 cases).
> - [match-requests-to-labeled-examples](#match-requests-to-labeled-examples) No implementation is selected yet.

### answer-requests-with-practiced-operations

<!-- esoi-base: name=0cd845e7 milestones=62b6745c knowledge=71e8ab5b metric_ids=110f7fa7 implementations=4c6c95df selected=41e1ce06 interface_name=1767e417 authoritative_metric_id=110f7fa7 adopts=dfa20edc milestones_sentence=bd308e4c -->

> Chosen now: [Quest Entries Found by Meaning, Confirmed and Carried Out Directly](../../quest_ai_runner/body/muscle_memory/SPECS.md#answer-requests-with-practiced-operationsquest_wording_then_confirmed) (it is the one selected and it leads the metric, 73 of 73 cases).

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
- [metric-practiced-quest-operations](../../quest_ai_runner/body/muscle_memory/SPECS.md#metric-for-answer-requests-with-practiced-operations)

**Implementations:**
- [quest_standard_tools](../../quest_ai_runner/body/muscle_memory/SPECS.md#answer-requests-with-practiced-operationsquest_standard_tools) (Quest's Standard Tools as Practiced Operations)
- [quest_labeled_examples](../../quest_ai_runner/body/muscle_memory/SPECS.md#answer-requests-with-practiced-operationsquest_labeled_examples) (Quest's Labeled Examples in Its Hosted Vector Store)
- [quest_wording_then_confirmed](../../quest_ai_runner/body/muscle_memory/SPECS.md#answer-requests-with-practiced-operationsquest_wording_then_confirmed) (Quest Entries Found by Meaning, Confirmed and Carried Out Directly)

**Selected:** [quest_wording_then_confirmed](../../quest_ai_runner/body/muscle_memory/SPECS.md#answer-requests-with-practiced-operationsquest_wording_then_confirmed) (Quest Entries Found by Meaning, Confirmed and Carried Out Directly)

**Interface name:** Practicing

**Authoritative metric id:** [metric-practiced-quest-operations](../../quest_ai_runner/body/muscle_memory/SPECS.md#metric-for-answer-requests-with-practiced-operations)

**Adopts:** @hub/answer-requests-with-practiced-operations

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Out of scope:** text` to fill one): Out of scope, Limitations, Tags, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Specializes, Problem ids, Ideal ids.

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

> Not filled in (add a line such as `**Out of scope:** text` to fill one): Out of scope, Limitations, Tags, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Specializes, Problem ids, Ideal ids, Metric ids, Implementations, Selected, Interface name, Authoritative metric id.
