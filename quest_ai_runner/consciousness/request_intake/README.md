# Quest Requests

**Vision statement:** Every request made in Quest is taken in once by the same AI.

Breadcrumb: [Top](../../../esoi/README.md) > [Quest Consciousness](../README.md) > Quest Requests

This sub-intent is an implementation of the solution `quest-requests` of its parent intent [`consciousness`](../README.md).

**Opportunities:** A runner is reached from many places and each has its own failure and cost, which the parent solution measures one by one and none together: a short chat message must not pay for a long run, an image has to be described before it can ground an answer, input that arrives while a run works must be heard at the next decision, a terminal session needs helper calls that cost a fraction of a cent, and a developer needs a package that installs and runs on an empty environment, learned from documents and examples that are kept true.

**Description:** Discovers due tasks per scan, deduplicates by signature across restarts, claims through the backend, hands each task to the executor with bounded concurrency, and pauses pickup when the host is overloaded. A task a killed lane left in_progress is re-queued on the next start only through the failed-task automated rerun gate (rerun_gate.py): at most two automated reruns, each with a note the rerun is told, then an ask to the task's creator, settled on each housekeeping pass.

**Advantages:** Event-driven, restart-safe, and degrades instead of crashing on transient errors.

**Disadvantages:** Large and stateful, with several guards that interact, so edge cases such as orphaned claims are hard to see.

**Artifacts:** [quest_ai_runner/consciousness/request_intake/poller.py](poller.py)

## How the solutions fit together

Quest Requests takes every request in once and gives each Quest surface the same understanding of it. Take In The World accepts a request from a chat channel, the terminal or the embedded package and says where it goes. Receive Input Mid Run holds what a person sends while work runs and hands it to the run's next decision exactly once. Describe An Attachment turns an attached image into text the AI can use.

## Code view

Each solution as a function call: inputs by position, parameters by name, outputs on the left.

```python
routed_turn = take_in_the_world(incoming_item)
drain_result, peek_result = receive_input_mid_run(push_input, drain_peek_input, no_tuning=no_tuning, storage_settings=storage_settings)
prepared_attachments = describe_an_attachment(attached_files, model_tier=model_tier, module_cap=module_cap)
```

## Problems and ideals

**Problems**

