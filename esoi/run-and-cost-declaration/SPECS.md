# Specifications of run-and-cost-declaration

**Run and Cost Declaration**
*Generated from the CSV files in this folder by `esoi check --write-docs` (or `esoi specs pages`). You may edit the fields below, here on GitHub or in an editor: write each field as `**Name**: text`, a list as bullets, a new specification as a `### new` heading with its fields under the kind it belongs to. A field written by a person carries `[human]` inside its bold name (generated; leave it as it is). Then run `esoi specs apply`, which writes your changes into the CSV files; `esoi check` reports a page with changes not yet applied. Lines that start with `>` are generated and are not read back.*

**Go to**: [Overview of this folder](README.md) · Parent intent: [Quest AI Runner](../SPECS.md#quest-ai-runner)

## Intent

### run-and-cost-declaration

<!-- esoi-base: name=25a33167 vision_statement=ff0ec057 implements=82916a45 artifacts=cd4a4cb1 description=17d699cc advantages=f41268a0 disadvantages=eb1c8f28 -->

**Name:** Run and Cost Declaration

**Vision statement:** Quest tells the hub what a plan allows, what was spent and what work is due.

**Implements:** [declare-what-runs-and-what-it-costs](../../quest_ai_runner/SPECS.md#declare-what-runs-and-what-it-costs) (Declare what runs and what it costs)

**Artifacts:**
- [quest_ai_runner/intelligence/proactivity](../../quest_ai_runner/intelligence/proactivity)
- quest_ai_runner/runner

**Description [human]:** Spec-only intent: the plan allowance, the spend, the state of each piece of work and the standing work with when it is due; its artifacts name the code folders.

**Advantages [human]:** The hub starts standing work from what Quest declares is due and allowed.

**Disadvantages [human]:** A spec-only intent: its code stays in the folders its artifacts name until the declarations move into one folder.

> Not filled in (add a line such as `**Opportunities:** text` to fill one): Opportunities, Solution coherence, Solution diagram, Definitions, Uses solution ids.

> **Definitions inherited from the intents above** (generated)
>
> - **Hub** ([defined in Quest AI Runner](../SPECS.md#quest-ai-runner)): The AI Hub of Hubs, the shared library that does the thinking any product could use: choosing what to read, planning, calling AI models, checking the work and learning from corrections.
> - **Quest** ([defined in Quest AI Runner](../SPECS.md#quest-ai-runner)): The app where a person keeps what they are working toward, with its goals, habits, notes and tasks.
> - **A quest** ([defined in Quest AI Runner](../SPECS.md#quest-ai-runner)): One thing a person is working toward in Quest, with everything recorded about it.
> - **Representative** ([defined in Quest AI Runner](../SPECS.md#quest-ai-runner)): The AI character that answers for a person or a team in Quest.

## Problems

### prob-autopilot-works-when-unwanted

<!-- esoi-base: name=2f5fa046 description=2330b56d who_has_it=368b2721 significance=61d00049 impediment=6260b00e workarounds=1f475b60 solution_ids=00f4d975 ideal_ids=0bf16db0 parent_problem_ids=d0488842 -->

**Name:** Unwanted Background Work

**Description:** Recurring background passes can work when the person's settings say they should not: past the daily budget, on a day outside the roster, or without a cadence being due.

**Who has it:** People who set an autopilot cadence and budget for their quest.

**Significance:** An autopilot that ignores its settings spends money and writes to a quest the person did not ask it to touch, which breaks the promise of the setting.

**Impediment:** The decision depends on budget, cadence, a pending run-now request, reactive triggers and a roster, and it has to be made before any goal is read or any model is called.

**Workarounds:** A cron schedule, a global on or off switch, and per-run checks inside the pass.

**Solution ids:**
- [quest-autopilot](#quest-autopilot) (Run Quest work unasked when allowed)
- [quest-intelligence](../../quest_ai_runner/SPECS.md#quest-intelligence) (Answer for what the person is working toward)

**Ideal ids:**
- [ideal-permitted-timing](../../quest_ai_runner/intelligence/SPECS.md#ideal-permitted-timing) (Permitted Timing)

**Parent problem ids:**
- [QP1](../../quest_ai_runner/consciousness/request_intake/SPECS.md#qp1) (Lost Or Unreported Tasks)

> Not filled in (add a line such as `**Context:** text` to fill one): Context, Constraints.

## Solutions

> **Solutions of this intent at a glance** (generated)
>
> - [quest-autopilot](#quest-autopilot): Ask the hub's Proactivity what is due, from the quest's own settings written as a schedule and the quest's asks pulled as events by a Quest events adapter of Intake Sources, ask the hub's Prioritization (through Quest's ordering arm, which calls the hub's arm for everything generic and adds only Quest's own rules) what matters first among the work waiting, then decide to run or skip before any goal is read or model called, from the grace of a scheduled run, the plan's cap, a pinned clock, backpressure per autopilot and holds. The work it orders is the asks to answer first, the goals of the periods running (period goals, by horizon then deadline) and the solution whose milestone is next; the day's goals are tasks and are not started by a pass. Whether a run happens is NOT decided here: the backend decides it once (quest-backend autopilot_decision.decide_run, for the schedule, an answered ask, an email reply and Run now; the once-per-window rule, the plan, the reactive_replies switch and the extra-runs budget live there only) and stores the decision on the task as run_decision, so a run that would be skipped is never created. This gate keeps only what is known at execution time: a scheduled run that waited past its grace because the lane was down, and opt-in backpressure and holds; a task with no run_decision is logged. Chosen now: [Scripted-Client Gate Evaluation Arm](../../quest_ai_runner/intelligence/SPECS.md#quest-autopilotlive_pass) (it is the one selected and the metric determines it best, 12 of 12 cases).

### quest-autopilot

<!-- esoi-base: name=1c25751e approach=ecca59d5 purpose=a446250c description=fa7be44d out_of_scope=63019619 measures_of_success=680775b0 milestones=c3220402 knowledge=1edf1092 tags=3619981d parameters=9711600c inputs=c1cf974a outputs=aeff4f6d effects=01f98bdd usage_notes=14bc2f29 application_question=e60818fc operator=4b1f3e3c problem_ids=b4b31daf ideal_ids=0bf16db0 metric_ids=f0f197ba implementations=6e8010a8 selected=b334bca1 interface_name=70163bfe authoritative_metric_id=2dbeb0d4 milestones_sentence=d00d045b -->

> Chosen now: [Scripted-Client Gate Evaluation Arm](../../quest_ai_runner/intelligence/SPECS.md#quest-autopilotlive_pass) (it is the one selected and the metric determines it best, 12 of 12 cases).

**Name:** Run Quest work unasked when allowed

**Approach:** Ask the hub's Proactivity what is due, from the quest's own settings written as a schedule and the quest's asks pulled as events by a Quest events adapter of Intake Sources, ask the hub's Prioritization (through Quest's ordering arm, which calls the hub's arm for everything generic and adds only Quest's own rules) what matters first among the work waiting, then decide to run or skip before any goal is read or model called, from the grace of a scheduled run, the plan's cap, a pinned clock, backpressure per autopilot and holds. The work it orders is the asks to answer first, the goals of the periods running (period goals, by horizon then deadline) and the solution whose milestone is next; the day's goals are tasks and are not started by a pass. Whether a run happens is NOT decided here: the backend decides it once (quest-backend autopilot_decision.decide_run, for the schedule, an answered ask, an email reply and Run now; the once-per-window rule, the plan, the reactive_replies switch and the extra-runs budget live there only) and stores the decision on the task as run_decision, so a run that would be skipped is never created. This gate keeps only what is known at execution time: a scheduled run that waited past its grace because the lane was down, and opt-in backpressure and holds; a task with no run_decision is logged.

**Purpose:** Run Quest work unasked only when the person allows it.

**Description:** Quest work runs unasked only when the person allows.

**Out of scope:** What the pass does once started; when work is due and what matters first, which the hub's Proactivity and Prioritization own, so Quest keeps only its settings, its events and its ordering rules; whether work may be done unasked at all, which Judgment Calls owns.

**Measures of success:** Scripted settings and clocks give the expected run or skip for every combination of budget, cadence, roster day and run-now request.

**Milestones:**
- budget-cadence-roster [metric=metric-gate-an-autopilot-pass@tier-2]
  - **Sentence:** Budget, cadence, roster and pinned-clock cases give the expected run or skip.

**Knowledge:** Evidence 2026-12-01: quest_e8257dd0aa3d had eight runs end needs_you back to back, 10 to 32 seconds apart, because answered asks stay due until a done run settles them and a run blocked on a person never does. The runner queues no autopilot task itself (the backend does). A first fix (2026-12-03) mirrored the window rule in the backend's answered-ask path, leaving two deciders that had to agree; on 2026-12-04 Joshua asked for one, so the window gate, its state records and the extra-runs allowance were removed here and the rules live only in the backend's autopilot_decision. PROPOSED ideal (needs Joshua's approval), recorded in quest-backend esoi: bideal-one-decision-for-an-autopilot-run.;Owner feedback, said once (2026-10-19): notes are grouped by quest, not several notes for the same quest;Owner feedback, said once (2026-11-12): an autopilot's task title is readable and specific to that autopilot;Owner feedback, said once (2026-11-15): a person does not need to answer asks an autopilot will pick up, for every user and not only for the organisation's own autopilots;Owner feedback, said once (2026-11-17): a note can name the one autopilot it is for, and context gathering for an autopilot uses that when showing notes;Owner feedback, said once (2026-11-29): the autopilot settings let a person run it now even while it is paused, and its instructions need not tell each autopilot to act on new messages, insights, ask responses or failed tasks, since it is prompted to act on them when relevant;Owner feedback, said once (2026-11-30): a feedback-reactive autopilot acts only on its own messages and asks, never on replies or decisions that belong to other autopilots

**Tags:** [{"tag": "unattended", "risk_ids": []}]

**Parameters:** daily_budget (the quest's daily budget), cadence (cadence), roster (roster), clock (clock)

**Inputs:** quest_id_and_time (a quest id and the time)

**Outputs:** run_or_skip (run or skip, with the reason)

**Effects:** read_only_decision (none: the decision is read only)

**Usage notes [human]:** Called before any goal is read or model is called. Due comes from quest_ai_runner.run("start-standing-work-when-due", ...) and the order of waiting work from quest_ai_runner.run("prioritize-what-competes-for-attention", ...); nothing here restates either. A quest may also carry named single-purpose autopilots (routines, `autopilot_routines.py`): each does one kind of work on its own days and hour with its own gate, built on the same Proactivity and never on goals, tasks or planning. The brief of every run carries the evolvable-structure skill's own text as a required section before the rules (`autopilot_briefs.esoi_skill_section`, loaded from the ESOI library with `esoi.skill_text`, else the packaged file of an older esoi, else the QAR_SKILLS_ROOT path line, else left out with a logged warning); the skill stays the one home, read from the library each time and never copied into this repository.

**Application question:** How much may your assistant do on this quest without being asked each day, how often, and who is on its roster?

**Operator:** the autopilot gate (automation)

**Problem ids:**
- [prob-autopilot-works-when-unwanted](#prob-autopilot-works-when-unwanted) (Unwanted Background Work)

**Ideal ids:**
- [ideal-permitted-timing](../../quest_ai_runner/intelligence/SPECS.md#ideal-permitted-timing) (Permitted Timing)

**Metric ids:**
- [metric-gate-an-autopilot-pass](../../quest_ai_runner/intelligence/critical_thinking/SPECS.md#metric-for-run-quest-work-unasked-when-allowed-gate-an-autopilot-pass)
- [metric-quest-autopilot-goal-routing](../../quest_ai_runner/intelligence/critical_thinking/SPECS.md#metric-for-run-quest-work-unasked-when-allowed-goal-routing)

**Implementations:**
- [autopilot_gates](../../quest_ai_runner/intelligence/proactivity/SPECS.md#quest-autopilotautopilot_gates) (Eligibility Gate Mixin)
- [autopilot_routing](../../quest_ai_runner/intelligence/proactivity/SPECS.md#quest-autopilotautopilot_routing) (Goal Routing by Scope)
- [autopilot_sources](../../quest_ai_runner/intelligence/proactivity/SPECS.md#quest-autopilotautopilot_sources) (Work Sources)
- [live_pass](../../quest_ai_runner/intelligence/SPECS.md#quest-autopilotlive_pass) (Scripted-Client Gate Evaluation Arm)
- [quest_ai_latest](../../quest_ai_runner/intelligence/proactivity/SPECS.md#quest-autopilotquest_ai_latest) (Quest AI Latest Look (No Autopilot))
- [structure_watch_binding](../../quest_ai_runner/intelligence/proactivity/SPECS.md#quest-autopilotstructure_watch_binding) (Structure Watch Binding)

**Selected:** [live_pass](../../quest_ai_runner/intelligence/SPECS.md#quest-autopilotlive_pass) (Scripted-Client Gate Evaluation Arm)

**Interface name:** PassGating

**Authoritative metric id:** [metric-gate-an-autopilot-pass](../../quest_ai_runner/intelligence/critical_thinking/SPECS.md#metric-for-run-quest-work-unasked-when-allowed-gate-an-autopilot-pass)

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Limitations:** text` to fill one): Limitations, Specializes, Adopts.
