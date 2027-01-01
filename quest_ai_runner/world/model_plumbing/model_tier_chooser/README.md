# model_tier_chooser

Breadcrumb: [Top](../../../../esoi/README.md) > [World](../../README.md) > [Model Plumbing](../README.md) > model_tier_chooser

Part of [Model Plumbing](../README.md)

## Definitions

- **Hub** ([defined in Quest AI Runner](../../../../esoi/README.md)): The AI Hub of Hubs, the shared library that does the thinking any product could use: choosing what to read, planning, calling AI models, checking the work and learning from corrections.
- **Quest** ([defined in Quest AI Runner](../../../../esoi/README.md)): The app where a person keeps what they are working toward, with its goals, habits, notes and tasks.
- **A quest** ([defined in Quest AI Runner](../../../../esoi/README.md)): One thing a person is working toward in Quest, with everything recorded about it.
- **Representative** ([defined in Quest AI Runner](../../../../esoi/README.md)): The AI character that answers for a person or a team in Quest.

### Top implementations of Choose a model for each tier

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Live Selection Evaluation Arm (`qar_selection`) | 100% (42 of 42 cases) | free |  |

**How it is scored:** **[Measure implementations on real cases](../SPECS.md#metric-for-choose-a-model-for-each-tier)**. The pass rate, passed cases out of cases run, of the live implementation on the rule's cases, recorded as a row of the results file pinned to the commit and the cases hash; a rule holds or does not, so the implementations are never ranked and a deliberately broken baseline must fail the same cases.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

## Implementations

| Implementation | Handle | Purpose | Code | Selected | Depends on |
|---|---|---|---|---|---|
| **[Hub Tier Rule for a Deep Run](SPECS.md#choose-a-model-for-each-tierdeep_model_selection)** | `choose-a-model-for-each-tier:deep_model_selection` | Starts a deep run on the tier the hub's rule gives (the person's requested start tier, which may still escalate, else standing guidance (a card, then the environment's default work model), else the cheapest tier measured good enough; the environment's allowed models limit every rung), resolved to a model through the registry; an operator's start models count as standing guidance; an escalation moves one rung for one task and needs a specific reason; sub-agents default to the hub's sub-agent tier. | [`deep_model_selection.py`](deep_model_selection.py) |  | `@esoi/evolve-python-code` |
| **[Live Tier Registry](SPECS.md#choose-a-model-for-each-tiermodel_registry)** | `choose-a-model-for-each-tier:model_registry` | Maps a tier name to the newest live model id by bucketing a provider's latest-first list by family, caching the result, using a last-known fallback only when the live list is empty, and exposing the next lower tier and vision capability. | [`registry_tiers.py`](registry_tiers.py) | selected | `@esoi/evolve-python-code` |
| **[Call Roles over the Hub's Tier Table](SPECS.md#choose-a-model-for-each-tiercall_roles)** | `choose-a-model-for-each-tier:call_roles` | Binds each Quest AI Runner model call (a prompt spec id or a direct call) to a role of the hub's role table, which gives the tier, and applies a person's or lane's explicit tier under three guards: classification never above fast, a response never below balanced, best only by a person's explicit tier or the watch-the-structure role. Deep work defaults to balanced. The legacy word science reads as its role's tier. | [`call_roles.py`](call_roles.py) |  | `@esoi/evolve-python-code` |

## Where to go next

- Up: [quest_ai_runner](../../../README.md)
- Intent: [Model Plumbing](../README.md)
- Repository: [top README](../../../../README.md)
- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)

*Generated from the CSV files in this folder by `esoi readmes`. Edit the CSV files, not this page.*
