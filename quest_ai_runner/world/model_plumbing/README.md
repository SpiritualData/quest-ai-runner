# Model Plumbing

**Vision statement:** Each question to a model goes to the tier that earns its cost.

Breadcrumb: [Top](../../../esoi/README.md) > [World](../README.md) > Model Plumbing

This sub-intent is an implementation of the solution `model-plumbing` of its parent intent [`world`](../README.md). Opportunities: Models change faster than the assistant does, so choosing the tier by measurement and keeping the vendor behind one caller lets a better model run as it appears.

## How the solutions fit together

Model Plumbing asks a model through one path whose model can change unseen. Model Tier Chooser picks the model that earns its cost for each tier. Vendor Model Caller asks the chosen model of its vendor.

## One level below

This intent is implemented by the sub-intents and solutions below it; each shows whether it goes deeper.

- Model Tier Chooser (solution with no page of its own, its implementations are in this intent's specifications)
- Vendor Model Caller (solution with no page of its own, its implementations are in this intent's specifications)

## Solutions at a glance

| Solution | Handle | Entry call | Selected implementation | Metric |
|---|---|---|---|---|
| Model Tier Chooser | `model-tier-chooser` | `quest_ai_runner.run("model-tier-chooser", {'available': ['anthropic']})` | Live tier registry (`model_registry`) | Model tier selection and limit-recognition correctness |
| Vendor Model Caller | `vendor-model-caller` | `quest_ai_runner.run("vendor-model-caller", ...)` | Prefix-routing multi-provider (`multi_provider`) | Provider routing, fallback, retry and cost correctness |

### Top implementations of Model Tier Chooser

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Live selection evaluation arm (`qar_selection`) | 100% (42 of 42 cases) | free |  |

The one in use is chosen at the deciding stage of the cascade (see the leaderboard), which can differ from the latest run ranked here.

**How it is scored:** Model tier selection and limit-recognition correctness. offline cases: deep starting rung per difficulty and ladder (synonyms, unknown rating, off-ladder start, operator mapping), family resolution to the newest live id, tier resolution with and without live models and pins, lower-tier fallback, vision capability, outage wording, usage-limit detection and reset parsing; zero model calls Read in this direction: maximise the share of work started on the cheapest adequate rung; maximise correct resolution of names to live models with operator pins always winning; maximise correct recognition of outages and allowance limits and of their reset time.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### Top implementations of Vendor Model Caller

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Prefix-routing multi-provider (`multi_provider`) | 100% (56 of 56 cases) | free | selected |
| 2 | Single flat provider floor (`single_provider`) | 29% (16 of 56 cases) | free |  |

**How it is scored:** Provider routing, fallback, retry and cost correctness. routing, tier fallback, retry, cost and pricing arithmetic on offline cases (fake and dry-run providers) Read in this direction: minimise cost per passing task by using the cheapest tier that passes; maximise availability through retry and tier fallback, and keep vendors swappable by configuration alone.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

## Solutions from a library

- [Model Tier Chooser](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/world/model_plumbing/README.md) (`model-tier-chooser`): Picks, for each of the four model tiers (fast, balanced, quality, best), the provider, model and reasoning effort that is the cheapest and fastest of the arms at least as good as the tier's held default on public evaluations (capability only for best); which tier each call role uses is decided by the role-tier metric (role_tiers.csv over role_tier_metrics.csv): for a per-call role the lowest tier unless the next tier up shows a significant gain on the public evaluations that speak to the role's kind of call, with the owner's hard constraints applied after (connected system operations stays on quality by a stated constraint: a wrong operation on a connected system can have a significant downstream effect and no measurement of the tiers on such operations exists); for every deep-run role (deep-work sessions, the main session, sub-agents, the resumed turn after the check, and file editing, which is judged on its own recorded component instead of the deep-work cases, only on a run within 90 days under the model the tier names that day) the cheapest tier whose recorded pass rate on the deep-work cases meets the sufficiency bar, raised only by the person (the current request, then standing guidance on model tiers) or, for one failed task, by the planner one rung with a recorded reason. Adopted from the library `hub`.
- [Vendor Model Caller](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/world/model_plumbing/README.md) (`vendor-model-caller`): Plans, answers and lists models for one vendor, or for several through a router that steps to the next model when a provider fails. Adopted from the library `hub`.

## Metrics and their leaders

- Model tier selection and limit-recognition correctness (`metric-choose-a-model-tier`): offline cases: deep starting rung per difficulty and ladder (synonyms, unknown rating, off-ladder start, operator mapping), family resolution to the newest live id, tier resolution with and without live models and pins, lower-tier fallback, vision capability, outage wording, usage-limit detection and reset parsing; zero model calls Read in this direction: maximise the share of work started on the cheapest adequate rung; maximise correct resolution of names to live models with operator pins always winning; maximise correct recognition of outages and allowance limits and of their reset time. Measures that the right model is chosen, not that it was the cheapest one that still succeeded, which needs live runs.: leader `qar_selection`, 42 of 42 cases

## Where to go next

- Parent intent: [World](../README.md)
- Repository: [top README](../../../README.md)
- Specifications beside the code: [quest_ai_runner/world/model_plumbing/model_tier_chooser](model_tier_chooser/README.md), [quest_ai_runner/world/model_plumbing/vendor_model_caller](vendor_model_caller/README.md)
- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)
- Specifications: [intent.csv](intent.csv), [solutions.csv](solutions.csv), [metrics.csv](metrics.csv)
- This intent's solutions, problems and ideals are kept in the folders beside the code listed above; `esoi specs where ID` names the file of any specification

---

## The full specifications

### Solutions

| Solution | Handle | Selected | Metric |
|---|---|---|---|
| Model Tier Chooser | `model-tier-chooser` | Live tier registry (`model_registry`) | Model tier selection and limit-recognition correctness |
| Vendor Model Caller | `vendor-model-caller` | Prefix-routing multi-provider (`multi_provider`) | Provider routing, fallback, retry and cost correctness |

### Implementations

| Implementation | Handle | Where | Sub-intent |
|---|---|---|---|
| Hub tier rule for a deep run | `model-tier-chooser:deep_model_selection` | [quest_ai_runner/world/model_plumbing/model_tier_chooser/deep_model_selection.py](model_tier_chooser/deep_model_selection.py) |  |
| Live tier registry | `model-tier-chooser:model_registry` | [quest_ai_runner/world/model_plumbing/model_tier_chooser/model_registry.py](model_tier_chooser/model_registry.py) |  |
| Subscription allowance limit detector | `model-tier-chooser:usage_limit` | [quest_ai_runner/world/model_plumbing/model_tier_chooser/usage_limit.py](model_tier_chooser/usage_limit.py) |  |
| Call roles over the hub's tier table | `model-tier-chooser:call_roles` | [quest_ai_runner/world/model_plumbing/model_tier_chooser/call_roles.py](model_tier_chooser/call_roles.py) |  |
| Prefix-routing multi-provider | `vendor-model-caller:multi_provider` | [quest_ai_runner/world/model_plumbing/vendor_model_caller/providers.py](vendor_model_caller/providers.py) |  |
| Keyless command-line provider | `vendor-model-caller:claude_cli` | [quest_ai_runner/world/model_plumbing/vendor_model_caller/claude_cli_provider.py](vendor_model_caller/claude_cli_provider.py) |  |

### Metrics

- Model tier selection and limit-recognition correctness (`metric-choose-a-model-tier`): offline cases: deep starting rung per difficulty and ladder (synonyms, unknown rating, off-ladder start, operator mapping), family resolution to the newest live id, tier resolution with and without live models and pins, lower-tier fallback, vision capability, outage wording, usage-limit detection and reset parsing; zero model calls Read in this direction: maximise the share of work started on the cheapest adequate rung; maximise correct resolution of names to live models with operator pins always winning; maximise correct recognition of outages and allowance limits and of their reset time. Measures that the right model is chosen, not that it was the cheapest one that still succeeded, which needs live runs.; `esoi run choose_a_model_tier --impl qar_selection`


*Generated from the CSV files beside this page by `esoi readmes`. Edit the CSV files, not this page.*
