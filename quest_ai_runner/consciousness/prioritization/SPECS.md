# Specifications of prioritization

*Generated from the CSV files in this folder by `esoi check --write-docs` (or `esoi specs pages`). You may edit the fields below, here on GitHub or in an editor: write each field as `**Name**: text`, a list as bullets, a new specification as a `### new` heading with its fields under the kind it belongs to. A field written by a person carries `[human]` inside its bold name (generated; leave it as it is). Then run `esoi specs apply`, which writes your changes into the CSV files; `esoi check` reports a page with changes not yet applied. Lines that start with `>` are generated and are not read back.*

**Go to**: [Overview of this folder](README.md) · Part of intent: [Quest Consciousness](../SPECS.md#consciousness)

## Implementations

### prioritize-what-competes-for-attention:quest_ordering

<!-- esoi-base: name=ff46d523 description=5666cf8e advantages=28e6509b disadvantages=9a8fc100 artifacts=406f09ec solution_id=42d140ba uses_solution_ids=61eb08a5 -->

**Name:** Quest Ordering

**Description:** Composes the hub's stated_fields arm (called through hubofhubs.api) and overrides only Quest's own rules. Everything generic is the hub's: what the person stated, a blocked item after the unblocked, the deadline, the age of an ask, people waiting, what answering an ask or reaching a milestone frees, effort, met milestones and the batch limit. What Quest adds, handed to the hub in the fields it reads: a person's rank map with the creator's legacy rank counting only for the creator, open asks before goals before ideas for the work to start, the shorter goal horizon before the deadline, completed goals after open ones, a goal the AI rep handles after the person's own, undated asks put to the person newest first, a metric measured longest ago first. It orders the three subjects of the hub (work, asks, goals) and three goal levels: solution milestones, a quest's period goals and the day's goals, which are tasks. Scheduling a day has no rule or case in Quest yet and is not ordered here. One to one: a period goal is the milestone of the solution it is for, linked by Quest's spec_solution_id (a goal's spec_metric_id and metric_target_value are optional), and is ordered as that milestone, with no ranking of its own.

**Advantages:** Passes every foundation case of the hub and reproduces every rule Quest writes down in its own code and tests, free and repeatable; a change to the hub's generic rules reaches Quest without a copy.

**Disadvantages:** Quest's horizon, completed and rep-handled marks are folded with the person's rank into the one rank the hub reads, so a blocked goal still comes after an unblocked one, completed or not, as in the hub.

**Artifacts:**
- [quest_ai_runner/consciousness/prioritization/quest_ordering.py](quest_ordering.py)

**Solution id:** [prioritize-what-competes-for-attention](../SPECS.md#prioritize-what-competes-for-attention) (Prioritize what competes for attention)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.
