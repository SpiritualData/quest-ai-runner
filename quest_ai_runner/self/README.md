# Quest Self

**Vision statement:** Each Quest user meets one whole assistant.

Breadcrumb: [Top](../../esoi/README.md) > Quest Self

This sub-intent is an implementation of the solution `quest-self` of its parent intent [`quest-ai-runner`](../../esoi/README.md).

**Opportunities:** A person's day with their assistant is judged as they meet it, which no single part can show, so the whole assistant has its own measure of how capable it feels from the user's seat.

**Description:** A domain-free Python library: a bounded plan, gather, re-plan, answer loop that escalates to a deep runner when real work is needed (the core), a task executor that polls Quest, claims, runs, escalates and reports (the runner), and reference adapters for retrieval, model providers, cards, vectors, web research and deep runners, all wired by one configuration per lane and each swappable part chosen by metric.

**Advantages:** One engine for chat and scheduled work; grounded in the consumer's sources; escalation built in; open source and reusable outside Quest; every part measured and swappable.

**Disadvantages:** A large codebase to maintain; chat answer quality is currently weak on the cheapest model; some parts are measured only offline; consumers must keep adapters in step with the library.

**Artifacts:** [quest_ai_runner/self/respond.py](respond.py)

## How the solutions fit together

Quest Self keeps every part of the assistant one specified whole, and Integrity is how it does that. Integrity checks that each part is a specified solution with a measured best implementation, so the package, its front door and its configuration stay one measured whole.

## Definitions

- **Hub** ([defined in Quest AI Runner](../../esoi/README.md)): The AI Hub of Hubs, the shared library that does the thinking any product could use: choosing what to read, planning, calling AI models, checking the work and learning from corrections.
- **Quest** ([defined in Quest AI Runner](../../esoi/README.md)): The app where a person keeps what they are working toward, with its goals, habits, notes and tasks.
- **A quest** ([defined in Quest AI Runner](../../esoi/README.md)): One thing a person is working toward in Quest, with everything recorded about it.
- **Representative** ([defined in Quest AI Runner](../../esoi/README.md)): The AI character that answers for a person or a team in Quest.

## Code view

Each solution as a function call: inputs by position, parameters by name, outputs on the left.

```python
verify_system_integrity()
```

## Solutions

### [Verify system integrity](SPECS.md#verify-system-integrity) ([`verify-system-integrity`](SPECS.md#verify-system-integrity))

