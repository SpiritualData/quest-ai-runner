# nervous_system

Breadcrumb: [Top](../../../esoi/README.md) > [Intelligence](../README.md) > nervous_system

Part of [Intelligence](../README.md)

## Definitions

- **Hub** ([defined in Quest AI Runner](../../../esoi/README.md)): The AI Hub of Hubs, the shared library that does the thinking any product could use: choosing what to read, planning, calling AI models, checking the work and learning from corrections.
- **Quest** ([defined in Quest AI Runner](../../../esoi/README.md)): The app where a person keeps what they are working toward, with its goals, habits, notes and tasks.
- **A quest** ([defined in Quest AI Runner](../../../esoi/README.md)): One thing a person is working toward in Quest, with everything recorded about it.
- **Representative** ([defined in Quest AI Runner](../../../esoi/README.md)): The AI character that answers for a person or a team in Quest.

### Top implementations of Signal risks before risky steps

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | No-Judgement Digest Probe (`digest_probe`, retired) | 100% (16 of 16 cases) | free |  |
| 2 | Live Overseer Model Arm (`live_model`, retired) | 88% (14 of 16 cases) | $0.0010 |  |
| 3 | No Overseer (Configuration Off) (`no_overseer`) | 38% (6 of 16 cases) | free |  |

How sure: not yet. The lead of `digest_probe` over `live_model` isn't enough to expect the same on other cases, and more would settle it.

**How it is scored:** **[Measure implementations on real cases](../../../esoi/SPECS.md#metric-for-signal-risks-before-risky-steps)**. The pass rate, passed cases out of cases run, of each implementation on the same cases, with the recorded cost as the tie-break; each run is one row of the results file pinned to the commit and the cases hash, and the leaderboard compares rows only when the hash matches.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

## Implementations

| Implementation | Handle | Purpose | Code | Selected | Depends on |
|---|---|---|---|---|---|
| **[Digest-Driven Overseer](SPECS.md#signal-risks-before-risky-stepsoverseer)** | `signal-risks-before-risky-steps:overseer` | Builds a capped compact digest of the run, makes one structured model call with a fixed prompt and tool schema, validates the answer against the five signals, and returns proceed on any error, non-object response or unknown signal. | no code yet |  | [Call a vendor's model](../../world/model_plumbing/SPECS.md#call-a-vendors-model), [Send a decision to the person it belongs to](../../../esoi/request-and-decision-routing/SPECS.md#quest-decision-requests), `@esoi/evolve-python-code` |

## Metrics

- **[Measure implementations on real cases](SPECS.md#metric-for-send-a-decision-to-the-person-it-belongs-to):** The pass rate, passed cases out of cases run, of the live implementation on the rule's cases, recorded as a row of the results file pinned to the commit and the cases hash; a rule holds or does not, so the implementations are never ranked and a deliberately broken baseline must fail the same cases. Cannot see: Measures delivery and detail, not whether the brain chose to confirm instead of act (that is route-a-message). (leader `quest_decision_sink`, 15 of 15 cases)

## Where to go next

- Up: [quest_ai_runner](../../README.md)
- Intent: [Intelligence](../README.md)
- Repository: [top README](../../../README.md)
- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)

*Generated from the CSV files in this folder by `esoi readmes`. Edit the CSV files, not this page.*
