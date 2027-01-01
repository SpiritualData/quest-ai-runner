# Science

**Vision statement:** What a request needs from beyond the person's own material comes from the world, with its source.

Breadcrumb: [Top](../../../esoi/README.md) > [World](../README.md) > Science

This sub-intent is an implementation of the solution `bring-in-public-science` of its parent intent [`world`](../README.md).

**Opportunities:** Facts about the world arrive with a source and a strength the person can weigh, which the parent solution leaves aside: a low search spend per correct answer through snippet-first research, a check that a claim is supported by the page it cites, and how an answer is weighed when sources disagree or the model's own memory is the only source.

**Description:** World questions are answered from the model's knowledge and snippet-first web research, and the answer check flags claims the turn's reads do not support and rewrites them once with their basis.

**Advantages:** Built; cheap and fast; unsupported claims are hedged rather than asserted.

**Disadvantages:** No evidence-strength label; a host's research sources are not consulted unless wired as a retrieval source or a tool; general knowledge that passes the check is still stated without a source.

**Artifacts:** [quest_ai_runner/world/tools/web_search/area.py](../tools/web_search/area.py)

## How the solutions fit together

Science answers what lies beyond a person's own material from public research, with the source shown. Web Search brings in the live web when the research sources do not answer.

## Definitions

- **Hub** ([defined in Quest AI Runner](../../../esoi/README.md)): The AI Hub of Hubs, the shared library that does the thinking any product could use: choosing what to read, planning, calling AI models, checking the work and learning from corrections.
- **Quest** ([defined in Quest AI Runner](../../../esoi/README.md)): The app where a person keeps what they are working toward, with its goals, habits, notes and tasks.
- **A quest** ([defined in Quest AI Runner](../../../esoi/README.md)): One thing a person is working toward in Quest, with everything recorded about it.
- **Representative** ([defined in Quest AI Runner](../../../esoi/README.md)): The AI character that answers for a person or a team in Quest.

## Code view

Each solution as a function call: inputs by position, parameters by name, outputs on the left.

```python
search_the_web()
```

## Solutions

### [Search the web](SPECS.md#search-the-web) ([`search-the-web`](SPECS.md#search-the-web))

- **Uses:** `@esoi/evolve-python-code`
- **Used by:** [Bring in public science](../SPECS.md#bring-in-public-science)
- **Entry call:** `quest_ai_runner.run("search-the-web", 'latest Rust release')`
- **Selected implementation:** **[Claude Code Login Search](../tools/web_search/SPECS.md#search-the-webclaude_login):** The hub's keyless search through the Claude Code login: one headless Claude call allowed only the CLI's own web search tool. Chosen by name (QAR_WEB_SEARCH_BACKEND=claude_login), by the hub loop when the lane has no search backend, and by the orchestrator's own wiring when no backend is configured and the Claude Code binary is present (a plain install keeps the live web).
- **Metric:** **[Measure implementations on real cases](SPECS.md#metric-for-search-the-web):** The pass rate, passed cases out of cases run, of each implementation on the same cases, with the recorded cost as the tie-break; each run is one row of the results file pinned to the commit and the cases hash, and the leaderboard compares rows only when the hash matches. Cannot see: The live arm exercises only the backends configured in the environment, and the list price per call is an assumption to confirm with the vendor. The fixture payloads are written in each vendor's response shape, not recorded, so they prove handling, not relevance or freshness.
  - **Formula:** [(measurement-harness, 0.3333), (scripted-check, 0.3333), (resource-metering, 0.3333)]
  - **Measured by:**
    - **[measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)**
    - **[resource-metering](../../self/measuring_methods/SPECS.md#resource-metering)**

#### Top implementations of Search the web

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | `web_research` | 100% (20 of 20 in 2 runs of 10 cases) | $0.0350 |  |

**How it is scored:** **[Measure implementations on real cases](SPECS.md#metric-for-search-the-web)**. The pass rate, passed cases out of cases run, of each implementation on the same cases, with the recorded cost as the tie-break; each run is one row of the results file pinned to the commit and the cases hash, and the leaderboard compares rows only when the hash matches.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

## One level below

This intent is implemented by the sub-intents and solutions below it; each shows whether it goes deeper. A link to SPECS.md goes to a solution with no page of its own: its full specification, with its implementations, is there.

- **[Search the web](SPECS.md#search-the-web)**

## Solutions from a library

- [Search the web](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/world/tools/README.md) (`search-the-web`): One narrow call: a query in, a response of hits out. Adopted from the library `hub`.

## Specification files

- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)
- Specifications: [intent.csv](intent.csv), [solutions.csv](solutions.csv), [implementations.csv](implementations.csv), [metrics.csv](metrics.csv)

*Generated from the CSV files beside this page by `esoi readmes`. Edit the CSV files, not this page.*
