# Quest Requests

**Vision statement:** Every request made in Quest is taken in once by the same AI.

Breadcrumb: [Top](../../../esoi/README.md) > [Quest Consciousness](../README.md) > Quest Requests

This sub-intent is an implementation of the solution `quest-requests` of its parent intent [`consciousness`](../README.md). Opportunities: A runner is reached from many places and each has its own failure and cost, which the parent solution measures one by one and none together: a short chat message must not pay for a long run, an image has to be described before it can ground an answer, input that arrives while a run works must be heard at the next decision, a terminal session needs helper calls that cost a fraction of a cent, and a developer needs a package that installs and runs on an empty environment, learned from documents and examples that are kept true.

## How the solutions fit together

Quest Requests takes every request in once and gives each Quest surface the same understanding of it. Take In The World accepts a request from a chat channel, the terminal or the embedded package and says where it goes. Receive Input Mid Run holds what a person sends while work runs and hands it to the run's next decision exactly once. Describe An Attachment turns an attached image into text the AI can use.

## One level below

This intent is implemented by the sub-intents and solutions below it; each shows whether it goes deeper.

- Take In The World (solution with no page of its own, its implementations are in this intent's specifications): Let a person or a program reach the runner from wherever they work and be understood the same way.
- Receive Input Mid Run (solution with no page of its own, its implementations are in this intent's specifications): Lets a person change direction, pause or stop an assistant while it works, and be heard at its next decision.
- Describe An Attachment (solution with no page of its own, its implementations are in this intent's specifications): Gives a person the text a vision model writes for an image a person attached at a cost and delay that its metric accepts.

## Solutions at a glance

| Solution | Handle | Entry call | Selected implementation | Metric |
|---|---|---|---|---|
| Take In The World: Accept each request through its own channel, describe what came with it, and route it to the handling it needs. | `take-in-the-world` | `quest_ai_runner.run("take-in-the-world", 'Save a note that the launch moves to Friday.')` | Channels, terminal and package as ways in (`ways_in`) | none yet |
| Receive Input Mid Run: Holds each message a person sends during a run and delivers it once to the next decision of that same run. | `receive-input-mid-run` | `quest_ai_runner.run("receive-input-mid-run", 'conversation-1')` | In-memory thread-safe inbox (`in_memory`) | none yet |
| Describe An Attachment: A prompt declared as a prompt spec makes one model call to describe an attached image so a reply can be grounded in it. | `describe-an-attachment` | `quest_ai_runner.run("describe-an-attachment", ...)` | One vision-model call per image (today) (`vision_description`) | none yet |

### Top implementations of Take In The World

No implementation has a recorded result yet, so the choice is not backed by a measurement.

**How it is scored:** Real measurement. Measure every implementation as it is truly used.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### Top implementations of Receive Input Mid Run

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | In-memory thread-safe inbox (`in_memory`) | 100% (13 of 13 cases) | free | selected |

**How it is scored:** Real measurement. Measure every implementation as it is truly used.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### Top implementations of Describe An Attachment

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | No description, the image is named only (proposed) (`skip_images`) | score 0.40 (2 of 10 cases) | $0.0010 |  |
| 2 | One vision-model call per image (today) (`vision_description`) | score 0.33 (1 of 10 cases) | $0.0020 | selected |

The one in use is chosen at the deciding stage of the cascade (see the leaderboard), which can differ from the latest run ranked here.

**How it is scored:** Real measurement. Measure every implementation as it is truly used.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

## Solutions from a library

- [Request Intake](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/consciousness/README.md) (`take-in-the-world`): Takes in the requests people make from every source Body declares and attaches each to the person who made it, so the rest of the flow can ask for that person's Representative. Specializes the library `hub`.
- [Request Intake](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/consciousness/README.md) (`receive-input-mid-run`): Takes in the requests people make from every source Body declares and attaches each to the person who made it, so the rest of the flow can ask for that person's Representative. Specializes the library `hub`.
- [Request Intake](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/consciousness/README.md) (`describe-an-attachment`): Takes in the requests people make from every source Body declares and attaches each to the person who made it, so the rest of the flow can ask for that person's Representative. Specializes the library `hub`.

## Problems and ideals

**Problems**

- Lost Or Unreported Tasks (`QP1`): Quest tasks attached to goals can be lost, run twice, or end without an outcome the person sees.

**Ideals**

- Dependable Delivery (`ideal-dependable-delivery`): What is handed to the system arrives once, in order, and is accounted for.

## Metrics and their leaders

- Real measurement (`metric-route-a-message`): Measure every implementation as it is truly used.: leader `single_prompt`, 52 of 54 cases
- Real measurement (`metric-feed-context-sources`): Measure every implementation as it is truly used.: leader `quest_channels`, 20 of 20 cases
- Real measurement (`metric-receive-input-mid-run`): Measure every implementation as it is truly used.: leader `in_memory`, 13 of 13 cases
- Real measurement (`metric-expose-the-public-api`): Measure every implementation as it is truly used.: leader `live_surface`, 73 of 73 cases
- Real measurement (`metric-learn-by-example`): Measure every implementation as it is truly used.: leader `live_examples`, 37 of 37 cases
- Real measurement (`metric-configure-a-lane`): Measure every implementation as it is truly used.: leader `qar_config`, 36 of 36 cases
- Real measurement (`metric-operate-from-a-terminal`): Measure every implementation as it is truly used.: leader `cli_commands`, 42 of 42 cases
- Real measurement (`metric-explain-qar`): Measure every implementation as it is truly used.: leader `shipped_docs`, 466 of 469 cases
- Real measurement (`metric-describe-an-attachment`): Measure every implementation as it is truly used.: leader `skip_images`, 2 of 10 cases
- Real measurement (`metric-assist-a-terminal-session`): Measure every implementation as it is truly used.: leader `fast_model_helpers`, 30 of 32 cases

## Where to go next

- Parent intent: [Quest Consciousness](../README.md)
- Repository: [top README](../../../README.md)
- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)
- Specifications: [intent.csv](intent.csv), [problems.csv](problems.csv), [ideals.csv](ideals.csv), [solutions.csv](solutions.csv), [implementations.csv](implementations.csv), [metrics.csv](metrics.csv)

---

## The full specifications

### Problems

- Lost Or Unreported Tasks (`QP1`): Quest tasks attached to goals can be lost, run twice, or end without an outcome the person sees.

### Ideals

- Dependable Delivery (`ideal-dependable-delivery`): What is handed to the system arrives once, in order, and is accounted for.

### Solutions

| Solution | Handle | Selected | Metric |
|---|---|---|---|
| Take In The World: Accept each request through its own channel, describe what came with it, and route it to the handling it needs. | `take-in-the-world` | Channels, terminal and package as ways in (`ways_in`) | none yet |
| Receive Input Mid Run: Holds each message a person sends during a run and delivers it once to the next decision of that same run. | `receive-input-mid-run` | In-memory thread-safe inbox (`in_memory`) | none yet |
| Describe An Attachment: A prompt declared as a prompt spec makes one model call to describe an attached image so a reply can be grounded in it. | `describe-an-attachment` | One vision-model call per image (today) (`vision_description`) | none yet |

### Implementations

| Implementation | Handle | Where | Sub-intent |
|---|---|---|---|
| Channels, terminal and package as ways in | `take-in-the-world:ways_in` | [quest_ai_runner/consciousness/ways_in.py](../ways_in.py) |  |
| In-memory thread-safe inbox | `receive-input-mid-run:in_memory` | [quest_ai_runner/intelligence/mind/delegation/inbox.py](../../intelligence/mind/delegation/inbox.py) |  |
| One vision-model call per image (today) | `describe-an-attachment:vision_description` | [quest_ai_runner/intelligence/mind/context_intake/attachments.py](../../intelligence/mind/context_intake/attachments.py) |  |
| No description, the image is named only (proposed) | `describe-an-attachment:skip_images` |  |  |

### Metrics

- Real measurement (`metric-route-a-message`): Measure every implementation as it is truly used.; `esoi run classification --impl qar_planner`
- Real measurement (`metric-feed-context-sources`): Measure every implementation as it is truly used.; `esoi run feed_context_sources --impl quest_channels`
- Real measurement (`metric-receive-input-mid-run`): Measure every implementation as it is truly used.; `esoi run receive_input_mid_run --impl in_memory`
- Real measurement (`metric-expose-the-public-api`): Measure every implementation as it is truly used.; `esoi run expose_the_public_api --impl live_surface`
- Real measurement (`metric-learn-by-example`): Measure every implementation as it is truly used.; `esoi run learn_by_example --impl live_examples`
- Real measurement (`metric-configure-a-lane`): Measure every implementation as it is truly used.; `esoi run configure_a_lane --impl qar_config`
- Real measurement (`metric-operate-from-a-terminal`): Measure every implementation as it is truly used.; `esoi run operate_from_a_terminal --impl cli_commands`
- Real measurement (`metric-explain-qar`): Measure every implementation as it is truly used.; `esoi run explain_qar --impl shipped_docs`
- Real measurement (`metric-describe-an-attachment`): Measure every implementation as it is truly used.; `esoi run describe_an_attachment --impl vision_description`
- Real measurement (`metric-assist-a-terminal-session`): Measure every implementation as it is truly used.; `esoi run assist_a_terminal_session --impl fast_model_helpers_live; esoi run assist_a_terminal_session --impl fast_model_helpers`


*Generated from the CSV files beside this page by `esoi readmes`. Edit the CSV files, not this page.*
