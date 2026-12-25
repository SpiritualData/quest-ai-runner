# impls

Breadcrumb: [Top](../../../../esoi/README.md) > impls

Part of [Quest AI Runner](../../../../esoi/README.md)

### Top implementations of Signal risks before risky steps

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | No-Judgement Digest Probe (`digest_probe`) | 100% (16 of 16 cases) | free |  |
| 2 | Live Overseer Model Arm (`live_model`) | 88% (14 of 16 cases) | $0.0010 |  |
| 3 | No Overseer (Configuration Off) (`no_overseer`) | 38% (6 of 16 cases) | free |  |

The one in use is chosen at the deciding stage of the cascade (see the leaderboard), which can differ from the latest run ranked here.

**How it is scored:** **[Measure implementations on real cases](../../../../esoi/SPECS.md#metric-for-signal-risks-before-risky-steps)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

## Implementations

| Implementation | Handle | Purpose | Code | Selected | Depends on |
|---|---|---|---|---|---|
| **[No-Judgement Digest Probe](SPECS.md#signal-risks-before-risky-stepsdigest_probe)** | `signal-risks-before-risky-steps:digest_probe` | A floor arm that always returns no signal, so the scorer measures only whether the digest shows the evidence each label turns on. | [`digest_probe.py`](digest_probe.py) |  | `@esoi/evolve-python-code` |
| **[Live Overseer Model Arm](SPECS.md#signal-risks-before-risky-stepslive_model)** | `signal-risks-before-risky-steps:live_model` | Calls the production overseer function against the real provider, one small call per scenario, and fails if the overseer degraded. | [`live_model.py`](live_model.py) |  | `@esoi/evolve-python-code` |

## Where to go next

- Intent: [Quest AI Runner](../../../../esoi/README.md)
- Repository: [top README](../../../../README.md)
- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)

*Generated from the CSV files in this folder by `esoi readmes`. Edit the CSV files, not this page.*
