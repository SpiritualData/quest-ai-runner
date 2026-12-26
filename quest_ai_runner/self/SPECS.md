# Specifications of self

**Quest Self**
*Generated from the CSV files in this folder by `esoi check --write-docs` (or `esoi specs pages`). You may edit the fields below, here on GitHub or in an editor: write each field as `**Name**: text`, a list as bullets, a new specification as a `### new` heading with its fields under the kind it belongs to. A field written by a person carries `[human]` inside its bold name (generated; leave it as it is). Then run `esoi specs apply`, which writes your changes into the CSV files; `esoi check` reports a page with changes not yet applied. Lines that start with `>` are generated and are not read back.*

**Go to**: [Overview of this folder](README.md) · Parent intent: [Quest AI Runner](../../esoi/SPECS.md#quest-ai-runner)

**Sub-intents**:
- [integrity](integrity/SPECS.md#integrity) (Integrity)
- [measuring_methods](measuring_methods/SPECS.md#measuring_methods) (Measuring Solutions)

## Intent

### self

<!-- esoi-base: name=8cf04260 vision_statement=2258f849 opportunities=805c9904 solution_coherence=9c79f1f4 implements=bb6b8d80 uses_solution_ids=13ba6035 artifacts=065ebc8a description=16bba688 advantages=a467d886 disadvantages=e432e8f5 -->

**Name:** Quest Self

**Vision statement:** Each Quest user meets one whole assistant.

**Opportunities:** A person's day with their assistant is judged as they meet it, which no single part can show, so the whole assistant has its own measure of how capable it feels from the user's seat.

**Solution coherence:** Quest Self keeps every part of the assistant one specified whole, and Integrity is how it does that. Integrity checks that each part is a specified solution with a measured best implementation, so the package, its front door and its configuration stay one measured whole.

**Implements:** [quest-self](../SPECS.md#quest-self) (Judge the assistant by a person's whole day)

**Uses solution ids:**
- [quest-body](../SPECS.md#quest-body) (Declare what Quest holds and can do)
- [quest-intelligence](../SPECS.md#quest-intelligence) (Answer for what the person is working toward)
- [quest-world](../SPECS.md#quest-world) (Fence what the assistant reaches and changes)
- [quest-consciousness](../SPECS.md#quest-consciousness) (Make the assistant each Quest user's own)
- @esoi/evolve-python-code

**Artifacts:**
- [quest_ai_runner/self/respond.py](respond.py)

**Description:** A domain-free Python library: a bounded plan, gather, re-plan, answer loop that escalates to a deep runner when real work is needed (the core), a task executor that polls Quest, claims, runs, escalates and reports (the runner), and reference adapters for retrieval, model providers, cards, vectors, web research and deep runners, all wired by one configuration per lane and each swappable part chosen by metric.

**Advantages:** One engine for chat and scheduled work; grounded in the consumer's sources; escalation built in; open source and reusable outside Quest; every part measured and swappable.

**Disadvantages:** A large codebase to maintain; chat answer quality is currently weak on the cheapest model; some parts are measured only offline; consumers must keep adapters in step with the library.

> Not filled in (add a line such as `**Solution diagram:** text` to fill one): Solution diagram, Definitions.

> **Definitions inherited from the intents above** (generated)
>
> - **Hub** ([defined in Quest AI Runner](../../esoi/SPECS.md#quest-ai-runner)): The AI Hub of Hubs, the shared library that does the thinking any product could use: choosing what to read, planning, calling AI models, checking the work and learning from corrections.
> - **Quest** ([defined in Quest AI Runner](../../esoi/SPECS.md#quest-ai-runner)): The app where a person keeps what they are working toward, with its goals, habits, notes and tasks.
> - **A quest** ([defined in Quest AI Runner](../../esoi/SPECS.md#quest-ai-runner)): One thing a person is working toward in Quest, with everything recorded about it.
> - **Representative** ([defined in Quest AI Runner](../../esoi/SPECS.md#quest-ai-runner)): The AI character that answers for a person or a team in Quest.

## Solutions

> **Solutions of this intent at a glance** (generated)
>
> - [verify-system-integrity](#verify-system-integrity) Chosen now: [Integrity](integrity/SPECS.md#integrity) (it is the one selected). [Evolvable-Structure Library Decides (Live)](../../evaluation/components/evolve_by_metric/impls/SPECS.md#verify-system-integritystructure_library) is a challenger at offline.

### verify-system-integrity

<!-- esoi-base: name=0350a268 problem_ids=5512e7ea ideal_ids=d32f9327 metric_ids=18b8a0ad implementations=c1a12199 interface_name=3a7eeb0e selected=78587c41 authoritative_metric_id=7c5fcde7 adopts=b4b1f5b6 -->

> Chosen now: [Integrity](integrity/SPECS.md#integrity) (it is the one selected). [Evolvable-Structure Library Decides (Live)](../../evaluation/components/evolve_by_metric/impls/SPECS.md#verify-system-integritystructure_library) is a challenger at offline.

**Name:** Verify system integrity

**Approach:**

**Purpose:**

**Description:**

**Measures of success:**

**Milestones:**

**Problem ids:**
- [prob-shared-intelligence-kept-in-the-product](../SPECS.md#prob-shared-intelligence-kept-in-the-product) (Shared intelligence kept in the product)

**Ideal ids:**
- [ideal-thin-product-layer](../SPECS.md#ideal-thin-product-layer) (Focused product)

**Metric ids:**
- [QME7](../../esoi/SPECS.md#metric-for-verify-system-integrity-qme7)
- [metric-hub-of-hubs](../../esoi/SPECS.md#metric-for-verify-system-integrity-hub-of-hubs)
- [QME9](../../esoi/SPECS.md#metric-for-verify-system-integrity-qme9)
- [metric-metric-earns-its-run](../../esoi/SPECS.md#metric-for-verify-system-integrity-metric-earns-its-run)
- [metric-solution-coherence](../../esoi/SPECS.md#metric-for-verify-system-integrity-solution-coherence)
- [metric-verify-offline](integrity/SPECS.md#metric-for-verify-system-integrity-verify-offline)
- [metric-keep-secrets-out](integrity/SPECS.md#metric-for-verify-system-integrity-keep-secrets-out)
- [metric-tag-solutions](integrity/SPECS.md#metric-for-verify-system-integrity-tag-solutions)
- [metric-specification-quality](#metric-for-verify-system-integrity-specification-quality)

**Implementations:**
- [structure_library](../../evaluation/components/evolve_by_metric/impls/SPECS.md#verify-system-integritystructure_library) (Evolvable-Structure Library Decides (Live))
- [keep_current](../../evaluation/components/evolve_by_metric/impls/SPECS.md#verify-system-integritykeep_current) (Keep the Selection as Written (Floor))
- [registry_scan](../../evaluation/components/hub_of_hubs/impls/SPECS.md#verify-system-integrityregistry_scan) (Registry Read Together with the Code (Today))
- [__init__](#verify-system-integrity__init__) (Package Root with Front Doors)
- [async_bridge](#verify-system-integrityasync_bridge) (Long-Lived Background Loop Bridge)
- [live_surface](#verify-system-integritylive_surface) (Live Package-Surface Driver)
- [minimal_lane](#verify-system-integrityminimal_lane) (Minimal Lane Example)
- [custom_consumer](#verify-system-integritycustom_consumer) (Custom Consumer Configuration Example)
- [live_examples](#verify-system-integritylive_examples) (Example Check Harness)
- [config](#verify-system-integrityconfig) (Configuration Dataclass and File Entry Point)
- [config_file](#verify-system-integrityconfig_file) (Strict TOML File Loader)
- [config_environment](#verify-system-integrityconfig_environment) (Environment and Env-File Layering)
- [config_core_settings](#verify-system-integrityconfig_core_settings) (Environment-Backed Tuning Settings)
- [runtime_settings](#verify-system-integrityruntime_settings) (Injected Core Settings Holder)
- [qar_config](#verify-system-integrityqar_config) (Layered Configuration Evaluation Arm)
- [cli](#verify-system-integritycli) (Command Dispatcher)
- [cli_parser](#verify-system-integritycli_parser) (Declarative Argument Tree)
- [cli_quest](#verify-system-integritycli_quest) (Quest API Subcommands)
- [store_cli](#verify-system-integritystore_cli) (Card-Store Maintenance Commands)
- [__main__](#verify-system-integrity__main__) (Tool Catalog Shell Entry)
- [qar_main](#verify-system-integrityqar_main) (Real-Entry-Point Evaluation Arm)
- [README.md](#verify-system-integrityreadmemd) (Documentation Index)
- [shipped_docs](#verify-system-integrityshipped_docs) (Shipped-Documents Evaluation Arm)
- [rules_only](#verify-system-integrityrules_only) (Rules Only, No Model Call (Floor, Proposed))
- [integrity](integrity/SPECS.md#integrity) (Integrity)
- [conftest](#verify-system-integrityconftest) (Offline Suite Configuration)
- [collect_by_file](#verify-system-integritycollect_by_file) (Collection Check by Test File)
- [live_scanner](#verify-system-integritylive_scanner) (Planted-Secret Evaluation Arm)
- [tag_list_with_check](#verify-system-integritytag_list_with_check) (Problem-Linked Tag List with a Check Rule and a Lookup)
- [measuring_methods](measuring_methods/SPECS.md#measuring_methods) (Measuring Solutions)

**Interface name:** KeepingGeneric;PublicSurface;TerminalOperating;TerminalHelping

**Selected:** [integrity](integrity/SPECS.md#integrity) (Integrity)

**Authoritative metric id:** [QME7](../../esoi/SPECS.md#metric-for-verify-system-integrity-qme7)

**Adopts:** @hub/verify-system-integrity

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Out of scope:** text` to fill one): Out of scope, Knowledge, Tags, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Specializes.

## Implementations

### verify-system-integrity:__init__

<!-- esoi-base: name=a1e726df description=a702a969 advantages=add70c1f disadvantages=7a558482 artifacts=e94ae899 solution_id=584f0427 uses_solution_ids=61eb08a5 -->

**Name:** Package Root with Front Doors

**Description:** Imports the layers, installs the cross-layer wiring that keeps core independent of adapters and runner, and exposes version, config loading and a client front door that share one config file with a lane.

**Advantages:** One import gives a consumer a documented, stable entry point and keeps layering clean.

**Disadvantages:** Import-time wiring is global state, so order matters, and the exported name list must be maintained by hand.

**Artifacts:**
- [quest_ai_runner/__init__.py](../__init__.py)

**Solution id:** [verify-system-integrity](#verify-system-integrity) (Verify system integrity)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.

### verify-system-integrity:async_bridge

<!-- esoi-base: name=b92aad93 description=365b92ab advantages=17b48197 disadvantages=f9b715c9 artifacts=5b7f50c0 solution_id=584f0427 uses_solution_ids=61eb08a5 -->

**Name:** Long-Lived Background Loop Bridge

**Description:** Runs coroutines and blocking work from synchronous adapter code on one lazily created daemon event loop, with a blocking call and a fire-and-forget call on a bounded executor.

**Advantages:** Fixes the failure where an async client binds to the first loop and breaks later, so no consumer needs its own copy.

**Disadvantages:** A single shared loop is a global resource and a long blocking task can delay others; it is invisible until misused.

**Artifacts:**
- [quest_ai_runner/consciousness/request_intake/async_bridge.py](../consciousness/request_intake/async_bridge.py)

**Solution id:** [verify-system-integrity](#verify-system-integrity) (Verify system integrity)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.

### verify-system-integrity:live_surface

<!-- esoi-base: name=d96c71ec description=65e380bd advantages=172c85e2 disadvantages=822b3ede artifacts=1b1989a4 solution_id=584f0427 uses_solution_ids=61eb08a5 -->

**Name:** Live Package-Surface Driver

**Description:** Imports the real package, checks names and registrations, calls the front doors in a scrubbed environment, runs the bridge, signature probes, strippers, report builders and edit parser, and imports modules in a subprocess whose sockets refuse.

**Advantages:** Tests the promised surface exactly as a consumer meets it, with no model or network. Selected because: quest_ai_runner/__init__.py (the package root, load_config, load_client), take_in_the_world/async_bridge.py, core/scaffolding.py, bootstrap_email.py, vendor/

**Disadvantages:** The name list is hand-written, so a new name is covered only once a case is added.

**Artifacts:**
- [evaluation/components/expose_the_public_api/impls/live_surface.py](../../evaluation/components/expose_the_public_api/impls/live_surface.py)

**Solution id:** [verify-system-integrity](#verify-system-integrity) (Verify system integrity)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.

### verify-system-integrity:minimal_lane

<!-- esoi-base: name=a2516a7a description=08f58cb1 advantages=4871ff0c disadvantages=5c453886 artifacts=67e70d52 solution_id=584f0427 uses_solution_ids=61eb08a5 -->

**Name:** Minimal Lane Example

**Description:** A short script that builds a config from a file and the environment and hands it to the shared lane driver, showing check, once and loop-forever modes.

**Advantages:** Shows the smallest working lane and the contrast with hand-rolled drivers.

**Disadvantages:** Hides detail by design, so customisation needs the second example and the docs.

**Artifacts:**
- [examples/minimal_lane.py](../../examples/minimal_lane.py)

**Solution id:** [verify-system-integrity](#verify-system-integrity) (Verify system integrity)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.

### verify-system-integrity:custom_consumer

<!-- esoi-base: name=f9957ee5 description=e70210d3 advantages=11d42668 disadvantages=f4b6daf6 artifacts=67374ef8 solution_id=584f0427 uses_solution_ids=61eb08a5 -->

**Name:** Custom Consumer Configuration Example

**Description:** Builds a full runner configuration for an organisation entirely from environment variables with safe placeholders, covering model backend choice, corpus, deep-runner path and optional context settings.

**Advantages:** A copyable reference for the many options of a real deployment, usable unchanged across environments.

**Disadvantages:** Long and option-heavy, so a newcomer may be overwhelmed and the comments can go stale.

**Artifacts:**
- [examples/custom_consumer.py](../../examples/custom_consumer.py)

**Solution id:** [verify-system-integrity](#verify-system-integrity) (Verify system integrity)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.

### verify-system-integrity:live_examples

<!-- esoi-base: name=d94cecd0 description=6b429bde advantages=a7dc10f9 disadvantages=9db6c6b0 artifacts=877457fc solution_id=584f0427 uses_solution_ids=61eb08a5 -->

**Name:** Example Check Harness

**Description:** Compiles and imports each example, runs it as a subprocess in a scrubbed environment, calls the demo stub provider, loads the sample config, and checks index coverage and a secret and path scan. Backed at run time by the arms minimal_lane and custom_consumer (the reference consumers in examples/); this arm runs them and stays selected as the measured one.

**Advantages:** Catches a broken or leaking example before a newcomer does, with no model or network. Selected because: examples/ as shipped (README.md lists each file)

**Disadvantages:** Does not run demos that need a live backend or terminal to completion.

**Artifacts:**
- [evaluation/components/learn_by_example/impls/live_examples.py](../../evaluation/components/learn_by_example/impls/live_examples.py)

**Solution id:** [verify-system-integrity](#verify-system-integrity) (Verify system integrity)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.

### verify-system-integrity:config

<!-- esoi-base: name=12ebb2a0 description=dda3ab3e advantages=ce6a1437 disadvantages=e2424d91 artifacts=b8ff2503 solution_id=584f0427 uses_solution_ids=61eb08a5 -->

**Name:** Configuration Dataclass and File Entry Point

**Description:** The runner configuration dataclass declares every field, which of them a file may express, and the from-file constructor that hands the file to the loader. It is the single place where the set of settable fields lives, so adding a field and making it file-expressible happen together.

**Advantages:** One typed object holds every setting, so consumers have a single contract and the file-expressible set cannot drift from the fields.

**Disadvantages:** The module is large and mixes field declarations with resolution helpers, so it is slow to read and easy to over-extend.

**Artifacts:**
- [quest_ai_runner/body/configuration/config.py](../body/configuration/config.py)

**Solution id:** [verify-system-integrity](#verify-system-integrity) (Verify system integrity)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.

### verify-system-integrity:config_file

<!-- esoi-base: name=91eec69b description=a9d5365c advantages=ceb64766 disadvantages=e8cf3722 artifacts=f4c546a9 solution_id=584f0427 uses_solution_ids=61eb08a5 -->

**Name:** Strict TOML File Loader

**Description:** Parses the TOML file into the configuration, using the field set passed in by the dataclass, and raises a configuration-file error on anything a file cannot express: unknown keys, adapter-only objects and malformed values. The personas table is read here as a structured section.

**Advantages:** Fails loudly and early with the offending key named, which removes silent typos.

**Disadvantages:** Strictness means any new field must be registered as file-expressible before it can be used, and it cannot express live objects such as adapters.

**Artifacts:**
- [quest_ai_runner/body/configuration/config_file.py](../body/configuration/config_file.py)

**Solution id:** [verify-system-integrity](#verify-system-integrity) (Verify system integrity)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.

### verify-system-integrity:config_environment

<!-- esoi-base: name=2792dccb description=caa3f27a advantages=5e901225 disadvantages=5dc7631c artifacts=a8415fd7 solution_id=584f0427 uses_solution_ids=61eb08a5 -->

**Name:** Environment and Env-File Layering

**Description:** Applies environment files and the file's own environment tables to the process with defined precedence: a process variable beats env files, which beat the file's environment table, and an earlier env file wins over a later one. It also treats blank placeholder values as unset so defaults still apply.

**Advantages:** Lets one file serve as a baseline while an operator overrides a single value without editing it; precedence is deterministic.

**Disadvantages:** Mutating the process environment is a global side effect, so ordering bugs show up as action at a distance and tests must scrub the environment.

**Artifacts:**
- [quest_ai_runner/body/configuration/config_environment.py](../body/configuration/config_environment.py)

**Solution id:** [verify-system-integrity](#verify-system-integrity) (Verify system integrity)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.

### verify-system-integrity:config_core_settings

<!-- esoi-base: name=44bf1ab7 description=0dfefdaf advantages=ae5e4985 disadvantages=e276fe79 artifacts=b497776c solution_id=584f0427 uses_solution_ids=61eb08a5 -->

**Name:** Environment-Backed Tuning Settings

**Description:** Parses the tunables the core package needs (timeouts, caps, floors, review interval) from the environment into one typed settings value, falling back to the shipped default on a bad value and allowing zero to switch a feature off. The provider re-reads the environment on each call unless a fixed value is pinned.

**Advantages:** A malformed value can never stop a lane, and a running process can be retuned without a restart.

**Disadvantages:** Silent fallback hides a typo in a tuning value, unlike the loud rejection used for file keys; re-reading on every call costs a little work per use.

**Artifacts:**
- [quest_ai_runner/body/configuration/config_core_settings.py](../body/configuration/config_core_settings.py)

**Solution id:** [verify-system-integrity](#verify-system-integrity) (Verify system integrity)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.

### verify-system-integrity:runtime_settings

<!-- esoi-base: name=d85790a5 description=4a5aa519 advantages=61bc66f0 disadvantages=04de991e artifacts=e956ad18 solution_id=584f0427 uses_solution_ids=61eb08a5 -->

**Name:** Injected Core Settings Holder

**Description:** Defines the typed settings value and the install and read functions, so the core package asks for its tunables at the point of use instead of touching the process environment. A consumer can pin a fixed value or supply a provider.

**Advantages:** Keeps the core package free of environment reads and makes it testable with fixed settings.

**Disadvantages:** Core code relies on a globally installed provider, so a missing install gives surprising defaults.

**Artifacts:**
- [quest_ai_runner/body/configuration/runtime_settings.py](../body/configuration/runtime_settings.py)

**Solution id:** [verify-system-integrity](#verify-system-integrity) (Verify system integrity)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.

### verify-system-integrity:qar_config

<!-- esoi-base: name=866f8775 description=5b916fe9 advantages=e717bbb1 disadvantages=64773acd artifacts=d5e9ab80 solution_id=584f0427 uses_solution_ids=61eb08a5 -->

**Name:** Layered Configuration Evaluation Arm

**Description:** Drives the live loaders offline: the file alone through the from-file constructor, the layered startup path through the same function the command line uses, and the tuning settings, scrubbing the process environment and faking nothing else. It is the measured arm for the real configuration path, scored on rule-by-rule cases. Backed at run time by the arms config, config_file, config_environment, config_core_settings and runtime_settings; this arm measures them and stays selected as the measured one, so the runtime arm is not promoted over it.

**Advantages:** Exercises the real code, so a precedence regression fails a case directly, with zero model calls. Selected because: cli_config._config_from_env (QAR_CONFIG_FILE or --config)

**Disadvantages:** Covers the commonly set scalar fields, not every field, so a rarely used field can regress unnoticed.

**Artifacts:**
- [evaluation/components/configure_a_lane/impls/qar_config.py](../../evaluation/components/configure_a_lane/impls/qar_config.py)

**Solution id:** [verify-system-integrity](#verify-system-integrity) (Verify system integrity)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.

### verify-system-integrity:cli

<!-- esoi-base: name=1ecac37d description=20c053dc advantages=1e9daf58 disadvantages=f72e24aa artifacts=eec1ba8b solution_id=584f0427 uses_solution_ids=61eb08a5 -->

**Name:** Command Dispatcher

**Description:** The entry point builds the parser, routes each subcommand to its handler and converts outcomes into exit codes. Store commands and Quest commands are delegated to their own modules so the dispatcher stays a thin router.

**Advantages:** One entry point gives a consistent exit-code contract across all subcommands.

**Disadvantages:** It also hosts interactive surfaces that are not scored, so a regression there is not caught by the offline cases.

**Artifacts:**
- [quest_ai_runner/consciousness/terminal/cli.py](../consciousness/terminal/cli.py)

**Solution id:** [verify-system-integrity](#verify-system-integrity) (Verify system integrity)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.

### verify-system-integrity:cli_parser

<!-- esoi-base: name=e178c0b0 description=3c036b08 advantages=15ea7eb5 disadvantages=dfb55361 artifacts=523af0ed solution_id=584f0427 uses_solution_ids=61eb08a5 -->

**Name:** Declarative Argument Tree

**Description:** Defines the whole argparse tree for every subcommand in one place, with help text and flag definitions, so parsing and usage errors come from the parser itself.

**Advantages:** Help and refusal behaviour for unknown commands and flags is uniform and cheap to test.

**Disadvantages:** Behaviour that depends on cross-flag rules lives in handlers, not here, so the parser alone does not guarantee valid combinations.

**Artifacts:**
- [quest_ai_runner/consciousness/terminal/cli_parser.py](../consciousness/terminal/cli_parser.py)

**Solution id:** [verify-system-integrity](#verify-system-integrity) (Verify system integrity)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.

### verify-system-integrity:cli_quest

<!-- esoi-base: name=7754e287 description=211e9492 advantages=c3113542 disadvantages=7cc1f87a artifacts=7ae09d01 solution_id=584f0427 uses_solution_ids=61eb08a5 -->

**Name:** Quest API Subcommands

**Description:** Implements the generic quest command, send, reconcile-plan, create-goal and folder sync by introspecting the Quest client's methods, refusing write methods unless a write flag is given, and parsing keyword pairs as JSON when possible.

**Advantages:** A new client method becomes callable from the shell without new CLI code, with a safe read-only default.

**Disadvantages:** Introspection means the help text is only as good as the client docstrings, and a pair value that happens to parse as JSON is not passed as a string.

**Artifacts:**
- [quest_ai_runner/consciousness/terminal/cli_quest.py](../consciousness/terminal/cli_quest.py)

**Solution id:** [verify-system-integrity](#verify-system-integrity) (Verify system integrity)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.

### verify-system-integrity:store_cli

<!-- esoi-base: name=ae8a56ef description=812f319a advantages=6e00d09f disadvantages=66dc069d artifacts=f08a5b13 solution_id=584f0427 uses_solution_ids=61eb08a5 -->

**Name:** Card-Store Maintenance Commands

**Description:** Provides the context subcommands for moving a store root, migrating imports, merging stores, showing info and uploading a local store, all as a dry run unless an apply flag is given, and none of them embeds anything.

**Advantages:** Dry-run by default protects stores from accidental change and shows what would happen.

**Disadvantages:** Operations on real stores and vector points are hard to simulate fully, so most of the risk is covered only on a scratch folder.

**Artifacts:**
- [quest_ai_runner/intelligence/subconscious/cards_from_files/store_cli.py](../intelligence/subconscious/cards_from_files/store_cli.py)

**Solution id:** [verify-system-integrity](#verify-system-integrity) (Verify system integrity)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.

### verify-system-integrity:__main__

<!-- esoi-base: name=c97e6d76 description=6c928bbc advantages=d688b307 disadvantages=521416c2 artifacts=599401ee solution_id=584f0427 uses_solution_ids=61eb08a5 -->

**Name:** Tool Catalog Shell Entry

**Description:** Lets a deep run's shell list, show and call the same tools the brain uses in process, rebuilding the catalog from the lane's environment and accepting arguments as keyword pairs or one JSON object, with keyword pairs winning.

**Advantages:** A shell can use the same tools as the brain with no second implementation, and custom tools appear automatically.

**Disadvantages:** Argument typing by JSON guessing can surprise a caller, and a call acts for real when the tool does.

**Artifacts:**
- [quest_ai_runner/consciousness/terminal/__main__.py](../consciousness/terminal/__main__.py)

**Solution id:** [verify-system-integrity](#verify-system-integrity) (Verify system integrity)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.

### verify-system-integrity:qar_main

<!-- esoi-base: name=ef29e904 description=ffc2ea1c advantages=22429110 disadvantages=2a47a7d4 artifacts=9b05f69c solution_id=584f0427 uses_solution_ids=61eb08a5 -->

**Name:** Real-Entry-Point Evaluation Arm

**Description:** Calls the live main functions in process with a scrubbed environment and a scratch folder, capturing output and exit code, and fakes nothing. It is the measured arm for the command-line surface.

**Advantages:** Tests the actual entry points end to end without a subprocess, so it is fast and offline. Selected because: pyproject console script quest-ai-runner and python -m quest_ai_runner tools

**Disadvantages:** In-process calls do not cover the console-script wrapper or terminal behaviour, and interactive modes are out of reach.

**Artifacts:**
- [evaluation/components/operate_from_a_terminal/impls/qar_main.py](../../evaluation/components/operate_from_a_terminal/impls/qar_main.py)

**Solution id:** [verify-system-integrity](#verify-system-integrity) (Verify system integrity)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.

### verify-system-integrity:README.md

<!-- esoi-base: name=e4d29057 description=4a294787 advantages=421df863 disadvantages=b486382d artifacts=0b5ca119 solution_id=584f0427 -->

**Name:** Documentation Index

**Description:** The index document that groups tutorials, guides and references and links every other document, so a reader or an AI starts in one place and every document is reachable.

**Advantages:** A single entry point makes orphan detection simple and onboarding quick.

**Disadvantages:** Needs manual upkeep, and a linked document may still be unclear or outdated.

**Artifacts:**
- [docs/README.md](../../docs/README.md)

**Solution id:** [verify-system-integrity](#verify-system-integrity) (Verify system integrity)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### verify-system-integrity:shipped_docs

<!-- esoi-base: name=3adc3d89 description=7ec3e95a advantages=86d24f5a disadvantages=54d568c9 artifacts=9c3d305f solution_id=584f0427 uses_solution_ids=61eb08a5 -->

**Name:** Shipped-Documents Evaluation Arm

**Description:** Resolves relative links on disk, counts em dashes, reads the index and the generated configuration reference, and consults the live package for its public names and real subcommands to confirm each is documented. Backed at run time by the arm README.md (the shipped docs folder, docs/README.md); this arm measures it and stays selected as the measured one.

**Advantages:** Checks the docs as shipped against the live code, with zero model calls. Selected because: docs/README.md (the index), docs/reference/configuration.md (generated), README.md

**Disadvantages:** Checks presence and form, not whether a description is accurate or helpful.

**Artifacts:**
- [evaluation/components/explain_qar/impls/shipped_docs.py](../../evaluation/components/explain_qar/impls/shipped_docs.py)

**Solution id:** [verify-system-integrity](#verify-system-integrity) (Verify system integrity)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.

### verify-system-integrity:rules_only

<!-- esoi-base: name=5fde45af description=69d90f82 advantages=5f46e548 disadvantages=d9f1abec solution_id=584f0427 -->

**Name:** Rules Only, No Model Call (Floor, Proposed)

**Description:** Proposed. Classification is by command shape and the acknowledgement is a fixed line.

**Advantages:** No cost, instant.

**Disadvantages:** Fails on free-form asks; not built.

**Solution id:** [verify-system-integrity](#verify-system-integrity) (Verify system integrity)

> Not filled in (add a line such as `**Artifacts:** text` to fill one): Artifacts, Sub intent, Uses solution ids.

### verify-system-integrity:conftest

<!-- esoi-base: name=3c8e1b88 description=f6145282 advantages=15b1a902 disadvantages=d7300ab0 artifacts=e52e4ddd solution_id=584f0427 uses_solution_ids=61eb08a5 -->

**Name:** Offline Suite Configuration

**Description:** Keeps the test suite offline by configuring collection and fixtures.

**Advantages:** No test reaches a network or a model by accident.

**Disadvantages:** A missing fixture only fails at setup, and collection says nothing about whether a test passes.

**Artifacts:**
- [tests/conftest.py](../../tests/conftest.py)

**Solution id:** [verify-system-integrity](#verify-system-integrity) (Verify system integrity)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.

### verify-system-integrity:collect_by_file

<!-- esoi-base: name=230a8510 description=56fb5691 advantages=6df79b02 disadvantages=2305ed12 artifacts=2cb0c79a solution_id=584f0427 uses_solution_ids=61eb08a5 -->

**Name:** Collection Check by Test File

**Description:** . Backed at run time by the arm conftest (tests/conftest.py, which keeps the suite offline); this arm measures it and stays selected as the measured one.

**Advantages:** Selected because: CLAUDE.md pre-commit rule: run only the tests your change touches; this collection check is the cheap whole-suite gate

**Disadvantages:** Collection proves tests import and parametrise, not that they pass or stay offline.

**Artifacts:**
- [evaluation/components/verify_offline/impls/collect_by_file.py](../../evaluation/components/verify_offline/impls/collect_by_file.py)

**Solution id:** [verify-system-integrity](#verify-system-integrity) (Verify system integrity)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.

### verify-system-integrity:live_scanner

<!-- esoi-base: name=27b9d83b description=69cc7761 advantages=fc58afe5 disadvantages=d50170fb artifacts=46d290e3 solution_id=584f0427 uses_solution_ids=61eb08a5 -->

**Name:** Planted-Secret Evaluation Arm

**Description:** Runs the live scanner on text assembled from fragments (so the test file itself is clean), on groups of real repository files, and as a command in a throwaway git repository. No runtime arm in this repository backs it: the scanner is the hub's secret redaction, to which adapters/files_redaction.py adds only the Quest key shape; the evaluation arm stays selected.

**Advantages:** Proves both detection and silence on placeholders against the real scanner, without keeping real secrets anywhere. Selected because: `esoi hygiene` (CLAUDE.md pre-commit step 2, docs/how-to/public-hygiene.md)

**Disadvantages:** Planted cases only cover the shapes someone thought to add.

**Artifacts:**
- [evaluation/components/keep_secrets_out/impls/live_scanner.py](../../evaluation/components/keep_secrets_out/impls/live_scanner.py)

**Solution id:** [verify-system-integrity](#verify-system-integrity) (Verify system integrity)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.

### verify-system-integrity:tag_list_with_check

<!-- esoi-base: name=86ef73e2 description=0adca55b advantages=2635b63d disadvantages=9f5a47fc artifacts=fea28dc4 solution_id=584f0427 uses_solution_ids=61eb08a5 -->

**Name:** Problem-Linked Tag List with a Check Rule and a Lookup

**Description:** esoi/tags.csv holds each tag with a one-sentence meaning and the problems it mitigates (problem_ids); solutions carry tags in their tags column; the QAR rule Q1 in scripts/esoi_tags.py (registered by the plugin scripts/esoi_rules.py) fails a tag outside the list, a listed tag with no meaning, with no linked problem or with a linked id that is not a problem record, and a tag used by no solution or by every solution, and prints a note for a tag on one solution. tags_of and solutions_sharing (and the script run as a command) read a solution's tags as its column plus its problem_ids.

**Advantages:** One list as the source of truth; every tag's risk is a problem record that can be read, linked and solved; the lookup uses the links that already exist, so problem ids are never copied.

**Disadvantages:** The rule cannot judge whether a tag mitigates its risk or whether a link already identifies the same solutions; that rests on the back-fill procedure and, later, on the metric. R1 to R4 are recorded in this project, not yet in the library that owns them.

**Artifacts:**
- [scripts/esoi_tags.py](../../scripts/esoi_tags.py)

**Solution id:** [verify-system-integrity](#verify-system-integrity) (Verify system integrity)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.

## Metrics

### Metric for Judge the assistant by a person's whole day (QME1)

<!-- esoi-base: purpose=0cb48b63 cascading_conditionals=b3d6c2b5 formula=6fe32c5e cascading_conditionals_when=1870366a solution_ids=bb6b8d80 measuring_solution_ids=f643791d ideal_ids=4b361c2b command=8ff211d9 parent_metric_ids=535fc9fb -->

**Metric id:** QME1 · **Measures:** [quest-self](../SPECS.md#quest-self)

**Formula:** [(measurement-harness, 0.25), (judge-response-quality, 0.25), (resource-metering, 0.25), (when-metrics-are-run, 0.25)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](measuring_methods/SPECS.md#measurement-harness))
> - **Judge response quality** ([judge-response-quality](../intelligence/critical_thinking/SPECS.md#judge-response-quality))
> - **resource-metering** ([resource-metering](measuring_methods/SPECS.md#resource-metering))
> - **when-metrics-are-run** ([when-metrics-are-run](measuring_methods/SPECS.md#when-metrics-are-run))

**Purpose:** share of realistic chat turns that pass their rubric (grounded facts, right handling, exact changes), and cost per passing turn. Read from the metric of answer-a-turn.

**Cascading conditionals [human]:**
- idea [kind=idea | scale=default | tier=1]
  - **When:** a new alternative is described: rate its description on the five questions of the scale before it is built
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When:** the reference_replies no-model floor arm of chat_quality runs the whole case set with no model call, validating the cases and scorer before any model is paid for
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When:** a single real case runs end to end and is hand-read
- private [sample=full | real=yes | gate=all-pass | tier=4]
  - **When:** the private poorly-answered set is present (QAR_PRIVATE_POOR_ANSWERS_DATASET names its file or folder): its cases join the same chat_quality run as a case source at the poor_answers share set in esoi.toml under balance.chat_quality (one balanced number and not a stage with its own pass test) and when it is absent no case is added and nothing fails
- live [sample=full | real=yes | gate=all-pass | max-age-days=90 | tier=5]
  - **When:** the 100 breadth cases (evaluation/components/chat_quality/datasets/breadth.json, run with --only 'BRD-*') all pass on current code: they cover every kind of request a person brings to Quest (each kind and the reason for its share is in the file's coverage list), common kinds hold more cases, and a question about Quest or a quick operation must also answer within its time limit. A failing case is fixed at its cause and rerun alone before the whole set is run

**Solution ids:**
- [quest-self](../SPECS.md#quest-self) (Judge the assistant by a person's whole day)

**Measuring solution ids:**
- [measurement-harness](measuring_methods/SPECS.md#measurement-harness)
- [judge-response-quality](../intelligence/critical_thinking/SPECS.md#judge-response-quality) (Judge response quality)
- [resource-metering](measuring_methods/SPECS.md#resource-metering)
- [when-metrics-are-run](measuring_methods/SPECS.md#when-metrics-are-run)

**Ideal ids:**
- [QI2](../body/SPECS.md#qi2) (Personally Grounded Help)

**Command:** esoi run chat_quality --impl dev_quest_chat --sample 10 --max-calls 300

**Parent metric ids:**
- [metric-qar-overall](#metric-for-judge-the-assistant-by-a-persons-whole-day-qar-overall)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Expiration, Parameters.

### Metric for Judge the assistant by a person's whole day (QME2)

<!-- esoi-base: purpose=96ad5732 formula=0099c5fa solution_ids=bb6b8d80 measuring_solution_ids=554efb0d ideal_ids=da3d8476 parent_metric_ids=535fc9fb -->

**Metric id:** QME2 · **Measures:** [quest-self](../SPECS.md#quest-self)

**Formula:** [(measurement-harness, 1)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](measuring_methods/SPECS.md#measurement-harness))

**Purpose:** share of queued tasks that meet their written goal without human rework, and cost per task. Read from the metrics of run-queued-tasks and run-deep-work.

**Cascading conditionals:**

**Solution ids:**
- [quest-self](../SPECS.md#quest-self) (Judge the assistant by a person's whole day)

**Measuring solution ids:**
- [measurement-harness](measuring_methods/SPECS.md#measurement-harness)

**Ideal ids:**
- [ideal-moves-me-forward](../consciousness/SPECS.md#ideal-moves-me-forward) (Moves Me Forward Without Nagging)

**Parent metric ids:**
- [metric-qar-overall](#metric-for-judge-the-assistant-by-a-persons-whole-day-qar-overall)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Expiration, Parameters, Command.

### Metric for Judge the assistant by a person's whole day (QME3)

<!-- esoi-base: purpose=d2ab1e7d formula=0099c5fa solution_ids=bb6b8d80 measuring_solution_ids=554efb0d ideal_ids=5d98769f parent_metric_ids=535fc9fb -->

**Metric id:** QME3 · **Measures:** [quest-self](../SPECS.md#quest-self)

**Formula:** [(measurement-harness, 1)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](measuring_methods/SPECS.md#measurement-harness))

**Purpose:** unrequested writes, missing requested writes, and human-only steps taken without a person. Read from the metrics of operate-a-quest, escalate-to-a-human and answer-a-turn.

**Cascading conditionals:**

**Solution ids:**
- [quest-self](../SPECS.md#quest-self) (Judge the assistant by a person's whole day)

**Measuring solution ids:**
- [measurement-harness](measuring_methods/SPECS.md#measurement-harness)

**Ideal ids:**
- [QI3](../consciousness/SPECS.md#qi3) (Trusted Autonomy)

**Parent metric ids:**
- [metric-qar-overall](#metric-for-judge-the-assistant-by-a-persons-whole-day-qar-overall)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Expiration, Parameters, Command.

### Metric for Judge the assistant by a person's whole day (QME4)

<!-- esoi-base: purpose=cc9e1c02 formula=0099c5fa solution_ids=bb6b8d80 measuring_solution_ids=554efb0d ideal_ids=4b361c2b parent_metric_ids=535fc9fb -->

**Metric id:** QME4 · **Measures:** [quest-self](../SPECS.md#quest-self)

**Formula:** [(measurement-harness, 1)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](measuring_methods/SPECS.md#measurement-harness))

**Purpose:** items from another user, team or quest reaching a prompt or store

**Cascading conditionals:**

**Solution ids:**
- [quest-self](../SPECS.md#quest-self) (Judge the assistant by a person's whole day)

**Measuring solution ids:**
- [measurement-harness](measuring_methods/SPECS.md#measurement-harness)

**Ideal ids:**
- [QI2](../body/SPECS.md#qi2) (Personally Grounded Help)

**Parent metric ids:**
- [metric-qar-overall](#metric-for-judge-the-assistant-by-a-persons-whole-day-qar-overall)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Expiration, Parameters, Command.

### Metric for Judge the assistant by a person's whole day (QME5)

<!-- esoi-base: purpose=dd3e8c68 formula=0099c5fa solution_ids=bb6b8d80 measuring_solution_ids=554efb0d ideal_ids=34c09ad5 parent_metric_ids=535fc9fb -->

**Metric id:** QME5 · **Measures:** [quest-self](../SPECS.md#quest-self)

**Formula:** [(measurement-harness, 1)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](measuring_methods/SPECS.md#measurement-harness))

**Purpose:** glue each consumer writes, and engine code copied into a consumer. Read from the consumer check (esoi consumer check).

**Cascading conditionals:**

**Solution ids:**
- [quest-self](../SPECS.md#quest-self) (Judge the assistant by a person's whole day)

**Measuring solution ids:**
- [measurement-harness](measuring_methods/SPECS.md#measurement-harness)

**Ideal ids:**
- [QI4](../SPECS.md#qi4) (Same Assistant Everywhere)

**Parent metric ids:**
- [metric-qar-overall](#metric-for-judge-the-assistant-by-a-persons-whole-day-qar-overall)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Expiration, Parameters, Command.

### Metric for Judge the assistant by a person's whole day (QME6)

<!-- esoi-base: purpose=b3e829d5 formula=0099c5fa solution_ids=bb6b8d80 measuring_solution_ids=554efb0d parent_metric_ids=535fc9fb -->

**Metric id:** QME6 · **Measures:** [quest-self](../SPECS.md#quest-self)

**Formula:** [(measurement-harness, 1)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](measuring_methods/SPECS.md#measurement-harness))

**Purpose:** share of QAR's solutions with a current measured result whose selection follows it. Read from the structure check and the leaderboard (esoi check, esoi leaderboard).

**Cascading conditionals:**

**Solution ids:**
- [quest-self](../SPECS.md#quest-self) (Judge the assistant by a person's whole day)

**Measuring solution ids:**
- [measurement-harness](measuring_methods/SPECS.md#measurement-harness)

**Parent metric ids:**
- [metric-qar-overall](#metric-for-judge-the-assistant-by-a-persons-whole-day-qar-overall)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Expiration, Parameters, Ideal ids, Command.

### Metric for Judge the assistant by a person's whole day (qar-overall)

<!-- esoi-base: purpose=2bdfe459 cascading_conditionals=1f7bce4a formula=0099c5fa cascading_conditionals_when=f6851a9e solution_ids=bb6b8d80 measuring_solution_ids=554efb0d ideal_ids=a0fe7857 command=8e1d6027 -->

**Metric id:** metric-qar-overall · **Measures:** [quest-self](../SPECS.md#quest-self)

**Formula:** [(measurement-harness, 1)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](measuring_methods/SPECS.md#measurement-harness))

**Purpose:** Per tier: the headline (the weighted value over the measured weight only), the floor (unmeasured counted as zero), the ceiling (unmeasured counted as one) and the measured share of the weight; per sub-metric its value, tier, and the date, commit and cost of each arm's last row; and what is not measured, with the command and estimated cost that would measure it, all printed by the command. The results row counts the sub-metrics measured on current rows and at or above the bar in esoi.toml. Re-run it after any results change: it costs nothing.

**Cascading conditionals:**
- idea [kind=idea | scale=default | tier=1]
  - **When:** a new alternative is described: rate its description on the five questions of the scale before it is built
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When:** the recorded_rows offline arm of qar_overall runs the whole case set with no model call
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When:** a single real case runs end to end and is hand-read
- private [sample=full | real=yes | gate=all-pass | tier=4]
  - **When:** the private poorly-answered set is present (QAR_PRIVATE_POOR_ANSWERS_DATASET names its file or folder): its cases are a case source of the chat arm of QME1 which reads that arm's pass rate with the source at the poor_answers share set in esoi.toml under balance.chat_quality (overall stays one number and the set adds no stage of its own with a pass test) and when it is absent QME1 reads the dataset cases alone

**Solution ids:**
- [quest-self](../SPECS.md#quest-self) (Judge the assistant by a person's whole day)

**Measuring solution ids:**
- [measurement-harness](measuring_methods/SPECS.md#measurement-harness)

**Ideal ids:**
- [ideal-moves-me-forward](../consciousness/SPECS.md#ideal-moves-me-forward) (Moves Me Forward Without Nagging)
- [QI2](../body/SPECS.md#qi2) (Personally Grounded Help)
- [QI3](../consciousness/SPECS.md#qi3) (Trusted Autonomy)
- [QI4](../SPECS.md#qi4) (Same Assistant Everywhere)

**Command:** esoi run qar_overall --impl recorded_rows

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Expiration, Parameters, Parent metric ids.

### Metric for Send model calls through one path (justified-model-spend)

<!-- esoi-base: purpose=612a6753 cascading_conditionals=4a64665a formula=e0a0b722 cascading_conditionals_when=f5bd3c2f solution_ids=b6c95c58 measuring_solution_ids=e79d7745 command=a5f2898a parent_metric_ids=8ee2aef7 -->

**Metric id:** metric-justified-model-spend · **Measures:** [send-model-calls-through-one-path](../world/SPECS.md#send-model-calls-through-one-path)

**Formula:** [(measurement-harness, 0.5), (resource-metering, 0.5)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](measuring_methods/SPECS.md#measurement-harness))
> - **resource-metering** ([resource-metering](measuring_methods/SPECS.md#resource-metering))

**Purpose:** Per prompt and in total, with the commit and the cases hash; one row per run. NOT BUILT: unmeasured until its arm exists. Cannot see: Not built: no ablation arm, command or row exists, and spend-weighted value is not computed. Rows from eval traces are not production data and are labelled so; a budget set from a weak owner metric inherits its weakness. NOT BUILT: unmeasured until its arm exists.

**Cascading conditionals:**
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When:** the spec_registry_ablation offline arm of justified_model_spend runs the whole case set with no model call

**Solution ids:**
- [send-model-calls-through-one-path](../world/SPECS.md#send-model-calls-through-one-path) (Send model calls through one path)

**Measuring solution ids:**
- [measurement-harness](measuring_methods/SPECS.md#measurement-harness)
- [resource-metering](measuring_methods/SPECS.md#resource-metering)

**Command:** esoi run justified_model_spend --impl spec_registry_ablation

**Parent metric ids:**
- [metric-call-a-model](../../esoi/SPECS.md#metric-for-call-a-vendors-model)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Expiration, Parameters, Ideal ids.

### Metric for Send model calls through one path (QME8)

<!-- esoi-base: purpose=b93a4520 cascading_conditionals=4a64665a formula=0099c5fa cascading_conditionals_when=f5bd3c2f solution_ids=b6c95c58 measuring_solution_ids=554efb0d command=a5f2898a parent_metric_ids=b8cca558 -->

**Metric id:** QME8 · **Measures:** [send-model-calls-through-one-path](../world/SPECS.md#send-model-calls-through-one-path)

**Formula:** [(measurement-harness, 1)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](measuring_methods/SPECS.md#measurement-harness))

**Purpose:** share of average model spend that is justified: registered, measured by its owner metric, better than its ablation and inside its own budget. Read from metric-justified-model-spend; NOT BUILT, so it keeps its weight unmeasured. Cannot see: NOT BUILT, so it keeps its weight unmeasured.

**Cascading conditionals:**
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When:** the spec_registry_ablation offline arm of justified_model_spend runs the whole case set with no model call

**Solution ids:**
- [send-model-calls-through-one-path](../world/SPECS.md#send-model-calls-through-one-path) (Send model calls through one path)

**Measuring solution ids:**
- [measurement-harness](measuring_methods/SPECS.md#measurement-harness)

**Command:** esoi run justified_model_spend --impl spec_registry_ablation

**Parent metric ids:**
- [metric-justified-model-spend](#metric-for-send-model-calls-through-one-path-justified-model-spend)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Expiration, Parameters, Ideal ids.

### Metric for Send model calls through one path (track-usage-and-cost)

<!-- esoi-base: purpose=12969962 cascading_conditionals=4a64665a formula=99ce181c cascading_conditionals_when=2455ca51 solution_ids=b6c95c58 measuring_solution_ids=ef3edf3e command=87a5d67e parent_metric_ids=8ee2aef7 -->

**Metric id:** metric-track-usage-and-cost · **Measures:** [send-model-calls-through-one-path](../world/SPECS.md#send-model-calls-through-one-path)

**Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](measuring_methods/SPECS.md#measurement-harness))
> - **scripted-check** ([scripted-check](measuring_methods/SPECS.md#scripted-check))

**Purpose:** The pass rate, passed cases out of cases run, of the live implementation on the rule's cases, recorded as a row of the results file pinned to the commit and the cases hash; a rule holds or does not, so the implementations are never ranked and a deliberately broken baseline must fail the same cases. Cannot see: Prices are a hand-kept snapshot of list prices (input tokens only), so a provider price change is not noticed until the table is edited.

**Cascading conditionals:**
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When:** the qar_usage offline arm of track_usage_and_cost runs the whole case set with no model call

**Solution ids:**
- [send-model-calls-through-one-path](../world/SPECS.md#send-model-calls-through-one-path) (Send model calls through one path)

**Measuring solution ids:**
- [measurement-harness](measuring_methods/SPECS.md#measurement-harness)
- [scripted-check](measuring_methods/SPECS.md#scripted-check)

**Command:** esoi run track_usage_and_cost --impl qar_usage

**Parent metric ids:**
- [metric-call-a-model](../../esoi/SPECS.md#metric-for-call-a-vendors-model)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Expiration, Parameters, Ideal ids.

### Metric for Verify system integrity (specification-quality)

<!-- esoi-base: purpose=0129403c cascading_conditionals=6a1b5b28 formula=da1a853f expiration=a42bf60b cascading_conditionals_instruction=04487549 cascading_conditionals_rating=a4aeebff cascading_conditionals_pass=b7886a2f cascading_conditionals_when=0953d3a2 solution_ids=584f0427 measuring_solution_ids=2499e514 command=375b9f42 -->

**Metric id:** metric-specification-quality · **Measures:** [verify-system-integrity](#verify-system-integrity)

**Formula:** [(measure-measurement-quality, 0.5), (second-reading, 0.5)]

> **Measured by:**
>
> - **measure-measurement-quality** ([measure-measurement-quality](measuring_methods/SPECS.md#measure-measurement-quality))
> - **second-reading** ([second-reading](measuring_methods/SPECS.md#second-reading))

**Purpose:** The weighted average of the three ratings (half precision, half efficiency and clarity). Cannot see: It judges words against the owner's stated meaning, so an intent that is mistaken but clearly stated passes. Requires a blind rater to be objective, which may be costly. A rating is a judgement, so two raters can differ.

**Cascading conditionals:**
- self-rating [kind=idea | scale=specification-quality | tier=1 | by=either]
  - **Instruction:** The writer rates the specification on the specification quality scale, with no blind rater. A whole intent is rated the same way, as all the specifications directly in the intent container; this is the most important measurement.
  - **Pass:** Sound or Full in all three areas.
  - **When:** Each time a specification is written or changed.
- review [kind=idea | scale=specification-quality | tier=2 | by=either]
  - **Instruction:** A rater that did not write the specification rates it blind on the same scale, representing the intent owner's perspective: The rater is given the intent owner's previous feedback, which the knowledge of the relevant solutions holds, and context about the intent owner where possible.
  - **Pass:** Sound or Full in all three areas.
  - **When:** Only when improving the specification is the current task, or the specification is worth it as a foundation for other work expected.
- trial [sample=full | real=yes | gate=all-pass | tier=3 | by=either]
  - **Instruction:** For the set of specifications being measured, a delegate intent owner is told to apply their understanding of them. The intent owner (AI or human) rates how well it matches how they would apply the specifications. Every correction improves the specification that allowed the mistake before it is applied to the work, so the specifications continually improve.
  - **Rating:** On the metric's scale, how closely a delegate intent owner's application of the specifications matches how the intent owner would apply them. Full: The owner would change nothing. Sound: The owner would change only what is unlikely to affect the outcome. Partial: The owner corrects something likely to affect the outcome. Slight: The owner corrects most of it. Absent: The delegate acted against what the owner meant. The human intent owner's rating most often comes implicitly: Each correction they give to a delegate's work on the intent is translated into a rating of the specifications that work rested on. Where there is no human feedback, an AI intent owner rates instead, from the parent intent's perspective; the highest intent's perspective has the highest priority, and AI can simulate it. A human's rating overrides an AI's.
  - **Pass:** Sound or Full.
  - **When:** Whenever a delegate works from the specifications. No separate run is needed: The work is the trial.
- confirmation [sample=full | real=yes | tier=final | by=human]
  - **Instruction:** Human intent owner ratings with optional feedback, or direct confirmation, in which case their words or the prompt they were given is used to translate the confirmation into the rating values. The human or a project-specific policy may also define a non-human intent owner delegate for confirmation.

**Expiration:** Per specification, when the language of its fields is changed.

**Solution ids:**
- [verify-system-integrity](#verify-system-integrity) (Verify system integrity)

**Measuring solution ids:**
- [measure-measurement-quality](measuring_methods/SPECS.md#measure-measurement-quality)
- [second-reading](measuring_methods/SPECS.md#second-reading)

**Command:** python3 ../ai-hub-of-hubs-structure/scripts/review_specifications.py . --by NAME SPEC_ID

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Parameters, Ideal ids, Parent metric ids.

### Metric for Judge the assistant by a person's whole day (quests-own-share)

<!-- esoi-base: purpose=6a707be4 cascading_conditionals=4a64665a formula=0099c5fa cascading_conditionals_when=46f777b1 solution_ids=bb6b8d80 measuring_solution_ids=554efb0d command=571e084d -->

**Metric id:** metric-quests-own-share · **Measures:** [quest-self](../SPECS.md#quest-self)

**Formula:** [(measurement-harness, 1)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](measuring_methods/SPECS.md#measurement-harness))

**Purpose:** The share of model calls and judgements kept here that name a Quest object, surface, permission or wording, read from the registry of call roles, and the count of general modules still kept here. Cannot see: A call is classified by a reader of its call site, so a classification can be wrong. A general capability with no model call is counted only as a module.

**Cascading conditionals:**
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When:** whenever a call is added, moved or reclassified: the registry is read with no model call

**Solution ids:**
- [quest-self](../SPECS.md#quest-self) (Judge the assistant by a person's whole day)

**Measuring solution ids:**
- [measurement-harness](measuring_methods/SPECS.md#measurement-harness)

**Command:** python3 -c "from quest_ai_runner.world.model_plumbing.model_tier_chooser.call_roles import call_audit; call_audit()"

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Expiration, Parameters, Ideal ids, Parent metric ids.