- **[Lost Or Unreported Tasks](SPECS.md#qp1):** Quest tasks attached to goals can be lost, run twice, or end without an outcome the person sees.

**Ideals**

- **[Dependable Delivery](SPECS.md#ideal-dependable-delivery):** What is handed to the system arrives once, in order, and is accounted for.

## Solutions

### [Take in requests from anywhere](SPECS.md#take-in-the-world) ([`take-in-the-world`](SPECS.md#take-in-the-world))

**Purpose:** Let a person or a program reach the runner from wherever they work and be understood the same way.

**Approach:** Accept each request through its own channel, describe what came with it, and route it to the handling it needs.

**Application question:** What do you want to ask or hand over, in a message, command or attachment?

**Out of scope:** Turning a request into an answer or a run (the Mind does that), classifying it as a message route (the Planner does that) and reading its attachments (describe-an-attachment does that).

**Inherited:** effects from @hub/take-in-requests-once

- **Problems:**
  - **[Different Answers On Different Surfaces](../../SPECS.md#qp4):** The same request can get a different answer depending on the Quest surface it came from.
- **Ideals:**
  - **[Same Assistant Everywhere](../../SPECS.md#qi4):** A person gets the same assistant, with the same answer to the same request, on every Quest surface.
- **Uses:** [Plan a request into pieces](../../intelligence/mind/SPECS.md#plan-a-request-into-pieces), [Declare and read request sources](../../body/SPECS.md#declare-and-read-request-sources), [Give each request the person's own Quest context](../../body/SPECS.md#quest-context), [Verify system integrity](../../self/SPECS.md#verify-system-integrity)
- **Used by:** [Take in Quest requests](../SPECS.md#quest-requests)
- **Entry call:** `quest_ai_runner.run("take-in-the-world", 'Save a note that the launch moves to Friday.')`
- **Selected implementation:** **[Channels, Terminal and Package as Ways In](SPECS.md#take-in-the-worldways_in):** Each way in is its own measured solution, and every one hands its request to the same router. The package's front door is taught by its documents (explain-qar), shown by its examples (learn-by-example) and set up through one layered configuration (configure-a-lane).
- **Metric:** **[Measure implementations on real cases](../../SPECS.md#metric-for-take-in-requests-from-anywhere):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 1)]
  - **Measured by:**
    - **[measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)**
- **Metric:** **[Measure implementations on real cases](SPECS.md#metric-for-take-in-requests-from-anywhere-expose-the-public-api):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]
  - **Measured by:**
    - **[measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)**
- **Metric:** **[Measure implementations on real cases](SPECS.md#metric-for-take-in-requests-from-anywhere-learn-by-example):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]
  - **Measured by:**
    - **[measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)**
- **Metric:** **[Measure implementations on real cases](SPECS.md#metric-for-take-in-requests-from-anywhere-operate-from-a-terminal):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]
  - **Measured by:**
    - **[measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)**
- **Metric:** **[Measure implementations on real cases](SPECS.md#metric-for-take-in-requests-from-anywhere-explain-qar):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]
  - **Measured by:**
    - **[measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)**

#### Top implementations of Take in requests from anywhere

| Implementation | Result | In use |
|---|---|---|
| Channels, Terminal and Package as Ways In (`ways_in`) | not measured | selected |

*No implementation has a recorded result yet, so the choice is not backed by a measurement.*

**How it is scored:** **[Measure implementations on real cases](../../SPECS.md#metric-for-take-in-requests-from-anywhere)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### [Receive input mid run](SPECS.md#receive-input-mid-run) ([`receive-input-mid-run`](SPECS.md#receive-input-mid-run))

**Purpose:** Lets a person change direction, pause or stop an assistant while it works, and be heard at its next decision.

**Approach:** Holds each message a person sends during a run and delivers it once to the next decision of that same run.

**Application question:** What do you want to change, pause or stop while your assistant is working?

**Out of scope:** Ordering messages across different conversations, and choosing how a run responds to what it is told.

- **Problems:**
  - **[Lost Or Unreported Tasks](SPECS.md#qp1):** Quest tasks attached to goals can be lost, run twice, or end without an outcome the person sees.
- **Ideals:**
  - **[Dependable Delivery](SPECS.md#ideal-dependable-delivery):** What is handed to the system arrives once, in order, and is accounted for.
- **Used by:** [Take in Quest requests](../SPECS.md#quest-requests)
- **Entry call:** `quest_ai_runner.run("receive-input-mid-run", 'conversation-1')`
- **Selected implementation:** **[In-Memory Thread-Safe Inbox](SPECS.md#receive-input-mid-runin_memory):** Holds a dictionary of per-conversation lists behind a lock inside the library's inbox module, satisfying the port with push, drain and peek. The orchestrator drains it between planner steps. Measured by plugging it into the live orchestrator and running synthetic cases where messages are pushed before or during a run, plus direct port-contract operations, with no model calls.
- **Metric:** **[Measure implementations on real cases](SPECS.md#metric-for-receive-input-mid-run):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.3333), (scripted-check, 0.3333), (resource-metering, 0.3333)]
  - **Measured by:**
    - **[measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)**
    - **[resource-metering](../../self/measuring_methods/SPECS.md#resource-metering)**

#### Top implementations of Receive input mid run

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | In-Memory Thread-Safe Inbox (`in_memory`) | 100% (13 of 13 cases) | free | selected |

**How it is scored:** **[Measure implementations on real cases](SPECS.md#metric-for-receive-input-mid-run)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### [Describe an attachment](SPECS.md#describe-an-attachment) ([`describe-an-attachment`](SPECS.md#describe-an-attachment))

**Purpose:** Gives a person the text a vision model writes for an image a person attached at a cost and delay that its metric accepts.

**Approach:** A prompt declared as a prompt spec makes one model call to describe an attached image so a reply can be grounded in it.

**Application question:** What images have you attached, and how much cost or waiting will you accept to have them described?

**Out of scope:** Choosing the model tier (choose-a-model-for-each-tier does that), receiving the attachment (take-in-the-world does that) and the surrounding turn or run.

- **Problems:**
  - **[Help That Does Not Know The Person](../../body/SPECS.md#qp2):** A general assistant answers from general knowledge. It does not know the person's quests, notes, decisions, past conversations, team or preferences, so its help is plausible but not theirs, and it can state things about their account that are not true.
- **Ideals:**
  - **[Personally Grounded Help](../../body/SPECS.md#qi2):** Every answer and action rests on the person's own goals, material and preferences, and never on another person's.
- **Uses:** [Call a vendor's model](../../world/model_plumbing/SPECS.md#call-a-vendors-model)
- **Used by:** [Take in Quest requests](../SPECS.md#quest-requests)
- **Entry call:** `quest_ai_runner.run("describe-an-attachment", ...)`
- **Selected implementation:** **[One Vision-Model Call per Image (Today)](SPECS.md#describe-an-attachmentvision_description):** Each attached image is sent to the configured vision model with a describe prompt and the text is added to the grounding.
- **Metric:** **[Measure implementations on real cases](SPECS.md#metric-for-describe-an-attachment):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.3333), (when-metrics-are-run, 0.3333), (resource-metering, 0.3333)]
  - **Measured by:**
    - **[measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[when-metrics-are-run](../../self/measuring_methods/SPECS.md#when-metrics-are-run)**
    - **[resource-metering](../../self/measuring_methods/SPECS.md#resource-metering)**

#### Top implementations of Describe an attachment

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | No Description, the Image Is Named Only (Proposed) (`skip_images`) | score 0.40 (2 of 10 cases) | $0.0010 |  |
| 2 | One Vision-Model Call per Image (Today) (`vision_description`) | score 0.33 (1 of 10 cases) | $0.0020 | selected |

The one in use is chosen at the deciding stage of the cascade (see the leaderboard), which can differ from the latest run ranked here.

**How it is scored:** **[Measure implementations on real cases](SPECS.md#metric-for-describe-an-attachment)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

## One level below

This intent is implemented by the sub-intents and solutions below it; each shows whether it goes deeper. A link to SPECS.md goes to a solution with no page of its own: its full specification, with its implementations, is there.

- **[Take in requests from anywhere](SPECS.md#take-in-the-world)**: Let a person or a program reach the runner from wherever they work and be understood the same way.
- **[Receive input mid run](SPECS.md#receive-input-mid-run)**: Lets a person change direction, pause or stop an assistant while it works, and be heard at its next decision.
- **[Describe an attachment](SPECS.md#describe-an-attachment)**: Gives a person the text a vision model writes for an image a person attached at a cost and delay that its metric accepts.

## Solutions from a library

- [Take in requests once](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/consciousness/README.md) (`take-in-the-world`): Takes in the requests people make from every source Body declares and attaches each to the person who made it, so the rest of the flow can ask for that person's Representative. Specializes the library `hub`.
- [Take in requests once](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/consciousness/README.md) (`receive-input-mid-run`): Takes in the requests people make from every source Body declares and attaches each to the person who made it, so the rest of the flow can ask for that person's Representative. Specializes the library `hub`.
- [Take in requests once](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/consciousness/README.md) (`describe-an-attachment`): Takes in the requests people make from every source Body declares and attaches each to the person who made it, so the rest of the flow can ask for that person's Representative. Specializes the library `hub`.

## Metrics

- **[Measure implementations on real cases](SPECS.md#metric-for-plan-a-request-into-pieces-route-a-message):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use. (leader `single_prompt`, 52 of 54 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-feed-context-sources):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use. (leader `quest_channels`, 20 of 20 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-take-in-quest-requests-configure-a-lane):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use. (leader `qar_config`, 36 of 36 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-run-an-ai-session-in-a-terminal-assist-a-terminal-session):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use. (leader `fast_model_helpers`, 30 of 32 cases)

## Specification files

- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)
- Specifications: [intent.csv](intent.csv), [problems.csv](problems.csv), [ideals.csv](ideals.csv), [solutions.csv](solutions.csv), [implementations.csv](implementations.csv), [metrics.csv](metrics.csv)

*Generated from the CSV files beside this page by `esoi readmes`. Edit the CSV files, not this page.*
