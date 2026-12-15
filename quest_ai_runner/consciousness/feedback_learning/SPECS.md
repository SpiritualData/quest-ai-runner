# Specifications of feedback_learning

*Generated from the CSV files in this folder by `esoi check --write-docs` (or `esoi specs pages`). You may edit the fields below, here on GitHub or in an editor: write each field as `**Name**: text`, a list as bullets, a new specification as a `### new` heading with its fields under the kind it belongs to. A field written by a person carries `[human]` inside its bold name (generated; leave it as it is). Then run `esoi specs apply`, which writes your changes into the CSV files; `esoi check` reports a page with changes not yet applied. Lines that start with `>` are generated and are not read back.*

**Go to**: [Overview of this folder](README.md) · Part of intent: [Quest Consciousness](../SPECS.md#consciousness)

## Solutions

### feedback-learning

<!-- esoi-base: name=afb1eb2e outputs=782c9646 metric_ids=9f0a2103 implementations=fe14010b interface_name=a3305170 selected=fe14010b authoritative_metric_id=9f0a2103 adopts=08c6d1d7 -->

> Chosen now: [File-backed feedback ledger](#feedback-learningledger) (it is the one selected).

**Name**: Feedback Learning

**Description**:

**Purpose**:

**Approach**:

**Measures of success**:

**Milestones**:

**Outputs**: The corrections a person made, kept as standing guidance.

**Metric ids**:
- [metric-store-feedback](../../intelligence/higher_mind/objectives/SPECS.md#metric-store-feedback) (Correction carry-through over the feedback-loop cases)

**Implementations**:
- [ledger](#feedback-learningledger) (File-backed feedback ledger)

**Interface name**: FeedbackKeeping;FeedbackStore

**Selected**: [ledger](#feedback-learningledger) (File-backed feedback ledger)

**Authoritative metric id**: [metric-store-feedback](../../intelligence/higher_mind/objectives/SPECS.md#metric-store-feedback) (Correction carry-through over the feedback-loop cases)

**Adopts**: @hub/feedback-learning

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations**: text`.

> Not filled in (add a line such as `**Out of scope**: text` to fill one): Out of scope, Research question, Knowledge, Tags, Parameters, Inputs, Effects, Usage notes, Application question, Application answer, Problem ids, Ideal ids, Certainty, Change driver, Delegates to, Specializes.

## Implementations

### feedback-learning:ledger

<!-- esoi-base: solution_id=8b266870 name=1cb66c26 description=d579f04b advantages=7873497a disadvantages=7cb0b4b5 artifacts=f3e3f099 -->

**Solution id**: [feedback-learning](#feedback-learning) (Feedback Learning)

**Name**: File-backed feedback ledger

**Description**: Keeps every tracked item in one small JSON document beside the lane's state, locked across threads and processes and written atomically, with a state machine of open, in progress, partially applied, needs reapplying and done. It exposes a two-method store seam so another store can replace the file, and offers standing rules to a guidance writer.

**Advantages**: Needs no database, survives restarts, keeps the person's words intact, and the vocabulary and state machine are shared by any store behind the seam. Selected because: fixed in code

**Disadvantages**: Whole-document read and replace does not scale to very large histories, and the file is single-host. Correctness of status rests on the run reporting its disposition honestly.

**Artifacts**:
- [quest_ai_runner/consciousness/feedback_learning/feedback_ledger.py](feedback_ledger.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.
