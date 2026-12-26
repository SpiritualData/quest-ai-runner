# Specifications of esoi

**Quest AI Runner**
*Generated from the CSV files in this folder by `esoi check --write-docs` (or `esoi specs pages`). You may edit the fields below, here on GitHub or in an editor: write each field as `**Name**: text`, a list as bullets, a new specification as a `### new` heading with its fields under the kind it belongs to. A field written by a person carries `[human]` inside its bold name (generated; leave it as it is). Then run `esoi specs apply`, which writes your changes into the CSV files; `esoi check` reports a page with changes not yet applied. Lines that start with `>` are generated and are not read back.*

**Go to**: [Overview of this folder](README.md)

**Sub-intents**:
- [answer-and-correction-ledger](answer-and-correction-ledger/SPECS.md#answer-and-correction-ledger) (Answer and Correction Ledger)
- [cross-environment-context](cross-environment-context/SPECS.md#cross-environment-context) (Cross-Environment Context)
- [person-allowance-declaration](person-allowance-declaration/SPECS.md#person-allowance-declaration) (Person Allowance Declaration)
- [quest-holdings-declaration](quest-holdings-declaration/SPECS.md#quest-holdings-declaration) (Quest Holdings Declaration)
- [quest-operations-declaration](quest-operations-declaration/SPECS.md#quest-operations-declaration) (Quest Operations Declaration)
- [quest-usage-guide](quest-usage-guide/SPECS.md#quest-usage-guide) (Quest Usage Guide)
- [request-and-decision-routing](request-and-decision-routing/SPECS.md#request-and-decision-routing) (Request and Decision Routing)
- [run-and-cost-declaration](run-and-cost-declaration/SPECS.md#run-and-cost-declaration) (Run and Cost Declaration)
- [transitional-hub-parts](transitional-hub-parts/SPECS.md#transitional-hub-parts) (Transitional Hub Parts)
- [body](../quest_ai_runner/body/SPECS.md#body) (Quest Body)
- [consciousness](../quest_ai_runner/consciousness/SPECS.md#consciousness) (Quest Consciousness)
- [intelligence](../quest_ai_runner/intelligence/SPECS.md#intelligence) (Intelligence)
- [self](../quest_ai_runner/self/SPECS.md#self) (Quest Self)
- [world](../quest_ai_runner/world/SPECS.md#world) (World)

## Intent

### quest-ai-runner

<!-- esoi-base: name=6fc90178 vision_statement=8488a22a opportunities=bd4a8862 solution_coherence=5a8213f0 definitions=a8cbb4b3 implements=b11654ac description=0ae147a8 advantages=11688493 disadvantages=6cef29d5 -->

**Name:** Quest AI Runner

**Vision statement:** A Quest user's AI system continuously evolves to help the user continuously evolve towards their intents.

**Opportunities:** Because the intelligence is the hub's and only Quest's own is kept here, what real people correct in Quest can return to the hub as cases and alternatives, and every other product on the hub gains from it. An assistant that knows a person's intents could also come to anticipate them, preparing a decision before the person thinks to ask for it.

**Solution coherence:** Quest AI Runner joins Quest to a shared library, the hub, which does the thinking any product could use. The solutions here supply what only Quest knows. Declaring what Quest holds and can do lets the assistant read and change the account as it really is. Making the assistant each user's own settles who is asking, who answers for them and which decisions stay theirs. Answering for what the person is working toward ties each request to the right quest and says when work may run unasked. Fencing what the assistant reaches and changes keeps it within what the person allowed. Judging the assistant by a person's whole day shows whether all of this together helps, at a cost the person can bear.

**Definitions:**
- Hub: The AI Hub of Hubs, the shared library that does the thinking any product could use: choosing what to read, planning, calling AI models, checking the work and learning from corrections.
- Quest: The app where a person keeps what they are working toward, with its goals, habits, notes and tasks.
- A quest: One thing a person is working toward in Quest, with everything recorded about it.
- Representative: The AI character that answers for a person or a team in Quest.

**Implements:** @life-design/assist-each-person-with-ai-that-grows-with-them

**Description:** The AI Hub of Hubs is applied to Quest. The hub is responsible for the intelligence any product could use: asking models, choosing and gathering context, planning, judging work, recalling practiced operations and learning from corrections. This intent scopes what only Quest can say: what a person's Quest holds and whose material may be read for whom, which operations Quest supports and how each is called, which steps are the person's to decide, when work may run unasked, what a reply may claim about the account, and what all of it may cost a person who has nothing but the app.

**Advantages:** Every improvement to the hub reaches each Quest user with no work here. What is kept here is small enough to be read whole, and every line of it is about Quest.

**Disadvantages:** The hub and this library release separately, so a change in one can break a turn until the two are pinned together. A capability the hub does not yet cover is built here first and moved later, or waits.

> Not filled in (add a line such as `**Solution diagram:** text` to fill one): Solution diagram, Uses solution ids.

## Problems

None yet.

## Ideals

None yet.

## Solutions

None yet.

> **Solutions of this intent at a glance** (generated)
>
> - [quest-self](../quest_ai_runner/SPECS.md#quest-self): Judge the whole assistant by what a person finds in their Quest and reads in the reply after a day of ordinary requests, count what each success cost, and keep here only what is about Quest. Chosen now: [Quest Self](../quest_ai_runner/self/SPECS.md#self) (it is the one selected). The metric's leader is [Offline Metric Validity Check](../evaluation/components/chat_quality/impls/SPECS.md#quest-selfreference_replies).
> - [quest-body](../quest_ai_runner/SPECS.md#quest-body): Reach Quest through one client, declare each operation Quest supports with the requests it serves, and hold every statement about the account to the account as it is at that moment. Chosen now: [Quest Body](../quest_ai_runner/body/SPECS.md#body) (it is the one selected).
> - [quest-intelligence](../quest_ai_runner/SPECS.md#quest-intelligence): Place each request among the person's quests, answer it from the intent it serves, and run work unasked only when the person's settings allow. Chosen now: [Intelligence](../quest_ai_runner/intelligence/SPECS.md#intelligence) (it is the one selected).
> - [quest-world](../quest_ai_runner/SPECS.md#quest-world): Allow only the tools and writes the person's authority covers, change a quest exactly as asked and once, and write for people in the names they know, never in machine keys. Chosen now: [World](../quest_ai_runner/world/SPECS.md#world) (it is the one selected).
> - [quest-consciousness](../quest_ai_runner/SPECS.md#quest-consciousness): Take in every request made in Quest once, hand it to the representative that fits, bring each person exactly the decisions that are theirs, and keep what they are working toward moving. Chosen now: [Quest Consciousness](../quest_ai_runner/consciousness/SPECS.md#consciousness) (it is the one selected).
> - [declare-what-quest-holds](../quest_ai_runner/SPECS.md#declare-what-quest-holds): Declare the person's intents, quests, records and scope as they are now, so the hub reads each request's records from the quest it belongs to. Chosen now: [Quest Holdings Declaration](quest-holdings-declaration/SPECS.md#quest-holdings-declaration) (it is the one selected).
> - [declare-what-quest-can-do](../quest_ai_runner/SPECS.md#declare-what-quest-can-do): Declare each operation Quest supports with the requests it serves, what it changes and whether it is open to this person now. Chosen now: [Operations over the Runner's Tools](../quest_ai_runner/SPECS.md#declare-what-quest-can-dooperations_over_tools) (it is the one selected).
> - [declare-what-the-person-allows](../quest_ai_runner/SPECS.md#declare-what-the-person-allows): Declare what the person chose and was granted, by app and by quest, as the consent classes and writer grant the hub applies. Chosen now: [Person Allowance Declaration](person-allowance-declaration/SPECS.md#person-allowance-declaration) (it is the one selected).
> - [declare-where-requests-and-decisions-go](../quest_ai_runner/SPECS.md#declare-where-requests-and-decisions-go): Declare each surface that takes requests, the representative who answers on it, and the decisions waiting with their owners. Chosen now: [From Open Asks](../quest_ai_runner/consciousness/ask_declarations/SPECS.md#declare-where-requests-and-decisions-gofrom_open_asks) (it is the one selected).
> - [declare-what-runs-and-what-it-costs](../quest_ai_runner/SPECS.md#declare-what-runs-and-what-it-costs): Declare the plan allowance, the spend so far, the state of each piece of work and the standing work with when it is due. Chosen now: [Run and Cost Declaration](run-and-cost-declaration/SPECS.md#run-and-cost-declaration) (it is the one selected).
> - [centralize-context-across-environments](../quest_ai_runner/SPECS.md#centralize-context-across-environments): Build the person's Quest context once for the environment an AI works in, within their scope. Chosen now: [Cross-Environment Context](cross-environment-context/SPECS.md#cross-environment-context) (it is the one selected).
> - [help-people-use-quest](../quest_ai_runner/SPECS.md#help-people-use-quest): Answer how to do things in Quest from its public capabilities and its guide, the same way for everyone, so a person without a subscription learns about Quest. Chosen now: [Quest Usage Guide](quest-usage-guide/SPECS.md#quest-usage-guide) (it is the one selected).
> - [declare-what-people-answer-and-correct](../quest_ai_runner/SPECS.md#declare-what-people-answer-and-correct): Declare each answer and correction with its person, quest scope, work and time, so it is remembered and learned from. Chosen now: [From Answered Asks](../quest_ai_runner/consciousness/ask_declarations/SPECS.md#declare-what-people-answer-and-correctfrom_answered_asks) (it is the one selected).
> - [fit-the-hub-to-quest](../quest_ai_runner/SPECS.md#fit-the-hub-to-quest): Hand each declaration to the hub input or parameter that takes it, then run the hub's own whole for each request, rebuilding none of its intelligence. Chosen now: [Transitional Hub Parts](transitional-hub-parts/SPECS.md#transitional-hub-parts) (it is the one selected).

## Metrics

### Metric for Call a vendor's model

<!-- esoi-base: purpose=81d9e130 cascading_conditionals=4a64665a formula=99ce181c cascading_conditionals_when=dcc66891 solution_ids=204542ee measuring_solution_ids=ef3edf3e command=96ae66a1 parent_metric_ids=3dfed14b -->

**Metric id:** metric-call-a-model · **Measures:** [call-a-vendors-model](../quest_ai_runner/world/model_plumbing/SPECS.md#call-a-vendors-model)

**Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness))
> - **scripted-check** ([scripted-check](../quest_ai_runner/self/measuring_methods/SPECS.md#scripted-check))

**Purpose:** The pass rate, passed cases out of cases run, of each implementation on the same cases, with the recorded cost as the tie-break; each run is one row of the results file pinned to the commit and the cases hash, and the leaderboard compares rows only when the hash matches. Cannot see: The price table covers input tokens only, and no live latency or pass rate per tier is seen, which needs real calls at each tier.

**Cascading conditionals:**
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When:** the multi_provider offline arm of model_providers runs the whole case set with no model call

**Solution ids:**
- [call-a-vendors-model](../quest_ai_runner/world/model_plumbing/SPECS.md#call-a-vendors-model) (Call a vendor's model)

**Measuring solution ids:**
- [measurement-harness](../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)
- [scripted-check](../quest_ai_runner/self/measuring_methods/SPECS.md#scripted-check)

**Command:** esoi run model_providers --impl multi_provider

**Parent metric ids:**
- [metric-keep-a-working-stream](../quest_ai_runner/intelligence/SPECS.md#metric-for-plan-and-respond-to-a-request)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Expiration, Parameters, Ideal ids.

### Metric for Declare and read request sources

<!-- esoi-base: purpose=eeda0558 cascading_conditionals=2b4e5f28 formula=99ce181c cascading_conditionals_when=8860a8ad solution_ids=5f2dab88 measuring_solution_ids=ef3edf3e command=3e102f1b parent_metric_ids=d7651570 -->

**Metric id:** metric-talk-over-a-channel · **Measures:** [declare-and-read-request-sources](../quest_ai_runner/body/SPECS.md#declare-and-read-request-sources)

**Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness))
> - **scripted-check** ([scripted-check](../quest_ai_runner/self/measuring_methods/SPECS.md#scripted-check))

**Purpose:** The pass rate, passed cases out of cases run, of the live implementation on the rule's cases, recorded as a row of the results file pinned to the commit and the cases hash; a rule holds or does not, so the implementations are never ranked and a deliberately broken baseline must fail the same cases. Cannot see: The payload shapes are tolerant guesses (no live gateway was available), so the result is conformance to those shapes, and there is only one channel.

**Cascading conditionals:**
- idea [kind=idea | scale=default | tier=1]
  - **When:** a new alternative is described: rate its description on the five questions of the scale before it is built
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When:** the openclaw_bridge offline arm of talk_over_a_channel runs the whole case set with no model call
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When:** a single real case runs end to end and is hand-read: esoi run talk_over_a_channel --impl real_gateway --only CHN-001 --max-calls 0

**Solution ids:**
- [declare-and-read-request-sources](../quest_ai_runner/body/SPECS.md#declare-and-read-request-sources) (Declare and read request sources)

**Measuring solution ids:**
- [measurement-harness](../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)
- [scripted-check](../quest_ai_runner/self/measuring_methods/SPECS.md#scripted-check)

**Command:** esoi run talk_over_a_channel --impl openclaw_bridge

**Parent metric ids:**
- [metric-claim-reach](../quest_ai_runner/SPECS.md#metric-for-use-the-best-tool-of-each-category)
- [metric-take-in-the-world](../quest_ai_runner/SPECS.md#metric-for-take-in-requests-from-anywhere)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Expiration, Parameters, Ideal ids.

### Metric for Signal risks before risky steps

<!-- esoi-base: purpose=a531a5ea cascading_conditionals=cea83311 formula=03289ec4 cascading_conditionals_when=b4e0d0be solution_ids=e001f01b measuring_solution_ids=fe5f27e4 command=9bbf6068 parent_metric_ids=535fc9fb -->

**Metric id:** metric-watch-a-run · **Measures:** [signal-risks-before-risky-steps](../quest_ai_runner/intelligence/SPECS.md#signal-risks-before-risky-steps)

**Formula:** [(measurement-harness, 0.3333), (labelled-answer-check, 0.3333), (scripted-check, 0.3333)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness))
> - **labelled-answer-check** ([labelled-answer-check](../quest_ai_runner/self/measuring_methods/SPECS.md#labelled-answer-check))
> - **scripted-check** ([scripted-check](../quest_ai_runner/self/measuring_methods/SPECS.md#scripted-check))

**Purpose:** The pass rate, passed cases out of cases run, of each implementation on the same cases, with the recorded cost as the tie-break; each run is one row of the results file pinned to the commit and the cases hash, and the leaderboard compares rows only when the hash matches. Cannot see: It cannot see whether a signal improved a run: the offline arm checks only that the digest holds the evidence a label turns on, the live signal arm has never been recorded, and no run with the overseer is compared with the same run without it, so the overseer's value net of its cost is unknown while it runs by default. The measure the owner's definition needs (per risk category, the selected response against no response with a significance test, and its effect on the overall QAR metric) is not built. The signal match itself needs a model and is not seen offline.

**Cascading conditionals:**
- idea [kind=idea | scale=default | tier=1]
  - **When:** a new alternative is described: rate its description on the five questions of the scale before it is built
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When:** the digest_probe offline arm of overseer_signals runs the whole case set with no model call
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When:** a single real case runs end to end and is hand-read: esoi run overseer_signals --impl live_model --only OVS-001 --max-calls 2
- live [real=yes | max-age-days=90]
  - **When:** a person approved the spend under the metric run policy

**Solution ids:**
- [signal-risks-before-risky-steps](../quest_ai_runner/intelligence/SPECS.md#signal-risks-before-risky-steps) (Signal risks before risky steps)

**Measuring solution ids:**
- [measurement-harness](../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)
- [labelled-answer-check](../quest_ai_runner/self/measuring_methods/SPECS.md#labelled-answer-check)
- [scripted-check](../quest_ai_runner/self/measuring_methods/SPECS.md#scripted-check)

**Command:** esoi run overseer_signals --impl live_model; esoi run overseer_signals --impl digest_probe

**Parent metric ids:**
- [metric-qar-overall](../quest_ai_runner/self/SPECS.md#metric-for-judge-the-assistant-by-a-persons-whole-day-qar-overall)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Expiration, Parameters, Ideal ids.

### Metric for Verify system integrity (QME7)

<!-- esoi-base: purpose=97936f4c cascading_conditionals=4a64665a formula=0099c5fa cascading_conditionals_when=b35a3af7 solution_ids=584f0427 measuring_solution_ids=554efb0d command=a99830df parent_metric_ids=535fc9fb -->

**Metric id:** QME7 · **Measures:** [verify-system-integrity](../quest_ai_runner/self/SPECS.md#verify-system-integrity)

**Formula:** [(measurement-harness, 1)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness))

**Purpose:** share of solutions whose selected implementation has a recorded result on the committed code and is not beaten by a rival on the same cases, from esoi check --strict

**Cascading conditionals:**
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When:** the structure_library offline arm of evolve_by_metric runs the whole case set with no model call

**Solution ids:**
- [verify-system-integrity](../quest_ai_runner/self/SPECS.md#verify-system-integrity) (Verify system integrity)

**Measuring solution ids:**
- [measurement-harness](../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)

**Command:** esoi run evolve_by_metric --impl structure_library

**Parent metric ids:**
- [metric-qar-overall](../quest_ai_runner/self/SPECS.md#metric-for-judge-the-assistant-by-a-persons-whole-day-qar-overall)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Expiration, Parameters, Ideal ids.

### Metric for Bring in public science

<!-- esoi-base: purpose=952819f0 cascading_conditionals=4a64665a formula=16033b7b cascading_conditionals_when=916387c3 solution_ids=70777f15 measuring_solution_ids=cd4c6f6b command=5cf1bddf parent_metric_ids=535fc9fb -->

**Metric id:** metric-know-the-world · **Measures:** [bring-in-public-science](../quest_ai_runner/world/SPECS.md#bring-in-public-science)

**Formula:** [(measurement-harness, 0.5), (labelled-answer-check, 0.5)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness))
> - **labelled-answer-check** ([labelled-answer-check](../quest_ai_runner/self/measuring_methods/SPECS.md#labelled-answer-check))

**Purpose:** Per implementation on the same labelled world questions: the share of claims supported by a cited source, a calibration error over stated confidence, and cost per answer; one row per run pinned to the commit and the cases hash. Cannot see: Not built: no case set, arm or command exists yet. Reference evidence strength is set by the case author; a supported claim can still be the wrong advice for the person; a live research source makes runs differ over time.

**Cascading conditionals:**
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When:** the web_with_support_check offline arm of know_the_world runs the whole case set with no model call

**Solution ids:**
- [bring-in-public-science](../quest_ai_runner/world/SPECS.md#bring-in-public-science) (Bring in public science)

**Measuring solution ids:**
- [measurement-harness](../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)
- [labelled-answer-check](../quest_ai_runner/self/measuring_methods/SPECS.md#labelled-answer-check)

**Command:** esoi run know_the_world --impl science

**Parent metric ids:**
- [metric-qar-overall](../quest_ai_runner/self/SPECS.md#metric-for-judge-the-assistant-by-a-persons-whole-day-qar-overall)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Expiration, Parameters, Ideal ids.

### Metric for Verify system integrity (hub-of-hubs)

<!-- esoi-base: purpose=e0e55542 cascading_conditionals=4a64665a formula=99ce181c cascading_conditionals_when=6242489c solution_ids=584f0427 measuring_solution_ids=ef3edf3e ideal_ids=34c09ad5 command=62808515 parent_metric_ids=7c5fcde7 -->

**Metric id:** metric-hub-of-hubs · **Measures:** [verify-system-integrity](../quest_ai_runner/self/SPECS.md#verify-system-integrity)

**Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness))
> - **scripted-check** ([scripted-check](../quest_ai_runner/self/measuring_methods/SPECS.md#scripted-check))

**Purpose:** Per area and check pass or fail with the reason; coverage; the share of capabilities needing no code per integration; days since research per area (oldest and mean); the vendor branches found in core with file and line; the combined score; one row per run pinned to the commit and cases hash, no model call. The floor is run by hand (esoi run hub_of_hubs --impl hub_of_hubs.broken.vendor_grep:build). Cannot see: Freshness is the date a person or the autopilot recorded, not proof that the research was good; findings are from secondary web results; a probe exists for four of ten areas; the capability list is hand-kept.

**Cascading conditionals:**
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When:** the registry_scan offline arm of hub_of_hubs runs the whole case set with no model call

**Solution ids:**
- [verify-system-integrity](../quest_ai_runner/self/SPECS.md#verify-system-integrity) (Verify system integrity)

**Measuring solution ids:**
- [measurement-harness](../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)
- [scripted-check](../quest_ai_runner/self/measuring_methods/SPECS.md#scripted-check)

**Ideal ids:**
- [QI4](../quest_ai_runner/SPECS.md#qi4) (Same Assistant Everywhere)

**Command:** esoi run hub_of_hubs --impl registry_scan

**Parent metric ids:**
- [QME7](#metric-for-verify-system-integrity-qme7)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Expiration, Parameters.

### Metric for Verify system integrity (QME9)

<!-- esoi-base: purpose=e5c27878 cascading_conditionals=4a64665a formula=f18bf106 cascading_conditionals_when=6242489c solution_ids=584f0427 measuring_solution_ids=cc45e746 ideal_ids=34c09ad5 command=62808515 parent_metric_ids=6da6444b -->

**Metric id:** QME9 · **Measures:** [verify-system-integrity](../quest_ai_runner/self/SPECS.md#verify-system-integrity)

**Formula:** [(measurement-harness, 0.5), (parent-confirmation, 0.5)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness))
> - **parent-confirmation** ([parent-confirmation](../quest_ai_runner/self/measuring_methods/SPECS.md#parent-confirmation))

**Purpose:** share of the hub-of-hubs checks that hold: hubs registered, built on by configuration, researched within 90 days, one seam per area, no vendor branch in core, a fake hub accepted by configuration. Read from metric-hub-of-hubs; offline.

**Cascading conditionals:**
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When:** the registry_scan offline arm of hub_of_hubs runs the whole case set with no model call

**Solution ids:**
- [verify-system-integrity](../quest_ai_runner/self/SPECS.md#verify-system-integrity) (Verify system integrity)

**Measuring solution ids:**
- [measurement-harness](../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)
- [parent-confirmation](../quest_ai_runner/self/measuring_methods/SPECS.md#parent-confirmation)

**Ideal ids:**
- [QI4](../quest_ai_runner/SPECS.md#qi4) (Same Assistant Everywhere)

**Command:** esoi run hub_of_hubs --impl registry_scan

**Parent metric ids:**
- [metric-hub-of-hubs](#metric-for-verify-system-integrity-hub-of-hubs)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Expiration, Parameters.

### Metric for Verify system integrity (metric-earns-its-run)

<!-- esoi-base: purpose=0684da14 cascading_conditionals=4a64665a formula=99ce181c cascading_conditionals_when=b35a3af7 solution_ids=584f0427 measuring_solution_ids=ef3edf3e command=a99830df parent_metric_ids=7c5fcde7 -->

**Metric id:** metric-metric-earns-its-run · **Measures:** [verify-system-integrity](../quest_ai_runner/self/SPECS.md#verify-system-integrity)

**Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness))
> - **scripted-check** ([scripted-check](../quest_ai_runner/self/measuring_methods/SPECS.md#scripted-check))

**Purpose:** The pass rate, passed cases out of cases run, of each implementation on the same cases (switch or keep decisions on leaderboards, first selections, snapshot drift and the repository's own committed selection); each run is one row of the results file pinned to the commit and the cases hash.

**Cascading conditionals:**
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When:** the structure_library offline arm of evolve_by_metric runs the whole case set with no model call

**Solution ids:**
- [verify-system-integrity](../quest_ai_runner/self/SPECS.md#verify-system-integrity) (Verify system integrity)

**Measuring solution ids:**
- [measurement-harness](../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)
- [scripted-check](../quest_ai_runner/self/measuring_methods/SPECS.md#scripted-check)

**Command:** esoi run evolve_by_metric --impl structure_library

**Parent metric ids:**
- [QME7](#metric-for-verify-system-integrity-qme7)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Expiration, Parameters, Ideal ids.

### Metric for Verify system integrity (solution-coherence)

<!-- esoi-base: purpose=816f495e cascading_conditionals=4a64665a formula=99ce181c cascading_conditionals_when=bb7f7e57 solution_ids=584f0427 measuring_solution_ids=ef3edf3e command=3c4131ac parent_metric_ids=7c5fcde7 -->

**Metric id:** metric-solution-coherence · **Measures:** [verify-system-integrity](../quest_ai_runner/self/SPECS.md#verify-system-integrity)

**Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness))
> - **scripted-check** ([scripted-check](../quest_ai_runner/self/measuring_methods/SPECS.md#scripted-check))

**Purpose:** Per intent, from `python3 -m esoi.structure.structure_check.coherence --json`: whether solution_coherence names every solution and states every uses edge in one sentence, the roots and the solutions no edge reaches, whether solution_diagram draws exactly the uses edges with what each passes, the share of uses edges with both ends in code that the code shows, the share of import edges between the intent's solutions that a uses path covers, the largest fan-out and the depth. Cannot see: Reads the selected implementation's uses only; the code evidence is an import, a named id or interface, or an Assembler over declared seats, not a proof that one part calls the other; QAR composes many parts through its configuration modules, which this stage counts only where the user's own module names the part.

**Cascading conditionals:**
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When:** python3 -m esoi.structure.structure_check.coherence --gate exits 0 on the committed records (the floors of [rules.S39] in esoi.toml, measured when the tree was recorded, raised as the composition is typed, never lowered) after any change to a solution, an implementation's uses or the intent's paragraph or diagram

**Solution ids:**
- [verify-system-integrity](../quest_ai_runner/self/SPECS.md#verify-system-integrity) (Verify system integrity)

**Measuring solution ids:**
- [measurement-harness](../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)
- [scripted-check](../quest_ai_runner/self/measuring_methods/SPECS.md#scripted-check)

**Command:** python3 -m esoi.structure.structure_check.coherence --gate

**Parent metric ids:**
- [QME7](#metric-for-verify-system-integrity-qme7)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Expiration, Parameters, Ideal ids.
