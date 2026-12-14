# Specifications of esoi

**Quest AI Runner**
*Generated from the CSV files in this folder by `esoi check --write-docs` (or `esoi specs pages`). You may edit the fields below, here on GitHub or in an editor: write each field as `**Name**: text`, a list as bullets, a new specification as a `### new` heading with its fields under the kind it belongs to. A field written by a person carries `[human]` inside its bold name (generated; leave it as it is). Then run `esoi specs apply`, which writes your changes into the CSV files; `esoi check` reports a page with changes not yet applied. Lines that start with `>` are generated and are not read back.*

**Go to**: [Overview of this folder](README.md)

**Sub-intents**:
- [body](../quest_ai_runner/body/SPECS.md#body) (Quest Body)
- [consciousness](../quest_ai_runner/consciousness/SPECS.md#consciousness) (Quest Consciousness)
- [intelligence](../quest_ai_runner/intelligence/SPECS.md#intelligence) (Intelligence)
- [self](../quest_ai_runner/self/SPECS.md#self) (Quest Self)
- [world](../quest_ai_runner/world/SPECS.md#world) (World)

## Intent

### quest-ai-runner

<!-- esoi-base: name=6fc90178 vision_statement=8488a22a opportunities=bd4a8862 solution_coherence=f6502bd0 description=0ae147a8 advantages=11688493 disadvantages=6cef29d5 -->

**Name**: Quest AI Runner

**Vision statement**: A Quest user's AI system continuously evolves to help the user continuously evolve towards their intents.

**Opportunities**: Because the intelligence is the hub's and only Quest's own is kept here, what real people correct in Quest can return to the hub as cases and alternatives, and every other product on the hub gains from it. An assistant that knows a person's intents could also come to anticipate them, preparing a decision before the person thinks to ask for it.

**Solution coherence**: Quest AI Runner applies the AI Hub of Hubs to Quest: the hub supplies the intelligence, and each solution here says what only Quest can say. Quest Body declares what a person's Quest holds and which operations Quest supports, so the hub reads and acts there as the account truly is. Quest Consciousness says who is asking, which representative serves them and which decisions are theirs, so nothing that is the person's to decide is settled without them. Quest Intelligence gives every request its place among the person's quests and says when work may run unasked. Quest World fences what the assistant may reach and change beyond the person's Quest. Quest Self holds the whole to what a person meets across a day, at a cost that a person with nothing but the app can bear, and keeps here only what is Quest's own.

**Description**: The AI Hub of Hubs is applied to Quest. The hub is responsible for the intelligence any product could use: asking models, choosing and gathering context, planning, judging work, recalling practiced operations and learning from corrections. This intent scopes what only Quest can say: what a person's Quest holds and whose material may be read for whom, which operations Quest supports and how each is called, which steps are the person's to decide, when work may run unasked, what a reply may claim about the account, and what all of it may cost a person who has nothing but the app.

**Advantages**: Every improvement to the hub reaches each Quest user with no work here. What is kept here is small enough to be read whole, and every line of it is about Quest.

**Disadvantages**: The hub and this library release separately, so a change in one can break a turn until the two are pinned together. A capability the hub does not yet cover is built here first and moved later, or waits.

> Not filled in (add a line such as `**Implements**: text` to fill one): Implements, Solution diagram, Uses solution ids.

## Metrics

### metric-call-a-model

<!-- esoi-base: name=d1ad483d purpose=9f1626ca record=aa3b1149 cascading_conditionals=4a64665a cascading_conditionals_when=dcc66891 solution_ids=9f13165c command=96ae66a1 parent_metric_ids=3dfed14b -->

**Name**: Provider routing, fallback, retry and cost correctness

**Purpose**: routing, tier fallback, retry, cost and pricing arithmetic on offline cases (fake and dry-run providers) Read in this direction: minimise cost per passing task by using the cheapest tier that passes; maximise availability through retry and tier fallback, and keep vendors swappable by configuration alone. The price table covers input tokens only, and no live latency or pass rate per tier is seen, which needs real calls at each tier.

**Record**: The pass rate, passed cases out of cases run, of each implementation on the same cases, with the recorded cost as the tie-break; each run is one row of the results file pinned to the commit and the cases hash, and the leaderboard compares rows only when the hash matches.

**Cascading conditionals**:
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When**: the multi_provider offline arm of model_providers runs the whole case set with no model call

**Solution ids**:
- [vendor-model-caller](../quest_ai_runner/world/model_plumbing/SPECS.md#vendor-model-caller) (Vendor Model Caller)

**Command**: esoi run model_providers --impl multi_provider

**Parent metric ids**:
- [metric-keep-a-working-stream](../quest_ai_runner/intelligence/SPECS.md#metric-keep-a-working-stream) (Step continuity at cost over multi-step requests)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Limitations**: text` to fill one): Limitations, Expiration, Ideal ids.

### metric-talk-over-a-channel

<!-- esoi-base: name=01a8b836 purpose=1099336a record=3188f911 cascading_conditionals=2b4e5f28 cascading_conditionals_when=8860a8ad solution_ids=1fa9d92a command=3e102f1b parent_metric_ids=d7651570 -->

**Name**: Channel transport conformance to the gateway wire contract

**Purpose**: offline cases with a fake MCP gateway: ordered inbound messages, key-spelling drift, non-message and malformed events, wire failure and dead gateway, long-poll clamp, attachments, send args and ids, allowed tools only, close The payload shapes are tolerant guesses (no live gateway was available), so the result is conformance to those shapes, and there is only one channel.

**Record**: The pass rate, passed cases out of cases run, of the live implementation on the rule's cases, recorded as a row of the results file pinned to the commit and the cases hash; a rule holds or does not, so the implementations are never ranked and a deliberately broken baseline must fail the same cases.

**Cascading conditionals**:
- idea [kind=idea | scale=default | tier=1]
  - **When**: a new alternative is described: rate its description on the five questions of the scale before it is built
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When**: the openclaw_bridge offline arm of talk_over_a_channel runs the whole case set with no model call
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When**: a single real case runs end to end and is hand-read: esoi run talk_over_a_channel --impl real_gateway --only CHN-001 --max-calls 0

**Solution ids**:
- [intake-sources](../quest_ai_runner/body/SPECS.md#intake-sources) (Intake Sources)

**Command**: esoi run talk_over_a_channel --impl openclaw_bridge

**Parent metric ids**:
- [metric-claim-reach](../quest_ai_runner/SPECS.md#metric-claim-reach) (Combined world score)
- [metric-take-in-the-world](../quest_ai_runner/SPECS.md#metric-take-in-the-world) (Ways in that pass their own metric)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Limitations**: text` to fill one): Limitations, Expiration, Ideal ids.

### metric-watch-a-run

<!-- esoi-base: name=8f9ede08 purpose=d17a333c record=aa3b1149 limitations=124df176 cascading_conditionals=cea83311 cascading_conditionals_when=b4e0d0be solution_ids=8c247693 command=9bbf6068 parent_metric_ids=535fc9fb -->

**Name**: Overseer digest evidence and signal correctness on labelled scenarios

**Purpose**: digest evidence on hand-labelled scenarios (contrast pairs), offline; signal match in a live arm; signal parsing and degrade-to-proceed in judges The signal match itself needs a model and is not seen offline. The digest sheds history operations first and prior escalations last, so the refusal rule keeps its evidence.

**Record**: The pass rate, passed cases out of cases run, of each implementation on the same cases, with the recorded cost as the tie-break; each run is one row of the results file pinned to the commit and the cases hash, and the leaderboard compares rows only when the hash matches.

**Limitations**: It cannot see whether a signal improved a run: the offline arm checks only that the digest holds the evidence a label turns on, the live signal arm has never been recorded, and no run with the overseer is compared with the same run without it, so the overseer's value net of its cost is unknown while it runs by default. The measure the owner's definition needs (per risk category, the selected response against no response with a significance test, and its effect on the overall QAR metric) is not built.

**Cascading conditionals**:
- idea [kind=idea | scale=default | tier=1]
  - **When**: a new alternative is described: rate its description on the five questions of the scale before it is built
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When**: the digest_probe offline arm of overseer_signals runs the whole case set with no model call
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When**: a single real case runs end to end and is hand-read: esoi run overseer_signals --impl live_model --only OVS-001 --max-calls 2
- live [real=yes | max-age-days=90]
  - **When**: a person approved the spend under the metric run policy

**Solution ids**:
- [nervous-system](../quest_ai_runner/intelligence/SPECS.md#nervous-system) (Nervous System)

**Command**: esoi run overseer_signals --impl live_model; esoi run overseer_signals --impl digest_probe

**Parent metric ids**:
- [metric-qar-overall](../quest_ai_runner/self/SPECS.md#metric-qar-overall) (QAR overall score)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Expiration**: text` to fill one): Expiration, Ideal ids.

### QME7

<!-- esoi-base: name=358b59db purpose=aee3d5e0 record=97936f4c cascading_conditionals=4a64665a cascading_conditionals_when=b35a3af7 solution_ids=8509050a command=a99830df parent_metric_ids=535fc9fb -->

**Name**: Parts selected by measurement

**Purpose**: share of solutions whose selected implementation has a recorded result on the committed code and is not beaten by a rival on the same cases

**Record**: share of solutions whose selected implementation has a recorded result on the committed code and is not beaten by a rival on the same cases, from esoi check --strict

**Cascading conditionals**:
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When**: the structure_library offline arm of evolve_by_metric runs the whole case set with no model call

**Solution ids**:
- [system-integrity](../quest_ai_runner/self/SPECS.md#system-integrity) (Integrity)

**Command**: esoi run evolve_by_metric --impl structure_library

**Parent metric ids**:
- [metric-qar-overall](../quest_ai_runner/self/SPECS.md#metric-qar-overall) (QAR overall score)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Limitations**: text` to fill one): Limitations, Expiration, Ideal ids.

### metric-know-the-world

<!-- esoi-base: name=85aac8c6 purpose=33e0f617 record=14fc513a limitations=1c454247 cascading_conditionals=4a64665a cascading_conditionals_when=916387c3 solution_ids=ba4f5e73 command=5cf1bddf parent_metric_ids=535fc9fb -->

**Name**: Supported and calibrated answers to world questions

**Purpose**: Measures whether claims about the world are supported by a cited source and stated with a confidence that matches the evidence. Read in this direction: maximise supported claims; minimise the gap between stated confidence and how often claims hold; minimise cost per answer.

**Record**: Per implementation on the same labelled world questions: the share of claims supported by a cited source, a calibration error over stated confidence, and cost per answer; one row per run pinned to the commit and the cases hash.

**Limitations**: Not built: no case set, arm or command exists yet. Reference evidence strength is set by the case author; a supported claim can still be the wrong advice for the person; a live research source makes runs differ over time.

**Cascading conditionals**:
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When**: the web_with_support_check offline arm of know_the_world runs the whole case set with no model call

**Solution ids**:
- [the-science](../quest_ai_runner/world/SPECS.md#the-science) (Science)

**Command**: esoi run know_the_world --impl science

**Parent metric ids**:
- [metric-qar-overall](../quest_ai_runner/self/SPECS.md#metric-qar-overall) (QAR overall score)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Expiration**: text` to fill one): Expiration, Ideal ids.

### metric-hub-of-hubs

<!-- esoi-base: name=9637e5d6 purpose=ad035e83 record=6bd1829e limitations=81da5093 cascading_conditionals=4a64665a cascading_conditionals_when=6242489c solution_ids=8509050a ideal_ids=34c09ad5 command=62808515 parent_metric_ids=7c5fcde7 -->

**Name**: Hub of hubs

**Purpose**: Measures, offline, how far QAR is a hub of hubs. Per area of the hub registry eight checks hold or not: a hub is registered or none is recorded as existing, at least half the wired hub connections (a connection is a class gained through one hub, never one service) need no code, no single-service integration is hand-wired where a hub covers it unless waived with a reason, research is within 90 days, the area has one seam in code, its hub is selectable by metric, core holds no vendor branch for it, and a fake hub added through its configuration entry works with zero library edits. Read in this direction: coverage, integration by configuration and freshness up, vendor branches down.

**Record**: Per area and check pass or fail with the reason; coverage; the share of capabilities needing no code per integration; days since research per area (oldest and mean); the vendor branches found in core with file and line; the combined score; one row per run pinned to the commit and cases hash, no model call. The floor is run by hand (esoi run hub_of_hubs --impl hub_of_hubs.broken.vendor_grep:build).

**Limitations**: Freshness is the date a person or the autopilot recorded, not proof that the research was good; findings are from secondary web results; a probe exists for four of ten areas; the capability list is hand-kept.

**Cascading conditionals**:
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When**: the registry_scan offline arm of hub_of_hubs runs the whole case set with no model call

**Solution ids**:
- [system-integrity](../quest_ai_runner/self/SPECS.md#system-integrity) (Integrity)

**Ideal ids**:
- [QI4](../quest_ai_runner/SPECS.md#qi4) (Same Assistant Everywhere)

**Command**: esoi run hub_of_hubs --impl registry_scan

**Parent metric ids**:
- [QME7](#qme7) (Parts selected by measurement)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Expiration**: text` to fill one): Expiration.

### QME9

<!-- esoi-base: name=9637e5d6 purpose=7e143363 record=e5c27878 cascading_conditionals=4a64665a cascading_conditionals_when=6242489c solution_ids=8509050a ideal_ids=34c09ad5 command=62808515 parent_metric_ids=6da6444b -->

**Name**: Hub of hubs

**Purpose**: share of the hub-of-hubs checks that hold: hubs registered, built on by configuration, researched within 90 days, one seam per area, no vendor branch in core, a fake hub accepted by configuration

**Record**: share of the hub-of-hubs checks that hold: hubs registered, built on by configuration, researched within 90 days, one seam per area, no vendor branch in core, a fake hub accepted by configuration. Read from metric-hub-of-hubs; offline.

**Cascading conditionals**:
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When**: the registry_scan offline arm of hub_of_hubs runs the whole case set with no model call

**Solution ids**:
- [system-integrity](../quest_ai_runner/self/SPECS.md#system-integrity) (Integrity)

**Ideal ids**:
- [QI4](../quest_ai_runner/SPECS.md#qi4) (Same Assistant Everywhere)

**Command**: esoi run hub_of_hubs --impl registry_scan

**Parent metric ids**:
- [metric-hub-of-hubs](#metric-hub-of-hubs) (Hub of hubs)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Limitations**: text` to fill one): Limitations, Expiration.

### metric-metric-earns-its-run

<!-- esoi-base: name=562fb0c7 purpose=37d75b4b record=0684da14 cascading_conditionals=4a64665a cascading_conditionals_when=b35a3af7 solution_ids=8509050a command=a99830df parent_metric_ids=7c5fcde7 -->

**Name**: Correct selection decisions over the evolve-by-metric cases

**Purpose**: Ensures a better part replaces the current one only on a statistically significant gain on the same cases, and that the running system's selection follows the records.

**Record**: The pass rate, passed cases out of cases run, of each implementation on the same cases (switch or keep decisions on leaderboards, first selections, snapshot drift and the repository's own committed selection); each run is one row of the results file pinned to the commit and the cases hash.

**Cascading conditionals**:
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When**: the structure_library offline arm of evolve_by_metric runs the whole case set with no model call

**Solution ids**:
- [system-integrity](../quest_ai_runner/self/SPECS.md#system-integrity) (Integrity)

**Command**: esoi run evolve_by_metric --impl structure_library

**Parent metric ids**:
- [QME7](#qme7) (Parts selected by measurement)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Limitations**: text` to fill one): Limitations, Expiration, Ideal ids.

### metric-solution-coherence

<!-- esoi-base: name=cdc3c64d purpose=0e1a8ed7 record=d1a6fa5b limitations=fa72cf3b cascading_conditionals=4a64665a cascading_conditionals_when=bb7f7e57 solution_ids=8509050a command=3c4131ac parent_metric_ids=7c5fcde7 -->

**Name**: Intents whose solutions one paragraph and one diagram explain as the code builds them

**Purpose**: Every intent's solutions are explained by one coherent paragraph and one diagram that match how they relate in the records and in the code, in a hierarchy a reader can take in.

**Record**: Per intent, from `python3 -m esoi.structure.structure_check.coherence --json`: whether solution_coherence names every solution and states every uses edge in one sentence, the roots and the solutions no edge reaches, whether solution_diagram draws exactly the uses edges with what each passes, the share of uses edges with both ends in code that the code shows, the share of import edges between the intent's solutions that a uses path covers, the largest fan-out and the depth.

**Limitations**: Reads the selected implementation's uses only; the code evidence is an import, a named id or interface, or an Assembler over declared seats, not a proof that one part calls the other; QAR composes many parts through its configuration modules, which this stage counts only where the user's own module names the part.

**Cascading conditionals**:
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When**: python3 -m esoi.structure.structure_check.coherence --gate exits 0 on the committed records (the floors of [rules.S39] in esoi.toml, measured when the tree was recorded, raised as the composition is typed, never lowered) after any change to a solution, an implementation's uses or the intent's paragraph or diagram

**Solution ids**:
- [system-integrity](../quest_ai_runner/self/SPECS.md#system-integrity) (Integrity)

**Command**: python3 -m esoi.structure.structure_check.coherence --gate

**Parent metric ids**:
- [QME7](#qme7) (Parts selected by measurement)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Expiration**: text` to fill one): Expiration, Ideal ids.
