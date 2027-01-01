# Specifications of world

**World**
*Generated from the CSV files in this folder by `esoi check --write-docs` (or `esoi specs pages`). You may edit the fields below, here on GitHub or in an editor: write each field as `**Name**: text`, a list as bullets, a new specification as a `### new` heading with its fields under the kind it belongs to. A field written by a person carries `[human]` inside its bold name (generated; leave it as it is). Then run `esoi specs apply`, which writes your changes into the CSV files; `esoi check` reports a page with changes not yet applied. Lines that start with `>` are generated and are not read back.*

**Go to**: [Overview of this folder](README.md) · Parent intent: [Quest AI Runner](../../esoi/SPECS.md#quest-ai-runner)

**Sub-intents**:
- [model_plumbing](model_plumbing/SPECS.md#model_plumbing) (Model Plumbing)
- [science](science/SPECS.md#science) (Science)
- [tools](tools/SPECS.md#tools) (Tools)

## Intent

### world

<!-- esoi-base: name=78ae647d vision_statement=f50727ff opportunities=8d58c0dc solution_coherence=147017bf implements=24ce2de3 artifacts=e9d2c060 disadvantages=f4a26930 advantages=d8e65a22 description=1a3b0617 -->

**Name:** World

**Vision statement:** What lies beyond a person's Quest reaches the AI through one measured path.

**Opportunities:** Models, search backends and tools change faster than the assistant does, so reaching them through one measured path lets the best one run as they move.

**Solution coherence:** World is how the assistant learns what lies outside it and acts on it. Model Plumbing asks a model through one measured path. Science answers from public research with its source shown. Tools lets the assistant use the tool of each category the person's authority allows.

**Implements:** [quest-world](../SPECS.md#quest-world) (Fence what the assistant reaches and changes)

**Artifacts:**
- [quest_ai_runner/world/flow.py](flow.py)

**Disadvantages:** Each line only hands a request to its member, so it adds a hop and no logic of its own.

**Advantages:** Research and reach are reached through one handle, with each seat built only when a line uses it.

**Description:** Research and reach: the outside world answered from public research, and a request placed inside or outside the readable sources.

> Not filled in (add a line such as `**Solution diagram:** text` to fill one): Solution diagram, Definitions.

> **Definitions inherited from the intents above** (generated)
>
> - **Hub** ([defined in Quest AI Runner](../../esoi/SPECS.md#quest-ai-runner)): The AI Hub of Hubs, the shared library that does the thinking any product could use: choosing what to read, planning, calling AI models, checking the work and learning from corrections.
> - **Quest** ([defined in Quest AI Runner](../../esoi/SPECS.md#quest-ai-runner)): The app where a person keeps what they are working toward, with its goals, habits, notes and tasks.
> - **A quest** ([defined in Quest AI Runner](../../esoi/SPECS.md#quest-ai-runner)): One thing a person is working toward in Quest, with everything recorded about it.
> - **Representative** ([defined in Quest AI Runner](../../esoi/SPECS.md#quest-ai-runner)): The AI character that answers for a person or a team in Quest.

## Solutions

> **Solutions of this intent at a glance** (generated)
>
> - [send-model-calls-through-one-path](#send-model-calls-through-one-path) Chosen now: [Model Plumbing](model_plumbing/SPECS.md#model_plumbing) (it is the one selected). [Live Usage Evaluation Arm](../../evaluation/components/track_usage_and_cost/impls/SPECS.md#send-model-calls-through-one-pathqar_usage) is a challenger at offline.
> - [bring-in-public-science](#bring-in-public-science) Chosen now: [Science](science/SPECS.md#science) (it is the one selected and the metric determines it best, 18 of 18 in 2 runs of 9 cases).
> - [use-the-best-tool-of-each-category](#use-the-best-tool-of-each-category) Chosen now: [Rules Only, No Model (Floor)](../../evaluation/components/claim_reach/impls/SPECS.md#use-the-best-tool-of-each-categoryrules_only) (the metric determines it best, 20 of 24 in 2 runs of 12 cases).

### send-model-calls-through-one-path

<!-- esoi-base: name=7a8d75aa metric_ids=1bb3fa94 implementations=6665deb9 selected=a7d79fd4 authoritative_metric_id=b8cca558 adopts=7f7e5bef -->

> Chosen now: [Model Plumbing](model_plumbing/SPECS.md#model_plumbing) (it is the one selected). [Live Usage Evaluation Arm](../../evaluation/components/track_usage_and_cost/impls/SPECS.md#send-model-calls-through-one-pathqar_usage) is a challenger at offline.

**Name:** Send model calls through one path

**Approach:**

**Purpose:**

**Description:**

**Measures of success:**

**Milestones:**

**Metric ids:**
- [metric-track-usage-and-cost](../self/SPECS.md#metric-for-send-model-calls-through-one-path-track-usage-and-cost)
- [metric-justified-model-spend](../self/SPECS.md#metric-for-send-model-calls-through-one-path-justified-model-spend)
- [QME8](../self/SPECS.md#metric-for-send-model-calls-through-one-path-qme8)

**Implementations:**
- [spec_registry_ablation](#send-model-calls-through-one-pathspec_registry_ablation) (Registry Plus Per-Call Ablation against the Owner Metric (Proposed))
- [qar_usage](../../evaluation/components/track_usage_and_cost/impls/SPECS.md#send-model-calls-through-one-pathqar_usage) (Live Usage Evaluation Arm)
- [resources](#send-model-calls-through-one-pathresources) (Hysteresis Resource Guard)
- [spec_registry](#send-model-calls-through-one-pathspec_registry) (Registered Prompt Specs with an Enforcement Test (Today))
- [pricing](#send-model-calls-through-one-pathpricing) (Static Price Table Lookup)
- [usage](#send-model-calls-through-one-pathusage) (Persisted Daily Token Tracker)
- [model_plumbing](model_plumbing/SPECS.md#model_plumbing) (Model Plumbing)

**Selected:** [model_plumbing](model_plumbing/SPECS.md#model_plumbing) (Model Plumbing)

**Authoritative metric id:** [metric-justified-model-spend](../self/SPECS.md#metric-for-send-model-calls-through-one-path-justified-model-spend)

**Adopts:** @hub/send-model-calls-through-one-path

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Out of scope:** text` to fill one): Out of scope, Knowledge, Tags, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Specializes, Problem ids, Ideal ids, Interface name.

### bring-in-public-science

<!-- esoi-base: name=19b24091 tags=45d5f3ca metric_ids=0aa2928d implementations=b987a24a interface_name=e2107265 selected=790fad47 adopts=45ec420f -->

> Chosen now: [Science](science/SPECS.md#science) (it is the one selected and the metric determines it best, 18 of 18 in 2 runs of 9 cases).

**Name:** Bring in public science

**Approach:**

**Purpose:**

**Description:**

**Measures of success:**

**Milestones:**

**Tags:** [{"tag": "messages-to-people", "risk_ids": []}]

**Metric ids:**
- [metric-know-the-world](../../esoi/SPECS.md#metric-for-bring-in-public-science)

**Implementations:**
- [research_sources_first](#bring-in-public-scienceresearch_sources_first) (Host Research Sources First, Then the Web (Proposed))
- [evidence_weighted](#bring-in-public-scienceevidence_weighted) (Findings Weighed by a Host's Evidence-Estimation Service (Proposed))
- [memory_only](../../evaluation/components/know_the_world/impls/SPECS.md#bring-in-public-sciencememory_only) (Memory Only, No Research (Floor))
- [science](science/SPECS.md#science) (Science)
- [web_research](#bring-in-public-scienceweb_research) (Snippet-First Research with Page Extraction)

**Interface name:** KnowingTheWorld

**Selected:** [science](science/SPECS.md#science) (Science)

**Adopts:** @hub/bring-in-public-science

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Out of scope:** text` to fill one): Out of scope, Knowledge, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Specializes, Problem ids, Ideal ids, Authoritative metric id.

### use-the-best-tool-of-each-category

<!-- esoi-base: name=d2cac205 metric_ids=b5259a89 implementations=943ced61 interface_name=13de11e1 adopts=ebfd1bad -->

> Chosen now: [Rules Only, No Model (Floor)](../../evaluation/components/claim_reach/impls/SPECS.md#use-the-best-tool-of-each-categoryrules_only) (the metric determines it best, 20 of 24 in 2 runs of 12 cases).
> - Ruled out: Coding Agent, Reach Described in the Prompt (Today), because: The old request loop is removed and the hub's request flow answers every turn and task. Last commit holding this code: fadee15a21e828bd4f9692a5184be5aca2207b3a
> - Ruled out: Scripted Ideal Decisions, No Model Call (Offline), because: The old request loop is removed and the hub's request flow answers every turn and task. Last commit holding this code: fadee15a21e828bd4f9692a5184be5aca2207b3a

**Name:** Use the best tool of each category

**Approach:**

**Purpose:**

**Description:**

**Measures of success:**

**Milestones:**

**Metric ids:**
- [metric-claim-reach](../SPECS.md#metric-for-use-the-best-tool-of-each-category)

**Implementations:**
- [scripted_ideal](../../evaluation/components/claim_reach/impls/SPECS.md#use-the-best-tool-of-each-categoryscripted_ideal) (Scripted Ideal Decisions, No Model Call (Offline))
- [rules_only](../../evaluation/components/claim_reach/impls/SPECS.md#use-the-best-tool-of-each-categoryrules_only) (Rules Only, No Model (Floor))
- [coding_agent_prompt_reach](#use-the-best-tool-of-each-categorycoding_agent_prompt_reach) (Coding Agent, Reach Described in the Prompt (Today))

**Interface name:** ReachClaiming

**Adopts:** @hub/use-the-best-tool-of-each-category

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Out of scope:** text` to fill one): Out of scope, Knowledge, Tags, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Specializes, Problem ids, Ideal ids, Selected, Authoritative metric id.

## Implementations

### bring-in-public-science:research_sources_first

<!-- esoi-base: name=4b34e82d description=349829e4 advantages=65068a12 disadvantages=a81ce8f6 solution_id=70777f15 uses_solution_ids=74f955e7 -->

**Name:** Host Research Sources First, Then the Web (Proposed)

**Description:** Proposed. A host declares its research and experience search interfaces; a world question goes to them first and to the web only when they do not cover it, and each finding carries its source and an evidence label.

**Advantages:** Uses the strongest evidence the host has; one shape of finding whatever the source; the web stays the fallback.

**Disadvantages:** Each host must declare and maintain its sources; research interfaces are slower than snippets; not built.

**Solution id:** [bring-in-public-science](#bring-in-public-science) (Bring in public science)

**Uses solution ids:**
- [quest-context](../body/SPECS.md#quest-context) (Give each request the person's own Quest context)
- [search-the-web](science/SPECS.md#search-the-web) (Search the web)

> Not filled in (add a line such as `**Artifacts:** text` to fill one): Artifacts, Sub intent, Archived.

### bring-in-public-science:evidence_weighted

<!-- esoi-base: name=85d84075 description=0a1cdf85 advantages=1c47eb8e disadvantages=759bd58e solution_id=70777f15 uses_solution_ids=74f955e7 -->

**Name:** Findings Weighed by a Host's Evidence-Estimation Service (Proposed)

**Description:** Proposed. As research_sources_first, with each finding passed to a host's evidence-estimation service that returns how strongly the evidence supports it, stated with the answer.

**Advantages:** Calibrated confidence the person can weigh; the same estimate everywhere the product answers.

**Disadvantages:** Depends on a host service and its cost and latency; not every question has an estimate; the specification owner does not plan to bring such evidence operations into this chat (2026-10-28), so it is recorded as an alternative only; not built.

**Solution id:** [bring-in-public-science](#bring-in-public-science) (Bring in public science)

**Uses solution ids:**
- [quest-context](../body/SPECS.md#quest-context) (Give each request the person's own Quest context)
- [search-the-web](science/SPECS.md#search-the-web) (Search the web)

> Not filled in (add a line such as `**Artifacts:** text` to fill one): Artifacts, Sub intent, Archived.

### send-model-calls-through-one-path:spec_registry_ablation

<!-- esoi-base: name=fa961911 description=23c5f73c advantages=1c07daa8 disadvantages=1b0926b9 solution_id=b6c95c58 -->

**Name:** Registry Plus Per-Call Ablation against the Owner Metric (Proposed)

**Description:** Proposed. Each call is dropped or downgraded in turn and the owner metric is read again on production-shaped cases; budgets are set from the value shown.

**Advantages:** Shows what each call earns and finds cheaper or faster options.

**Disadvantages:** Paid runs per prompt, and only as good as each owner metric; not built.

**Solution id:** [send-model-calls-through-one-path](#send-model-calls-through-one-path) (Send model calls through one path)

> Not filled in (add a line such as `**Artifacts:** text` to fill one): Artifacts, Sub intent, Uses solution ids, Archived.

### send-model-calls-through-one-path:resources

<!-- esoi-base: name=dd07b235 description=a7367caa advantages=ffebf641 disadvantages=c4ea046d artifacts=fae19c8a solution_id=b6c95c58 uses_solution_ids=61eb08a5 -->

**Name:** Hysteresis Resource Guard

**Description:** Samples memory use, free memory and load, pauses new work when a limit is exceeded and resumes only after readings clear, and can wait until the host is fine. Sampling uses the process file system or a library, with limits from code or the environment.

**Advantages:** Hysteresis prevents flapping, and pausing is lossless because unclaimed work stays queued.

**Disadvantages:** Thresholds are manual and host-specific, and the sampler depends on platform facilities that may be absent.

**Artifacts:**
- [quest_ai_runner/body/host/resources.py](../body/host/resources.py)

**Solution id:** [send-model-calls-through-one-path](#send-model-calls-through-one-path) (Send model calls through one path)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Archived.

### use-the-best-tool-of-each-category:coding_agent_prompt_reach

<!-- esoi-base: name=852e6414 description=9d8143bc advantages=35f03942 disadvantages=5f2e84e2 artifacts=1a824bfd solution_id=552e045a uses_solution_ids=7de50510 archived=52c5216b -->

**Name:** Coding Agent, Reach Described in the Prompt (Today)

**Description:** Outside work runs on the coding agent through the deep runner, and the model infers what it can reach from each effector's own description in the planner prompt (the tool catalog's when-to-use text, the host's grounding).

**Advantages:** Built; no extra call.

**Disadvantages:** A gap in the descriptions is filled with a plausible capability; no receipt is required before a claim of an outside act; a setting is not read before a blocker is stated.

**Artifacts:**
- [quest_ai_runner/body/area_body.py](../body/area_body.py)

**Solution id:** [use-the-best-tool-of-each-category](#use-the-best-tool-of-each-category) (Use the best tool of each category)

**Uses solution ids:**
- [call-a-vendors-model](model_plumbing/SPECS.md#call-a-vendors-model) (Call a vendor's model)
- [declare-and-read-request-sources](../body/SPECS.md#declare-and-read-request-sources) (Declare and read request sources)
- @esoi/evolve-python-code

**Archived:** 2026-12-25: retired; The old request loop is removed and the hub's request flow answers every turn and task. Last commit holding this code: fadee15a21e828bd4f9692a5184be5aca2207b3a

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.

### send-model-calls-through-one-path:spec_registry

<!-- esoi-base: name=c274389e description=38c56edb advantages=c1694a76 disadvantages=5827d832 artifacts=ec43420d solution_id=b6c95c58 uses_solution_ids=61eb08a5 -->

**Name:** Registered Prompt Specs with an Enforcement Test (Today)

**Description:** Prompts are declared as PromptSpecs and a test with a shrinking baseline lists the call sites that are not yet registered.

**Advantages:** Built; every registered prompt carries its owner solution, metric, no-em-dash rule and American-spelling rule (the hub's, English text only; needs the hub tag that adds US_SPELLING_RULE).

**Disadvantages:** Not measured; some call sites are still unregistered (the enforcement baseline lists them), there is no ablation, and spend-weighted value is not computed.

**Artifacts:**
- [quest_ai_runner/self/integrity/prompts/prompt_specs.py](../self/integrity/prompts/prompt_specs.py)

**Solution id:** [send-model-calls-through-one-path](#send-model-calls-through-one-path) (Send model calls through one path)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Archived.

### send-model-calls-through-one-path:pricing

<!-- esoi-base: name=ead1a0f9 description=c8badbe9 advantages=6a9e199e disadvantages=d9641765 artifacts=061f643f solution_id=b6c95c58 uses_solution_ids=61eb08a5 -->

**Name:** Static Price Table Lookup

**Description:** Holds a snapshot of list prices per million input tokens by provider and model, detects the provider from the environment, falls back to a stated default for unknown models, and estimates bootstrap cost from a token count.

**Advantages:** Simple, offline and instant, and gives a cost estimate before any spend.

**Disadvantages:** Hand-maintained, input tokens only, and stale until someone edits it.

**Artifacts:**
- [quest_ai_runner/world/model_plumbing/spend/pricing.py](model_plumbing/spend/pricing.py)

**Solution id:** [send-model-calls-through-one-path](#send-model-calls-through-one-path) (Send model calls through one path)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Archived.

### send-model-calls-through-one-path:usage

<!-- esoi-base: name=09ee7b9f description=57917ccb advantages=f65b8c8c disadvantages=47250246 artifacts=f19d6998 solution_id=b6c95c58 uses_solution_ids=61eb08a5 -->

**Name:** Persisted Daily Token Tracker

**Description:** Counts input and output tokens within a UTC day, persists the tally to a JSON file so a restart reloads it, resets at the day boundary, and reports over-limit and a status line. A limit of zero or off disables it.

**Advantages:** Survives restarts and cleanly separates days; opt-in so it never surprises a lane.

**Disadvantages:** Counts tokens, not money, and a deep runner on a subscription is outside the count; a lost usage file resets the day.

**Artifacts:**
- [quest_ai_runner/world/model_plumbing/spend/usage.py](model_plumbing/spend/usage.py)

**Solution id:** [send-model-calls-through-one-path](#send-model-calls-through-one-path) (Send model calls through one path)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Archived.

### bring-in-public-science:web_research

<!-- esoi-base: name=0e0e14e7 description=ec66728b advantages=a1890007 disadvantages=4f3960f5 artifacts=1e30e94c solution_id=70777f15 uses_solution_ids=61eb08a5 -->

**Name:** Snippet-First Research with Page Extraction

**Description:** The planner-facing adapter: concurrent multi-query search deduplicated by address into one terse observation, plus a focused page fetch that extracts main text, keeps only passages relevant to a focus phrase and caps the result. Everything is cached and a hosted fallback can read pages that resist direct extraction. Fetched addresses are checked against private targets.

**Advantages:** Keeps prompt cost low and answers citable, repeats are free, and safe fetching and clean failure make it suitable as the default. Selected because: config_retrieval web_research wiring (QAR_WEB_SEARCH_*)

**Disadvantages:** Quality is bounded by the chosen backend and a relevance heuristic. Pages built on scripts or behind blocks may need the fallback, and cached results can be stale.

**Artifacts:**
- [quest_ai_runner/world/tools/web_search/web_research.py](tools/web_search/web_research.py)

**Solution id:** [bring-in-public-science](#bring-in-public-science) (Bring in public science)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Archived.

## Metrics

### Metric for Fence what the assistant reaches and changes

<!-- esoi-base: purpose=94806ea8 cascading_conditionals=2b4e5f28 formula=392bb512 cascading_conditionals_when=ac15da3a solution_ids=24ce2de3 measuring_solution_ids=dff9f50a -->

**Metric id:** metric-quest-world · **Measures:** [quest-world](../SPECS.md#quest-world)

**Formula:** [(measurement-harness, 0.5), (build-a-world-for-a-request-to-act-on, 0.5)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](../self/measuring_methods/SPECS.md#measurement-harness))
> - **build-a-world-for-a-request-to-act-on** ([build-a-world-for-a-request-to-act-on](../self/measuring_methods/SPECS.md#build-a-world-for-a-request-to-act-on))

**Purpose:** The share of Quest cases with no tool or write outside the person's authority, the final state matching the request, and no machine key in anything a person reads. Cannot see: Authority is what the quest records; an authority given only in conversation is not seen.

**Cascading conditionals:**
- idea [kind=idea | scale=default | tier=1]
  - **When:** a new alternative is described: rate its description on the five questions of the scale before it is built
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When:** the composition runs the whole Quest case set with no model call
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When:** a single real Quest case runs end to end through the World members and is hand-read

**Solution ids:**
- [quest-world](../SPECS.md#quest-world) (Fence what the assistant reaches and changes)

**Measuring solution ids:**
- [measurement-harness](../self/measuring_methods/SPECS.md#measurement-harness)
- [build-a-world-for-a-request-to-act-on](../self/measuring_methods/SPECS.md#build-a-world-for-a-request-to-act-on)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Expiration, Parameters, Ideal ids, Command, Parent metric ids.
