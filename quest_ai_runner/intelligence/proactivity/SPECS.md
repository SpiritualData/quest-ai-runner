# Specifications of proactivity

*Generated from the CSV files in this folder by `esoi check --write-docs` (or `esoi specs pages`). You may edit the fields below, here on GitHub or in an editor: write each field as `**Name**: text`, a list as bullets, a new specification as a `### new` heading with its fields under the kind it belongs to. A field written by a person carries `[human]` inside its bold name (generated; leave it as it is). Then run `esoi specs apply`, which writes your changes into the CSV files; `esoi check` reports a page with changes not yet applied. Lines that start with `>` are generated and are not read back.*

**Go to**: [Overview of this folder](README.md) · Part of intent: [Intelligence](../SPECS.md#intelligence)

## Implementations

### quest-autopilot:autopilot_gates

<!-- esoi-base: name=8bb6807e description=438f9333 advantages=6cd2e812 disadvantages=fd49b1ee artifacts=5e4f99ef solution_id=1ce268fe uses_solution_ids=98b13a47 -->

**Name:** Eligibility Gate Mixin

**Description:** Methods on the autopilot run that decide, cheapest first, whether a run the backend scheduled goes ahead: the allowance for automatic extra runs (3 per autopilot a day and the team's budget; never a scheduled run and never Run now), backpressure per autopilot when the lane opts in, and unresolved HOLD decisions. WHEN a run is due is the backend's scheduler asking the hub's Proactivity, so nothing here reads a schedule.

**Advantages:** Cheap, ordered and explainable gates that follow the person's settings exactly, and a scheduled run is never starved by a budget.

**Disadvantages:** Only the runner can see extra runs and open work, so these stay here; a new setting needs a matching case.

**Artifacts:**
- [quest_ai_runner/intelligence/proactivity/autopilot_gates.py](autopilot_gates.py)

**Solution id:** [quest-autopilot](../../../esoi/run-and-cost-declaration/SPECS.md#quest-autopilot) (Run Quest work unasked when allowed)

**Uses solution ids:**
- [start-standing-work-when-due](../SPECS.md#start-standing-work-when-due) (Start standing work when due)
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.

### quest-autopilot:autopilot_sources

<!-- esoi-base: name=88ef0d0d description=e173e755 advantages=e747837d disadvantages=7b309459 artifacts=a90e837e solution_id=1ce268fe uses_solution_ids=98b13a47 -->

**Name:** Work Sources

**Description:** The registered kinds of work an autopilot can be tied to by its internal source slug (today learning, which asks the hub's Learning what reviews are due). A source run states its one scope, its bounds, its standing rules and what is due in the run's brief, and a source with nothing due refuses the run, which is closed as skipped with the reason and no model call.

**Advantages:** A quiet week costs one bookkeeping row and no model call; a new kind of work is one registered object; the bounds are stated in the same brief as every other run.

**Disadvantages:** Staying inside the source's scope is instructed in the brief, not enforced by tool permissions.

**Artifacts:**
- [quest_ai_runner/intelligence/proactivity/autopilot_sources.py](autopilot_sources.py)

**Solution id:** [quest-autopilot](../../../esoi/run-and-cost-declaration/SPECS.md#quest-autopilot) (Run Quest work unasked when allowed)

**Uses solution ids:**
- [start-standing-work-when-due](../SPECS.md#start-standing-work-when-due) (Start standing work when due)
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.

### quest-autopilot:autopilot_routing

<!-- esoi-base: name=b0776103 description=27b77974 advantages=56aaedf3 disadvantages=4189ad5d artifacts=2ae2995e solution_id=1ce268fe uses_solution_ids=98b13a47 -->

**Name:** Goal Routing by Scope

**Description:** Once per quest per day, a fast-tier judgment (the lane's model provider asked by tier, never a named model) gives each eligible goal (current period, incomplete, marked for AI help) to the ONE on-duty autopilot whose scope (its purpose and prompt) it fits best, or to none. A goal a rep holds stays with an on-duty autopilot of that rep with no judgment, a failed judgment leaves the goals alone, and words never decide, they only bound what the judge reads.

**Advantages:** No goal is worked twice in a day and no autopilot is handed work outside its scope; the person never picks between goals and instructions.

**Disadvantages:** A judgment costs one fast-tier call a day per quest, and a vague purpose and prompt route badly, so routing quality is a metric (metric-quest-autopilot-goal-routing).

**Artifacts:**
- [quest_ai_runner/intelligence/proactivity/autopilot_routing.py](autopilot_routing.py)

**Solution id:** [quest-autopilot](../../../esoi/run-and-cost-declaration/SPECS.md#quest-autopilot) (Run Quest work unasked when allowed)

**Uses solution ids:**
- [start-standing-work-when-due](../SPECS.md#start-standing-work-when-due) (Start standing work when due)
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.

### quest-autopilot:structure_watch_binding

<!-- esoi-base: name=81706618 description=c7e7645f advantages=bfd5d2e5 disadvantages=e707fc10 artifacts=257dc599 solution_id=1ce268fe uses_solution_ids=98b13a47 -->

**Name:** Structure Watch Binding

**Description:** Maps a quest's goals, experiments and investigations to the hub's structure digest and runs the hub's best-tier watch once per autopilot run of that quest, with the lane's own model provider asked by the call role's tier and its tokens and cost read per call. Every item is a decision request on the quest and no record is edited; no call is made when that quest's records did not change since its last watch, in a dry run, or when the lane switched it off (autopilot_structure_watch). Passed in by default by the poller. One real call over the hub's own records on 2026-11-10 on the best tier's default model: 1561 tokens in, 133 out, about 0.03 dollars on the keyless provider (its harness adds to the prompt's own tokens), no items; a lane with no model chosen for best fails with the reason.

**Advantages:** Structure is looked at before more work is built on it, at the person's chosen autopilot frequency, for one small call a run; the hub keeps the logic, so a better arm there reaches every lane.

**Disadvantages:** A quest's records are all a person's, so the watch can only propose; the first run on a quest has no earlier digest and always calls; a real run on a quest with items is not measured yet.

**Artifacts:**
- [quest_ai_runner/intelligence/proactivity/autopilot_structure_watch.py](autopilot_structure_watch.py)

**Solution id:** [quest-autopilot](../../../esoi/run-and-cost-declaration/SPECS.md#quest-autopilot) (Run Quest work unasked when allowed)

**Uses solution ids:**
- [start-standing-work-when-due](../SPECS.md#start-standing-work-when-due) (Start standing work when due)
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.

### quest-autopilot:quest_ai_latest

<!-- esoi-base: name=af444c36 description=31a5e816 advantages=0886ca38 disadvantages=b2cebd69 artifacts=b721631b solution_id=1ce268fe uses_solution_ids=61eb08a5 -->

**Name:** Quest AI Latest Look (No Autopilot)

**Description:** A standing per-quest schedule for the living Quest AI card, for every quest whether or not autopilot is on: the hub's Proactivity says it is due when the quest's own activity, a revisit date that has passed or a fully answered card came after the last look, Prioritization holds the activity trigger back for the minimum gap after the last look and orders what to look into (an overdue look again, a check on what the person did, the plan's open question). The host passes the signals and does the look; evaluated only when the person comes back.

**Advantages:** A person who never turns autopilot on still sees Quest AI's recommendation change as their quest changes, at no cost for quests nobody opens; the timing and the order are the hub's, so a better arm there reaches it.

**Disadvantages:** The host must read the quest's activity and pass it in; the gap and the kinds of work are Quest's policy held in this one module.

**Artifacts:**
- [quest_ai_runner/intelligence/proactivity/quest_ai_latest.py](quest_ai_latest.py)

**Solution id:** [quest-autopilot](../../../esoi/run-and-cost-declaration/SPECS.md#quest-autopilot) (Run Quest work unasked when allowed)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.
