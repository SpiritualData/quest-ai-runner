# Specifications of feedback_learning

*Generated from the CSV files in this folder by `esoi check --write-docs` (or `esoi specs pages`). You may edit the fields below, here on GitHub or in an editor: write each field as `**Name**: text`, a list as bullets, a new specification as a `### new` heading with its fields under the kind it belongs to. A field written by a person carries `[human]` inside its bold name (generated; leave it as it is). Then run `esoi specs apply`, which writes your changes into the CSV files; `esoi check` reports a page with changes not yet applied. Lines that start with `>` are generated and are not read back.*

**Go to**: [Overview of this folder](README.md) · Part of intent: [Quest Consciousness](../SPECS.md#consciousness)

## Solutions

### learn-from-feedback

<!-- esoi-base: name=7d5a12a1 outputs=808ef033 metric_ids=9f0a2103 implementations=fe14010b interface_name=6945bf1a selected=fe14010b authoritative_metric_id=9f0a2103 adopts=61d2c5df -->

> Chosen now: [File-Backed Feedback Ledger](#learn-from-feedbackledger) (it is the one selected).

**Name:** Learn from feedback

**Approach:**

**Purpose:**

**Description:**

**Measures of success:**

**Milestones:**

**Outputs:** standing_guidance (the corrections a person made, kept as standing guidance)

**Metric ids:**
- [metric-store-feedback](../../intelligence/higher_mind/objectives/SPECS.md#metric-for-learn-from-feedback)

**Implementations:**
- [ledger](#learn-from-feedbackledger) (File-Backed Feedback Ledger)

**Interface name:** FeedbackKeeping

**Selected:** [ledger](#learn-from-feedbackledger) (File-Backed Feedback Ledger)

**Authoritative metric id:** [metric-store-feedback](../../intelligence/higher_mind/objectives/SPECS.md#metric-for-learn-from-feedback)

**Adopts:** @hub/learn-from-feedback

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Out of scope:** text` to fill one): Out of scope, Knowledge, Tags, Parameters, Inputs, Effects, Usage notes, Application question, Specializes, Problem ids, Ideal ids.

## Implementations

### learn-from-feedback:ledger

<!-- esoi-base: name=83e70e47 description=d90557ea advantages=7873497a disadvantages=7cb0b4b5 artifacts=b32ce7ea solution_id=3921d114 uses_solution_ids=61eb08a5 -->

**Name:** File-Backed Feedback Ledger

**Description:** Keeps every tracked item in one small JSON document beside the lane's state, locked across threads and processes and written atomically, with a state machine of open, in progress, partially applied, needs reapplying and done. It exposes a two-method store seam so another store can replace the file, and offers standing rules to a guidance writer. The class is the hub's (learn-from-feedback:ledger); here it is measured with Quest's guidance cards.

**Advantages:** Needs no database, survives restarts, keeps the person's words intact, and the vocabulary and state machine are shared by any store behind the seam. Selected because: fixed in code

**Disadvantages:** Whole-document read and replace does not scale to very large histories, and the file is single-host. Correctness of status rests on the run reporting its disposition honestly.

**Artifacts:**
- [quest_ai_runner/consciousness/feedback_learning/interface.py](interface.py)
- [evaluation/components/feedback_loop/impls/ledger_guidance.py](../../../evaluation/components/feedback_loop/impls/ledger_guidance.py)

**Solution id:** [learn-from-feedback](#learn-from-feedback) (Learn from feedback)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.
