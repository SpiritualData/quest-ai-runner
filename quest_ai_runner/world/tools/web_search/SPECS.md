# Specifications of web_search

*Generated from the CSV files in this folder by `esoi check --write-docs` (or `esoi specs pages`). You may edit the fields below, here on GitHub or in an editor: write each field as `**Name**: text`, a list as bullets, a new specification as a `### new` heading with its fields under the kind it belongs to. A field written by a person carries `[human]` inside its bold name (generated; leave it as it is). Then run `esoi specs apply`, which writes your changes into the CSV files; `esoi check` reports a page with changes not yet applied. Lines that start with `>` are generated and are not read back.*

**Go to**: [Overview of this folder](README.md) · Part of intent: [Tools](../SPECS.md#tools)

## Implementations

### search-the-web:claude_login

<!-- esoi-base: name=97963f00 description=5b5f68e9 advantages=a040cb8c disadvantages=23ce8e99 artifacts=8ac55598 solution_id=a95d326d uses_solution_ids=61eb08a5 -->

**Name:** Claude Code Login Search

**Description:** The hub's keyless search through the Claude Code login: one headless Claude call allowed only the CLI's own web search tool. Chosen by name (QAR_WEB_SEARCH_BACKEND=claude_login), by the hub loop when the lane has no search backend, and by the orchestrator's own wiring when no backend is configured and the Claude Code binary is present (a plain install keeps the live web).

**Advantages:** No search key: it uses the login the lane already holds.

**Disadvantages:** One agent process per search, slower than a search API; links are the model's transcription of the tool's results; subject to the login's usage limits; every search is a model call.

**Artifacts:**
- [quest_ai_runner/world/tools/web_search/web_search_backends.py](web_search_backends.py)

**Solution id:** [search-the-web](../../science/SPECS.md#search-the-web) (Search the web)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.
