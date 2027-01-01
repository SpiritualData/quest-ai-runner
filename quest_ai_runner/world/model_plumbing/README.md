# Model Plumbing

**Vision statement:** Each question to a model goes to the tier that earns its cost.

Breadcrumb: [Top](../../../esoi/README.md) > [World](../README.md) > Model Plumbing

This sub-intent is an implementation of the solution `send-model-calls-through-one-path` of its parent intent [`world`](../README.md).

**Opportunities:** Models change faster than the assistant does, so choosing the tier by measurement and keeping the vendor behind one caller lets a better model run as it appears.

**Description:** The hub's arm, selected as it is: every model call asks through the vendor caller and the tier chooser measured best for the tier.

**Advantages:** QAR adds no model path of its own, so a change in the hub's path reaches every part at once.

**Disadvantages:** The justification of each call (the prompt spec registry) is measured apart, so a call that is not justified is found by that metric and not refused here.

## How the solutions fit together

Model Plumbing asks a model through one path whose model can change unseen. Model Tier Chooser picks the model that earns its cost for each tier. Vendor Model Caller asks the chosen model of its vendor.

## Definitions

- **Hub** ([defined in Quest AI Runner](../../../esoi/README.md)): The AI Hub of Hubs, the shared library that does the thinking any product could use: choosing what to read, planning, calling AI models, checking the work and learning from corrections.
- **Quest** ([defined in Quest AI Runner](../../../esoi/README.md)): The app where a person keeps what they are working toward, with its goals, habits, notes and tasks.
- **A quest** ([defined in Quest AI Runner](../../../esoi/README.md)): One thing a person is working toward in Quest, with everything recorded about it.
- **Representative** ([defined in Quest AI Runner](../../../esoi/README.md)): The AI character that answers for a person or a team in Quest.

## Code view

Each solution as a function call: inputs by position, parameters by name, outputs on the left.

```python
choose_a_model_for_each_tier()
call_a_vendors_model()
```

## Solutions

### [Choose a model for each tier](SPECS.md#choose-a-model-for-each-tier) ([`choose-a-model-for-each-tier`](SPECS.md#choose-a-model-for-each-tier))

