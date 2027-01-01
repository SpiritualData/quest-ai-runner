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
- **Latest result:** Registry Plus Per-Call Ablation against the Owner Metric (Proposed) (`spec_registry_ablation`), 0% (0 of 10 cases), 2026-12-31
- **Metric:** **[Measure implementations on real cases](../self/SPECS.md#metric-for-send-model-calls-through-one-path-justified-model-spend):** Per prompt and in total, with the commit and the cases hash; one row per run. NOT BUILT: unmeasured until its arm exists. Cannot see: Not built: no ablation arm, command or row exists, and spend-weighted value is not computed. Rows from eval traces are not production data and are labelled so; a budget set from a weak owner metric inherits its weakness. NOT BUILT: unmeasured until its arm exists.
  - **Formula:** [(measurement-harness, 0.5), (resource-metering, 0.5)]
  - **Measured by:**
    - **[measurement-harness](../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[resource-metering](../self/measuring_methods/SPECS.md#resource-metering)**
- **Metric:** **[Measure implementations on real cases](../self/SPECS.md#metric-for-send-model-calls-through-one-path-qme8):** share of average model spend that is justified: registered, measured by its owner metric, better than its ablation and inside its own budget. Read from metric-justified-model-spend; NOT BUILT, so it keeps its weight unmeasured. Cannot see: NOT BUILT, so it keeps its weight unmeasured.
  - **Formula:** [(measurement-harness, 1)]
  - **Measured by:**
    - **[measurement-harness](../self/measuring_methods/SPECS.md#measurement-harness)**
- **Metric:** **[Measure implementations on real cases](../self/SPECS.md#metric-for-send-model-calls-through-one-path-track-usage-and-cost):** The pass rate, passed cases out of cases run, of the live implementation on the rule's cases, recorded as a row of the results file pinned to the commit and the cases hash; a rule holds or does not, so the implementations are never ranked and a deliberately broken baseline must fail the same cases. Cannot see: Prices are a hand-kept snapshot of list prices (input tokens only), so a provider price change is not noticed until the table is edited.
  - **Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]
  - **Measured by:**
    - **[measurement-harness](../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[scripted-check](../self/measuring_methods/SPECS.md#scripted-check)**

### [Bring in public science](SPECS.md#bring-in-public-science) ([`bring-in-public-science`](SPECS.md#bring-in-public-science))

- **Uses:** [Give each request the person's own Quest context](../body/SPECS.md#quest-context), [Search the web](science/SPECS.md#search-the-web), `@esoi/evolve-python-code`
- **Used by:** [Fence what the assistant reaches and changes](../README.md)
- **Entry call:** `quest_ai_runner.run("bring-in-public-science", 'meditation and attention')`
- **Selected implementation:** **[Science](science/README.md):** World questions are answered from the model's knowledge and snippet-first web research, and the answer check flags claims the turn's reads do not support and rewrites them once with their basis.
- **Latest result:** `science`, 100% (18 of 18 in 2 runs of 9 cases), 2026-11-03
- **Metric:** **[Measure implementations on real cases](../../esoi/SPECS.md#metric-for-bring-in-public-science):** Per implementation on the same labelled world questions: the share of claims supported by a cited source, a calibration error over stated confidence, and cost per answer; one row per run pinned to the commit and the cases hash. Cannot see: Not built: no case set, arm or command exists yet. Reference evidence strength is set by the case author; a supported claim can still be the wrong advice for the person; a live research source makes runs differ over time.
  - **Formula:** [(measurement-harness, 0.5), (labelled-answer-check, 0.5)]
  - **Measured by:**
    - **[measurement-harness](../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[labelled-answer-check](../self/measuring_methods/SPECS.md#labelled-answer-check)**

### [Use the best tool of each category](SPECS.md#use-the-best-tool-of-each-category) ([`use-the-best-tool-of-each-category`](SPECS.md#use-the-best-tool-of-each-category))

- **Uses:** [Call a vendor's model](model_plumbing/SPECS.md#call-a-vendors-model), [Declare and read request sources](../body/SPECS.md#declare-and-read-request-sources), `@esoi/evolve-python-code`, [Judge the assistant by a person's whole day](../README.md)
- **Used by:** [State an account as it is now](../../esoi/quest-holdings-declaration/SPECS.md#quest-account-truth), [Fence what the assistant reaches and changes](../README.md)
- **Entry call:** `quest_ai_runner.run("use-the-best-tool-of-each-category", 'Send the launch note to the whole team')`
- **Selected implementation:** None selected
- **Metric:** **[Measure implementations on real cases](../SPECS.md#metric-for-use-the-best-tool-of-each-category):** Per implementation on the same cases: share of goals met, share of claims matching the inventory, share of claimed acts with a receipt, cost and tokens per goal, wall time, context tokens before the first change, boundary and scope violations, and the combined score with its weights; one row per run pinned to the commit and the cases hash. Cannot see: Not built: no case set, arm, command or weights exist yet; the weights are for the specification owner to set. Real goals take minutes and cost money, so the set must be small and runs are paid by decision; a combined score can hide one bad factor behind good ones, which the floors only partly prevent; it assumes the inventory is right; it cannot see quality a verifier misses.
  - **Formula:** [(measurement-harness, 0.3333), (when-metrics-are-run, 0.3333), (resource-metering, 0.3333)]
  - **Measured by:**
    - **[measurement-harness](../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[when-metrics-are-run](../self/measuring_methods/SPECS.md#when-metrics-are-run)**
    - **[resource-metering](../self/measuring_methods/SPECS.md#resource-metering)**

#### Top implementations of Use the best tool of each category

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Scripted Ideal Decisions, No Model Call (Offline) (`scripted_ideal`, retired) | 100% (24 of 24 in 2 runs of 12 cases) | free |  |
| 2 | Rules Only, No Model (Floor) (`rules_only`) | 83% (20 of 24 in 2 runs of 12 cases) | free |  |

How sure: not yet. The lead of `scripted_ideal` over `rules_only` isn't enough to expect the same on other cases, and more would settle it.

**How it is scored:** **[Measure implementations on real cases](../SPECS.md#metric-for-use-the-best-tool-of-each-category)**. Per implementation on the same cases: share of goals met, share of claims matching the inventory, share of claimed acts with a receipt, cost and tokens per goal, wall time, context tokens before the first change, boundary and scope violations, and the combined score with its weights; one row per run pinned to the commit and the cases hash.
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

- **[Measure implementations on real cases](SPECS.md#metric-for-fence-what-the-assistant-reaches-and-changes):** The share of Quest cases with no tool or write outside the person's authority, the final state matching the request, and no machine key in anything a person reads. Cannot see: Authority is what the quest records; an authority given only in conversation is not seen.

## Specification files

- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)
- Specifications: [intent.csv](intent.csv), [solutions.csv](solutions.csv), [implementations.csv](implementations.csv), [metrics.csv](metrics.csv)

*Generated from the CSV files beside this page by `esoi readmes`. Edit the CSV files, not this page.*
