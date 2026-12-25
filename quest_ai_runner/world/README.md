# World

**Vision statement:** What lies beyond a person's Quest reaches the AI through one measured path.

Breadcrumb: [Top](../../esoi/README.md) > World

This sub-intent is an implementation of the solution `quest-world` of its parent intent [`quest-ai-runner`](../../esoi/README.md).

**Opportunities:** Models, search backends and tools change faster than the assistant does, so reaching them through one measured path lets the best one run as they move.

**Description:** Research and reach: the outside world answered from public research, and a request placed inside or outside the readable sources.

**Advantages:** Research and reach are reached through one handle, with each seat built only when a line uses it.

**Disadvantages:** Each line only hands a request to its member, so it adds a hop and no logic of its own.

**Artifacts:** [quest_ai_runner/world/flow.py](flow.py)

## How the solutions fit together

World is how the assistant learns what lies outside it and acts on it. Model Plumbing asks a model through one measured path. Science answers from public research with its source shown. Tools lets the assistant use the tool of each category the person's authority allows.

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

- **Uses:** [Call a vendor's model](model_plumbing/SPECS.md#call-a-vendors-model), [Declare and read request sources](../body/SPECS.md#declare-and-read-request-sources), `@esoi/evolve-python-code`, [Hold the assistant to what a Quest user meets in a day](../README.md), [Plan a request into pieces](../intelligence/mind/SPECS.md#plan-a-request-into-pieces), [Delegate work to agent sessions](tools/SPECS.md#delegate-work-to-agent-sessions), [Edit files as asked](tools/SPECS.md#edit-files-as-asked), [Detect a stalled run](tools/SPECS.md#detect-a-stalled-run), [Write in names](tools/SPECS.md#write-in-names), [Change a quest as asked, once](tools/SPECS.md#quest-change-executor)
- **Used by:** [State an account as it is now](../../esoi/quest-holdings-declaration/SPECS.md#quest-account-truth), [Fence what the assistant reaches and changes](../README.md)
- **Entry call:** `quest_ai_runner.run("use-the-best-tool-of-each-category", 'Send the launch note to the whole team')`
- **Selected implementation:** **[Coding Agent, Reach Described in the Prompt (Today)](SPECS.md#use-the-best-tool-of-each-categorycoding_agent_prompt_reach):** Outside work runs on the coding agent through the deep runner, and the model infers what it can reach from each effector's own description in the planner prompt (the tool catalog's when-to-use text, the host's grounding).
- **Latest result:** Scripted Ideal Decisions, No Model Call (Offline) (`scripted_ideal`), 100% (12 of 12 cases), 2026-11-03
- **Metric:** **[Measure implementations on real cases](../SPECS.md#metric-for-use-the-best-tool-of-each-category):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.3333), (when-metrics-are-run, 0.3333), (resource-metering, 0.3333)]
  - **Measured by:**
    - **[measurement-harness](../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[when-metrics-are-run](../self/measuring_methods/SPECS.md#when-metrics-are-run)**
    - **[resource-metering](../self/measuring_methods/SPECS.md#resource-metering)**

## One level below

This intent is implemented by the sub-intents and solutions below it; each shows whether it goes deeper.

- **[Model Plumbing](model_plumbing/README.md)** (sub-intent): Each question to a model goes to the tier that earns its cost.
- **[Science](science/README.md)** (sub-intent): What a request needs from beyond the person's own material comes from the world, with its source.
- **[Tools](tools/README.md)** (sub-intent): The AI acts only through tools the person's authority allows.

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
