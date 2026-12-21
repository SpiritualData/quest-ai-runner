# Specifications of model_plumbing

**Model Plumbing**
*Generated from the CSV files in this folder by `esoi check --write-docs` (or `esoi specs pages`). You may edit the fields below, here on GitHub or in an editor: write each field as `**Name**: text`, a list as bullets, a new specification as a `### new` heading with its fields under the kind it belongs to. A field written by a person carries `[human]` inside its bold name (generated; leave it as it is). Then run `esoi specs apply`, which writes your changes into the CSV files; `esoi check` reports a page with changes not yet applied. Lines that start with `>` are generated and are not read back.*

**Go to**: [Overview of this folder](README.md) · Parent intent: [World](../SPECS.md#world)

## Intent

### model_plumbing

<!-- esoi-base: name=84f7f436 vision_statement=6fb900ec opportunities=c3d0e2bf solution_coherence=a913fcf0 implements=b6c95c58 disadvantages=335b7404 advantages=ca968a0e description=539567c7 -->

**Name:** Model Plumbing

**Vision statement:** Each question to a model goes to the tier that earns its cost.

**Opportunities:** Models change faster than the assistant does, so choosing the tier by measurement and keeping the vendor behind one caller lets a better model run as it appears.

**Solution coherence:** Model Plumbing asks a model through one path whose model can change unseen. Model Tier Chooser picks the model that earns its cost for each tier. Vendor Model Caller asks the chosen model of its vendor.

**Implements:** [send-model-calls-through-one-path](../SPECS.md#send-model-calls-through-one-path) (Send model calls through one path)

**Disadvantages:** The justification of each call (the prompt spec registry) is measured apart, so a call that is not justified is found by that metric and not refused here.

**Advantages:** QAR adds no model path of its own, so a change in the hub's path reaches every part at once.

**Description:** The hub's arm, selected as it is: every model call asks through the vendor caller and the tier chooser measured best for the tier.

> Not filled in (add a line such as `**Solution diagram:** text` to fill one): Solution diagram.

## Problems

None yet.

## Ideals

None yet.

## Solutions

None yet.

## Metrics

### Metric for Choose a model for each tier

<!-- esoi-base: purpose=c73f2844 cascading_conditionals=4a64665a formula=99ce181c cascading_conditionals_when=baf05e46 solution_ids=258a2881 measuring_solution_ids=ef3edf3e command=cbefa8b1 parent_metric_ids=3dfed14b -->

**Metric id:** metric-choose-a-model-tier · **Measures:** [choose-a-model-for-each-tier](../../../esoi/transitional-hub-parts/SPECS.md#choose-a-model-for-each-tier)

**Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness))
> - **scripted-check** ([scripted-check](../../self/measuring_methods/SPECS.md#scripted-check))

**Purpose:** The pass rate, passed cases out of cases run, of the live implementation on the rule's cases, recorded as a row of the results file pinned to the commit and the cases hash; a rule holds or does not, so the implementations are never ranked and a deliberately broken baseline must fail the same cases. Cannot see: Measures that the right model is chosen, not that it was the cheapest one that still succeeded, which needs live runs.

**Cascading conditionals:**
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When:** the qar_selection offline arm of choose_a_model_tier runs the whole case set with no model call

**Solution ids:**
- [choose-a-model-for-each-tier](../../../esoi/transitional-hub-parts/SPECS.md#choose-a-model-for-each-tier) (Choose a model for each tier)

**Measuring solution ids:**
- [measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)
- [scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)

**Command:** esoi run choose_a_model_tier --impl qar_selection

**Parent metric ids:**
- [metric-keep-a-working-stream](../../intelligence/SPECS.md#metric-for-plan-and-respond-to-a-request)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Expiration, Parameters, Ideal ids.
