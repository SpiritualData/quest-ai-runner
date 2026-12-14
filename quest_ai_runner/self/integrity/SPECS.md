# Specifications of integrity

**Integrity**
*Generated from the CSV files in this folder by `esoi check --write-docs` (or `esoi specs pages`). You may edit the fields below, here on GitHub or in an editor: write each field as `**Name**: text`, a list as bullets, a new specification as a `### new` heading with its fields under the kind it belongs to. A field written by a person carries `[human]` inside its bold name (generated; leave it as it is). Then run `esoi specs apply`, which writes your changes into the CSV files; `esoi check` reports a page with changes not yet applied. Lines that start with `>` are generated and are not read back.*

**Go to**: [Overview of this folder](README.md) · Parent intent: [Quest Self](../SPECS.md#self)

## Intent

### integrity

<!-- esoi-base: name=ad5ea6aa vision_statement=d84fcf7c implements=8509050a opportunities=5344538f uses_solution_ids=fa28c271 artifacts=3799d965 description=3205ce62 advantages=361cfb82 disadvantages=32827424 solution_coherence=2c0992ec -->

**Name**: Integrity

**Vision statement**: Every part of the runner is a specified solution whose best implementation runs as the state of the art moves.

**Implements**: [system-integrity](../SPECS.md#system-integrity) (Integrity)

**Opportunities**: A repository that specifies every part as a solution with alternatives and a metric lets the best implementation run as models and tools change. That is a space beyond the engine the top intent describes: the structure check and the selector belong to the esoi library, but QAR measures whether its assistant behaves by the structure, scores how much of its wiring is configuration and not code, keeps its tests runnable offline and its public code free of secrets, and loads one configuration per lane.

**Uses solution ids**:
- [esoi-application](../../intelligence/critical_thinking/SPECS.md#esoi-application) (ESOI Application)
- [response-quality](../../intelligence/critical_thinking/SPECS.md#response-quality) (Response Quality)
- @hub-of-hubs/score-hub-connections

**Artifacts**:
- [quest_ai_runner/self/area_integrity.py](../area_integrity.py)

**Description**: QAR keeps its specifications as records under esoi and builds on the library's solutions to apply a project's structure: the application procedure, the structure check, the measurement harness and the implementation selector.

**Advantages**: No checker of QAR's own to maintain; every part is compared on the same cases and selected by its metric. Selected because: the evolvable-structure library already carries the machinery; QAR keeps only its records and configuration

**Disadvantages**: A dependency pinned by commit, and a runtime one because implementations are declared with its decorators; a rule or format change in the library needs a migration here; offline arms only unless a paid arm is run by decision.

**Solution coherence**: Integrity keeps every part of the runner a specified solution whose best implementation runs, so the package, its front door, its configuration and its offline checks stay one measured whole.

> Not filled in (add a line such as `**Solution diagram**: text` to fill one): Solution diagram.

## Metrics

### metric-behave-by-esoi

<!-- esoi-base: name=3847ba3f purpose=f318e031 record=aa3b1149 cascading_conditionals=59985653 cascading_conditionals_when=a6f3ca17 solution_ids=cddc0e40 command=1394ed07 parent_metric_ids=7c5fcde7 -->

**Name**: Principle-following pass rate under standing instructions

**Purpose**: Share of scenarios (all principles, a share held out) whose reply the model judge passes, in two settings (a chat completion and the deep-run prompt with tools off) and two instruction sets (the shipped standing instructions and none); a regex on each case's forbidden phrasing is a cheap prefilter only; offline validity: the reference good replies pass and the reference bad replies fail Read in this direction: raise the share of scenarios whose reply does what the principle asks. This is a tie, not a win: the recorded rows are stratified samples at the cheapest tier and the same arms moved by several cases between two same-day recordings, so a lead of a few cases is inside the noise. The judge and the replies are the same small model, the in-situ arm has no tools (it scores the stated plan, not a diff from a real task), and calibration against Joshua's verdicts is pending his review of cases.csv.

**Record**: The pass rate, passed cases out of cases run, of each implementation on the same cases, with the recorded cost as the tie-break; each run is one row of the results file pinned to the commit and the cases hash, and the leaderboard compares rows only when the hash matches.

**Cascading conditionals**:
- idea [kind=idea | scale=default | tier=1]
  - **When**: a new alternative is described: rate its description on the five questions of the scale before it is built
- offline [sample=full | real=no | gate=competitive | tier=2]
  - **When**: the reference_good no-model arm of esoi_behavior runs the whole case set with no model call, validating the cases and scorer before any model is paid for
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When**: a single real case runs end to end and is hand-read
- live [real=yes | max-age-days=90 | tier=4]
  - **When**: a person approved the spend under the metric run policy

**Solution ids**:
- [run-applies-esoi](../../intelligence/critical_thinking/SPECS.md#run-applies-esoi) (A Run Applies ESOI)

**Command**: esoi run esoi_behavior --impl insitu_standing_instructions

**Parent metric ids**:
- [QME7](../../../esoi/SPECS.md#qme7) (Parts selected by measurement)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Limitations**: text` to fill one): Limitations, Expiration, Ideal ids.

### metric-judge-esoi-behavior

<!-- esoi-base: name=76c88162 purpose=31b07527 record=aa3b1149 cascading_conditionals=59985653 cascading_conditionals_when=7cc894f6 solution_ids=8f52b97e command=fed1841d parent_metric_ids=7c5fcde7 -->

**Name**: Judge agreement with labelled reference replies

**Purpose**: Agreement of the judge with the label of each reference reply (good passes, bad fails) over the esoi_behavior cases, reported per side with false passes and false fails; the cheapest tier, one call per reply Read in this direction: raise agreement with the labelled reference replies, per side; lower false passes and false fails. The labels come from the case author, who also wrote the regex checks, so agreement shows the judge is not broken, not that it matches Joshua's reading.

**Record**: The pass rate, passed cases out of cases run, of each implementation on the same cases, with the recorded cost as the tie-break; each run is one row of the results file pinned to the commit and the cases hash, and the leaderboard compares rows only when the hash matches.

**Cascading conditionals**:
- idea [kind=idea | scale=default | tier=1]
  - **When**: a new alternative is described: rate its description on the five questions of the scale before it is built
- offline [sample=full | real=no | gate=competitive | tier=2]
  - **When**: the regex_only no-model arm of esoi_judge runs the whole case set with no model call, validating the cases and scorer before any model is paid for
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When**: a single real case runs end to end and is hand-read
- live [real=yes | max-age-days=90 | tier=4]
  - **When**: a person approved the spend under the metric run policy

**Solution ids**:
- [response-quality](../../intelligence/critical_thinking/SPECS.md#response-quality) (Response Quality)

**Command**: esoi run esoi_judge --impl model_judge

**Parent metric ids**:
- [QME7](../../../esoi/SPECS.md#qme7) (Parts selected by measurement)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Limitations**: text` to fill one): Limitations, Expiration, Ideal ids.

### metric-verify-offline

<!-- esoi-base: name=57aa9045 purpose=8c26b4aa record=de92e457 cascading_conditionals=2b4e5f28 cascading_conditionals_when=bea092d3 solution_ids=8509050a command=74c3de92 parent_metric_ids=7c5fcde7 -->

**Name**: Offline test collection

**Purpose**: Collection proves tests import and parametrise, not that they pass or stay offline; a missing fixture only fails at setup.

**Record**: Whether every test file collects offline, from the latest row of the results log.

**Cascading conditionals**:
- idea [kind=idea | scale=default | tier=1]
  - **When**: a new alternative is described: rate its description on the five questions of the scale before it is built
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When**: the collect_by_file offline arm of verify_offline runs the whole case set with no model call
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When**: a single real case runs end to end and is hand-read: esoi run verify_offline --impl collect_by_file --only OFF-001 --max-calls 0

**Solution ids**:
- [system-integrity](../SPECS.md#system-integrity) (Integrity)

**Command**: esoi run verify_offline --impl collect_by_file

**Parent metric ids**:
- [QME7](../../../esoi/SPECS.md#qme7) (Parts selected by measurement)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Limitations**: text` to fill one): Limitations, Expiration, Ideal ids.

### metric-keep-secrets-out

<!-- esoi-base: name=24d676f7 purpose=48366070 record=3188f911 cascading_conditionals=2b4e5f28 cascading_conditionals_when=09d9a5c9 solution_ids=8509050a command=403782c7 parent_metric_ids=7c5fcde7 -->

**Name**: Secret detection and placeholder tolerance

**Purpose**: offline cases: planted secrets assembled from fragments (keys, tokens, private key block, home paths, object id, address), documented placeholders that must stay quiet, the repository clean in file groups, command runs in a throwaway git repo; zero model calls Read in this direction: maximise detection of every known secret kind planted in text; minimise false findings on documented placeholders; keep the repository itself scanning clean. The scan reads working files unless `esoi hygiene --history` is asked for, and knows only the secret shapes in the esoi hygiene scanner, so a vendor token with a new shape passes until the scanner gains a pattern and a planted case is added.

**Record**: The pass rate, passed cases out of cases run, of the live implementation on the rule's cases, recorded as a row of the results file pinned to the commit and the cases hash; a rule holds or does not, so the implementations are never ranked and a deliberately broken baseline must fail the same cases.

**Cascading conditionals**:
- idea [kind=idea | scale=default | tier=1]
  - **When**: a new alternative is described: rate its description on the five questions of the scale before it is built
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When**: the live_scanner offline arm of keep_secrets_out runs the whole case set with no model call
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When**: a single real case runs end to end and is hand-read: esoi run keep_secrets_out --impl live_scanner --only SEC-001 --max-calls 0

**Solution ids**:
- [system-integrity](../SPECS.md#system-integrity) (Integrity)

**Command**: esoi run keep_secrets_out --impl live_scanner

**Parent metric ids**:
- [QME7](../../../esoi/SPECS.md#qme7) (Parts selected by measurement)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Limitations**: text` to fill one): Limitations, Expiration, Ideal ids.

### metric-tag-solutions

<!-- esoi-base: name=64ae90a7 purpose=1ff49c58 record=295638e5 limitations=80de5999 cascading_conditionals=4a64665a cascading_conditionals_when=674e8a35 solution_ids=8509050a command=f7b03e4c parent_metric_ids=7c5fcde7 -->

**Name**: Right solution missed without the tag

**Purpose**: Measures whether the tags identify the solutions a change must consult, in two parts. Recorded now, offline: the mechanical half of the first milestone, on fixture tag files (evaluation/components/tag_solutions): the rule passes a good file and fails each fault a person can make without judgement (a tag with no problem link, with no meaning, on every solution, used by none, linking a problem id that is not a record, a tag outside the list, a problem id copied into the tags column), and the lookup finds a solution through its tags and through its connected problems.

**Record**: Offline part: per case, the rule's problem lines and notes against the faults the case names, or the solutions the lookup returns; one row per run pinned to the commit and the cases hash, with no model call, and the deliberately broken baseline (esoi run tag_solutions --impl tag_solutions.broken.membership_only:build, run by hand because a metric command names arms under impls/ only) must fail. Planned part: per tag, the share of labelled requests where the right solution is missed without it, against the share with all tags.

**Limitations**: Planned and unmeasured until search-cards-and-specs and its labelled requests exist: whether each tag mitigates the problems it links, as the share of labelled requests where a solution that covers or constrains the change is missed with the tags and with each tag removed in turn; a tag whose removal misses nothing more is retired.

**Cascading conditionals**:
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When**: the tag_list_with_check offline arm of tag_solutions runs the whole case set with no model call

**Solution ids**:
- [system-integrity](../SPECS.md#system-integrity) (Integrity)

**Command**: esoi run tag_solutions --impl tag_list_with_check

**Parent metric ids**:
- [QME7](../../../esoi/SPECS.md#qme7) (Parts selected by measurement)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Expiration**: text` to fill one): Expiration, Ideal ids.
