# Specifications of esoi_application

*Generated from the CSV files in this folder by `esoi check --write-docs` (or `esoi specs pages`). You may edit the fields below, here on GitHub or in an editor: write each field as `**Name**: text`, a list as bullets, a new specification as a `### new` heading with its fields under the kind it belongs to. A field written by a person carries `[human]` inside its bold name (generated; leave it as it is). Then run `esoi specs apply`, which writes your changes into the CSV files; `esoi check` reports a page with changes not yet applied. Lines that start with `>` are generated and are not read back.*

**Go to**: [Overview of this folder](README.md) · Part of intent: [Critical Thinking](../SPECS.md#critical_thinking)

## Metrics

### metric-spec-selection

<!-- esoi-base: record=5dc736eb cascading_conditionals=59985653 cascading_conditionals_when=db9fd9d1 solution_ids=b7757a2d measuring_solution_ids=b3bcafd0 parameters=ac8fff3f command=6a53a7c7 parent_metric_ids=bcf2d507 -->

**Record**: Cases passed out of cases run for each implementation on the same labelled requests (every expected id present, no more than a ceiling returned), per kind, one row per run in the results log pinned to the commit and the case hash. Every model call is a real one, so a run costs real tokens and the pass rate moves a little between runs. The scripted-judge plumbing checks (batching, invented ids, failed calls) are unit tests, not this metric. The leaderboard ranks the arms by a balanced score of accuracy, cost and time, weighted in esoi.toml [balance.spec_selection]. Cannot see: The scripted-judge plumbing checks (batching, invented ids, failed calls) are unit tests, not this metric.

**Cascading conditionals**:
- idea [kind=idea | scale=default | tier=1]
  - **When**: a new alternative is described: rate its description on the five questions of the scale before it is built
- offline [sample=full | real=no | gate=competitive | tier=2]
  - **When**: the lexical_vector offline arm of spec_selection runs the whole case set with no model call, validating the cases and scorer before any model is paid for
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When**: a single real case runs end to end and is hand-read
- live [real=yes | max-age-days=90 | tier=4]
  - **When**: a person approved the spend under the metric run policy

**Solution ids**:
- [spec-selection](../../subconscious/context_retriever/SPECS.md#spec-selection) (Spec Selection)

**Measuring solution ids**:
- [measurement-harness](../../../self/measuring_methods/SPECS.md#measurement-harness)
- [reference-set-check](../../../self/measuring_methods/SPECS.md#reference-set-check)
- [resource-metering](../../../self/measuring_methods/SPECS.md#resource-metering)
- [when-metrics-are-run](../../../self/measuring_methods/SPECS.md#when-metrics-are-run)

**Parameters**: {"measurement-harness": "Labelled requests over the real index of the ESOI repository's records, with a real cheap-model judge and a real local vector search, reported per kind. A case passes when the request is answered with the records it concerns (and with nothing when no record concerns it) without returning a crowd. Every model call is a real one, so a run costs real tokens and the pass rate moves a little between runs. The leaderboard ranks the arms by a balanced score of accuracy (70%), cost (15%) and time (15%) set in the balance table.", "reference-set-check": "A case needs every expected record id present; nothing is forbidden beyond the crowd; no more than a ceiling of records may be returned. A request no record concerns must return nothing.", "resource-metering": "A case is worth at most half a cent ($0.005) and 10 seconds; an arm that spends the whole of either gets zero for it. Cost and time per case are part of the balanced score.", "when-metrics-are-run": "Every model call is real, so a run costs real tokens. The stages with real calls (a single case, then live) are the ones that spend. No spend cap is stated."}

**Command**: esoi run spec_selection --impl lexical_vector_gated; esoi run spec_selection --impl lexical_vector_llm; esoi run spec_selection --impl lexical_vector; esoi run spec_selection --impl lexical_only

**Parent metric ids**:
- [metric-think-critically](../../../SPECS.md#metric-think-critically)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Name**: text` to fill one): Name, Purpose, Limitations, Expiration, Ideal ids.

### metric-work-classification

<!-- esoi-base: record=64884a6f cascading_conditionals=3f5ecc17 cascading_conditionals_when=3fbcc68e solution_ids=21aff281 measuring_solution_ids=cd4c6f6b parameters=33d574b3 command=da65d587 -->

**Record**: Share of progress-case replay runs whose deliverable was filed under a solution whose name holds one of the case's expected_solution_terms (a created solution read from the run's recorded insert, else the solution the queued brief names). Every run weighs the same; fixed before scoring. Cannot see: A picked existing solution is seen only through the brief's 'The solution:' line, which older briefs lack; the expected terms are a keyword set per case.

**Cascading conditionals**:
- offline [real=no | sample=full | gate=all-pass | tier=2]
  - **When**: saved overlay replay records of the progress cases are scored by code, no model call and no new chat turn
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When**: one progress case is replayed end to end on the overlay (its queued task run the way the lane runs it) and its record is scored and hand-read

**Solution ids**:
- [esoi-application](../SPECS.md#esoi-application) (ESOI Application)

**Measuring solution ids**:
- [measurement-harness](../../../self/measuring_methods/SPECS.md#measurement-harness)
- [labelled-answer-check](../../../self/measuring_methods/SPECS.md#labelled-answer-check)

**Parameters**: {"measurement-harness": "Part 1 of work quality: the work a milestone needs is classified to the solution it belongs to (picked among the quest's records, or created when none fits), so the deliverable has its own records, metric and rubric. Cases are the progress-case replay runs; a run passes when its deliverable was filed under a solution whose name holds one of the case's expected solution terms. Every run weighs the same; the weighting is fixed before scoring.", "labelled-answer-check": "Each case is labelled with a keyword set of expected solution terms. A created solution is read from the run's recorded insert; otherwise the solution the queued brief names is used. Other accepted answers: any solution whose name holds one of the terms. Whether the implementation learns from the labels is not stated."}

**Command**: python evaluation/components/chat_quality/work_parts.py --records <records folder> --dataset <private dataset folder>

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Name**: text` to fill one): Name, Purpose, Limitations, Expiration, Ideal ids, Parent metric ids.

### metric-work-esoi-application

<!-- esoi-base: record=00c110d1 cascading_conditionals=3f5ecc17 cascading_conditionals_when=3fbcc68e solution_ids=21aff281 measuring_solution_ids=7fdade74 parameters=5d2414ac command=da65d587 -->

**Record**: Share of runs with a measured increment whose after is above its before (in the turn, or on the queued task's completion) and no failed DELIVERABLE RUBRIC item in the judge's verdict. Every run weighs the same; fixed before scoring. Each failing judged item is attributed to one part by work_parts.ITEM_PARTS. Cannot see: Uses the judge's item verdicts as recorded; a run whose keep was refused in the replay is measured on its attempted keep.

**Cascading conditionals**:
- offline [real=no | sample=full | gate=all-pass | tier=2]
  - **When**: saved overlay replay records of the progress cases are scored by code, no model call and no new chat turn
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When**: one progress case is replayed end to end on the overlay (its queued task run the way the lane runs it) and its record is scored and hand-read

**Solution ids**:
- [esoi-application](../SPECS.md#esoi-application) (ESOI Application)

**Measuring solution ids**:
- [measurement-harness](../../../self/measuring_methods/SPECS.md#measurement-harness)
- [response-quality](../SPECS.md#response-quality) (Response Quality)

**Parameters**: {"measurement-harness": "Part 2 of work quality: the agent carrying out ESOI on the solution produces a deliverable that meets the solution's own rubric, measured by a separate check before and after. A run passes when it has a measured increment whose after is above its before (in the turn, or on the queued task's completion) and no failed deliverable rubric item in the judge's verdict. Every run weighs the same; the weighting is fixed before scoring. Each failing judged item is attributed to one part of work quality.", "response-quality": "The judge reads the deliverable against the solution's own deliverable rubric, item by item, and its item verdicts are used as recorded. Good means every deliverable rubric item passes and the after reading beats the before reading."}

**Command**: python evaluation/components/chat_quality/work_parts.py --records <records folder> --dataset <private dataset folder>

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Name**: text` to fill one): Name, Purpose, Limitations, Expiration, Ideal ids, Parent metric ids.

### metric-work-harness

<!-- esoi-base: record=ccbf3960 cascading_conditionals=3f5ecc17 cascading_conditionals_when=3fbcc68e solution_ids=21aff281 measuring_solution_ids=554efb0d parameters=58e2d0b7 command=da65d587 -->

**Record**: Share of runs whose queued task produced a deliverable (a measured body or an attempted keep, no run error), or, with nothing queued, whose in-turn depth loop did not stop on its budget. Every run weighs the same; fixed before scoring. Cannot see: Does not yet weigh the run's time or cost; a deliverable that exists but is thin counts here and fails part 2.

**Cascading conditionals**:
- offline [real=no | sample=full | gate=all-pass | tier=2]
  - **When**: saved overlay replay records of the progress cases are scored by code, no model call and no new chat turn
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When**: one progress case is replayed end to end on the overlay (its queued task run the way the lane runs it) and its record is scored and hand-read

**Solution ids**:
- [esoi-application](../SPECS.md#esoi-application) (ESOI Application)

**Measuring solution ids**:
- [measurement-harness](../../../self/measuring_methods/SPECS.md#measurement-harness)

**Parameters**: {"measurement-harness": "Part 3 of work quality: the harness the work runs on (the deep agent the cascade selected, or the in-turn writer when none is wired) finishes with a deliverable within its budget. A run passes when its queued task produced a deliverable (a measured body or an attempted keep, no run error) or, with nothing queued, when its in-turn depth loop did not stop on its budget. Every run weighs the same; the weighting is fixed before scoring."}

**Command**: python evaluation/components/chat_quality/work_parts.py --records <records folder> --dataset <private dataset folder>

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Name**: text` to fill one): Name, Purpose, Limitations, Expiration, Ideal ids, Parent metric ids.
