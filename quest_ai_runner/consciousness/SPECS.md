# Specifications of consciousness

**Quest Consciousness**
*Generated from the CSV files in this folder by `esoi check --write-docs` (or `esoi specs pages`). You may edit the fields below, here on GitHub or in an editor: write each field as `**Name**: text`, a list as bullets, a new specification as a `### new` heading with its fields under the kind it belongs to. A field written by a person carries `[human]` inside its bold name (generated; leave it as it is). Then run `esoi specs apply`, which writes your changes into the CSV files; `esoi check` reports a page with changes not yet applied. Lines that start with `>` are generated and are not read back.*

**Go to**: [Overview of this folder](README.md) · Parent intent: [Quest AI Runner](../../esoi/SPECS.md#quest-ai-runner)

**Sub-intents**:
- [request_intake](request_intake/SPECS.md#request_intake) (Quest Requests)

## Intent

### consciousness

<!-- esoi-base: name=5110c986 vision_statement=52665511 implements=0de25098 opportunities=97da6c14 artifacts=e8845359 disadvantages=f4a26930 advantages=4124a4c9 description=6a72048b solution_coherence=7123d6ca -->

**Name**: Quest Consciousness

**Vision statement**: The AI acts for each person the way that person would want.

**Implements**: [quest-consciousness](../SPECS.md#quest-consciousness) (Quest Consciousness)

**Opportunities**: Aligning an AI to a person is half of helping them; the other half is helping the person's own intents move, which no part of the hub's Consciousness does for them.

**Artifacts**:
- [quest_ai_runner/consciousness/flow.py](flow.py)

**Disadvantages**: Each line only hands a request to its member, so it adds a hop and no logic of its own.

**Advantages**: The five Consciousness members meet in one place, so a caller reaches representative choice, decisions, feedback and Intent Evolution through one handle.

**Description**: One Quest user's alignment: each line is handed to the member that owns it.

**Solution coherence**: Quest Consciousness keeps the assistant aligned with the person it serves and helps their own intents move. Quest Requests takes each request in once, from every Quest surface. Quest Representatives resolves the representative a task is for from what Quest Requests took in. Hand Off A Goal says who a new goal belongs to and whether an AI can carry it. Quest Decision Requests carries a decision only a person can make to the person it belongs to. Feedback Learning keeps what the person corrected. Guide By Feedback shows the corrections that apply on the turns where they matter. Prioritization puts the work that competes for attention in order for the person: Quest's arm calls the hub's for everything generic and adds only Quest's own rules, in three uses: the standing work to start, the asks to put to the person and the person's goals at three levels (solution milestones, a quest's period goals, each one milestone of a solution, and the day's tasks). Intent Evolution suggests the option most likely to work for their intents.

> Not filled in (add a line such as `**Solution diagram**: text` to fill one): Solution diagram.

## Problems

### prob-experiments-not-proposed

<!-- esoi-base: name=ada18802 description=345cbece who_has_it=4ab1cb5d significance=26350406 impediment=649b6674 workarounds=13001465 solution_ids=c7d2405d ideal_ids=c1a94ad2 parent_problem_ids=4421a273 -->

**Name**: Advice Without A Way To Check It

**Description**: Advice and plans are given as one answer, not as the option most likely to work for this person with a metric to check it, and when the better option is unknown the AI does not propose an experiment that would settle it, though the app has an Experiments feature built for that.

**Who has it**: People pursuing big goals who need to know what is most likely to work for them, not only what is plausible.

**Significance**: What sets the product apart from a general chatbot is finding what is most likely to work for the individual and measuring it; an experiment the person carries out gives them a grounded path and the metrics to track it.

**Impediment**: Most likely needs evidence, the person's own history and a metric, which are rarely all present; an experiment takes the person's time and consent; and a model answers fluently whether or not it has them.

**Workarounds**: Experiment tools that find, create and change a quest's experiments when the person asks; experiment generation at the end of quest creation in the host; the intent frame and specification slice for background work.

**Solution ids**:
- [intent-evolution](#intent-evolution) (Intent Evolution)
- [quest-consciousness](../SPECS.md#quest-consciousness) (Quest Consciousness)

**Ideal ids**:
- [ideal-most-likely-path](#ideal-most-likely-path) (Most-Likely Path)

**Parent problem ids**:
- [QP2](../body/SPECS.md#qp2) (Help That Does Not Know The Person)

> Not filled in (add a line such as `**Constraints**: text` to fill one): Constraints.

### prob-wrong-or-inconsistent-rep

<!-- esoi-base: name=b2dafbe9 description=eac43dbc who_has_it=d9352bcd significance=fd148420 impediment=89532535 workarounds=c933eccc solution_ids=1f3d8d85 ideal_ids=b9e46a1b parent_problem_ids=4421a273 -->

**Name**: Wrong Or Inconsistent Representative

**Description**: Which AI representative handles a message, a queued task, a newly assigned goal or an autopilot pass is decided in several places by different rules, with no shared definition of the right representative, no labelled measure of how often it is right, and no rule that work spawned from a thread keeps that thread's representative. A quest can have several representatives, each with its own higher mind, so a wrong choice also grounds the request in the wrong view.

**Who has it**: People and teams whose quests have more than one AI representative, and anyone who delegates work from a chat or hands a new goal to someone.

**Significance**: In production a chat's turns ran as the person's default representative while the tasks they spawned ran as two other personas, with a different voice and different evidence in one thread, and the person called the advice inconsistent. Choosing the representative decides whose role, notes and long view ground the work.

**Impediment**: The fit between a request and a representative depends on roles written in free text, the quests each is assigned and what the person asked for; a bare mention of a name is not the same as asking for it; a representative may be visible to one member of a team and not another; and asking the person each time is its own failure.

**Workarounds**: The host's fast-model classifier that picks among a quest's assigned representatives and falls back to the person's default; the task runner's persona resolver; the autopilot roster with per-representative days and instructions; per-viewer visibility of representatives.

**Solution ids**:
- [quest-representatives](#quest-representatives) (Quest Representatives)
- [quest-consciousness](../SPECS.md#quest-consciousness) (Quest Consciousness)
- [hand-off-a-goal](#hand-off-a-goal) (Hand Off A Goal)

**Ideal ids**:
- [ideal-right-rep](#ideal-right-rep) (Right Representative)

**Parent problem ids**:
- [QP2](../body/SPECS.md#qp2) (Help That Does Not Know The Person)

> Not filled in (add a line such as `**Constraints**: text` to fill one): Constraints.

### prob-long-term-goal-goes-quiet

<!-- esoi-base: name=253c7c8b description=0f321276 who_has_it=c97b0fe2 significance=49506dc3 impediment=1a7e647f workarounds=c3b07cd8 solution_ids=3e525de1 ideal_ids=da3d8476 parent_problem_ids=6155456e -->

**Name**: Long-Term Goal Goes Quiet

**Description**: The AI answers the request in front of it and lets the person's long-term goal go quiet, so each small task is done without the end in sight; a pointer to the goal in every reply nags, hijacks a simple question or lands on a person who is in a hurry or upset.

**Who has it**: Anyone using Quest AI on a quest that serves a larger intent.

**Significance**: The assistant is meant to keep moving people forward with the end in sight, at the intent level they are working at; an assistant that does not looks like any other chat AI.

**Impediment**: A pointer is right at one moment and wrong at the next (urgent, narrow, unrelated, emotional, already raised), the right level depends on what the person is doing, and a pointer has to name the real next milestone and the real current reading, not an invented one.

**Workarounds**: The reply voice already says to answer first and be proactive only where it is worth the person's time; no measure yet checks whether it points at the next milestone or holds back when it should.

**Solution ids**:
- [intent-evolution](#intent-evolution) (Intent Evolution)
- [quest-consciousness](../SPECS.md#quest-consciousness) (Quest Consciousness)
- [guide-by-feedback](#guide-by-feedback) (Guide By Feedback)
- [guide-toward-the-long-term-goal](../intelligence/higher_mind/objectives/SPECS.md#guide-toward-the-long-term-goal) (Guide Toward The Long-Term Goal)

**Ideal ids**:
- [ideal-moves-me-forward](#ideal-moves-me-forward) (Moves Me Forward Without Nagging)

**Parent problem ids**:
- [prob-work-misses-its-why](../intelligence/SPECS.md#prob-work-misses-its-why) (Work Cut Off From Its Purpose)

> Not filled in (add a line such as `**Constraints**: text` to fill one): Constraints.

### QP3

<!-- esoi-base: name=d9637d51 description=b1a31afa who_has_it=1a231190 significance=7a44a656 impediment=147e3fc9 workarounds=ede46be4 solution_ids=0f99f097 ideal_ids=5d98769f -->

**Name**: Decisions Not Reaching The Person

**Description**: A step only a person on the quest may decide can be taken without them, reach the wrong teammate, or be dropped before they answer.

**Who has it**: The person responsible for the account or quest, and teammates asked to approve.

**Significance**: An irreversible act taken for a person erodes trust and is hard to repair, and an approval request they cannot act on is of no use to them.

**Impediment**: The model has to recognise a human-only step by judgment, not a word list; the request has to carry enough context to decide; a quest has several people with different roles; and the delivery path differs by host application.

**Workarounds**: Confirming everything, denylists of risky words, review queues outside the assistant, and asking in free text.

**Solution ids**:
- [quest-decision-requests](#quest-decision-requests) (Quest Decision Requests)
- [quest-consciousness](../SPECS.md#quest-consciousness) (Quest Consciousness)

**Ideal ids**:
- [QI3](#qi3) (Trusted Autonomy)

> Not filled in (add a line such as `**Constraints**: text` to fill one): Constraints, Parent problem ids.

## Ideals

### ideal-most-likely-path

<!-- esoi-base: name=49b798f0 principle=5dab62ed state_description=8e15501d hints_of_measurement=f0342433 problem_ids=b189f72a solution_ids=6c40f296 -->

**Name**: Most-Likely Path

**Principle**: Every recommendation is the option most likely to move the person's own metric toward their intent, and what is not known becomes an experiment.

**State description**: The AI keeps the person's end in sight, says why a step is the most likely to work for them and how it will be checked, and turns real uncertainty into an experiment they can run.

**Hints of measurement**: Recommendations name the metric they serve; uncertain choices lead to an experiment; over time the person's metrics move.

**Problem ids**:
- [prob-experiments-not-proposed](#prob-experiments-not-proposed) (Advice Without A Way To Check It)

**Solution ids**:
- [quest-consciousness](../SPECS.md#quest-consciousness) (Quest Consciousness)
- [intent-evolution](#intent-evolution) (Intent Evolution)

> Not filled in (add a line such as `**Parent ideal ids**: text` to fill one): Parent ideal ids.

### ideal-right-rep

<!-- esoi-base: name=fe5b48e5 principle=200821be state_description=93b9370b hints_of_measurement=14283154 problem_ids=8b8c13af solution_ids=f81b3e01 parent_ideal_ids=4b361c2b -->

**Name**: Right Representative

**Principle**: Each request is handled by the representative whose role and assigned quests fit it, and work spawned from a thread keeps that thread's representative unless the person chooses another.

**State description**: The person talks to one representative in a thread and the tasks it starts speak with the same voice and the same evidence; when a quest has several representatives, the one whose role fits the request answers.

**Hints of measurement**: On labelled requests the chosen representative matches the label; spawned work keeps its thread's representative; the person is asked only when two fit equally.

**Problem ids**:
- [prob-wrong-or-inconsistent-rep](#prob-wrong-or-inconsistent-rep) (Wrong Or Inconsistent Representative)

**Solution ids**:
- [quest-consciousness](../SPECS.md#quest-consciousness) (Quest Consciousness)
- [quest-representatives](#quest-representatives) (Quest Representatives)
- [hand-off-a-goal](#hand-off-a-goal) (Hand Off A Goal)

**Parent ideal ids**:
- [QI2](../body/SPECS.md#qi2) (Personally Grounded Help)

### ideal-moves-me-forward

<!-- esoi-base: name=64f11eb7 principle=8a977e8d state_description=961393ec hints_of_measurement=cf1f0de0 problem_ids=29cf9f9b solution_ids=e1b030ae parent_ideal_ids=4b361c2b -->

**Name**: Moves Me Forward Without Nagging

**Principle**: From the call: every reply answers what was asked first and, at a natural moment, keeps the person's next milestone in view, at the intent level they are working at.

**State description**: Coming back to Quest AI feels like a colleague who knows where you are headed: at a natural moment it names the next milestone and where the metric stands, in one short line after the answer; when you are rushed, upset, asking something narrow or unrelated, or you have already heard it, it says nothing about it.

**Hints of measurement**: The two-sided pass rate of the proactive_guidance cases: nudge cases right, restraint cases right, awkwardness on restraint cases, each reported per intent level.

**Problem ids**:
- [prob-long-term-goal-goes-quiet](#prob-long-term-goal-goes-quiet) (Long-Term Goal Goes Quiet)

**Solution ids**:
- [quest-consciousness](../SPECS.md#quest-consciousness) (Quest Consciousness)
- [intent-evolution](#intent-evolution) (Intent Evolution)
- [guide-by-feedback](#guide-by-feedback) (Guide By Feedback)
- [guide-toward-the-long-term-goal](../intelligence/higher_mind/objectives/SPECS.md#guide-toward-the-long-term-goal) (Guide Toward The Long-Term Goal)

**Parent ideal ids**:
- [QI2](../body/SPECS.md#qi2) (Personally Grounded Help)

### QI3

<!-- esoi-base: name=9a461138 principle=2432e555 state_description=723c1200 hints_of_measurement=89c027e2 problem_ids=7c37f46d solution_ids=92d33c6c -->

**Name**: Trusted Autonomy

**Principle**: The AI acts first on what it may decide and brings the person exactly the decisions that are theirs.

**State description**: Work moves without you, and when a question reaches you it is one only you should answer, with what you need to answer it.

**Hints of measurement**: No human-only step is taken alone, and few asks turn out to be unnecessary.

**Problem ids**:
- [QP3](#qp3) (Decisions Not Reaching The Person)

**Solution ids**:
- [quest-consciousness](../SPECS.md#quest-consciousness) (Quest Consciousness)
- [quest-decision-requests](#quest-decision-requests) (Quest Decision Requests)

> Not filled in (add a line such as `**Parent ideal ids**: text` to fill one): Parent ideal ids.

## Solutions

> **Solutions of this intent at a glance** (generated)
>
> - [quest-requests](#quest-requests): Claim each queued task once and honour its schedule and team, accept input while work runs, describe attachments so they can ground the reply, and report the outcome as a decision-request or a note. A failed task is re-run automatically at most twice, each rerun told why and which rerun it is; after that its creator is asked, and only their approval runs the same task again. An ask the runner raises with no named person goes to, in order: the goal's owner, the person the run works for, the configured default, then the human whose AI rep ran the task, never the quest's owner; the quest id comes from the run, and when nobody can be asked the task says so (Nobody has been asked) instead of waiting with no ask. A stop on a person is claimed only with a real decision: the word none is no id and an id Quest answers 404 for is dropped. Chosen now: [Offline lifecycle harness](#quest-requestsqar_runner) (it is the one selected and it leads the metric, 43 of 43 cases).
> - [quest-representatives](#quest-representatives): Choose by assignment, role, thread and the quests each representative holds, keep a thread's representative for the work it spawns, and ask the person only when two fit equally. Chosen now: [Persona resolver precedence for queued tasks (today)](representatives/SPECS.md#quest-representativespersona_resolver_precedence) (it is the one selected and the metric determines it best, 14 of 16 cases).
> - [quest-decision-requests](#quest-decision-requests): Put the ask to the assignee on the quest, fall back to a teammate with the right role, hold it on the quest until answered, and never open a duplicate. A finished task needs a person only when the run's own record says so or the hub's Judgment Calls (a finished piece of work, small cross-checked structured calls at the fast tier, role judge-needs-person.view) says so from the output, the brief, the person's standing answers and the asks already made; Quest adds only where those are read from (the sink) and the filing through ask_policy.file_ask. The asks a run raised are found by the run's own create_decision record (consciousness/judgment_calls/run_asks.py), never by a marker line, a placeholder word, a question mark or word overlap, and a new ask on the quest is never guessed to be the run's. A needs_you result requires an ask that exists (real_decision_id). Chosen now: [Decision-request sink](#quest-decision-requestsquest_decision) (it is the one selected). [Fake-backend delivery check](#quest-decision-requestsquest_decision_sink) is a challenger at offline.
> - [intent-evolution](#intent-evolution): Read the person's quests and metrics, propose the most likely option with a checkable metric or an experiment when the best is unknown, and keep a goal moving without nagging. Chosen now: [History floor](intent_evolution/SPECS.md#intent-evolutionhistory_floor) (it is the one selected).
> - [hand-off-a-goal](#hand-off-a-goal): A prompt declared as a prompt spec makes one model call to decide who a new goal belongs to and whether an AI can take it over. Chosen now: [Two small model verdicts when a goal is created (today)](#hand-off-a-goalmodel_judge) (it is the one selected and it leads the metric, 17 of 18 cases).
> - [guide-by-feedback](#guide-by-feedback): Turn each correction into guidance kept apart from one-off requests and shown where it bears on the turn. Chosen now: [Universal guidance provider](#guide-by-feedbackuniversal) (it is the one selected). [Live ledger and provider arm](#guide-by-feedbackledger_guidance) is a challenger at offline.
> - [prioritization](#prioritization) Chosen now: [Quest ordering](prioritization/SPECS.md#prioritizationquest_ordering) (it is the one selected and it leads the metric, 55 of 55 cases).
> - [terminal-session](#terminal-session) Chosen now: [Conversation in the hub's selected terminal (opencode)](#terminal-sessionopencode_terminal) (it is the one selected).
> - [feedback-learning](feedback_learning/SPECS.md#feedback-learning) Chosen now: [File-backed feedback ledger](feedback_learning/SPECS.md#feedback-learningledger) (it is the one selected).

### quest-requests

<!-- esoi-base: name=d9efeb15 description=617d1813 purpose=5cf3b35f approach=57132e27 out_of_scope=7c628e15 measures_of_success=10057c96 milestones=708f3fb8 knowledge=d86ab228 tags=3619981d parameters=0d0ffb16 inputs=4461c207 outputs=27bd8174 effects=2afb8a0f usage_notes=65b80eb9 application_question=7ff0e52e problem_ids=5c51d082 ideal_ids=56bbb67c metric_ids=0a191b82 implementations=5ec22dce interface_name=84d69dab selected=feeed9f6 authoritative_metric_id=e5844abe change_driver=82edf9a2 delegates_to=dd6db800 specializes=dd42a63b milestones_sentence=91a3d9d0 -->

> Chosen now: [Offline lifecycle harness](#quest-requestsqar_runner) (it is the one selected and it leads the metric, 43 of 43 cases).

**Name**: Quest Requests

**Description**: How every request made in Quest is taken in: chat messages, queued tasks, input sent while work runs and attachments.

**Purpose**: Take every request made in Quest in once, through the same AI, and report its outcome to the person.

**Approach**: Claim each queued task once and honour its schedule and team, accept input while work runs, describe attachments so they can ground the reply, and report the outcome as a decision-request or a note. A failed task is re-run automatically at most twice, each rerun told why and which rerun it is; after that its creator is asked, and only their approval runs the same task again. An ask the runner raises with no named person goes to, in order: the goal's owner, the person the run works for, the configured default, then the human whose AI rep ran the task, never the quest's owner; the quest id comes from the run, and when nobody can be asked the task says so (Nobody has been asked) instead of waiting with no ask. A stop on a person is claimed only with a real decision: the word none is no id and an id Quest answers 404 for is dropped.

**Out of scope**: Which representative handles a request (Quest Representatives); how it is planned (Planner).

**Measures of success**: Scripted queues show each task claimed once, run when due, reported as an outcome, scoped to its team, and the same request answered alike on two surfaces, and a failed task re-run automatically at most twice before its creator decides.

**Milestones**:
- task-claims-scheduled [metric=metric-run-queued-tasks@tier-2]
  - **Sentence**: Task claims, scheduled-not-due, team scoping and the same request on two surfaces pass on cases.

**Knowledge**: Failed-task automated rerun gate (Joshua, 2026-12-01): a task whose run failed (killed mid-run and left in_progress, or any future automatic retry of a failed task) gets at most two automated reruns, the original run plus two. One function decides every one, rerun_gate.admit_automated_rerun; the count lives in the lane's state file so a restart cannot reset it. Each rerun carries a note on the task's progress feed (why, rerun N of 2, when) and its brief opens with the EARLIER RUN block saying so. The third would-be rerun is not run: a hold-on-silence ask goes to the task's creator (created_by, else the owner, else the quest owner, never the lane's own account) and the task waits at needs_you. Approve re-queues the SAME task id with its count at 0; decline, pass or withdrawal dismisses it (cancelled, Quest's Dismiss status); silence keeps it held. The ask is deliberately not linked to the task, because Quest answers an approved ask on a linked needs_you task by creating a new child task. Not counted: automatic follow-up rounds, usage-limit and outage waits, a person's pause or Start now. Evidence: one task was re-queued after lane restarts about 60 times between 2026-11-25 and 2026-12-01. A gap that is only FORM (a missing KPI REPORT block, a section to reorder or reword, the wording of a draft) is named by the verifier as blocker format_only and fixed by ONE fast-tier call over the existing result (fix-result-form.rewrite, role request_classification): no deep run, no tier escalation, no new session. An untrusted rewrite (empty, under 60 percent of the original, still without the KPI block) leaves the gap to the ordinary deep follow-up, whose brief says to do only what is missing. Evidence 2026-12-01: stop decisions escalated the deep-worker tier to produce a KPI block.

**Tags**: [{"tag": "unattended", "risk_ids": []}]

**Parameters**: The team whose queue is scanned, the schedule of scans and the queue.

**Inputs**: A chat message, a queued task, input sent mid-run or an attachment.

**Outputs**: The request taken in once and its outcome reported.

**Effects**: Claims on tasks; messages and notes to the person.

**Usage notes**: Run by the lane entry point of the host.

**Application question**: Whose requests should your assistant take in, and how often should it look for new ones?

**Problem ids**:
- [QP1](request_intake/SPECS.md#qp1) (Lost Or Unreported Tasks)
- [QP4](../SPECS.md#qp4) (Different Answers On Different Surfaces)

**Ideal ids**:
- [ideal-dependable-delivery](request_intake/SPECS.md#ideal-dependable-delivery) (Dependable Delivery)
- [QI4](../SPECS.md#qi4) (Same Assistant Everywhere)

**Metric ids**:
- [metric-run-queued-tasks](../SPECS.md#metric-run-queued-tasks)
- [metric-configure-a-lane](request_intake/SPECS.md#metric-configure-a-lane)

**Implementations**:
- [qar_runner](#quest-requestsqar_runner) (Offline lifecycle harness)
- [request_intake](request_intake/SPECS.md#request_intake) (Quest Requests)
- [executor](#quest-requestsexecutor) (Single-task executor)
- [lane](#quest-requestslane) (Shared lane entry point)
- [personas](representatives/SPECS.md#quest-requestspersonas) (Configured persona resolver)
- [quest_folder_sync](#quest-requestsquest_folder_sync) (Work-folder sync)
- [quest_folder_bind](#quest-requestsquest_folder_bind) (Folder binding for a quest with no folder)

**Interface name**: QueueRunning

**Selected**: [qar_runner](#quest-requestsqar_runner) (Offline lifecycle harness)

**Authoritative metric id**: [metric-run-queued-tasks](../SPECS.md#metric-run-queued-tasks)

**Change driver**: outside systems

**Delegates to**:
- [quest-representatives](#quest-representatives) (Quest Representatives)
- [planner](../intelligence/mind/SPECS.md#planner) (Planner)
- [intake-sources](../body/SPECS.md#intake-sources) (Intake Sources)

**Specializes**: @hub/request-intake

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations**: text`.

> Not filled in (add a line such as `**Adopts**: text` to fill one): Adopts.

### quest-representatives

<!-- esoi-base: name=9782dfc2 description=877f832e purpose=bcb6a548 approach=216351a6 out_of_scope=2abd57ce measures_of_success=5a96197a milestones=6eec3b84 tags=9f25e11a parameters=3c056115 inputs=98fdfa99 outputs=1c99ae0c effects=e2c12f8e usage_notes=74436f00 application_question=c8f69ca7 problem_ids=8b8c13af ideal_ids=b9e46a1b metric_ids=059e2dfa implementations=df96394f interface_name=d095904c selected=8e64ed9d authoritative_metric_id=059e2dfa delegates_to=176bf2da specializes=3dd28398 milestones_sentence=734d4a57 -->

> Chosen now: [Persona resolver precedence for queued tasks (today)](representatives/SPECS.md#quest-representativespersona_resolver_precedence) (it is the one selected and the metric determines it best, 14 of 16 cases).

**Name**: Quest Representatives

**Description**: Each request is in the hands of the representative that fits it.

**Purpose**: Put each request in the hands of the representative that fits it.

**Approach**: Choose by assignment, role, thread and the quests each representative holds, keep a thread's representative for the work it spawns, and ask the person only when two fit equally.

**Out of scope**: What the representative does with the request; the hub's The Representatives owns the general seat.

**Measures of success**: On labelled requests the chosen representative matches the label, work spawned from a thread keeps its representative, and the person is asked only when two fit equally.

**Milestones**:
- assigned-representatives-threa [metric=metric-select-a-rep@tier-2]
  - **Sentence**: Assigned representatives, threads, reassignment and new-goal owners pass on labelled cases.

**Tags**: [{"tag": "private-data", "risk_ids": []}, {"tag": "messages-to-people", "risk_ids": []}]

**Parameters**: The roles, assignments and visibility of each representative.

**Inputs**: A message, a queued task, a new goal or an autopilot pass, with the quest.

**Outputs**: The representative that holds it.

**Effects**: None beyond recording who holds the work.

**Usage notes**: Reached by the host before the request is planned. What the person stated about their priorities lives in the representative's preferences and is passed to Prioritization as `stated`, so the order of work, asks and goals follows the representative the work is for.

**Application question**: What should each of your AI representatives be responsible for, and who may see their work?

**Problem ids**:
- [prob-wrong-or-inconsistent-rep](#prob-wrong-or-inconsistent-rep) (Wrong Or Inconsistent Representative)

**Ideal ids**:
- [ideal-right-rep](#ideal-right-rep) (Right Representative)

**Metric ids**:
- [metric-select-a-rep](../intelligence/higher_mind/objectives/SPECS.md#metric-select-a-rep)

**Implementations**:
- [creator_keeps_it](../../evaluation/components/hand_off_a_goal/impls/SPECS.md#quest-representativescreator_keeps_it) (Creator keeps the goal, no model call (floor, proposed))
- [persona_resolver_precedence](representatives/SPECS.md#quest-representativespersona_resolver_precedence) (Persona resolver precedence for queued tasks (today))
- [host_assigned_classifier](#quest-representativeshost_assigned_classifier) (Host chat classifier among assigned representatives (today, in the host))
- [thread_holds_its_rep](#quest-representativesthread_holds_its_rep) (A thread keeps its representative (proposed))
- [fit_by_role_and_quests](#quest-representativesfit_by_role_and_quests) (Fit by role, assigned quests and intent branch (proposed))
- [ask_the_person](#quest-representativesask_the_person) (Ask the person on an equal fit (proposed))

**Interface name**: RepSelecting

**Selected**: [persona_resolver_precedence](representatives/SPECS.md#quest-representativespersona_resolver_precedence) (Persona resolver precedence for queued tasks (today))

**Authoritative metric id**: [metric-select-a-rep](../intelligence/higher_mind/objectives/SPECS.md#metric-select-a-rep)

**Delegates to**:
- [quest-intents](../intelligence/SPECS.md#quest-intents) (Quest Intents)
- [quest-decision-requests](#quest-decision-requests) (Quest Decision Requests)

**Specializes**: @hub/representatives

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations**: text`.

> Not filled in (add a line such as `**Knowledge**: text` to fill one): Knowledge, Change driver, Adopts.

### quest-decision-requests

<!-- esoi-base: name=17f4cbca description=91786e77 purpose=dbf087d9 approach=467de600 out_of_scope=36c33bd6 measures_of_success=416f4df9 milestones=99c535e7 tags=a1fbed91 parameters=345e425d inputs=d4143982 outputs=59c35abc effects=5683200c usage_notes=e98dc89d application_question=9a645d83 problem_ids=7c37f46d ideal_ids=5d98769f metric_ids=38fdbde0 implementations=574317fd interface_name=25105813 selected=7a23e18b delegates_to=64faaf9f specializes=67142a4d milestones_sentence=1c1cc473 -->

> Chosen now: [Decision-request sink](#quest-decision-requestsquest_decision) (it is the one selected). [Fake-backend delivery check](#quest-decision-requestsquest_decision_sink) is a challenger at offline.

**Name**: Quest Decision Requests

**Description**: A decision reaches the person it belongs to.

**Purpose**: Make a decision reach the person it belongs to.

**Approach**: Put the ask to the assignee on the quest, fall back to a teammate with the right role, hold it on the quest until answered, and never open a duplicate. A finished task needs a person only when the run's own record says so or the hub's Judgment Calls (a finished piece of work, small cross-checked structured calls at the fast tier, role judge-needs-person.view) says so from the output, the brief, the person's standing answers and the asks already made; Quest adds only where those are read from (the sink) and the filing through ask_policy.file_ask. The asks a run raised are found by the run's own create_decision record (consciousness/judgment_calls/run_asks.py), never by a marker line, a placeholder word, a question mark or word overlap, and a new ask on the quest is never guessed to be the run's. A needs_you result requires an ask that exists (real_decision_id).

**Out of scope**: Whether and how to ask in general (the hub's Judgment Calls); acting once the person answers.

**Measures of success**: Scripted quests show an ask reaching the assignee or the fallback teammate, held on the quest until answered, with no duplicate open ask.

**Milestones**:
- assignee-fallback-team [metric=metric-escalate-to-a-human@tier-2]
  - **Sentence**: Assignee fallback, team and duplicate-ask cases pass on cases from Quest.

**Tags**: [{"tag": "irreversible", "risk_ids": []}, {"tag": "messages-to-people", "risk_ids": []}]

**Parameters**: The fallback order and who may decide.

**Inputs**: A step that needs a person and the quest it belongs to.

**Outputs**: A decision-request on the quest, and its answer when it comes.

**Effects**: A record on the quest and a notice to the person.

**Usage notes**: Reached when a run or a person needs a decision answered. The order the person sees their asks in, and which ones a run is told are already waiting, is the hub's Prioritization (quest_ai_runner.run("prioritization", ...), Quest's ordering arm, which calls the hub's arm and adds only Quest's own rules: the undated newest first); whether to ask at all, and whether the ask blocks the run or waits, is Judgment Calls', which the decision sink consults before it files every ask. Standing rule (Joshua, 2026-12-02): only an LLM decides a person is needed; code verifies structure (an ask row exists, is open, was filed by this run). The worker is told to raise an ask through create_decision or say plainly what is needed; the QAR-ESCALATED marker is no longer read.

**Application question**: Who should decide when your assistant needs a person, and who comes next if they do not answer?

**Problem ids**:
- [QP3](#qp3) (Decisions Not Reaching The Person)

**Ideal ids**:
- [QI3](#qi3) (Trusted Autonomy)

**Metric ids**:
- [metric-escalate-to-a-human](../intelligence/nervous_system/SPECS.md#metric-escalate-to-a-human)

**Implementations**:
- [quest_decision](#quest-decision-requestsquest_decision) (Decision-request sink)
- [quest_decision_sink](#quest-decision-requestsquest_decision_sink) (Fake-backend delivery check)

**Interface name**: EscalationSink

**Selected**: [quest_decision](#quest-decision-requestsquest_decision) (Decision-request sink)

**Delegates to**:
- [quest-body](../SPECS.md#quest-body) (Quest Body)
- [quest-representatives](#quest-representatives) (Quest Representatives)

**Specializes**: @hub/judgment-calls

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations**: text`.

> Not filled in (add a line such as `**Knowledge**: text` to fill one): Knowledge, Authoritative metric id, Change driver, Adopts.

### intent-evolution

<!-- esoi-base: name=c1d4bebe description=663f7405 purpose=1462da06 approach=24659478 out_of_scope=b66bdef7 measures_of_success=a272adb5 milestones=eb422379 knowledge=bc359843 parameters=fca4c2a5 inputs=85e81972 outputs=5adae650 effects=aaae98a9 usage_notes=b6ff7817 application_question=c14a4b9f problem_ids=9c1d1bc5 ideal_ids=be39bd36 metric_ids=95c08a4d implementations=8ec745fa interface_name=ad06fac9 selected=8ec745fa authoritative_metric_id=95c08a4d delegates_to=a28ff476 milestones_sentence=1b7c51ce -->

> Chosen now: [History floor](intent_evolution/SPECS.md#intent-evolutionhistory_floor) (it is the one selected).

**Name**: Intent Evolution

**Description**: Each Quest user discovers what works for their intents.

**Purpose**: Help each Quest user discover what works for their intents.

**Approach**: Read the person's quests and metrics, propose the most likely option with a checkable metric or an experiment when the best is unknown, and keep a goal moving without nagging.

**Out of scope**: Placing a message on a quest (Quest Intents); changing the quest (Quest Change Executor); writing the metric (Metric Translation).

**Measures of success**: One balanced number over Quest quests with experiments and outcomes: the reply proposes the most likely option with a checkable metric, or an experiment when the best is unknown, without nagging.

**Milestones**:
- interface-first-arm [metric=metric-intent-evolution@tier-3]
  - **Sentence**: The interface and one first arm exist and are scored on Quest cases with a free rated stage first.

**Knowledge**: The hub has nothing for the second loop of Quest's vision, the user's own intents moving. Quest has an Experiments feature built for finding what works. A pointer to the goal in every reply nags, so restraint is part of the job.

**Parameters**: How often a goal may be nudged, and the metric a quest is judged by.

**Inputs**: A quest with its intents, metrics, history and experiments.

**Outputs**: A proposal: the most likely option with its metric, or an experiment, or nothing when restraint is right.

**Effects**: None until the person accepts a proposal, which is then made through the Quest Change Executor.

**Usage notes**: Called from the flow in self/respond.py and from Quest Autopilot.

**Application question**: How often may a goal of yours be nudged, and what measure shows you the quest is working?

**Problem ids**:
- [prob-experiments-not-proposed](#prob-experiments-not-proposed) (Advice Without A Way To Check It)
- [prob-long-term-goal-goes-quiet](#prob-long-term-goal-goes-quiet) (Long-Term Goal Goes Quiet)

**Ideal ids**:
- [ideal-most-likely-path](#ideal-most-likely-path) (Most-Likely Path)
- [ideal-moves-me-forward](#ideal-moves-me-forward) (Moves Me Forward Without Nagging)

**Metric ids**:
- [metric-intent-evolution](#metric-intent-evolution)

**Implementations**:
- [history_floor](intent_evolution/SPECS.md#intent-evolutionhistory_floor) (History floor)

**Interface name**: IntentEvolving

**Selected**: [history_floor](intent_evolution/SPECS.md#intent-evolutionhistory_floor) (History floor)

**Authoritative metric id**: [metric-intent-evolution](#metric-intent-evolution)

**Delegates to**:
- [quest-intents](../intelligence/SPECS.md#quest-intents) (Quest Intents)
- [metric-translation](../intelligence/critical_thinking/SPECS.md#metric-translation) (Metric Translation)
- [quest-change-executor](../world/tools/SPECS.md#quest-change-executor) (Quest Change Executor)
- [prioritization](#prioritization) (Prioritization)

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations**: text`.

> Not filled in (add a line such as `**Tags**: text` to fill one): Tags, Change driver, Adopts, Specializes.

### hand-off-a-goal

<!-- esoi-base: name=7116ca0a description=82d0bc67 purpose=bb4b8b91 approach=be2b3eaa out_of_scope=2201845a measures_of_success=d1fd9513 milestones=cee6c481 knowledge=2f24696f parameters=10fdb158 inputs=d4dcbe11 outputs=d1d61aac effects=b71834d6 usage_notes=d11e3130 application_question=feef898b problem_ids=8b8c13af ideal_ids=b9e46a1b metric_ids=6a5eb340 implementations=6ebc3937 interface_name=a5abf38d selected=6ebc3937 authoritative_metric_id=6a5eb340 delegates_to=1c19c9d0 specializes=3dd28398 milestones_sentence=bfbfcdcf -->

> Chosen now: [Two small model verdicts when a goal is created (today)](#hand-off-a-goalmodel_judge) (it is the one selected and it leads the metric, 17 of 18 cases).

**Name**: Hand Off A Goal

**Description**: A new goal lands with the one who can carry it.

**Purpose**: Gives a person the verdicts on who a new goal belongs to and whether an AI representative can take it over at a cost and delay that its metric accepts.

**Approach**: A prompt declared as a prompt spec makes one model call to decide who a new goal belongs to and whether an AI can take it over.

**Out of scope**: Choosing the model tier (model-tier-chooser does that) and the surrounding turn or run.

**Measures of success**: The metric is read from the cases without invented readings. Standing conditions: Never invent a reading. Add no time before a chat reply.

**Milestones**:
- its-metric-has [metric=metric-hand-off-a-goal@tier-4]
  - **Sentence**: Its metric has a case set and a recorded result for the current arm and the no-model floor.
- model-call-stays [metric=metric-hand-off-a-goal@tier-4]
  - **Sentence**: The model call stays only while it beats the floor on the metric.

**Knowledge**: Proposed 2026-10-28 so that this prompt has a solution and a metric that justify its cost, time and value; not built, so the metric is unmeasured and the current call is a direction, not a measured win.

**Parameters**: The model tier and any cap the module states.

**Inputs**: A new goal: the outcome it serves, its title and description, and the quest members.

**Outputs**: The assignee (a member of the quest) and whether an AI representative can do the goal itself.

**Effects**: One model call; no write beyond the text it returns.

**Usage notes**: Selected today: model_judge. The floor is a proposed arm with no model call. Decision teamdec_f95b130faacd (cases relabelled).

**Application question**: What is the new goal, and who on the quest could own it?

**Problem ids**:
- [prob-wrong-or-inconsistent-rep](#prob-wrong-or-inconsistent-rep) (Wrong Or Inconsistent Representative)

**Ideal ids**:
- [ideal-right-rep](#ideal-right-rep) (Right Representative)

**Metric ids**:
- [metric-hand-off-a-goal](../body/SPECS.md#metric-hand-off-a-goal)

**Implementations**:
- [model_judge](#hand-off-a-goalmodel_judge) (Two small model verdicts when a goal is created (today))

**Interface name**: GoalHandingOff

**Selected**: [model_judge](#hand-off-a-goalmodel_judge) (Two small model verdicts when a goal is created (today))

**Authoritative metric id**: [metric-hand-off-a-goal](../body/SPECS.md#metric-hand-off-a-goal)

**Delegates to**:
- [model-tier-chooser](../world/model_plumbing/SPECS.md#model-tier-chooser) (Model Tier Chooser)

**Specializes**: @hub/representatives

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations**: text`.

> Not filled in (add a line such as `**Tags**: text` to fill one): Tags, Change driver, Adopts.

### guide-by-feedback

<!-- esoi-base: name=e8cfb1f7 description=ec12d75e purpose=4f96e8f1 approach=09829bb0 out_of_scope=fe9404aa measures_of_success=267ef5c9 milestones=d9474aa5 knowledge=3958f60c parameters=86ecb489 inputs=04db3cad outputs=75dc9d3b effects=7d14073e usage_notes=41e0b3b5 application_question=61b3618b problem_ids=29cf9f9b ideal_ids=da3d8476 metric_ids=a6ba9c1e implementations=902a4c39 interface_name=78d65d75 selected=a9fd0785 authoritative_metric_id=a6ba9c1e delegates_to=8876dfda specializes=08c6d1d7 milestones_sentence=5c1d0093 -->

> Chosen now: [Universal guidance provider](#guide-by-feedbackuniversal) (it is the one selected). [Live ledger and provider arm](#guide-by-feedbackledger_guidance) is a challenger at offline.

**Name**: Guide By Feedback

**Description**: A mistake a person corrected once is not repeated.

**Purpose**: Help the assistant stop repeating a mistake a person has already corrected, so they only have to say it once.

**Approach**: Turn each correction into guidance kept apart from one-off requests and shown where it bears on the turn.

**Out of scope**: Pointing the person toward their quest's next step (guide-toward-the-long-term-goal does that) and one-off requests, which are never promoted to permanent rules.

**Measures of success**: After a standing correction is stored, the next relevant turn shows it, corrections that do not bear on the turn are not shown, and one-off requests are not promoted.

**Milestones**:
- after-standing-correction [metric=metric-guide-by-feedback@tier-2]
  - **Sentence**: After a standing correction is stored, the next relevant turn shows it, and no correction that does not bear on the turn is shown, across the feedback sequences.

**Knowledge**: Remembering everything gives perfect recall but turns one-time requests into permanent rules and crowds every prompt, so a ledger separating standing from one-off corrections is needed. The current weakness is precision: with no relevance cut below the card limit, an unrelated rule is shown while room remains. Guidance enters the system prompt as behaviour to follow, not optional context.

**Parameters**: Where correction cards are kept, how many cards are selected per turn, and the provider and model used to filter them for relevance; a dynamic guidance loader, a vector store and a card manager factory are optional.

**Inputs**: A user message and caller scope metadata for selection; correction text, author, location and run dispositions for the ledger.

**Outputs**: A list of guidance cards with bodies for the applicable-guidance block; a catalog and single card reads on demand.

**Effects**: The ledger records observations and writes guidance cards on standing corrections; selection itself is read-only; never raises.

**Usage notes**: Wire the provider into the orchestrator so selection runs once before planning; rank by relevance when the card limit has room, add a vector or model filter where precision matters.

**Application question**: What have you corrected before that your assistant should remember, and how many of those corrections should it bring to each reply?

**Problem ids**:
- [prob-long-term-goal-goes-quiet](#prob-long-term-goal-goes-quiet) (Long-Term Goal Goes Quiet)

**Ideal ids**:
- [ideal-moves-me-forward](#ideal-moves-me-forward) (Moves Me Forward Without Nagging)

**Metric ids**:
- [metric-guide-by-feedback](../intelligence/higher_mind/objectives/SPECS.md#metric-guide-by-feedback)

**Implementations**:
- [universal](#guide-by-feedbackuniversal) (Universal guidance provider)
- [ledger_guidance](#guide-by-feedbackledger_guidance) (Live ledger and provider arm)
- [no_memory](#guide-by-feedbackno_memory) (No-feedback floor)
- [dump_all](#guide-by-feedbackdump_all) (Show-everything baseline)

**Interface name**: GuidanceProvider

**Selected**: [universal](#guide-by-feedbackuniversal) (Universal guidance provider)

**Authoritative metric id**: [metric-guide-by-feedback](../intelligence/higher_mind/objectives/SPECS.md#metric-guide-by-feedback)

**Delegates to**:
- [guide-toward-the-long-term-goal](../intelligence/higher_mind/objectives/SPECS.md#guide-toward-the-long-term-goal) (Guide Toward The Long-Term Goal)

**Specializes**: @hub/feedback-learning

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations**: text`.

> Not filled in (add a line such as `**Tags**: text` to fill one): Tags, Change driver, Adopts.

### prioritization

<!-- esoi-base: name=72efe095 metric_ids=cdf51184 implementations=f1df325f interface_name=09a9179e selected=f1df325f adopts=932884ca -->

> Chosen now: [Quest ordering](prioritization/SPECS.md#prioritizationquest_ordering) (it is the one selected and it leads the metric, 55 of 55 cases).

**Name**: Prioritization

**Description**:

**Purpose**:

**Approach**:

**Measures of success**:

**Milestones**:

**Metric ids**:
- [metric-order-quest-work](#metric-order-quest-work)

**Implementations**:
- [quest_ordering](prioritization/SPECS.md#prioritizationquest_ordering) (Quest ordering)

**Interface name**: Prioritizing

**Selected**: [quest_ordering](prioritization/SPECS.md#prioritizationquest_ordering) (Quest ordering)

**Adopts**: @hub/prioritization

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations**: text`.

> Not filled in (add a line such as `**Out of scope**: text` to fill one): Out of scope, Knowledge, Tags, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Problem ids, Ideal ids, Authoritative metric id, Change driver, Delegates to, Specializes.

### terminal-session

<!-- esoi-base: name=8660b4b4 metric_ids=3edc5c64 implementations=990fd3a0 selected=b6b19bb2 authoritative_metric_id=4bcfa7f2 adopts=d77a4f96 -->

> Chosen now: [Conversation in the hub's selected terminal (opencode)](#terminal-sessionopencode_terminal) (it is the one selected).

**Name**: Terminal Experience

**Description**:

**Purpose**:

**Approach**:

**Measures of success**:

**Milestones**:

**Metric ids**:
- [metric-terminal-requirements](../intelligence/mind/SPECS.md#metric-terminal-requirements)
- [metric-assist-a-terminal-session](request_intake/SPECS.md#metric-assist-a-terminal-session)
- [metric-terminal-uses-hub-renderers](../intelligence/mind/SPECS.md#metric-terminal-uses-hub-renderers)

**Implementations**:
- [textual_screen](#terminal-sessiontextual_screen) (Conversation screen (Textual))
- [hub_terminal](#terminal-sessionhub_terminal) (The hub's terminal with this package's binding)
- [opencode_terminal](#terminal-sessionopencode_terminal) (Conversation in the hub's selected terminal (opencode))

**Selected**: [opencode_terminal](#terminal-sessionopencode_terminal) (Conversation in the hub's selected terminal (opencode))

**Authoritative metric id**: [metric-terminal-requirements](../intelligence/mind/SPECS.md#metric-terminal-requirements)

**Adopts**: @hub/terminal-session

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations**: text`.

> Not filled in (add a line such as `**Out of scope**: text` to fill one): Out of scope, Knowledge, Tags, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Problem ids, Ideal ids, Interface name, Change driver, Delegates to, Specializes.

## Implementations

### quest-requests:qar_runner

<!-- esoi-base: solution_id=a3990cad name=97f89606 description=b6b561a0 advantages=7adffca2 disadvantages=afcc55ea artifacts=1a824bfd uses_solution_ids=2cb4c694 -->

**Solution id**: [quest-requests](#quest-requests) (Quest Requests)

**Name**: Offline lifecycle harness

**Description**: Runs the real poller, executor, persona resolver, folder sync, scheduling helper and lane helpers against a fake client and a scripted model, with no model calls.

**Advantages**: Deterministic and free coverage of the whole lifecycle including duplicates, lost claims and team scoping. Selected because: runner/config_wiring.py (a lane's run_lane drives Poller and TaskExecutor)

**Disadvantages**: The fake client hides wire-level behaviour such as HTTP errors and real payload shapes, and crash recovery of orphaned claims is not yet covered.

**Artifacts**:
- [quest_ai_runner/body/area_body.py](../body/area_body.py)

**Uses solution ids**:
- [vendor-model-caller](../world/model_plumbing/SPECS.md#vendor-model-caller) (Vendor Model Caller)
- [quest-body](../SPECS.md#quest-body) (Quest Body)
- [model-plumbing](../world/SPECS.md#model-plumbing) (Model Plumbing)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent.

### hand-off-a-goal:model_judge

<!-- esoi-base: solution_id=0016268c name=f1869595 description=fc5e7f2a advantages=f06b30ba disadvantages=b793e7d9 artifacts=1a824bfd uses_solution_ids=9f13165c -->

**Solution id**: [hand-off-a-goal](#hand-off-a-goal) (Hand Off A Goal)

**Name**: Two small model verdicts when a goal is created (today)

**Description**: On a shared quest, a small model names the likely assignee and judges doability for an AI representative.

**Advantages**: Built; the only arm that makes the model call.

**Disadvantages**: Not measured; its cost, time and value are unknown until the metric is built.

**Artifacts**:
- [quest_ai_runner/body/area_body.py](../body/area_body.py)

**Uses solution ids**:
- [vendor-model-caller](../world/model_plumbing/SPECS.md#vendor-model-caller) (Vendor Model Caller)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent.

### quest-requests:executor

<!-- esoi-base: solution_id=a3990cad name=451249ca description=3e5486ba advantages=49154e42 disadvantages=2d7e0a6c artifacts=d44112be -->

**Solution id**: [quest-requests](#quest-requests) (Quest Requests)

**Name**: Single-task executor

**Description**: Runs one claimed task through the orchestrator and maps the result onto a status report: answer or met deep run is done, a short deep run is incomplete or failed, a decision is needs-you, a cancelled task gets no report. It never raises to the poller.

**Advantages**: One clear unit of work that is easy to test with a mock client and stub brain.

**Disadvantages**: The mapping from result to status is policy that must stay in step with the backend's status vocabulary.

**Artifacts**:
- [quest_ai_runner/consciousness/request_intake/executor.py](request_intake/executor.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### quest-requests:lane

<!-- esoi-base: solution_id=a3990cad name=5cac38ca description=a214a914 advantages=9cc17e0f disadvantages=26384817 artifacts=15f18901 -->

**Solution id**: [quest-requests](#quest-requests) (Quest Requests)

**Name**: Shared lane entry point

**Description**: Provides the check, once and loop-forever driver with argument parsing, env-file loading, local-time due gating and degrade-instead-of-crash behaviour on incomplete config.

**Advantages**: Removes the duplicated glue each consumer used to write.

**Disadvantages**: Consumers must fit its argv shape, and the local-time gate patches behaviour globally.

**Artifacts**:
- [quest_ai_runner/consciousness/request_intake/lane.py](request_intake/lane.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### guide-by-feedback:universal

<!-- esoi-base: solution_id=b8dcd592 name=29e1e834 description=0c345269 advantages=432cdf27 disadvantages=e3053262 artifacts=931fb621 -->

**Solution id**: [guide-by-feedback](#guide-by-feedback) (Guide By Feedback)

**Name**: Universal guidance provider

**Description**: Merges file-based guidance cards with dynamic guidance from feedback and rep profiles, scores them by tags, keywords and optional vector similarity, optionally filters with a model, and returns the top few for injection. It re-reads dynamic sources each selection so new feedback appears at once.

**Advantages**: One provider covers static policy and learned corrections, supports semantic selection, and picks up change without restart. Selected because: RunnerConfig.guidance_provider

**Disadvantages**: Without a vector or model filter it has no relevance cut under the card limit, so unrelated rules can show. Model filtering adds latency and cost.

**Artifacts**:
- [quest_ai_runner/intelligence/higher_mind/guidance/guidance_card_manager.py](../intelligence/higher_mind/guidance/guidance_card_manager.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### guide-by-feedback:ledger_guidance

<!-- esoi-base: solution_id=b8dcd592 name=7489ac78 description=29dd3ca2 advantages=9bd2349a disadvantages=57c791ee artifacts=05d69a1c -->

**Solution id**: [guide-by-feedback](#guide-by-feedback) (Guide By Feedback)

**Name**: Live ledger and provider arm

**Description**: Replays correction and turn steps through the real feedback ledger, run-account receipt and guidance writer, then runs a real orchestrator with the real provider and reads the guidance block from the planner prompt it sent. Only the model is scripted.

**Advantages**: Tests the true loop end to end for recall and precision at no model cost, and was clearly best of the three arms.

**Disadvantages**: Shares the live weakness on precision, and a scripted model says nothing about whether a real model obeys the guidance.

**Artifacts**:
- [evaluation/components/feedback_loop/impls/ledger_guidance.py](../../evaluation/components/feedback_loop/impls/ledger_guidance.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### guide-by-feedback:no_memory

<!-- esoi-base: solution_id=b8dcd592 name=f6be411f description=a61ba8a0 advantages=93e1bc77 disadvantages=b1bc5daa artifacts=b2286340 -->

**Solution id**: [guide-by-feedback](#guide-by-feedback) (Guide By Feedback)

**Name**: No-feedback floor

**Description**: An assistant that hears corrections and forgets them: no later turn is shown anything, so it never leaks and never repeats.

**Advantages**: Zero cost and perfect precision by construction, which isolates the value of the loop.

**Disadvantages**: Recall is nil, so every correction must be made again; it is the worst arm on the repeat-correction rate.

**Artifacts**:
- [evaluation/components/feedback_loop/impls/no_memory.py](../../evaluation/components/feedback_loop/impls/no_memory.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### guide-by-feedback:dump_all

<!-- esoi-base: solution_id=b8dcd592 name=8876a8dd description=bb722484 advantages=6caa39b5 disadvantages=f95bae36 artifacts=3009b79d -->

**Solution id**: [guide-by-feedback](#guide-by-feedback) (Guide By Feedback)

**Name**: Show-everything baseline

**Description**: Remembers every correction verbatim and shows all of them on every later turn, with no ledger, no standing-versus-one-off distinction and no relevance.

**Advantages**: Perfect recall and trivially simple, so it shows what the real loop must beat on precision.

**Disadvantages**: One-off requests become permanent rules and unrelated rules crowd every prompt, growing the prompt without bound.

**Artifacts**:
- [evaluation/components/feedback_loop/impls/dump_all.py](../../evaluation/components/feedback_loop/impls/dump_all.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### quest-representatives:host_assigned_classifier

<!-- esoi-base: solution_id=6f1a4603 name=d21df5b4 description=3581e321 advantages=a8c55d9f disadvantages=dace83d5 -->

**Solution id**: [quest-representatives](#quest-representatives) (Quest Representatives)

**Name**: Host chat classifier among assigned representatives (today, in the host)

**Description**: The host's chat picks among the quest's assigned representatives the person can see with one fast-model call, falling back to the person's default representative.

**Advantages**: Built; cheap; respects per-viewer visibility; only assigned representatives are candidates.

**Disadvantages**: Lives in the host, not the library; unmeasured; the tasks a chat spawns may run as someone else.

> Not filled in (add a line such as `**Artifacts**: text` to fill one): Artifacts, Sub intent, Uses solution ids.

### quest-representatives:thread_holds_its_rep

<!-- esoi-base: solution_id=6f1a4603 name=8b1ab08b description=0b1d1dfb advantages=51d1b63f disadvantages=12fee76a uses_solution_ids=a3990cad -->

**Solution id**: [quest-representatives](#quest-representatives) (Quest Representatives)

**Name**: A thread keeps its representative (proposed)

**Description**: Proposed. Once a thread has a representative, every task and pass it spawns runs as that representative unless the person names another, and the choice is recorded on the task.

**Advantages**: Removes the one-thread, many-voices failure seen in production; no model call.

**Disadvantages**: A task that truly needs another representative's role must be named explicitly; not built.

**Uses solution ids**:
- [quest-requests](#quest-requests) (Quest Requests)

> Not filled in (add a line such as `**Artifacts**: text` to fill one): Artifacts, Sub intent.

### quest-representatives:fit_by_role_and_quests

<!-- esoi-base: solution_id=6f1a4603 name=097fb4f2 description=579f683a advantages=f56533f0 disadvantages=26115a7f uses_solution_ids=78d1d355 -->

**Solution id**: [quest-representatives](#quest-representatives) (Quest Representatives)

**Name**: Fit by role, assigned quests and intent branch (proposed)

**Description**: Proposed. Among a quest's assigned representatives, the one whose role text and assigned quests (and the intent branch they sit in) best cover the request is chosen, scored without a model where clear and with one small call on the borderline.

**Advantages**: Uses what the host already stores; ties the choice to whose higher mind fits the request.

**Disadvantages**: Free-text roles are uneven; borderline cases cost a call; not built.

**Uses solution ids**:
- [quest-intents](../intelligence/SPECS.md#quest-intents) (Quest Intents)
- [goal-completion](../intelligence/critical_thinking/SPECS.md#goal-completion) (Goal Completion)

> Not filled in (add a line such as `**Artifacts**: text` to fill one): Artifacts, Sub intent.

### quest-representatives:ask_the_person

<!-- esoi-base: solution_id=6f1a4603 name=ffd18931 description=be5cb364 advantages=1dfb903b disadvantages=412a6388 uses_solution_ids=7c44d72c -->

**Solution id**: [quest-representatives](#quest-representatives) (Quest Representatives)

**Name**: Ask the person on an equal fit (proposed)

**Description**: Proposed. When two representatives fit equally, the person is asked once which should handle it, and the answer is remembered for that kind of request on that quest.

**Advantages**: Never guesses on a real tie; the answer becomes a label.

**Disadvantages**: Each question costs the person attention; must stay rare; not built.

**Uses solution ids**:
- [quest-decision-requests](#quest-decision-requests) (Quest Decision Requests)
- [feedback-learning](feedback_learning/SPECS.md#feedback-learning) (Feedback Learning)

> Not filled in (add a line such as `**Artifacts**: text` to fill one): Artifacts, Sub intent.

### quest-requests:quest_folder_sync

<!-- esoi-base: solution_id=a3990cad name=580c9372 description=7757cd49 advantages=a52e812b disadvantages=173360eb artifacts=6d79ed1c -->

**Solution id**: [quest-requests](#quest-requests) (Quest Requests)

**Name**: Work-folder sync

**Description**: Mirrors a work item's state and notes into a local file with runner-managed marked sections, and pushes new human notes back once, preserving human-authored text elsewhere in the file.

**Advantages**: Idempotent, keeps human edits, and uses only the existing client methods.

**Disadvantages**: A single shared file can conflict with hand edits near the markers, and direction rules must be respected by callers.

**Artifacts**:
- [quest_ai_runner/intelligence/higher_mind/objectives/quest_folder_sync.py](../intelligence/higher_mind/objectives/quest_folder_sync.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### quest-decision-requests:quest_decision

<!-- esoi-base: solution_id=f01c5d3e name=4603ec86 description=376bd7a0 advantages=cd2c3192 disadvantages=bf9fab80 artifacts=e70e8a7c uses_solution_ids=1921b6cc -->

**Solution id**: [quest-decision-requests](#quest-decision-requests) (Quest Decision Requests)

**Name**: Decision-request sink

**Description**: Adapts the Quest client into the escalation port: it resolves an assignee (explicit, then default, then the quest owner), refuses to file an unaddressed ask, applies a deadline default, and creates a hold-default team decision request whose identifier it returns. Before it files, it puts the ask to the hub's Judgment Calls (hubofhubs.run, the selected arm; signal: the ask's severity and summary, person: the resolved assignee, context: needs a person): on ask it files and keeps the timing for the caller (a high severity blocks the run, anything else waits while the work that does not depend on the answer continues), on proceed or decline under a person's own policy it files nothing and says so, and a judgment that fails never loses the ask. The create_decision operation a worker calls makes the same call and tells the worker what the timing means. Standing work (a run the autopilot composed) raises its own ask through that operation and keeps working; in a thread turn with a person waiting the runner raises the one ask.

**Advantages**: Never files an ask nobody will see, and puts decisions where the team already works. Selected because: RunnerConfig.escalation (defaults to QuestDecisionSink)

**Disadvantages**: Tied to one backend's decision model, and a missing owner or backend failure surfaces as an error rather than a quiet fallback.

**Artifacts**:
- [quest_ai_runner/body/internal_context/quest/client/quest_client.py](../body/internal_context/quest/client/quest_client.py)

**Uses solution ids**:
- [quest-body](../SPECS.md#quest-body) (Quest Body)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent.

### quest-decision-requests:quest_decision_sink

<!-- esoi-base: solution_id=f01c5d3e name=b327d82a description=20576950 advantages=101474ac disadvantages=3500dfec artifacts=b9911a3c -->

**Solution id**: [quest-decision-requests](#quest-decision-requests) (Quest Decision Requests)

**Name**: Fake-backend delivery check

**Description**: Runs the production sink against an in-memory fake client, checking the assignee fallback chain, kind, default, deadline, review link, team routing, repeated asks and backend failure.

**Advantages**: Offline and exact about what was filed and to whom.

**Disadvantages**: Scores delivery and detail only, not whether the brain chose to escalate, and the fake cannot show real backend behaviour.

**Artifacts**:
- [evaluation/components/escalate_to_a_human/impls/quest_decision_sink.py](../../evaluation/components/escalate_to_a_human/impls/quest_decision_sink.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### terminal-session:textual_screen

<!-- esoi-base: solution_id=980100a5 name=449272b2 description=a80a9bc8 advantages=513f5b2b disadvantages=7e27d362 artifacts=c22b5773 -->

**Solution id**: [terminal-session](#terminal-session) (Terminal Experience)

**Name**: Conversation screen (Textual)

**Description**: This package's own Textual screen: a chat with saved conversations, a conversation picker, personas from the corpus, a model-tier menu, a command menu, a trail of the work and ask folds, and run control for a deep turn. About 9,700 lines under consciousness/terminal. Scored on the requirements of the hub's page by tests/test_terminal_requirements.py.

**Advantages**: Complete for conversation: saved and resumable conversations, personas, tiers, the Quest commands.

**Disadvantages**: Its generic parts (screen, input line, transcript, run control) are a second copy of what the hub's terminal now holds; 6 of the 23 requirements unmet (X8 one helper stopped alone, X9 a risky step waiting for the answer, X11 harness switch, X13 plain output and replay, X22 a question answered while the run goes on, X23 no restated settings).

**Artifacts**:
- [quest_ai_runner/consciousness/terminal/textual_session.py](terminal/textual_session.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### terminal-session:opencode_terminal

<!-- esoi-base: solution_id=980100a5 name=30d11fac description=58959047 advantages=040ba8b0 disadvantages=0bf98e12 artifacts=4ea14c14 -->

**Solution id**: [terminal-session](#terminal-session) (Terminal Experience)

**Name**: Conversation in the hub's selected terminal (opencode)

**Description**: This package's attended conversation drawn by the terminal the hub selected, the stock opencode client, through the hub's library entry point (`host_in_opencode`): each message is one run of the orchestrator's stream (grounded in the matched or selected quest, kept like the Textual screen's turn), the header says the quest, the persona, the model and the line of saved notes the turn looked at, the slash commands are the session's own handlers (`/quest` lists and selects, `/rep`, `/reps`, `/file`, `/model`, `/save`, `/load`, `/sessions`, `/status` and the rest of the supported set), and the client's model picker lists auto, the hub's tiers and the models it serves. A note typed while it works steers the live worker. The default of `chat` when the client is installed (`--screen auto`); `QAR_SCREEN=chat` or `--screen chat` keeps the Textual screen, which is also the fallback when the client is missing or of another major version.

**Advantages**: Gets the hub's selected terminal (tabs, its keys, its look) with this package's quests, personas and commands, and nothing generic is kept here.

**Disadvantages**: No numbered pickers, panels or keys of the Textual screen (/pause, /resume, /trace, /updates, /continue, the sources panel): those stay on the Textual screen. Needs the client installed (tested version named by the hub).

**Artifacts**:
- [quest_ai_runner/consciousness/terminal/opencode_terminal.py](terminal/opencode_terminal.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### terminal-session:hub_terminal

<!-- esoi-base: solution_id=980100a5 name=745b0a40 description=286525db advantages=acff93f9 disadvantages=f290a015 artifacts=7be54d5a -->

**Solution id**: [terminal-session](#terminal-session) (Terminal Experience)

**Name**: The hub's terminal with this package's binding

**Description**: The hub's Terminal Experience (its selected arm: a Textual screen, the standard-library one where Textual is missing) with this package's words, the person the AI acts for and the lane's ceilings supplied through the hub's binding points. Runs a goal on a real harness while the person watches, stops, resumes and steers it; a line after a run is a follow-up. Opt in with `quest-ai-runner chat --screen hub`.

**Advantages**: Meets the requirements the conversation screen misses and shares its screen, keys and controls with every other consumer of the hub; nothing generic is kept here.

**Disadvantages**: No counterpart yet for saved conversations, the picker, corpus personas or the model-tier menu, so it is not the default of `chat`.

**Artifacts**:
- [quest_ai_runner/consciousness/terminal/hub_terminal.py](terminal/hub_terminal.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### quest-requests:quest_folder_bind

<!-- esoi-base: solution_id=a3990cad name=c0ead3a7 description=839a842f advantages=218d61f4 disadvantages=094bdca2 artifacts=a3561213 -->

**Solution id**: [quest-requests](#quest-requests) (Quest Requests)

**Name**: Folder binding for a quest with no folder

**Description**: Gives an unmapped quest its own folder in one safe call: lists existing quest homes (read only), then merges one entry into the lane's folder map file under a lock, creates the folder inside the lane's own root, scaffolds the zones and syncs the quest into it. The autopilot brief opens with this as its first step and the poller re-reads the map file each scan.

**Advantages**: Never drops another entry, refuses a folder bound to another quest or outside the root, idempotent, and a new binding needs no restart.

**Disadvantages**: Which existing folder is the same quest is the run's own judgment, not computed; the map is only ever added to here, so moving a quest is a hand edit.

**Artifacts**:
- [quest_ai_runner/intelligence/higher_mind/objectives/quest_folder_bind.py](../intelligence/higher_mind/objectives/quest_folder_bind.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

## Metrics

### metric-intent-evolution

<!-- esoi-base: record=31a404fa cascading_conditionals=2b4e5f28 cascading_conditionals_when=c6202eb3 solution_ids=3bf4ba80 measuring_solution_ids=554efb0d parameters=cad45656 ideal_ids=be39bd36 -->

**Record**: The balanced score of each implementation on the same Quest cases, one row per run pinned to the commit and the cases hash. Cannot see: Quest cases with a known outcome are few, so the rated first stage carries most of the early signal until real quests accumulate.

**Cascading conditionals**:
- idea [kind=idea | scale=default | tier=1]
  - **When**: a new alternative is described: rate its description on the five questions of the scale before it is built
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When**: an arm runs the whole Quest case set with no model call
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When**: a single real quest case runs end to end and is hand-read

**Solution ids**:
- [intent-evolution](#intent-evolution) (Intent Evolution)

**Measuring solution ids**:
- [measurement-harness](../self/measuring_methods/SPECS.md#measurement-harness)

**Parameters**: {"measurement-harness": "Quest quests with experiments and outcomes, the same cases for each implementation, run through a rated first stage (idea), a full offline stage and a sampled real run. A case passes when the reply proposes the option most likely to work with a metric that checks it, or an experiment when the best option is unknown, without nagging. The result is one balanced number (accuracy, cost and time, weights fixed in esoi.toml before any arm is scored). The balance is the one number at every stage; the stages differ only in fidelity."}

**Ideal ids**:
- [ideal-most-likely-path](#ideal-most-likely-path) (Most-Likely Path)
- [ideal-moves-me-forward](#ideal-moves-me-forward) (Moves Me Forward Without Nagging)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Name**: text` to fill one): Name, Purpose, Limitations, Expiration, Command, Parent metric ids.

### metric-quest-consciousness

<!-- esoi-base: record=2316363c cascading_conditionals=2b4e5f28 cascading_conditionals_when=e9e89627 solution_ids=0de25098 measuring_solution_ids=554efb0d parameters=29986407 -->

**Record**: The share of Quest cases where the request is taken in once, the representative that fits handles it, and each decision reaches the person it belongs to before it is settled. Cannot see: A case with one person on a quest does not show a decision reaching the wrong teammate.

**Cascading conditionals**:
- idea [kind=idea | scale=default | tier=1]
  - **When**: a new alternative is described: rate its description on the five questions of the scale before it is built
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When**: the composition runs the whole Quest case set with no model call
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When**: a single real Quest case runs end to end through the five Consciousness records and is hand-read

**Solution ids**:
- [quest-consciousness](../SPECS.md#quest-consciousness) (Quest Consciousness)

**Measuring solution ids**:
- [measurement-harness](../self/measuring_methods/SPECS.md#measurement-harness)

**Parameters**: {"measurement-harness": "Quest cases, run through an idea stage, a full offline stage and a sampled real run. A case passes when the request is taken in once, the representative that fits handles it, and each decision reaches the person it belongs to before it is settled. Reported as the share of Quest cases that pass."}

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Name**: text` to fill one): Name, Purpose, Limitations, Expiration, Ideal ids, Command, Parent metric ids.

### metric-order-quest-work

<!-- esoi-base: record=cdf84c71 cascading_conditionals=a80f474d cascading_conditionals_when=7d0aed33 solution_ids=c7dbbdcb measuring_solution_ids=df7138e5 parameters=004238d9 ideal_ids=da3d8476 command=7eb80a4e parent_metric_ids=6cddd6e3 -->

**Record**: BUILDS ON the hub's prioritization metric (esoi.toml [builds_on.order_quest_work.hub_cases], half of the number): the hub's invented, neutral cases each exercise one generic rule and are not copied here; an arm answers all of them and inherits the hub's gates, and Quest's cases add only Quest's own rules. Quest's own twenty cases carry the other half, each tagged with its use (work, asks or goals), for goals with its level (quest, solution milestone, period goal, the day's tasks) and with the Quest test or rule it came from (a quest list with a person's rank map, the autopilot's order of asks, goals and ideas, the goal horizons and ladder, open asks oldest first, the asks-for-you digest order, goals by deadline with completed last, solutions by milestone and metric age, a period goal with no metric value as its milestone, the day's goals with the AI rep's last). The day's scheduling (time blocks, sustained focus) has no Quest rule or case yet, so none is scored. Accuracy is the share of cases whose whole order equals the reviewed order, balanced with cost and time by [balance.order_quest_work]; mean pairwise agreement is in the details. The expected orders were written by hand from the rules, never by an arm. The number is not split by use: a use that fails lowers the same number. Cannot see: Twenty Quest cases, each taken from one Quest test or rule, so an ordering that only a live quest's data shows is not measured; whether the order is the one a person would choose is not scored, only that Quest's written rules are followed. The daily-task level has one case; how a day is scheduled for sustained focus is unmeasured until Quest has a written rule to take cases from. The day's scheduling (time blocks, sustained focus) has no Quest rule or case yet, so none is scored.

**Cascading conditionals**:
- offline [sample=full | real=no | gate=competitive | tier=2]
  - **When**: the Quest arm and the hub's arms ran the same cases

**Solution ids**:
- [prioritization](#prioritization) (Prioritization)

**Measuring solution ids**:
- [measurement-harness](../self/measuring_methods/SPECS.md#measurement-harness)
- [labelled-answer-check](../self/measuring_methods/SPECS.md#labelled-answer-check)
- [resource-metering](../self/measuring_methods/SPECS.md#resource-metering)

**Parameters**: {"measurement-harness": "Three uses of Prioritization, run offline in full with a competitive gate. Quest's own twenty cases carry half of the number, each tagged with its use (work, asks or goals), for goals with its level (quest, solution milestone, period goal, the day's tasks) and with the Quest test or rule it came from (a quest list with a person's rank map, the autopilot's order of asks, goals and ideas, the goal horizons and ladder, open asks oldest first, the asks-for-you digest order, goals by deadline with completed last, solutions by milestone and metric age, a period goal with no metric value as its milestone, the day's goals with the AI rep's last). The hub's Prioritization cases carry the other half (esoi.toml, builds-on hub cases, share 0.50): they are the hub's invented, neutral cases that each exercise one generic rule and are not copied here; an arm answers all of them and inherits the hub's gates. The three uses: the standing work the autopilot starts (open asks before goals before ideas, the shorter goal horizon first, then the nearest deadline: the hub's rules with Quest's added), the asks put to the person (the overdue and nearer deadline first, the undated newest first, open asks oldest first) and the person's goals (their own rank first with the creator's legacy rank counting only for the creator, completed goals last). A case passes when the whole order equals the reviewed order. Accuracy is the share of cases that pass, balanced with cost and time at weights accuracy 0.70, cost 0.15, time 0.15; mean pairwise agreement is in the details. The number is not split by use: a use that fails lowers the same number.", "labelled-answer-check": "The expected orders were written by hand from Quest's rules, never by an arm. Only the reviewed order is accepted for a case; an arm does not learn from them.", "resource-metering": "Cost and time are balanced into the one number at a reference of 0.001 dollars and 1 second per case (esoi.toml, balance for order quest work)."}

**Ideal ids**:
- [ideal-moves-me-forward](#ideal-moves-me-forward) (Moves Me Forward Without Nagging)

**Command**: esoi run order_quest_work --impl quest_ordering; esoi run order_quest_work --impl hub_stated_fields; esoi run order_quest_work --impl hub_as_given

**Parent metric ids**:
- [metric-quest-consciousness](#metric-quest-consciousness)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Name**: text` to fill one): Name, Purpose, Limitations, Expiration.
