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
| Take In The World: Accept each request through its own channel, describe what came with it, and route it to the handling it needs. | `take-in-the-world` | `quest_ai_runner.run("take-in-the-world", 'Save a note that the launch moves to Friday.')` | Channels, terminal and package as ways in (`ways_in`) | Ways in that pass their own metric |
| Receive Input Mid Run: Holds each message a person sends during a run and delivers it once to the next decision of that same run. | `receive-input-mid-run` | `quest_ai_runner.run("receive-input-mid-run", 'conversation-1')` | In-memory thread-safe inbox (`in_memory`) | Exactly-once mid-run delivery per run, and how fast it is seen |
| Describe An Attachment: A prompt declared as a prompt spec makes one model call to describe an attached image so a reply can be grounded in it. | `describe-an-attachment` | `quest_ai_runner.run("describe-an-attachment", ...)` | One vision-model call per image (today) (`vision_description`) | Answer pass rate gained per image described |

### Top implementations of Take In The World

No implementation has a recorded result yet, so the choice is not backed by a measurement.

**How it is scored:** Ways in that pass their own metric. Every way a request reaches the runner is measured and passing.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### Top implementations of Receive Input Mid Run

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | In-memory thread-safe inbox (`in_memory`) | 100% (13 of 13 cases) | free | selected |

**How it is scored:** Exactly-once mid-run delivery per run, and how fast it is seen. synthetic cases: a message pushed before or during a run reaches the next planner decision once, only for its own conversation, and is never silently lost (through a real Orchestrator), plus the inbox port contract.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### Top implementations of Describe An Attachment

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | No description, the image is named only (proposed) (`skip_images`) | score 0.40 (2 of 10 cases) | $0.0010 |  |
| 2 | One vision-model call per image (today) (`vision_description`) | score 0.33 (1 of 10 cases) | $0.0020 | selected |

The one in use is chosen at the deciding stage of the cascade (see the leaderboard), which can differ from the latest run ranked here.

**How it is scored:** Answer pass rate gained per image described. offline cases of image-bearing requests answered with and without the description: maximise the pass-rate gain the description gives on those cases (value), at a cost per image below the cost of the answer it informs and a description time that does not hold the turn longer than the person would wait; an image whose description changes no verdict is cost without value and counts against it.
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

