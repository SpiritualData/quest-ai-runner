# Specifications of impls

*Generated from the CSV files in this folder by `esoi check --write-docs` (or `esoi specs pages`). You may edit the fields below, here on GitHub or in an editor: write each field as `**Name**: text`, a list as bullets, a new specification as a `### new` heading with its fields under the kind it belongs to. A field written by a person carries `[human]` inside its bold name (generated; leave it as it is). Then run `esoi specs apply`, which writes your changes into the CSV files; `esoi check` reports a page with changes not yet applied. Lines that start with `>` are generated and are not read back.*

**Go to**: [Overview of this folder](README.md) · Part of intent: [Quest AI Runner](../../../../esoi/SPECS.md#quest-ai-runner)

## Implementations

### write-in-names:readable_guard

<!-- esoi-base: name=571d4581 description=b7e90492 advantages=9288ee6e disadvantages=8da2fad5 artifacts=16032912 solution_id=4e2c225d uses_solution_ids=61eb08a5 -->

**Name:** Id and Machine-Header Refusal

**Description:** Runs the production check that the outward write tools call on each text a write would send, and reports whether the write is refused and which ids or header labels it named.

**Advantages:** Offline and exact, on the same code the tools run, and the writer is told which strings to replace.

**Disadvantages:** Covers the id shapes and header labels written down only; a new id prefix or header label needs a case and a pattern.

**Artifacts:**
- [evaluation/components/write_in_names/impls/readable_guard.py](readable_guard.py)

**Solution id:** [write-in-names](../../../../quest_ai_runner/world/tools/SPECS.md#write-in-names) (Write in names)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.
