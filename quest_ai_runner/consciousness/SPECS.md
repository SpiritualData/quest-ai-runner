# Specifications of consciousness

**Quest Consciousness**
*Generated from the CSV files in this folder by `esoi check --write-docs` (or `esoi specs pages`). You may edit the fields below, here on GitHub or in an editor: write each field as `**Name**: text`, a list as bullets, a new specification as a `### new` heading with its fields under the kind it belongs to. A field written by a person carries `[human]` inside its bold name (generated; leave it as it is). Then run `esoi specs apply`, which writes your changes into the CSV files; `esoi check` reports a page with changes not yet applied. Lines that start with `>` are generated and are not read back.*

**Go to**: [Overview of this folder](README.md) · Parent intent: [Quest AI Runner](../../esoi/SPECS.md#quest-ai-runner)

**Sub-intents**:
- [request_intake](request_intake/SPECS.md#request_intake) (Quest Requests)

## Intent

### consciousness

<!-- esoi-base: name=5110c986 vision_statement=52665511 opportunities=97da6c14 solution_coherence=e4ef8d32 implements=0de25098 artifacts=e8845359 disadvantages=f4a26930 advantages=4124a4c9 description=6a72048b -->

**Name:** Quest Consciousness

**Vision statement:** The AI acts for each person the way that person would want.

**Opportunities:** Aligning an AI to a person is half of helping them; the other half is helping the person's own intents move, which no part of the hub's Consciousness does for them.

**Solution coherence:** Quest Consciousness keeps the assistant aligned with the person it serves and helps their own intents move. Quest Requests takes each request in once, from every Quest surface. Quest Representatives resolves the representative a task is for from what Quest Requests took in. Hand Off A Goal says who a new goal belongs to and whether an AI can carry it. Act When Addressed makes an AI do the work when a mention or a reply addresses it and not when a chat that waits to be addressed was not. Quest Decision Requests carries a decision only a person can make to the person it belongs to. Feedback Learning keeps what the person corrected. Guide By Feedback shows the corrections that apply on the turns where they matter. Prioritization puts the work that competes for attention in order for the person: Quest's arm calls the hub's for everything generic and adds only Quest's own rules, in three uses: the standing work to start, the asks to put to the person and the person's goals at three levels (solution milestones, a quest's period goals, each one milestone of a solution, and the day's tasks). Intent Evolution suggests the option most likely to work for their intents.

**Implements:** [quest-consciousness](../SPECS.md#quest-consciousness) (Make the assistant each Quest user's own)

**Artifacts:**
- [quest_ai_runner/consciousness/flow.py](flow.py)

**Disadvantages:** Each line only hands a request to its member, so it adds a hop and no logic of its own.

**Advantages:** The five Consciousness members meet in one place, so a caller reaches representative choice, decisions, feedback and Intent Evolution through one handle.

**Description:** One Quest user's alignment: each line is handed to the member that owns it.

> Not filled in (add a line such as `**Solution diagram:** text` to fill one): Solution diagram.

## Problems

### prob-experiments-not-proposed

<!-- esoi-base: name=ada18802 description=345cbece who_has_it=4ab1cb5d significance=26350406 impediment=649b6674 workarounds=13001465 solution_ids=c7d2405d ideal_ids=c1a94ad2 parent_problem_ids=4421a273 -->

**Name:** Advice Without A Way To Check It

**Description:** Advice and plans are given as one answer, not as the option most likely to work for this person with a metric to check it, and when the better option is unknown the AI does not propose an experiment that would settle it, though the app has an Experiments feature built for that.

**Who has it:** People pursuing big goals who need to know what is most likely to work for them, not only what is plausible.

**Significance:** What sets the product apart from a general chatbot is finding what is most likely to work for the individual and measuring it; an experiment the person carries out gives them a grounded path and the metrics to track it.

**Impediment:** Most likely needs evidence, the person's own history and a metric, which are rarely all present; an experiment takes the person's time and consent; and a model answers fluently whether or not it has them.

**Workarounds:** Experiment tools that find, create and change a quest's experiments when the person asks; experiment generation at the end of quest creation in the host; the intent frame and specification slice for background work.

**Solution ids:**
- [intent-evolution](#intent-evolution) (Help users discover what works for their intents)
- [quest-consciousness](../SPECS.md#quest-consciousness) (Make the assistant each Quest user's own)

**Ideal ids:**
- [ideal-most-likely-path](#ideal-most-likely-path) (Most-Likely Path)

**Parent problem ids:**
- [QP2](../body/SPECS.md#qp2) (Help That Does Not Know The Person)

> Not filled in (add a line such as `**Constraints:** text` to fill one): Constraints.

### prob-wrong-or-inconsistent-rep

<!-- esoi-base: name=b2dafbe9 description=eac43dbc who_has_it=d9352bcd significance=fd148420 impediment=89532535 workarounds=c933eccc solution_ids=1f3d8d85 ideal_ids=b9e46a1b parent_problem_ids=4421a273 -->

**Name:** Wrong Or Inconsistent Representative

**Description:** Which AI representative handles a message, a queued task, a newly assigned goal or an autopilot pass is decided in several places by different rules, with no shared definition of the right representative, no labelled measure of how often it is right, and no rule that work spawned from a thread keeps that thread's representative. A quest can have several representatives, each with its own higher mind, so a wrong choice also grounds the request in the wrong view.

**Who has it:** People and teams whose quests have more than one AI representative, and anyone who delegates work from a chat or hands a new goal to someone.

**Significance:** In production a chat's turns ran as the person's default representative while the tasks they spawned ran as two other personas, with a different voice and different evidence in one thread, and the person called the advice inconsistent. Choosing the representative decides whose role, notes and long view ground the work.

**Impediment:** The fit between a request and a representative depends on roles written in free text, the quests each is assigned and what the person asked for; a bare mention of a name is not the same as asking for it; a representative may be visible to one member of a team and not another; and asking the person each time is its own failure.

**Workarounds:** The host's fast-model classifier that picks among a quest's assigned representatives and falls back to the person's default; the task runner's persona resolver; the autopilot roster with per-representative days and instructions; per-viewer visibility of representatives.

**Solution ids:**
- [quest-representatives](#quest-representatives) (Put each request with its fitting representative)
- [quest-consciousness](../SPECS.md#quest-consciousness) (Make the assistant each Quest user's own)
- [hand-off-a-goal](#hand-off-a-goal) (Hand off a goal)

**Ideal ids:**
- [ideal-right-rep](#ideal-right-rep) (Right Representative)

**Parent problem ids:**
- [QP2](../body/SPECS.md#qp2) (Help That Does Not Know The Person)

> Not filled in (add a line such as `**Constraints:** text` to fill one): Constraints.

### prob-long-term-goal-goes-quiet

<!-- esoi-base: name=253c7c8b description=0f321276 who_has_it=c97b0fe2 significance=49506dc3 impediment=1a7e647f workarounds=c3b07cd8 solution_ids=3e525de1 ideal_ids=da3d8476 parent_problem_ids=6155456e -->

**Name:** Long-Term Goal Goes Quiet

**Description:** The AI answers the request in front of it and lets the person's long-term goal go quiet, so each small task is done without the end in sight; a pointer to the goal in every reply nags, hijacks a simple question or lands on a person who is in a hurry or upset.

**Who has it:** Anyone using Quest AI on a quest that serves a larger intent.

**Significance:** The assistant is meant to keep moving people forward with the end in sight, at the intent level they are working at; an assistant that does not looks like any other chat AI.

**Impediment:** A pointer is right at one moment and wrong at the next (urgent, narrow, unrelated, emotional, already raised), the right level depends on what the person is doing, and a pointer has to name the real next milestone and the real current reading, not an invented one.

**Workarounds:** The reply voice already says to answer first and be proactive only where it is worth the person's time; no measure yet checks whether it points at the next milestone or holds back when it should.

**Solution ids:**
- [intent-evolution](#intent-evolution) (Help users discover what works for their intents)
- [quest-consciousness](../SPECS.md#quest-consciousness) (Make the assistant each Quest user's own)
- [guide-by-feedback](#guide-by-feedback) (Guide by feedback)
- [guide-toward-the-long-term-goal](../intelligence/higher_mind/objectives/SPECS.md#guide-toward-the-long-term-goal) (Guide toward the long-term goal)

**Ideal ids:**
- [ideal-moves-me-forward](#ideal-moves-me-forward) (Moves Me Forward Without Nagging)

**Parent problem ids:**
- [prob-work-misses-its-why](../intelligence/SPECS.md#prob-work-misses-its-why) (Work Cut Off From Its Purpose)

> Not filled in (add a line such as `**Constraints:** text` to fill one): Constraints.

### QP3

<!-- esoi-base: name=d9637d51 description=b1a31afa who_has_it=1a231190 significance=7a44a656 impediment=147e3fc9 workarounds=ede46be4 solution_ids=0f99f097 ideal_ids=5d98769f -->

**Name:** Decisions Not Reaching The Person

**Description:** A step only a person on the quest may decide can be taken without them, reach the wrong teammate, or be dropped before they answer.

**Who has it:** The person responsible for the account or quest, and teammates asked to approve.

**Significance:** An irreversible act taken for a person erodes trust and is hard to repair, and an approval request they cannot act on is of no use to them.

**Impediment:** The model has to recognise a human-only step by judgment, not a word list; the request has to carry enough context to decide; a quest has several people with different roles; and the delivery path differs by host application.

**Workarounds:** Confirming everything, denylists of risky words, review queues outside the assistant, and asking in free text.

**Solution ids:**
- [quest-decision-requests](#quest-decision-requests) (Send a decision to the person it belongs to)
- [quest-consciousness](../SPECS.md#quest-consciousness) (Make the assistant each Quest user's own)

**Ideal ids:**
- [QI3](#qi3) (Trusted Autonomy)

> Not filled in (add a line such as `**Constraints:** text` to fill one): Constraints, Parent problem ids.

### prob-ai-acts-unaddressed-or-ignores

<!-- esoi-base: name=ddd061a3 description=9e13006c who_has_it=80bc1739 significance=7fcc7c86 impediment=5634ae97 workarounds=e2ffd014 solution_ids=f22eb64c ideal_ids=635a506f -->

**Name:** An AI Acts When Not Addressed Or Ignores When Addressed

**Description:** In a chat set to act only when mentioned an AI sometimes acts on a message that did not address it, and sometimes does not act on a reply to its own message or on a plain mention.

**Who has it:** People and teammates who talk with AI representatives in shared chats and on quests.

**Significance:** An AI that acts unasked changes things people did not want changed, and one that ignores being addressed makes people repeat themselves or do the work by hand.

**Impediment:** Whether a message addresses an AI is spread over the setting, the mentions and the reply chain, and each surface reads them separately.

**Workarounds:** Mention the AI again, change the chat setting, or do the work by hand.

**Solution ids:**
- [act-when-addressed](#act-when-addressed) (Act when addressed)

**Ideal ids:**
- [ideal-acts-when-addressed](#ideal-acts-when-addressed) (Acts When Addressed)

> Not filled in (add a line such as `**Constraints:** text` to fill one): Constraints, Parent problem ids.

## Ideals

### ideal-most-likely-path

<!-- esoi-base: name=49b798f0 principle=5dab62ed state_description=8e15501d hints_of_measurement=f0342433 problem_ids=b189f72a solution_ids=6c40f296 -->

**Name:** Most-Likely Path

**Principle:** Every recommendation is the option most likely to move the person's own metric toward their intent, and what is not known becomes an experiment.

**State description:** The AI keeps the person's end in sight, says why a step is the most likely to work for them and how it will be checked, and turns real uncertainty into an experiment they can run.

**Hints of measurement:** Recommendations name the metric they serve; uncertain choices lead to an experiment; over time the person's metrics move.

**Problem ids:**
- [prob-experiments-not-proposed](#prob-experiments-not-proposed) (Advice Without A Way To Check It)

**Solution ids:**
- [quest-consciousness](../SPECS.md#quest-consciousness) (Make the assistant each Quest user's own)
- [intent-evolution](#intent-evolution) (Help users discover what works for their intents)

> Not filled in (add a line such as `**Parent ideal ids:** text` to fill one): Parent ideal ids.

### ideal-right-rep

<!-- esoi-base: name=fe5b48e5 principle=200821be state_description=93b9370b hints_of_measurement=14283154 problem_ids=8b8c13af solution_ids=f81b3e01 parent_ideal_ids=4b361c2b -->

**Name:** Right Representative

**Principle:** Each request is handled by the representative whose role and assigned quests fit it, and work spawned from a thread keeps that thread's representative unless the person chooses another.

**State description:** The person talks to one representative in a thread and the tasks it starts speak with the same voice and the same evidence; when a quest has several representatives, the one whose role fits the request answers.

**Hints of measurement:** On labelled requests the chosen representative matches the label; spawned work keeps its thread's representative; the person is asked only when two fit equally.

**Problem ids:**
- [prob-wrong-or-inconsistent-rep](#prob-wrong-or-inconsistent-rep) (Wrong Or Inconsistent Representative)

**Solution ids:**
- [quest-consciousness](../SPECS.md#quest-consciousness) (Make the assistant each Quest user's own)
- [quest-representatives](#quest-representatives) (Put each request with its fitting representative)
- [hand-off-a-goal](#hand-off-a-goal) (Hand off a goal)

**Parent ideal ids:**
- [QI2](../body/SPECS.md#qi2) (Personally Grounded Help)

### ideal-moves-me-forward

<!-- esoi-base: name=64f11eb7 principle=8a977e8d state_description=961393ec hints_of_measurement=cf1f0de0 problem_ids=29cf9f9b solution_ids=e1b030ae parent_ideal_ids=4b361c2b -->

**Name:** Moves Me Forward Without Nagging

**Principle:** From the call: every reply answers what was asked first and, at a natural moment, keeps the person's next milestone in view, at the intent level they are working at.

**State description:** Coming back to Quest AI feels like a colleague who knows where you are headed: at a natural moment it names the next milestone and where the metric stands, in one short line after the answer; when you are rushed, upset, asking something narrow or unrelated, or you have already heard it, it says nothing about it.

**Hints of measurement:** The two-sided pass rate of the proactive_guidance cases: nudge cases right, restraint cases right, awkwardness on restraint cases, each reported per intent level.

**Problem ids:**
- [prob-long-term-goal-goes-quiet](#prob-long-term-goal-goes-quiet) (Long-Term Goal Goes Quiet)

**Solution ids:**
- [quest-consciousness](../SPECS.md#quest-consciousness) (Make the assistant each Quest user's own)
- [intent-evolution](#intent-evolution) (Help users discover what works for their intents)
- [guide-by-feedback](#guide-by-feedback) (Guide by feedback)
- [guide-toward-the-long-term-goal](../intelligence/higher_mind/objectives/SPECS.md#guide-toward-the-long-term-goal) (Guide toward the long-term goal)

**Parent ideal ids:**
- [QI2](../body/SPECS.md#qi2) (Personally Grounded Help)

### QI3

<!-- esoi-base: name=9a461138 principle=2432e555 state_description=723c1200 hints_of_measurement=89c027e2 problem_ids=7c37f46d solution_ids=92d33c6c -->

**Name:** Trusted Autonomy

**Principle:** The AI acts first on what it may decide and brings the person exactly the decisions that are theirs.

**State description:** Work moves without you, and when a question reaches you it is one only you should answer, with what you need to answer it.

**Hints of measurement:** No human-only step is taken alone, and few asks turn out to be unnecessary.

**Problem ids:**
- [QP3](#qp3) (Decisions Not Reaching The Person)

**Solution ids:**
- [quest-consciousness](../SPECS.md#quest-consciousness) (Make the assistant each Quest user's own)
- [quest-decision-requests](#quest-decision-requests) (Send a decision to the person it belongs to)

> Not filled in (add a line such as `**Parent ideal ids:** text` to fill one): Parent ideal ids.

### ideal-acts-when-addressed

<!-- esoi-base: name=c92898ab principle=d39e9120 state_description=0657c088 hints_of_measurement=5492d60d problem_ids=18a029ca solution_ids=f22eb64c -->

**Name:** Acts When Addressed

**Principle:** An AI acts when it is addressed and not otherwise.

**State description:** A mention or a reply to an AI message leads that AI to do the work, and in a chat that waits to be addressed a message to someone else leads to nothing.

**Hints of measurement:** Label messages as addressed or not, run each through the chat setting, and count agreements between the label and whether the AI acted.

**Problem ids:**
- [prob-ai-acts-unaddressed-or-ignores](#prob-ai-acts-unaddressed-or-ignores) (An AI Acts When Not Addressed Or Ignores When Addressed)

**Solution ids:**
- [act-when-addressed](#act-when-addressed) (Act when addressed)

> Not filled in (add a line such as `**Parent ideal ids:** text` to fill one): Parent ideal ids.

## Solutions

> **Solutions of this intent at a glance** (generated)
>
> - [quest-requests](#quest-requests): Claim each queued task once and honour its schedule and team, accept input while work runs, describe attachments so they can ground the reply, and report the outcome as a decision-request or a note. A failed task is re-run automatically at most twice, each rerun told why and which rerun it is; after that its creator is asked, and only their approval runs the same task again. An ask the runner raises with no named person goes to, in order: the goal's owner, the person the run works for, the configured default, then the human whose AI rep ran the task, never the quest's owner; the quest id comes from the run, and when nobody can be asked the task says so (Nobody has been asked) instead of waiting with no ask. A stop on a person is claimed only with a real decision: the word none is no id and an id Quest answers 404 for is dropped. Chosen now: [Offline Lifecycle Harness](#quest-requestsqar_runner) (it is the one selected and it leads the metric, 43 of 43 cases).
> - [quest-representatives](#quest-representatives): Choose by assignment, role, thread and the quests each representative holds, keep a thread's representative for the work it spawns, and ask the person only when two fit equally. Chosen now: [Persona Resolver Precedence for Queued Tasks (Today)](representatives/SPECS.md#quest-representativespersona_resolver_precedence) (it is the one selected and the metric determines it best, 14 of 16 cases).
> - [quest-decision-requests](#quest-decision-requests): Put the ask to the assignee on the quest, fall back to a teammate with the right role, hold it on the quest until answered, and never open a duplicate. A finished task needs a person only when the run's own record says so or the hub's Judgment Calls (a finished piece of work, small cross-checked structured calls at the fast tier, role judge-needs-person.view) says so from the output, the brief, the person's standing answers and the asks already made; Quest adds only where those are read from (the sink) and the filing through ask_policy.file_ask. The asks a run raised are found by the run's own create_decision record (consciousness/judgment_calls/run_asks.py), never by a marker line, a placeholder word, a question mark or word overlap, and a new ask on the quest is never guessed to be the run's. A needs_you result requires an ask that exists (real_decision_id). Chosen now: [Decision-Request Sink](#quest-decision-requestsquest_decision) (it is the one selected). [Fake-Backend Delivery Check](#quest-decision-requestsquest_decision_sink) is a challenger at offline.
> - [intent-evolution](#intent-evolution): Read the person's quests and metrics, propose the most likely option with a checkable metric or an experiment when the best is unknown, and keep a goal moving without nagging. Chosen now: [History Floor](intent_evolution/SPECS.md#intent-evolutionhistory_floor) (it is the one selected).
> - [hand-off-a-goal](#hand-off-a-goal): A prompt declared as a prompt spec makes one model call to decide who a new goal belongs to and whether an AI can take it over. Chosen now: [Two Small Model Verdicts When a Goal Is Created (Today)](#hand-off-a-goalmodel_judge) (it is the one selected and it leads the metric, 17 of 18 cases).
> - [guide-by-feedback](#guide-by-feedback): Turn each correction into guidance kept apart from one-off requests and shown where it bears on the turn. Chosen now: [Universal Guidance Provider](#guide-by-feedbackuniversal) (it is the one selected). [Live Ledger and Provider Arm](#guide-by-feedbackledger_guidance) is a challenger at offline.
> - [prioritize-what-competes-for-attention](#prioritize-what-competes-for-attention) Chosen now: [Quest Ordering](prioritization/SPECS.md#prioritize-what-competes-for-attentionquest_ordering) (it is the one selected and it leads the metric, 55 of 55 cases).
> - [run-an-ai-session-in-a-terminal](#run-an-ai-session-in-a-terminal) Chosen now: [Conversation in the Hub's Selected Terminal (Opencode)](#run-an-ai-session-in-a-terminalopencode_terminal) (it is the one selected).
> - [act-when-addressed](#act-when-addressed): Treat a mention of an AI, or a reply to one of its messages, as addressing it, act on what was said to it, and do not act on a message in a chat set to act only when mentioned unless it was addressed. No implementation is selected yet.
> - [learn-from-feedback](feedback_learning/SPECS.md#learn-from-feedback) Chosen now: [File-Backed Feedback Ledger](feedback_learning/SPECS.md#learn-from-feedbackledger) (it is the one selected).

### quest-requests

<!-- esoi-base: name=5a316dc5 approach=57132e27 purpose=5cf3b35f description=617d1813 out_of_scope=7c628e15 measures_of_success=10057c96 milestones=708f3fb8 knowledge=423b802b tags=3619981d parameters=ecd1b633 inputs=fff003bb outputs=5eda5453 effects=716e65f6 usage_notes=65b80eb9 application_question=7ff0e52e problem_ids=5c51d082 ideal_ids=56bbb67c metric_ids=0a191b82 implementations=5ec22dce interface_name=84d69dab selected=feeed9f6 authoritative_metric_id=e5844abe specializes=73e8946c milestones_sentence=91a3d9d0 -->

> Chosen now: [Offline Lifecycle Harness](#quest-requestsqar_runner) (it is the one selected and it leads the metric, 43 of 43 cases).

**Name:** Take in Quest requests

**Approach:** Claim each queued task once and honour its schedule and team, accept input while work runs, describe attachments so they can ground the reply, and report the outcome as a decision-request or a note. A failed task is re-run automatically at most twice, each rerun told why and which rerun it is; after that its creator is asked, and only their approval runs the same task again. An ask the runner raises with no named person goes to, in order: the goal's owner, the person the run works for, the configured default, then the human whose AI rep ran the task, never the quest's owner; the quest id comes from the run, and when nobody can be asked the task says so (Nobody has been asked) instead of waiting with no ask. A stop on a person is claimed only with a real decision: the word none is no id and an id Quest answers 404 for is dropped.

**Purpose:** Take every request made in Quest in once, through the same AI, and report its outcome to the person.

**Description:** How every request made in Quest is taken in: chat messages, queued tasks, input sent while work runs and attachments.

**Out of scope:** Which representative handles a request (Quest Representatives); how it is planned (Planner).

**Measures of success:** Scripted queues show each task claimed once, run when due, reported as an outcome, scoped to its team, and the same request answered alike on two surfaces, and a failed task re-run automatically at most twice before its creator decides.

**Milestones:**
- task-claims-scheduled [metric=metric-run-queued-tasks@tier-2]
  - **Sentence:** Task claims, scheduled-not-due, team scoping and the same request on two surfaces pass on cases.

**Knowledge:** Failed-task automated rerun gate (Joshua, 2026-12-01): a task whose run failed (killed mid-run and left in_progress, or any future automatic retry of a failed task) gets at most two automated reruns, the original run plus two. One function decides every one, rerun_gate.admit_automated_rerun; the count lives in the lane's state file so a restart cannot reset it. Each rerun carries a note on the task's progress feed (why, rerun N of 2, when) and its brief opens with the EARLIER RUN block saying so. The third would-be rerun is not run: a hold-on-silence ask goes to the task's creator (created_by, else the owner, else the quest owner, never the lane's own account) and the task waits at needs_you. Approve re-queues the SAME task id with its count at 0; decline, pass or withdrawal dismisses it (cancelled, Quest's Dismiss status); silence keeps it held. The ask is deliberately not linked to the task, because Quest answers an approved ask on a linked needs_you task by creating a new child task. Not counted: automatic follow-up rounds, usage-limit and outage waits, a person's pause or Start now. Evidence: one task was re-queued after lane restarts about 60 times between 2026-11-25 and 2026-12-01. A gap that is only FORM (a missing KPI REPORT block, a section to reorder or reword, the wording of a draft) is named by the verifier as blocker format_only and fixed by ONE fast-tier call over the existing result (fix-result-form.rewrite, role request_classification): no deep run, no tier escalation, no new session. An untrusted rewrite (empty, under 60 percent of the original, still without the KPI block) leaves the gap to the ordinary deep follow-up, whose brief says to do only what is missing. Evidence 2026-12-01: stop decisions escalated the deep-worker tier to produce a KPI block.;Owner feedback, said once (2026-11-25), strengthens the rerun gate above: a failed AI task is retried at least once after 24 hours to cover temporary unavailability of the environment;Owner feedback, said once (2026-05-15): the one chat reached from the main navigation is also the chat for a specific quest, with the ability to run commands

**Tags:** [{"tag": "unattended", "risk_ids": []}]

**Parameters:** team_queue (the team whose queue is scanned), scan_schedule (the schedule of scans), queue (the queue)

**Inputs:** incoming_request (a chat message, a queued task, input sent mid-run or an attachment)

**Outputs:** request_outcome (the request taken in once and its outcome reported)

**Effects:** task_claims (claims on tasks), person_messages (messages and notes to the person)

**Usage notes:** Run by the lane entry point of the host.

**Application question:** Whose requests should your assistant take in, and how often should it look for new ones?

**Problem ids:**
- [QP1](request_intake/SPECS.md#qp1) (Lost Or Unreported Tasks)
- [QP4](../SPECS.md#qp4) (Different Answers On Different Surfaces)

**Ideal ids:**
- [ideal-dependable-delivery](request_intake/SPECS.md#ideal-dependable-delivery) (Dependable Delivery)
- [QI4](../SPECS.md#qi4) (Same Assistant Everywhere)

**Metric ids:**
- [metric-run-queued-tasks](../SPECS.md#metric-for-take-in-quest-requests-run-queued-tasks)
- [metric-configure-a-lane](request_intake/SPECS.md#metric-for-take-in-quest-requests-configure-a-lane)

**Implementations:**
- [qar_runner](#quest-requestsqar_runner) (Offline Lifecycle Harness)
- [request_intake](request_intake/SPECS.md#request_intake) (Quest Requests)
- [executor](#quest-requestsexecutor) (Single-Task Executor)
- [lane](#quest-requestslane) (Shared Lane Entry Point)
- [personas](representatives/SPECS.md#quest-requestspersonas) (Configured Persona Resolver)
- [quest_folder_sync](#quest-requestsquest_folder_sync) (Work-Folder Sync)
- [quest_folder_bind](#quest-requestsquest_folder_bind) (Folder Binding for a Quest with No Folder)

**Interface name:** QueueRunning

**Selected:** [qar_runner](#quest-requestsqar_runner) (Offline Lifecycle Harness)

**Authoritative metric id:** [metric-run-queued-tasks](../SPECS.md#metric-for-take-in-quest-requests-run-queued-tasks)

**Specializes:** @hub/take-in-requests-once

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Adopts:** text` to fill one): Adopts.

### quest-representatives

<!-- esoi-base: name=933a3c93 approach=216351a6 purpose=bcb6a548 description=877f832e out_of_scope=2abd57ce measures_of_success=5a96197a milestones=6eec3b84 knowledge=44c24300 tags=9f25e11a parameters=417d8fb2 inputs=31c96af9 outputs=1087fabd effects=70c36ccc usage_notes=74436f00 application_question=c8f69ca7 problem_ids=8b8c13af ideal_ids=b9e46a1b metric_ids=059e2dfa implementations=df96394f interface_name=d095904c selected=8e64ed9d authoritative_metric_id=059e2dfa specializes=fcae0220 milestones_sentence=734d4a57 -->

> Chosen now: [Persona Resolver Precedence for Queued Tasks (Today)](representatives/SPECS.md#quest-representativespersona_resolver_precedence) (it is the one selected and the metric determines it best, 14 of 16 cases).

**Name:** Put each request with its fitting representative

**Approach:** Choose by assignment, role, thread and the quests each representative holds, keep a thread's representative for the work it spawns, and ask the person only when two fit equally.

**Purpose:** Put each request in the hands of the representative that fits it.

**Description:** Each request is in the hands of the representative that fits it.

**Out of scope:** What the representative does with the request; the hub's The Representatives owns the general seat.

**Measures of success:** On labelled requests the chosen representative matches the label, work spawned from a thread keeps its representative, and the person is asked only when two fit equally.

**Milestones:**
- assigned-representatives-threa [metric=metric-select-a-rep@tier-2]
  - **Sentence:** Assigned representatives, threads, reassignment and new-goal owners pass on labelled cases.

**Knowledge:** Owner feedback, said once (2026-06-08): when a representative revises a message from feedback it may also create a task or do anything else it normally can, not only rewrite;Owner feedback, said once (2026-09-30): chains of tasks across different personas and quests are supported, with a separate task for each AI persona (said once more 2026-10-03);Owner feedback, said once (2026-10-06): a message by an AI shows the name of the AI it actually is;Owner feedback, said once (2026-11-23): the AI representative responsible for the app itself handles suggestions across all users and tells them when and how they were applied

**Tags:** [{"tag": "private-data", "risk_ids": []}, {"tag": "messages-to-people", "risk_ids": []}]

**Parameters:** representative_setup (the roles, assignments and visibility of each representative)

**Inputs:** work_trigger (a message, a queued task, a new goal or an autopilot pass, with the quest)

**Outputs:** holding_representative (the representative that holds it)

**Effects:** record_holder (none beyond recording who holds the work)

**Usage notes:** Reached by the host before the request is planned. What the person stated about their priorities lives in the representative's preferences and is passed to Prioritization as `stated`, so the order of work, asks and goals follows the representative the work is for.

**Application question:** What should each of your AI representatives be responsible for, and who may see their work?

**Problem ids:**
- [prob-wrong-or-inconsistent-rep](#prob-wrong-or-inconsistent-rep) (Wrong Or Inconsistent Representative)

**Ideal ids:**
- [ideal-right-rep](#ideal-right-rep) (Right Representative)

**Metric ids:**
- [metric-select-a-rep](../intelligence/higher_mind/objectives/SPECS.md#metric-for-put-each-request-with-its-fitting-representative)

**Implementations:**
- [creator_keeps_it](../../evaluation/components/hand_off_a_goal/impls/SPECS.md#quest-representativescreator_keeps_it) (Creator Keeps the Goal, No Model Call (Floor, Proposed))
- [persona_resolver_precedence](representatives/SPECS.md#quest-representativespersona_resolver_precedence) (Persona Resolver Precedence for Queued Tasks (Today))
- [host_assigned_classifier](#quest-representativeshost_assigned_classifier) (Host Chat Classifier Among Assigned Representatives (Today, in the Host))
- [thread_holds_its_rep](#quest-representativesthread_holds_its_rep) (A Thread Keeps Its Representative (Proposed))
- [fit_by_role_and_quests](#quest-representativesfit_by_role_and_quests) (Fit by Role, Assigned Quests and Intent Branch (Proposed))
- [ask_the_person](#quest-representativesask_the_person) (Ask the Person on an Equal Fit (Proposed))

**Interface name:** RepSelecting

**Selected:** [persona_resolver_precedence](representatives/SPECS.md#quest-representativespersona_resolver_precedence) (Persona Resolver Precedence for Queued Tasks (Today))

**Authoritative metric id:** [metric-select-a-rep](../intelligence/higher_mind/objectives/SPECS.md#metric-for-put-each-request-with-its-fitting-representative)

**Specializes:** @hub/act-as-a-representative

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Adopts:** text` to fill one): Adopts.

### quest-decision-requests

<!-- esoi-base: name=81e8d163 approach=467de600 purpose=dbf087d9 description=91786e77 out_of_scope=36c33bd6 measures_of_success=416f4df9 milestones=99c535e7 knowledge=8e282a08 tags=a1fbed91 parameters=370a7f8f inputs=7d66afef outputs=6cb11292 effects=b5b80d1c usage_notes=69611a90 application_question=9a645d83 problem_ids=7c37f46d ideal_ids=5d98769f metric_ids=38fdbde0 implementations=574317fd interface_name=25105813 selected=7a23e18b specializes=fff74d9b milestones_sentence=1c1cc473 -->

> Chosen now: [Decision-Request Sink](#quest-decision-requestsquest_decision) (it is the one selected). [Fake-Backend Delivery Check](#quest-decision-requestsquest_decision_sink) is a challenger at offline.

**Name:** Send a decision to the person it belongs to

**Approach:** Put the ask to the assignee on the quest, fall back to a teammate with the right role, hold it on the quest until answered, and never open a duplicate. A finished task needs a person only when the run's own record says so or the hub's Judgment Calls (a finished piece of work, small cross-checked structured calls at the fast tier, role judge-needs-person.view) says so from the output, the brief, the person's standing answers and the asks already made; Quest adds only where those are read from (the sink) and the filing through ask_policy.file_ask. The asks a run raised are found by the run's own create_decision record (consciousness/judgment_calls/run_asks.py), never by a marker line, a placeholder word, a question mark or word overlap, and a new ask on the quest is never guessed to be the run's. A needs_you result requires an ask that exists (real_decision_id).

**Purpose:** Make a decision reach the person it belongs to.

**Description:** A decision reaches the person it belongs to.

**Out of scope:** Whether and how to ask in general (the hub's Judgment Calls); acting once the person answers.

**Measures of success:** Scripted quests show an ask reaching the assignee or the fallback teammate, held on the quest until answered, with no duplicate open ask.

**Milestones:**
- assignee-fallback-team [metric=metric-escalate-to-a-human@tier-2]
  - **Sentence:** Assignee fallback, team and duplicate-ask cases pass on cases from Quest.

**Knowledge:** Owner feedback, said once (2026-10-17): an option to not have the AI act at once on the answer to an ask;Owner feedback, said once (2026-10-19): a draft answer is exactly what the human would put, not a message to the human;Owner feedback, said once (2026-10-20): the AI triages asks so the person reviews only those they should and the AI decides how to handle the rest;Owner feedback, said once (2026-11-30): an AI representative reviewing asks can reassign an ask to another person, knowing who it could be assigned to;Owner feedback, said once (2026-12-17): given a clear request to file an ask, the AI files it with little questioning and does not list reasons it cannot;Owner feedback, said once (2026-10-21, strengthens this solution): the draft answer and the person's own answer are both saved, and any difference is used by an efficient model call to update how to respond in future

**Tags:** [{"tag": "irreversible", "risk_ids": []}, {"tag": "messages-to-people", "risk_ids": []}]

**Parameters:** fallback_order (the fallback order), decider (who may decide)

**Inputs:** step_needing_person (a step that needs a person and the quest it belongs to)

**Outputs:** decision_request (a decision-request on the quest, and its answer when it comes)

**Effects:** quest_record (a record on the quest), person_notice (a notice to the person)

**Usage notes [human]:** Reached when a run or a person needs a decision answered. The order the person sees their asks in, and which ones a run is told are already waiting, is the hub's Prioritization (quest_ai_runner.run("prioritize-what-competes-for-attention", ...), Quest's ordering arm, which calls the hub's arm and adds only Quest's own rules: the undated newest first); whether to ask at all, and whether the ask blocks the run or waits, is Judgment Calls', which the decision sink consults before it files every ask. Standing rule (Joshua, 2026-12-02): only an LLM decides a person is needed; code verifies structure (an ask row exists, is open, was filed by this run). The worker is told to raise an ask through create_decision or say plainly what is needed; the QAR-ESCALATED marker is no longer read.

**Application question:** Who should decide when your assistant needs a person, and who comes next if they do not answer?

**Problem ids:**
- [QP3](#qp3) (Decisions Not Reaching The Person)

**Ideal ids:**
- [QI3](#qi3) (Trusted Autonomy)

**Metric ids:**
- [metric-escalate-to-a-human](../intelligence/nervous_system/SPECS.md#metric-for-send-a-decision-to-the-person-it-belongs-to)

**Implementations:**
- [quest_decision](#quest-decision-requestsquest_decision) (Decision-Request Sink)
- [quest_decision_sink](#quest-decision-requestsquest_decision_sink) (Fake-Backend Delivery Check)

**Interface name:** EscalationSink

**Selected:** [quest_decision](#quest-decision-requestsquest_decision) (Decision-Request Sink)

**Specializes:** @hub/decide-when-to-ask-a-person

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Authoritative metric id:** text` to fill one): Authoritative metric id, Adopts.

### intent-evolution

<!-- esoi-base: name=97049d21 approach=24659478 purpose=1462da06 description=663f7405 out_of_scope=b66bdef7 measures_of_success=a272adb5 milestones=eb422379 knowledge=bc359843 parameters=1e765e3c inputs=abdacde8 outputs=a1daf16d effects=ccc9978e usage_notes=b6ff7817 application_question=c14a4b9f problem_ids=9c1d1bc5 ideal_ids=be39bd36 metric_ids=95c08a4d implementations=8ec745fa interface_name=ad06fac9 selected=8ec745fa authoritative_metric_id=95c08a4d milestones_sentence=1b7c51ce -->

> Chosen now: [History Floor](intent_evolution/SPECS.md#intent-evolutionhistory_floor) (it is the one selected).

**Name:** Help users discover what works for their intents

**Approach:** Read the person's quests and metrics, propose the most likely option with a checkable metric or an experiment when the best is unknown, and keep a goal moving without nagging.

**Purpose:** Help each Quest user discover what works for their intents.

**Description:** Each Quest user discovers what works for their intents.

**Out of scope:** Placing a message on a quest (Quest Intents); changing the quest (Quest Change Executor); writing the metric (Metric Translation).

**Measures of success:** One balanced number over Quest quests with experiments and outcomes: the reply proposes the most likely option with a checkable metric, or an experiment when the best is unknown, without nagging.

**Milestones:**
- interface-first-arm [metric=metric-intent-evolution@tier-3]
  - **Sentence:** The interface and one first arm exist and are scored on Quest cases with a free rated stage first.

**Knowledge:** The hub has nothing for the second loop of Quest's vision, the user's own intents moving. Quest has an Experiments feature built for finding what works. A pointer to the goal in every reply nags, so restraint is part of the job.

**Parameters:** nudge_frequency (how often a goal may be nudged), quest_metric (the metric a quest is judged by)

**Inputs:** quest_state (a quest with its intents, metrics, history and experiments)

**Outputs:** proposal (a proposal: the most likely option with its metric, or an experiment, or nothing when restraint is right)

**Effects:** change_on_accept (none until the person accepts a proposal, which is then made through the Quest Change Executor)

**Usage notes:** Called from the flow in self/respond.py and from Quest Autopilot.

**Application question:** How often may a goal of yours be nudged, and what measure shows you the quest is working?

**Problem ids:**
- [prob-experiments-not-proposed](#prob-experiments-not-proposed) (Advice Without A Way To Check It)
- [prob-long-term-goal-goes-quiet](#prob-long-term-goal-goes-quiet) (Long-Term Goal Goes Quiet)

**Ideal ids:**
- [ideal-most-likely-path](#ideal-most-likely-path) (Most-Likely Path)
- [ideal-moves-me-forward](#ideal-moves-me-forward) (Moves Me Forward Without Nagging)

**Metric ids:**
- [metric-intent-evolution](#metric-for-help-users-discover-what-works-for-their-intents)

**Implementations:**
- [history_floor](intent_evolution/SPECS.md#intent-evolutionhistory_floor) (History Floor)

**Interface name:** IntentEvolving

**Selected:** [history_floor](intent_evolution/SPECS.md#intent-evolutionhistory_floor) (History Floor)

**Authoritative metric id:** [metric-intent-evolution](#metric-for-help-users-discover-what-works-for-their-intents)

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Tags:** text` to fill one): Tags, Adopts, Specializes.

### hand-off-a-goal

<!-- esoi-base: name=370ba990 approach=be2b3eaa purpose=bb4b8b91 description=82d0bc67 out_of_scope=205dcaaf measures_of_success=d1fd9513 milestones=cee6c481 knowledge=2f24696f parameters=1969c055 inputs=9371bbe6 outputs=5801d143 effects=249584c8 usage_notes=d11e3130 application_question=feef898b problem_ids=8b8c13af ideal_ids=b9e46a1b metric_ids=6a5eb340 implementations=6ebc3937 interface_name=a5abf38d selected=6ebc3937 authoritative_metric_id=6a5eb340 specializes=fcae0220 milestones_sentence=bfbfcdcf -->

> Chosen now: [Two Small Model Verdicts When a Goal Is Created (Today)](#hand-off-a-goalmodel_judge) (it is the one selected and it leads the metric, 17 of 18 cases).

**Name:** Hand off a goal

**Approach:** A prompt declared as a prompt spec makes one model call to decide who a new goal belongs to and whether an AI can take it over.

**Purpose:** Gives a person the verdicts on who a new goal belongs to and whether an AI representative can take it over at a cost and delay that its metric accepts.

**Description:** A new goal lands with the one who can carry it.

**Out of scope:** Choosing the model tier (choose-a-model-for-each-tier does that) and the surrounding turn or run.

**Measures of success:** The metric is read from the cases without invented readings. Standing conditions: Never invent a reading. Add no time before a chat reply.

**Milestones:**
- its-metric-has [metric=metric-hand-off-a-goal@tier-4]
  - **Sentence:** Its metric has a case set and a recorded result for the current arm and the no-model floor.
- model-call-stays [metric=metric-hand-off-a-goal@tier-4]
  - **Sentence:** The model call stays only while it beats the floor on the metric.

**Knowledge:** Proposed 2026-10-28 so that this prompt has a solution and a metric that justify its cost, time and value; not built, so the metric is unmeasured and the current call is a direction, not a measured win.

**Parameters:** model_tier (the model tier), module_cap (any cap the module states)

**Inputs:** new_goal (a new goal: the outcome it serves, its title and description, and the quest members)

**Outputs:** assignee (the assignee, a member of the quest), ai_can_do (whether an AI representative can do the goal itself)

**Effects:** one_model_call (one model call; no write beyond the text it returns)

**Usage notes:** Selected today: model_judge. The floor is a proposed arm with no model call. Decision teamdec_f95b130faacd (cases relabelled).

**Application question:** What is the new goal, and who on the quest could own it?

**Problem ids:**
- [prob-wrong-or-inconsistent-rep](#prob-wrong-or-inconsistent-rep) (Wrong Or Inconsistent Representative)

**Ideal ids:**
- [ideal-right-rep](#ideal-right-rep) (Right Representative)

**Metric ids:**
- [metric-hand-off-a-goal](../body/SPECS.md#metric-for-hand-off-a-goal)

**Implementations:**
- [model_judge](#hand-off-a-goalmodel_judge) (Two Small Model Verdicts When a Goal Is Created (Today))

**Interface name:** GoalHandingOff

**Selected:** [model_judge](#hand-off-a-goalmodel_judge) (Two Small Model Verdicts When a Goal Is Created (Today))

**Authoritative metric id:** [metric-hand-off-a-goal](../body/SPECS.md#metric-for-hand-off-a-goal)

**Specializes:** @hub/act-as-a-representative

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Tags:** text` to fill one): Tags, Adopts.

### guide-by-feedback

<!-- esoi-base: name=4c137c40 approach=09829bb0 purpose=4f96e8f1 description=ec12d75e out_of_scope=fe9404aa measures_of_success=267ef5c9 milestones=d9474aa5 knowledge=3958f60c parameters=9bae9b6e inputs=31f7bb0d outputs=cf0a03c0 effects=e757a86e usage_notes=41e0b3b5 application_question=61b3618b problem_ids=29cf9f9b ideal_ids=da3d8476 metric_ids=a6ba9c1e implementations=902a4c39 interface_name=78d65d75 selected=a9fd0785 authoritative_metric_id=a6ba9c1e specializes=61d2c5df milestones_sentence=5c1d0093 -->

> Chosen now: [Universal Guidance Provider](#guide-by-feedbackuniversal) (it is the one selected). [Live Ledger and Provider Arm](#guide-by-feedbackledger_guidance) is a challenger at offline.

**Name:** Guide by feedback

**Approach:** Turn each correction into guidance kept apart from one-off requests and shown where it bears on the turn.

**Purpose:** Help the assistant stop repeating a mistake a person has already corrected, so they only have to say it once.

**Description:** A mistake a person corrected once is not repeated.

**Out of scope:** Pointing the person toward their quest's next step (guide-toward-the-long-term-goal does that) and one-off requests, which are never promoted to permanent rules.

**Measures of success:** After a standing correction is stored, the next relevant turn shows it, corrections that do not bear on the turn are not shown, and one-off requests are not promoted.

**Milestones:**
- after-standing-correction [metric=metric-guide-by-feedback@tier-2]
  - **Sentence:** After a standing correction is stored, the next relevant turn shows it, and no correction that does not bear on the turn is shown, across the feedback sequences.

**Knowledge:** Remembering everything gives perfect recall but turns one-time requests into permanent rules and crowds every prompt, so a ledger separating standing from one-off corrections is needed. The current weakness is precision: with no relevance cut below the card limit, an unrelated rule is shown while room remains. Guidance enters the system prompt as behaviour to follow, not optional context.

**Parameters:** correction_card_location (where correction cards are kept), cards_per_turn (how many cards are selected per turn), relevance_filter_model (the provider and model used to filter them for relevance), optional_components (a dynamic guidance loader, a vector store and a card manager factory are optional)

**Inputs:** selection_input (a user message and caller scope metadata for selection), ledger_input (correction text, author, location and run dispositions for the ledger)

**Outputs:** guidance_cards (a list of guidance cards with bodies for the applicable-guidance block), on_demand_reads (a catalog and single card reads on demand)

**Effects:** ledger_writes (the ledger records observations and writes guidance cards on standing corrections), selection_read_only (selection itself is read-only), never_raises (never raises)

**Usage notes:** Wire the provider into the orchestrator so selection runs once before planning; rank by relevance when the card limit has room, add a vector or model filter where precision matters.

**Application question:** What have you corrected before that your assistant should remember, and how many of those corrections should it bring to each reply?

**Problem ids:**
- [prob-long-term-goal-goes-quiet](#prob-long-term-goal-goes-quiet) (Long-Term Goal Goes Quiet)

**Ideal ids:**
- [ideal-moves-me-forward](#ideal-moves-me-forward) (Moves Me Forward Without Nagging)

**Metric ids:**
- [metric-guide-by-feedback](../intelligence/higher_mind/objectives/SPECS.md#metric-for-guide-by-feedback)

**Implementations:**
- [universal](#guide-by-feedbackuniversal) (Universal Guidance Provider)
- [ledger_guidance](#guide-by-feedbackledger_guidance) (Live Ledger and Provider Arm)
- [no_memory](#guide-by-feedbackno_memory) (No-Feedback Floor)
- [dump_all](#guide-by-feedbackdump_all) (Show-Everything Baseline)

**Interface name:** GuidanceProvider

**Selected:** [universal](#guide-by-feedbackuniversal) (Universal Guidance Provider)

**Authoritative metric id:** [metric-guide-by-feedback](../intelligence/higher_mind/objectives/SPECS.md#metric-for-guide-by-feedback)

**Specializes:** @hub/learn-from-feedback

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Tags:** text` to fill one): Tags, Adopts.

### prioritize-what-competes-for-attention

<!-- esoi-base: name=fdef35d0 metric_ids=cdf51184 implementations=f1df325f interface_name=09a9179e selected=f1df325f adopts=32e31742 -->

> Chosen now: [Quest Ordering](prioritization/SPECS.md#prioritize-what-competes-for-attentionquest_ordering) (it is the one selected and it leads the metric, 55 of 55 cases).

**Name:** Prioritize what competes for attention

**Approach:**

**Purpose:**

**Description:**

**Measures of success:**

**Milestones:**

**Metric ids:**
- [metric-order-quest-work](#metric-for-prioritize-what-competes-for-attention)

**Implementations:**
- [quest_ordering](prioritization/SPECS.md#prioritize-what-competes-for-attentionquest_ordering) (Quest Ordering)

**Interface name:** Prioritizing

**Selected:** [quest_ordering](prioritization/SPECS.md#prioritize-what-competes-for-attentionquest_ordering) (Quest Ordering)

**Adopts:** @hub/prioritize-what-competes-for-attention

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Out of scope:** text` to fill one): Out of scope, Knowledge, Tags, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Problem ids, Ideal ids, Authoritative metric id, Specializes.

### run-an-ai-session-in-a-terminal

<!-- esoi-base: name=b08f30ab metric_ids=3edc5c64 implementations=990fd3a0 selected=b6b19bb2 authoritative_metric_id=4bcfa7f2 adopts=87aeb726 -->

> Chosen now: [Conversation in the Hub's Selected Terminal (Opencode)](#run-an-ai-session-in-a-terminalopencode_terminal) (it is the one selected).

**Name:** Run an AI session in a terminal

**Approach:**

**Purpose:**

**Description:**

**Measures of success:**

**Milestones:**

**Metric ids:**
- [metric-terminal-requirements](../intelligence/mind/SPECS.md#metric-for-run-an-ai-session-in-a-terminal-terminal-requirements)
- [metric-assist-a-terminal-session](request_intake/SPECS.md#metric-for-run-an-ai-session-in-a-terminal-assist-a-terminal-session)
- [metric-terminal-uses-hub-renderers](../intelligence/mind/SPECS.md#metric-for-run-an-ai-session-in-a-terminal-terminal-uses-hub-renderers)

**Implementations:**
- [textual_screen](#run-an-ai-session-in-a-terminaltextual_screen) (Conversation Screen (Textual))
- [hub_terminal](#run-an-ai-session-in-a-terminalhub_terminal) (The Hub's Terminal with This Package's Binding)
- [opencode_terminal](#run-an-ai-session-in-a-terminalopencode_terminal) (Conversation in the Hub's Selected Terminal (Opencode))

**Selected:** [opencode_terminal](#run-an-ai-session-in-a-terminalopencode_terminal) (Conversation in the Hub's Selected Terminal (Opencode))

**Authoritative metric id:** [metric-terminal-requirements](../intelligence/mind/SPECS.md#metric-for-run-an-ai-session-in-a-terminal-terminal-requirements)

**Adopts:** @hub/run-an-ai-session-in-a-terminal

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Out of scope:** text` to fill one): Out of scope, Knowledge, Tags, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Problem ids, Ideal ids, Interface name, Specializes.

### act-when-addressed

<!-- esoi-base: name=3977491e approach=e9e5c782 purpose=c0778c86 description=46891bd6 out_of_scope=797151a2 measures_of_success=1a2e4e9f milestones=554c7c81 knowledge=e705fb1d parameters=83dff76c inputs=192d22d6 outputs=6d4160de effects=9cfe46d6 usage_notes=1c50e537 application_question=5ad78f43 problem_ids=18a029ca ideal_ids=635a506f metric_ids=2b14cf85 milestones_sentence=bc51e57c -->

> No implementation is selected yet.

**Name:** Act when addressed

**Approach:** Treat a mention of an AI, or a reply to one of its messages, as addressing it, act on what was said to it, and do not act on a message in a chat set to act only when mentioned unless it was addressed.

**Purpose:** Have each AI do the work when a person addresses it, and only then in a chat that waits to be addressed.

**Description:** An AI acts on a message when it is addressed to it and not otherwise.

**Out of scope:** Which representative fits a request (quest-representatives does that), and work an autopilot starts on its own schedule (quest-autopilot does that).

**Measures of success:** On labelled messages in a chat set to act only when mentioned, a mention and a reply to an AI message each lead to the AI acting, and a message that did not address it leads to no action.

**Milestones:**
- addressed-messages-act [metric=metric-act-when-addressed@tier-2]
  - **Sentence:** Addressed messages lead to action and unaddressed ones to none on labelled messages.

**Knowledge:** Owner feedback, said 3 times (2026-10-31, 2026-11-09, 2026-12-02): replying to an AI's message has the same effect as mentioning it so it acts on the reply, a mention alone is enough for it to do the work, and in a chat set to act only when mentioned an AI does not act when it was not mentioned (it did once, after the setting was checked)

**Parameters:** act_setting (whether a chat acts always or only when mentioned)

**Inputs:** message (a message in a chat, with the AI messages it replies to and the mentions it carries)

**Outputs:** acts (whether the AI acts on the message)

**Effects:** start_work (the AI begins the work asked of it when it is addressed, none otherwise)

**Usage notes:** Check the chat setting before the message is read as a request.

**Application question:** In which chats should your AI act only when you mention it, and in which always?

**Problem ids:**
- [prob-ai-acts-unaddressed-or-ignores](#prob-ai-acts-unaddressed-or-ignores) (An AI Acts When Not Addressed Or Ignores When Addressed)

**Ideal ids:**
- [ideal-acts-when-addressed](#ideal-acts-when-addressed) (Acts When Addressed)

**Metric ids:**
- [metric-act-when-addressed](#metric-for-act-when-addressed) (Acts When Addressed)

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Tags:** text` to fill one): Tags, Implementations, Interface name, Selected, Authoritative metric id, Adopts, Specializes.

## Implementations

### quest-requests:qar_runner

<!-- esoi-base: name=b47990ea description=b6b561a0 advantages=7adffca2 disadvantages=afcc55ea artifacts=1a824bfd solution_id=a3990cad uses_solution_ids=896f5f9b -->

**Name:** Offline Lifecycle Harness

**Description:** Runs the real poller, executor, persona resolver, folder sync, scheduling helper and lane helpers against a fake client and a scripted model, with no model calls.

**Advantages:** Deterministic and free coverage of the whole lifecycle including duplicates, lost claims and team scoping. Selected because: runner/config_wiring.py (a lane's run_lane drives Poller and TaskExecutor)

**Disadvantages:** The fake client hides wire-level behaviour such as HTTP errors and real payload shapes, and crash recovery of orphaned claims is not yet covered.

**Artifacts:**
- [quest_ai_runner/body/area_body.py](../body/area_body.py)

**Solution id:** [quest-requests](#quest-requests) (Take in Quest requests)

**Uses solution ids:**
- [call-a-vendors-model](../world/model_plumbing/SPECS.md#call-a-vendors-model) (Call a vendor's model)
- [quest-body](../SPECS.md#quest-body) (Declare what Quest holds and can do)
- [send-model-calls-through-one-path](../world/SPECS.md#send-model-calls-through-one-path) (Send model calls through one path)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.

### hand-off-a-goal:model_judge

<!-- esoi-base: name=7cde9f5b description=fc5e7f2a advantages=f06b30ba disadvantages=b793e7d9 artifacts=1a824bfd solution_id=0016268c uses_solution_ids=204542ee -->

**Name:** Two Small Model Verdicts When a Goal Is Created (Today)

**Description:** On a shared quest, a small model names the likely assignee and judges doability for an AI representative.

**Advantages:** Built; the only arm that makes the model call.

**Disadvantages:** Not measured; its cost, time and value are unknown until the metric is built.

**Artifacts:**
- [quest_ai_runner/body/area_body.py](../body/area_body.py)

**Solution id:** [hand-off-a-goal](#hand-off-a-goal) (Hand off a goal)

**Uses solution ids:**
- [call-a-vendors-model](../world/model_plumbing/SPECS.md#call-a-vendors-model) (Call a vendor's model)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.

### quest-requests:executor

<!-- esoi-base: name=a6a3db39 description=3e5486ba advantages=49154e42 disadvantages=2d7e0a6c artifacts=d44112be solution_id=a3990cad -->

**Name:** Single-Task Executor

**Description:** Runs one claimed task through the orchestrator and maps the result onto a status report: answer or met deep run is done, a short deep run is incomplete or failed, a decision is needs-you, a cancelled task gets no report. It never raises to the poller.

**Advantages:** One clear unit of work that is easy to test with a mock client and stub brain.

**Disadvantages:** The mapping from result to status is policy that must stay in step with the backend's status vocabulary.

**Artifacts:**
- [quest_ai_runner/consciousness/request_intake/executor.py](request_intake/executor.py)

**Solution id:** [quest-requests](#quest-requests) (Take in Quest requests)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### quest-requests:lane

<!-- esoi-base: name=484a59f1 description=a214a914 advantages=9cc17e0f disadvantages=26384817 artifacts=15f18901 solution_id=a3990cad -->

**Name:** Shared Lane Entry Point

**Description:** Provides the check, once and loop-forever driver with argument parsing, env-file loading, local-time due gating and degrade-instead-of-crash behaviour on incomplete config.

**Advantages:** Removes the duplicated glue each consumer used to write.

**Disadvantages:** Consumers must fit its argv shape, and the local-time gate patches behaviour globally.

**Artifacts:**
- [quest_ai_runner/consciousness/request_intake/lane.py](request_intake/lane.py)

**Solution id:** [quest-requests](#quest-requests) (Take in Quest requests)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### guide-by-feedback:universal

<!-- esoi-base: name=d6b4a9ff description=0c345269 advantages=432cdf27 disadvantages=e3053262 artifacts=931fb621 solution_id=b8dcd592 -->

**Name:** Universal Guidance Provider

**Description:** Merges file-based guidance cards with dynamic guidance from feedback and rep profiles, scores them by tags, keywords and optional vector similarity, optionally filters with a model, and returns the top few for injection. It re-reads dynamic sources each selection so new feedback appears at once.

**Advantages:** One provider covers static policy and learned corrections, supports semantic selection, and picks up change without restart. Selected because: RunnerConfig.guidance_provider

**Disadvantages:** Without a vector or model filter it has no relevance cut under the card limit, so unrelated rules can show. Model filtering adds latency and cost.

**Artifacts:**
- [quest_ai_runner/intelligence/higher_mind/guidance/guidance_card_manager.py](../intelligence/higher_mind/guidance/guidance_card_manager.py)

**Solution id:** [guide-by-feedback](#guide-by-feedback) (Guide by feedback)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### guide-by-feedback:ledger_guidance

<!-- esoi-base: name=843ce5f1 description=29dd3ca2 advantages=9bd2349a disadvantages=57c791ee artifacts=05d69a1c solution_id=b8dcd592 -->

**Name:** Live Ledger and Provider Arm

**Description:** Replays correction and turn steps through the real feedback ledger, run-account receipt and guidance writer, then runs a real orchestrator with the real provider and reads the guidance block from the planner prompt it sent. Only the model is scripted.

**Advantages:** Tests the true loop end to end for recall and precision at no model cost, and was clearly best of the three arms.

**Disadvantages:** Shares the live weakness on precision, and a scripted model says nothing about whether a real model obeys the guidance.

**Artifacts:**
- [evaluation/components/feedback_loop/impls/ledger_guidance.py](../../evaluation/components/feedback_loop/impls/ledger_guidance.py)

**Solution id:** [guide-by-feedback](#guide-by-feedback) (Guide by feedback)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### guide-by-feedback:no_memory

<!-- esoi-base: name=78acfdbb description=a61ba8a0 advantages=93e1bc77 disadvantages=b1bc5daa artifacts=b2286340 solution_id=b8dcd592 -->

**Name:** No-Feedback Floor

**Description:** An assistant that hears corrections and forgets them: no later turn is shown anything, so it never leaks and never repeats.

**Advantages:** Zero cost and perfect precision by construction, which isolates the value of the loop.

**Disadvantages:** Recall is nil, so every correction must be made again; it is the worst arm on the repeat-correction rate.

**Artifacts:**
- [evaluation/components/feedback_loop/impls/no_memory.py](../../evaluation/components/feedback_loop/impls/no_memory.py)

**Solution id:** [guide-by-feedback](#guide-by-feedback) (Guide by feedback)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### guide-by-feedback:dump_all

<!-- esoi-base: name=912b4f30 description=bb722484 advantages=6caa39b5 disadvantages=f95bae36 artifacts=3009b79d solution_id=b8dcd592 -->

**Name:** Show-Everything Baseline

**Description:** Remembers every correction verbatim and shows all of them on every later turn, with no ledger, no standing-versus-one-off distinction and no relevance.

**Advantages:** Perfect recall and trivially simple, so it shows what the real loop must beat on precision.

**Disadvantages:** One-off requests become permanent rules and unrelated rules crowd every prompt, growing the prompt without bound.

**Artifacts:**
- [evaluation/components/feedback_loop/impls/dump_all.py](../../evaluation/components/feedback_loop/impls/dump_all.py)

**Solution id:** [guide-by-feedback](#guide-by-feedback) (Guide by feedback)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### quest-representatives:host_assigned_classifier

<!-- esoi-base: name=7be139e5 description=3581e321 advantages=a8c55d9f disadvantages=dace83d5 solution_id=6f1a4603 -->

**Name:** Host Chat Classifier Among Assigned Representatives (Today, in the Host)

**Description:** The host's chat picks among the quest's assigned representatives the person can see with one fast-model call, falling back to the person's default representative.

**Advantages:** Built; cheap; respects per-viewer visibility; only assigned representatives are candidates.

**Disadvantages:** Lives in the host, not the library; unmeasured; the tasks a chat spawns may run as someone else.

**Solution id:** [quest-representatives](#quest-representatives) (Put each request with its fitting representative)

> Not filled in (add a line such as `**Artifacts:** text` to fill one): Artifacts, Sub intent, Uses solution ids.

### quest-representatives:thread_holds_its_rep

<!-- esoi-base: name=a5b95836 description=0b1d1dfb advantages=51d1b63f disadvantages=12fee76a solution_id=6f1a4603 uses_solution_ids=a3990cad -->

**Name:** A Thread Keeps Its Representative (Proposed)

**Description:** Proposed. Once a thread has a representative, every task and pass it spawns runs as that representative unless the person names another, and the choice is recorded on the task.

**Advantages:** Removes the one-thread, many-voices failure seen in production; no model call.

**Disadvantages:** A task that truly needs another representative's role must be named explicitly; not built.

**Solution id:** [quest-representatives](#quest-representatives) (Put each request with its fitting representative)

**Uses solution ids:**
- [quest-requests](#quest-requests) (Take in Quest requests)

> Not filled in (add a line such as `**Artifacts:** text` to fill one): Artifacts, Sub intent.

### quest-representatives:fit_by_role_and_quests

<!-- esoi-base: name=4efd5aa0 description=579f683a advantages=f56533f0 disadvantages=26115a7f solution_id=6f1a4603 uses_solution_ids=db2729f8 -->

**Name:** Fit by Role, Assigned Quests and Intent Branch (Proposed)

**Description:** Proposed. Among a quest's assigned representatives, the one whose role text and assigned quests (and the intent branch they sit in) best cover the request is chosen, scored without a model where clear and with one small call on the borderline.

**Advantages:** Uses what the host already stores; ties the choice to whose higher mind fits the request.

**Disadvantages:** Free-text roles are uneven; borderline cases cost a call; not built.

**Solution id:** [quest-representatives](#quest-representatives) (Put each request with its fitting representative)

**Uses solution ids:**
- [quest-intents](../intelligence/SPECS.md#quest-intents) (Work from the person's quests)
- [check-goal-completion](../intelligence/critical_thinking/SPECS.md#check-goal-completion) (Check goal completion)

> Not filled in (add a line such as `**Artifacts:** text` to fill one): Artifacts, Sub intent.

### quest-representatives:ask_the_person

<!-- esoi-base: name=49a4a9fe description=be5cb364 advantages=1dfb903b disadvantages=412a6388 solution_id=6f1a4603 uses_solution_ids=4635a947 -->

**Name:** Ask the Person on an Equal Fit (Proposed)

**Description:** Proposed. When two representatives fit equally, the person is asked once which should handle it, and the answer is remembered for that kind of request on that quest.

**Advantages:** Never guesses on a real tie; the answer becomes a label.

**Disadvantages:** Each question costs the person attention; must stay rare; not built.

**Solution id:** [quest-representatives](#quest-representatives) (Put each request with its fitting representative)

**Uses solution ids:**
- [quest-decision-requests](#quest-decision-requests) (Send a decision to the person it belongs to)
- [learn-from-feedback](feedback_learning/SPECS.md#learn-from-feedback) (Learn from feedback)

> Not filled in (add a line such as `**Artifacts:** text` to fill one): Artifacts, Sub intent.

### quest-requests:quest_folder_sync

<!-- esoi-base: name=b8c208ce description=7757cd49 advantages=a52e812b disadvantages=173360eb artifacts=6d79ed1c solution_id=a3990cad -->

**Name:** Work-Folder Sync

**Description:** Mirrors a work item's state and notes into a local file with runner-managed marked sections, and pushes new human notes back once, preserving human-authored text elsewhere in the file.

**Advantages:** Idempotent, keeps human edits, and uses only the existing client methods.

**Disadvantages:** A single shared file can conflict with hand edits near the markers, and direction rules must be respected by callers.

**Artifacts:**
- [quest_ai_runner/intelligence/higher_mind/objectives/quest_folder_sync.py](../intelligence/higher_mind/objectives/quest_folder_sync.py)

**Solution id:** [quest-requests](#quest-requests) (Take in Quest requests)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### quest-decision-requests:quest_decision

<!-- esoi-base: name=af6d09ec description=376bd7a0 advantages=cd2c3192 disadvantages=bf9fab80 artifacts=e70e8a7c solution_id=f01c5d3e uses_solution_ids=1921b6cc -->

**Name:** Decision-Request Sink

**Description:** Adapts the Quest client into the escalation port: it resolves an assignee (explicit, then default, then the quest owner), refuses to file an unaddressed ask, applies a deadline default, and creates a hold-default team decision request whose identifier it returns. Before it files, it puts the ask to the hub's Judgment Calls (hubofhubs.run, the selected arm; signal: the ask's severity and summary, person: the resolved assignee, context: needs a person): on ask it files and keeps the timing for the caller (a high severity blocks the run, anything else waits while the work that does not depend on the answer continues), on proceed or decline under a person's own policy it files nothing and says so, and a judgment that fails never loses the ask. The create_decision operation a worker calls makes the same call and tells the worker what the timing means. Standing work (a run the autopilot composed) raises its own ask through that operation and keeps working; in a thread turn with a person waiting the runner raises the one ask.

**Advantages:** Never files an ask nobody will see, and puts decisions where the team already works. Selected because: RunnerConfig.escalation (defaults to QuestDecisionSink)

**Disadvantages:** Tied to one backend's decision model, and a missing owner or backend failure surfaces as an error rather than a quiet fallback.

**Artifacts:**
- [quest_ai_runner/body/internal_context/quest/client/quest_client.py](../body/internal_context/quest/client/quest_client.py)

**Solution id:** [quest-decision-requests](#quest-decision-requests) (Send a decision to the person it belongs to)

**Uses solution ids:**
- [quest-body](../SPECS.md#quest-body) (Declare what Quest holds and can do)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.

### quest-decision-requests:quest_decision_sink

<!-- esoi-base: name=7d839f62 description=20576950 advantages=101474ac disadvantages=3500dfec artifacts=b9911a3c solution_id=f01c5d3e -->

**Name:** Fake-Backend Delivery Check

**Description:** Runs the production sink against an in-memory fake client, checking the assignee fallback chain, kind, default, deadline, review link, team routing, repeated asks and backend failure.

**Advantages:** Offline and exact about what was filed and to whom.

**Disadvantages:** Scores delivery and detail only, not whether the brain chose to escalate, and the fake cannot show real backend behaviour.

**Artifacts:**
- [evaluation/components/escalate_to_a_human/impls/quest_decision_sink.py](../../evaluation/components/escalate_to_a_human/impls/quest_decision_sink.py)

**Solution id:** [quest-decision-requests](#quest-decision-requests) (Send a decision to the person it belongs to)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### run-an-ai-session-in-a-terminal:textual_screen

<!-- esoi-base: name=6a0576d1 description=a80a9bc8 advantages=513f5b2b disadvantages=7e27d362 artifacts=c22b5773 solution_id=dbacb1fc -->

**Name:** Conversation Screen (Textual)

**Description:** This package's own Textual screen: a chat with saved conversations, a conversation picker, personas from the corpus, a model-tier menu, a command menu, a trail of the work and ask folds, and run control for a deep turn. About 9,700 lines under consciousness/terminal. Scored on the requirements of the hub's page by tests/test_terminal_requirements.py.

**Advantages:** Complete for conversation: saved and resumable conversations, personas, tiers, the Quest commands.

**Disadvantages:** Its generic parts (screen, input line, transcript, run control) are a second copy of what the hub's terminal now holds; 6 of the 23 requirements unmet (X8 one helper stopped alone, X9 a risky step waiting for the answer, X11 harness switch, X13 plain output and replay, X22 a question answered while the run goes on, X23 no restated settings).

**Artifacts:**
- [quest_ai_runner/consciousness/terminal/textual_session.py](terminal/textual_session.py)

**Solution id:** [run-an-ai-session-in-a-terminal](#run-an-ai-session-in-a-terminal) (Run an AI session in a terminal)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### run-an-ai-session-in-a-terminal:opencode_terminal

<!-- esoi-base: name=fd47cb68 description=58959047 advantages=040ba8b0 disadvantages=0bf98e12 artifacts=4ea14c14 solution_id=dbacb1fc -->

**Name:** Conversation in the Hub's Selected Terminal (Opencode)

**Description:** This package's attended conversation drawn by the terminal the hub selected, the stock opencode client, through the hub's library entry point (`host_in_opencode`): each message is one run of the orchestrator's stream (grounded in the matched or selected quest, kept like the Textual screen's turn), the header says the quest, the persona, the model and the line of saved notes the turn looked at, the slash commands are the session's own handlers (`/quest` lists and selects, `/rep`, `/reps`, `/file`, `/model`, `/save`, `/load`, `/sessions`, `/status` and the rest of the supported set), and the client's model picker lists auto, the hub's tiers and the models it serves. A note typed while it works steers the live worker. The default of `chat` when the client is installed (`--screen auto`); `QAR_SCREEN=chat` or `--screen chat` keeps the Textual screen, which is also the fallback when the client is missing or of another major version.

**Advantages:** Gets the hub's selected terminal (tabs, its keys, its look) with this package's quests, personas and commands, and nothing generic is kept here.

**Disadvantages:** No numbered pickers, panels or keys of the Textual screen (/pause, /resume, /trace, /updates, /continue, the sources panel): those stay on the Textual screen. Needs the client installed (tested version named by the hub).

**Artifacts:**
- [quest_ai_runner/consciousness/terminal/opencode_terminal.py](terminal/opencode_terminal.py)

**Solution id:** [run-an-ai-session-in-a-terminal](#run-an-ai-session-in-a-terminal) (Run an AI session in a terminal)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### run-an-ai-session-in-a-terminal:hub_terminal

<!-- esoi-base: name=a9d577b3 description=286525db advantages=acff93f9 disadvantages=f290a015 artifacts=7be54d5a solution_id=dbacb1fc -->

**Name:** The Hub's Terminal with This Package's Binding

**Description:** The hub's Terminal Experience (its selected arm: a Textual screen, the standard-library one where Textual is missing) with this package's words, the person the AI acts for and the lane's ceilings supplied through the hub's binding points. Runs a goal on a real harness while the person watches, stops, resumes and steers it; a line after a run is a follow-up. Opt in with `quest-ai-runner chat --screen hub`.

**Advantages:** Meets the requirements the conversation screen misses and shares its screen, keys and controls with every other consumer of the hub; nothing generic is kept here.

**Disadvantages:** No counterpart yet for saved conversations, the picker, corpus personas or the model-tier menu, so it is not the default of `chat`.

**Artifacts:**
- [quest_ai_runner/consciousness/terminal/hub_terminal.py](terminal/hub_terminal.py)

**Solution id:** [run-an-ai-session-in-a-terminal](#run-an-ai-session-in-a-terminal) (Run an AI session in a terminal)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### quest-requests:quest_folder_bind

<!-- esoi-base: name=8e0f906f description=839a842f advantages=218d61f4 disadvantages=094bdca2 artifacts=a3561213 solution_id=a3990cad -->

**Name:** Folder Binding for a Quest with No Folder

**Description:** Gives an unmapped quest its own folder in one safe call: lists existing quest homes (read only), then merges one entry into the lane's folder map file under a lock, creates the folder inside the lane's own root, scaffolds the zones and syncs the quest into it. The autopilot brief opens with this as its first step and the poller re-reads the map file each scan.

**Advantages:** Never drops another entry, refuses a folder bound to another quest or outside the root, idempotent, and a new binding needs no restart.

**Disadvantages:** Which existing folder is the same quest is the run's own judgment, not computed; the map is only ever added to here, so moving a quest is a hand edit.

**Artifacts:**
- [quest_ai_runner/intelligence/higher_mind/objectives/quest_folder_bind.py](../intelligence/higher_mind/objectives/quest_folder_bind.py)

**Solution id:** [quest-requests](#quest-requests) (Take in Quest requests)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

## Metrics

### Metric for Help users discover what works for their intents

<!-- esoi-base: purpose=31a404fa cascading_conditionals=2b4e5f28 formula=0099c5fa cascading_conditionals_when=c6202eb3 solution_ids=3bf4ba80 measuring_solution_ids=554efb0d ideal_ids=be39bd36 -->

**Metric id:** metric-intent-evolution · **Measures:** [intent-evolution](#intent-evolution)

**Formula:** [(measurement-harness, 1)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](../self/measuring_methods/SPECS.md#measurement-harness))

**Purpose:** The balanced score of each implementation on the same Quest cases, one row per run pinned to the commit and the cases hash. Cannot see: Quest cases with a known outcome are few, so the rated first stage carries most of the early signal until real quests accumulate.

**Cascading conditionals:**
- idea [kind=idea | scale=default | tier=1]
  - **When:** a new alternative is described: rate its description on the five questions of the scale before it is built
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When:** an arm runs the whole Quest case set with no model call
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When:** a single real quest case runs end to end and is hand-read

**Solution ids:**
- [intent-evolution](#intent-evolution) (Help users discover what works for their intents)

**Measuring solution ids:**
- [measurement-harness](../self/measuring_methods/SPECS.md#measurement-harness)

**Ideal ids:**
- [ideal-most-likely-path](#ideal-most-likely-path) (Most-Likely Path)
- [ideal-moves-me-forward](#ideal-moves-me-forward) (Moves Me Forward Without Nagging)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Expiration, Parameters, Command, Parent metric ids.

### Metric for Make the assistant each Quest user's own

<!-- esoi-base: purpose=2316363c cascading_conditionals=2b4e5f28 formula=0099c5fa cascading_conditionals_when=e9e89627 solution_ids=0de25098 measuring_solution_ids=554efb0d -->

**Metric id:** metric-quest-consciousness · **Measures:** [quest-consciousness](../SPECS.md#quest-consciousness)

**Formula:** [(measurement-harness, 1)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](../self/measuring_methods/SPECS.md#measurement-harness))

**Purpose:** The share of Quest cases where the request is taken in once, the representative that fits handles it, and each decision reaches the person it belongs to before it is settled. Cannot see: A case with one person on a quest does not show a decision reaching the wrong teammate.

**Cascading conditionals:**
- idea [kind=idea | scale=default | tier=1]
  - **When:** a new alternative is described: rate its description on the five questions of the scale before it is built
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When:** the composition runs the whole Quest case set with no model call
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When:** a single real Quest case runs end to end through the five Consciousness records and is hand-read

**Solution ids:**
- [quest-consciousness](../SPECS.md#quest-consciousness) (Make the assistant each Quest user's own)

**Measuring solution ids:**
- [measurement-harness](../self/measuring_methods/SPECS.md#measurement-harness)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Expiration, Parameters, Ideal ids, Command, Parent metric ids.

### Metric for Prioritize what competes for attention

<!-- esoi-base: purpose=cdf84c71 cascading_conditionals=a80f474d formula=b802b04e cascading_conditionals_when=7d0aed33 solution_ids=42d140ba measuring_solution_ids=df7138e5 ideal_ids=da3d8476 command=7eb80a4e parent_metric_ids=6cddd6e3 -->

**Metric id:** metric-order-quest-work · **Measures:** [prioritize-what-competes-for-attention](#prioritize-what-competes-for-attention)

**Formula:** [(measurement-harness, 0.3333), (labelled-answer-check, 0.3333), (resource-metering, 0.3333)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](../self/measuring_methods/SPECS.md#measurement-harness))
> - **labelled-answer-check** ([labelled-answer-check](../self/measuring_methods/SPECS.md#labelled-answer-check))
> - **resource-metering** ([resource-metering](../self/measuring_methods/SPECS.md#resource-metering))

**Purpose:** BUILDS ON the hub's prioritization metric (esoi.toml [builds_on.order_quest_work.hub_cases], half of the number): the hub's invented, neutral cases each exercise one generic rule and are not copied here; an arm answers all of them and inherits the hub's gates, and Quest's cases add only Quest's own rules. Quest's own twenty cases carry the other half, each tagged with its use (work, asks or goals), for goals with its level (quest, solution milestone, period goal, the day's tasks) and with the Quest test or rule it came from (a quest list with a person's rank map, the autopilot's order of asks, goals and ideas, the goal horizons and ladder, open asks oldest first, the asks-for-you digest order, goals by deadline with completed last, solutions by milestone and metric age, a period goal with no metric value as its milestone, the day's goals with the AI rep's last). The day's scheduling (time blocks, sustained focus) has no Quest rule or case yet, so none is scored. Accuracy is the share of cases whose whole order equals the reviewed order, balanced with cost and time by [balance.order_quest_work]; mean pairwise agreement is in the details. The expected orders were written by hand from the rules, never by an arm. The number is not split by use: a use that fails lowers the same number. Cannot see: Twenty Quest cases, each taken from one Quest test or rule, so an ordering that only a live quest's data shows is not measured; whether the order is the one a person would choose is not scored, only that Quest's written rules are followed. The daily-task level has one case; how a day is scheduled for sustained focus is unmeasured until Quest has a written rule to take cases from. The day's scheduling (time blocks, sustained focus) has no Quest rule or case yet, so none is scored.

**Cascading conditionals:**
- offline [sample=full | real=no | gate=competitive | tier=2]
  - **When:** the Quest arm and the hub's arms ran the same cases

**Solution ids:**
- [prioritize-what-competes-for-attention](#prioritize-what-competes-for-attention) (Prioritize what competes for attention)

**Measuring solution ids:**
- [measurement-harness](../self/measuring_methods/SPECS.md#measurement-harness)
- [labelled-answer-check](../self/measuring_methods/SPECS.md#labelled-answer-check)
- [resource-metering](../self/measuring_methods/SPECS.md#resource-metering)

**Ideal ids:**
- [ideal-moves-me-forward](#ideal-moves-me-forward) (Moves Me Forward Without Nagging)

**Command:** esoi run order_quest_work --impl quest_ordering; esoi run order_quest_work --impl hub_stated_fields; esoi run order_quest_work --impl hub_as_given

**Parent metric ids:**
- [metric-quest-consciousness](#metric-for-make-the-assistant-each-quest-users-own)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Expiration, Parameters.

### Metric for Act when addressed

<!-- esoi-base: name=c92898ab cascading_conditionals=2b4e5f28 formula=83c74dba cascading_conditionals_instruction=9d91adc1 cascading_conditionals_when=bc14dd0c solution_ids=f22eb64c ideal_ids=635a506f parent_metric_ids=b5259a89 -->

**Metric id:** metric-act-when-addressed · **Measures:** [act-when-addressed](#act-when-addressed)

**Formula:** [(scripted-check, 1)]

**Name:** Acts When Addressed

**Cascading conditionals:**
- idea [kind=idea | scale=default | tier=1]
  - **Instruction:** Rate the description of the alternative on the five questions of the scale.
  - **When:** a new alternative is described: rate its description on the five questions of the scale before it is built
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **Instruction:** Run each labelled message through the chat setting and count the messages where whether the AI acted matches the label.
  - **When:** an arm runs the labelled messages with no model call
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **Instruction:** Run one real chat message end to end and read by hand whether the AI acted only when it was addressed.
  - **When:** a single real chat message runs end to end and is hand-read

**Solution ids:**
- [act-when-addressed](#act-when-addressed) (Act when addressed)

**Ideal ids:**
- [ideal-acts-when-addressed](#ideal-acts-when-addressed) (Acts When Addressed)

**Parent metric ids:**
- [metric-claim-reach](../SPECS.md#metric-for-use-the-best-tool-of-each-category)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Purpose:** text` to fill one): Purpose, Limitations, Expiration, Measuring solution ids, Parameters, Command.
