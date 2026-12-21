# Specifications of request_intake

**Quest Requests**
*Generated from the CSV files in this folder by `esoi check --write-docs` (or `esoi specs pages`). You may edit the fields below, here on GitHub or in an editor: write each field as `**Name**: text`, a list as bullets, a new specification as a `### new` heading with its fields under the kind it belongs to. A field written by a person carries `[human]` inside its bold name (generated; leave it as it is). Then run `esoi specs apply`, which writes your changes into the CSV files; `esoi check` reports a page with changes not yet applied. Lines that start with `>` are generated and are not read back.*

**Go to**: [Overview of this folder](README.md) · Parent intent: [Quest Consciousness](../SPECS.md#consciousness)

## Intent

### request_intake

<!-- esoi-base: name=d9efeb15 vision_statement=b1e817d6 opportunities=538a8918 solution_coherence=8074153f implements=a3990cad artifacts=b9eda294 disadvantages=2b12743c advantages=2223c768 description=73d41f69 -->

**Name:** Quest Requests

**Vision statement:** Every request made in Quest is taken in once by the same AI.

**Opportunities:** A runner is reached from many places and each has its own failure and cost, which the parent solution measures one by one and none together: a short chat message must not pay for a long run, an image has to be described before it can ground an answer, input that arrives while a run works must be heard at the next decision, a terminal session needs helper calls that cost a fraction of a cent, and a developer needs a package that installs and runs on an empty environment, learned from documents and examples that are kept true.

**Solution coherence:** Quest Requests takes every request in once and gives each Quest surface the same understanding of it. Take In The World accepts a request from a chat channel, the terminal or the embedded package and says where it goes. Receive Input Mid Run holds what a person sends while work runs and hands it to the run's next decision exactly once. Describe An Attachment turns an attached image into text the AI can use.

**Implements:** [quest-requests](../SPECS.md#quest-requests) (Take in Quest requests)

**Artifacts:**
- [quest_ai_runner/consciousness/request_intake/poller.py](poller.py)

**Disadvantages:** Large and stateful, with several guards that interact, so edge cases such as orphaned claims are hard to see.

**Advantages:** Event-driven, restart-safe, and degrades instead of crashing on transient errors.

**Description:** Discovers due tasks per scan, deduplicates by signature across restarts, claims through the backend, hands each task to the executor with bounded concurrency, and pauses pickup when the host is overloaded. A task a killed lane left in_progress is re-queued on the next start only through the failed-task automated rerun gate (rerun_gate.py): at most two automated reruns, each with a note the rerun is told, then an ask to the task's creator, settled on each housekeeping pass.

> Not filled in (add a line such as `**Solution diagram:** text` to fill one): Solution diagram.

## Ideals

### ideal-dependable-delivery

<!-- esoi-base: name=483e63e3 principle=06662c6e state_description=572eab6c hints_of_measurement=0dc3abfe problem_ids=d0488842 solution_ids=607c30d1 -->

**Name:** Dependable Delivery

**Principle:** What is handed to the system arrives once, in order, and is accounted for.

**State description:** A queued task is claimed once and ends reported as done, failed or needing a person; a channel message is delivered once and in order.

**Hints of measurement:** Scripted queues and channels show no loss, no duplicate, no early or misrouted run.

**Problem ids:**
- [QP1](../../../esoi/transitional-hub-parts/SPECS.md#qp1) (Lost Or Unreported Tasks)

**Solution ids:**
- [quest-consciousness](../../SPECS.md#quest-consciousness) (Make the assistant each Quest user's own)
- [quest-requests](../SPECS.md#quest-requests) (Take in Quest requests)
- [receive-input-mid-run](../../../esoi/transitional-hub-parts/SPECS.md#receive-input-mid-run) (Receive input mid run)

> Not filled in (add a line such as `**Parent ideal ids:** text` to fill one): Parent ideal ids.

## Implementations

### take-in-the-world:ways_in

<!-- esoi-base: name=6139c32f description=c744bb4e advantages=f923be63 disadvantages=a84e1417 artifacts=d17a59fb solution_id=14a28160 uses_solution_ids=15adedb2 -->

**Name:** Channels, Terminal and Package as Ways In

**Description:** Each way in is its own measured solution, and every one hands its request to the same router. The package's front door is taught by its documents (explain-qar), shown by its examples (learn-by-example) and set up through one layered configuration (configure-a-lane).

**Advantages:** A new channel is one more solution beneath this one, measured on its own.

**Disadvantages:** No metric judges the ways in together; only each one's own.

**Artifacts:**
- [quest_ai_runner/consciousness/ways_in.py](../ways_in.py)

**Solution id:** [take-in-the-world](../../../esoi/transitional-hub-parts/SPECS.md#take-in-the-world) (Take in requests from anywhere)

**Uses solution ids:**
- [plan-a-request-into-pieces](../../../esoi/transitional-hub-parts/SPECS.md#plan-a-request-into-pieces) (Plan a request into pieces)
- [declare-and-read-request-sources](../../body/SPECS.md#declare-and-read-request-sources) (Declare and read request sources)
- [quest-context](../../body/SPECS.md#quest-context) (Give each request the person's own Quest context)
- [verify-system-integrity](../../self/SPECS.md#verify-system-integrity) (Verify system integrity)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.

### receive-input-mid-run:in_memory

<!-- esoi-base: name=a2f6d589 description=4e02d065 advantages=c40f66fb disadvantages=c3843603 artifacts=3fea7ffa solution_id=ad082a92 -->

**Name:** In-Memory Thread-Safe Inbox

**Description:** Holds a dictionary of per-conversation lists behind a lock inside the library's inbox module, satisfying the port with push, drain and peek. The orchestrator drains it between planner steps. Measured by plugging it into the live orchestrator and running synthetic cases where messages are pushed before or during a run, plus direct port-contract operations, with no model calls.

**Advantages:** Simple, fast, thread-safe, and app-agnostic, so the same inbox serves chat, a frontend or anything else; the measurement checks delivery through the real planning loop and catches loss or cross-conversation leaks. Selected because: fixed in code

**Disadvantages:** State is lost on restart and is not shared across processes or hosts, so a multi-process deployment needs a different implementation; the cases do not cover the deep retry boundary where a subprocess cannot be re-prompted.

**Artifacts:**
- [quest_ai_runner/intelligence/mind/delegation/inbox.py](../../intelligence/mind/delegation/inbox.py)

**Solution id:** [receive-input-mid-run](../../../esoi/transitional-hub-parts/SPECS.md#receive-input-mid-run) (Receive input mid run)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### describe-an-attachment:vision_description

<!-- esoi-base: name=a32350f4 description=bb448613 advantages=f06b30ba disadvantages=b793e7d9 artifacts=3ca4bfcd solution_id=1701af71 uses_solution_ids=204542ee -->

**Name:** One Vision-Model Call per Image (Today)

**Description:** Each attached image is sent to the configured vision model with a describe prompt and the text is added to the grounding.

**Advantages:** Built; the only arm that makes the model call.

**Disadvantages:** Not measured; its cost, time and value are unknown until the metric is built.

**Artifacts:**
- [quest_ai_runner/intelligence/mind/context_intake/attachments.py](../../intelligence/mind/context_intake/attachments.py)

**Solution id:** [describe-an-attachment](../../../esoi/transitional-hub-parts/SPECS.md#describe-an-attachment) (Describe an attachment)

**Uses solution ids:**
- [call-a-vendors-model](../../../esoi/transitional-hub-parts/SPECS.md#call-a-vendors-model) (Call a vendor's model)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.

### describe-an-attachment:skip_images

<!-- esoi-base: name=4ce1de87 description=07a30fe0 advantages=6b8fe033 disadvantages=39aa5218 solution_id=1701af71 -->

**Name:** No Description, the Image Is Named Only (Proposed)

**Description:** Proposed. The image is listed by name and type with no description, so no vision call is made.

**Advantages:** No cost; no image data leaves the process.

**Disadvantages:** The reply cannot use what is in the image; not built.

**Solution id:** [describe-an-attachment](../../../esoi/transitional-hub-parts/SPECS.md#describe-an-attachment) (Describe an attachment)

> Not filled in (add a line such as `**Artifacts:** text` to fill one): Artifacts, Sub intent, Uses solution ids.

## Metrics

### Metric for Plan a request into pieces (route-a-message)

<!-- esoi-base: purpose=db31edd7 cascading_conditionals=e6508a87 formula=be5ba40b cascading_conditionals_when=ee6a3ffd solution_ids=52ff1c49 measuring_solution_ids=2fda3bfd command=d91a8075 parent_metric_ids=3dd2632d -->

**Metric id:** metric-route-a-message · **Measures:** [plan-a-request-into-pieces](../../../esoi/transitional-hub-parts/SPECS.md#plan-a-request-into-pieces)

**Formula:** [(measurement-harness, 0.3333), (when-metrics-are-run, 0.3333), (labelled-answer-check, 0.3333)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness))
> - **when-metrics-are-run** ([when-metrics-are-run](../../self/measuring_methods/SPECS.md#when-metrics-are-run))
> - **labelled-answer-check** ([labelled-answer-check](../../self/measuring_methods/SPECS.md#labelled-answer-check))

**Purpose:** The pass rate, passed cases out of cases run, of each implementation on the same cases, with the recorded cost as the tie-break; each run is one row of the results file pinned to the commit and the cases hash, and the leaderboard compares rows only when the hash matches. Cannot see: The pre-route is not decided here (pre_route_then_planner is the operate-a-quest stack measured on routing only and ties the planner at no lower cost).

**Cascading conditionals:**
- idea [kind=idea | scale=default | tier=1]
  - **When:** a new alternative is described: rate its description on the five questions of the scale before it is built
- offline [sample=full | real=no | gate=competitive | tier=2]
  - **When:** the keyword_rules no-model floor arm of classification runs the whole case set with no model call, validating the cases and scorer before any model is paid for
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When:** a single real case runs end to end and is hand-read
- three [sample=sample:3 | real=yes | gate=all-pass | tier=4]
  - **When:** the cases and scorer are validated offline and a call budget is set
- ten [sample=sample:10 | real=yes | gate=all-pass | max-age-days=30 | tier=5]
- thirty [sample=sample:30 | real=yes | max-age-days=30 | tier=6]

**Solution ids:**
- [plan-a-request-into-pieces](../../../esoi/transitional-hub-parts/SPECS.md#plan-a-request-into-pieces) (Plan a request into pieces)

**Measuring solution ids:**
- [measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)
- [when-metrics-are-run](../../self/measuring_methods/SPECS.md#when-metrics-are-run)
- [labelled-answer-check](../../self/measuring_methods/SPECS.md#labelled-answer-check)

**Command:** esoi run classification --impl qar_planner

**Parent metric ids:**
- [metric-core-ml-tasks](../../intelligence/mind/SPECS.md#metric-for-plan-a-request-into-pieces-core-ml-tasks)
- [metric-take-in-the-world](../../SPECS.md#metric-for-take-in-requests-from-anywhere)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Expiration, Parameters, Ideal ids.

### Metric for Feed context sources

<!-- esoi-base: purpose=b35f252b cascading_conditionals=4a64665a formula=392bb512 cascading_conditionals_when=8c5fcb07 solution_ids=a830ae59 measuring_solution_ids=dff9f50a command=30b8092a parent_metric_ids=c7b389da -->

**Metric id:** metric-feed-context-sources · **Measures:** [feed-context-sources](../../body/internal_context/SPECS.md#feed-context-sources)

**Formula:** [(measurement-harness, 0.5), (build-a-world-for-a-request-to-act-on, 0.5)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness))
> - **build-a-world-for-a-request-to-act-on** ([build-a-world-for-a-request-to-act-on](../../../esoi/transitional-hub-parts/SPECS.md#build-a-world-for-a-request-to-act-on))

**Purpose:** The pass rate, passed cases out of cases run, of the live implementation on the rule's cases, recorded as a row of the results file pinned to the commit and the cases hash; a rule holds or does not, so the implementations are never ranked and a deliberately broken baseline must fail the same cases. Cannot see: Covers the quest channels only; Drive, inbound mail, Notion and chat sources need real accounts. The cases state rules the code already follows, so passing is a regression pin, not evidence a rule is right.

**Cascading conditionals:**
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When:** the update_engine offline arm of feed_context_sources runs the whole case set with no model call

**Solution ids:**
- [feed-context-sources](../../body/internal_context/SPECS.md#feed-context-sources) (Feed context sources)

**Measuring solution ids:**
- [measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)
- [build-a-world-for-a-request-to-act-on](../../../esoi/transitional-hub-parts/SPECS.md#build-a-world-for-a-request-to-act-on)

**Command:** esoi run feed_context_sources --impl quest_channels

**Parent metric ids:**
- [metric-take-in-the-world](../../SPECS.md#metric-for-take-in-requests-from-anywhere)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Expiration, Parameters, Ideal ids.

### Metric for Receive input mid run

<!-- esoi-base: purpose=04ba96ed cascading_conditionals=4a64665a formula=1f00d1f7 cascading_conditionals_when=203b97d8 solution_ids=ad082a92 measuring_solution_ids=3fbb6d3b command=d908bf90 parent_metric_ids=c7b389da -->

**Metric id:** metric-receive-input-mid-run · **Measures:** [receive-input-mid-run](../../../esoi/transitional-hub-parts/SPECS.md#receive-input-mid-run)

**Formula:** [(measurement-harness, 0.3333), (scripted-check, 0.3333), (resource-metering, 0.3333)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness))
> - **scripted-check** ([scripted-check](../../self/measuring_methods/SPECS.md#scripted-check))
> - **resource-metering** ([resource-metering](../../self/measuring_methods/SPECS.md#resource-metering))

**Purpose:** The pass rate, passed cases out of cases run, of the live implementation on the rule's cases, recorded as a row of the results file pinned to the commit and the cases hash; a rule holds or does not, so the implementations are never ranked and a deliberately broken baseline must fail the same cases. The measured part is recorded per arm (the one-shot subprocess runner and the stream_json runner on the same cases) as one row each: pass rate on the floor cases, send-to-seen latency p50 and p90 in seconds (from the push to the model receiving the message: the planner prompt, or the worker's replay of it), acted-on share (steer cases whose required change happened, checked by a deterministic file or command check, no judge), stop-to-quiet time p90 (stop request to the last tool event), lost-work incidents (must be zero) and cost per run in dollars. The one-shot arm scores its latency as the end of the run by construction. Cannot see: A distributed inbox (for example Redis) is a consumer's and is not compared, and the loop cases cover the planner's drain points only. The live deep-worker session is pinned offline against a scripted stand-in, which cannot show latency, acted-on share, stop-to-quiet time or cost; the task and chat surfaces still claim through a 15 s throttle outside a live session.

**Cascading conditionals:**
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When:** the in_memory offline arm of receive_input_mid_run runs the whole case set with no model call

**Solution ids:**
- [receive-input-mid-run](../../../esoi/transitional-hub-parts/SPECS.md#receive-input-mid-run) (Receive input mid run)

**Measuring solution ids:**
- [measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)
- [scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)
- [resource-metering](../../self/measuring_methods/SPECS.md#resource-metering)

**Command:** esoi run receive_input_mid_run --impl in_memory

**Parent metric ids:**
- [metric-take-in-the-world](../../SPECS.md#metric-for-take-in-requests-from-anywhere)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Expiration, Parameters, Ideal ids.

### Metric for Take in requests from anywhere (expose-the-public-api)

<!-- esoi-base: purpose=89798c1e cascading_conditionals=2b4e5f28 formula=99ce181c cascading_conditionals_when=4f5835c3 solution_ids=14a28160 measuring_solution_ids=ef3edf3e command=836e28a8 parent_metric_ids=c7b389da -->

**Metric id:** metric-expose-the-public-api · **Measures:** [take-in-the-world](../../../esoi/transitional-hub-parts/SPECS.md#take-in-the-world)

**Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness))
> - **scripted-check** ([scripted-check](../../self/measuring_methods/SPECS.md#scripted-check))

**Purpose:** The pass rate, passed cases out of cases run, of the live implementation on the rule's cases, recorded as a row of the results file pinned to the commit and the cases hash; a rule holds or does not, so the implementations are never ranked and a deliberately broken baseline must fail the same cases. Cannot see: The name list is hand-written from the docs, so a new public name is covered only once someone adds a case.

**Cascading conditionals:**
- idea [kind=idea | scale=default | tier=1]
  - **When:** a new alternative is described: rate its description on the five questions of the scale before it is built
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When:** the live_surface offline arm of expose_the_public_api runs the whole case set with no model call
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When:** a single real case runs end to end and is hand-read: esoi run expose_the_public_api --impl live_surface --only API-001 --max-calls 0

**Solution ids:**
- [take-in-the-world](../../../esoi/transitional-hub-parts/SPECS.md#take-in-the-world) (Take in requests from anywhere)

**Measuring solution ids:**
- [measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)
- [scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)

**Command:** esoi run expose_the_public_api --impl live_surface

**Parent metric ids:**
- [metric-take-in-the-world](../../SPECS.md#metric-for-take-in-requests-from-anywhere)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Expiration, Parameters, Ideal ids.

### Metric for Take in requests from anywhere (learn-by-example)

<!-- esoi-base: purpose=82fcdfe1 cascading_conditionals=2b4e5f28 formula=99ce181c cascading_conditionals_when=0b3a8423 solution_ids=14a28160 measuring_solution_ids=ef3edf3e command=62751dc1 parent_metric_ids=65c7d678 -->

**Metric id:** metric-learn-by-example · **Measures:** [take-in-the-world](../../../esoi/transitional-hub-parts/SPECS.md#take-in-the-world)

**Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness))
> - **scripted-check** ([scripted-check](../../self/measuring_methods/SPECS.md#scripted-check))

**Purpose:** The pass rate, passed cases out of cases run, of the live implementation on the rule's cases, recorded as a row of the results file pinned to the commit and the cases hash; a rule holds or does not, so the implementations are never ranked and a deliberately broken baseline must fail the same cases. Cannot see: e2e_demo.py and textual_demo.py need a live Quest backend and a terminal, so only their import, refusal-to-start and stub behaviour are scored, not a full run.

**Cascading conditionals:**
- idea [kind=idea | scale=default | tier=1]
  - **When:** a new alternative is described: rate its description on the five questions of the scale before it is built
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When:** the live_examples offline arm of learn_by_example runs the whole case set with no model call
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When:** a single real case runs end to end and is hand-read: esoi run learn_by_example --impl live_examples --only EXM-001 --max-calls 0

**Solution ids:**
- [take-in-the-world](../../../esoi/transitional-hub-parts/SPECS.md#take-in-the-world) (Take in requests from anywhere)

**Measuring solution ids:**
- [measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)
- [scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)

**Command:** esoi run learn_by_example --impl live_examples

**Parent metric ids:**
- [metric-expose-the-public-api](#metric-for-take-in-requests-from-anywhere-expose-the-public-api)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Expiration, Parameters, Ideal ids.

### Metric for Take in Quest requests (configure-a-lane)

<!-- esoi-base: purpose=e79cd2f6 cascading_conditionals=2b4e5f28 formula=99ce181c cascading_conditionals_when=1d155587 solution_ids=a3990cad measuring_solution_ids=ef3edf3e command=987f2004 parent_metric_ids=7c5fcde7 -->

**Metric id:** metric-configure-a-lane · **Measures:** [quest-requests](../SPECS.md#quest-requests)

**Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness))
> - **scripted-check** ([scripted-check](../../self/measuring_methods/SPECS.md#scripted-check))

**Purpose:** The pass rate, passed cases out of cases run, of the live implementation on the rule's cases, recorded as a row of the results file pinned to the commit and the cases hash; a rule holds or does not, so the implementations are never ranked and a deliberately broken baseline must fail the same cases. Cannot see: Covers the scalar fields a lane commonly sets, not every one of the roughly 100 RunnerConfig fields.

**Cascading conditionals:**
- idea [kind=idea | scale=default | tier=1]
  - **When:** a new alternative is described: rate its description on the five questions of the scale before it is built
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When:** the qar_config offline arm of configure_a_lane runs the whole case set with no model call
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When:** a single real case runs end to end and is hand-read: esoi run configure_a_lane --impl qar_config --only CFG-001 --max-calls 0

**Solution ids:**
- [quest-requests](../SPECS.md#quest-requests) (Take in Quest requests)

**Measuring solution ids:**
- [measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)
- [scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)

**Command:** esoi run configure_a_lane --impl qar_config

**Parent metric ids:**
- [QME7](../../../esoi/SPECS.md#metric-for-verify-system-integrity-qme7)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Expiration, Parameters, Ideal ids.

### Metric for Take in requests from anywhere (operate-from-a-terminal)

<!-- esoi-base: purpose=4a50dbbe cascading_conditionals=2b4e5f28 formula=99ce181c cascading_conditionals_when=fbf085a0 solution_ids=14a28160 measuring_solution_ids=ef3edf3e command=922406c4 parent_metric_ids=c7b389da -->

**Metric id:** metric-operate-from-a-terminal · **Measures:** [take-in-the-world](../../../esoi/transitional-hub-parts/SPECS.md#take-in-the-world)

**Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness))
> - **scripted-check** ([scripted-check](../../self/measuring_methods/SPECS.md#scripted-check))

**Purpose:** The pass rate, passed cases out of cases run, of the live implementation on the rule's cases, recorded as a row of the results file pinned to the commit and the cases hash; a rule holds or does not, so the implementations are never ranked and a deliberately broken baseline must fail the same cases. Cannot see: The interactive surfaces (chat TUI, poll loop, channel, serve-files) need a terminal or a server and are pinned only by their own tests.

**Cascading conditionals:**
- idea [kind=idea | scale=default | tier=1]
  - **When:** a new alternative is described: rate its description on the five questions of the scale before it is built
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When:** the qar_main offline arm of operate_from_a_terminal runs the whole case set with no model call
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When:** a single real case runs end to end and is hand-read: esoi run operate_from_a_terminal --impl real_console_script --only CLI-001 --max-calls 0

**Solution ids:**
- [take-in-the-world](../../../esoi/transitional-hub-parts/SPECS.md#take-in-the-world) (Take in requests from anywhere)

**Measuring solution ids:**
- [measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)
- [scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)

**Command:** esoi run operate_from_a_terminal --impl cli_commands

**Parent metric ids:**
- [metric-take-in-the-world](../../SPECS.md#metric-for-take-in-requests-from-anywhere)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Expiration, Parameters, Ideal ids.

### Metric for Take in requests from anywhere (explain-qar)

<!-- esoi-base: purpose=3188f911 cascading_conditionals=4a64665a formula=99ce181c cascading_conditionals_when=5e32d613 solution_ids=14a28160 measuring_solution_ids=ef3edf3e command=2a6535bb parent_metric_ids=65c7d678 -->

**Metric id:** metric-explain-qar · **Measures:** [take-in-the-world](../../../esoi/transitional-hub-parts/SPECS.md#take-in-the-world)

**Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness))
> - **scripted-check** ([scripted-check](../../self/measuring_methods/SPECS.md#scripted-check))

**Purpose:** The pass rate, passed cases out of cases run, of the live implementation on the rule's cases, recorded as a row of the results file pinned to the commit and the cases hash; a rule holds or does not, so the implementations are never ranked and a deliberately broken baseline must fail the same cases.

**Cascading conditionals:**
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When:** the shipped_docs offline arm of explain_qar runs the whole case set with no model call

**Solution ids:**
- [take-in-the-world](../../../esoi/transitional-hub-parts/SPECS.md#take-in-the-world) (Take in requests from anywhere)

**Measuring solution ids:**
- [measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)
- [scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)

**Command:** esoi run explain_qar --impl shipped_docs

**Parent metric ids:**
- [metric-expose-the-public-api](#metric-for-take-in-requests-from-anywhere-expose-the-public-api)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Expiration, Parameters, Ideal ids.

### Metric for Describe an attachment

<!-- esoi-base: purpose=9c6445ab formula=27acc815 solution_ids=1701af71 measuring_solution_ids=890fde66 ideal_ids=4b361c2b command=c5a244ed parent_metric_ids=c7b389da -->

**Metric id:** metric-describe-an-attachment · **Measures:** [describe-an-attachment](../../../esoi/transitional-hub-parts/SPECS.md#describe-an-attachment)

**Formula:** [(measurement-harness, 0.3333), (when-metrics-are-run, 0.3333), (resource-metering, 0.3333)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness))
> - **when-metrics-are-run** ([when-metrics-are-run](../../self/measuring_methods/SPECS.md#when-metrics-are-run))
> - **resource-metering** ([resource-metering](../../self/measuring_methods/SPECS.md#resource-metering))

**Purpose:** Per implementation on the same cases, with cost per use and time per use; one row per run pinned to the commit and the cases hash. NOT BUILT: unmeasured until its arm exists. Cannot see: Not built: no image cases, arm or command exist yet, and a live arm needs a vision model call, so it runs only by decision. Pass rate depends on the answering model as much as on the description.

**Cascading conditionals:**

**Solution ids:**
- [describe-an-attachment](../../../esoi/transitional-hub-parts/SPECS.md#describe-an-attachment) (Describe an attachment)

**Measuring solution ids:**
- [measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)
- [when-metrics-are-run](../../self/measuring_methods/SPECS.md#when-metrics-are-run)
- [resource-metering](../../self/measuring_methods/SPECS.md#resource-metering)

**Ideal ids:**
- [QI2](../../body/SPECS.md#qi2) (Personally Grounded Help)

**Command:** esoi run describe_an_attachment --impl vision_description

**Parent metric ids:**
- [metric-take-in-the-world](../../SPECS.md#metric-for-take-in-requests-from-anywhere)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Expiration, Parameters.

### Metric for Run an AI session in a terminal (assist-a-terminal-session)

<!-- esoi-base: purpose=d781cf84 cascading_conditionals=9ee05a53 formula=88990cd7 cascading_conditionals_when=69c03413 solution_ids=dbacb1fc measuring_solution_ids=9b2692c4 command=16d600a6 parent_metric_ids=c7b389da -->

**Metric id:** metric-assist-a-terminal-session · **Measures:** [run-an-ai-session-in-a-terminal](../../../esoi/transitional-hub-parts/SPECS.md#run-an-ai-session-in-a-terminal)

**Formula:** [(measurement-harness, 0.25), (labelled-answer-check, 0.25), (resource-metering, 0.25), (when-metrics-are-run, 0.25)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness))
> - **labelled-answer-check** ([labelled-answer-check](../../self/measuring_methods/SPECS.md#labelled-answer-check))
> - **resource-metering** ([resource-metering](../../self/measuring_methods/SPECS.md#resource-metering))
> - **when-metrics-are-run** ([when-metrics-are-run](../../self/measuring_methods/SPECS.md#when-metrics-are-run))

**Purpose:** Per implementation on the same cases, with cost per use and time per use; one row per run pinned to the commit and the cases hash. NOT BUILT: unmeasured until its arm exists. Cannot see: Not built: no case set or arm exists yet. Labelled commands are few; the acknowledgement's usefulness to a person is a judgement the cases cannot make, so removing the call is an open option.

**Cascading conditionals:**
- idea [kind=idea | scale=default | tier=1]
  - **When:** a new alternative is described: rate its description on the five questions of the scale before it is built
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When:** the rules_only no-model floor arm of assist_a_terminal_session runs the whole case set with no model call
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When:** a single real case runs end to end and is hand-read: esoi run assist_a_terminal_session --impl fast_model_helpers_live --only AST-ACK-01 --max-calls 3
- live [real=yes | max-age-days=90 | tier=4]
  - **When:** a person approved the spend under the metric run policy

**Solution ids:**
- [run-an-ai-session-in-a-terminal](../../../esoi/transitional-hub-parts/SPECS.md#run-an-ai-session-in-a-terminal) (Run an AI session in a terminal)

**Measuring solution ids:**
- [measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)
- [labelled-answer-check](../../self/measuring_methods/SPECS.md#labelled-answer-check)
- [resource-metering](../../self/measuring_methods/SPECS.md#resource-metering)
- [when-metrics-are-run](../../self/measuring_methods/SPECS.md#when-metrics-are-run)

**Command:** esoi run assist_a_terminal_session --impl fast_model_helpers_live; esoi run assist_a_terminal_session --impl fast_model_helpers

**Parent metric ids:**
- [metric-take-in-the-world](../../SPECS.md#metric-for-take-in-requests-from-anywhere)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Expiration, Parameters, Ideal ids.