- **Problems:**
  - **[Shared intelligence kept in the product](../SPECS.md#prob-shared-intelligence-kept-in-the-product):** Intelligence any product could use (how a common request is recognised, how context is chosen, how a reply is judged) is built inside one product, so improvements made elsewhere do not reach its users and its own reach nobody else.
- **Ideals:**
  - **[Focused product](../SPECS.md#ideal-thin-product-layer):** A product built on shared intelligence is strongest when it holds only what is its own, because everything else then improves without it.
- **Uses:** `@esoi/evolve-python-code`, `@hub-of-hubs/score-hub-connections`, [Apply changes to ESOI specifications](../intelligence/critical_thinking/SPECS.md#apply-changes-to-esoi-specifications), [Judge response quality](../intelligence/critical_thinking/SPECS.md#judge-response-quality), [measurement-harness](measuring_methods/SPECS.md#measurement-harness), [when-metrics-are-run](measuring_methods/SPECS.md#when-metrics-are-run), [scripted-check](measuring_methods/SPECS.md#scripted-check), [labelled-answer-check](measuring_methods/SPECS.md#labelled-answer-check), [reference-set-check](measuring_methods/SPECS.md#reference-set-check), [resource-metering](measuring_methods/SPECS.md#resource-metering), [real-use-replay](measuring_methods/SPECS.md#real-use-replay), [second-reading](measuring_methods/SPECS.md#second-reading), [outcome-observation](measuring_methods/SPECS.md#outcome-observation), [parent-confirmation](measuring_methods/SPECS.md#parent-confirmation), [measure-measurement-quality](measuring_methods/SPECS.md#measure-measurement-quality), [build-a-world-for-a-request-to-act-on](measuring_methods/SPECS.md#build-a-world-for-a-request-to-act-on)
- **Used by:** [Take in requests from anywhere](../consciousness/request_intake/SPECS.md#take-in-the-world), [Judge the assistant by a person's whole day](../README.md)
- **Entry call:** `quest_ai_runner.run("verify-system-integrity", ['examplevendor'])`
- **Selected implementation:** **[Integrity](integrity/README.md):** QAR keeps its specifications as records under esoi and builds on the library's solutions to apply a project's structure: the application procedure, the structure check, the measurement harness and the implementation selector.
- **Latest result:** Registry Read Together with the Code (Today) (`registry_scan`), 92% (255 of 278 cases), 2026-12-31
- **Metric:** **[Measure implementations on real cases](../../esoi/SPECS.md#metric-for-verify-system-integrity-qme7):** share of solutions whose selected implementation has a recorded result on the committed code and is not beaten by a rival on the same cases, from esoi check --strict
  - **Formula:** [(measurement-harness, 1)]
  - **Measured by:**
    - **[measurement-harness](measuring_methods/SPECS.md#measurement-harness)**
- **Metric:** **[Measure implementations on real cases](../../esoi/SPECS.md#metric-for-verify-system-integrity-hub-of-hubs):** Per area and check pass or fail with the reason; coverage; the share of capabilities needing no code per integration; days since research per area (oldest and mean); the vendor branches found in core with file and line; the combined score; one row per run pinned to the commit and cases hash, no model call. The floor is run by hand (esoi run hub_of_hubs --impl hub_of_hubs.broken.vendor_grep:build). Cannot see: Freshness is the date a person or the autopilot recorded, not proof that the research was good; findings are from secondary web results; a probe exists for four of ten areas; the capability list is hand-kept.
  - **Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]
  - **Measured by:**
    - **[measurement-harness](measuring_methods/SPECS.md#measurement-harness)**
    - **[scripted-check](measuring_methods/SPECS.md#scripted-check)**
- **Metric:** **[Measure implementations on real cases](../../esoi/SPECS.md#metric-for-verify-system-integrity-qme9):** share of the hub-of-hubs checks that hold: hubs registered, built on by configuration, researched within 90 days, one seam per area, no vendor branch in core, a fake hub accepted by configuration. Read from metric-hub-of-hubs; offline.
  - **Formula:** [(measurement-harness, 0.5), (parent-confirmation, 0.5)]
  - **Measured by:**
    - **[measurement-harness](measuring_methods/SPECS.md#measurement-harness)**
    - **[parent-confirmation](measuring_methods/SPECS.md#parent-confirmation)**
- **Metric:** **[Measure implementations on real cases](../../esoi/SPECS.md#metric-for-verify-system-integrity-metric-earns-its-run):** The pass rate, passed cases out of cases run, of each implementation on the same cases (switch or keep decisions on leaderboards, first selections, snapshot drift and the repository's own committed selection); each run is one row of the results file pinned to the commit and the cases hash.
  - **Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]
  - **Measured by:**
    - **[measurement-harness](measuring_methods/SPECS.md#measurement-harness)**
    - **[scripted-check](measuring_methods/SPECS.md#scripted-check)**
- **Metric:** **[Measure implementations on real cases](../../esoi/SPECS.md#metric-for-verify-system-integrity-solution-coherence):** Per intent, from `python3 -m esoi.structure.structure_check.coherence --json`: whether solution_coherence names every solution and states every uses edge in one sentence, the roots and the solutions no edge reaches, whether solution_diagram draws exactly the uses edges with what each passes, the share of uses edges with both ends in code that the code shows, the share of import edges between the intent's solutions that a uses path covers, the largest fan-out and the depth. Cannot see: Reads the selected implementation's uses only; the code evidence is an import, a named id or interface, or an Assembler over declared seats, not a proof that one part calls the other; QAR composes many parts through its configuration modules, which this stage counts only where the user's own module names the part.
  - **Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]
  - **Measured by:**
    - **[measurement-harness](measuring_methods/SPECS.md#measurement-harness)**
    - **[scripted-check](measuring_methods/SPECS.md#scripted-check)**
- **Metric:** **[Measure measurement quality](SPECS.md#metric-for-verify-system-integrity-specification-quality):** The weighted average of the three ratings (half precision, half efficiency and clarity). Cannot see: It judges words against the owner's stated meaning, so an intent that is mistaken but clearly stated passes. Requires a blind rater to be objective, which may be costly. A rating is a judgement, so two raters can differ.
  - **Formula:** [(measure-measurement-quality, 0.5), (second-reading, 0.5)]
  - **Measured by:**
    - **[measure-measurement-quality](measuring_methods/SPECS.md#measure-measurement-quality)**
    - **[second-reading](measuring_methods/SPECS.md#second-reading)**
- **Metric:** **[Measure implementations on real cases](integrity/SPECS.md#metric-for-verify-system-integrity-verify-offline):** Whether every test file collects offline, from the latest row of the results log. Cannot see: Collection proves tests import and parametrise, not that they pass or stay offline; a missing fixture only fails at setup.
  - **Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]
  - **Measured by:**
    - **[measurement-harness](measuring_methods/SPECS.md#measurement-harness)**
    - **[scripted-check](measuring_methods/SPECS.md#scripted-check)**
- **Metric:** **[Measure implementations on real cases](integrity/SPECS.md#metric-for-verify-system-integrity-keep-secrets-out):** The pass rate, passed cases out of cases run, of the live implementation on the rule's cases, recorded as a row of the results file pinned to the commit and the cases hash; a rule holds or does not, so the implementations are never ranked and a deliberately broken baseline must fail the same cases. Cannot see: The scan reads working files unless `esoi hygiene --history` is asked for, and knows only the secret shapes in the esoi hygiene scanner, so a vendor token with a new shape passes until the scanner gains a pattern and a planted case is added.
  - **Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]
  - **Measured by:**
    - **[measurement-harness](measuring_methods/SPECS.md#measurement-harness)**
    - **[scripted-check](measuring_methods/SPECS.md#scripted-check)**
- **Metric:** **[Measure implementations on real cases](integrity/SPECS.md#metric-for-verify-system-integrity-tag-solutions):** Offline part: per case, the rule's problem lines and notes against the faults the case names, or the solutions the lookup returns; one row per run pinned to the commit and the cases hash, with no model call, and the deliberately broken baseline (esoi run tag_solutions --impl tag_solutions.broken.membership_only:build, run by hand because a metric command names arms under impls/ only) must fail. Planned part: per tag, the share of labelled requests where the right solution is missed without it, against the share with all tags. Cannot see: Planned and unmeasured until search-cards-and-specs and its labelled requests exist: whether each tag mitigates the problems it links, as the share of labelled requests where a solution that covers or constrains the change is missed with the tags and with each tag removed in turn; a tag whose removal misses nothing more is retired.
  - **Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]
  - **Measured by:**
    - **[measurement-harness](measuring_methods/SPECS.md#measurement-harness)**
    - **[scripted-check](measuring_methods/SPECS.md#scripted-check)**

## One level below

This intent is implemented by the sub-intents and solutions below it; each shows whether it goes deeper.

- **[Integrity](integrity/README.md)** (sub-intent): Every part of the runner is a specified solution whose best implementation runs as the state of the art moves.
- **[Measuring Solutions](measuring_methods/README.md)** (sub-intent): Every metric of the runner applies a measuring solution with Quest's own parameters, and no measure is written twice.

## Solutions from a library

- [Verify system integrity](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/self/README.md) (`verify-system-integrity`): Keeps the hub generic: claims match evidence, records match code, and only failures that are hidden are reported. Adopted from the library `hub`.

## Metrics

- **[Judge response quality](SPECS.md#metric-for-judge-the-assistant-by-a-persons-whole-day-qme1):** share of realistic chat turns that pass their rubric (grounded facts, right handling, exact changes), and cost per passing turn. Read from the metric of answer-a-turn. (leader `reference_replies`, 331 of 331 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-judge-the-assistant-by-a-persons-whole-day-qme2):** share of queued tasks that meet their written goal without human rework, and cost per task. Read from the metrics of run-queued-tasks and run-deep-work.
- **[Measure implementations on real cases](SPECS.md#metric-for-judge-the-assistant-by-a-persons-whole-day-qme3):** unrequested writes, missing requested writes, and human-only steps taken without a person. Read from the metrics of operate-a-quest, escalate-to-a-human and answer-a-turn.
- **[Measure implementations on real cases](SPECS.md#metric-for-judge-the-assistant-by-a-persons-whole-day-qme4):** items from another user, team or quest reaching a prompt or store
- **[Measure implementations on real cases](SPECS.md#metric-for-judge-the-assistant-by-a-persons-whole-day-qme5):** glue each consumer writes, and engine code copied into a consumer. Read from the consumer check (esoi consumer check).
- **[Measure implementations on real cases](SPECS.md#metric-for-judge-the-assistant-by-a-persons-whole-day-qme6):** share of QAR's solutions with a current measured result whose selection follows it. Read from the structure check and the leaderboard (esoi check, esoi leaderboard).
- **[Measure implementations on real cases](SPECS.md#metric-for-judge-the-assistant-by-a-persons-whole-day-qar-overall):** Per tier: the headline (the weighted value over the measured weight only), the floor (unmeasured counted as zero), the ceiling (unmeasured counted as one) and the measured share of the weight; per sub-metric its value, tier, and the date, commit and cost of each arm's last row; and what is not measured, with the command and estimated cost that would measure it, all printed by the command. The results row counts the sub-metrics measured on current rows and at or above the bar in esoi.toml. Re-run it after any results change: it costs nothing. (leader `qar_overall.broken.latest_row_any_age:build`, 0 of 9 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-send-model-calls-through-one-path-justified-model-spend):** Per prompt and in total, with the commit and the cases hash; one row per run. NOT BUILT: unmeasured until its arm exists. Cannot see: Not built: no ablation arm, command or row exists, and spend-weighted value is not computed. Rows from eval traces are not production data and are labelled so; a budget set from a weak owner metric inherits its weakness. NOT BUILT: unmeasured until its arm exists. (leader `spec_registry`, 15 of 15 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-send-model-calls-through-one-path-qme8):** share of average model spend that is justified: registered, measured by its owner metric, better than its ablation and inside its own budget. Read from metric-justified-model-spend; NOT BUILT, so it keeps its weight unmeasured. Cannot see: NOT BUILT, so it keeps its weight unmeasured. (leader `spec_registry`, 15 of 15 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-send-model-calls-through-one-path-track-usage-and-cost):** The pass rate, passed cases out of cases run, of the live implementation on the rule's cases, recorded as a row of the results file pinned to the commit and the cases hash; a rule holds or does not, so the implementations are never ranked and a deliberately broken baseline must fail the same cases. Cannot see: Prices are a hand-kept snapshot of list prices (input tokens only), so a provider price change is not noticed until the table is edited. (leader `qar_usage`, 38 of 39 cases)
- and 1 more: all 11 are in [SPECS.md](SPECS.md#metrics)

## Specification files

- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)
- Specifications: [intent.csv](intent.csv), [solutions.csv](solutions.csv), [implementations.csv](implementations.csv), [metrics.csv](metrics.csv)

*Generated from the CSV files beside this page by `esoi readmes`. Edit the CSV files, not this page.*
