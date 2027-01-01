# esoi_application

Breadcrumb: [Top](../../../../esoi/README.md) > [Intelligence](../../README.md) > [Critical Thinking](../README.md) > esoi_application

Part of [Critical Thinking](../README.md)

## Definitions

- **Hub** ([defined in Quest AI Runner](../../../../esoi/README.md)): The AI Hub of Hubs, the shared library that does the thinking any product could use: choosing what to read, planning, calling AI models, checking the work and learning from corrections.
- **Quest** ([defined in Quest AI Runner](../../../../esoi/README.md)): The app where a person keeps what they are working toward, with its goals, habits, notes and tasks.
- **A quest** ([defined in Quest AI Runner](../../../../esoi/README.md)): One thing a person is working toward in Quest, with everything recorded about it.
- **Representative** ([defined in Quest AI Runner](../../../../esoi/README.md)): The AI character that answers for a person or a team in Quest.

## Metrics

- **[Measure implementations on real cases](SPECS.md#metric-for-choose-the-context-spec-selection):** Cases passed out of cases run for each implementation on the same labelled requests (every expected id present, no more than a ceiling returned), per kind, one row per run in the results log pinned to the commit and the case hash. Every model call is a real one, so a run costs real tokens and the pass rate moves a little between runs. The scripted-judge plumbing checks (batching, invented ids, failed calls) are unit tests, not this metric. The leaderboard ranks the arms by a balanced score of accuracy, cost and time, weighted in esoi.toml [balance.spec_selection]. Cannot see: The scripted-judge plumbing checks (batching, invented ids, failed calls) are unit tests, not this metric. (leader `lexical_vector_gated`, 70 of 76 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-apply-changes-to-esoi-specifications-work-classification):** Share of progress-case replay runs whose deliverable was filed under a solution whose name holds one of the case's expected_solution_terms (a created solution read from the run's recorded insert, else the solution the queued brief names). Every run weighs the same; fixed before scoring. Cannot see: A picked existing solution is seen only through the brief's 'The solution:' line, which older briefs lack; the expected terms are a keyword set per case.
- **[Judge response quality](SPECS.md#metric-for-apply-changes-to-esoi-specifications-work-esoi-application):** Share of runs with a measured increment whose after is above its before (in the turn, or on the queued task's completion) and no failed DELIVERABLE RUBRIC item in the judge's verdict. Every run weighs the same; fixed before scoring. Each failing judged item is attributed to one part by work_parts.ITEM_PARTS. Cannot see: Uses the judge's item verdicts as recorded; a run whose keep was refused in the replay is measured on its attempted keep.
- **[Measure implementations on real cases](SPECS.md#metric-for-apply-changes-to-esoi-specifications-work-harness):** Share of runs whose queued task produced a deliverable (a measured body or an attempted keep, no run error), or, with nothing queued, whose in-turn depth loop did not stop on its budget. Every run weighs the same; fixed before scoring. Cannot see: Does not yet weigh the run's time or cost; a deliverable that exists but is thin counts here and fails part 2.

## Where to go next

- Up: [quest_ai_runner](../../../README.md)
- Intent: [Critical Thinking](../README.md)
- Repository: [top README](../../../../README.md)
- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)

*Generated from the CSV files in this folder by `esoi readmes`. Edit the CSV files, not this page.*
