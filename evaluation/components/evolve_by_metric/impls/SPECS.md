# Specifications of impls

*Generated from the CSV files in this folder by `esoi check --write-docs` (or `esoi specs pages`). You may edit the fields below, here on GitHub or in an editor: write each field as `**Name**: text`, a list as bullets, a new specification as a `### new` heading with its fields under the kind it belongs to. A field written by a person carries `[human]` inside its bold name (generated; leave it as it is). Then run `esoi specs apply`, which writes your changes into the CSV files; `esoi check` reports a page with changes not yet applied. Lines that start with `>` are generated and are not read back.*

**Go to**: [Overview of this folder](README.md) · Part of intent: [Quest AI Runner](../../../../esoi/SPECS.md#quest-ai-runner)

## Implementations

### verify-system-integrity:structure_library

<!-- esoi-base: name=41b9b834 description=1e059314 advantages=dda1e4ab disadvantages=66417638 artifacts=bebca96b solution_id=584f0427 uses_solution_ids=61eb08a5 -->

**Name:** Evolvable-Structure Library Decides (Live)

**Description:** Lets the esoi library's own leaderboard decide: a rival on the same cases replaces the selected part only on a statistically significant gain, tested paired per case when per-case outcomes exist and by Fisher's exact test on the pass counts otherwise, and the repository's committed selection is read the way production reads it.

**Advantages:** Measures the mechanism production uses, not a copy of it; a first selection is labelled a best guess; drift between the records and the committed selection is found.

**Disadvantages:** Most cases are synthetic leaderboards, with one case on the repository's own committed selection; whether a person adopts a promotion is not covered.

**Artifacts:**
- [evaluation/components/evolve_by_metric/impls/structure_library.py](structure_library.py)

**Solution id:** [verify-system-integrity](../../../../quest_ai_runner/self/SPECS.md#verify-system-integrity) (Verify system integrity)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.

### verify-system-integrity:keep_current

<!-- esoi-base: name=0d4cfd3f description=0848d895 advantages=62f2739a disadvantages=1cc48fd1 artifacts=a922ac77 solution_id=584f0427 uses_solution_ids=61eb08a5 -->

**Name:** Keep the Selection as Written (Floor)

**Description:** Never switches to a rival and never reads the committed selection, so the selection stays whatever someone last wrote, however the metric reads.

**Advantages:** No cost and no library dependency; marks what the cases reward by what this floor fails.

**Disadvantages:** Selection follows habit instead of measurement, so a better part is never adopted and a drifted selection goes unseen.

**Artifacts:**
- [evaluation/components/evolve_by_metric/impls/keep_current.py](keep_current.py)

**Solution id:** [verify-system-integrity](../../../../quest_ai_runner/self/SPECS.md#verify-system-integrity) (Verify system integrity)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.
