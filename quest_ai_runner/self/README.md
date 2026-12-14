# Quest Self

**Vision statement:** Each Quest user meets one whole assistant.

Breadcrumb: [Top](../../esoi/README.md) > Quest Self

This sub-intent is an implementation of the solution `quest-self` of its parent intent [`quest-ai-runner`](../../esoi/README.md). Opportunities: A person's day with their assistant is judged as they meet it, which no single part can show, so the whole assistant has its own measure of how capable it feels from the user's seat.

## How the solutions fit together

Quest Self keeps every part of the assistant one specified whole, and Integrity is how it does that. Integrity checks that each part is a specified solution with a measured best implementation, so the package, its front door and its configuration stay one measured whole.

## One level below

This intent is implemented by the sub-intents and solutions below it; each shows whether it goes deeper.

- [Integrity](integrity/README.md) (sub-intent): Every part of the runner is a specified solution whose best implementation runs as the state of the art moves.

## Solutions at a glance

| Solution | Handle | Entry call | Selected implementation | Metric |
|---|---|---|---|---|
| Integrity | `system-integrity` | `quest_ai_runner.run("system-integrity", ['examplevendor'])` | `integrity` | Parts selected by measurement, Hub of hubs, Hub of hubs, Correct selection decisions over the evolve-by-metric cases, Intents whose solutions one paragraph and one diagram explain as the code builds them, Public surface conformance on fixture inputs, Example runnability on an empty environment, Configuration precedence and validation correctness, Command-line parsing, refusal and output correctness, Documentation coverage and voice conformance, Correct terminal helper verdicts within the wait a person accepts, Offline test collection, Secret detection and placeholder tolerance, Right solution missed without the tag, Specification quality |

## Solutions from a library

- [Integrity](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/self/README.md) (`system-integrity`): Keeps the hub generic: claims match evidence, records match code, and only failures that are hidden are reported. Adopted from the library `hub`.

## Metrics and their leaders

- Passing chat turns per dollar (`QME1`): share of realistic chat turns that pass their rubric (grounded facts, right handling, exact changes), and cost per passing turn: leader `reference_replies`, 331 of 331 cases
- Delegated tasks meeting their standard (`QME2`): share of queued tasks that meet their written goal without human rework, and cost per task
- Exact and consented changes (`QME3`): unrequested writes, missing requested writes, and human-only steps taken without a person
- Data kept in scope (`QME4`): items from another user, team or quest reaching a prompt or store
- Engine reuse (`QME5`): glue each consumer writes, and engine code copied into a consumer
- Measured coverage (`QME6`): share of QAR's solutions with a current measured result whose selection follows it
- QAR overall score (`metric-qar-overall`): Measures how far QAR as a whole is from its ideals by combining the sub-metrics QME1 to QME7, each normalised to the range zero to one by a stated rule (pass rate; pass rate scaled by cost per passing turn; the share of solutions whose selection follows a current row) and weighted by the ideals of do-grounded-work: a weight per ideal with its reason in esoi.toml [balance.metric-qar-overall], split equally over the sub-metrics that serve it. Each sub-metric has a cheap tier (offline arms, or a small sampled run of a paid arm) for the everyday QUICK score and a full tier (the whole input set, against a live model where the arm is paid, run only by decision with a budget) for the FULL score. It is computed from recorded rows only and never re-runs an arm; an arm whose row is stale, missing or not built is unmeasured and never counted as a pass.: leader `qar_overall.broken.latest_row_any_age:build`, 0 of 9 cases
- Justified share of model spend (`metric-justified-model-spend`): share of AVERAGE model spend on prompts that are registered, whose owner metric has a current row on production-shaped cases, and whose call beats its ablation on average while its MAXIMUM cost, tokens and latency stay within that prompt's own budget (bar 0.8). Kept per prompt: fire rate per turn, tokens in and out, dollars per call, latency and whether it is on the critical path, each as average and maximum; budgets set per prompt from the value its owner metric shows. Stats come from the per-call usage records tagged with the spec id and from production-shaped eval cases; until production data exists rows come from eval traces and are labelled so.: leader `spec_registry`, 15 of 15 cases
- Justified model spend (`QME8`): share of average model spend that is justified: registered, measured by its owner metric, better than its ablation and inside its own budget: leader `spec_registry`, 15 of 15 cases
- Cost, budget and resource-guard correctness (`metric-track-usage-and-cost`): offline cases: price per provider and model (including unknown model and provider), bootstrap cost estimate, provider detection from the environment, daily budget (limit, off, bad value, negative tokens, restart reload), and resource-guard hysteresis for memory, free memory and load; zero model calls Read in this direction: maximise correctness of per-model price lookup with a stated default for unknown models; maximise budget accuracy across restarts and day boundaries; minimise flapping of the host guard by using hysteresis. Prices are a hand-kept snapshot of list prices (input tokens only), so a provider price change is not noticed until the table is edited.: leader `qar_usage`, 38 of 39 cases
- and 2 more: all 12 are in [metrics](#metrics) of the full specifications below

## Where to go next

- Sub-intent: [Integrity](integrity/README.md): Every part of the runner is a specified solution whose best implementation runs as the state of the art moves.
- Parent intent: [Quest AI Runner](../../esoi/README.md)
- Repository: [top README](../../README.md)
- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)
- Specifications: [intent.csv](intent.csv), [solutions.csv](solutions.csv), [implementations.csv](implementations.csv), [metrics.csv](metrics.csv)

