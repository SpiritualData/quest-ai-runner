# Specifications of science

**Science**
*Generated from the CSV files in this folder by `esoi check --write-docs` (or `esoi specs pages`). You may edit the fields below, here on GitHub or in an editor: write each field as `**Name**: text`, a list as bullets, a new specification as a `### new` heading with its fields under the kind it belongs to. A field written by a person carries `[human]` inside its bold name (generated; leave it as it is). Then run `esoi specs apply`, which writes your changes into the CSV files; `esoi check` reports a page with changes not yet applied. Lines that start with `>` are generated and are not read back.*

**Go to**: [Overview of this folder](README.md) · Parent intent: [World](../SPECS.md#world)

## Intent

### science

<!-- esoi-base: name=9d948c73 vision_statement=5995431d implements=ba4f5e73 opportunities=0af1d180 artifacts=25ac2903 disadvantages=59ffa73e advantages=cf5b26e3 description=ab2ba885 solution_coherence=29319137 -->

**Name**: Science

**Vision statement**: What a request needs from beyond the person's own material comes from the world, with its source.

**Implements**: [the-science](../SPECS.md#the-science) (Science)

**Opportunities**: Facts about the world arrive with a source and a strength the person can weigh, which the parent solution leaves aside: a low search spend per correct answer through snippet-first research, a check that a claim is supported by the page it cites, and how an answer is weighed when sources disagree or the model's own memory is the only source.

**Artifacts**:
- [quest_ai_runner/world/tools/web_search/area.py](../tools/web_search/area.py)

**Disadvantages**: No evidence-strength label; a host's research sources are not consulted unless wired as a retrieval source or a tool; general knowledge that passes the check is still stated without a source.

**Advantages**: Built; cheap and fast; unsupported claims are hedged rather than asserted.

**Description**: World questions are answered from the model's knowledge and snippet-first web research, and the answer check flags claims the turn's reads do not support and rewrites them once with their basis.

**Solution coherence**: Science answers what lies beyond a person's own material from public research, with the source shown. Web Search brings in the live web when the research sources do not answer.

> Not filled in (add a line such as `**Solution diagram**: text` to fill one): Solution diagram.

## Solutions

> **Solutions of this intent at a glance** (generated)
>
> - [web-search](#web-search) Chosen now: [Gemini grounded search backend](#web-searchgemini) (it is the one selected).

### web-search

<!-- esoi-base: name=d04fc7d7 tags=98f47878 metric_ids=1b356574 implementations=890a1609 interface_name=7b5a6a6c selected=5d724362 authoritative_metric_id=1b356574 adopts=9e8e75f0 -->

> Chosen now: [Gemini grounded search backend](#web-searchgemini) (it is the one selected).

**Name**: Web Search

**Description**:

**Purpose**:

**Approach**:

**Measures of success**:

**Milestones**:

**Tags**: [{"tag": "private-data", "risk_ids": []}]

**Metric ids**:
- [metric-search-the-web](#metric-search-the-web)

**Implementations**:
- [provider_web_search](#web-searchprovider_web_search) (Model-native search)
- [serper](#web-searchserper) (Pluggable search backends with fallback)
- [brave](#web-searchbrave) (Brave search backend)
- [gemini](#web-searchgemini) (Gemini grounded search backend)
- [provider](#web-searchprovider) (Provider-native search backend)
- [searxng](#web-searchsearxng) (SearXNG search backend)
- [tavily](#web-searchtavily) (Tavily search backend)
- [claude_login](../tools/web_search/SPECS.md#web-searchclaude_login) (Claude Code login search)

**Interface name**: WebSearching;WebResearch;SearchBackend

**Selected**: [gemini](#web-searchgemini) (Gemini grounded search backend)

**Authoritative metric id**: [metric-search-the-web](#metric-search-the-web)

**Adopts**: @hub/web-search

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations**: text`.

> Not filled in (add a line such as `**Out of scope**: text` to fill one): Out of scope, Knowledge, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Problem ids, Ideal ids, Change driver, Delegates to, Specializes.

## Implementations

### web-search:provider_web_search

<!-- esoi-base: solution_id=c3242295 name=332a6ebf description=b8288ae5 advantages=96eb7999 disadvantages=e26442e9 artifacts=16ac9db9 -->

**Solution id**: [web-search](#web-search) (Web Search)

**Name**: Model-native search

**Description**: A retrieval adapter that uses the configured model provider's built-in search tool or grounding, so any runner with a model key can search the web with no extra setup, through the same surface as the dedicated adapter.

**Advantages**: Key-free beyond the model key, so it is the easiest default to switch on.

**Disadvantages**: Search spend and latency are tied to model calls and priced per grounded prompt, results are less controllable than a dedicated search API, and it fails where the provider has no such tool.

**Artifacts**:
- [quest_ai_runner/world/tools/web_search/provider_web_search_adapter.py](../tools/web_search/provider_web_search_adapter.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### web-search:serper

<!-- esoi-base: solution_id=c3242295 name=0b5f7efe description=f0a93b2f advantages=2d0430e3 disadvantages=43141c22 artifacts=8ac55598 -->

**Solution id**: [web-search](#web-search) (Web Search)

**Name**: Pluggable search backends with fallback

**Description**: Several search vendors and a self-hosted option sit behind one small search-backend protocol with an injectable HTTP callable, and a selector picks one or builds a fallback chain from environment settings, with grounded model search as the key-light fallback.

**Advantages**: Swapping or chaining vendors is configuration, outages degrade to the next backend, and offline tests can prove identical handling for every vendor.

**Disadvantages**: Vendors differ in cost and result shape, and only the configured ones have been measured live. The offline payloads are written in each vendor's shape rather than recorded, so they show handling, not relevance. Not measured live: the backend is not configured in the environment.

**Artifacts**:
- [quest_ai_runner/world/tools/web_search/web_search_backends.py](../tools/web_search/web_search_backends.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### web-search:brave

<!-- esoi-base: solution_id=c3242295 name=fea64785 description=da31f682 advantages=38edb810 disadvantages=06906971 artifacts=8ac55598 -->

**Solution id**: [web-search](#web-search) (Web Search)

**Name**: Brave search backend

**Description**: A search backend over the Brave Search API with an injectable HTTP callable.

**Advantages**: Independent index; swapped in or chained by configuration.

**Disadvantages**: Needs an API key and a paid or rate-limited plan. Not measured live: the backend is not configured in the environment.

**Artifacts**:
- [quest_ai_runner/world/tools/web_search/web_search_backends.py](../tools/web_search/web_search_backends.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### web-search:gemini

<!-- esoi-base: solution_id=c3242295 name=917b0576 description=bc94a1db advantages=d8030ba6 disadvantages=0d2287ee artifacts=8ac55598 -->

**Solution id**: [web-search](#web-search) (Web Search)

**Name**: Gemini grounded search backend

**Description**: Searches via Gemini's native Google Search grounding tool (google.genai) with its own client and resolves redirect links to the real source pages.

**Advantages**: Key-light fallback that works whichever provider runs the planner; citations point at the actual page.

**Disadvantages**: Depends on one vendor's grounding tool and on resolving redirects over the network.

**Artifacts**:
- [quest_ai_runner/world/tools/web_search/web_search_backends.py](../tools/web_search/web_search_backends.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### web-search:provider

<!-- esoi-base: solution_id=c3242295 name=f0e5c49d description=d3ff199f advantages=4189f57e disadvantages=0632edd4 artifacts=8ac55598 -->

**Solution id**: [web-search](#web-search) (Web Search)

**Name**: Provider-native search backend

**Description**: Wraps any model provider that exposes a web search method (query, model, max results).

**Advantages**: No separate search vendor or key when the model provider already searches.

**Disadvantages**: Quality and limits are those of the wrapped provider.

**Artifacts**:
- [quest_ai_runner/world/tools/web_search/web_search_backends.py](../tools/web_search/web_search_backends.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### web-search:searxng

<!-- esoi-base: solution_id=c3242295 name=b4a85235 description=50fd8e51 advantages=c4b5631a disadvantages=2d72756d artifacts=8ac55598 -->

**Solution id**: [web-search](#web-search) (Web Search)

**Name**: SearXNG search backend

**Description**: A search backend over a self-hosted SearXNG instance with an injectable HTTP callable.

**Advantages**: No vendor key and full control of the sources.

**Disadvantages**: Needs an instance to run and keep up. Not measured live: the backend is not configured in the environment.

**Artifacts**:
- [quest_ai_runner/world/tools/web_search/web_search_backends.py](../tools/web_search/web_search_backends.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### web-search:tavily

<!-- esoi-base: solution_id=c3242295 name=dd15e51f description=82241ceb advantages=a6ed610e disadvantages=47e2fbf2 artifacts=8ac55598 -->

**Solution id**: [web-search](#web-search) (Web Search)

**Name**: Tavily search backend

**Description**: A search backend over the Tavily API with an injectable HTTP callable.

**Advantages**: Returns extracted content with results; swapped in or chained by configuration.

**Disadvantages**: Needs an API key and a plan. Not measured live: the backend is not configured in the environment.

**Artifacts**:
- [quest_ai_runner/world/tools/web_search/web_search_backends.py](../tools/web_search/web_search_backends.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

## Metrics

### metric-search-the-web

<!-- esoi-base: record=9910a6b1 cascading_conditionals=9ee05a53 cascading_conditionals_when=8d147c51 solution_ids=c3242295 measuring_solution_ids=3fbb6d3b parameters=2f7700d6 command=1b729b05 parent_metric_ids=0aa2928d -->

**Record**: The pass rate, passed cases out of cases run, of each implementation on the same cases, with the recorded cost as the tie-break; each run is one row of the results file pinned to the commit and the cases hash, and the leaderboard compares rows only when the hash matches. Cannot see: The live arm exercises only the backends configured in the environment, and the list price per call is an assumption to confirm with the vendor. The fixture payloads are written in each vendor's response shape, not recorded, so they prove handling, not relevance or freshness.

**Cascading conditionals**:
- idea [kind=idea | scale=default | tier=1]
  - **When**: a new alternative is described: rate its description on the five questions of the scale before it is built
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When**: the fallback_chain offline arm of web_search runs the whole case set with no model call, validating the cases and scorer before any model is paid for
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When**: a single real case runs end to end and is hand-read
- live [real=yes | max-age-days=90 | tier=4]
  - **When**: a person approved the spend under the metric run policy

**Solution ids**:
- [web-search](#web-search) (Web Search)

**Measuring solution ids**:
- [measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)
- [scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)
- [resource-metering](../../self/measuring_methods/SPECS.md#resource-metering)

**Parameters**: {"measurement-harness": "Live run of scripts/web_search_bench.py through the production adapter built from the environment (evaluation/components/web_search_live) over public factual questions, with real backend calls. A case passes when an answer phrase is in the observation the planner would see. Better means: maximise the chance the right passage appears in what the planner sees; minimise search spend per right answer, latency, and tokens added to the prompt. The recorded cost is the tie-break, and rows compare only when the cases hash matches.", "scripted-check": "Invariant arm (evaluation/components/web_search): fixture queries through each backend (serper, brave, tavily, searxng) and the fallback chain prove identical handling offline. The promise is that every backend's response shape is handled the same way and that the chain falls back when a backend fails; the situation that would break a caller is a backend whose payload is handled differently or a failure that is not passed on to the next backend.", "resource-metering": "Latency and tokens added to the prompt are recorded for each case, with search spend at the list price per call; spend per right answer, latency and tokens added are each to be minimised."}

**Command**: esoi run web_search_live --impl web_research; esoi run web_search --impl fallback_chain

**Parent metric ids**:
- [metric-know-the-world](../../../esoi/SPECS.md#metric-know-the-world)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Name**: text` to fill one): Name, Purpose, Limitations, Expiration, Ideal ids.
