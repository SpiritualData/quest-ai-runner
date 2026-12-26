# Specifications of integrity

**Integrity**
*Generated from the CSV files in this folder by `esoi check --write-docs` (or `esoi specs pages`). You may edit the fields below, here on GitHub or in an editor: write each field as `**Name**: text`, a list as bullets, a new specification as a `### new` heading with its fields under the kind it belongs to. A field written by a person carries `[human]` inside its bold name (generated; leave it as it is). Then run `esoi specs apply`, which writes your changes into the CSV files; `esoi check` reports a page with changes not yet applied. Lines that start with `>` are generated and are not read back.*

**Go to**: [Overview of this folder](README.md) · Parent intent: [Quest Self](../SPECS.md#self)

## Intent

### integrity

<!-- esoi-base: name=ad5ea6aa vision_statement=d84fcf7c opportunities=5344538f solution_coherence=2c0992ec implements=584f0427 uses_solution_ids=9c2f77d3 artifacts=3799d965 description=3205ce62 advantages=361cfb82 disadvantages=32827424 -->

**Name:** Integrity

**Vision statement:** Every part of the runner is a specified solution whose best implementation runs as the state of the art moves.

**Opportunities:** A repository that specifies every part as a solution with alternatives and a metric lets the best implementation run as models and tools change. That is a space beyond the engine the top intent describes: the structure check and the selector belong to the esoi library, but QAR measures whether its assistant behaves by the structure, scores how much of its wiring is configuration and not code, keeps its tests runnable offline and its public code free of secrets, and loads one configuration per lane.

**Solution coherence:** Integrity keeps every part of the runner a specified solution whose best implementation runs, so the package, its front door, its configuration and its offline checks stay one measured whole.

**Implements:** [verify-system-integrity](../SPECS.md#verify-system-integrity) (Verify system integrity)

**Uses solution ids:**
- [apply-changes-to-esoi-specifications](../../intelligence/critical_thinking/SPECS.md#apply-changes-to-esoi-specifications) (Apply changes to ESOI specifications)
- [judge-response-quality](../../intelligence/critical_thinking/SPECS.md#judge-response-quality) (Judge response quality)
- @hub-of-hubs/score-hub-connections
- @esoi/evolve-python-code

**Artifacts:**
- [quest_ai_runner/self/area_integrity.py](../area_integrity.py)

**Description:** QAR keeps its specifications as records under esoi and builds on the library's solutions to apply a project's structure: the application procedure, the structure check, the measurement harness and the implementation selector.

**Advantages:** No checker of QAR's own to maintain; every part is compared on the same cases and selected by its metric. Selected because: the evolvable-structure library already carries the machinery; QAR keeps only its records and configuration

**Disadvantages:** A dependency pinned by commit, and a runtime one because implementations are declared with its decorators; a rule or format change in the library needs a migration here; offline arms only unless a paid arm is run by decision.

> Not filled in (add a line such as `**Solution diagram:** text` to fill one): Solution diagram, Definitions.

> **Definitions inherited from the intents above** (generated)
>
> - **Hub** ([defined in Quest AI Runner](../../../esoi/SPECS.md#quest-ai-runner)): The AI Hub of Hubs, the shared library that does the thinking any product could use: choosing what to read, planning, calling AI models, checking the work and learning from corrections.
> - **Quest** ([defined in Quest AI Runner](../../../esoi/SPECS.md#quest-ai-runner)): The app where a person keeps what they are working toward, with its goals, habits, notes and tasks.
> - **A quest** ([defined in Quest AI Runner](../../../esoi/SPECS.md#quest-ai-runner)): One thing a person is working toward in Quest, with everything recorded about it.
> - **Representative** ([defined in Quest AI Runner](../../../esoi/SPECS.md#quest-ai-runner)): The AI character that answers for a person or a team in Quest.

## Problems

None yet.

## Ideals

None yet.

## Solutions

None yet.

## Metrics

### Metric for Apply ESOI in a run (behave-by-esoi)

<!-- esoi-base: purpose=089605f4 cascading_conditionals=59985653 formula=30e66cd8 cascading_conditionals_when=a6f3ca17 solution_ids=cddc0e40 measuring_solution_ids=4dbd4314 command=1394ed07 parent_metric_ids=7c5fcde7 -->

**Metric id:** metric-behave-by-esoi · **Measures:** [run-applies-esoi](../../intelligence/critical_thinking/SPECS.md#run-applies-esoi)

**Formula:** [(measurement-harness, 0.3333), (judge-response-quality, 0.3333), (second-reading, 0.3333)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](../measuring_methods/SPECS.md#measurement-harness))
> - **Judge response quality** ([judge-response-quality](../../intelligence/critical_thinking/SPECS.md#judge-response-quality))
> - **second-reading** ([second-reading](../measuring_methods/SPECS.md#second-reading))

**Purpose:** The pass rate, passed cases out of cases run, of each implementation on the same cases, with the recorded cost as the tie-break; each run is one row of the results file pinned to the commit and the cases hash, and the leaderboard compares rows only when the hash matches. Cannot see: This is a tie, not a win: the recorded rows are stratified samples at the cheapest tier and the same arms moved by several cases between two same-day recordings, so a lead of a few cases is inside the noise. The judge and the replies are the same small model, the in-situ arm has no tools (it scores the stated plan, not a diff from a real task), and calibration against the owner's verdicts is pending the owner's review of the cases.

**Cascading conditionals:**
- idea [kind=idea | scale=default | tier=1]
  - **When:** a new alternative is described: rate its description on the five questions of the scale before it is built
- offline [sample=full | real=no | gate=competitive | tier=2]
  - **When:** the reference_good no-model arm of esoi_behavior runs the whole case set with no model call, validating the cases and scorer before any model is paid for
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When:** a single real case runs end to end and is hand-read
- live [real=yes | max-age-days=90 | tier=4]
  - **When:** a person approved the spend under the metric run policy

**Solution ids:**
- [run-applies-esoi](../../intelligence/critical_thinking/SPECS.md#run-applies-esoi) (Apply ESOI in a run)

**Measuring solution ids:**
- [measurement-harness](../measuring_methods/SPECS.md#measurement-harness)
- [judge-response-quality](../../intelligence/critical_thinking/SPECS.md#judge-response-quality) (Judge response quality)
- [second-reading](../measuring_methods/SPECS.md#second-reading)

**Command:** esoi run esoi_behavior --impl insitu_standing_instructions

**Parent metric ids:**
- [QME7](../../../esoi/SPECS.md#metric-for-verify-system-integrity-qme7)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Expiration, Parameters, Ideal ids.

### Metric for Judge response quality (judge-esoi-behavior)

<!-- esoi-base: purpose=c10d5ab7 cascading_conditionals=59985653 formula=35a8bd62 cascading_conditionals_when=7cc894f6 solution_ids=20157bc7 measuring_solution_ids=edcdd6aa command=fed1841d parent_metric_ids=7c5fcde7 -->

**Metric id:** metric-judge-esoi-behavior · **Measures:** [judge-response-quality](../../intelligence/critical_thinking/SPECS.md#judge-response-quality)

**Formula:** [(measurement-harness, 0.3333), (labelled-answer-check, 0.3333), (second-reading, 0.3333)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](../measuring_methods/SPECS.md#measurement-harness))
> - **labelled-answer-check** ([labelled-answer-check](../measuring_methods/SPECS.md#labelled-answer-check))
> - **second-reading** ([second-reading](../measuring_methods/SPECS.md#second-reading))

**Purpose:** The pass rate, passed cases out of cases run, of each implementation on the same cases, with the recorded cost as the tie-break; each run is one row of the results file pinned to the commit and the cases hash, and the leaderboard compares rows only when the hash matches. Cannot see: The labels come from the case author, who also wrote the regex checks, so agreement shows the judge is not broken, not that it matches the owner's reading.

**Cascading conditionals:**
- idea [kind=idea | scale=default | tier=1]
  - **When:** a new alternative is described: rate its description on the five questions of the scale before it is built
- offline [sample=full | real=no | gate=competitive | tier=2]
  - **When:** the regex_only no-model arm of esoi_judge runs the whole case set with no model call, validating the cases and scorer before any model is paid for
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When:** a single real case runs end to end and is hand-read
- live [real=yes | max-age-days=90 | tier=4]
  - **When:** a person approved the spend under the metric run policy

**Solution ids:**
- [judge-response-quality](../../intelligence/critical_thinking/SPECS.md#judge-response-quality) (Judge response quality)

**Measuring solution ids:**
- [measurement-harness](../measuring_methods/SPECS.md#measurement-harness)
- [labelled-answer-check](../measuring_methods/SPECS.md#labelled-answer-check)
- [second-reading](../measuring_methods/SPECS.md#second-reading)

**Command:** esoi run esoi_judge --impl model_judge

**Parent metric ids:**
- [QME7](../../../esoi/SPECS.md#metric-for-verify-system-integrity-qme7)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Expiration, Parameters, Ideal ids.

### Metric for Verify system integrity (verify-offline)

<!-- esoi-base: purpose=b5fff857 cascading_conditionals=2b4e5f28 formula=99ce181c cascading_conditionals_when=bea092d3 solution_ids=584f0427 measuring_solution_ids=ef3edf3e command=74c3de92 parent_metric_ids=7c5fcde7 -->

**Metric id:** metric-verify-offline · **Measures:** [verify-system-integrity](../SPECS.md#verify-system-integrity)

**Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](../measuring_methods/SPECS.md#measurement-harness))
> - **scripted-check** ([scripted-check](../measuring_methods/SPECS.md#scripted-check))

**Purpose:** Whether every test file collects offline, from the latest row of the results log. Cannot see: Collection proves tests import and parametrise, not that they pass or stay offline; a missing fixture only fails at setup.

**Cascading conditionals:**
- idea [kind=idea | scale=default | tier=1]
  - **When:** a new alternative is described: rate its description on the five questions of the scale before it is built
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When:** the collect_by_file offline arm of verify_offline runs the whole case set with no model call
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When:** a single real case runs end to end and is hand-read: esoi run verify_offline --impl collect_by_file --only OFF-001 --max-calls 0

**Solution ids:**
- [verify-system-integrity](../SPECS.md#verify-system-integrity) (Verify system integrity)

**Measuring solution ids:**
- [measurement-harness](../measuring_methods/SPECS.md#measurement-harness)
- [scripted-check](../measuring_methods/SPECS.md#scripted-check)

**Command:** esoi run verify_offline --impl collect_by_file

**Parent metric ids:**
- [QME7](../../../esoi/SPECS.md#metric-for-verify-system-integrity-qme7)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Expiration, Parameters, Ideal ids.

### Metric for Verify system integrity (keep-secrets-out)

<!-- esoi-base: purpose=0b8b0dd8 cascading_conditionals=2b4e5f28 formula=99ce181c cascading_conditionals_when=09d9a5c9 solution_ids=584f0427 measuring_solution_ids=ef3edf3e command=403782c7 parent_metric_ids=7c5fcde7 -->

**Metric id:** metric-keep-secrets-out · **Measures:** [verify-system-integrity](../SPECS.md#verify-system-integrity)

**Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](../measuring_methods/SPECS.md#measurement-harness))
> - **scripted-check** ([scripted-check](../measuring_methods/SPECS.md#scripted-check))

**Purpose:** The pass rate, passed cases out of cases run, of the live implementation on the rule's cases, recorded as a row of the results file pinned to the commit and the cases hash; a rule holds or does not, so the implementations are never ranked and a deliberately broken baseline must fail the same cases. Cannot see: The scan reads working files unless `esoi hygiene --history` is asked for, and knows only the secret shapes in the esoi hygiene scanner, so a vendor token with a new shape passes until the scanner gains a pattern and a planted case is added.

**Cascading conditionals:**
- idea [kind=idea | scale=default | tier=1]
  - **When:** a new alternative is described: rate its description on the five questions of the scale before it is built
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When:** the live_scanner offline arm of keep_secrets_out runs the whole case set with no model call
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When:** a single real case runs end to end and is hand-read: esoi run keep_secrets_out --impl live_scanner --only SEC-001 --max-calls 0

**Solution ids:**
- [verify-system-integrity](../SPECS.md#verify-system-integrity) (Verify system integrity)

**Measuring solution ids:**
- [measurement-harness](../measuring_methods/SPECS.md#measurement-harness)
- [scripted-check](../measuring_methods/SPECS.md#scripted-check)

**Command:** esoi run keep_secrets_out --impl live_scanner

**Parent metric ids:**
- [QME7](../../../esoi/SPECS.md#metric-for-verify-system-integrity-qme7)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Expiration, Parameters, Ideal ids.

### Metric for Verify system integrity (tag-solutions)

<!-- esoi-base: purpose=b83365eb cascading_conditionals=4a64665a formula=99ce181c cascading_conditionals_when=674e8a35 solution_ids=584f0427 measuring_solution_ids=ef3edf3e command=f7b03e4c parent_metric_ids=7c5fcde7 -->

**Metric id:** metric-tag-solutions · **Measures:** [verify-system-integrity](../SPECS.md#verify-system-integrity)

**Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](../measuring_methods/SPECS.md#measurement-harness))
> - **scripted-check** ([scripted-check](../measuring_methods/SPECS.md#scripted-check))

**Purpose:** Offline part: per case, the rule's problem lines and notes against the faults the case names, or the solutions the lookup returns; one row per run pinned to the commit and the cases hash, with no model call, and the deliberately broken baseline (esoi run tag_solutions --impl tag_solutions.broken.membership_only:build, run by hand because a metric command names arms under impls/ only) must fail. Planned part: per tag, the share of labelled requests where the right solution is missed without it, against the share with all tags. Cannot see: Planned and unmeasured until search-cards-and-specs and its labelled requests exist: whether each tag mitigates the problems it links, as the share of labelled requests where a solution that covers or constrains the change is missed with the tags and with each tag removed in turn; a tag whose removal misses nothing more is retired.

**Cascading conditionals:**
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When:** the tag_list_with_check offline arm of tag_solutions runs the whole case set with no model call

**Solution ids:**
- [verify-system-integrity](../SPECS.md#verify-system-integrity) (Verify system integrity)

**Measuring solution ids:**
- [measurement-harness](../measuring_methods/SPECS.md#measurement-harness)
- [scripted-check](../measuring_methods/SPECS.md#scripted-check)

**Command:** esoi run tag_solutions --impl tag_list_with_check

**Parent metric ids:**
- [QME7](../../../esoi/SPECS.md#metric-for-verify-system-integrity-qme7)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Expiration, Parameters, Ideal ids.
