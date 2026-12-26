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
- **Latest result:** Registry Read Together with the Code (Today) (`registry_scan`), 92% (256 of 278 cases), 2026-12-21
- **Metric:** **[Measure implementations on real cases](../../esoi/SPECS.md#metric-for-verify-system-integrity-qme7):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 1)]
  - **Measured by:**
    - **[measurement-harness](measuring_methods/SPECS.md#measurement-harness)**
- **Metric:** **[Measure implementations on real cases](../../esoi/SPECS.md#metric-for-verify-system-integrity-hub-of-hubs):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]
  - **Measured by:**
    - **[measurement-harness](measuring_methods/SPECS.md#measurement-harness)**
    - **[scripted-check](measuring_methods/SPECS.md#scripted-check)**
- **Metric:** **[Measure implementations on real cases](../../esoi/SPECS.md#metric-for-verify-system-integrity-qme9):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.5), (parent-confirmation, 0.5)]
  - **Measured by:**
    - **[measurement-harness](measuring_methods/SPECS.md#measurement-harness)**
    - **[parent-confirmation](measuring_methods/SPECS.md#parent-confirmation)**
- **Metric:** **[Measure implementations on real cases](../../esoi/SPECS.md#metric-for-verify-system-integrity-metric-earns-its-run):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]
  - **Measured by:**
    - **[measurement-harness](measuring_methods/SPECS.md#measurement-harness)**
    - **[scripted-check](measuring_methods/SPECS.md#scripted-check)**
- **Metric:** **[Measure implementations on real cases](../../esoi/SPECS.md#metric-for-verify-system-integrity-solution-coherence):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]
  - **Measured by:**
    - **[measurement-harness](measuring_methods/SPECS.md#measurement-harness)**
    - **[scripted-check](measuring_methods/SPECS.md#scripted-check)**
- **Metric:** **[Measure measurement quality](SPECS.md#metric-for-verify-system-integrity-specification-quality):** Ensures that people who rely on a measure, such as intent owners and metric authors, can trust its result to show whether a solution fulfils its role, repeatably and economically.
  - **Formula:** [(measure-measurement-quality, 0.5), (second-reading, 0.5)]
  - **Measured by:**
    - **[measure-measurement-quality](measuring_methods/SPECS.md#measure-measurement-quality)**
    - **[second-reading](measuring_methods/SPECS.md#second-reading)**
- **Metric:** **[Measure implementations on real cases](integrity/SPECS.md#metric-for-verify-system-integrity-verify-offline):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]
  - **Measured by:**
    - **[measurement-harness](measuring_methods/SPECS.md#measurement-harness)**
    - **[scripted-check](measuring_methods/SPECS.md#scripted-check)**
- **Metric:** **[Measure implementations on real cases](integrity/SPECS.md#metric-for-verify-system-integrity-keep-secrets-out):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]
  - **Measured by:**
    - **[measurement-harness](measuring_methods/SPECS.md#measurement-harness)**
    - **[scripted-check](measuring_methods/SPECS.md#scripted-check)**
- **Metric:** **[Measure implementations on real cases](integrity/SPECS.md#metric-for-verify-system-integrity-tag-solutions):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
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

- **[Measure implementations on real cases](SPECS.md#metric-for-judge-the-assistant-by-a-persons-whole-day-qme1):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use. (leader `reference_replies`, 331 of 331 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-judge-the-assistant-by-a-persons-whole-day-qme2):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
- **[Measure implementations on real cases](SPECS.md#metric-for-judge-the-assistant-by-a-persons-whole-day-qme3):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
- **[Measure implementations on real cases](SPECS.md#metric-for-judge-the-assistant-by-a-persons-whole-day-qme4):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
- **[Measure implementations on real cases](SPECS.md#metric-for-judge-the-assistant-by-a-persons-whole-day-qme5):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
- **[Measure implementations on real cases](SPECS.md#metric-for-judge-the-assistant-by-a-persons-whole-day-qme6):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
- **[Measure implementations on real cases](SPECS.md#metric-for-judge-the-assistant-by-a-persons-whole-day-qar-overall):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use. (leader `qar_overall.broken.latest_row_any_age:build`, 0 of 9 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-send-model-calls-through-one-path-justified-model-spend):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use. (leader `spec_registry`, 15 of 15 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-send-model-calls-through-one-path-qme8):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use. (leader `spec_registry`, 15 of 15 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-send-model-calls-through-one-path-track-usage-and-cost):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use. (leader `qar_usage`, 38 of 39 cases)
- and 1 more: all 11 are in [SPECS.md](SPECS.md#metrics)

## Specification files

- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)
- Specifications: [intent.csv](intent.csv), [solutions.csv](solutions.csv), [implementations.csv](implementations.csv), [metrics.csv](metrics.csv)

*Generated from the CSV files beside this page by `esoi readmes`. Edit the CSV files, not this page.*
