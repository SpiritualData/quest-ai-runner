# Specifications of intent_evolution

*Generated from the CSV files in this folder by `esoi check --write-docs` (or `esoi specs pages`). You may edit the fields below, here on GitHub or in an editor: write each field as `**Name**: text`, a list as bullets, a new specification as a `### new` heading with its fields under the kind it belongs to. A field written by a person carries `[human]` inside its bold name (generated; leave it as it is). Then run `esoi specs apply`, which writes your changes into the CSV files; `esoi check` reports a page with changes not yet applied. Lines that start with `>` are generated and are not read back.*

**Go to**: [Overview of this folder](README.md) · Part of intent: [Quest Consciousness](../SPECS.md#consciousness)

## Implementations

### intent-evolution:history_floor

<!-- esoi-base: name=0cc3377b description=d334a5c1 advantages=72e82774 disadvantages=24257b23 artifacts=051e7917 solution_id=3bf4ba80 uses_solution_ids=61eb08a5 -->

**Name:** History Floor

**Description:** Reads only the quest it is handed and asks no model: no intents or an experiment already running means no suggestion; otherwise a past history entry that worked is offered again with the metric it was checked by; otherwise one small experiment on the first intent, checked by the quest's first metric.

**Advantages:** Free and deterministic, so it is the floor every model-backed arm has to beat on the same Quest cases, and it never nags a person whose experiment is running.

**Disadvantages:** It does not judge whether what worked before still fits, and the experiment text is one fixed shape, so it cannot say which option is most likely to work.

**Artifacts:**
- [quest_ai_runner/consciousness/intent_evolution/history_floor.py](history_floor.py)

**Solution id:** [intent-evolution](../SPECS.md#intent-evolution) (Help users discover what works for their intents)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.
