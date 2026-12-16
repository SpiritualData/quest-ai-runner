# Specifications of request_intake

**Quest Requests**
*Generated from the CSV files in this folder by `esoi check --write-docs` (or `esoi specs pages`). You may edit the fields below, here on GitHub or in an editor: write each field as `**Name**: text`, a list as bullets, a new specification as a `### new` heading with its fields under the kind it belongs to. A field written by a person carries `[human]` inside its bold name (generated; leave it as it is). Then run `esoi specs apply`, which writes your changes into the CSV files; `esoi check` reports a page with changes not yet applied. Lines that start with `>` are generated and are not read back.*

**Go to**: [Overview of this folder](README.md) · Parent intent: [Quest Consciousness](../SPECS.md#consciousness)

## Intent

### request_intake

<!-- esoi-base: name=d9efeb15 vision_statement=b1e817d6 implements=a3990cad opportunities=538a8918 artifacts=b9eda294 disadvantages=2b12743c advantages=2223c768 description=73d41f69 solution_coherence=8074153f -->

**Name**: Quest Requests

**Vision statement**: Every request made in Quest is taken in once by the same AI.

**Implements**: [quest-requests](../SPECS.md#quest-requests) (Quest Requests)

**Opportunities**: A runner is reached from many places and each has its own failure and cost, which the parent solution measures one by one and none together: a short chat message must not pay for a long run, an image has to be described before it can ground an answer, input that arrives while a run works must be heard at the next decision, a terminal session needs helper calls that cost a fraction of a cent, and a developer needs a package that installs and runs on an empty environment, learned from documents and examples that are kept true.

**Artifacts**:
- [quest_ai_runner/consciousness/request_intake/poller.py](poller.py)

**Disadvantages**: Large and stateful, with several guards that interact, so edge cases such as orphaned claims are hard to see.

**Advantages**: Event-driven, restart-safe, and degrades instead of crashing on transient errors.

**Description**: Discovers due tasks per scan, deduplicates by signature across restarts, claims through the backend, hands each task to the executor with bounded concurrency, and pauses pickup when the host is overloaded. A task a killed lane left in_progress is re-queued on the next start only through the failed-task automated rerun gate (rerun_gate.py): at most two automated reruns, each with a note the rerun is told, then an ask to the task's creator, settled on each housekeeping pass.

**Solution coherence**: Quest Requests takes every request in once and gives each Quest surface the same understanding of it. Take In The World accepts a request from a chat channel, the terminal or the embedded package and says where it goes. Receive Input Mid Run holds what a person sends while work runs and hands it to the run's next decision exactly once. Describe An Attachment turns an attached image into text the AI can use.

> Not filled in (add a line such as `**Solution diagram**: text` to fill one): Solution diagram.

## Problems

### QP1

<!-- esoi-base: name=89ade307 description=56d36a62 who_has_it=5e89eff0 significance=df9e24b7 impediment=cbd5de51 workarounds=cecfa34c solution_ids=0192bdcd ideal_ids=9ca4276a -->

**Name**: Lost Or Unreported Tasks

**Description**: Quest tasks attached to goals can be lost, run twice, or end without an outcome the person sees.

**Who has it**: Quest users and teams who delegate research, drafting, checking and follow-up to AI, and the operators who run the worker.

**Significance**: Delegated work that does not happen, or happens twice, stalls the goals it was meant to move, and people who cannot rely on it stop delegating.

**Impediment**: Several workers can poll the same queue and claims race, tasks have schedules and representatives, the worker can stop between claim and report, and a task has to be understood in the context of its goal.

**Workarounds**: Doing the task by hand in a general chat assistant; scheduled scripts; a single worker; a database claim flag; manual re-queueing.

**Solution ids**:
- [quest-requests](../SPECS.md#quest-requests) (Quest Requests)
- [quest-consciousness](../../SPECS.md#quest-consciousness) (Quest Consciousness)
- [receive-input-mid-run](#receive-input-mid-run) (Receive Input Mid Run)

**Ideal ids**:
- [ideal-dependable-delivery](#ideal-dependable-delivery) (Dependable Delivery)

> Not filled in (add a line such as `**Constraints**: text` to fill one): Constraints, Parent problem ids.

## Ideals

### ideal-dependable-delivery

<!-- esoi-base: name=483e63e3 principle=06662c6e state_description=572eab6c hints_of_measurement=0dc3abfe problem_ids=d0488842 solution_ids=607c30d1 -->

**Name**: Dependable Delivery

**Principle**: What is handed to the system arrives once, in order, and is accounted for.

**State description**: A queued task is claimed once and ends reported as done, failed or needing a person; a channel message is delivered once and in order.

**Hints of measurement**: Scripted queues and channels show no loss, no duplicate, no early or misrouted run.

**Problem ids**:
- [QP1](#qp1) (Lost Or Unreported Tasks)

**Solution ids**:
- [quest-consciousness](../../SPECS.md#quest-consciousness) (Quest Consciousness)
- [quest-requests](../SPECS.md#quest-requests) (Quest Requests)
- [receive-input-mid-run](#receive-input-mid-run) (Receive Input Mid Run)

> Not filled in (add a line such as `**Parent ideal ids**: text` to fill one): Parent ideal ids.

## Solutions

> **Solutions of this intent at a glance** (generated)
>
> - [take-in-the-world](#take-in-the-world): Accept each request through its own channel, describe what came with it, and route it to the handling it needs. Chosen now: [Channels, terminal and package as ways in](#take-in-the-worldways_in) (it is the one selected).
> - [receive-input-mid-run](#receive-input-mid-run): Holds each message a person sends during a run and delivers it once to the next decision of that same run. Chosen now: [In-memory thread-safe inbox](#receive-input-mid-runin_memory) (it is the one selected and the metric determines it best, 13 of 13 cases).
> - [describe-an-attachment](#describe-an-attachment): A prompt declared as a prompt spec makes one model call to describe an attached image so a reply can be grounded in it. Chosen now: [One vision-model call per image (today)](#describe-an-attachmentvision_description) (it is the one selected). The metric's leader is [No description, the image is named only (proposed)](#describe-an-attachmentskip_images).

### take-in-the-world

<!-- esoi-base: name=5f3cd464 description=18b07375 purpose=a027633d approach=ec904fa8 out_of_scope=2ea98f4e measures_of_success=2c4268bc milestones=dc014f94 parameters=903ea500 inputs=870842d5 outputs=e5229ebb usage_notes=97d5290e application_question=e4986317 problem_ids=afa0cf13 ideal_ids=34c09ad5 metric_ids=02229d07 implementations=b4c5eb5a interface_name=c50eb83f selected=b4c5eb5a authoritative_metric_id=c7b389da delegates_to=60822aee specializes=dd42a63b milestones_sentence=f5b40a0b -->

> Chosen now: [Channels, terminal and package as ways in](#take-in-the-worldways_in) (it is the one selected).

**Name**: Take In The World

**Description**: The AI can be reached from wherever the person works.

**Purpose**: Let a person or a program reach the runner from wherever they work and be understood the same way.

**Approach**: Accept each request through its own channel, describe what came with it, and route it to the handling it needs.

**Out of scope**: Turning a request into an answer or a run (the Mind does that), classifying it as a message route (the Planner does that) and reading its attachments (describe-an-attachment does that).

**Measures of success**: Each way in passes its own metric; no request is misrouted or lost between channels.

**Milestones**:
- way-measured-solution [metric=metric-take-in-the-world@tier-2]
  - **Sentence**: Every way in is a measured solution beneath this one (each with its own metric).

**Parameters**: None.

**Inputs**: A message, a terminal command, an attachment or a library call.

**Outputs**: One routed turn with its context sources.

**Usage notes**: A container: its parts are measured, not the whole.

**Application question**: What do you want to ask or hand over, in a message, command or attachment?

**Problem ids**:
- [QP4](../../SPECS.md#qp4) (Different Answers On Different Surfaces)

**Ideal ids**:
- [QI4](../../SPECS.md#qi4) (Same Assistant Everywhere)

**Metric ids**:
- [metric-take-in-the-world](../../SPECS.md#metric-take-in-the-world)
- [metric-expose-the-public-api](#metric-expose-the-public-api)
- [metric-learn-by-example](#metric-learn-by-example)
- [metric-operate-from-a-terminal](#metric-operate-from-a-terminal)
- [metric-explain-qar](#metric-explain-qar)

**Implementations**:
- [ways_in](#take-in-the-worldways_in) (Channels, terminal and package as ways in)

**Interface name**: RequestTakingIn

**Selected**: [ways_in](#take-in-the-worldways_in) (Channels, terminal and package as ways in)

**Authoritative metric id**: [metric-take-in-the-world](../../SPECS.md#metric-take-in-the-world)

**Delegates to**:
- [planner](../../intelligence/mind/SPECS.md#planner) (Planner)
- [describe-an-attachment](#describe-an-attachment) (Describe An Attachment)

**Specializes**: @hub/request-intake

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations**: text`.

> Not filled in (add a line such as `**Knowledge**: text` to fill one): Knowledge, Tags, Effects, Change driver, Adopts.

### receive-input-mid-run

<!-- esoi-base: name=043b7dff description=37da64c1 purpose=18bf4bef approach=59c5cf66 out_of_scope=45a26f6d measures_of_success=0dddeeeb milestones=415de229 knowledge=21aea859 parameters=543c69d0 inputs=dadbac7e outputs=c6a888dc effects=27995366 usage_notes=45c490e5 application_question=14584393 problem_ids=d0488842 ideal_ids=9ca4276a metric_ids=d9276340 implementations=f16d854a interface_name=ac249f13 selected=f35aacd3 authoritative_metric_id=d9276340 delegates_to=da50551a specializes=dd42a63b milestones_sentence=1d11481b -->

> Chosen now: [In-memory thread-safe inbox](#receive-input-mid-runin_memory) (it is the one selected and the metric determines it best, 13 of 13 cases).

**Name**: Receive Input Mid Run

**Description**: A person can redirect an assistant while it works.

**Purpose**: Lets a person change direction, pause or stop an assistant while it works, and be heard at its next decision.

**Approach**: Holds each message a person sends during a run and delivers it once to the next decision of that same run.

**Out of scope**: Ordering messages across different conversations, and choosing how a run responds to what it is told.

**Measures of success**: A message pushed before or during a run reaches the next planner decision once, only for its own conversation, through a real orchestrator, and the port contract holds. For a deep worker with a live session: every message is written once and only to its own run (two concurrent runs never cross), one that lands as the run finishes is delivered once or left unclaimed, none is lost (a message written but not confirmed seen comes back as unseen), and work finished before a stop or pause is kept. Measured next to those: send-to-seen latency (p50 and p90 seconds, from the push to the model receiving it), acted-on share (steer cases whose required change happened, checked deterministically), stop-to-quiet time (from the stop request to the last tool event) and cost per run (dollars the run reports). Standing conditions: Deliver every pushed message to the next decision of the planner or of the running worker, exactly once, only for its own run. Lose none silently.

**Milestones**:
- message-reaches-its [metric=metric-receive-input-mid-run@tier-2]
  - **Sentence**: Each message reaches its own run's next decision exactly once, with send-to-seen latency, acted-on share, stop-to-quiet time and cost per run recorded on live stream-json runs at 3, then 10, then 30 runs, cheapest model first.

**Knowledge**: Interfaces used to hand-wire pending-input callables, so one generic, application-agnostic inbox replaced them. A running deep worker CAN be re-prompted: Claude Code's stream-json session takes a user message on stdin while a tool runs and reads it at its next step (0.4 s after that tool finished in a probe on this machine, 2026-10-19), and takes an interrupt that stops the running step and keeps the session. The one-shot subprocess runner cannot, so there a message is seen only at the next attempt boundary; the stream_json deep runner (run-deep-work) is the alternative that closes that gap. A priority flag documented to move running work to the background did not do so in the probe, so only the default priority is used.

**Parameters**: No tuning parameters: the contract is three calls keyed by a conversation id (push, drain, peek). A distributed implementation chooses its own storage settings.

**Inputs**: A conversation id and a message string on push; a conversation id on drain and peek.

**Outputs**: Drain returns and removes the pending messages in arrival order; peek returns them without removing.

**Effects**: Drain empties that conversation's queue. The orchestrator drains between goal-loop steps when an inbox is wired.

**Usage notes**: Push once per incoming message from whatever interface receives it and wire the same inbox into the orchestrator. Supply a shared implementation when several processes serve one conversation.

**Application question**: What do you want to change, pause or stop while your assistant is working?

**Problem ids**:
- [QP1](#qp1) (Lost Or Unreported Tasks)

**Ideal ids**:
- [ideal-dependable-delivery](#ideal-dependable-delivery) (Dependable Delivery)

**Metric ids**:
- [metric-receive-input-mid-run](#metric-receive-input-mid-run)

**Implementations**:
- [in_memory](#receive-input-mid-runin_memory) (In-memory thread-safe inbox)
- [resume_session](../../intelligence/mind/SPECS.md#receive-input-mid-runresume_session) (Resume the stored session (the person's short message))

**Interface name**: InputInbox

**Selected**: [in_memory](#receive-input-mid-runin_memory) (In-memory thread-safe inbox)

**Authoritative metric id**: [metric-receive-input-mid-run](#metric-receive-input-mid-run)

**Delegates to**:
- [quest-requests](../SPECS.md#quest-requests) (Quest Requests)
- [the-mind](../../intelligence/SPECS.md#the-mind) (Mind)

**Specializes**: @hub/request-intake

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations**: text`.

> Not filled in (add a line such as `**Tags**: text` to fill one): Tags, Change driver, Adopts.

### describe-an-attachment

<!-- esoi-base: name=4a00478b description=362fd40f purpose=e01c95b0 approach=187c8e48 out_of_scope=6e6e9fe8 measures_of_success=d1fd9513 milestones=15f06979 knowledge=2f24696f parameters=10fdb158 inputs=8b4c2c4c outputs=5f15010f effects=b71834d6 usage_notes=43b49aaf application_question=0c974b69 problem_ids=4421a273 ideal_ids=4b361c2b metric_ids=576a04cc implementations=2e502b53 interface_name=8df2668d selected=f33aa046 authoritative_metric_id=576a04cc delegates_to=990b1151 specializes=dd42a63b milestones_sentence=bfbfcdcf -->

> Chosen now: [One vision-model call per image (today)](#describe-an-attachmentvision_description) (it is the one selected). The metric's leader is [No description, the image is named only (proposed)](#describe-an-attachmentskip_images).

**Name**: Describe An Attachment

**Description**: An attached image reaches the AI as text it can use.

**Purpose**: Gives a person the text a vision model writes for an image a person attached at a cost and delay that its metric accepts.

**Approach**: A prompt declared as a prompt spec makes one model call to describe an attached image so a reply can be grounded in it.

**Out of scope**: Choosing the model tier (model-tier-chooser does that), receiving the attachment (take-in-the-world does that) and the surrounding turn or run.

**Measures of success**: The metric is read from the cases without invented readings. Standing conditions: Never invent a reading. Add no time before a chat reply.

**Milestones**:
- its-metric-has
  - **Sentence**: Its metric has a case set and a recorded result for the current arm and the no-model floor.
- model-call-stays
  - **Sentence**: The model call stays only while it beats the floor on the metric.

**Knowledge**: Proposed 2026-10-28 so that this prompt has a solution and a metric that justify its cost, time and value; not built, so the metric is unmeasured and the current call is a direction, not a measured win.

**Parameters**: The model tier and any cap the module states.

**Inputs**: The files a person attached: file name, media type and bytes.

**Outputs**: The prepared attachments: an image for a vision model or the text that describes it, and the text of a file.

**Effects**: One model call; no write beyond the text it returns.

**Usage notes**: Selected today: vision_description. The floor is a proposed arm with no model call.

**Application question**: What images have you attached, and how much cost or waiting will you accept to have them described?

**Problem ids**:
- [QP2](../../body/SPECS.md#qp2) (Help That Does Not Know The Person)

**Ideal ids**:
- [QI2](../../body/SPECS.md#qi2) (Personally Grounded Help)

**Metric ids**:
- [metric-describe-an-attachment](#metric-describe-an-attachment)

**Implementations**:
- [vision_description](#describe-an-attachmentvision_description) (One vision-model call per image (today))
- [skip_images](#describe-an-attachmentskip_images) (No description, the image is named only (proposed))

**Interface name**: AttachmentPreparing

**Selected**: [vision_description](#describe-an-attachmentvision_description) (One vision-model call per image (today))

**Authoritative metric id**: [metric-describe-an-attachment](#metric-describe-an-attachment)

**Delegates to**:
- [model-tier-chooser](../../world/model_plumbing/SPECS.md#model-tier-chooser) (Model Tier Chooser)
- [take-in-the-world](#take-in-the-world) (Take In The World)

**Specializes**: @hub/request-intake

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations**: text`.

> Not filled in (add a line such as `**Tags**: text` to fill one): Tags, Change driver, Adopts.

## Implementations

### take-in-the-world:ways_in

<!-- esoi-base: solution_id=14a28160 name=a223a9f5 description=c744bb4e advantages=f923be63 disadvantages=a84e1417 artifacts=d17a59fb uses_solution_ids=f65df985 -->

**Solution id**: [take-in-the-world](#take-in-the-world) (Take In The World)

**Name**: Channels, terminal and package as ways in

**Description**: Each way in is its own measured solution, and every one hands its request to the same router. The package's front door is taught by its documents (explain-qar), shown by its examples (learn-by-example) and set up through one layered configuration (configure-a-lane).

**Advantages**: A new channel is one more solution beneath this one, measured on its own.

**Disadvantages**: No metric judges the ways in together; only each one's own.

**Artifacts**:
- [quest_ai_runner/consciousness/ways_in.py](../ways_in.py)

**Uses solution ids**:
- [planner](../../intelligence/mind/SPECS.md#planner) (Planner)
- [intake-sources](../../body/SPECS.md#intake-sources) (Intake Sources)
- [quest-context](../../body/SPECS.md#quest-context) (Quest Context)
- [system-integrity](../../self/SPECS.md#system-integrity) (Integrity)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent.

### receive-input-mid-run:in_memory

<!-- esoi-base: solution_id=ad082a92 name=08179696 description=4e02d065 advantages=c40f66fb disadvantages=c3843603 artifacts=3fea7ffa -->

**Solution id**: [receive-input-mid-run](#receive-input-mid-run) (Receive Input Mid Run)

**Name**: In-memory thread-safe inbox

**Description**: Holds a dictionary of per-conversation lists behind a lock inside the library's inbox module, satisfying the port with push, drain and peek. The orchestrator drains it between planner steps. Measured by plugging it into the live orchestrator and running synthetic cases where messages are pushed before or during a run, plus direct port-contract operations, with no model calls.

**Advantages**: Simple, fast, thread-safe, and app-agnostic, so the same inbox serves chat, a frontend or anything else; the measurement checks delivery through the real planning loop and catches loss or cross-conversation leaks. Selected because: fixed in code

**Disadvantages**: State is lost on restart and is not shared across processes or hosts, so a multi-process deployment needs a different implementation; the cases do not cover the deep retry boundary where a subprocess cannot be re-prompted.

**Artifacts**:
- [quest_ai_runner/intelligence/mind/delegation/inbox.py](../../intelligence/mind/delegation/inbox.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### describe-an-attachment:vision_description

<!-- esoi-base: solution_id=1701af71 name=836937cf description=bb448613 advantages=f06b30ba disadvantages=b793e7d9 artifacts=3ca4bfcd uses_solution_ids=9f13165c -->

**Solution id**: [describe-an-attachment](#describe-an-attachment) (Describe An Attachment)

**Name**: One vision-model call per image (today)

**Description**: Each attached image is sent to the configured vision model with a describe prompt and the text is added to the grounding.

**Advantages**: Built; the only arm that makes the model call.

**Disadvantages**: Not measured; its cost, time and value are unknown until the metric is built.

**Artifacts**:
- [quest_ai_runner/intelligence/mind/context_intake/attachments.py](../../intelligence/mind/context_intake/attachments.py)

**Uses solution ids**:
- [vendor-model-caller](../../world/model_plumbing/SPECS.md#vendor-model-caller) (Vendor Model Caller)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent.

### describe-an-attachment:skip_images

<!-- esoi-base: solution_id=1701af71 name=7da2e802 description=07a30fe0 advantages=6b8fe033 disadvantages=39aa5218 -->

**Solution id**: [describe-an-attachment](#describe-an-attachment) (Describe An Attachment)

**Name**: No description, the image is named only (proposed)

**Description**: Proposed. The image is listed by name and type with no description, so no vision call is made.

**Advantages**: No cost; no image data leaves the process.

**Disadvantages**: The reply cannot use what is in the image; not built.

> Not filled in (add a line such as `**Artifacts**: text` to fill one): Artifacts, Sub intent, Uses solution ids.

## Metrics

### metric-route-a-message

<!-- esoi-base: record=db31edd7 cascading_conditionals=e6508a87 cascading_conditionals_when=ee6a3ffd solution_ids=244b8435 measuring_solution_ids=2fda3bfd parameters=73ea9c83 command=d91a8075 parent_metric_ids=3dd2632d -->

**Record**: The pass rate, passed cases out of cases run, of each implementation on the same cases, with the recorded cost as the tie-break; each run is one row of the results file pinned to the commit and the cases hash, and the leaderboard compares rows only when the hash matches. Cannot see: The pre-route is not decided here (pre_route_then_planner is the operate-a-quest stack measured on routing only and ties the planner at no lower cost).

**Cascading conditionals**:
- idea [kind=idea | scale=default | tier=1]
  - **When**: a new alternative is described: rate its description on the five questions of the scale before it is built
- offline [sample=full | real=no | gate=competitive | tier=2]
  - **When**: the keyword_rules no-model floor arm of classification runs the whole case set with no model call, validating the cases and scorer before any model is paid for
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When**: a single real case runs end to end and is hand-read
- three [sample=sample:3 | real=yes | gate=all-pass | tier=4]
  - **When**: the cases and scorer are validated offline and a call budget is set
- ten [sample=sample:10 | real=yes | gate=all-pass | max-age-days=30 | tier=5]
- thirty [sample=sample:30 | real=yes | max-age-days=30 | tier=6]

**Solution ids**:
- [planner](../../intelligence/mind/SPECS.md#planner) (Planner)

**Measuring solution ids**:
- [measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)
- [when-metrics-are-run](../../self/measuring_methods/SPECS.md#when-metrics-are-run)
- [labelled-answer-check](../../self/measuring_methods/SPECS.md#labelled-answer-check)

**Parameters**: {"measurement-harness": "The classification cases, a share held out, the same cases for each implementation. A case passes when the route (answer, tool, deep, confirm, clarify), the tool, the arguments it fills in, and every tool of a multi-step request are right, with no confirming argument on a first destructive ask and no tool call where no change was asked. The recorded cost is the tie-break. Better means: maximise correct route, tool and argument choice over labelled cases; minimise deep runs launched for plain questions, destructive requests sent without confirmation, and tool calls made where no change was asked; minimise model spend per routed message. Measured planner failures: a paraphrased current-state update sent to deep or answered, and a mass destructive request sent to deep without a confirm.", "when-metrics-are-run": "Stages run in order of rising spend: an idea stage, a full offline stage (competitive gate), then real samples of 1, 3, 10 and 30 cases, the last two needing results no older than 30 days. The text states no spend cap or approver for the real stages.", "labelled-answer-check": "The cases are labelled with the right route, tool, arguments and, for a multi-step request, every tool; implementations are scored against those labels."}

**Command**: esoi run classification --impl qar_planner

**Parent metric ids**:
- [metric-core-ml-tasks](../../intelligence/mind/SPECS.md#metric-core-ml-tasks)
- [metric-take-in-the-world](../../SPECS.md#metric-take-in-the-world)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Name**: text` to fill one): Name, Purpose, Limitations, Expiration, Ideal ids.

### metric-feed-context-sources

<!-- esoi-base: record=b35f252b cascading_conditionals=4a64665a cascading_conditionals_when=8c5fcb07 solution_ids=a830ae59 measuring_solution_ids=fdabbdf9 parameters=abc61295 command=30b8092a parent_metric_ids=c7b389da -->

**Record**: The pass rate, passed cases out of cases run, of the live implementation on the rule's cases, recorded as a row of the results file pinned to the commit and the cases hash; a rule holds or does not, so the implementations are never ranked and a deliberately broken baseline must fail the same cases. Cannot see: Covers the quest channels only; Drive, inbound mail, Notion and chat sources need real accounts. The cases state rules the code already follows, so passing is a regression pin, not evidence a rule is right.

**Cascading conditionals**:
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When**: the update_engine offline arm of feed_context_sources runs the whole case set with no model call

**Solution ids**:
- [feed-context-sources](../../body/internal_context/SPECS.md#feed-context-sources) (Feed Context Sources)

**Measuring solution ids**:
- [measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)
- [built-world](../../self/measuring_methods/SPECS.md#built-world)

**Parameters**: {"measurement-harness": "Offline cases, run in full, then one sampled real run: synthetic quests across the quest channels (notes, goal updates, decisions). A case passes when the exact set of items offered and of open asks is right: own words offered, assistant echoes and unattributed notes left out, answered and already-seen items not repeated, age and count bounds. All must pass. A rule holds or does not, so the implementations are never ranked, and a deliberately broken baseline must fail the same cases. Better means: raise the share of new human-authored items offered exactly once; lower the count of repeated, already-answered, self-echoed or unattributed items offered.", "built-world": "Each case builds a synthetic quest with notes, goal updates and decisions across the quest channels, then runs the update offering and checks what was offered. Required: new human-authored items offered exactly once, and the open asks. Must not be offered: assistant echoes, unattributed notes, items already answered or already seen."}

**Command**: esoi run feed_context_sources --impl quest_channels

**Parent metric ids**:
- [metric-take-in-the-world](../../SPECS.md#metric-take-in-the-world)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Name**: text` to fill one): Name, Purpose, Limitations, Expiration, Ideal ids.

### metric-receive-input-mid-run

<!-- esoi-base: record=04ba96ed cascading_conditionals=4a64665a cascading_conditionals_when=203b97d8 solution_ids=ad082a92 measuring_solution_ids=3fbb6d3b parameters=94493fa2 command=d908bf90 parent_metric_ids=c7b389da -->

**Record**: The pass rate, passed cases out of cases run, of the live implementation on the rule's cases, recorded as a row of the results file pinned to the commit and the cases hash; a rule holds or does not, so the implementations are never ranked and a deliberately broken baseline must fail the same cases. The measured part is recorded per arm (the one-shot subprocess runner and the stream_json runner on the same cases) as one row each: pass rate on the floor cases, send-to-seen latency p50 and p90 in seconds (from the push to the model receiving the message: the planner prompt, or the worker's replay of it), acted-on share (steer cases whose required change happened, checked by a deterministic file or command check, no judge), stop-to-quiet time p90 (stop request to the last tool event), lost-work incidents (must be zero) and cost per run in dollars. The one-shot arm scores its latency as the end of the run by construction. Cannot see: A distributed inbox (for example Redis) is a consumer's and is not compared, and the loop cases cover the planner's drain points only. The live deep-worker session is pinned offline against a scripted stand-in, which cannot show latency, acted-on share, stop-to-quiet time or cost; the task and chat surfaces still claim through a 15 s throttle outside a live session.

**Cascading conditionals**:
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When**: the in_memory offline arm of receive_input_mid_run runs the whole case set with no model call

**Solution ids**:
- [receive-input-mid-run](#receive-input-mid-run) (Receive Input Mid Run)

**Measuring solution ids**:
- [measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)
- [scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)
- [resource-metering](../../self/measuring_methods/SPECS.md#resource-metering)

**Parameters**: {"measurement-harness": "Synthetic cases, run offline in full: a message pushed before or during a run reaches the next planner decision once, only for its own conversation, and is never silently lost (through a real Orchestrator), plus the inbox port contract. A rule holds or does not, so the implementations are never ranked, and a deliberately broken baseline must fail the same cases. On top, real runs measure two arms on the same cases, the one-shot subprocess runner and the stream_json runner, as one row each: pass rate on the floor cases, acted-on share (steer cases whose required change happened, checked by a deterministic file or command check, no judge) and lost-work incidents (must be zero).", "scripted-check": "For a deep worker with a live session, offline against a scripted stand-in for Claude Code: each message is written once and only to its own run (two concurrent runs never cross), a message landing as the run finishes is delivered once or left unclaimed, a message written but not confirmed seen is handed back as unseen, an ignored interrupt ends in terminate then kill, and work finished before a stop or pause is present when the session resumes. Breaking one would lose or misroute a person's message to a running worker.", "resource-metering": "Recorded per arm on real runs: send-to-seen latency p50 and p90 in seconds (from the push to the model receiving the message: the planner prompt, or the worker's replay of it), stop-to-quiet time p90 (stop request to the last tool event), and cost per run in dollars. Better means: cut the time from send to seen. The one-shot arm scores its latency as the end of the run by construction."}

**Command**: esoi run receive_input_mid_run --impl in_memory

**Parent metric ids**:
- [metric-take-in-the-world](../../SPECS.md#metric-take-in-the-world)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Name**: text` to fill one): Name, Purpose, Limitations, Expiration, Ideal ids.

### metric-expose-the-public-api

<!-- esoi-base: record=89798c1e cascading_conditionals=2b4e5f28 cascading_conditionals_when=4f5835c3 solution_ids=14a28160 measuring_solution_ids=ef3edf3e parameters=531cddf0 command=836e28a8 parent_metric_ids=c7b389da -->

**Record**: The pass rate, passed cases out of cases run, of the live implementation on the rule's cases, recorded as a row of the results file pinned to the commit and the cases hash; a rule holds or does not, so the implementations are never ranked and a deliberately broken baseline must fail the same cases. Cannot see: The name list is hand-written from the docs, so a new public name is covered only once someone adds a case.

**Cascading conditionals**:
- idea [kind=idea | scale=default | tier=1]
  - **When**: a new alternative is described: rate its description on the five questions of the scale before it is built
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When**: the live_surface offline arm of expose_the_public_api runs the whole case set with no model call
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When**: a single real case runs end to end and is hand-read: esoi run expose_the_public_api --impl live_surface --only API-001 --max-calls 0

**Solution ids**:
- [take-in-the-world](#take-in-the-world) (Take In The World)

**Measuring solution ids**:
- [measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)
- [scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)

**Parameters**: {"measurement-harness": "Offline cases on fixture inputs, run in full with zero model calls, then one sampled real run: public names, version, registrations, front-door outcomes, async bridge, signature probes, reply-boundary strippers, bootstrap report builders, imports with sockets refusing, vendored edit cases. A case passes when the public surface behaves as documented; all must pass. A rule holds or does not, so the implementations are never ranked, and a deliberately broken baseline must fail the same cases.", "scripted-check": "The promises are the public names and behaviours written in the documentation, checked as offline cases. Breaking one would break the code of whoever imports the library."}

**Command**: esoi run expose_the_public_api --impl live_surface

**Parent metric ids**:
- [metric-take-in-the-world](../../SPECS.md#metric-take-in-the-world)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Name**: text` to fill one): Name, Purpose, Limitations, Expiration, Ideal ids.

### metric-learn-by-example

<!-- esoi-base: record=82fcdfe1 cascading_conditionals=2b4e5f28 cascading_conditionals_when=0b3a8423 solution_ids=14a28160 measuring_solution_ids=ef3edf3e parameters=274482e7 command=62751dc1 parent_metric_ids=65c7d678 -->

**Record**: The pass rate, passed cases out of cases run, of the live implementation on the rule's cases, recorded as a row of the results file pinned to the commit and the cases hash; a rule holds or does not, so the implementations are never ranked and a deliberately broken baseline must fail the same cases. Cannot see: e2e_demo.py and textual_demo.py need a live Quest backend and a terminal, so only their import, refusal-to-start and stub behaviour are scored, not a full run.

**Cascading conditionals**:
- idea [kind=idea | scale=default | tier=1]
  - **When**: a new alternative is described: rate its description on the five questions of the scale before it is built
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When**: the live_examples offline arm of learn_by_example runs the whole case set with no model call
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When**: a single real case runs end to end and is hand-read: esoi run learn_by_example --impl live_examples --only EXM-001 --max-calls 0

**Solution ids**:
- [take-in-the-world](#take-in-the-world) (Take In The World)

**Measuring solution ids**:
- [measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)
- [scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)

**Parameters**: {"measurement-harness": "Offline cases over the example scripts and qar.toml, run in full with zero model calls, then one sampled real run: compile, import, run to its help or not-configured exit in a scrubbed environment, the stub provider, README coverage, secret and machine-path scan. A case passes when the example behaves as stated on an empty environment; all must pass. A rule holds or does not, so the implementations are never ranked, and a deliberately broken baseline must fail the same cases.", "scripted-check": "The promises are that each example compiles, imports and exits cleanly to help or a not-configured message in a scrubbed environment, that the README covers it, and that no secret or machine path is shipped. Breaking one would fail a newcomer on their first try or leak a secret."}

**Command**: esoi run learn_by_example --impl live_examples

**Parent metric ids**:
- [metric-expose-the-public-api](#metric-expose-the-public-api)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Name**: text` to fill one): Name, Purpose, Limitations, Expiration, Ideal ids.

### metric-configure-a-lane

<!-- esoi-base: record=e79cd2f6 cascading_conditionals=2b4e5f28 cascading_conditionals_when=1d155587 solution_ids=a3990cad measuring_solution_ids=ef3edf3e parameters=5b60b3ce command=987f2004 parent_metric_ids=7c5fcde7 -->

**Record**: The pass rate, passed cases out of cases run, of the live implementation on the rule's cases, recorded as a row of the results file pinned to the commit and the cases hash; a rule holds or does not, so the implementations are never ranked and a deliberately broken baseline must fail the same cases. Cannot see: Covers the scalar fields a lane commonly sets, not every one of the roughly 100 RunnerConfig fields.

**Cascading conditionals**:
- idea [kind=idea | scale=default | tier=1]
  - **When**: a new alternative is described: rate its description on the five questions of the scale before it is built
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When**: the qar_config offline arm of configure_a_lane runs the whole case set with no model call
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When**: a single real case runs end to end and is hand-read: esoi run configure_a_lane --impl qar_config --only CFG-001 --max-calls 0

**Solution ids**:
- [quest-requests](../SPECS.md#quest-requests) (Quest Requests)

**Measuring solution ids**:
- [measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)
- [scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)

**Parameters**: {"measurement-harness": "Offline cases with zero model calls: file fields and the personas table, loud rejection of unknown, adapter-only and malformed keys, environment beats file, process beats environment files beats the environment table, an earlier environment file wins, an alias outranks a shared file, blank placeholders do not block defaults, and tuning values (a bad value falls back to the default, zero turns deep review off). A case passes when the configuration comes out as specified. Better means: maximise correct precedence across file, environment and process sources; maximise the share of typos, unsupported keys and malformed values that are rejected or defaulted as specified; keep model calls at zero. A rule holds or does not: the implementations are never ranked, and a deliberately broken baseline must fail the same cases.", "scripted-check": "The promises are the precedence and validation rules for lane configuration. A broken promise would let a typo, an unsupported key or the wrong source silently change how a lane runs."}

**Command**: esoi run configure_a_lane --impl qar_config

**Parent metric ids**:
- [QME7](../../../esoi/SPECS.md#qme7)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Name**: text` to fill one): Name, Purpose, Limitations, Expiration, Ideal ids.

### metric-operate-from-a-terminal

<!-- esoi-base: record=4a50dbbe cascading_conditionals=2b4e5f28 cascading_conditionals_when=fbf085a0 solution_ids=14a28160 measuring_solution_ids=ef3edf3e parameters=3ec63bc3 command=922406c4 parent_metric_ids=c7b389da -->

**Record**: The pass rate, passed cases out of cases run, of the live implementation on the rule's cases, recorded as a row of the results file pinned to the commit and the cases hash; a rule holds or does not, so the implementations are never ranked and a deliberately broken baseline must fail the same cases. Cannot see: The interactive surfaces (chat TUI, poll loop, channel, serve-files) need a terminal or a server and are pinned only by their own tests.

**Cascading conditionals**:
- idea [kind=idea | scale=default | tier=1]
  - **When**: a new alternative is described: rate its description on the five questions of the scale before it is built
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When**: the qar_main offline arm of operate_from_a_terminal runs the whole case set with no model call
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When**: a single real case runs end to end and is hand-read: esoi run operate_from_a_terminal --impl real_console_script --only CLI-001 --max-calls 0

**Solution ids**:
- [take-in-the-world](#take-in-the-world) (Take In The World)

**Measuring solution ids**:
- [measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)
- [scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)

**Parameters**: {"measurement-harness": "Offline cases through the real command-line entry points and the tools entry point, with zero model calls: help for every subcommand, unknown command and flag, missing and malformed arguments, write methods refused without the write flag, no-credentials messages, the context store commands on a scratch folder, and the tool catalog list, show and call with a custom tool. Better means: maximise the share of subcommands that parse and print what a person needs to act; maximise bad invocations refused with the usage exit code before any action; keep model calls at zero. A rule holds or does not: the implementations are never ranked, and a deliberately broken baseline must fail the same cases.", "scripted-check": "The promises are what each command accepts, refuses and prints. A broken promise would let a bad invocation act before it is refused, or leave a person without the output they need to act."}

**Command**: esoi run operate_from_a_terminal --impl cli_commands

**Parent metric ids**:
- [metric-take-in-the-world](../../SPECS.md#metric-take-in-the-world)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Name**: text` to fill one): Name, Purpose, Limitations, Expiration, Ideal ids.

### metric-explain-qar

<!-- esoi-base: record=3188f911 cascading_conditionals=4a64665a cascading_conditionals_when=5e32d613 solution_ids=14a28160 measuring_solution_ids=ef3edf3e parameters=98dc1836 command=2a6535bb parent_metric_ids=65c7d678 -->

**Record**: The pass rate, passed cases out of cases run, of the live implementation on the rule's cases, recorded as a row of the results file pinned to the commit and the cases hash; a rule holds or does not, so the implementations are never ranked and a deliberately broken baseline must fail the same cases.

**Cascading conditionals**:
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When**: the shipped_docs offline arm of explain_qar runs the whole case set with no model call

**Solution ids**:
- [take-in-the-world](#take-in-the-world) (Take In The World)

**Measuring solution ids**:
- [measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)
- [scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)

**Parameters**: {"measurement-harness": "Offline cases generated from the repository, with zero model calls: relative links and disallowed dashes per document, index coverage, the documents named by each component row, a described row per environment variable, each command-line subcommand and public name documented, and a coverage case that fails when a document or variable has no case. Better means: minimise broken links and orphan documents; maximise coverage of every environment variable, subcommand and public name; eliminate disallowed punctuation from documents. Known today: some documents still contain disallowed dashes, against the house voice rule; the failing cases name each one. A rule holds or does not: the implementations are never ranked, and a deliberately broken baseline must fail the same cases.", "scripted-check": "The promises are the documentation rules: links resolve, every document is indexed, every variable, subcommand and public name is described, and the house voice rule on punctuation holds. A broken promise would send a reader to a dead link or leave a setting undocumented."}

**Command**: esoi run explain_qar --impl shipped_docs

**Parent metric ids**:
- [metric-expose-the-public-api](#metric-expose-the-public-api)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Name**: text` to fill one): Name, Purpose, Limitations, Expiration, Ideal ids.

### metric-describe-an-attachment

<!-- esoi-base: record=9c6445ab solution_ids=1701af71 measuring_solution_ids=890fde66 parameters=1d572e45 ideal_ids=4b361c2b command=c5a244ed parent_metric_ids=c7b389da -->

**Record**: Per implementation on the same cases, with cost per use and time per use; one row per run pinned to the commit and the cases hash. NOT BUILT: unmeasured until its arm exists. Cannot see: Not built: no image cases, arm or command exist yet, and a live arm needs a vision model call, so it runs only by decision. Pass rate depends on the answering model as much as on the description.

**Solution ids**:
- [describe-an-attachment](#describe-an-attachment) (Describe An Attachment)

**Measuring solution ids**:
- [measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)
- [when-metrics-are-run](../../self/measuring_methods/SPECS.md#when-metrics-are-run)
- [resource-metering](../../self/measuring_methods/SPECS.md#resource-metering)

**Parameters**: {"measurement-harness": "Offline cases of image-bearing requests answered with and without the description. A case passes when the answer passes. Better means: maximise the pass-rate gain the description gives on those cases (value); an image whose description changes no verdict is cost without value and counts against it.", "when-metrics-are-run": "A live arm needs a vision model call, so it runs only by decision. No spend cap is stated.", "resource-metering": "A description must cost less per image than the answer it informs (declared at about $0.044 per case in the balance table, the audited average production request) and must not hold the turn longer than the person would wait (10 seconds per case, a declared assumption pending a decision, not a measured figure). Cost per use and time per use are recorded with each run."}

**Ideal ids**:
- [QI2](../../body/SPECS.md#qi2) (Personally Grounded Help)

**Command**: esoi run describe_an_attachment --impl vision_description

**Parent metric ids**:
- [metric-take-in-the-world](../../SPECS.md#metric-take-in-the-world)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Name**: text` to fill one): Name, Purpose, Limitations, Cascading conditionals, Expiration.

### metric-assist-a-terminal-session

<!-- esoi-base: record=d781cf84 cascading_conditionals=9ee05a53 cascading_conditionals_when=69c03413 solution_ids=980100a5 measuring_solution_ids=9b2692c4 parameters=b07733b0 command=16d600a6 parent_metric_ids=c7b389da -->

**Record**: Per implementation on the same cases, with cost per use and time per use; one row per run pinned to the commit and the cases hash. NOT BUILT: unmeasured until its arm exists. Cannot see: Not built: no case set or arm exists yet. Labelled commands are few; the acknowledgement's usefulness to a person is a judgement the cases cannot make, so removing the call is an open option.

**Cascading conditionals**:
- idea [kind=idea | scale=default | tier=1]
  - **When**: a new alternative is described: rate its description on the five questions of the scale before it is built
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When**: the rules_only no-model floor arm of assist_a_terminal_session runs the whole case set with no model call
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When**: a single real case runs end to end and is hand-read: esoi run assist_a_terminal_session --impl fast_model_helpers_live --only AST-ACK-01 --max-calls 3
- live [real=yes | max-age-days=90 | tier=4]
  - **When**: a person approved the spend under the metric run policy

**Solution ids**:
- [terminal-session](../SPECS.md#terminal-session) (Terminal Experience)

**Measuring solution ids**:
- [measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)
- [labelled-answer-check](../../self/measuring_methods/SPECS.md#labelled-answer-check)
- [resource-metering](../../self/measuring_methods/SPECS.md#resource-metering)
- [when-metrics-are-run](../../self/measuring_methods/SPECS.md#when-metrics-are-run)

**Parameters**: {"measurement-harness": "Offline cases of labelled terminal commands and asks, run by an arm with the live fast-model helpers and one without. A case passes when the command is classified and judged as labelled. Better means: maximise the share classified and judged as labelled (value); a helper call whose verdict a rule could give is cost without value, and an acknowledgement that adds latency without information counts against it.", "labelled-answer-check": "The labelled cases are terminal commands and asks, each with the verdict (class and judgment) a person would expect. The other answers the labellers accept are not stated. Whether the implementation learns from the labelled cases is not stated.", "resource-metering": "A person at a prompt does not notice 2 seconds per command, and a command is worth at most a tenth of a cent ($0.001 per case); an arm that spends the whole of either gets zero for it, so a model call has to buy its price in accuracy. Cost per use and time per use are recorded.", "when-metrics-are-run": "The stages with real model calls (a single case, then live) are the only ones that spend. No spend cap is stated."}

**Command**: esoi run assist_a_terminal_session --impl fast_model_helpers_live; esoi run assist_a_terminal_session --impl fast_model_helpers

**Parent metric ids**:
- [metric-take-in-the-world](../../SPECS.md#metric-take-in-the-world)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Name**: text` to fill one): Name, Purpose, Limitations, Expiration, Ideal ids.
