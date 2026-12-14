# World

**Vision statement:** What lies beyond a person's Quest reaches the AI through one measured path.

Breadcrumb: [Top](../../esoi/README.md) > World

This sub-intent is an implementation of the solution `quest-world` of its parent intent [`quest-ai-runner`](../../esoi/README.md). Opportunities: Models, search backends and tools change faster than the assistant does, so reaching them through one measured path lets the best one run as they move.

## How the solutions fit together

World is how the assistant learns what lies outside it and acts on it. Model Plumbing asks a model through one measured path. Science answers from public research with its source shown. Tools lets the assistant use the tool of each category the person's authority allows.

## One level below

This intent is implemented by the sub-intents and solutions below it; each shows whether it goes deeper.

- [Model Plumbing](model_plumbing/README.md) (sub-intent): Each question to a model goes to the tier that earns its cost.
- [Science](science/README.md) (sub-intent): What a request needs from beyond the person's own material comes from the world, with its source.
- [Tools](tools/README.md) (sub-intent): The AI acts only through tools the person's authority allows.

## Solutions at a glance

| Solution | Handle | Entry call | Selected implementation | Metric |
|---|---|---|---|---|
| Model Plumbing | `model-plumbing` | no entry declared | Model Plumbing (`model_plumbing`) | Cost, budget and resource-guard correctness, Justified share of model spend, Justified model spend |
| Science | `the-science` | `quest_ai_runner.run("the-science", 'meditation and attention')` | `science` | Supported and calibrated answers to world questions |
| Tools | `the-tools` | `quest_ai_runner.run("the-tools", 'Send the launch note to the whole team')` | Coding agent, reach described in the prompt (today) (`coding_agent_prompt_reach`) | Combined world score |

## Solutions from a library

- [Model Plumbing](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/world/README.md) (`model-plumbing`): The one measured path every part uses to ask a model: the Model Tier Chooser picks the model for a tier and the Vendor Model Caller reaches the vendor and steps to the next provider when one fails. Adopted from the library `hub`.
- [Science](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/world/README.md) (`the-science`): Looks up what public research says and returns observations a reader can cite. Adopted from the library `hub`.
- [Tools](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/world/README.md) (`the-tools`): What the AI can use or do outside the system, grouped by category. Adopted from the library `hub`.

## Metrics and their leaders

- Quest changes within the person's authority (`metric-quest-world`): Ensures everything the assistant reaches or changes for a Quest user is within that person's authority, is exactly what was asked, and reads in the names they know.

## Where to go next

- Sub-intent: [Model Plumbing](model_plumbing/README.md): Each question to a model goes to the tier that earns its cost.
- Sub-intent: [Science](science/README.md): What a request needs from beyond the person's own material comes from the world, with its source.
- Sub-intent: [Tools](tools/README.md): The AI acts only through tools the person's authority allows.
- Parent intent: [Quest AI Runner](../../esoi/README.md)
- Repository: [top README](../../README.md)
- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)
- Specifications: [intent.csv](intent.csv), [solutions.csv](solutions.csv), [implementations.csv](implementations.csv), [metrics.csv](metrics.csv)

---

## The full specifications

### Solutions

| Solution | Handle | Selected | Metric |
|---|---|---|---|
| Model Plumbing | `model-plumbing` | Model Plumbing (`model_plumbing`) | Cost, budget and resource-guard correctness, Justified share of model spend, Justified model spend |
| Science | `the-science` | `science` | Supported and calibrated answers to world questions |
| Tools | `the-tools` | Coding agent, reach described in the prompt (today) (`coding_agent_prompt_reach`) | Combined world score |

### Implementations

| Implementation | Handle | Where | Sub-intent |
|---|---|---|---|
| Host research sources first, then the web (proposed) | `the-science:research_sources_first` |  |  |
| Findings weighed by a host's evidence-estimation service (proposed) | `the-science:evidence_weighted` |  |  |
| Registry plus per-call ablation against the owner metric (proposed) | `model-plumbing:spec_registry_ablation` |  |  |
| Hysteresis resource guard | `model-plumbing:resources` | [quest_ai_runner/body/host/resources.py](../body/host/resources.py) |  |
| Coding agent, reach described in the prompt (today) | `the-tools:coding_agent_prompt_reach` | [quest_ai_runner/body/area_body.py](../body/area_body.py) |  |
| Registered prompt specs with an enforcement test (today) | `model-plumbing:spec_registry` | [quest_ai_runner/self/integrity/prompts/prompt_specs.py](../self/integrity/prompts/prompt_specs.py) |  |
| Static price table lookup | `model-plumbing:pricing` | [quest_ai_runner/world/model_plumbing/spend/pricing.py](model_plumbing/spend/pricing.py) |  |
| Persisted daily token tracker | `model-plumbing:usage` | [quest_ai_runner/world/model_plumbing/spend/usage.py](model_plumbing/spend/usage.py) |  |
| Snippet-first research with page extraction | `the-science:web_research` | [quest_ai_runner/world/tools/web_search/web_research.py](tools/web_search/web_research.py) |  |
| Model Plumbing | `model-plumbing:model_plumbing` |  | [model_plumbing](model_plumbing/README.md) |
| Science | `the-science:science` | [quest_ai_runner/world/tools/web_search/area.py](tools/web_search/area.py) | [science](science/README.md) |
| Tools | `the-tools:tools` | [quest_ai_runner/intelligence/mind/planner/reach_judge.py](../intelligence/mind/planner/reach_judge.py) | [tools](tools/README.md) |

### Metrics

- Quest changes within the person's authority (`metric-quest-world`): Ensures everything the assistant reaches or changes for a Quest user is within that person's authority, is exactly what was asked, and reads in the names they know.; `none`


*Generated from the CSV files beside this page by `esoi readmes`. Edit the CSV files, not this page.*
