# Specifications of impls

*Generated from the CSV files in this folder by `esoi check --write-docs` (or `esoi specs pages`). You may edit the fields below, here on GitHub or in an editor: write each field as `**Name**: text`, a list as bullets, a new specification as a `### new` heading with its fields under the kind it belongs to. A field written by a person carries `[human]` inside its bold name (generated; leave it as it is). Then run `esoi specs apply`, which writes your changes into the CSV files; `esoi check` reports a page with changes not yet applied. Lines that start with `>` are generated and are not read back.*

**Go to**: [Overview of this folder](README.md) · Part of intent: [Quest AI Runner](../../../../esoi/SPECS.md#quest-ai-runner)

## Implementations

### edit-files-as-asked:bounded_writer

<!-- esoi-base: name=f30bc072 description=849657b6 advantages=0cadfffc disadvantages=6f36fd12 artifacts=01be3041 solution_id=ce8b3228 uses_solution_ids=61eb08a5 -->

**Name:** Scratch-Tree Boundary Check

**Description:** Drives the production writer on temporary trees with an outside file as a sentinel, and observes whether the write succeeded, whether the outside stayed intact, the final content and whether a backup was kept.

**Advantages:** Offline and exact, proving the boundary with real file operations and no mocks beyond the directories.

**Disadvantages:** Covers the cases written down only, and does not test concurrency or very large trees.

**Artifacts:**
- [evaluation/components/write_files/impls/bounded_writer.py](bounded_writer.py)

**Solution id:** [edit-files-as-asked](../../../../quest_ai_runner/world/tools/SPECS.md#edit-files-as-asked) (Edit files as asked)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.
