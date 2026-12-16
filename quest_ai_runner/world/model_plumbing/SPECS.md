# Specifications of model_plumbing

**Model Plumbing**
*Generated from the CSV files in this folder by `esoi check --write-docs` (or `esoi specs pages`). You may edit the fields below, here on GitHub or in an editor: write each field as `**Name**: text`, a list as bullets, a new specification as a `### new` heading with its fields under the kind it belongs to. A field written by a person carries `[human]` inside its bold name (generated; leave it as it is). Then run `esoi specs apply`, which writes your changes into the CSV files; `esoi check` reports a page with changes not yet applied. Lines that start with `>` are generated and are not read back.*

**Go to**: [Overview of this folder](README.md) · Parent intent: [World](../SPECS.md#world)

## Intent

### model_plumbing

<!-- esoi-base: name=84f7f436 vision_statement=6fb900ec implements=a154addd opportunities=c3d0e2bf disadvantages=335b7404 advantages=ca968a0e description=539567c7 solution_coherence=a913fcf0 -->

**Name**: Model Plumbing

**Vision statement**: Each question to a model goes to the tier that earns its cost.

**Implements**: [model-plumbing](../SPECS.md#model-plumbing) (Model Plumbing)

**Opportunities**: Models change faster than the assistant does, so choosing the tier by measurement and keeping the vendor behind one caller lets a better model run as it appears.

**Disadvantages**: The justification of each call (the prompt spec registry) is measured apart, so a call that is not justified is found by that metric and not refused here.

**Advantages**: QAR adds no model path of its own, so a change in the hub's path reaches every part at once.

**Description**: The hub's arm, selected as it is: every model call asks through the vendor caller and the tier chooser measured best for the tier.

**Solution coherence**: Model Plumbing asks a model through one path whose model can change unseen. Model Tier Chooser picks the model that earns its cost for each tier. Vendor Model Caller asks the chosen model of its vendor.

> Not filled in (add a line such as `**Solution diagram**: text` to fill one): Solution diagram.

## Solutions

> **Solutions of this intent at a glance** (generated)
>
> - [model-tier-chooser](#model-tier-chooser) Chosen now: [Live tier registry](model_tier_chooser/SPECS.md#model-tier-choosermodel_registry) (it is the one selected). The metric's leader is [Live selection evaluation arm](../../../evaluation/components/choose_a_model_tier/impls/SPECS.md#model-tier-chooserqar_selection).
> - [vendor-model-caller](#vendor-model-caller) Chosen now: [Prefix-routing multi-provider](vendor_model_caller/SPECS.md#vendor-model-callermulti_provider) (it is the one selected and the metric determines it best, 56 of 56 cases).

### model-tier-chooser

<!-- esoi-base: name=1d9fc529 metric_ids=b632b5ac implementations=383092b0 interface_name=7da016d5 selected=03ea82cc adopts=d3da67f1 -->

> Chosen now: [Live tier registry](model_tier_chooser/SPECS.md#model-tier-choosermodel_registry) (it is the one selected). The metric's leader is [Live selection evaluation arm](../../../evaluation/components/choose_a_model_tier/impls/SPECS.md#model-tier-chooserqar_selection).

**Name**: Model Tier Chooser

**Description**:

**Purpose**:

**Approach**:

**Measures of success**:

**Milestones**:

**Metric ids**:
- [metric-choose-a-model-tier](#metric-choose-a-model-tier)

**Implementations**:
- [qar_selection](../../../evaluation/components/choose_a_model_tier/impls/SPECS.md#model-tier-chooserqar_selection) (Live selection evaluation arm)
- [deep_model_selection](model_tier_chooser/SPECS.md#model-tier-chooserdeep_model_selection) (Hub tier rule for a deep run)
- [model_registry](model_tier_chooser/SPECS.md#model-tier-choosermodel_registry) (Live tier registry)
- [usage_limit](model_tier_chooser/SPECS.md#model-tier-chooserusage_limit) (Subscription allowance limit detector)
- [call_roles](model_tier_chooser/SPECS.md#model-tier-choosercall_roles) (Call roles over the hub's tier table)

**Interface name**: RegistryTierSelection

**Selected**: [model_registry](model_tier_chooser/SPECS.md#model-tier-choosermodel_registry) (Live tier registry)

**Adopts**: @hub/model-tier-chooser

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations**: text`.

> Not filled in (add a line such as `**Out of scope**: text` to fill one): Out of scope, Knowledge, Tags, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Problem ids, Ideal ids, Authoritative metric id, Change driver, Delegates to, Specializes.

### vendor-model-caller

<!-- esoi-base: name=9ae99b4f usage_notes=e4432ad5 metric_ids=8ee2aef7 implementations=75546843 interface_name=73b29271 selected=775e17be authoritative_metric_id=8ee2aef7 adopts=d4e6ae35 -->

> Chosen now: [Prefix-routing multi-provider](vendor_model_caller/SPECS.md#vendor-model-callermulti_provider) (it is the one selected and the metric determines it best, 56 of 56 cases).

**Name**: Vendor Model Caller

**Description**:

**Purpose**:

**Approach**:

**Measures of success**:

**Milestones**:

**Usage notes**: Call budget (spend/llm_budget.py): QAR_MAX_LLM_CALLS_PER_JOB (200) and QAR_MAX_LLM_CALLS_PER_HOUR (600) are applied by the hub call guard (hubofhubs.api.CallGuard), built from QAR_* variables in spend/llm_budget.py.

**Metric ids**:
- [metric-call-a-model](../../../esoi/SPECS.md#metric-call-a-model)

**Implementations**:
- [single_provider](../../../evaluation/components/model_providers/impls/SPECS.md#vendor-model-callersingle_provider) (Single flat provider floor)
- [multi_provider](vendor_model_caller/SPECS.md#vendor-model-callermulti_provider) (Prefix-routing multi-provider)
- [claude_cli](vendor_model_caller/SPECS.md#vendor-model-callerclaude_cli) (Keyless command-line provider)

**Interface name**: RoutedModelCalling

**Selected**: [multi_provider](vendor_model_caller/SPECS.md#vendor-model-callermulti_provider) (Prefix-routing multi-provider)

**Authoritative metric id**: [metric-call-a-model](../../../esoi/SPECS.md#metric-call-a-model)

**Adopts**: @hub/vendor-model-caller

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations**: text`.

> Not filled in (add a line such as `**Out of scope**: text` to fill one): Out of scope, Knowledge, Tags, Parameters, Inputs, Outputs, Effects, Application question, Problem ids, Ideal ids, Change driver, Delegates to, Specializes.

## Metrics

### metric-choose-a-model-tier

<!-- esoi-base: record=c73f2844 cascading_conditionals=4a64665a cascading_conditionals_when=baf05e46 solution_ids=1c19c9d0 measuring_solution_ids=ef3edf3e parameters=9cd2c147 command=cbefa8b1 parent_metric_ids=3dfed14b -->

**Record**: The pass rate, passed cases out of cases run, of the live implementation on the rule's cases, recorded as a row of the results file pinned to the commit and the cases hash; a rule holds or does not, so the implementations are never ranked and a deliberately broken baseline must fail the same cases. Cannot see: Measures that the right model is chosen, not that it was the cheapest one that still succeeded, which needs live runs.

**Cascading conditionals**:
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When**: the qar_selection offline arm of choose_a_model_tier runs the whole case set with no model call

**Solution ids**:
- [model-tier-chooser](#model-tier-chooser) (Model Tier Chooser)

**Measuring solution ids**:
- [measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)
- [scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)

**Parameters**: {"measurement-harness": "Offline cases, zero model calls: deep starting rung per difficulty and ladder (synonyms, unknown rating, off-ladder start, operator mapping), family resolution to the newest live id, tier resolution with and without live models and pins, lower-tier fallback, vision capability, outage wording, usage-limit detection and reset parsing. A case passes when the chosen rung, resolved model or recognised limit equals the expected one. Better means: maximise the share of work started on the cheapest adequate rung; maximise correct resolution of names to live models with operator pins always winning; maximise correct recognition of outages and allowance limits and of their reset time. Gate: every case passing, and a deliberately broken baseline must fail the same cases.", "scripted-check": "The promises are that work starts on the cheapest adequate rung, that a name resolves to the newest live model, that an operator pin always wins, and that an outage or usage limit and its reset time are recognised. The situations that would break whoever relies on them are an unknown rating or off-ladder start picking a wrong rung, a pin being overridden, a missing live model with no lower-tier fallback, and a usage limit not recognised."}

**Command**: esoi run choose_a_model_tier --impl qar_selection

**Parent metric ids**:
- [metric-keep-a-working-stream](../../intelligence/SPECS.md#metric-keep-a-working-stream)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Name**: text` to fill one): Name, Purpose, Limitations, Expiration, Ideal ids.