- **Uses:** `@esoi/evolve-python-code`
- **Used by:** [Signal risks before risky steps](../../intelligence/SPECS.md#signal-risks-before-risky-steps), [Send model calls through one path](../SPECS.md#send-model-calls-through-one-path)
- **Entry call:** `quest_ai_runner.run("choose-a-model-for-each-tier", {'available': ['anthropic']})`
- **Selected implementation:** **[Live Tier Registry](model_tier_chooser/SPECS.md#choose-a-model-for-each-tiermodel_registry):** Maps a tier name to the newest live model id by bucketing a provider's latest-first list by family, caching the result, using a last-known fallback only when the live list is empty, and exposing the next lower tier and vision capability.
- **Metric:** **[Measure implementations on real cases](SPECS.md#metric-for-choose-a-model-for-each-tier):** The pass rate, passed cases out of cases run, of the live implementation on the rule's cases, recorded as a row of the results file pinned to the commit and the cases hash; a rule holds or does not, so the implementations are never ranked and a deliberately broken baseline must fail the same cases. Cannot see: Measures that the right model is chosen, not that it was the cheapest one that still succeeded, which needs live runs.
  - **Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]
  - **Measured by:**
    - **[measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)**

#### Top implementations of Choose a model for each tier

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Live Selection Evaluation Arm (`qar_selection`) | 100% (42 of 42 cases) | free |  |

**How it is scored:** **[Measure implementations on real cases](SPECS.md#metric-for-choose-a-model-for-each-tier)**. The pass rate, passed cases out of cases run, of the live implementation on the rule's cases, recorded as a row of the results file pinned to the commit and the cases hash; a rule holds or does not, so the implementations are never ranked and a deliberately broken baseline must fail the same cases.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### [Call a vendor's model](SPECS.md#call-a-vendors-model) ([`call-a-vendors-model`](SPECS.md#call-a-vendors-model))

- **Uses:** [Send model calls through one path](../SPECS.md#send-model-calls-through-one-path), `@esoi/evolve-python-code`
- **Used by:** [Judge the assistant by a person's whole day](../../README.md), [Take in Quest requests](../../consciousness/SPECS.md#quest-requests), [Hand off a goal](../../../esoi/request-and-decision-routing/SPECS.md#hand-off-a-goal), [Plan and respond to a request](../../intelligence/SPECS.md#plan-and-respond-to-a-request), [Work from the person's quests](../../intelligence/SPECS.md#quest-intents), [Use the best tool of each category](../SPECS.md#use-the-best-tool-of-each-category), [Describe an attachment](../../consciousness/request_intake/SPECS.md#describe-an-attachment), [Translate success into metrics](../../intelligence/critical_thinking/SPECS.md#translate-success-into-metrics), [Signal risks before risky steps](../../intelligence/SPECS.md#signal-risks-before-risky-steps), [Digest records for a need](../../intelligence/subconscious/SPECS.md#digest-records-for-a-need), [Change a quest as asked, once](../tools/SPECS.md#quest-change-executor), [Plan a request into pieces](../../intelligence/mind/SPECS.md#plan-a-request-into-pieces), [Send model calls through one path](../SPECS.md#send-model-calls-through-one-path)
- **Entry call:** `quest_ai_runner.run("call-a-vendors-model", ...)`
- **Selected implementation:** **[Prefix-Routing Multi-Provider](vendor_model_caller/SPECS.md#call-a-vendors-modelmulti_provider):** Wraps a primary provider and a set of vendor providers, routes each call by model-name prefix, steps down a tier when a quota error occurs, and applies shared retry for transient errors. Callers see one provider.
- **Metric:** **[Measure implementations on real cases](../../../esoi/SPECS.md#metric-for-call-a-vendors-model):** The pass rate, passed cases out of cases run, of each implementation on the same cases, with the recorded cost as the tie-break; each run is one row of the results file pinned to the commit and the cases hash, and the leaderboard compares rows only when the hash matches. Cannot see: The price table covers input tokens only, and no live latency or pass rate per tier is seen, which needs real calls at each tier.
  - **Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]
  - **Measured by:**
    - **[measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)**

#### Top implementations of Call a vendor's model

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Prefix-Routing Multi-Provider (`multi_provider`) | 100% (112 of 112 in 2 runs of 56 cases) | free | selected |
| 2 | Single Flat Provider Floor (`single_provider`) | 29% (32 of 112 in 2 runs of 56 cases) | free |  |

How sure: the lead of `multi_provider` is large enough to expect it on other cases like these.

**How it is scored:** **[Measure implementations on real cases](../../../esoi/SPECS.md#metric-for-call-a-vendors-model)**. The pass rate, passed cases out of cases run, of each implementation on the same cases, with the recorded cost as the tie-break; each run is one row of the results file pinned to the commit and the cases hash, and the leaderboard compares rows only when the hash matches.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

## One level below

This intent is implemented by the sub-intents and solutions below it; each shows whether it goes deeper. A link to SPECS.md goes to a solution with no page of its own: its full specification, with its implementations, is there.

- **[Choose a model for each tier](SPECS.md#choose-a-model-for-each-tier)**
- **[Call a vendor's model](SPECS.md#call-a-vendors-model)**

## Solutions from a library

- [Choose a model for each tier](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/world/model_plumbing/README.md) (`choose-a-model-for-each-tier`): Picks, for each of the four model tiers (fast, balanced, quality, best), the provider, model and reasoning effort that is the cheapest and fastest of the arms at least as good as the tier's held default on public evaluations (capability only for best); which tier each call role uses is decided by the role-tier metric (role_tiers.csv over role_tier_metrics.csv): for a per-call role the lowest tier unless the next tier up shows a significant gain on the public evaluations that speak to the role's kind of call, with the owner's hard constraints applied after (connected system operations stays on quality by a stated constraint: a wrong operation on a connected system can have a significant downstream effect and no measurement of the tiers on such operations exists); for every deep-run role (deep-work sessions, the main session, sub-agents, the resumed turn after the check, and file editing, which is judged on its own recorded component instead of the deep-work cases, only on a run within 90 days under the model the tier names that day) the cheapest tier whose recorded pass rate on the deep-work cases meets the sufficiency bar, raised only by the person (the current request, then standing guidance on model tiers) or, for one failed task, by the planner one rung with a recorded reason. Adopted from the library `hub`.
- [Call a vendor's model](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/world/model_plumbing/README.md) (`call-a-vendors-model`): Plans, answers and lists models for one vendor, or for several through a router that steps to the next model when a provider fails. Adopted from the library `hub`.

## Specification files

- Specifications beside the code: [quest_ai_runner/world/model_plumbing/model_tier_chooser](model_tier_chooser/README.md), [quest_ai_runner/world/model_plumbing/vendor_model_caller](vendor_model_caller/README.md)
- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)
- Specifications: [intent.csv](intent.csv), [solutions.csv](solutions.csv), [metrics.csv](metrics.csv)
- This intent's solutions, problems and ideals are kept in the folders beside the code listed above; `esoi specs where ID` names the file of any specification

*Generated from the CSV files beside this page by `esoi readmes`. Edit the CSV files, not this page.*
