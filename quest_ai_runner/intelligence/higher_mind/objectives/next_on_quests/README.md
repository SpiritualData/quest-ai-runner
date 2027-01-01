# Know what is next on a person's quests

**Purpose:** Give a person on Quest the same answer to what is next that anyone applying ESOI gets, from everything their quests already hold.

Breadcrumb: [Top](../../../../../esoi/README.md) > [Intelligence](../../../README.md) > [Quest Intents](../README.md) > Know what is next on a person's quests

Part of [Quest Intents](../README.md)

## Definitions

- **Hub** ([defined in Quest AI Runner](../../../../../esoi/README.md)): The AI Hub of Hubs, the shared library that does the thinking any product could use: choosing what to read, planning, calling AI models, checking the work and learning from corrections.
- **Quest** ([defined in Quest AI Runner](../../../../../esoi/README.md)): The app where a person keeps what they are working toward, with its goals, habits, notes and tasks.
- **A quest** ([defined in Quest AI Runner](../../../../../esoi/README.md)): One thing a person is working toward in Quest, with everything recorded about it.
- **Representative** ([defined in Quest AI Runner](../../../../../esoi/README.md)): The AI character that answers for a person or a team in Quest.

## [Know what is next on a person's quests](README.md) ([`know-what-is-next-on-quests`](SPECS.md#know-what-is-next-on-quests))

**Approach:** State what Quest holds in the plain terms of Understand next focus, and say its answer in Quest's words.

**Out of scope:** What could come next and its order (ESOI), whether it is worth interrupting for (the hub), reading and writing the database (the host).

- **Problems:**
  - **[Next Step Not Visible](../SPECS.md#prob-next-step-not-known-across-quests):** A person with several quests has to read through them to find what needs doing next, and what one place offers them next can differ from what another offers.
  - **[Shared intelligence kept in the product](../../../../SPECS.md#prob-shared-intelligence-kept-in-the-product):** Intelligence any product could use (how a common request is recognised, how context is chosen, how a reply is judged) is built inside one product, so improvements made elsewhere do not reach its users and its own reach nobody else.
- **Ideals:**
  - **[Focused product](../../../../SPECS.md#ideal-thin-product-layer):** A product built on shared intelligence is strongest when it holds only what is its own, because everything else then improves without it.
- **Uses:** `@hub/understand-next-focus`, `@hub/ask-the-question-that-matters-most`, `@esoi/evolve-python-code`
- **Used by:** [Work from the person's quests](../../../SPECS.md#quest-intents)
- **Entry call:** `quest_ai_runner.run("know-what-is-next-on-quests", ...)`
- **Selected implementation:** **[Quest Records to the Hub](SPECS.md#know-what-is-next-on-questsquest-records-to-the-hub):** Pure functions rename and reshape: records to a situation, candidates to applications, kept ids to ESOI's. ESOI orders each quest's open steps, the hub's Ask the question that matters most weighs the interruption, and its Understand next focus compares each quest's first step.
- **Metric:** **[Check answers against labels](SPECS.md#metric-for-know-what-is-next-on-a-persons-quests):** The share of written holdings whose situation and applications are what their writer expects; then, over everyone who uses Quest, applications finished over finished and passed over.
  - **Formula:** [(labelled-answer-check, 1)]
  - **Measured by:**
    - **[labelled-answer-check](../../../../self/measuring_methods/SPECS.md#labelled-answer-check)**
- Implemented by: [`quest_ai_runner/intelligence/higher_mind/objectives/next_on_quests/__init__.py`](__init__.py), [`quest_ai_runner/intelligence/higher_mind/objectives/next_on_quests/interface.py`](interface.py), [`quest_ai_runner/intelligence/higher_mind/objectives/next_on_quests/next_on_quests.py`](next_on_quests.py), [`quest_ai_runner/intelligence/higher_mind/objectives/next_on_quests/quest_situation.py`](quest_situation.py)

### Top implementations of Know what is next on a person's quests

| Implementation | Result | In use |
|---|---|---|
| Quest Records to the Hub (`quest-records-to-the-hub`) | not measured | selected |

*No implementation has a recorded result yet, so the choice is not backed by a measurement.*

**How it is scored:** **[Check answers against labels](SPECS.md#metric-for-know-what-is-next-on-a-persons-quests)**. The share of written holdings whose situation and applications are what their writer expects; then, over everyone who uses Quest, applications finished over finished and passed over.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

## Implementations

| Implementation | Handle | Purpose | Code | Selected | Depends on |
|---|---|---|---|---|---|
| **[Quest Records to the Hub](SPECS.md#know-what-is-next-on-questsquest-records-to-the-hub)** | `know-what-is-next-on-quests:quest-records-to-the-hub` | Pure functions rename and reshape: records to a situation, candidates to applications, kept ids to ESOI's. ESOI orders each quest's open steps, the hub's Ask the question that matters most weighs the interruption, and its Understand next focus compares each quest's first step. | [`next_on_quests.py`](next_on_quests.py) | selected | `@hub/understand-next-focus`, `@hub/ask-the-question-that-matters-most`, `@esoi/evolve-python-code` |

## Metrics

- **[Check answers against labels](SPECS.md#metric-for-know-what-is-next-on-a-persons-quests):** The share of written holdings whose situation and applications are what their writer expects; then, over everyone who uses Quest, applications finished over finished and passed over.

## Where to go next

- Up: [quest_ai_runner](../../../../README.md)
- Intent: [Quest Intents](../README.md)
- Repository: [top README](../../../../../README.md)
- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)

*Generated from the CSV files in this folder by `esoi readmes`. Edit the CSV files, not this page.*
