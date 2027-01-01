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

## Definitions

- **Hub** ([defined in Quest AI Runner](../../../esoi/README.md)): The AI Hub of Hubs, the shared library that does the thinking any product could use: choosing what to read, planning, calling AI models, checking the work and learning from corrections.
- **Quest** ([defined in Quest AI Runner](../../../esoi/README.md)): The app where a person keeps what they are working toward, with its goals, habits, notes and tasks.
- **A quest** ([defined in Quest AI Runner](../../../esoi/README.md)): One thing a person is working toward in Quest, with everything recorded about it.
- **Representative** ([defined in Quest AI Runner](../../../esoi/README.md)): The AI character that answers for a person or a team in Quest.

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

**Out of scope:** Turning a request into an answer or a run (the Mind does that), classifying it as a message route (the Planner does that) and reading its attachments (describe-an-attachment does that).

- **Problems:**
  - **[Different Answers On Different Surfaces](../../SPECS.md#qp4):** The same request can get a different answer depending on the Quest surface it came from.
- **Ideals:**
  - **[Same Assistant Everywhere](../../SPECS.md#qi4):** A person gets the same assistant, with the same answer to the same request, on every Quest surface.
- **Uses:** [Plan a request into pieces](../../intelligence/mind/SPECS.md#plan-a-request-into-pieces), [Declare and read request sources](../../body/SPECS.md#declare-and-read-request-sources), [Give each request the person's own Quest context](../../body/SPECS.md#quest-context), [Verify system integrity](../../self/SPECS.md#verify-system-integrity), `@esoi/evolve-python-code`
- **Used by:** [Take in Quest requests](../SPECS.md#quest-requests)
- **Entry call:** `quest_ai_runner.run("take-in-the-world", 'Save a note that the launch moves to Friday.')`
- **Selected implementation:** **[Channels, Terminal and Package as Ways In](SPECS.md#take-in-the-worldways_in):** Each way in is its own measured solution, and every one hands its request to the same router. The package's front door is taught by its documents (explain-qar), shown by its examples (learn-by-example) and set up through one layered configuration (configure-a-lane).
- **Metric:** **[Measure implementations on real cases](../../SPECS.md#metric-for-take-in-requests-from-anywhere):** The share of the solutions beneath take-in-the-world whose latest whole-stage row passes their own metric's gate. Cannot see: Says nothing about a request that falls between two channels; that is answer-end-to-end's metric.
  - **Formula:** [(measurement-harness, 1)]
  - **Measured by:**
    - **[measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)**
- **Metric:** **[Measure implementations on real cases](SPECS.md#metric-for-take-in-requests-from-anywhere-expose-the-public-api):** The pass rate, passed cases out of cases run, of the live implementation on the rule's cases, recorded as a row of the results file pinned to the commit and the cases hash; a rule holds or does not, so the implementations are never ranked and a deliberately broken baseline must fail the same cases. Cannot see: The name list is hand-written from the docs, so a new public name is covered only once someone adds a case.
  - **Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]
  - **Measured by:**
    - **[measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)**
- **Metric:** **[Measure implementations on real cases](SPECS.md#metric-for-take-in-requests-from-anywhere-learn-by-example):** The pass rate, passed cases out of cases run, of the live implementation on the rule's cases, recorded as a row of the results file pinned to the commit and the cases hash; a rule holds or does not, so the implementations are never ranked and a deliberately broken baseline must fail the same cases. Cannot see: e2e_demo.py and textual_demo.py need a live Quest backend and a terminal, so only their import, refusal-to-start and stub behaviour are scored, not a full run.
  - **Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]
  - **Measured by:**
    - **[measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)**
- **Metric:** **[Measure implementations on real cases](SPECS.md#metric-for-take-in-requests-from-anywhere-operate-from-a-terminal):** The pass rate, passed cases out of cases run, of the live implementation on the rule's cases, recorded as a row of the results file pinned to the commit and the cases hash; a rule holds or does not, so the implementations are never ranked and a deliberately broken baseline must fail the same cases. Cannot see: The interactive surfaces (chat TUI, poll loop, channel, serve-files) need a terminal or a server and are pinned only by their own tests.
  - **Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]
  - **Measured by:**
    - **[measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)**
- **Metric:** **[Measure implementations on real cases](SPECS.md#metric-for-take-in-requests-from-anywhere-explain-qar):** The pass rate, passed cases out of cases run, of the live implementation on the rule's cases, recorded as a row of the results file pinned to the commit and the cases hash; a rule holds or does not, so the implementations are never ranked and a deliberately broken baseline must fail the same cases.
  - **Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]
  - **Measured by:**
    - **[measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)**

#### Top implementations of Take in requests from anywhere

| Implementation | Result | In use |
|---|---|---|
| Channels, Terminal and Package as Ways In (`ways_in`) | not measured | selected |

*No implementation has a recorded result yet, so the choice is not backed by a measurement.*

**How it is scored:** **[Measure implementations on real cases](../../SPECS.md#metric-for-take-in-requests-from-anywhere)**. The share of the solutions beneath take-in-the-world whose latest whole-stage row passes their own metric's gate.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### [Receive input mid run](SPECS.md#receive-input-mid-run) ([`receive-input-mid-run`](SPECS.md#receive-input-mid-run))

**Purpose:** Lets a person change direction, pause or stop an assistant while it works, and be heard at its next decision.

**Approach:** Holds each message a person sends during a run and delivers it once to the next decision of that same run.

**Out of scope:** Ordering messages across different conversations, and choosing how a run responds to what it is told.

**Normally carried out by:** the inbox (automation)

- **Problems:**
  - **[Lost Or Unreported Tasks](SPECS.md#qp1):** Quest tasks attached to goals can be lost, run twice, or end without an outcome the person sees.
- **Ideals:**
  - **[Dependable Delivery](SPECS.md#ideal-dependable-delivery):** What is handed to the system arrives once, in order, and is accounted for.
- **Uses:** `@esoi/evolve-python-code`
- **Used by:** [Take in Quest requests](../SPECS.md#quest-requests)
- **Entry call:** `quest_ai_runner.run("receive-input-mid-run", 'conversation-1')`
- **Selected implementation:** **[In-Memory Thread-Safe Inbox](SPECS.md#receive-input-mid-runin_memory):** Holds a dictionary of per-conversation lists behind a lock inside the library's inbox module, satisfying the port with push, drain and peek. The orchestrator drains it between planner steps. Measured by plugging it into the live orchestrator and running synthetic cases where messages are pushed before or during a run, plus direct port-contract operations, with no model calls.
- **Metric:** **[Measure implementations on real cases](SPECS.md#metric-for-receive-input-mid-run):** The pass rate, passed cases out of cases run, of the live implementation on the rule's cases, recorded as a row of the results file pinned to the commit and the cases hash; a rule holds or does not, so the implementations are never ranked and a deliberately broken baseline must fail the same cases. The measured part is recorded per arm (the one-shot subprocess runner and the stream_json runner on the same cases) as one row each: pass rate on the floor cases, send-to-seen latency p50 and p90 in seconds (from the push to the model receiving the message: the planner prompt, or the worker's replay of it), acted-on share (steer cases whose required change happened, checked by a deterministic file or command check, no judge), stop-to-quiet time p90 (stop request to the last tool event), lost-work incidents (must be zero) and cost per run in dollars. The one-shot arm scores its latency as the end of the run by construction. Cannot see: A distributed inbox (for example Redis) is a consumer's and is not compared, and the loop cases cover the planner's drain points only. The live deep-worker session is pinned offline against a scripted stand-in, which cannot show latency, acted-on share, stop-to-quiet time or cost; the task and chat surfaces still claim through a 15 s throttle outside a live session.
  - **Formula:** [(measurement-harness, 0.3333), (scripted-check, 0.3333), (resource-metering, 0.3333)]
  - **Measured by:**
    - **[measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[scripted-check](../../self/measuring_methods/SPECS.md#scripted-check)**
    - **[resource-metering](../../self/measuring_methods/SPECS.md#resource-metering)**

#### Top implementations of Receive input mid run

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | In-Memory Thread-Safe Inbox (`in_memory`) | 100% (13 of 13 cases) | free | selected |

**How it is scored:** **[Measure implementations on real cases](SPECS.md#metric-for-receive-input-mid-run)**. The pass rate, passed cases out of cases run, of the live implementation on the rule's cases, recorded as a row of the results file pinned to the commit and the cases hash; a rule holds or does not, so the implementations are never ranked and a deliberately broken baseline must fail the same cases.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### [Describe an attachment](SPECS.md#describe-an-attachment) ([`describe-an-attachment`](SPECS.md#describe-an-attachment))

**Purpose:** Gives a person the text a vision model writes for an image a person attached at a cost and delay that its metric accepts.

**Approach:** A prompt declared as a prompt spec makes one model call to describe an attached image so a reply can be grounded in it.

**Out of scope:** Choosing the model tier (choose-a-model-for-each-tier does that), receiving the attachment (take-in-the-world does that) and the surrounding turn or run.

- **Problems:**
  - **[Help That Does Not Know The Person](../../body/SPECS.md#qp2):** A general assistant answers from general knowledge. It does not know the person's quests, notes, decisions, past conversations, team or preferences, so its help is plausible but not theirs, and it can state things about their account that are not true.
- **Ideals:**
  - **[Personally Grounded Help](../../body/SPECS.md#qi2):** Every answer and action rests on the person's own goals, material and preferences, and never on another person's.
- **Uses:** [Call a vendor's model](../../world/model_plumbing/SPECS.md#call-a-vendors-model), `@esoi/evolve-python-code`
- **Used by:** [Take in Quest requests](../SPECS.md#quest-requests)
- **Entry call:** No entry declared
- **Selected implementation:** None selected
- **Metric:** **[Measure implementations on real cases](SPECS.md#metric-for-describe-an-attachment):** Per implementation on the same cases, with cost per use and time per use; one row per run pinned to the commit and the cases hash. NOT BUILT: unmeasured until its arm exists. Cannot see: Not built: no image cases, arm or command exist yet, and a live arm needs a vision model call, so it runs only by decision. Pass rate depends on the answering model as much as on the description.
  - **Formula:** [(measurement-harness, 0.3333), (when-metrics-are-run, 0.3333), (resource-metering, 0.3333)]
  - **Measured by:**
    - **[measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[when-metrics-are-run](../../self/measuring_methods/SPECS.md#when-metrics-are-run)**
    - **[resource-metering](../../self/measuring_methods/SPECS.md#resource-metering)**

#### Top implementations of Describe an attachment

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | No Description, the Image Is Named Only (Proposed) (`skip_images`) | score not known (2 of 10 cases) | $0.0010 |  |
| 2 | One Vision-Model Call per Image (Today) (`vision_description`) | score not known (1 of 10 cases) | $0.0020 |  |

How sure: no verdict between vision_description and skip_images: of skip_images, the score isn't known: an earlier version worked it out on the averages of the run, [balance.describe_an_attachment] counts each case, and what is kept of its cases doesn't give that score. Next: `esoi run describe_an_attachment --impl skip_images --record`.

**How it is scored:** **[Measure implementations on real cases](SPECS.md#metric-for-describe-an-attachment)**. Per implementation on the same cases, with cost per use and time per use; one row per run pinned to the commit and the cases hash.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

## One level below

This intent is implemented by the sub-intents and solutions below it; each shows whether it goes deeper. A link to SPECS.md goes to a solution with no page of its own: its full specification, with its implementations, is there.

- **[Take in requests from anywhere](SPECS.md#take-in-the-world)**: Let a person or a program reach the runner from wherever they work and be understood the same way.
- **[Receive input mid run](SPECS.md#receive-input-mid-run)**: Lets a person change direction, pause or stop an assistant while it works, and be heard at its next decision.
- **[Describe an attachment](SPECS.md#describe-an-attachment)**: Gives a person the text a vision model writes for an image a person attached at a cost and delay that its metric accepts.

## Metrics

- **[Measure implementations on real cases](SPECS.md#metric-for-plan-a-request-into-pieces-route-a-message):** The pass rate, passed cases out of cases run, of each implementation on the same cases, with the recorded cost as the tie-break; each run is one row of the results file pinned to the commit and the cases hash, and the leaderboard compares rows only when the hash matches. Cannot see: The pre-route is not decided here (pre_route_then_planner is the operate-a-quest stack measured on routing only and ties the planner at no lower cost). (leader `single_prompt`, 52 of 54 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-feed-context-sources):** The pass rate, passed cases out of cases run, of the live implementation on the rule's cases, recorded as a row of the results file pinned to the commit and the cases hash; a rule holds or does not, so the implementations are never ranked and a deliberately broken baseline must fail the same cases. Cannot see: Covers the quest channels only; Drive, inbound mail, Notion and chat sources need real accounts. The cases state rules the code already follows, so passing is a regression pin, not evidence a rule is right. (leader `quest_channels`, 20 of 20 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-take-in-quest-requests-configure-a-lane):** The pass rate, passed cases out of cases run, of the live implementation on the rule's cases, recorded as a row of the results file pinned to the commit and the cases hash; a rule holds or does not, so the implementations are never ranked and a deliberately broken baseline must fail the same cases. Cannot see: Covers the scalar fields a lane commonly sets, not every one of the roughly 100 RunnerConfig fields. (leader `qar_config`, 36 of 36 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-run-an-ai-session-in-a-terminal-assist-a-terminal-session):** Per implementation on the same cases, with cost per use and time per use; one row per run pinned to the commit and the cases hash. NOT BUILT: unmeasured until its arm exists. Cannot see: Not built: no case set or arm exists yet. Labelled commands are few; the acknowledgement's usefulness to a person is a judgement the cases cannot make, so removing the call is an open option. (leader `fast_model_helpers`, 30 of 32 cases)

## Specification files

- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)
- Specifications: [intent.csv](intent.csv), [problems.csv](problems.csv), [ideals.csv](ideals.csv), [solutions.csv](solutions.csv), [implementations.csv](implementations.csv), [metrics.csv](metrics.csv)

*Generated from the CSV files beside this page by `esoi readmes`. Edit the CSV files, not this page.*
