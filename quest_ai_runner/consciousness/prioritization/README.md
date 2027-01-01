# prioritization

Breadcrumb: [Top](../../../esoi/README.md) > [Quest Consciousness](../README.md) > prioritization

Part of [Quest Consciousness](../README.md)

## Definitions

- **Hub** ([defined in Quest AI Runner](../../../esoi/README.md)): The AI Hub of Hubs, the shared library that does the thinking any product could use: choosing what to read, planning, calling AI models, checking the work and learning from corrections.
- **Quest** ([defined in Quest AI Runner](../../../esoi/README.md)): The app where a person keeps what they are working toward, with its goals, habits, notes and tasks.
- **A quest** ([defined in Quest AI Runner](../../../esoi/README.md)): One thing a person is working toward in Quest, with everything recorded about it.
- **Representative** ([defined in Quest AI Runner](../../../esoi/README.md)): The AI character that answers for a person or a team in Quest.

### Top implementations of Prioritize what competes for attention

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Quest Ordering (`quest_ordering`) | score not known (55 of 55 cases) | free | selected |
| 2 | `hub_stated_fields` | score not known (39 of 55 cases) | free |  |
| 3 | `hub_as_given` | score not known (2 of 55 cases) | free |  |

How sure: no verdict between hub_as_given and quest_ordering: of quest_ordering, the score isn't known: an earlier version worked it out on the averages of the run, [balance.order_quest_work] counts each case, and what is kept of its cases doesn't give that score. Next: `esoi run order_quest_work --impl quest_ordering --record`.

**How it is scored:** **[Measure implementations on real cases](../SPECS.md#metric-for-prioritize-what-competes-for-attention)**. BUILDS ON the hub's prioritization metric (esoi.toml [builds_on.order_quest_work.hub_cases], half of the number): the hub's invented, neutral cases each exercise one generic rule and are not copied here; an arm answers all of them and inherits the hub's gates, and Quest's cases add only Quest's own rules.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

## Implementations

| Implementation | Handle | Purpose | Code | Selected | Depends on |
|---|---|---|---|---|---|
| **[Quest Ordering](SPECS.md#prioritize-what-competes-for-attentionquest_ordering)** | `prioritize-what-competes-for-attention:quest_ordering` | Composes the hub's stated_fields arm (called through hubofhubs.api) and overrides only Quest's own rules. Everything generic is the hub's: what the person stated, a blocked item after the unblocked, the deadline, the age of an ask, people waiting, what answering an ask or reaching a milestone frees, effort, met milestones and the batch limit. What Quest adds, handed to the hub in the fields it reads: a person's rank map with the creator's legacy rank counting only for the creator, open asks before goals before ideas for the work to start, the shorter goal horizon before the deadline, completed goals after open ones, a goal the AI rep handles after the person's own, undated asks put to the person newest first, a metric measured longest ago first. It orders the three subjects of the hub (work, asks, goals) and three goal levels: solution milestones, a quest's period goals and the day's goals, which are tasks. Scheduling a day has no rule or case in Quest yet and is not ordered here. One to one: a period goal is the milestone of the solution it is for, linked by Quest's spec_solution_id (a goal's spec_metric_id and metric_target_value are optional), and is ordered as that milestone, with no ranking of its own. | [`quest_ordering.py`](quest_ordering.py) | selected | `@esoi/evolve-python-code` |

## Where to go next

- Up: [quest_ai_runner](../../README.md)
- Intent: [Quest Consciousness](../README.md)
- Repository: [top README](../../../README.md)
- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)

*Generated from the CSV files in this folder by `esoi readmes`. Edit the CSV files, not this page.*
