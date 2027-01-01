# Specifications of request-and-decision-routing

**Request and Decision Routing**
*Generated from the CSV files in this folder by `esoi check --write-docs` (or `esoi specs pages`). You may edit the fields below, here on GitHub or in an editor: write each field as `**Name**: text`, a list as bullets, a new specification as a `### new` heading with its fields under the kind it belongs to. A field written by a person carries `[human]` inside its bold name (generated; leave it as it is). Then run `esoi specs apply`, which writes your changes into the CSV files; `esoi check` reports a page with changes not yet applied. Lines that start with `>` are generated and are not read back.*

**Go to**: [Overview of this folder](README.md) · Parent intent: [Quest AI Runner](../SPECS.md#quest-ai-runner)

## Intent

### request-and-decision-routing

<!-- esoi-base: name=face92fa vision_statement=eb39408b implements=093a8482 artifacts=b6528486 description=ffaba569 advantages=637aae27 disadvantages=eb1c8f28 -->

**Name:** Request and Decision Routing

**Vision statement:** Quest tells the hub where each request comes from, who answers for the person and whose each decision is.

**Implements:** [declare-where-requests-and-decisions-go](../../quest_ai_runner/SPECS.md#declare-where-requests-and-decisions-go) (Declare where requests and decisions go)

**Artifacts:**
- [quest_ai_runner/consciousness](../../quest_ai_runner/consciousness)
- [quest_ai_runner/consciousness/request_intake](../../quest_ai_runner/consciousness/request_intake)
- [quest_ai_runner/body/intake_sources](../../quest_ai_runner/body/intake_sources)

**Description [human]:** Spec-only intent: the surfaces that take requests, the representatives who answer on them and the decisions waiting with their owners; its artifacts name the code folders.

**Advantages [human]:** A request and a decision each reach the person they belong to.

**Disadvantages [human]:** A spec-only intent: its code stays in the folders its artifacts name until the declarations move into one folder.

> Not filled in (add a line such as `**Opportunities:** text` to fill one): Opportunities, Solution coherence, Solution diagram, Definitions, Uses solution ids.

> **Definitions inherited from the intents above** (generated)
>
> - **Hub** ([defined in Quest AI Runner](../SPECS.md#quest-ai-runner)): The AI Hub of Hubs, the shared library that does the thinking any product could use: choosing what to read, planning, calling AI models, checking the work and learning from corrections.
> - **Quest** ([defined in Quest AI Runner](../SPECS.md#quest-ai-runner)): The app where a person keeps what they are working toward, with its goals, habits, notes and tasks.
> - **A quest** ([defined in Quest AI Runner](../SPECS.md#quest-ai-runner)): One thing a person is working toward in Quest, with everything recorded about it.
> - **Representative** ([defined in Quest AI Runner](../SPECS.md#quest-ai-runner)): The AI character that answers for a person or a team in Quest.

## Problems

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
- [quest-consciousness](../../quest_ai_runner/SPECS.md#quest-consciousness) (Make the assistant each Quest user's own)

**Ideal ids:**
- [QI3](../../quest_ai_runner/consciousness/SPECS.md#qi3) (Trusted Autonomy)

> Not filled in (add a line such as `**Context:** text` to fill one): Context, Constraints, Parent problem ids.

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
- [quest-consciousness](../../quest_ai_runner/SPECS.md#quest-consciousness) (Make the assistant each Quest user's own)
- [hand-off-a-goal](#hand-off-a-goal) (Hand off a goal)

**Ideal ids:**
- [ideal-right-rep](../../quest_ai_runner/consciousness/SPECS.md#ideal-right-rep) (Right Representative)

**Parent problem ids:**
- [QP2](../../quest_ai_runner/body/SPECS.md#qp2) (Help That Does Not Know The Person)

> Not filled in (add a line such as `**Context:** text` to fill one): Context, Constraints.

## Solutions

> **Solutions of this intent at a glance** (generated)
>
> - [quest-representatives](#quest-representatives): Choose by assignment, role, thread and the quests each representative holds, keep a thread's representative for the work it spawns, and ask the person only when two fit equally. Chosen now: [Persona Resolver Precedence for Queued Tasks (Today)](../../quest_ai_runner/consciousness/representatives/SPECS.md#quest-representativespersona_resolver_precedence) (it is the one selected and the metric determines it best, 28 of 32 in 2 runs of 16 cases).
> - [quest-decision-requests](#quest-decision-requests): Put the ask to the assignee on the quest, fall back to a teammate with the right role, hold it on the quest until answered, and never open a duplicate. A finished task needs a person only when the run's own record says so or the hub's Judgment Calls (a finished piece of work, small cross-checked structured calls at the fast tier, role judge-needs-person.view) says so from the output, the brief, the person's standing answers and the asks already made; Quest adds only where those are read from (the sink) and the filing through ask_policy.file_ask. The asks a run raised are found by the run's own create_decision record (consciousness/judgment_calls/run_asks.py), never by a marker line, a placeholder word, a question mark or word overlap, and a new ask on the quest is never guessed to be the run's. A needs_you result requires an ask that exists (real_decision_id). Chosen now: [Decision-Request Sink](../../quest_ai_runner/consciousness/SPECS.md#quest-decision-requestsquest_decision) (it is the one selected). [Fake-Backend Delivery Check](../../quest_ai_runner/consciousness/SPECS.md#quest-decision-requestsquest_decision_sink) is a challenger at offline.
> - [hand-off-a-goal](#hand-off-a-goal): A prompt declared as a prompt spec makes one model call to decide who a new goal belongs to and whether an AI can take it over. Chosen now: [Two Small Model Verdicts When a Goal Is Created (Today)](../../quest_ai_runner/consciousness/SPECS.md#hand-off-a-goalmodel_judge) (it is the one selected and it leads the metric, 17 of 18 cases).

### quest-representatives

<!-- esoi-base: name=933a3c93 approach=216351a6 purpose=bcb6a548 description=877f832e out_of_scope=2abd57ce measures_of_success=5a96197a milestones=6eec3b84 knowledge=44c24300 tags=9f25e11a parameters=417d8fb2 inputs=31c96af9 outputs=1087fabd effects=70c36ccc usage_notes=74436f00 application_question=c8f69ca7 problem_ids=8b8c13af ideal_ids=b9e46a1b metric_ids=059e2dfa implementations=df96394f selected=8e64ed9d interface_name=d095904c authoritative_metric_id=059e2dfa milestones_sentence=734d4a57 -->

> Chosen now: [Persona Resolver Precedence for Queued Tasks (Today)](../../quest_ai_runner/consciousness/representatives/SPECS.md#quest-representativespersona_resolver_precedence) (it is the one selected and the metric determines it best, 28 of 32 in 2 runs of 16 cases).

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
- [ideal-right-rep](../../quest_ai_runner/consciousness/SPECS.md#ideal-right-rep) (Right Representative)

**Metric ids:**
- [metric-select-a-rep](../../quest_ai_runner/intelligence/higher_mind/objectives/SPECS.md#metric-for-put-each-request-with-its-fitting-representative)

**Implementations:**
- [creator_keeps_it](../../evaluation/components/hand_off_a_goal/impls/SPECS.md#quest-representativescreator_keeps_it) (Creator Keeps the Goal, No Model Call (Floor, Proposed))
- [persona_resolver_precedence](../../quest_ai_runner/consciousness/representatives/SPECS.md#quest-representativespersona_resolver_precedence) (Persona Resolver Precedence for Queued Tasks (Today))
- [host_assigned_classifier](../../quest_ai_runner/consciousness/SPECS.md#quest-representativeshost_assigned_classifier) (Host Chat Classifier Among Assigned Representatives (Today, in the Host))
- [thread_holds_its_rep](../../quest_ai_runner/consciousness/SPECS.md#quest-representativesthread_holds_its_rep) (A Thread Keeps Its Representative (Proposed))
- [fit_by_role_and_quests](../../quest_ai_runner/consciousness/SPECS.md#quest-representativesfit_by_role_and_quests) (Fit by Role, Assigned Quests and Intent Branch (Proposed))
- [ask_the_person](../../quest_ai_runner/consciousness/SPECS.md#quest-representativesask_the_person) (Ask the Person on an Equal Fit (Proposed))

**Selected:** [persona_resolver_precedence](../../quest_ai_runner/consciousness/representatives/SPECS.md#quest-representativespersona_resolver_precedence) (Persona Resolver Precedence for Queued Tasks (Today))

**Interface name:** RepSelecting

**Authoritative metric id:** [metric-select-a-rep](../../quest_ai_runner/intelligence/higher_mind/objectives/SPECS.md#metric-for-put-each-request-with-its-fitting-representative)

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Limitations:** text` to fill one): Limitations, Operator, Specializes, Adopts.

### quest-decision-requests

<!-- esoi-base: name=81e8d163 approach=467de600 purpose=dbf087d9 description=91786e77 out_of_scope=36c33bd6 measures_of_success=416f4df9 milestones=99c535e7 knowledge=8e282a08 tags=a1fbed91 parameters=370a7f8f inputs=7d66afef outputs=6cb11292 effects=b5b80d1c usage_notes=69611a90 application_question=9a645d83 operator=774b3eb7 problem_ids=7c37f46d ideal_ids=5d98769f metric_ids=38fdbde0 implementations=574317fd selected=7a23e18b interface_name=25105813 milestones_sentence=1c1cc473 -->

> Chosen now: [Decision-Request Sink](../../quest_ai_runner/consciousness/SPECS.md#quest-decision-requestsquest_decision) (it is the one selected). [Fake-Backend Delivery Check](../../quest_ai_runner/consciousness/SPECS.md#quest-decision-requestsquest_decision_sink) is a challenger at offline.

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

**Operator:** the decision sink (automation)

**Problem ids:**
- [QP3](#qp3) (Decisions Not Reaching The Person)

**Ideal ids:**
- [QI3](../../quest_ai_runner/consciousness/SPECS.md#qi3) (Trusted Autonomy)

**Metric ids:**
- [metric-escalate-to-a-human](../../quest_ai_runner/intelligence/nervous_system/SPECS.md#metric-for-send-a-decision-to-the-person-it-belongs-to)

**Implementations:**
- [quest_decision](../../quest_ai_runner/consciousness/SPECS.md#quest-decision-requestsquest_decision) (Decision-Request Sink)
- [quest_decision_sink](../../quest_ai_runner/consciousness/SPECS.md#quest-decision-requestsquest_decision_sink) (Fake-Backend Delivery Check)

**Selected:** [quest_decision](../../quest_ai_runner/consciousness/SPECS.md#quest-decision-requestsquest_decision) (Decision-Request Sink)

**Interface name:** EscalationSink

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Limitations:** text` to fill one): Limitations, Specializes, Authoritative metric id, Adopts.

### hand-off-a-goal

<!-- esoi-base: name=370ba990 approach=be2b3eaa purpose=bb4b8b91 description=82d0bc67 out_of_scope=205dcaaf measures_of_success=d1fd9513 milestones=cee6c481 knowledge=2f24696f parameters=1969c055 inputs=9371bbe6 outputs=5801d143 effects=249584c8 usage_notes=d11e3130 problem_ids=8b8c13af ideal_ids=b9e46a1b metric_ids=6a5eb340 implementations=6ebc3937 selected=6ebc3937 interface_name=a5abf38d authoritative_metric_id=6a5eb340 milestones_sentence=bfbfcdcf -->

> Chosen now: [Two Small Model Verdicts When a Goal Is Created (Today)](../../quest_ai_runner/consciousness/SPECS.md#hand-off-a-goalmodel_judge) (it is the one selected and it leads the metric, 17 of 18 cases).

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

**Problem ids:**
- [prob-wrong-or-inconsistent-rep](#prob-wrong-or-inconsistent-rep) (Wrong Or Inconsistent Representative)

**Ideal ids:**
- [ideal-right-rep](../../quest_ai_runner/consciousness/SPECS.md#ideal-right-rep) (Right Representative)

**Metric ids:**
- [metric-hand-off-a-goal](../../quest_ai_runner/body/SPECS.md#metric-for-hand-off-a-goal)

**Implementations:**
- [model_judge](../../quest_ai_runner/consciousness/SPECS.md#hand-off-a-goalmodel_judge) (Two Small Model Verdicts When a Goal Is Created (Today))

**Selected:** [model_judge](../../quest_ai_runner/consciousness/SPECS.md#hand-off-a-goalmodel_judge) (Two Small Model Verdicts When a Goal Is Created (Today))

**Interface name:** GoalHandingOff

**Authoritative metric id:** [metric-hand-off-a-goal](../../quest_ai_runner/body/SPECS.md#metric-for-hand-off-a-goal)

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Limitations:** text` to fill one): Limitations, Tags, Application question, Operator, Specializes, Adopts.