---

## The full specifications

### Solutions

| Solution | Handle | Selected | Metric |
|---|---|---|---|
| Integrity | `system-integrity` | `integrity` | Parts selected by measurement, Hub of hubs, Hub of hubs, Correct selection decisions over the evolve-by-metric cases, Intents whose solutions one paragraph and one diagram explain as the code builds them, Public surface conformance on fixture inputs, Example runnability on an empty environment, Configuration precedence and validation correctness, Command-line parsing, refusal and output correctness, Documentation coverage and voice conformance, Correct terminal helper verdicts within the wait a person accepts, Offline test collection, Secret detection and placeholder tolerance, Right solution missed without the tag, Specification quality |

### Implementations

| Implementation | Handle | Where | Sub-intent |
|---|---|---|---|
| Package root with front doors | `system-integrity:__init__` | [quest_ai_runner/__init__.py](../__init__.py) |  |
| Long-lived background loop bridge | `system-integrity:async_bridge` | [quest_ai_runner/consciousness/request_intake/async_bridge.py](../consciousness/request_intake/async_bridge.py) |  |
| Live package-surface driver | `system-integrity:live_surface` | [evaluation/components/expose_the_public_api/impls/live_surface.py](../../evaluation/components/expose_the_public_api/impls/live_surface.py) |  |
| Minimal lane example | `system-integrity:minimal_lane` | [examples/minimal_lane.py](../../examples/minimal_lane.py) |  |
| Custom consumer configuration example | `system-integrity:custom_consumer` | [examples/custom_consumer.py](../../examples/custom_consumer.py) |  |
| Example check harness | `system-integrity:live_examples` | [evaluation/components/learn_by_example/impls/live_examples.py](../../evaluation/components/learn_by_example/impls/live_examples.py) |  |
| Configuration dataclass and file entry point | `system-integrity:config` | [quest_ai_runner/body/configuration/config.py](../body/configuration/config.py) |  |
| Strict TOML file loader | `system-integrity:config_file` | [quest_ai_runner/body/configuration/config_file.py](../body/configuration/config_file.py) |  |
| Environment and env-file layering | `system-integrity:config_environment` | [quest_ai_runner/body/configuration/config_environment.py](../body/configuration/config_environment.py) |  |
| Environment-backed tuning settings | `system-integrity:config_core_settings` | [quest_ai_runner/body/configuration/config_core_settings.py](../body/configuration/config_core_settings.py) |  |
| Injected core settings holder | `system-integrity:runtime_settings` | [quest_ai_runner/body/configuration/runtime_settings.py](../body/configuration/runtime_settings.py) |  |
| Layered configuration evaluation arm | `system-integrity:qar_config` | [evaluation/components/configure_a_lane/impls/qar_config.py](../../evaluation/components/configure_a_lane/impls/qar_config.py) |  |
| Command dispatcher | `system-integrity:cli` | [quest_ai_runner/consciousness/terminal/cli.py](../consciousness/terminal/cli.py) |  |
| Declarative argument tree | `system-integrity:cli_parser` | [quest_ai_runner/consciousness/terminal/cli_parser.py](../consciousness/terminal/cli_parser.py) |  |
| Quest API subcommands | `system-integrity:cli_quest` | [quest_ai_runner/consciousness/terminal/cli_quest.py](../consciousness/terminal/cli_quest.py) |  |
| Card-store maintenance commands | `system-integrity:store_cli` | [quest_ai_runner/intelligence/subconscious/cards_from_files/store_cli.py](../intelligence/subconscious/cards_from_files/store_cli.py) |  |
| Tool catalog shell entry | `system-integrity:__main__` | [quest_ai_runner/consciousness/terminal/__main__.py](../consciousness/terminal/__main__.py) |  |
| Real-entry-point evaluation arm | `system-integrity:qar_main` | [evaluation/components/operate_from_a_terminal/impls/qar_main.py](../../evaluation/components/operate_from_a_terminal/impls/qar_main.py) |  |
| Documentation index | `system-integrity:README.md` | [docs/README.md](../../docs/README.md) |  |
| Shipped-documents evaluation arm | `system-integrity:shipped_docs` | [evaluation/components/explain_qar/impls/shipped_docs.py](../../evaluation/components/explain_qar/impls/shipped_docs.py) |  |
| Rules only, no model call (floor, proposed) | `system-integrity:rules_only` |  |  |
| Offline suite configuration | `system-integrity:conftest` | [tests/conftest.py](../../tests/conftest.py) |  |
| Collection check by test file | `system-integrity:collect_by_file` | [evaluation/components/verify_offline/impls/collect_by_file.py](../../evaluation/components/verify_offline/impls/collect_by_file.py) |  |
| Planted-secret evaluation arm | `system-integrity:live_scanner` | [evaluation/components/keep_secrets_out/impls/live_scanner.py](../../evaluation/components/keep_secrets_out/impls/live_scanner.py) |  |
| Problem-linked tag list with a check rule and a lookup | `system-integrity:tag_list_with_check` | [scripts/esoi_tags.py](../../scripts/esoi_tags.py) |  |
| Integrity | `system-integrity:integrity` | [quest_ai_runner/self/area_integrity.py](area_integrity.py) | [integrity](integrity/README.md) |

