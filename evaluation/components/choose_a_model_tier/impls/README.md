# impls

Breadcrumb: [Top](../../../../esoi/README.md) > impls

Part of [Quest AI Runner](../../../../esoi/README.md)

### Top implementations of Model Tier Chooser

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Live selection evaluation arm (`qar_selection`) | 100% (42 of 42 cases) | free |  |

The one in use is chosen at the deciding stage of the cascade (see the leaderboard), which can differ from the latest run ranked here.

**How it is scored:** Real measurement. Measure every implementation as it is truly used.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

## Implementations

| Implementation | Handle | Purpose | Code | Selected |
|---|---|---|---|---|
| Live selection evaluation arm | `model-tier-chooser:qar_selection` | Calls the live selection, family, registry, fallback, outage and limit functions with a provider fake that only lists models. It is the measured arm for the rules above. | [`qar_selection.py`](qar_selection.py) |  |

## Where to go next

- Intent: [Quest AI Runner](../../../../esoi/README.md)
- Repository: [top README](../../../../README.md)
- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)

*Generated from the CSV files in this folder by `esoi readmes`. Edit the CSV files, not this page.*