- Routing correctness over the classification cases (`metric-route-a-message`): The router's whole job over the classification cases, a share held out: route (answer, tool, deep, confirm, clarify), the tool, the arguments it fills in, every tool of a multi-step request, no confirming argument on a first destructive ask, no tool call where no change was asked Read in this direction: maximise correct route, tool and argument choice over labelled cases; minimise deep runs launched for plain questions, destructive requests sent without confirmation, and tool calls made where no change was asked; minimise model spend per routed message. Measured planner failures: a paraphrased current-state update sent to deep or answered, and a mass destructive request sent to deep without a confirm. The pre-route is not decided here (pre_route_then_planner is the operate-a-quest stack measured on routing only and ties the planner at no lower cost).: leader `single_prompt`, 52 of 54 cases
- Update-offering correctness over synthetic quest channels (`metric-feed-context-sources`): synthetic quests across the quest channels (notes, goal updates, decisions): the exact set of items offered and of open asks (own words offered, assistant echoes and unattributed notes left out, answered and already-seen items not repeated, age and count bounds) Read in this direction: raise the share of new human-authored items offered exactly once; lower the count of repeated, already-answered, self-echoed or unattributed items offered. Covers the quest channels only; Drive, inbound mail, Notion and chat sources need real accounts. The cases state rules the code already follows, so passing is a regression pin, not evidence a rule is right.: leader `quest_channels`, 20 of 20 cases
- Exactly-once mid-run delivery per run, and how fast it is seen (`metric-receive-input-mid-run`): synthetic cases: a message pushed before or during a run reaches the next planner decision once, only for its own conversation, and is never silently lost (through a real Orchestrator), plus the inbox port contract. For a deep worker with a live session, offline against a scripted stand-in for Claude Code: each message is written once and only to its own run (two concurrent runs never cross), a message landing as the run finishes is delivered once or left unclaimed, a message written but not confirmed seen is handed back as unseen, an ignored interrupt ends in terminate then kill, and work finished before a stop or pause is present when the session resumes. Measured on top, with real runs: send-to-seen latency, acted-on share, stop-to-quiet time and cost per run Read in this direction: cut the time from send to seen. A distributed inbox (for example Redis) is a consumer's and is not compared, and the loop cases cover the planner's drain points only. The live deep-worker session is pinned offline against a scripted stand-in, which cannot show latency, acted-on share, stop-to-quiet time or cost; the task and chat surfaces still claim through a 15 s throttle outside a live session.: leader `in_memory`, 13 of 13 cases
- Public surface conformance on fixture inputs (`metric-expose-the-public-api`): offline cases: public names, version, registrations, front-door outcomes, async bridge, signature probes, reply-boundary strippers, bootstrap report builders, imports with sockets refusing, vendored edit cases; zero model calls The name list is hand-written from the docs, so a new public name is covered only once someone adds a case.: leader `live_surface`, 73 of 73 cases
- Example runnability on an empty environment (`metric-learn-by-example`): offline cases over the example scripts and qar.toml: compile, import, run to its help or not-configured exit in a scrubbed environment, the stub provider, README coverage, secret and machine-path scan; zero model calls e2e_demo.py and textual_demo.py need a live Quest backend and a terminal, so only their import, refusal-to-start and stub behaviour are scored, not a full run.: leader `live_examples`, 37 of 37 cases
- Configuration precedence and validation correctness (`metric-configure-a-lane`): offline cases: file fields and the [personas] table, loud rejection of unknown, adapter-only and malformed keys, env beats file, process beats env_files beats env table, earlier env file wins, alias outranks a shared file, blank placeholders do not block defaults, tuning values (bad value falls back to default, zero turns deep review off); zero model calls Read in this direction: maximise correct precedence across file, environment and process sources; maximise the share of typos, unsupported keys and malformed values that are rejected or defaulted as specified; keep model calls at zero. Covers the scalar fields a lane commonly sets, not every one of the roughly 100 RunnerConfig fields.: leader `qar_config`, 36 of 36 cases
- Command-line parsing, refusal and output correctness (`metric-operate-from-a-terminal`): offline cases through the real cli main() and tools main(): --help for every subcommand, unknown command and flag, missing and malformed arguments, write methods refused without --write, no-credentials messages, the context store commands on a scratch folder, and the tool catalog list, show and call with a custom tool; zero model calls Read in this direction: maximise the share of subcommands that parse and print what a person needs to act; maximise bad invocations refused with the usage exit code before any action; keep model calls at zero. The interactive surfaces (chat TUI, poll loop, channel, serve-files) need a terminal or a server and are pinned only by their own tests.: leader `cli_commands`, 42 of 42 cases
- Documentation coverage and voice conformance (`metric-explain-qar`): offline cases generated from the repo by generate_cases.py: relative links and em dashes per document, index coverage, docs named by each component row, a described row per environment variable, each CLI subcommand and public name documented, and a coverage case that fails when a document or variable has no case; zero model calls Read in this direction: minimise broken links and orphan documents; maximise coverage of every environment variable, subcommand and public name; eliminate disallowed punctuation from documents. Some documents still contain em dashes, against the house voice rule; the failing cases name each one.: leader `shipped_docs`, 466 of 469 cases
- Answer pass rate gained per image described (`metric-describe-an-attachment`): offline cases of image-bearing requests answered with and without the description: maximise the pass-rate gain the description gives on those cases (value), at a cost per image below the cost of the answer it informs and a description time that does not hold the turn longer than the person would wait; an image whose description changes no verdict is cost without value and counts against it.: leader `skip_images`, 2 of 10 cases
- Correct terminal helper verdicts within the wait a person accepts (`metric-assist-a-terminal-session`): offline cases of labelled terminal commands and asks: maximise the share classified and judged as labelled (value), at a latency per command that a person at a prompt does not notice (time) and a cost per command below the cost of a wrong route; a helper call whose verdict a rule could give is cost without value, and an acknowledgement that adds latency without information counts against it.: leader `fast_model_helpers`, 30 of 32 cases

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
| Take In The World: Accept each request through its own channel, describe what came with it, and route it to the handling it needs. | `take-in-the-world` | Channels, terminal and package as ways in (`ways_in`) | Ways in that pass their own metric |
| Receive Input Mid Run: Holds each message a person sends during a run and delivers it once to the next decision of that same run. | `receive-input-mid-run` | In-memory thread-safe inbox (`in_memory`) | Exactly-once mid-run delivery per run, and how fast it is seen |
| Describe An Attachment: A prompt declared as a prompt spec makes one model call to describe an attached image so a reply can be grounded in it. | `describe-an-attachment` | One vision-model call per image (today) (`vision_description`) | Answer pass rate gained per image described |

