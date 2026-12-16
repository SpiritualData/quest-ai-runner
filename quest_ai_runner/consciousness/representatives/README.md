# representatives

Breadcrumb: [Top](../../../esoi/README.md) > [Quest Consciousness](../README.md) > representatives

Part of [Quest Consciousness](../README.md)

### Top implementations of Quest Requests

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Offline lifecycle harness (`qar_runner`) | 100% (43 of 43 cases) | free | selected |

**How it is scored:** Real measurement. Measure every implementation as it is truly used.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### Top implementations of Quest Representatives

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Persona resolver precedence for queued tasks (today) (`persona_resolver_precedence`) | 88% (14 of 16 cases) | free | selected |
| 2 | `first_registered` | 25% (4 of 16 cases) | free |  |

**How it is scored:** Real measurement. Measure every implementation as it is truly used.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

## Implementations

| Implementation | Handle | Purpose | Code | Selected |
|---|---|---|---|---|
| Configured persona resolver | `quest-requests:personas` | Chooses who runs a task from configuration, in order: a structured assignment field matching the registry, an optional model-judged explicit ask, then domain dominance, with optional auto-registration of unknown ids. | [`personas.py`](personas.py) |  |
| Persona resolver precedence for queued tasks (today) | `quest-representatives:persona_resolver_precedence` | A structured assignment field first, then a model-judged explicit ask, then domain-card dominance with names excluded, then a structural fallback; a bare mention never selects. | [`personas.py`](personas.py) | selected |

## Where to go next

- Up: [quest_ai_runner](../../README.md)
- Intent: [Quest Consciousness](../README.md)
- Repository: [top README](../../../README.md)
- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)

*Generated from the CSV files in this folder by `esoi readmes`. Edit the CSV files, not this page.*
