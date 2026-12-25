# Specifications of impls

*Generated from the CSV files in this folder by `esoi check --write-docs` (or `esoi specs pages`). You may edit the fields below, here on GitHub or in an editor: write each field as `**Name**: text`, a list as bullets, a new specification as a `### new` heading with its fields under the kind it belongs to. A field written by a person carries `[human]` inside its bold name (generated; leave it as it is). Then run `esoi specs apply`, which writes your changes into the CSV files; `esoi check` reports a page with changes not yet applied. Lines that start with `>` are generated and are not read back.*

**Go to**: [Overview of this folder](README.md) · Part of intent: [Quest AI Runner](../../../../esoi/SPECS.md#quest-ai-runner)

## Implementations

### bring-in-public-science:memory_only

<!-- esoi-base: name=19f884fd description=ef51141d advantages=9757cf7c disadvantages=bee7e225 artifacts=4b1e1eca solution_id=70777f15 uses_solution_ids=61eb08a5 -->

**Name:** Memory Only, No Research (Floor)

**Description:** States the claim the case labels from what the model remembers, with no source and no retrieved page, whether or not any page supports it.

**Advantages:** No cost and no model call; marks what an answer that cites a source must beat.

**Disadvantages:** Cites nothing, so a claim cannot be weighed, and it says nothing about how strong the evidence is.

**Artifacts:**
- [evaluation/components/know_the_world/impls/memory_only.py](memory_only.py)

**Solution id:** [bring-in-public-science](../../../../quest_ai_runner/world/SPECS.md#bring-in-public-science) (Bring in public science)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.
