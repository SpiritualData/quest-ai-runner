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

<!-- esoi-base: record=81d9e130 cascading_conditionals=4a64665a cascading_conditionals_when=dcc66891 solution_ids=9f13165c measuring_solution_ids=ef3edf3e parameters=4de84d73 command=96ae66a1 parent_metric_ids=3dfed14b -->

**Record**: The pass rate, passed cases out of cases run, of each implementation on the same cases, with the recorded cost as the tie-break; each run is one row of the results file pinned to the commit and the cases hash, and the leaderboard compares rows only when the hash matches. Cannot see: The price table covers input tokens only, and no live latency or pass rate per tier is seen, which needs real calls at each tier.

**Cascading conditionals**:
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When**: the multi_provider offline arm of model_providers runs the whole case set with no model call

**Solution ids**:
- [vendor-model-caller](../quest_ai_runner/world/model_plumbing/SPECS.md#vendor-model-caller) (Vendor Model Caller)

**Measuring solution ids**:
- [measurement-harness](../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)
- [scripted-check](../quest_ai_runner/self/measuring_methods/SPECS.md#scripted-check)

**Parameters**: {"measurement-harness": "Offline cases only (fake and dry-run providers), run in full with no model call: routing, tier fallback, retry, cost and pricing arithmetic. A case passes when the component produces the expected routing, fallback, retry or cost figure. All cases must pass. Better means: minimise cost per passing task by using the cheapest tier that passes; maximise availability through retry and tier fallback, and keep vendors swappable by configuration alone.", "scripted-check": "Promises are written as offline cases with fake and dry-run providers: which tier a task is routed to, how fallback and retry proceed when a provider fails, and that cost and price arithmetic is exact. Breaking any of these would cost whoever relies on the router more money or lose them availability."}

**Command**: esoi run model_providers --impl multi_provider

**Parent metric ids**:
- [metric-keep-a-working-stream](../quest_ai_runner/intelligence/SPECS.md#metric-keep-a-working-stream)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Name**: text` to fill one): Name, Purpose, Limitations, Expiration, Ideal ids.

### metric-talk-over-a-channel

<!-- esoi-base: record=eeda0558 cascading_conditionals=2b4e5f28 cascading_conditionals_when=8860a8ad solution_ids=1fa9d92a measuring_solution_ids=ef3edf3e parameters=422449fa command=3e102f1b parent_metric_ids=d7651570 -->

**Record**: The pass rate, passed cases out of cases run, of the live implementation on the rule's cases, recorded as a row of the results file pinned to the commit and the cases hash; a rule holds or does not, so the implementations are never ranked and a deliberately broken baseline must fail the same cases. Cannot see: The payload shapes are tolerant guesses (no live gateway was available), so the result is conformance to those shapes, and there is only one channel.

**Cascading conditionals**:
- idea [kind=idea | scale=default | tier=1]
  - **When**: a new alternative is described: rate its description on the five questions of the scale before it is built
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When**: the openclaw_bridge offline arm of talk_over_a_channel runs the whole case set with no model call
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When**: a single real case runs end to end and is hand-read: esoi run talk_over_a_channel --impl real_gateway --only CHN-001 --max-calls 0

**Solution ids**:
- [intake-sources](../quest_ai_runner/body/SPECS.md#intake-sources) (Intake Sources)

**Measuring solution ids**:
- [measurement-harness](../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)
- [scripted-check](../quest_ai_runner/self/measuring_methods/SPECS.md#scripted-check)

**Parameters**: {"measurement-harness": "Offline cases against a fake MCP gateway, run in full, then one sampled real run: ordered inbound messages, key-spelling drift, non-message and malformed events, wire failure and dead gateway, long-poll clamp, attachments, send args and ids, allowed tools only, close. A case passes when the channel behaves as the wire contract says; all cases must pass.", "scripted-check": "The promises are the gateway wire contract rules above, written as offline cases with a fake gateway. A rule holds or does not, so implementations are never ranked, and a deliberately broken baseline must fail the same cases. Breaking a rule would lose or reorder a person's messages or let a disallowed tool be called."}

**Command**: esoi run talk_over_a_channel --impl openclaw_bridge

**Parent metric ids**:
- [metric-claim-reach](../quest_ai_runner/SPECS.md#metric-claim-reach)
- [metric-take-in-the-world](../quest_ai_runner/SPECS.md#metric-take-in-the-world)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Name**: text` to fill one): Name, Purpose, Limitations, Expiration, Ideal ids.

### metric-watch-a-run

<!-- esoi-base: record=a531a5ea cascading_conditionals=cea83311 cascading_conditionals_when=b4e0d0be solution_ids=8c247693 measuring_solution_ids=fe5f27e4 parameters=45a6f132 command=9bbf6068 parent_metric_ids=535fc9fb -->

**Record**: The pass rate, passed cases out of cases run, of each implementation on the same cases, with the recorded cost as the tie-break; each run is one row of the results file pinned to the commit and the cases hash, and the leaderboard compares rows only when the hash matches. Cannot see: It cannot see whether a signal improved a run: the offline arm checks only that the digest holds the evidence a label turns on, the live signal arm has never been recorded, and no run with the overseer is compared with the same run without it, so the overseer's value net of its cost is unknown while it runs by default. The measure the owner's definition needs (per risk category, the selected response against no response with a significance test, and its effect on the overall QAR metric) is not built. The signal match itself needs a model and is not seen offline.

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

**Measuring solution ids**:
- [measurement-harness](../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)
- [labelled-answer-check](../quest_ai_runner/self/measuring_methods/SPECS.md#labelled-answer-check)
- [scripted-check](../quest_ai_runner/self/measuring_methods/SPECS.md#scripted-check)

**Parameters**: {"measurement-harness": "Hand-labelled overseer scenarios in contrast pairs, run offline in full, plus a live arm for the signal match and a sampled real run. A case passes when the digest holds the evidence its label turns on, or when the signal is parsed and degrades to proceed as expected. All offline cases must pass. The digest sheds history operations first and prior escalations last, so the refusal rule keeps its evidence.", "labelled-answer-check": "The cases are hand-labelled scenarios, each in a contrast pair, labelled with the evidence the digest must hold. The offline arm scores the digest against those labels; the live signal arm scores the signal match.", "scripted-check": "Signal parsing and degrade-to-proceed in the judges are checked offline with scripted inputs, with no model call."}

**Command**: esoi run overseer_signals --impl live_model; esoi run overseer_signals --impl digest_probe

**Parent metric ids**:
- [metric-qar-overall](../quest_ai_runner/self/SPECS.md#metric-qar-overall)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Name**: text` to fill one): Name, Purpose, Limitations, Expiration, Ideal ids.

### QME7

<!-- esoi-base: record=97936f4c cascading_conditionals=4a64665a cascading_conditionals_when=b35a3af7 solution_ids=8509050a measuring_solution_ids=554efb0d parameters=6ba18b05 command=a99830df parent_metric_ids=535fc9fb -->

**Record**: share of solutions whose selected implementation has a recorded result on the committed code and is not beaten by a rival on the same cases, from esoi check --strict

**Cascading conditionals**:
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When**: the structure_library offline arm of evolve_by_metric runs the whole case set with no model call

**Solution ids**:
- [system-integrity](../quest_ai_runner/self/SPECS.md#system-integrity) (Integrity)

**Measuring solution ids**:
- [measurement-harness](../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)

**Parameters**: {"measurement-harness": "Offline, no model call, read from esoi check --strict. The measure is the share of solutions whose selected implementation has a recorded result on the committed code and is not beaten by a rival on the same cases. Better means: a higher share."}

**Command**: esoi run evolve_by_metric --impl structure_library

**Parent metric ids**:
- [metric-qar-overall](../quest_ai_runner/self/SPECS.md#metric-qar-overall)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Name**: text` to fill one): Name, Purpose, Limitations, Expiration, Ideal ids.

### metric-know-the-world

<!-- esoi-base: record=952819f0 cascading_conditionals=4a64665a cascading_conditionals_when=916387c3 solution_ids=ba4f5e73 measuring_solution_ids=cd4c6f6b parameters=20c11e02 command=5cf1bddf parent_metric_ids=535fc9fb -->

**Record**: Per implementation on the same labelled world questions: the share of claims supported by a cited source, a calibration error over stated confidence, and cost per answer; one row per run pinned to the commit and the cases hash. Cannot see: Not built: no case set, arm or command exists yet. Reference evidence strength is set by the case author; a supported claim can still be the wrong advice for the person; a live research source makes runs differ over time.

**Cascading conditionals**:
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When**: the web_with_support_check offline arm of know_the_world runs the whole case set with no model call

**Solution ids**:
- [the-science](../quest_ai_runner/world/SPECS.md#the-science) (Science)

**Measuring solution ids**:
- [measurement-harness](../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)
- [labelled-answer-check](../quest_ai_runner/self/measuring_methods/SPECS.md#labelled-answer-check)

**Parameters**: {"measurement-harness": "Labelled world questions, the same for every implementation, run offline in full. Per claim, a case passes when the claim is supported by a cited source and stated with a confidence that matches the evidence. Better means: maximise supported claims; minimise the gap between stated confidence and how often claims hold; minimise cost per answer. Recorded per implementation: the share of claims supported by a cited source, a calibration error over stated confidence, and cost per answer.", "labelled-answer-check": "The cases are world questions labelled with reference evidence and its strength, set by the case author. Answers are scored against those labels: supported by a cited source, and stated confidence against how often claims hold."}

**Command**: esoi run know_the_world --impl science

**Parent metric ids**:
- [metric-qar-overall](../quest_ai_runner/self/SPECS.md#metric-qar-overall)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Name**: text` to fill one): Name, Purpose, Limitations, Expiration, Ideal ids.

### metric-hub-of-hubs

<!-- esoi-base: record=e0e55542 cascading_conditionals=4a64665a cascading_conditionals_when=6242489c solution_ids=8509050a measuring_solution_ids=ef3edf3e parameters=a5a44e3c ideal_ids=34c09ad5 command=62808515 parent_metric_ids=7c5fcde7 -->

**Record**: Per area and check pass or fail with the reason; coverage; the share of capabilities needing no code per integration; days since research per area (oldest and mean); the vendor branches found in core with file and line; the combined score; one row per run pinned to the commit and cases hash, no model call. The floor is run by hand (esoi run hub_of_hubs --impl hub_of_hubs.broken.vendor_grep:build). Cannot see: Freshness is the date a person or the autopilot recorded, not proof that the research was good; findings are from secondary web results; a probe exists for four of ten areas; the capability list is hand-kept.

**Cascading conditionals**:
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When**: the registry_scan offline arm of hub_of_hubs runs the whole case set with no model call

**Solution ids**:
- [system-integrity](../quest_ai_runner/self/SPECS.md#system-integrity) (Integrity)

**Measuring solution ids**:
- [measurement-harness](../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)
- [scripted-check](../quest_ai_runner/self/measuring_methods/SPECS.md#scripted-check)

**Parameters**: {"measurement-harness": "Offline, no model call, one scan per area of the hub registry; the same eight checks run for every area. A check passes or fails with its reason, all must pass. The eight checks: a hub is registered or none is recorded as existing; at least half the wired hub connections (a connection is a class gained through one hub, never one service) need no code; no single-service integration is hand-wired where a hub covers it unless waived with a reason; research is within 90 days; the area has one seam in code; its hub is selectable by metric; core holds no vendor branch for it; a fake hub added through its configuration entry works with zero library edits. Better means: coverage, integration by configuration and freshness up, vendor branches down. Recorded: per area and check pass or fail with the reason; coverage; the share of capabilities needing no code per integration; days since research per area (oldest and mean); the vendor branches found in core with file and line; the combined score. The floor is run by hand (esoi run hub_of_hubs --impl hub_of_hubs.broken.vendor_grep:build).", "scripted-check": "The promises are the eight registry checks above, read from the hub registry and the code with no model call. Breaking one would leave a hub unregistered, a vendor branch in core, or a new hub needing library edits, so whoever adds a hub by configuration would be let down."}

**Ideal ids**:
- [QI4](../quest_ai_runner/SPECS.md#qi4) (Same Assistant Everywhere)

**Command**: esoi run hub_of_hubs --impl registry_scan

**Parent metric ids**:
- [QME7](#qme7)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Name**: text` to fill one): Name, Purpose, Limitations, Expiration.

### QME9

<!-- esoi-base: record=e5c27878 cascading_conditionals=4a64665a cascading_conditionals_when=6242489c solution_ids=8509050a measuring_solution_ids=cc45e746 parameters=ab12184b ideal_ids=34c09ad5 command=62808515 parent_metric_ids=6da6444b -->

**Record**: share of the hub-of-hubs checks that hold: hubs registered, built on by configuration, researched within 90 days, one seam per area, no vendor branch in core, a fake hub accepted by configuration. Read from metric-hub-of-hubs; offline.

**Cascading conditionals**:
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When**: the registry_scan offline arm of hub_of_hubs runs the whole case set with no model call

**Solution ids**:
- [system-integrity](../quest_ai_runner/self/SPECS.md#system-integrity) (Integrity)

**Measuring solution ids**:
- [measurement-harness](../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)
- [parent-confirmation](../quest_ai_runner/self/measuring_methods/SPECS.md#parent-confirmation)

**Parameters**: {"measurement-harness": "Offline, no model call. The measure is the share of the hub-of-hubs checks that hold: hubs registered, built on by configuration, researched within 90 days, one seam per area, no vendor branch in core, a fake hub accepted by configuration. Better means: a higher share.", "parent-confirmation": "The parent metric is metric-hub-of-hubs, which this number is read from. It is run with esoi run hub_of_hubs --impl registry_scan."}

**Ideal ids**:
- [QI4](../quest_ai_runner/SPECS.md#qi4) (Same Assistant Everywhere)

**Command**: esoi run hub_of_hubs --impl registry_scan

**Parent metric ids**:
- [metric-hub-of-hubs](#metric-hub-of-hubs)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Name**: text` to fill one): Name, Purpose, Limitations, Expiration.

### metric-metric-earns-its-run

<!-- esoi-base: record=0684da14 cascading_conditionals=4a64665a cascading_conditionals_when=b35a3af7 solution_ids=8509050a measuring_solution_ids=ef3edf3e parameters=10ed6539 command=a99830df parent_metric_ids=7c5fcde7 -->

**Record**: The pass rate, passed cases out of cases run, of each implementation on the same cases (switch or keep decisions on leaderboards, first selections, snapshot drift and the repository's own committed selection); each run is one row of the results file pinned to the commit and the cases hash.

**Cascading conditionals**:
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When**: the structure_library offline arm of evolve_by_metric runs the whole case set with no model call

**Solution ids**:
- [system-integrity](../quest_ai_runner/self/SPECS.md#system-integrity) (Integrity)

**Measuring solution ids**:
- [measurement-harness](../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)
- [scripted-check](../quest_ai_runner/self/measuring_methods/SPECS.md#scripted-check)

**Parameters**: {"measurement-harness": "Offline cases over the evolve-by-metric rules, run in full, the same for each implementation: switch or keep decisions on leaderboards, first selections, snapshot drift and the repository's own committed selection. A case passes when the decision is the right one; all must pass. The aim is that a better part replaces the current one only on a statistically significant gain on the same cases, and that the running system's selection follows the records.", "scripted-check": "The promise is written as the decision rules above: a better part replaces the current one only on a statistically significant gain on the same cases, and the running selection matches the records. If a rule were not kept, a part could be swapped on noise, or the system could run a part the records do not support."}

**Command**: esoi run evolve_by_metric --impl structure_library

**Parent metric ids**:
- [QME7](#qme7)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Name**: text` to fill one): Name, Purpose, Limitations, Expiration, Ideal ids.

### metric-solution-coherence

<!-- esoi-base: record=816f495e cascading_conditionals=4a64665a cascading_conditionals_when=bb7f7e57 solution_ids=8509050a measuring_solution_ids=ef3edf3e parameters=ccb7521e command=3c4131ac parent_metric_ids=7c5fcde7 -->

**Record**: Per intent, from `python3 -m esoi.structure.structure_check.coherence --json`: whether solution_coherence names every solution and states every uses edge in one sentence, the roots and the solutions no edge reaches, whether solution_diagram draws exactly the uses edges with what each passes, the share of uses edges with both ends in code that the code shows, the share of import edges between the intent's solutions that a uses path covers, the largest fan-out and the depth. Cannot see: Reads the selected implementation's uses only; the code evidence is an import, a named id or interface, or an Assembler over declared seats, not a proof that one part calls the other; QAR composes many parts through its configuration modules, which this stage counts only where the user's own module names the part.

**Cascading conditionals**:
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When**: python3 -m esoi.structure.structure_check.coherence --gate exits 0 on the committed records (the floors of [rules.S39] in esoi.toml, measured when the tree was recorded, raised as the composition is typed, never lowered) after any change to a solution, an implementation's uses or the intent's paragraph or diagram

**Solution ids**:
- [system-integrity](../quest_ai_runner/self/SPECS.md#system-integrity) (Integrity)

**Measuring solution ids**:
- [measurement-harness](../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)
- [scripted-check](../quest_ai_runner/self/measuring_methods/SPECS.md#scripted-check)

**Parameters**: {"measurement-harness": "Offline over every intent, run in full with no model call, read from the structure coherence check (python3 -m esoi.structure.structure_check.coherence --json). An intent passes when its solutions are explained by one coherent paragraph and one diagram that match how they relate in the records and in the code, in a hierarchy a reader can take in. Recorded per intent: whether the paragraph names every solution and states every uses edge in one sentence; the roots and the solutions no edge reaches; whether the diagram draws exactly the uses edges with what each passes; the share of uses edges with both ends in code that the code shows; the share of import edges between the intent's solutions that a uses path covers; the largest fan-out and the depth.", "scripted-check": "The promise is that each intent's paragraph and diagram state exactly the uses edges that the records declare and the code shows. If it were broken, a reader would be misled about how the solutions relate."}

**Command**: python3 -m esoi.structure.structure_check.coherence --gate

**Parent metric ids**:
- [QME7](#qme7)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Name**: text` to fill one): Name, Purpose, Limitations, Expiration, Ideal ids.
