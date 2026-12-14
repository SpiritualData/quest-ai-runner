# esoi_application

Breadcrumb: [Top](../../../../esoi/README.md) > [Intelligence](../../README.md) > [Critical Thinking](../README.md) > esoi_application

Part of [Critical Thinking](../README.md)

## Metrics

- Specification selection pass rate (`metric-spec-selection`): Measures whether a request is answered with the records it concerns (and with nothing when no record concerns it) without returning a crowd, over the real index of the ESOI repository's records, with a real cheap-model judge and a real local vector search. (leader `lexical_vector_gated`, 70 of 76 cases)
- Work classification: the deliverable filed under the right solution (`metric-work-classification`): Part 1 of work quality: the work a milestone needs is classified to the solution it belongs to (picked among the quest's records, or created when none fits), so the deliverable has its own records, metric and rubric.
- ESOI application: the deliverable meets its solution's own rubric (`metric-work-esoi-application`): Part 2 of work quality: the agent carrying out ESOI on the solution produces a deliverable that meets the solution's own rubric, measured by a separate check before and after.
- Harness: the work ran to a deliverable within its budget (`metric-work-harness`): Part 3 of work quality: the harness the work runs on (the deep agent the cascade selected, or the in-turn writer when none is wired) finishes with a deliverable within its budget.

## Where to go next

- Up: [quest_ai_runner](../../../README.md)
- Intent: [Critical Thinking](../README.md)
- Repository: [top README](../../../../README.md)
- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)

*Generated from the CSV files in this folder by `esoi readmes`. Edit the CSV files, not this page.*
