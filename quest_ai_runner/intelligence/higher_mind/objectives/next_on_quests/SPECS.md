# Specifications of next_on_quests

*Generated from the CSV files in this folder by `esoi check --write-docs` (or `esoi specs pages`). You may edit the fields below, here on GitHub or in an editor: write each field as `**Name**: text`, a list as bullets, a new specification as a `### new` heading with its fields under the kind it belongs to. A field written by a person carries `[human]` inside its bold name (generated; leave it as it is). Then run `esoi specs apply`, which writes your changes into the CSV files; `esoi check` reports a page with changes not yet applied. Lines that start with `>` are generated and are not read back.*

**Go to**: [Overview of this folder](README.md) · Part of intent: [Quest Intents](../SPECS.md#objectives)

## Solutions

### know-what-is-next-on-quests

<!-- esoi-base: name=ad7374bf approach=7d2cf4c3 purpose=9bfb21b9 description=3feab04b out_of_scope=481ece56 measures_of_success=5a1c20bb milestones=6ea07e4e inputs=7c9d8370 outputs=cb2733a7 effects=b4c092bb usage_notes=7d941186 problem_ids=80e7ac7e ideal_ids=d32f9327 metric_ids=84fbc82e implementations=99fed518 interface_name=4c76b447 selected=99fed518 authoritative_metric_id=84fbc82e -->

> Chosen now: [Quest Records to the Hub](#know-what-is-next-on-questsquest-records-to-the-hub) (it is the one selected).

**Name:** Know what is next on a person's quests

**Approach:** State what Quest holds in the plain terms of Understand next focus, and say its answer in Quest's words.

**Purpose:** Give a person on Quest the same answer to what is next that anyone applying ESOI gets, from everything their quests already hold.

**Description:** A quest is an intent, its strategies are solutions, its goals are planned work, and My integrated self holds the solutions no quest carries out yet. This says so once: it turns the records the host read into a situation, hands them to the hub, and turns the candidates back into applications a person can open, each with its question, what is held for it, what it waits on and, for a gap in the specification, the finding the review page draws. What a person passed over keeps its meaning under the ids Quest gives.

**Out of scope:** What could come next and its order (ESOI), whether it is worth interrupting for (the hub), reading and writing the database (the host).

**Measures of success:** Every record that bears on what is next reaches ESOI with its meaning, and every candidate opens the right thing on Quest.

**Milestones:**
1. Its cases pass: every kind of record and candidate is mapped, with no database.
2. Thirty people finish more than half of the applications offered to them.

**Inputs:**
- holdings (what Quest holds for the person: quests in their order with solutions, uses of solutions, goals and gaps, and My integrated self)
- history (what the person did with what was offered before)

**Outputs:**
- priority (what everything is ordered for)
- applications (every one, in order)
- next (the one that asks for attention now, if any)
- quiet (why nothing asks)

**Effects:** None: the host keeps the history that `learned` returns.

**Usage notes:** `quest_ai_runner.run(QuestNext).next(holdings, history)`. The shape of `holdings` is in quest_situation.py.

**Problem ids:**
- [prob-next-step-not-known-across-quests](../SPECS.md#prob-next-step-not-known-across-quests) (Next Step Not Visible)
- [prob-shared-intelligence-kept-in-the-product](../../../../SPECS.md#prob-shared-intelligence-kept-in-the-product) (Shared intelligence kept in the product)

**Ideal ids:**
- [ideal-thin-product-layer](../../../../SPECS.md#ideal-thin-product-layer) (Focused product)

**Metric ids:**
- [metric-know-what-is-next-on-quests](#metric-for-know-what-is-next-on-a-persons-quests)

**Implementations:**
- [quest-records-to-the-hub](#know-what-is-next-on-questsquest-records-to-the-hub) (Quest Records to the Hub)

**Interface name:** QuestNext

**Selected:** [quest-records-to-the-hub](#know-what-is-next-on-questsquest-records-to-the-hub) (Quest Records to the Hub)

**Authoritative metric id:** [metric-know-what-is-next-on-quests](#metric-for-know-what-is-next-on-a-persons-quests)

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Knowledge:** text` to fill one): Knowledge, Tags, Parameters, Application question, Specializes, Adopts.

## Implementations

### know-what-is-next-on-quests:quest-records-to-the-hub

<!-- esoi-base: name=5c948398 description=f206bfb1 advantages=87093c7e disadvantages=ef5b5075 artifacts=f706c05a solution_id=54896a40 uses_solution_ids=f2dc29ff -->

**Name:** Quest Records to the Hub

**Description:** Pure functions rename and reshape: records to a situation, candidates to applications, kept ids to ESOI's. ESOI orders each quest's open steps, the hub's Ask the question that matters most weighs the interruption, and its Understand next focus compares each quest's first step.

**Advantages:** No rule about what comes next is written for Quest, so it can't drift from ESOI. It is tested with plain records and no database.

**Disadvantages:** The host has to read every record first, whether or not it turns out to matter. A gap that needs a model to see is known only when the host hands the match over.

**Artifacts:**
- [quest_ai_runner/intelligence/higher_mind/objectives/next_on_quests/next_on_quests.py](next_on_quests.py)
- [quest_ai_runner/intelligence/higher_mind/objectives/next_on_quests/quest_situation.py](quest_situation.py)

**Solution id:** [know-what-is-next-on-quests](#know-what-is-next-on-quests) (Know what is next on a person's quests)

**Uses solution ids:**
- @hub/understand-next-focus
- @hub/ask-the-question-that-matters-most
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.

## Metrics

### Metric for Know what is next on a person's quests

<!-- esoi-base: purpose=4c2102d0 cascading_conditionals=86cc58e0 formula=6d3b68c5 cascading_conditionals_when=e8c96a46 solution_ids=54896a40 measuring_solution_ids=06a1716c -->

**Metric id:** metric-know-what-is-next-on-quests · **Measures:** [know-what-is-next-on-quests](#know-what-is-next-on-quests)

**Formula:** [(labelled-answer-check, 1)]

> **Measured by:**
>
> - **labelled-answer-check** ([labelled-answer-check](../../../../self/measuring_methods/SPECS.md#labelled-answer-check))

**Purpose:** The share of written holdings whose situation and applications are what their writer expects; then, over everyone who uses Quest, applications finished over finished and passed over.

**Cascading conditionals:**
- free [sample=full | real=no | gate=all-pass | tier=2]
  - **When:** any change to the mapping: tests/test_next_on_quests.py, no model and no database
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When:** one person's real quests are mapped and what is offered is read by hand
- people [sample=sample:30 | real=yes | min-pass-rate=0.5 | tier=4]
  - **When:** thirty people have finished or passed over what was offered

**Solution ids:**
- [know-what-is-next-on-quests](#know-what-is-next-on-quests) (Know what is next on a person's quests)

**Measuring solution ids:**
- [labelled-answer-check](../../../../self/measuring_methods/SPECS.md#labelled-answer-check)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Expiration, Parameters, Ideal ids, Command, Parent metric ids.
