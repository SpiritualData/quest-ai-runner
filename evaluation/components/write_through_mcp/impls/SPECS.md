# Specifications of impls

*Generated from the CSV files in this folder by `esoi check --write-docs` (or `esoi specs pages`). You may edit the fields below, here on GitHub or in an editor: write each field as `**Name**: text`, a list as bullets, a new specification as a `### new` heading with its fields under the kind it belongs to. A field written by a person carries `[human]` inside its bold name (generated; leave it as it is). Then run `esoi specs apply`, which writes your changes into the CSV files; `esoi check` reports a page with changes not yet applied. Lines that start with `>` are generated and are not read back.*

**Go to**: [Overview of this folder](README.md) · Part of intent: [Quest AI Runner](../../../../esoi/SPECS.md#quest-ai-runner)

## Implementations

### quest-change-executor:allowlist_writer

<!-- esoi-base: name=48391b10 description=5f93e50b advantages=f6dedad3 disadvantages=2f17c8b6 artifacts=3d7aecb8 solution_id=f8318473 uses_solution_ids=61eb08a5 -->

**Name:** Fake-Client Allowlist Check

**Description:** Runs the production writer against a fake client at the process edge to check listing, exact tool and arguments once, aliased and bare names, refusals with zero calls, server error and dead connection.

**Advantages:** Offline, fast and precise about what reached the client.

**Disadvantages:** A fake client cannot show how real servers behave, so protocol quirks are untested.

**Artifacts:**
- [evaluation/components/write_through_mcp/impls/allowlist_writer.py](allowlist_writer.py)

**Solution id:** [quest-change-executor](../../../../quest_ai_runner/world/tools/SPECS.md#quest-change-executor) (Change a quest as asked, once)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.
