# model_tier_chooser

Breadcrumb: [Top](../../../../esoi/README.md) > [World](../../README.md) > [Model Plumbing](../README.md) > model_tier_chooser

Part of [Model Plumbing](../README.md)

### Top implementations of Choose a model for each tier

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Live Selection Evaluation Arm (`qar_selection`) | 100% (42 of 42 cases) | free |  |

The one in use is chosen at the deciding stage of the cascade (see the leaderboard), which can differ from the latest run ranked here.

**How it is scored:** **[Measure implementations on real cases](../SPECS.md#metric-for-choose-a-model-for-each-tier)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

## Implementations

| Implementation | Handle | Purpose | Code | Selected | Depends on |
|---|---|---|---|---|---|
| **[Hub Tier Rule for a Deep Run](SPECS.md#choose-a-model-for-each-tierdeep_model_selection)** | `choose-a-model-for-each-tier:deep_model_selection` | Starts a deep run on the tier the hub's rule gives (the person's requested start tier, which may still escalate, else standing guidance (a card, then the environment's default work model), else the cheapest tier measured good enough; the environment's allowed models limit every rung), resolved to a model through the registry; an operator's start models count as standing guidance; an escalation moves one rung for one task and needs a specific reason; sub-agents default to the hub's sub-agent tier. | [`deep_model_selection.py`](deep_model_selection.py) |  | none |
| **[Live Tier Registry](SPECS.md#choose-a-model-for-each-tiermodel_registry)** | `choose-a-model-for-each-tier:model_registry` | Maps a tier name to the newest live model id by bucketing a provider's latest-first list by family, caching the result, using a last-known fallback only when the live list is empty, and exposing the next lower tier and vision capability. | [`model_registry.py`](model_registry.py) | selected | none |
| **[Subscription Allowance Limit Detector](SPECS.md#choose-a-model-for-each-tierusage_limit)** | `choose-a-model-for-each-tier:usage_limit` | Detects a subscription usage-limit message in a run's result, parses its reset time and zone, computes a resume time, and records the limit lane-wide with optional persistence so other work waits. | [`usage_limit.py`](usage_limit.py) |  | none |
| **[Call Roles over the Hub's Tier Table](SPECS.md#choose-a-model-for-each-tiercall_roles)** | `choose-a-model-for-each-tier:call_roles` | Binds each Quest AI Runner model call (a prompt spec id or a direct call) to a role of the hub's role table, which gives the tier, and applies a person's or lane's explicit tier under three guards: classification never above fast, a response never below balanced, best only by a person's explicit tier or the watch-the-structure role. Deep work defaults to balanced. The legacy word science reads as its role's tier. | [`call_roles.py`](call_roles.py) |  | none |

## Where to go next

- Up: [quest_ai_runner](../../../README.md)
- Intent: [Model Plumbing](../README.md)
- Repository: [top README](../../../../README.md)
- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)

*Generated from the CSV files in this folder by `esoi readmes`. Edit the CSV files, not this page.*
