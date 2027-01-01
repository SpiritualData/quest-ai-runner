# web_search

Breadcrumb: [Top](../../../../esoi/README.md) > [World](../../README.md) > [Tools](../README.md) > web_search

Part of [Tools](../README.md)

## Definitions

- **Hub** ([defined in Quest AI Runner](../../../../esoi/README.md)): The AI Hub of Hubs, the shared library that does the thinking any product could use: choosing what to read, planning, calling AI models, checking the work and learning from corrections.
- **Quest** ([defined in Quest AI Runner](../../../../esoi/README.md)): The app where a person keeps what they are working toward, with its goals, habits, notes and tasks.
- **A quest** ([defined in Quest AI Runner](../../../../esoi/README.md)): One thing a person is working toward in Quest, with everything recorded about it.
- **Representative** ([defined in Quest AI Runner](../../../../esoi/README.md)): The AI character that answers for a person or a team in Quest.

### Top implementations of Search the web

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | `web_research` | 100% (20 of 20 in 2 runs of 10 cases) | $0.0350 |  |

**How it is scored:** **[Measure implementations on real cases](../../science/SPECS.md#metric-for-search-the-web)**. The pass rate, passed cases out of cases run, of each implementation on the same cases, with the recorded cost as the tie-break; each run is one row of the results file pinned to the commit and the cases hash, and the leaderboard compares rows only when the hash matches.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

## Implementations

| Implementation | Handle | Purpose | Code | Selected | Depends on |
|---|---|---|---|---|---|
| **[Claude Code Login Search](SPECS.md#search-the-webclaude_login)** | `search-the-web:claude_login` | The hub's keyless search through the Claude Code login: one headless Claude call allowed only the CLI's own web search tool. Chosen by name (QAR_WEB_SEARCH_BACKEND=claude_login), by the hub loop when the lane has no search backend, and by the orchestrator's own wiring when no backend is configured and the Claude Code binary is present (a plain install keeps the live web). | [`web_search_backends.py`](web_search_backends.py) | selected | `@esoi/evolve-python-code` |

## Where to go next

- Up: [quest_ai_runner](../../../README.md)
- Intent: [Tools](../README.md)
- Repository: [top README](../../../../README.md)
- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)

*Generated from the CSV files in this folder by `esoi readmes`. Edit the CSV files, not this page.*