### Metrics

- Passing chat turns per dollar (`QME1`): share of realistic chat turns that pass their rubric (grounded facts, right handling, exact changes), and cost per passing turn; `esoi run chat_quality --impl dev_quest_chat --sample 10 --max-calls 300`
- Delegated tasks meeting their standard (`QME2`): share of queued tasks that meet their written goal without human rework, and cost per task; `none`
- Exact and consented changes (`QME3`): unrequested writes, missing requested writes, and human-only steps taken without a person; `none`
- Data kept in scope (`QME4`): items from another user, team or quest reaching a prompt or store; `none`
- Engine reuse (`QME5`): glue each consumer writes, and engine code copied into a consumer; `none`
- Measured coverage (`QME6`): share of QAR's solutions with a current measured result whose selection follows it; `none`
- QAR overall score (`metric-qar-overall`): Measures how far QAR as a whole is from its ideals by combining the sub-metrics QME1 to QME7, each normalised to the range zero to one by a stated rule (pass rate; pass rate scaled by cost per passing turn; the share of solutions whose selection follows a current row) and weighted by the ideals of do-grounded-work: a weight per ideal with its reason in esoi.toml [balance.metric-qar-overall], split equally over the sub-metrics that serve it. Each sub-metric has a cheap tier (offline arms, or a small sampled run of a paid arm) for the everyday QUICK score and a full tier (the whole input set, against a live model where the arm is paid, run only by decision with a budget) for the FULL score. It is computed from recorded rows only and never re-runs an arm; an arm whose row is stale, missing or not built is unmeasured and never counted as a pass.; `esoi run qar_overall --impl recorded_rows`
- Justified share of model spend (`metric-justified-model-spend`): share of AVERAGE model spend on prompts that are registered, whose owner metric has a current row on production-shaped cases, and whose call beats its ablation on average while its MAXIMUM cost, tokens and latency stay within that prompt's own budget (bar 0.8). Kept per prompt: fire rate per turn, tokens in and out, dollars per call, latency and whether it is on the critical path, each as average and maximum; budgets set per prompt from the value its owner metric shows. Stats come from the per-call usage records tagged with the spec id and from production-shaped eval cases; until production data exists rows come from eval traces and are labelled so.; `esoi run justified_model_spend --impl spec_registry_ablation`
- Justified model spend (`QME8`): share of average model spend that is justified: registered, measured by its owner metric, better than its ablation and inside its own budget; `esoi run justified_model_spend --impl spec_registry_ablation`
- Cost, budget and resource-guard correctness (`metric-track-usage-and-cost`): offline cases: price per provider and model (including unknown model and provider), bootstrap cost estimate, provider detection from the environment, daily budget (limit, off, bad value, negative tokens, restart reload), and resource-guard hysteresis for memory, free memory and load; zero model calls Read in this direction: maximise correctness of per-model price lookup with a stated default for unknown models; maximise budget accuracy across restarts and day boundaries; minimise flapping of the host guard by using hysteresis. Prices are a hand-kept snapshot of list prices (input tokens only), so a provider price change is not noticed until the table is edited.; `esoi run track_usage_and_cost --impl qar_usage`
- Specification quality (`metric-specification-quality`): Ensures every specification represents its intent owner according to the role each field serves with the best wording possible, so that a delegated intent owner would act as the original.; `python3 ../ai-hub-of-hubs-structure/scripts/review_specifications.py . --by NAME SPEC_ID`
- Share of what is kept that is Quest's own (`metric-quests-own-share`): Ensures what is kept in Quest's own layer is Quest's own, so every improvement to shared intelligence reaches Quest users with no work here.; `python3 -c "from quest_ai_runner.world.model_plumbing.model_tier_chooser.call_roles import call_audit; call_audit()"`


*Generated from the CSV files beside this page by `esoi readmes`. Edit the CSV files, not this page.*
