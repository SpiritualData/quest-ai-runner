# Science

**Vision statement:** What a request needs from beyond the person's own material comes from the world, with its source.

Breadcrumb: [Top](../../../esoi/README.md) > [World](../README.md) > Science

This sub-intent is an implementation of the solution `the-science` of its parent intent [`world`](../README.md). Opportunities: Facts about the world arrive with a source and a strength the person can weigh, which the parent solution leaves aside: a low search spend per correct answer through snippet-first research, a check that a claim is supported by the page it cites, and how an answer is weighed when sources disagree or the model's own memory is the only source.

## How the solutions fit together

Science answers what lies beyond a person's own material from public research, with the source shown. Web Search brings in the live web when the research sources do not answer.

## One level below

This intent is implemented by the sub-intents and solutions below it; each shows whether it goes deeper.

- Web Search (solution with no page of its own, its implementations are in this intent's specifications)

## Solutions at a glance

| Solution | Handle | Entry call | Selected implementation | Metric |
|---|---|---|---|---|
| Web Search | `web-search` | `quest_ai_runner.run("web-search", 'latest Rust release')` | Gemini grounded search backend (`gemini`) | Right-passage rate and search spend over public factual questions |

### Top implementations of Web Search

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | `web_research` | 100% (10 of 10 cases) | $0.0350 |  |

The one in use is chosen at the deciding stage of the cascade (see the leaderboard), which can differ from the latest run ranked here.

**How it is scored:** Right-passage rate and search spend over public factual questions. Live run of scripts/web_search_bench.py through the production adapter built from the environment (evaluation/components/web_search_live): an answer phrase in the observation the planner would see over public factual questions, real backend calls, latency and tokens added, with search spend at the list price per call.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

## Solutions from a library

- [Web Search](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/world/tools/README.md) (`web-search`): One narrow call: a query in, a response of hits out. Adopted from the library `hub`.

## Metrics and their leaders

- Right-passage rate and search spend over public factual questions (`metric-search-the-web`): Live run of scripts/web_search_bench.py through the production adapter built from the environment (evaluation/components/web_search_live): an answer phrase in the observation the planner would see over public factual questions, real backend calls, latency and tokens added, with search spend at the list price per call. Invariant arm (evaluation/components/web_search): fixture queries through each backend (serper, brave, tavily, searxng) and the fallback chain prove identical handling offline Read in this direction: maximise the chance the right passage appears in what the planner sees; minimise search spend per right answer, latency, and tokens added to the prompt. The live arm exercises only the backends configured in the environment, and the list price per call is an assumption to confirm with the vendor. The fixture payloads are written in each vendor's response shape, not recorded, so they prove handling, not relevance or freshness.: leader `web_research`, 10 of 10 cases

## Where to go next

- Parent intent: [World](../README.md)
- Repository: [top README](../../../README.md)
- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)
- Specifications: [intent.csv](intent.csv), [solutions.csv](solutions.csv), [implementations.csv](implementations.csv), [metrics.csv](metrics.csv)

---

## The full specifications

### Solutions

| Solution | Handle | Selected | Metric |
|---|---|---|---|
| Web Search | `web-search` | Gemini grounded search backend (`gemini`) | Right-passage rate and search spend over public factual questions |

### Implementations

| Implementation | Handle | Where | Sub-intent |
|---|---|---|---|
| Model-native search | `web-search:provider_web_search` | [quest_ai_runner/world/tools/web_search/provider_web_search_adapter.py](../tools/web_search/provider_web_search_adapter.py) |  |
| Pluggable search backends with fallback | `web-search:serper` | [quest_ai_runner/world/tools/web_search/web_search_backends.py](../tools/web_search/web_search_backends.py) |  |
| Brave search backend | `web-search:brave` | [quest_ai_runner/world/tools/web_search/web_search_backends.py](../tools/web_search/web_search_backends.py) |  |
| Gemini grounded search backend | `web-search:gemini` | [quest_ai_runner/world/tools/web_search/web_search_backends.py](../tools/web_search/web_search_backends.py) |  |
| Provider-native search backend | `web-search:provider` | [quest_ai_runner/world/tools/web_search/web_search_backends.py](../tools/web_search/web_search_backends.py) |  |
| SearXNG search backend | `web-search:searxng` | [quest_ai_runner/world/tools/web_search/web_search_backends.py](../tools/web_search/web_search_backends.py) |  |
| Tavily search backend | `web-search:tavily` | [quest_ai_runner/world/tools/web_search/web_search_backends.py](../tools/web_search/web_search_backends.py) |  |

### Metrics

- Right-passage rate and search spend over public factual questions (`metric-search-the-web`): Live run of scripts/web_search_bench.py through the production adapter built from the environment (evaluation/components/web_search_live): an answer phrase in the observation the planner would see over public factual questions, real backend calls, latency and tokens added, with search spend at the list price per call. Invariant arm (evaluation/components/web_search): fixture queries through each backend (serper, brave, tavily, searxng) and the fallback chain prove identical handling offline Read in this direction: maximise the chance the right passage appears in what the planner sees; minimise search spend per right answer, latency, and tokens added to the prompt. The live arm exercises only the backends configured in the environment, and the list price per call is an assumption to confirm with the vendor. The fixture payloads are written in each vendor's response shape, not recorded, so they prove handling, not relevance or freshness.; `esoi run web_search_live --impl web_research; esoi run web_search --impl fallback_chain`


*Generated from the CSV files beside this page by `esoi readmes`. Edit the CSV files, not this page.*
