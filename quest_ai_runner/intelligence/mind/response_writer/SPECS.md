# Specifications of response_writer

*Generated from the CSV files in this folder by `esoi check --write-docs` (or `esoi specs pages`). You may edit the fields below, here on GitHub or in an editor: write each field as `**Name**: text`, a list as bullets, a new specification as a `### new` heading with its fields under the kind it belongs to. A field written by a person carries `[human]` inside its bold name (generated; leave it as it is). Then run `esoi specs apply`, which writes your changes into the CSV files; `esoi check` reports a page with changes not yet applied. Lines that start with `>` are generated and are not read back.*

**Go to**: [Overview of this folder](README.md) · Part of intent: [Mind](../SPECS.md#mind)

## Implementations

### quest-work-shown:model_beat

<!-- esoi-base: name=20069810 description=1d712462 advantages=f06b30ba disadvantages=b793e7d9 artifacts=a3979e47 solution_id=38db46dd uses_solution_ids=61eb08a5 -->

**Name:** One Cheap Model Call per Turn Writes the Beat (Today)

**Description:** The narrator asks the turn's model for one short line from the events so far; a refusal or error is dropped and never fails the turn.

**Advantages:** Built; the only arm that makes the model call.

**Disadvantages:** Not measured; its cost, time and value are unknown until the metric is built.

**Artifacts:**
- [quest_ai_runner/intelligence/mind/response_writer/orchestrator_turn.py](orchestrator_turn.py)

**Solution id:** [quest-work-shown](../SPECS.md#quest-work-shown) (Show Quest work and what an answer rests on)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.

### quest-work-shown:trail

<!-- esoi-base: name=7ebbecce description=2498709c advantages=b5297dc3 disadvantages=07da2227 artifacts=04ff85e6 solution_id=38db46dd uses_solution_ids=61eb08a5 -->

**Name:** The Trail (Live Line, One Summary Line, Expandable Groups)

**Description:** A live line (the newest active kind) while working, one summary line after (records first, then sites, then papers, at most three clauses), and groups behind a tap with five rows each; the same reduced form for every viewer of a shared thread.

**Advantages:** One line by default and nothing for a turn without work. Selected because: it is the arm built and mounted on all three chat surfaces (the incumbent), not because it passed the most real turns. Best guess, not significant. Measured by metric-work-trace-experience (rows in the results log): offline on hand-written turns that were edited after failures and have no held-out set, the Trail clears every rule and the plain list fails the idle-turn and failed-search turns; on the cheap real tier (web, own records, papers, unrelated) and on the ten-turn real tier (web, Rust, Go, own records, logged runs, quest ranking, two papers questions, a group thread, an unrelated question) after the 2026-11-01 wording fixes (live line names the newest opened page, the summary names what was used, removed links said in plain words) and a judge that now reads the whole reply, the Trail passed more turns than the plain list and than showing nothing, and more of its shown elements were judged to earn their place, and the truthfulness gate failed on no real turn. The Trail is the highest scorer and the incumbent, so it stays selected; 7 against 3 on ten turns was not repeated, so it is a best guess, not significant, and not held-out because the elements were edited on the failures of these same turns. Judge: the `claude-sonnet` family alias on the Claude Code subscription (the CLI picks the newest sonnet, the exact id is not logged), one call per turn, arm and run, rubric JUDGE_RULE in evaluation/components/work_trace_experience/score.py, strict and noisy (it once called a correct count of five cited papers a conflict: a harness fault, it was shown only the first 900 characters of the reply, now the whole). The turns were captured on Haiku `claude-haiku-5-5` with a seeded fictional card store whose titles are realistic; the emitter was fixed on failures seen in these same turns, so they are not held out.

**Disadvantages:** Three elements still fail on the ten turns: a bare count of a shared thread's records (the privacy rule forbids naming them), the removed-link sentence on a turn whose reply holds no link (the judge cannot see what was removed), and a named record the emitter wrongly counted as used (a false positive of the word-overlap rule in core/work_trace.py). The words are composed in quest-frontend workTrace.ts and the judge sees the same strings. A record counts only when the planner took it and the reply draws on it (title, three consecutive words, or two shared long words), so a record the reply restates in other words or the planner did not note is not counted (an undercount, never an overcount), and the records step is sent once when the reply is final, so there is no live records line. A card with no short name of its own (a vector hit gives only a slice of its text) is not counted. Real turns use a seeded fictional card store, not real Quest data; Haiku sometimes answers a current-facts question without searching, so web turns are not guaranteed to exercise the web step.

**Artifacts:**
- [quest_ai_runner/intelligence/mind/response_writer/work_trace.py](work_trace.py)

**Solution id:** [quest-work-shown](../SPECS.md#quest-work-shown) (Show Quest work and what an answer rests on)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.

### reply-in-steps:gated

<!-- esoi-base: name=27fa7c74 description=ac1a4222 advantages=818ebb6e disadvantages=4fda3bb0 artifacts=99813c03 solution_id=7fca04a8 uses_solution_ids=61eb08a5 -->

**Name:** The Structural Gate of core/interim_policy.py

**Description:** Sends only when the verdict is more work, the loop runs again, no ask is open, there is a reason and something to show, something new since the last message, and the cap and spacing allow. The same arm files the one ask a person-only block needs (core/ask_policy.py): it asks when the verdict needs a person with a question, or a tool fails on an access refusal, resolves the teammate or falls back to the asker, and keeps one key per turn and gap. It also sends the status-first message of an act request (act_status.py): when the planner's user_intent is act and the plan changes something or escalates to deep work, one interim message says where things stand (the milestone's measure and its current value, or not recorded yet) and what happens now; the closing reply ends with the metric before and after, read again by code, and with anything already in place.

**Advantages:** Every condition is structural. Selected because: it is the policy in code and passes the offline cases; the switch is off by default.

**Disadvantages:** Not measured on real turns yet.

**Artifacts:**
- [quest_ai_runner/intelligence/mind/response_writer/interim_policy.py](interim_policy.py)

**Solution id:** [reply-in-steps](../SPECS.md#reply-in-steps) (Reply in steps)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.

### reply-in-steps:plain-status-from-records

<!-- esoi-base: name=e492c485 description=1a0f15f4 advantages=8f941708 disadvantages=0933d2f2 artifacts=6343e954 solution_id=7fca04a8 uses_solution_ids=61eb08a5 -->

**Name:** First Message in Plain Words, Read from Goal and Milestone Records Only

**Description:** act_status.py: readings_in takes only a goal or milestone record line (never a Done when inside a task brief or a recalled message), and status_texts says the milestone, when it is done and where it stands now in plain words; the stored labels are never shown.

**Advantages:** A progress message cannot carry another request's text, and no internal label reaches a person.

**Disadvantages:** A measure written only in a free-text line is not read.

**Artifacts:**
- [quest_ai_runner/intelligence/mind/response_writer/act_status.py](act_status.py)

**Solution id:** [reply-in-steps](../SPECS.md#reply-in-steps) (Reply in steps)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.
