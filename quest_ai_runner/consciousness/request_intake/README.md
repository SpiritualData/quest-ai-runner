# Quest Requests

**Vision statement:** Every request made in Quest is taken in once by the same AI.

Breadcrumb: [Top](../../../esoi/README.md) > [Quest Consciousness](../README.md) > Quest Requests

This sub-intent is an implementation of the solution `quest-requests` of its parent intent [`consciousness`](../README.md).

Opportunities: A runner is reached from many places and each has its own failure and cost, which the parent solution measures one by one and none together: a short chat message must not pay for a long run, an image has to be described before it can ground an answer, input that arrives while a run works must be heard at the next decision, a terminal session needs helper calls that cost a fraction of a cent, and a developer needs a package that installs and runs on an empty environment, learned from documents and examples that are kept true.

## How the solutions fit together

Quest Requests takes every request in once and gives each Quest surface the same understanding of it. Take In The World accepts a request from a chat channel, the terminal or the embedded package and says where it goes. Receive Input Mid Run holds what a person sends while work runs and hands it to the run's next decision exactly once. Describe An Attachment turns an attached image into text the AI can use.

## Problems and ideals

**Ideals**

- **[Dependable Delivery](SPECS.md#ideal-dependable-delivery):** What is handed to the system arrives once, in order, and is accounted for.

## Metrics

- **[Measure implementations on real cases](SPECS.md#metric-for-plan-a-request-into-pieces-route-a-message):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use. (leader `single_prompt`, 52 of 54 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-feed-context-sources):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use. (leader `quest_channels`, 20 of 20 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-receive-input-mid-run):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use. (leader `in_memory`, 13 of 13 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-take-in-requests-from-anywhere-expose-the-public-api):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use. (leader `live_surface`, 73 of 73 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-take-in-requests-from-anywhere-learn-by-example):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use. (leader `live_examples`, 37 of 37 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-take-in-quest-requests-configure-a-lane):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use. (leader `qar_config`, 36 of 36 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-take-in-requests-from-anywhere-operate-from-a-terminal):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use. (leader `cli_commands`, 42 of 42 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-take-in-requests-from-anywhere-explain-qar):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use. (leader `shipped_docs`, 466 of 469 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-describe-an-attachment):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use. (leader `skip_images`, 2 of 10 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-run-an-ai-session-in-a-terminal-assist-a-terminal-session):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use. (leader `fast_model_helpers`, 30 of 32 cases)

## Specification files

- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)
- Specifications: [intent.csv](intent.csv), [problems.csv](problems.csv), [ideals.csv](ideals.csv), [solutions.csv](solutions.csv), [implementations.csv](implementations.csv), [metrics.csv](metrics.csv)

*Generated from the CSV files beside this page by `esoi readmes`. Edit the CSV files, not this page.*
