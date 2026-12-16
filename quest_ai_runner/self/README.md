# Quest Self

**Vision statement:** Each Quest user meets one whole assistant.

Breadcrumb: [Top](../../esoi/README.md) > Quest Self

This sub-intent is an implementation of the solution `quest-self` of its parent intent [`quest-ai-runner`](../../esoi/README.md). Opportunities: A person's day with their assistant is judged as they meet it, which no single part can show, so the whole assistant has its own measure of how capable it feels from the user's seat.

## How the solutions fit together

Quest Self keeps every part of the assistant one specified whole, and Integrity is how it does that. Integrity checks that each part is a specified solution with a measured best implementation, so the package, its front door and its configuration stay one measured whole.

## One level below

This intent is implemented by the sub-intents and solutions below it; each shows whether it goes deeper.

- [Integrity](integrity/README.md) (sub-intent): Every part of the runner is a specified solution whose best implementation runs as the state of the art moves.
- [Naming the ways of measuring that Quest's metrics use](measuring_methods/README.md) (sub-intent): Each metric of the runner says how it is measured by naming the shared ways of measuring that carry it out and answering their questions, so no way of measuring is written again for each metric.

## Solutions at a glance

| Solution | Handle | Entry call | Selected implementation | Metric |
|---|---|---|---|---|
| Integrity | `system-integrity` | `quest_ai_runner.run("system-integrity", ['examplevendor'])` | `integrity` | none yet |

## Solutions from a library

- [Integrity](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/self/README.md) (`system-integrity`): Keeps the hub generic: claims match evidence, records match code, and only failures that are hidden are reported. Adopted from the library `hub`.

## Metrics and their leaders

- Real measurement (`QME1`): Measure every implementation as it is truly used.: leader `reference_replies`, 331 of 331 cases
- Real measurement (`QME2`): Measure every implementation as it is truly used.
- Real measurement (`QME3`): Measure every implementation as it is truly used.
- Real measurement (`QME4`): Measure every implementation as it is truly used.
- Real measurement (`QME5`): Measure every implementation as it is truly used.
- Real measurement (`QME6`): Measure every implementation as it is truly used.
- Real measurement (`metric-qar-overall`): Measure every implementation as it is truly used.: leader `qar_overall.broken.latest_row_any_age:build`, 0 of 9 cases
- Real measurement (`metric-justified-model-spend`): Measure every implementation as it is truly used.: leader `spec_registry`, 15 of 15 cases
- Real measurement (`QME8`): Measure every implementation as it is truly used.: leader `spec_registry`, 15 of 15 cases
- Real measurement (`metric-track-usage-and-cost`): Measure every implementation as it is truly used.: leader `qar_usage`, 38 of 39 cases
- and 2 more: all 12 are in [metrics](#metrics) of the full specifications below

## Where to go next

- Sub-intent: [Integrity](integrity/README.md): Every part of the runner is a specified solution whose best implementation runs as the state of the art moves.
- Sub-intent: [Naming the ways of measuring that Quest's metrics use](measuring_methods/README.md): Each metric of the runner says how it is measured by naming the shared ways of measuring that carry it out and answering their questions, so no way of measuring is written again for each metric.
- Parent intent: [Quest AI Runner](../../esoi/README.md)
- Repository: [top README](../../README.md)
- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)
- Specifications: [intent.csv](intent.csv), [solutions.csv](solutions.csv), [implementations.csv](implementations.csv), [metrics.csv](metrics.csv)

---

## The full specifications

### Solutions

| Solution | Handle | Selected | Metric |
|---|---|---|---|
| Integrity | `system-integrity` | `integrity` | none yet |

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
| Naming the ways of measuring that Quest's metrics use | `system-integrity:measuring_methods` |  | [measuring_methods](measuring_methods/README.md) |

### Metrics

- Real measurement (`QME1`): Measure every implementation as it is truly used.; `esoi run chat_quality --impl dev_quest_chat --sample 10 --max-calls 300`
- Real measurement (`QME2`): Measure every implementation as it is truly used.; `none`
- Real measurement (`QME3`): Measure every implementation as it is truly used.; `none`
- Real measurement (`QME4`): Measure every implementation as it is truly used.; `none`
- Real measurement (`QME5`): Measure every implementation as it is truly used.; `none`
- Real measurement (`QME6`): Measure every implementation as it is truly used.; `none`
- Real measurement (`metric-qar-overall`): Measure every implementation as it is truly used.; `esoi run qar_overall --impl recorded_rows`
- Real measurement (`metric-justified-model-spend`): Measure every implementation as it is truly used.; `esoi run justified_model_spend --impl spec_registry_ablation`
- Real measurement (`QME8`): Measure every implementation as it is truly used.; `esoi run justified_model_spend --impl spec_registry_ablation`
- Real measurement (`metric-track-usage-and-cost`): Measure every implementation as it is truly used.; `esoi run track_usage_and_cost --impl qar_usage`
- Measurement quality (`metric-specification-quality`): Ensures a measure's result reflects the likelihood that the solution measured fulfills its role to bring about its intent's ideals, repeatably and economically.; `python3 ../ai-hub-of-hubs-structure/scripts/review_specifications.py . --by NAME SPEC_ID`
- Real measurement (`metric-quests-own-share`): Measure every implementation as it is truly used.; `python3 -c "from quest_ai_runner.world.model_plumbing.model_tier_chooser.call_roles import call_audit; call_audit()"`


*Generated from the CSV files beside this page by `esoi readmes`. Edit the CSV files, not this page.*
