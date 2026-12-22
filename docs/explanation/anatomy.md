# QAR anatomy: a mind and a hub of hubs

QAR is described by two pictures. The first maps the parts of a mind to the code and
solutions that play them. The second shows the outside tools, services and data QAR builds on
(its hubs) and which part of the mind uses each. The part definitions live in the ESOI records
(the `solutions.csv` files of the records tree); this page only draws them.

## A. QAR as a mind

```mermaid
flowchart TB
  HM["Higher mind<br/>AI rep, intent hierarchy<br/>hold-the-intents, select-a-rep<br/>runner/personas.py"]
  WI["World in<br/>chat, queued tasks<br/>runner/poller.py"]
  SUB["Subconscious + Intuition<br/>prepare-information-for-the-mind<br/>core/card_filter.py"]
  MIND["Mind<br/>plan-and-respond-to-a-request<br/>core/orchestrator.py"]
  SCI["Science<br/>bring-in-public-science<br/>science/web_research.py"]
  CT["Critical thinking<br/>enforces ESOI on every request<br/>think-critically-about-a-request<br/>core/goal_metrics.py"]
  OV["Overseer<br/>risk check<br/>signal-risks-before-risky-steps<br/>core/overseer.py"]
  BODY["Body<br/>acts inside Quest<br/>fit-the-hub-to-a-system<br/>runner/quest_client.py"]
  WO["World out<br/>acts outside Quest<br/>claim-reach<br/>body/acp_deep_runner.py"]
  WI --> SUB --> MIND --> CT --> OV
  OV --> BODY
  OV --> WO
  MIND <--> SCI
  CT -. "regression: retry" .-> MIND
  HM -. "rep and intents" .-> SUB
  HM -. "rep and intents" .-> MIND
```

A request enters from the world, the Subconscious admits only what bears on the goal (with a hint
from how similar past requests ended), and the Mind works on it, asking Science for evidence.
Critical thinking holds the result to its ESOI metric, the Overseer checks the risk, and then the
Body acts inside Quest or the World acts outside it. The Higher mind sits above all of it: the AI
rep chosen for the request and the intents it serves decide whose long view grounds the work.

## B. QAR as a hub of hubs

```mermaid
flowchart LR
  H1["Agent harness<br/>Claude Code via ACP<br/>fast edit runner"]
  H2["Tools and MCP<br/>MCP servers<br/>Quest operations"]
  H3["Web search<br/>Serper, Brave, Tavily, SearXNG<br/>provider search"]
  H4["Science sources<br/>research APIs, planned"]
  H5["World sources<br/>Quest API, files, Notion<br/>chat channels"]
  H6["Context assembly<br/>card store, Qdrant index<br/>ESOI records"]
  H7["Model providers<br/>Anthropic, Gemini<br/>OpenAI, DeepSeek"]
  H8["Memory<br/>conversation store<br/>feedback ledger"]
  WORLD["World<br/>in and out"]
  BODY["Body"]
  SUB["Subconscious"]
  MIND["Mind"]
  SCI["Science"]
  CT["Critical thinking"]
  OV["Overseer"]
  HM["Higher mind"]
  H1 --> WORLD
  H2 --> BODY
  H2 --> WORLD
  H3 --> SCI
  H4 --> SCI
  H5 --> WORLD
  H5 --> BODY
  H6 --> SUB
  H6 --> CT
  H7 --> MIND
  H7 --> OV
  H8 --> SUB
  H8 --> HM
```

Each box on the left is a hub: a ready-made tool, service or data source that QAR picks the best of
by metric instead of building its own. QAR's own code sits in the mind parts on the right, which
choose among the hubs and wrap them in one set of checks. The hub list and how hubs connect to each
other is in [hub-of-hubs.md](hub-of-hubs.md).

## The parts, from the records

The table is generated from the `solutions.csv` and `metrics.csv` files of the records tree by
`scripts/anatomy_table.py --write`, and `tests/test_anatomy_table.py` fails when it is stale.

<!-- anatomy-table:begin -->
| Part | QAR component | Solution | Metric id | Status |
|---|---|---|---|---|
| World (input) | `quest_ai_runner/consciousness/request_intake/poller.py` | `quest-requests` | `metric-run-queued-tasks` | arm built, selected: qar_runner |
| Subconscious, incl. Intuition | `quest_ai_runner/intelligence/subconscious/context_retriever/card_filter.py` | `prepare-information-for-the-mind` | `metric-admit-to-the-mind` | arm built, selected: subconscious |
| Mind | `quest_ai_runner/intelligence/mind/orchestrator.py` | `plan-and-respond-to-a-request` | `metric-keep-a-working-stream` | arm built, selected: mind |
| Science | `quest_ai_runner/world/tools/web_search/web_research.py` | `bring-in-public-science` | `metric-know-the-world` | arm built, selected: science |
| Critical thinking | `quest_ai_runner/intelligence/critical_thinking/metric_translation/goal_metrics.py` | `think-critically-about-a-request` | `metric-think-critically` | arm built, selected: critical_thinking |
| Overseer | `quest_ai_runner/intelligence/mind/delegation/overseer.py` | `signal-risks-before-risky-steps` | `metric-watch-a-run` | arm built, selected: overseer |
| Body | `quest_ai_runner/body/internal_context/quest/client/quest_client.py` | `quest-account-truth` | `metric-act-as-the-body` | arm built, selected: card_and_reads |
| World (act) | `quest_ai_runner/world/tools/delegated_agent_sessions/acp_deep_runner.py` | `use-the-best-tool-of-each-category` | `metric-claim-reach` | arm built, selected: coding_agent_prompt_reach |
| Higher mind | `quest_ai_runner/consciousness/representatives/personas.py` | `quest-intents` | `metric-hold-the-long-view` | arm built, selected: objectives |
| Rep selection | `quest_ai_runner/consciousness/representatives/personas.py` | `quest-representatives` | `metric-select-a-rep` | arm built, selected: persona_resolver_precedence |
<!-- anatomy-table:end -->
