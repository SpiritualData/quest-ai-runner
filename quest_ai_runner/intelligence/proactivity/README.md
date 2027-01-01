# proactivity

Breadcrumb: [Top](../../../esoi/README.md) > [Intelligence](../README.md) > proactivity

Part of [Intelligence](../README.md)

## Definitions

- **Hub** ([defined in Quest AI Runner](../../../esoi/README.md)): The AI Hub of Hubs, the shared library that does the thinking any product could use: choosing what to read, planning, calling AI models, checking the work and learning from corrections.
- **Quest** ([defined in Quest AI Runner](../../../esoi/README.md)): The app where a person keeps what they are working toward, with its goals, habits, notes and tasks.
- **A quest** ([defined in Quest AI Runner](../../../esoi/README.md)): One thing a person is working toward in Quest, with everything recorded about it.
- **Representative** ([defined in Quest AI Runner](../../../esoi/README.md)): The AI character that answers for a person or a team in Quest.

### Top implementations of Run Quest work unasked when allowed

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Scripted-Client Gate Evaluation Arm (`live_pass`) | 100% (12 of 12 cases) | free | selected |

**How it is scored:** **[Measure implementations on real cases](../critical_thinking/SPECS.md#metric-for-run-quest-work-unasked-when-allowed-gate-an-autopilot-pass)**. The pass rate, passed cases out of cases run, of the live implementation on the rule's cases, recorded as a row of the results file pinned to the commit and the cases hash; a rule holds or does not, so the implementations are never ranked and a deliberately broken baseline must fail the same cases.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

## Implementations

| Implementation | Handle | Purpose | Code | Selected | Depends on |
|---|---|---|---|---|---|
| **[Eligibility Gate Mixin](SPECS.md#quest-autopilotautopilot_gates)** | `quest-autopilot:autopilot_gates` | Methods on the autopilot run that decide, cheapest first, whether a run the backend scheduled goes ahead: the allowance for automatic extra runs (3 per autopilot a day and the team's budget; never a scheduled run and never Run now), backpressure per autopilot when the lane opts in, and unresolved HOLD decisions. WHEN a run is due is the backend's scheduler asking the hub's Proactivity, so nothing here reads a schedule. | [`autopilot_gates.py`](autopilot_gates.py) |  | [Start standing work when due](../SPECS.md#start-standing-work-when-due), `@esoi/evolve-python-code` |
| **[Work Sources](SPECS.md#quest-autopilotautopilot_sources)** | `quest-autopilot:autopilot_sources` | The registered kinds of work an autopilot can be tied to by its internal source slug (today learning, which asks the hub's Learning what reviews are due). A source run states its one scope, its bounds, its standing rules and what is due in the run's brief, and a source with nothing due refuses the run, which is closed as skipped with the reason and no model call. | [`autopilot_sources.py`](autopilot_sources.py) |  | [Start standing work when due](../SPECS.md#start-standing-work-when-due), `@esoi/evolve-python-code` |
| **[Goal Routing by Scope](SPECS.md#quest-autopilotautopilot_routing)** | `quest-autopilot:autopilot_routing` | Once per quest per day, a fast-tier judgment (the lane's model provider asked by tier, never a named model) gives each eligible goal (current period, incomplete, marked for AI help) to the ONE on-duty autopilot whose scope (its purpose and prompt) it fits best, or to none. A goal a rep holds stays with an on-duty autopilot of that rep with no judgment, a failed judgment leaves the goals alone, and words never decide, they only bound what the judge reads. | [`autopilot_routing.py`](autopilot_routing.py) |  | [Start standing work when due](../SPECS.md#start-standing-work-when-due), `@esoi/evolve-python-code` |
| **[Structure Watch Binding](SPECS.md#quest-autopilotstructure_watch_binding)** | `quest-autopilot:structure_watch_binding` | Maps a quest's goals, experiments and investigations to the hub's structure digest and runs the hub's best-tier watch once per autopilot run of that quest, with the lane's own model provider asked by the call role's tier and its tokens and cost read per call. Every item is a decision request on the quest and no record is edited; no call is made when that quest's records did not change since its last watch, in a dry run, or when the lane switched it off (autopilot_structure_watch). Passed in by default by the poller. One real call over the hub's own records on 2026-11-10 on the best tier's default model: 1561 tokens in, 133 out, about 0.03 dollars on the keyless provider (its harness adds to the prompt's own tokens), no items; a lane with no model chosen for best fails with the reason. | [`autopilot_structure_watch.py`](autopilot_structure_watch.py) |  | [Start standing work when due](../SPECS.md#start-standing-work-when-due), `@esoi/evolve-python-code` |
| **[Quest AI Latest Look (No Autopilot)](SPECS.md#quest-autopilotquest_ai_latest)** | `quest-autopilot:quest_ai_latest` | A standing per-quest schedule for the living Quest AI card, for every quest whether or not autopilot is on: the hub's Proactivity says it is due when the quest's own activity, a revisit date that has passed or a fully answered card came after the last look, Prioritization holds the activity trigger back for the minimum gap after the last look and orders what to look into (an overdue look again, a check on what the person did, the plan's open question). The host passes the signals and does the look; evaluated only when the person comes back. | [`quest_ai_latest.py`](quest_ai_latest.py) |  | `@esoi/evolve-python-code` |

## Where to go next

- Up: [quest_ai_runner](../../README.md)
- Intent: [Intelligence](../README.md)
- Repository: [top README](../../../README.md)
- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)

*Generated from the CSV files in this folder by `esoi readmes`. Edit the CSV files, not this page.*
