# World

**Vision statement:** What lies beyond a person's Quest reaches the AI through one measured path.

Breadcrumb: [Top](../../esoi/README.md) > World

This sub-intent is an implementation of the solution `quest-world` of its parent intent [`quest-ai-runner`](../../esoi/README.md).

**Opportunities:** Models, search backends and tools change faster than the assistant does, so reaching them through one measured path lets the best one run as they move.

**Description:** Research and reach: the outside world answered from public research, and a request placed inside or outside the readable sources.

**Advantages:** Research and reach are reached through one handle, with each seat built only when a line uses it.

**Disadvantages:** Each line only hands a request to its member, so it adds a hop and no logic of its own.

**Artifacts:** [quest_ai_runner/world/flow.py](flow.py)

## Already decided

These hold until whoever decided changes them (`esoi override`). Don't start on what was ruled out: ask them first.

- **[Use the best tool of each category](SPECS.md#use-the-best-tool-of-each-category):** Ruled out: Coding Agent, Reach Described in the Prompt (Today), because: The old request loop is removed and the hub's request flow answers every turn and task. Last commit holding this code: fadee15a21e828bd4f9692a5184be5aca2207b3a
  - Ruled out: Scripted Ideal Decisions, No Model Call (Offline), because: The old request loop is removed and the hub's request flow answers every turn and task. Last commit holding this code: fadee15a21e828bd4f9692a5184be5aca2207b3a

## How the solutions fit together

World is how the assistant learns what lies outside it and acts on it. Model Plumbing asks a model through one measured path. Science answers from public research with its source shown. Tools lets the assistant use the tool of each category the person's authority allows.

## Definitions

- **Hub** ([defined in Quest AI Runner](../../esoi/README.md)): The AI Hub of Hubs, the shared library that does the thinking any product could use: choosing what to read, planning, calling AI models, checking the work and learning from corrections.
- **Quest** ([defined in Quest AI Runner](../../esoi/README.md)): The app where a person keeps what they are working toward, with its goals, habits, notes and tasks.
- **A quest** ([defined in Quest AI Runner](../../esoi/README.md)): One thing a person is working toward in Quest, with everything recorded about it.
- **Representative** ([defined in Quest AI Runner](../../esoi/README.md)): The AI character that answers for a person or a team in Quest.

## Code view

Each solution as a function call: inputs by position, parameters by name, outputs on the left.

```python
send_model_calls_through_one_path()
bring_in_public_science()
use_the_best_tool_of_each_category()
```

## Solutions

### [Send model calls through one path](SPECS.md#send-model-calls-through-one-path) ([`send-model-calls-through-one-path`](SPECS.md#send-model-calls-through-one-path))

- **Uses:** `@esoi/evolve-python-code`, [Choose a model for each tier](model_plumbing/SPECS.md#choose-a-model-for-each-tier), [Call a vendor's model](model_plumbing/SPECS.md#call-a-vendors-model)
- **Used by:** [Take in Quest requests](../consciousness/SPECS.md#quest-requests), [Call a vendor's model](model_plumbing/SPECS.md#call-a-vendors-model), [Fence what the assistant reaches and changes](../README.md)
- **Entry call:** No entry declared
- **Selected implementation:** **[Model Plumbing](model_plumbing/README.md):** The hub's arm, selected as it is: every model call asks through the vendor caller and the tier chooser measured best for the tier.
- **Latest result:** Registry Plus Per-Call Ablation against the Owner Metric (Proposed) (`spec_registry_ablation`), 0% (0 of 15 cases), 2026-12-21
- **Metric:** **[Measure implementations on real cases](../self/SPECS.md#metric-for-send-model-calls-through-one-path-justified-model-spend):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.5), (resource-metering, 0.5)]
  - **Measured by:**
    - **[measurement-harness](../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[resource-metering](../self/measuring_methods/SPECS.md#resource-metering)**
- **Metric:** **[Measure implementations on real cases](../self/SPECS.md#metric-for-send-model-calls-through-one-path-qme8):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 1)]
  - **Measured by:**
    - **[measurement-harness](../self/measuring_methods/SPECS.md#measurement-harness)**
- **Metric:** **[Measure implementations on real cases](../self/SPECS.md#metric-for-send-model-calls-through-one-path-track-usage-and-cost):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]
  - **Measured by:**
    - **[measurement-harness](../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[scripted-check](../self/measuring_methods/SPECS.md#scripted-check)**

### [Bring in public science](SPECS.md#bring-in-public-science) ([`bring-in-public-science`](SPECS.md#bring-in-public-science))

- **Uses:** [Give each request the person's own Quest context](../body/SPECS.md#quest-context), [Search the web](science/SPECS.md#search-the-web), `@esoi/evolve-python-code`
- **Used by:** [Fence what the assistant reaches and changes](../README.md)
- **Entry call:** `quest_ai_runner.run("bring-in-public-science", 'meditation and attention')`
- **Selected implementation:** **[Science](science/README.md):** World questions are answered from the model's knowledge and snippet-first web research, and the answer check flags claims the turn's reads do not support and rewrites them once with their basis.
- **Latest result:** `science`, 100% (9 of 9 cases), 2026-11-03
- **Metric:** **[Measure implementations on real cases](../../esoi/SPECS.md#metric-for-bring-in-public-science):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.5), (labelled-answer-check, 0.5)]
  - **Measured by:**
    - **[measurement-harness](../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[labelled-answer-check](../self/measuring_methods/SPECS.md#labelled-answer-check)**

### [Use the best tool of each category](SPECS.md#use-the-best-tool-of-each-category) ([`use-the-best-tool-of-each-category`](SPECS.md#use-the-best-tool-of-each-category))

- **Uses:** [Call a vendor's model](model_plumbing/SPECS.md#call-a-vendors-model), [Declare and read request sources](../body/SPECS.md#declare-and-read-request-sources), `@esoi/evolve-python-code`, [Judge the assistant by a person's whole day](../README.md)
- **Used by:** [State an account as it is now](../../esoi/quest-holdings-declaration/SPECS.md#quest-account-truth), [Fence what the assistant reaches and changes](../README.md)
- **Entry call:** `quest_ai_runner.run("use-the-best-tool-of-each-category", 'Send the launch note to the whole team')`
- **Selected implementation:** None selected
- **Metric:** **[Measure implementations on real cases](../SPECS.md#metric-for-use-the-best-tool-of-each-category):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.3333), (when-metrics-are-run, 0.3333), (resource-metering, 0.3333)]
  - **Measured by:**
    - **[measurement-harness](../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[when-metrics-are-run](../self/measuring_methods/SPECS.md#when-metrics-are-run)**
    - **[resource-metering](../self/measuring_methods/SPECS.md#resource-metering)**

#### Top implementations of Use the best tool of each category

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Scripted Ideal Decisions, No Model Call (Offline) (`scripted_ideal`, retired) | 100% (12 of 12 cases) | free |  |
| 2 | Rules Only, No Model (Floor) (`rules_only`) | 83% (10 of 12 cases) | free |  |

How sure: not yet. The lead of `scripted_ideal` over `rules_only` could be chance, and more cases would settle it.

**How it is scored:** **[Measure implementations on real cases](../SPECS.md#metric-for-use-the-best-tool-of-each-category)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

## One level below

This intent is implemented by the sub-intents and solutions below it; each shows whether it goes deeper. A link to SPECS.md goes to a solution with no page of its own: its full specification, with its implementations, is there.

- **[Model Plumbing](model_plumbing/README.md)** (sub-intent): Each question to a model goes to the tier that earns its cost.
- **[Science](science/README.md)** (sub-intent): What a request needs from beyond the person's own material comes from the world, with its source.
- **[Tools](tools/README.md)** (sub-intent): The AI acts only through tools the person's authority allows.
- **[Use the best tool of each category](SPECS.md#use-the-best-tool-of-each-category)**

## Solutions from a library

- [Send model calls through one path](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/world/README.md) (`send-model-calls-through-one-path`): The one measured path every part uses to ask a model: the Model Tier Chooser picks the model for a tier and the Vendor Model Caller reaches the vendor and steps to the next provider when one fails. Adopted from the library `hub`.
- [Bring in public science](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/world/README.md) (`bring-in-public-science`): Looks up what public research says and returns observations a reader can cite. Adopted from the library `hub`.
- [Use the best tool of each category](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/world/README.md) (`use-the-best-tool-of-each-category`): What the AI can use or do outside the system, grouped by category. Adopted from the library `hub`.

## Metrics

- **[Measure implementations on real cases](SPECS.md#metric-for-fence-what-the-assistant-reaches-and-changes):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.

## Specification files

- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)
- Specifications: [intent.csv](intent.csv), [solutions.csv](solutions.csv), [implementations.csv](implementations.csv), [metrics.csv](metrics.csv)

*Generated from the CSV files beside this page by `esoi readmes`. Edit the CSV files, not this page.*
