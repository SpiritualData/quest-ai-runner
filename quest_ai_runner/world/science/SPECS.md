# Specifications of science

**Science**
*Generated from the CSV files in this folder by `esoi check --write-docs` (or `esoi specs pages`). You may edit the fields below, here on GitHub or in an editor: write each field as `**Name**: text`, a list as bullets, a new specification as a `### new` heading with its fields under the kind it belongs to. A field written by a person carries `[human]` inside its bold name (generated; leave it as it is). Then run `esoi specs apply`, which writes your changes into the CSV files; `esoi check` reports a page with changes not yet applied. Lines that start with `>` are generated and are not read back.*

**Go to**: [Overview of this folder](README.md) · Parent intent: [World](../SPECS.md#world)

## Intent

### science

<!-- esoi-base: name=9d948c73 vision_statement=5995431d opportunities=0af1d180 solution_coherence=29319137 implements=70777f15 artifacts=25ac2903 disadvantages=59ffa73e advantages=cf5b26e3 description=ab2ba885 -->

**Name:** Science

**Vision statement:** What a request needs from beyond the person's own material comes from the world, with its source.

**Opportunities:** Facts about the world arrive with a source and a strength the person can weigh, which the parent solution leaves aside: a low search spend per correct answer through snippet-first research, a check that a claim is supported by the page it cites, and how an answer is weighed when sources disagree or the model's own memory is the only source.

**Solution coherence:** Science answers what lies beyond a person's own material from public research, with the source shown. Web Search brings in the live web when the research sources do not answer.

**Implements:** [bring-in-public-science](../SPECS.md#bring-in-public-science) (Bring in public science)

**Artifacts:**
- [quest_ai_runner/world/tools/web_search/area.py](../tools/web_search/area.py)

**Disadvantages:** No evidence-strength label; a host's research sources are not consulted unless wired as a retrieval source or a tool; general knowledge that passes the check is still stated without a source.

**Advantages:** Built; cheap and fast; unsupported claims are hedged rather than asserted.

**Description:** World questions are answered from the model's knowledge and snippet-first web research, and the answer check flags claims the turn's reads do not support and rewrites them once with their basis.

> Not filled in (add a line such as `**Solution diagram:** text` to fill one): Solution diagram.

## Solutions

> **Solutions of this intent at a glance** (generated)
>
> - [search-the-web](#search-the-web) Chosen now: [Gemini Grounded Search Backend](#search-the-webgemini) (it is the one selected).

### search-the-web

<!-- esoi-base: name=0d3d9dd6 tags=98f47878 metric_ids=1b356574 implementations=890a1609 interface_name=7b5a6a6c selected=5d724362 authoritative_metric_id=1b356574 adopts=4d6cb0d9 -->

> Chosen now: [Gemini Grounded Search Backend](#search-the-webgemini) (it is the one selected).

**Name:** Search the web

**Approach:**

**Purpose:**

**Description:**

**Measures of success:**

**Milestones:**

**Tags:** [{"tag": "private-data", "risk_ids": []}]

**Metric ids:**
- [metric-search-the-web](#metric-for-search-the-web)

**Implementations:**
- [provider_web_search](#search-the-webprovider_web_search) (Model-Native Search)
- [serper](#search-the-webserper) (Pluggable Search Backends with Fallback)
- [brave](#search-the-webbrave) (Brave Search Backend)
- [gemini](#search-the-webgemini) (Gemini Grounded Search Backend)
- [provider](#search-the-webprovider) (Provider-Native Search Backend)
- [searxng](#search-the-websearxng) (SearXNG Search Backend)
- [tavily](#search-the-webtavily) (Tavily Search Backend)
- [claude_login](../tools/web_search/SPECS.md#search-the-webclaude_login) (Claude Code Login Search)

**Interface name:** WebSearching;WebResearch;SearchBackend

**Selected:** [gemini](#search-the-webgemini) (Gemini Grounded Search Backend)

**Authoritative metric id:** [metric-search-the-web](#metric-for-search-the-web)

**Adopts:** @hub/search-the-web

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Out of scope:** text` to fill one): Out of scope, Knowledge, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Problem ids, Ideal ids, Specializes.

## Implementations

### search-the-web:provider_web_search

<!-- esoi-base: name=216d341e description=b8288ae5 advantages=96eb7999 disadvantages=e26442e9 artifacts=16ac9db9 solution_id=a95d326d -->

**Name:** Model-Native Search

**Description:** A retrieval adapter that uses the configured model provider's built-in search tool or grounding, so any runner with a model key can search the web with no extra setup, through the same surface as the dedicated adapter.

**Advantages:** Key-free beyond the model key, so it is the easiest default to switch on.

**Disadvantages:** Search spend and latency are tied to model calls and priced per grounded prompt, results are less controllable than a dedicated search API, and it fails where the provider has no such tool.

**Artifacts:**
- [quest_ai_runner/world/tools/web_search/provider_web_search_adapter.py](../tools/web_search/provider_web_search_adapter.py)

**Solution id:** [search-the-web](#search-the-web) (Search the web)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### search-the-web:serper

<!-- esoi-base: name=34107f29 description=f0a93b2f advantages=2d0430e3 disadvantages=43141c22 artifacts=8ac55598 solution_id=a95d326d -->

**Name:** Pluggable Search Backends with Fallback

**Description:** Several search vendors and a self-hosted option sit behind one small search-backend protocol with an injectable HTTP callable, and a selector picks one or builds a fallback chain from environment settings, with grounded model search as the key-light fallback.

**Advantages:** Swapping or chaining vendors is configuration, outages degrade to the next backend, and offline tests can prove identical handling for every vendor.

**Disadvantages:** Vendors differ in cost and result shape, and only the configured ones have been measured live. The offline payloads are written in each vendor's shape rather than recorded, so they show handling, not relevance. Not measured live: the backend is not configured in the environment.

**Artifacts:**
- [quest_ai_runner/world/tools/web_search/web_search_backends.py](../tools/web_search/web_search_backends.py)

**Solution id:** [search-the-web](#search-the-web) (Search the web)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### search-the-web:brave

<!-- esoi-base: name=d48d22e1 description=da31f682 advantages=38edb810 disadvantages=06906971 artifacts=8ac55598 solution_id=a95d326d -->

**Name:** Brave Search Backend

**Description:** A search backend over the Brave Search API with an injectable HTTP callable.

**Advantages:** Independent index; swapped in or chained by configuration.

**Disadvantages:** Needs an API key and a paid or rate-limited plan. Not measured live: the backend is not configured in the environment.

**Artifacts:**
- [quest_ai_runner/world/tools/web_search/web_search_backends.py](../tools/web_search/web_search_backends.py)

**Solution id:** [search-the-web](#search-the-web) (Search the web)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### search-the-web:gemini

<!-- esoi-base: name=4ae95293 description=bc94a1db advantages=d8030ba6 disadvantages=0d2287ee artifacts=8ac55598 solution_id=a95d326d -->

**Name:** Gemini Grounded Search Backend

**Description:** Searches via Gemini's native Google Search grounding tool (google.genai) with its own client and resolves redirect links to the real source pages.

**Advantages:** Key-light fallback that works whichever provider runs the planner; citations point at the actual page.

**Disadvantages:** Depends on one vendor's grounding tool and on resolving redirects over the network.

**Artifacts:**
- [quest_ai_runner/world/tools/web_search/web_search_backends.py](../tools/web_search/web_search_backends.py)

**Solution id:** [search-the-web](#search-the-web) (Search the web)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### search-the-web:provider

<!-- esoi-base: name=3ec25fc4 description=d3ff199f advantages=4189f57e disadvantages=0632edd4 artifacts=8ac55598 solution_id=a95d326d -->

**Name:** Provider-Native Search Backend

**Description:** Wraps any model provider that exposes a web search method (query, model, max results).

**Advantages:** No separate search vendor or key when the model provider already searches.

**Disadvantages:** Quality and limits are those of the wrapped provider.

**Artifacts:**
- [quest_ai_runner/world/tools/web_search/web_search_backends.py](../tools/web_search/web_search_backends.py)

**Solution id:** [search-the-web](#search-the-web) (Search the web)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### search-the-web:searxng

<!-- esoi-base: name=1af22d0f description=50fd8e51 advantages=c4b5631a disadvantages=2d72756d artifacts=8ac55598 solution_id=a95d326d -->

**Name:** SearXNG Search Backend

**Description:** A search backend over a self-hosted SearXNG instance with an injectable HTTP callable.

**Advantages:** No vendor key and full control of the sources.

**Disadvantages:** Needs an instance to run and keep up. Not measured live: the backend is not configured in the environment.

**Artifacts:**
- [quest_ai_runner/world/tools/web_search/web_search_backends.py](../tools/web_search/web_search_backends.py)

**Solution id:** [search-the-web](#search-the-web) (Search the web)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### search-the-web:tavily

<!-- esoi-base: name=90b1a437 description=82241ceb advantages=a6ed610e disadvantages=47e2fbf2 artifacts=8ac55598 solution_id=a95d326d -->

**Name:** Tavily Search Backend

**Description:** A search backend over the Tavily API with an injectable HTTP callable.

**Advantages:** Returns extracted content with results; swapped in or chained by configuration.

**Disadvantages:** Needs an API key and a plan. Not measured live: the backend is not configured in the environment.

**Artifacts:**
- [quest_ai_runner/world/tools/web_search/web_search_backends.py](../tools/web_search/web_search_backends.py)

**Solution id:** [search-the-web](#search-the-web) (Search the web)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

## Metrics

### Metric for Search the web

<!-- esoi-base: purpose=9910a6b1 cascading_conditionals=9ee05a53 formula=1f00d1f7 cascading_conditionals_when=8d147c51 solution_ids=a95d326d measuring_solution_ids=3fbb6d3b command=1b729b05 parent_metric_ids=0aa2928d -->

**Metric id:** metric-search-the-web · **Measures:** [search-the-web](#search-the-web)

**Formula:** [(measurement-harness, 0.3333), (scripted-check, 0.3333), (resource-metering, 0.3333)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness))
> - **scripted-check** ([scripted-check](../../self/measuring_methods/SPECS.md#scripted-check))
> - **resource-metering** ([resource-metering](../../self/measuring_methods/SPECS.md#resource-metering))

**Purpose:** The pass rate, passed cases out of cases run, of each implementation on the same cases, with the recorded cost as the tie-break; each run is one row of the results file pinned to the commit and the cases hash, and the leaderboard compares rows only when the hash matches. Cannot see: The live arm exercises only the backends configured in the environment, and the list price per call is an assumption to confirm with the vendor. The fixture payloads are written in each vendor's response shape, not recorded, so they prove handling, not relevance or freshness.

**Cascading conditionals:**
- idea [kind=idea | scale=default | tier=1]
  - **When:** a new alternative is described: rate its description on the five questions of the scale before it is built
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When:** the fallback_chain offline arm of web_search runs the whole case set with no model call, validating the cases and scorer before any model is paid for
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When:** a single real case runs end to end and is hand-read
- live [real=yes | max-age-days=90 | tier=4]
  - **When:** a person approved the spend under the metric run policy

**Solution ids:**
- [search-the-web](#search-the-web) (Search the web)

**Measuring solution ids:**
- [measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)
- [scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)
- [resource-metering](../../self/measuring_methods/SPECS.md#resource-metering)

**Command:** esoi run web_search_live --impl web_research; esoi run web_search --impl fallback_chain

**Parent metric ids:**
- [metric-know-the-world](../../../esoi/SPECS.md#metric-for-bring-in-public-science)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Expiration, Parameters, Ideal ids.
