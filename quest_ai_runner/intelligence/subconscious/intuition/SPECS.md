# Specifications of intuition

*Generated from the CSV files in this folder by `esoi check --write-docs` (or `esoi specs pages`). You may edit the fields below, here on GitHub or in an editor: write each field as `**Name**: text`, a list as bullets, a new specification as a `### new` heading with its fields under the kind it belongs to. A field written by a person carries `[human]` inside its bold name (generated; leave it as it is). Then run `esoi specs apply`, which writes your changes into the CSV files; `esoi check` reports a page with changes not yet applied. Lines that start with `>` are generated and are not read back.*

**Go to**: [Overview of this folder](README.md) · Part of intent: [Subconscious](../SPECS.md#subconscious)

## Implementations

### surface-useful-information-unasked:file

<!-- esoi-base: name=2f3fb47a description=7209171e advantages=ec69830f disadvantages=82944a80 artifacts=2e50cbf6 solution_id=9a33735c uses_solution_ids=61eb08a5 -->

**Name:** Atomic File Prediction Store

**Description:** Keeps one JSON file per scope, written atomically, plus an append-only outcome log, drops expired predictions on load and swallows storage errors so a failure never reaches a turn.

**Advantages:** Durable across restarts and isolated per scope, with no external service. Selected because: fixed in code

**Disadvantages:** Single-host files do not share across machines and need cleanup of old scope files; best-effort swallowing can hide a failing disk.

**Artifacts:**
- [quest_ai_runner/intelligence/subconscious/intuition/anticipation_store.py](anticipation_store.py)

**Solution id:** [surface-useful-information-unasked](../SPECS.md#surface-useful-information-unasked) (Surface useful information unasked)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.