### Implementations

| Implementation | Handle | Where | Sub-intent |
|---|---|---|---|
| Channels, terminal and package as ways in | `take-in-the-world:ways_in` | [quest_ai_runner/consciousness/ways_in.py](../ways_in.py) |  |
| In-memory thread-safe inbox | `receive-input-mid-run:in_memory` | [quest_ai_runner/intelligence/mind/delegation/inbox.py](../../intelligence/mind/delegation/inbox.py) |  |
| One vision-model call per image (today) | `describe-an-attachment:vision_description` | [quest_ai_runner/intelligence/mind/context_intake/attachments.py](../../intelligence/mind/context_intake/attachments.py) |  |
| No description, the image is named only (proposed) | `describe-an-attachment:skip_images` |  |  |

### Metrics

- Routing correctness over the classification cases (`metric-route-a-message`): The router's whole job over the classification cases, a share held out: route (answer, tool, deep, confirm, clarify), the tool, the arguments it fills in, every tool of a multi-step request, no confirming argument on a first destructive ask, no tool call where no change was asked Read in this direction: maximise correct route, tool and argument choice over labelled cases; minimise deep runs launched for plain questions, destructive requests sent without confirmation, and tool calls made where no change was asked; minimise model spend per routed message. Measured planner failures: a paraphrased current-state update sent to deep or answered, and a mass destructive request sent to deep without a confirm. The pre-route is not decided here (pre_route_then_planner is the operate-a-quest stack measured on routing only and ties the planner at no lower cost).; `esoi run classification --impl qar_planner`
- Update-offering correctness over synthetic quest channels (`metric-feed-context-sources`): synthetic quests across the quest channels (notes, goal updates, decisions): the exact set of items offered and of open asks (own words offered, assistant echoes and unattributed notes left out, answered and already-seen items not repeated, age and count bounds) Read in this direction: raise the share of new human-authored items offered exactly once; lower the count of repeated, already-answered, self-echoed or unattributed items offered. Covers the quest channels only; Drive, inbound mail, Notion and chat sources need real accounts. The cases state rules the code already follows, so passing is a regression pin, not evidence a rule is right.; `esoi run feed_context_sources --impl quest_channels`
- Exactly-once mid-run delivery per run, and how fast it is seen (`metric-receive-input-mid-run`): synthetic cases: a message pushed before or during a run reaches the next planner decision once, only for its own conversation, and is never silently lost (through a real Orchestrator), plus the inbox port contract. For a deep worker with a live session, offline against a scripted stand-in for Claude Code: each message is written once and only to its own run (two concurrent runs never cross), a message landing as the run finishes is delivered once or left unclaimed, a message written but not confirmed seen is handed back as unseen, an ignored interrupt ends in terminate then kill, and work finished before a stop or pause is present when the session resumes. Measured on top, with real runs: send-to-seen latency, acted-on share, stop-to-quiet time and cost per run Read in this direction: cut the time from send to seen. A distributed inbox (for example Redis) is a consumer's and is not compared, and the loop cases cover the planner's drain points only. The live deep-worker session is pinned offline against a scripted stand-in, which cannot show latency, acted-on share, stop-to-quiet time or cost; the task and chat surfaces still claim through a 15 s throttle outside a live session.; `esoi run receive_input_mid_run --impl in_memory`
- Public surface conformance on fixture inputs (`metric-expose-the-public-api`): offline cases: public names, version, registrations, front-door outcomes, async bridge, signature probes, reply-boundary strippers, bootstrap report builders, imports with sockets refusing, vendored edit cases; zero model calls The name list is hand-written from the docs, so a new public name is covered only once someone adds a case.; `esoi run expose_the_public_api --impl live_surface`
- Example runnability on an empty environment (`metric-learn-by-example`): offline cases over the example scripts and qar.toml: compile, import, run to its help or not-configured exit in a scrubbed environment, the stub provider, README coverage, secret and machine-path scan; zero model calls e2e_demo.py and textual_demo.py need a live Quest backend and a terminal, so only their import, refusal-to-start and stub behaviour are scored, not a full run.; `esoi run learn_by_example --impl live_examples`
- Configuration precedence and validation correctness (`metric-configure-a-lane`): offline cases: file fields and the [personas] table, loud rejection of unknown, adapter-only and malformed keys, env beats file, process beats env_files beats env table, earlier env file wins, alias outranks a shared file, blank placeholders do not block defaults, tuning values (bad value falls back to default, zero turns deep review off); zero model calls Read in this direction: maximise correct precedence across file, environment and process sources; maximise the share of typos, unsupported keys and malformed values that are rejected or defaulted as specified; keep model calls at zero. Covers the scalar fields a lane commonly sets, not every one of the roughly 100 RunnerConfig fields.; `esoi run configure_a_lane --impl qar_config`
- Command-line parsing, refusal and output correctness (`metric-operate-from-a-terminal`): offline cases through the real cli main() and tools main(): --help for every subcommand, unknown command and flag, missing and malformed arguments, write methods refused without --write, no-credentials messages, the context store commands on a scratch folder, and the tool catalog list, show and call with a custom tool; zero model calls Read in this direction: maximise the share of subcommands that parse and print what a person needs to act; maximise bad invocations refused with the usage exit code before any action; keep model calls at zero. The interactive surfaces (chat TUI, poll loop, channel, serve-files) need a terminal or a server and are pinned only by their own tests.; `esoi run operate_from_a_terminal --impl cli_commands`
- Documentation coverage and voice conformance (`metric-explain-qar`): offline cases generated from the repo by generate_cases.py: relative links and em dashes per document, index coverage, docs named by each component row, a described row per environment variable, each CLI subcommand and public name documented, and a coverage case that fails when a document or variable has no case; zero model calls Read in this direction: minimise broken links and orphan documents; maximise coverage of every environment variable, subcommand and public name; eliminate disallowed punctuation from documents. Some documents still contain em dashes, against the house voice rule; the failing cases name each one.; `esoi run explain_qar --impl shipped_docs`
- Answer pass rate gained per image described (`metric-describe-an-attachment`): offline cases of image-bearing requests answered with and without the description: maximise the pass-rate gain the description gives on those cases (value), at a cost per image below the cost of the answer it informs and a description time that does not hold the turn longer than the person would wait; an image whose description changes no verdict is cost without value and counts against it.; `esoi run describe_an_attachment --impl vision_description`
- Correct terminal helper verdicts within the wait a person accepts (`metric-assist-a-terminal-session`): offline cases of labelled terminal commands and asks: maximise the share classified and judged as labelled (value), at a latency per command that a person at a prompt does not notice (time) and a cost per command below the cost of a wrong route; a helper call whose verdict a rule could give is cost without value, and an acknowledgement that adds latency without information counts against it.; `esoi run assist_a_terminal_session --impl fast_model_helpers_live; esoi run assist_a_terminal_session --impl fast_model_helpers`


*Generated from the CSV files beside this page by `esoi readmes`. Edit the CSV files, not this page.*
