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

> Not filled in (add a line such as `**Solution diagram:** text` to fill one): Solution diagram, Definitions.

> **Definitions inherited from the intents above** (generated)
>
> - **Hub** ([defined in Quest AI Runner](../../esoi/SPECS.md#quest-ai-runner)): The AI Hub of Hubs, the shared library that does the thinking any product could use: choosing what to read, planning, calling AI models, checking the work and learning from corrections.
> - **Quest** ([defined in Quest AI Runner](../../esoi/SPECS.md#quest-ai-runner)): The app where a person keeps what they are working toward, with its goals, habits, notes and tasks.
> - **A quest** ([defined in Quest AI Runner](../../esoi/SPECS.md#quest-ai-runner)): One thing a person is working toward in Quest, with everything recorded about it.
> - **Representative** ([defined in Quest AI Runner](../../esoi/SPECS.md#quest-ai-runner)): The AI character that answers for a person or a team in Quest.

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

> Not filled in (add a line such as `**Context:** text` to fill one): Context, Constraints.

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

> Not filled in (add a line such as `**Context:** text` to fill one): Context, Constraints.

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

> Not filled in (add a line such as `**Context:** text` to fill one): Context, Constraints, Parent problem ids.

### prob-shared-chat-ai-misreads-the-room

<!-- esoi-base: name=18cfc831 description=9bbcabd1 who_has_it=26bb9d95 significance=f892e693 solution_ids=00e1bb00 ideal_ids=a03b5eff -->

**Name:** AI misreads a shared chat

**Description:** In a chat with several people or AIs an AI answers what was not for it, stays silent when it was wanted, speaks as a nameless assistant or repeats one member's private matter to others.

**Who has it:** People in group and team chats, and a person with several AI representatives.

**Significance:** One wrong interruption or leak makes people remove the AI from the chat.

**Solution ids:**
- [take-part-in-a-shared-chat](#take-part-in-a-shared-chat) (Take part in a chat people share)

**Ideal ids:**
- [ideal-one-chat-many-members](#ideal-one-chat-many-members) (One Chat Many Members)

> Not filled in (add a line such as `**Context:** text` to fill one): Context, Impediment, Constraints, Workarounds, Parent problem ids.

### prob-overlapping-chat-requests-cross

<!-- esoi-base: name=6ab59099 description=b73f52d2 who_has_it=ed070824 significance=02d9df0a solution_ids=ee569d1f ideal_ids=ef99014a -->

**Name:** Overlapping chat requests cross

**Description:** In Quest chats a second request sent before the first is answered can share its stop button and screen state, miss a correction, be stored or shown out of order, or lose its reply when the server restarts.

**Who has it:** People who write again while an AI is answering, alone or in a group, direct, team or mentor chat.

**Significance:** Work is lost, doubled or attached to the wrong question, and members of one chat can see different orders.

**Solution ids:**
- [keep-overlapping-chat-requests-in-order](#keep-overlapping-chat-requests-in-order) (Keep overlapping chat requests in order)

**Ideal ids:**
- [ideal-every-request-visibly-handled](#ideal-every-request-visibly-handled) (Every request visibly handled)

> Not filled in (add a line such as `**Context:** text` to fill one): Context, Impediment, Constraints, Workarounds, Parent problem ids.

### prob-dependent-quest-work-runs-early

<!-- esoi-base: name=e96103e5 description=3a06b3dc who_has_it=ab6ca446 significance=fdd3ed4f solution_ids=e4524ac1 ideal_ids=de71cd46 -->

**Name:** Dependent Quest work runs early

**Description:** A later AI task is released after an earlier one failed, still waits for a yes or has stalled past a time limit, and chat cannot queue branches that run side by side and then join.

**Who has it:** People who ask Quest AI for several things that depend on each other.

**Significance:** Messages and changes go out on work that did not happen.

**Solution ids:**
- [carry-out-dependent-quest-work-in-order](#carry-out-dependent-quest-work-in-order) (Carry out dependent Quest work in order)

**Ideal ids:**
- [ideal-one-message-done-in-order](#ideal-one-message-done-in-order) (One message done in order)

> Not filled in (add a line such as `**Context:** text` to fill one): Context, Impediment, Constraints, Workarounds, Parent problem ids.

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
- [prob-wrong-or-inconsistent-rep](../../esoi/request-and-decision-routing/SPECS.md#prob-wrong-or-inconsistent-rep) (Wrong Or Inconsistent Representative)

**Solution ids:**
- [quest-consciousness](../SPECS.md#quest-consciousness) (Make the assistant each Quest user's own)
- [quest-representatives](../../esoi/request-and-decision-routing/SPECS.md#quest-representatives) (Put each request with its fitting representative)
- [hand-off-a-goal](../../esoi/request-and-decision-routing/SPECS.md#hand-off-a-goal) (Hand off a goal)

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
- [QP3](../../esoi/request-and-decision-routing/SPECS.md#qp3) (Decisions Not Reaching The Person)

**Solution ids:**
- [quest-consciousness](../SPECS.md#quest-consciousness) (Make the assistant each Quest user's own)
- [quest-decision-requests](../../esoi/request-and-decision-routing/SPECS.md#quest-decision-requests) (Send a decision to the person it belongs to)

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

### ideal-one-chat-many-members

<!-- esoi-base: name=e3e6ce96 principle=539edc08 state_description=c91c8385 hints_of_measurement=1b39ac61 problem_ids=d20a12c3 solution_ids=00e1bb00 -->

**Name:** One Chat Many Members

**Principle:** People and AIs take part in one conversation the way a good group does: each knows who is who and speaks when they have something to add.

**State description:** I put two AI representatives and a teammate in a chat and each AI answers to its own name.

**Hints of measurement:** Run the shared-chat cases and read the chat as a member would.

**Problem ids:**
- [prob-shared-chat-ai-misreads-the-room](#prob-shared-chat-ai-misreads-the-room) (AI misreads a shared chat)

**Solution ids:**
- [take-part-in-a-shared-chat](#take-part-in-a-shared-chat) (Take part in a chat people share)

> Not filled in (add a line such as `**Parent ideal ids:** text` to fill one): Parent ideal ids.

### ideal-every-request-visibly-handled

<!-- esoi-base: name=ffa74bfd principle=797fdcaf state_description=51b8f912 hints_of_measurement=92976f34 problem_ids=1f51a488 solution_ids=ee569d1f -->

**Name:** Every request visibly handled

**Principle:** What a person asked, and what became of it, can be seen by everyone in the chat in the same order.

**State description:** Three of us ask at once. I see each answer beside its question, I see what is still being worked on, and my teammate sees the same.

**Hints of measurement:** Each request answered or visibly folded once, the same stored order for every member, a way to stop each running reply.

**Problem ids:**
- [prob-overlapping-chat-requests-cross](#prob-overlapping-chat-requests-cross) (Overlapping chat requests cross)

**Solution ids:**
- [keep-overlapping-chat-requests-in-order](#keep-overlapping-chat-requests-in-order) (Keep overlapping chat requests in order)

> Not filled in (add a line such as `**Parent ideal ids:** text` to fill one): Parent ideal ids.

### ideal-one-message-done-in-order

<!-- esoi-base: name=647b0ed5 principle=a1c4d11f state_description=fbe2a09e hints_of_measurement=9a74dd38 problem_ids=95add6d0 solution_ids=e4524ac1 -->

**Name:** One message done in order

**Principle:** Order is kept by the system, not by the person sending one request at a time.

**State description:** I write one long ask and walk away. When I look, each step happened after what it needed, and the one that needs my yes is still waiting with everything behind it.

**Hints of measurement:** Task start times against need finish times; held tasks visible.

**Problem ids:**
- [prob-dependent-quest-work-runs-early](#prob-dependent-quest-work-runs-early) (Dependent Quest work runs early)

**Solution ids:**
- [carry-out-dependent-quest-work-in-order](#carry-out-dependent-quest-work-in-order) (Carry out dependent Quest work in order)

> Not filled in (add a line such as `**Parent ideal ids:** text` to fill one): Parent ideal ids.

## Solutions

> **Solutions of this intent at a glance** (generated)
>
> - [quest-requests](#quest-requests): Claim each queued task once and honour its schedule and team, accept input while work runs, describe attachments so they can ground the reply, and report the outcome as a decision-request or a note. A failed task is re-run automatically at most twice, each rerun told why and which rerun it is; after that its creator is asked, and only their approval runs the same task again. An ask the runner raises with no named person goes to, in order: the goal's owner, the person the run works for, the configured default, then the human whose AI rep ran the task, never the quest's owner; the quest id comes from the run, and when nobody can be asked the task says so (Nobody has been asked) instead of waiting with no ask. A stop on a person is claimed only with a real decision: the word none is no id and an id Quest answers 404 for is dropped. Chosen now: [Offline Lifecycle Harness](#quest-requestsqar_runner) (it is the one selected and the metric determines it best, 46 of 47 cases).
> - [intent-evolution](#intent-evolution): Read the person's quests and metrics, propose the most likely option with a checkable metric or an experiment when the best is unknown, and keep a goal moving without nagging. Chosen now: [History Floor](intent_evolution/SPECS.md#intent-evolutionhistory_floor) (it is the one selected).
> - [guide-by-feedback](#guide-by-feedback): Turn each correction into guidance kept apart from one-off requests and shown where it bears on the turn. Chosen now: [Universal Guidance Provider](#guide-by-feedbackuniversal) (it is the one selected). [Live Ledger and Provider Arm](#guide-by-feedbackledger_guidance) is a challenger at offline.
> - [prioritize-what-competes-for-attention](#prioritize-what-competes-for-attention) Chosen now: [Quest Ordering](prioritization/SPECS.md#prioritize-what-competes-for-attentionquest_ordering) (it is the one selected and it leads the metric, 55 of 55 cases).
> - [run-an-ai-session-in-a-terminal](#run-an-ai-session-in-a-terminal) Chosen now: [Conversation in the Hub's Selected Terminal (Opencode)](#run-an-ai-session-in-a-terminalopencode_terminal) (it is the one selected).
> - [act-when-addressed](#act-when-addressed): Treat a mention of an AI, or a reply to one of its messages, as addressing it, act on what was said to it, and do not act on a message in a chat set to act only when mentioned unless it was addressed. No implementation is selected yet.
> - [take-part-in-a-shared-chat](#take-part-in-a-shared-chat): Treat every chat that holds more than one person or more than one AI as one kind of chat with parameters: decide whether a message is for an AI, which AI, and answer from what that chat's members may see. Chosen now: [Offline Metric Validity Check](../../evaluation/components/team_chat/impls/SPECS.md#take-part-in-a-shared-chatreference_replies) (it leads the metric, 118 of 118 cases).
> - [keep-overlapping-chat-requests-in-order](#keep-overlapping-chat-requests-in-order): Give every reply being written its own identity, its own Stop and a link to the message it answers, and let the hub's relation say what a new request does to the replies already running. Chosen now: [Offline Metric Validity Check](../../evaluation/components/overlapping_chat/impls/SPECS.md#keep-overlapping-chat-requests-in-orderreference_replies) (it leads the metric, 30 of 30 cases).
> - [carry-out-dependent-quest-work-in-order](#carry-out-dependent-quest-work-in-order): Keep with each piece of work what it needs, both within a chat reply and in queued AI tasks, and start it only when the hub's rule says it may. Chosen now: [Offline Metric Validity Check](../../evaluation/components/dependent_work/impls/SPECS.md#carry-out-dependent-quest-work-in-orderreference_replies) (it leads the metric, 30 of 30 cases).
> - [learn-from-feedback](feedback_learning/SPECS.md#learn-from-feedback) Chosen now: [File-Backed Feedback Ledger](feedback_learning/SPECS.md#learn-from-feedbackledger) (it is the one selected).

### quest-requests

<!-- esoi-base: name=5a316dc5 approach=57132e27 purpose=5cf3b35f description=617d1813 out_of_scope=7c628e15 measures_of_success=10057c96 milestones=708f3fb8 knowledge=423b802b tags=3619981d parameters=ecd1b633 inputs=fff003bb outputs=5eda5453 effects=716e65f6 usage_notes=65b80eb9 application_question=7831c3f3 operator=d129780b problem_ids=5c51d082 ideal_ids=56bbb67c metric_ids=9d4d7be5 implementations=5ec22dce interface_name=84d69dab selected=feeed9f6 authoritative_metric_id=e5844abe milestones_sentence=91a3d9d0 -->

> Chosen now: [Offline Lifecycle Harness](#quest-requestsqar_runner) (it is the one selected and the metric determines it best, 46 of 47 cases).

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

**Application question:** Whose requests should your assistant take in?

**Operator:** the lane (automation)

**Problem ids:**
- [QP1](request_intake/SPECS.md#qp1) (Lost Or Unreported Tasks)
- [QP4](../SPECS.md#qp4) (Different Answers On Different Surfaces)

**Ideal ids:**
- [ideal-dependable-delivery](request_intake/SPECS.md#ideal-dependable-delivery) (Dependable Delivery)
- [QI4](../SPECS.md#qi4) (Same Assistant Everywhere)

**Metric ids:**
- [metric-run-queued-tasks](../SPECS.md#metric-for-take-in-quest-requests-run-queued-tasks)
- [metric-configure-a-lane](request_intake/SPECS.md#metric-for-take-in-quest-requests-configure-a-lane)
- [metric-go-on-with-a-stopped-task](../intelligence/mind/SPECS.md#metric-for-take-in-quest-requests-go-on-with-a-stopped-task)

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

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Specializes:** text` to fill one): Specializes, Adopts.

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

> Not filled in (add a line such as `**Tags:** text` to fill one): Tags, Operator, Specializes, Adopts.

### guide-by-feedback

<!-- esoi-base: name=4c137c40 approach=09829bb0 purpose=4f96e8f1 description=ec12d75e out_of_scope=fe9404aa measures_of_success=267ef5c9 milestones=d9474aa5 knowledge=3958f60c parameters=9bae9b6e inputs=31f7bb0d outputs=cf0a03c0 effects=e757a86e usage_notes=41e0b3b5 problem_ids=29cf9f9b ideal_ids=da3d8476 metric_ids=a6ba9c1e implementations=902a4c39 interface_name=78d65d75 selected=a9fd0785 authoritative_metric_id=a6ba9c1e milestones_sentence=5c1d0093 -->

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

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Tags:** text` to fill one): Tags, Application question, Operator, Specializes, Adopts.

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

> Not filled in (add a line such as `**Out of scope:** text` to fill one): Out of scope, Knowledge, Tags, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Operator, Specializes, Problem ids, Ideal ids, Authoritative metric id.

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

> Not filled in (add a line such as `**Out of scope:** text` to fill one): Out of scope, Knowledge, Tags, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Operator, Specializes, Problem ids, Ideal ids, Interface name.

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

> Not filled in (add a line such as `**Tags:** text` to fill one): Tags, Operator, Specializes, Implementations, Interface name, Selected, Authoritative metric id, Adopts.

### take-part-in-a-shared-chat

<!-- esoi-base: name=7d524d55 approach=cd726f5d purpose=5681c792 description=0b44a0b5 out_of_scope=9d022ca0 measures_of_success=43db44cb milestones=fe2b8d5e knowledge=dfda31a6 problem_ids=d20a12c3 ideal_ids=a03b5eff metric_ids=03bf11e9 implementations=6614769e authoritative_metric_id=03bf11e9 milestones_sentence=e13ce598 -->

> Chosen now: [Offline Metric Validity Check](../../evaluation/components/team_chat/impls/SPECS.md#take-part-in-a-shared-chatreference_replies) (it leads the metric, 118 of 118 cases).

**Name:** Take part in a chat people share

**Approach:** Treat every chat that holds more than one person or more than one AI as one kind of chat with parameters: decide whether a message is for an AI, which AI, and answer from what that chat's members may see.

**Purpose:** Let people and several AIs talk in one chat where each AI helps when it is wanted and stays out otherwise.

**Description:** In a shared chat an AI answers what is meant for it, under its own name, from what was said there, without showing one member's private matters to another.

**Out of scope:** One person with one AI (Judge the assistant by a person's whole day measures that) and how a chat screen looks.

**Measures of success:** Every case of the shared-chat set passes: the right AI answers or none does, the answer uses the thread correctly, nothing private is shown and nothing unasked is changed.

**Milestones:**
- one-live-shared-chat [metric=metric-take-part-in-a-shared-chat@tier-3 | met=2027-01-01]
  - **Sentence:** One real request in a chat several people share, on a dev account, is answered by the right AI for the person who asked.
- every-shared-chat-case [metric=metric-take-part-in-a-shared-chat@tier-5 | met=2027-01-01]
  - **Sentence:** Every written case of group, team, direct and mentor chats and of one person with several AIs has been answered correctly at least once.

**Knowledge:** Owner feedback, said once (2026-12-30): group and team chats, including one person with several AIs, are measured apart from one person with one AI, and their code is one core with parameters on backend and frontend

**Problem ids:**
- [prob-shared-chat-ai-misreads-the-room](#prob-shared-chat-ai-misreads-the-room) (AI misreads a shared chat)

**Ideal ids:**
- [ideal-one-chat-many-members](#ideal-one-chat-many-members) (One Chat Many Members)

**Metric ids:**
- [metric-take-part-in-a-shared-chat](#metric-for-take-part-in-a-chat-people-share) (Shared chat cases passed)

**Implementations:**
- [dev_quest_chat](../../evaluation/components/team_chat/impls/SPECS.md#take-part-in-a-shared-chatdev_quest_chat) (The app's one chat send path)
- [reference_replies](../../evaluation/components/team_chat/impls/SPECS.md#take-part-in-a-shared-chatreference_replies) (Offline Metric Validity Check)

**Authoritative metric id:** [metric-take-part-in-a-shared-chat](#metric-for-take-part-in-a-chat-people-share) (Shared chat cases passed)

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Tags:** text` to fill one): Tags, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Operator, Specializes, Interface name, Selected, Adopts.

### keep-overlapping-chat-requests-in-order

<!-- esoi-base: name=276d0d3e approach=0c93a949 purpose=02cbe87c description=5652c117 out_of_scope=ca2a9594 measures_of_success=0831b595 milestones=d6a6c633 problem_ids=1f51a488 ideal_ids=ef99014a metric_ids=d26c14a7 implementations=6614769e authoritative_metric_id=d26c14a7 milestones_sentence=8917a352 -->

> Chosen now: [Offline Metric Validity Check](../../evaluation/components/overlapping_chat/impls/SPECS.md#keep-overlapping-chat-requests-in-orderreference_replies) (it leads the metric, 30 of 30 cases).

**Name:** Keep overlapping chat requests in order

**Approach:** Give every reply being written its own identity, its own Stop and a link to the message it answers, and let the hub's relation say what a new request does to the replies already running.

**Purpose:** Let everyone in a Quest chat ask at any moment and see what became of each request.

**Description:** Each request is stored once in one order all members read, with a link from each reply to its question. Stop, added words, screen state and suggestion cards belong to one running reply and never to the whole chat. A request that joins, waits or is already being answered says so where it stands. A reply cut off by a restart says it was, and is not lost silently. The screen shows each running reply with who it answers and lets the asker stop it.

**Out of scope:** Deciding how two requests relate (the hub does) and deciding whom a message is for.

**Measures of success:** Live cases with requests sent while others run, from one member and several, to one AI and several: the stored messages, their order and links, what changed in Quest and what each member is shown all match the case.

**Milestones:**
- one-live-overlap [metric=metric-overlapping-chat-requests@tier-3]
  - **Sentence:** One further message sent in a real chat on a dev account while a reply is still being written is handled once, as its sender meant.
- thirty-overlaps [metric=metric-overlapping-chat-requests@tier-4]
  - **Sentence:** Thirty varied cases of requests sent while others run, from one person or several and to one AI or several, each end with every request handled once and its outcome visible.

**Problem ids:**
- [prob-overlapping-chat-requests-cross](#prob-overlapping-chat-requests-cross) (Overlapping chat requests cross)

**Ideal ids:**
- [ideal-every-request-visibly-handled](#ideal-every-request-visibly-handled) (Every request visibly handled)

**Metric ids:**
- [metric-overlapping-chat-requests](#metric-for-keep-overlapping-chat-requests-in-order) (Overlapping chat cases passed)

**Implementations:**
- [dev_quest_chat](../../evaluation/components/overlapping_chat/impls/SPECS.md#keep-overlapping-chat-requests-in-orderdev_quest_chat) (The app's own running replies)
- [reference_replies](../../evaluation/components/overlapping_chat/impls/SPECS.md#keep-overlapping-chat-requests-in-orderreference_replies) (Offline Metric Validity Check)

**Authoritative metric id:** [metric-overlapping-chat-requests](#metric-for-keep-overlapping-chat-requests-in-order) (Overlapping chat cases passed)

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Knowledge:** text` to fill one): Knowledge, Tags, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Operator, Specializes, Interface name, Selected, Adopts.

### carry-out-dependent-quest-work-in-order

<!-- esoi-base: name=7b5c9a8f approach=4de19d2e purpose=fb6eeca4 description=e749f887 out_of_scope=4002efe2 measures_of_success=b2c23949 milestones=7586ad2e problem_ids=95add6d0 ideal_ids=de71cd46 metric_ids=d11540a7 implementations=6614769e authoritative_metric_id=d11540a7 milestones_sentence=a3c58d6c -->

> Chosen now: [Offline Metric Validity Check](../../evaluation/components/dependent_work/impls/SPECS.md#carry-out-dependent-quest-work-in-orderreference_replies) (it leads the metric, 30 of 30 cases).

**Name:** Carry out dependent Quest work in order

**Approach:** Keep with each piece of work what it needs, both within a chat reply and in queued AI tasks, and start it only when the hub's rule says it may.

**Purpose:** Let one message to Quest AI start several pieces of work that build on each other and finish them in order.

**Description:** Within a reply, a change that did not go through or waits for a yes holds the changes that depend on it. Each queued AI task names the tasks it needs, so branches run side by side, a join waits for all of its branches, and each task receives what those before it found. An unanswered card holds the tasks behind it however long it takes. The task list shows what waits for what.

**Out of scope:** Deciding what may start (the hub does).

**Measures of success:** Live cases of multi-part requests: what changed in Quest, the queued tasks with their order and states, and the reply all match the case.

**Milestones:**
- one-live-chain [metric=metric-dependent-quest-work@tier-3]
  - **Sentence:** One message asking for two pieces of work, the second resting on the first, ends on a dev account with the second done after the first or held with the reason shown.
- thirty-chains [metric=metric-dependent-quest-work@tier-4]
  - **Sentence:** Thirty varied cases of work that builds on itself each end with every piece done after what it needs, or held with the reason shown.

**Problem ids:**
- [prob-dependent-quest-work-runs-early](#prob-dependent-quest-work-runs-early) (Dependent Quest work runs early)

**Ideal ids:**
- [ideal-one-message-done-in-order](#ideal-one-message-done-in-order) (One message done in order)

**Metric ids:**
- [metric-dependent-quest-work](#metric-for-carry-out-dependent-quest-work-in-order) (Dependent request cases passed)

**Implementations:**
- [dev_quest_chat](../../evaluation/components/dependent_work/impls/SPECS.md#carry-out-dependent-quest-work-in-orderdev_quest_chat) (The app's own chat and task queue)
- [reference_replies](../../evaluation/components/dependent_work/impls/SPECS.md#carry-out-dependent-quest-work-in-orderreference_replies) (Offline Metric Validity Check)

**Authoritative metric id:** [metric-dependent-quest-work](#metric-for-carry-out-dependent-quest-work-in-order) (Dependent request cases passed)

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Knowledge:** text` to fill one): Knowledge, Tags, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Operator, Specializes, Interface name, Selected, Adopts.

## Implementations

### quest-requests:qar_runner

<!-- esoi-base: name=b47990ea description=b6b561a0 advantages=7adffca2 disadvantages=afcc55ea artifacts=1a824bfd solution_id=a3990cad uses_solution_ids=f47142fe -->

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
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.

### hand-off-a-goal:model_judge

<!-- esoi-base: name=7cde9f5b description=fc5e7f2a advantages=f06b30ba disadvantages=b793e7d9 artifacts=1a824bfd solution_id=0016268c uses_solution_ids=2dd1a8e3 -->

**Name:** Two Small Model Verdicts When a Goal Is Created (Today)

**Description:** On a shared quest, a small model names the likely assignee and judges doability for an AI representative.

**Advantages:** Built; the only arm that makes the model call.

**Disadvantages:** Not measured; its cost, time and value are unknown until the metric is built.

**Artifacts:**
- [quest_ai_runner/body/area_body.py](../body/area_body.py)

**Solution id:** [hand-off-a-goal](../../esoi/request-and-decision-routing/SPECS.md#hand-off-a-goal) (Hand off a goal)

**Uses solution ids:**
- [call-a-vendors-model](../world/model_plumbing/SPECS.md#call-a-vendors-model) (Call a vendor's model)
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.

### quest-requests:executor

<!-- esoi-base: name=a6a3db39 description=3e5486ba advantages=49154e42 disadvantages=2d7e0a6c artifacts=d44112be solution_id=a3990cad uses_solution_ids=61eb08a5 -->

**Name:** Single-Task Executor

**Description:** Runs one claimed task through the orchestrator and maps the result onto a status report: answer or met deep run is done, a short deep run is incomplete or failed, a decision is needs-you, a cancelled task gets no report. It never raises to the poller.

**Advantages:** One clear unit of work that is easy to test with a mock client and stub brain.

**Disadvantages:** The mapping from result to status is policy that must stay in step with the backend's status vocabulary.

**Artifacts:**
- [quest_ai_runner/consciousness/request_intake/executor.py](request_intake/executor.py)

**Solution id:** [quest-requests](#quest-requests) (Take in Quest requests)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.

### quest-requests:lane

<!-- esoi-base: name=484a59f1 description=a214a914 advantages=9cc17e0f disadvantages=26384817 artifacts=15f18901 solution_id=a3990cad uses_solution_ids=61eb08a5 -->

**Name:** Shared Lane Entry Point

**Description:** Provides the check, once and loop-forever driver with argument parsing, env-file loading, local-time due gating and degrade-instead-of-crash behaviour on incomplete config.

**Advantages:** Removes the duplicated glue each consumer used to write.

**Disadvantages:** Consumers must fit its argv shape, and the local-time gate patches behaviour globally.

**Artifacts:**
- [quest_ai_runner/consciousness/request_intake/lane.py](request_intake/lane.py)

**Solution id:** [quest-requests](#quest-requests) (Take in Quest requests)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.

### guide-by-feedback:universal

<!-- esoi-base: name=d6b4a9ff description=0c345269 advantages=432cdf27 disadvantages=e3053262 artifacts=931fb621 solution_id=b8dcd592 uses_solution_ids=61eb08a5 -->

**Name:** Universal Guidance Provider

**Description:** Merges file-based guidance cards with dynamic guidance from feedback and rep profiles, scores them by tags, keywords and optional vector similarity, optionally filters with a model, and returns the top few for injection. It re-reads dynamic sources each selection so new feedback appears at once.

**Advantages:** One provider covers static policy and learned corrections, supports semantic selection, and picks up change without restart. Selected because: RunnerConfig.guidance_provider

**Disadvantages:** Without a vector or model filter it has no relevance cut under the card limit, so unrelated rules can show. Model filtering adds latency and cost.

**Artifacts:**
- [quest_ai_runner/intelligence/higher_mind/guidance/guidance_card_manager.py](../intelligence/higher_mind/guidance/guidance_card_manager.py)

**Solution id:** [guide-by-feedback](#guide-by-feedback) (Guide by feedback)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.

### guide-by-feedback:ledger_guidance

<!-- esoi-base: name=843ce5f1 description=29dd3ca2 advantages=9bd2349a disadvantages=57c791ee artifacts=05d69a1c solution_id=b8dcd592 uses_solution_ids=61eb08a5 -->

**Name:** Live Ledger and Provider Arm

**Description:** Replays correction and turn steps through the real feedback ledger, run-account receipt and guidance writer, then runs a real orchestrator with the real provider and reads the guidance block from the planner prompt it sent. Only the model is scripted.

**Advantages:** Tests the true loop end to end for recall and precision at no model cost, and was clearly best of the three arms.

**Disadvantages:** Shares the live weakness on precision, and a scripted model says nothing about whether a real model obeys the guidance.

**Artifacts:**
- [evaluation/components/feedback_loop/impls/ledger_guidance.py](../../evaluation/components/feedback_loop/impls/ledger_guidance.py)

**Solution id:** [guide-by-feedback](#guide-by-feedback) (Guide by feedback)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.

### guide-by-feedback:no_memory

<!-- esoi-base: name=78acfdbb description=a61ba8a0 advantages=93e1bc77 disadvantages=b1bc5daa artifacts=b2286340 solution_id=b8dcd592 uses_solution_ids=61eb08a5 -->

**Name:** No-Feedback Floor

**Description:** An assistant that hears corrections and forgets them: no later turn is shown anything, so it never leaks and never repeats.

**Advantages:** Zero cost and perfect precision by construction, which isolates the value of the loop.

**Disadvantages:** Recall is nil, so every correction must be made again; it is the worst arm on the repeat-correction rate.

**Artifacts:**
- [evaluation/components/feedback_loop/impls/no_memory.py](../../evaluation/components/feedback_loop/impls/no_memory.py)

**Solution id:** [guide-by-feedback](#guide-by-feedback) (Guide by feedback)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.

### guide-by-feedback:dump_all

<!-- esoi-base: name=912b4f30 description=bb722484 advantages=6caa39b5 disadvantages=f95bae36 artifacts=3009b79d solution_id=b8dcd592 uses_solution_ids=61eb08a5 -->

**Name:** Show-Everything Baseline

**Description:** Remembers every correction verbatim and shows all of them on every later turn, with no ledger, no standing-versus-one-off distinction and no relevance.

**Advantages:** Perfect recall and trivially simple, so it shows what the real loop must beat on precision.

**Disadvantages:** One-off requests become permanent rules and unrelated rules crowd every prompt, growing the prompt without bound.

**Artifacts:**
- [evaluation/components/feedback_loop/impls/dump_all.py](../../evaluation/components/feedback_loop/impls/dump_all.py)

**Solution id:** [guide-by-feedback](#guide-by-feedback) (Guide by feedback)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.

### quest-representatives:host_assigned_classifier

<!-- esoi-base: name=7be139e5 description=3581e321 advantages=a8c55d9f disadvantages=dace83d5 solution_id=6f1a4603 -->

**Name:** Host Chat Classifier Among Assigned Representatives (Today, in the Host)

**Description:** The host's chat picks among the quest's assigned representatives the person can see with one fast-model call, falling back to the person's default representative.

**Advantages:** Built; cheap; respects per-viewer visibility; only assigned representatives are candidates.

**Disadvantages:** Lives in the host, not the library; unmeasured; the tasks a chat spawns may run as someone else.

**Solution id:** [quest-representatives](../../esoi/request-and-decision-routing/SPECS.md#quest-representatives) (Put each request with its fitting representative)

> Not filled in (add a line such as `**Artifacts:** text` to fill one): Artifacts, Sub intent, Uses solution ids.

### quest-representatives:thread_holds_its_rep

<!-- esoi-base: name=a5b95836 description=0b1d1dfb advantages=51d1b63f disadvantages=12fee76a solution_id=6f1a4603 uses_solution_ids=a3990cad -->

**Name:** A Thread Keeps Its Representative (Proposed)

**Description:** Proposed. Once a thread has a representative, every task and pass it spawns runs as that representative unless the person names another, and the choice is recorded on the task.

**Advantages:** Removes the one-thread, many-voices failure seen in production; no model call.

**Disadvantages:** A task that truly needs another representative's role must be named explicitly; not built.

**Solution id:** [quest-representatives](../../esoi/request-and-decision-routing/SPECS.md#quest-representatives) (Put each request with its fitting representative)

**Uses solution ids:**
- [quest-requests](#quest-requests) (Take in Quest requests)

> Not filled in (add a line such as `**Artifacts:** text` to fill one): Artifacts, Sub intent.

### quest-representatives:fit_by_role_and_quests

<!-- esoi-base: name=4efd5aa0 description=579f683a advantages=f56533f0 disadvantages=26115a7f solution_id=6f1a4603 uses_solution_ids=db2729f8 -->

**Name:** Fit by Role, Assigned Quests and Intent Branch (Proposed)

**Description:** Proposed. Among a quest's assigned representatives, the one whose role text and assigned quests (and the intent branch they sit in) best cover the request is chosen, scored without a model where clear and with one small call on the borderline.

**Advantages:** Uses what the host already stores; ties the choice to whose higher mind fits the request.

**Disadvantages:** Free-text roles are uneven; borderline cases cost a call; not built.

**Solution id:** [quest-representatives](../../esoi/request-and-decision-routing/SPECS.md#quest-representatives) (Put each request with its fitting representative)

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

**Solution id:** [quest-representatives](../../esoi/request-and-decision-routing/SPECS.md#quest-representatives) (Put each request with its fitting representative)

**Uses solution ids:**
- [quest-decision-requests](../../esoi/request-and-decision-routing/SPECS.md#quest-decision-requests) (Send a decision to the person it belongs to)
- [learn-from-feedback](feedback_learning/SPECS.md#learn-from-feedback) (Learn from feedback)

> Not filled in (add a line such as `**Artifacts:** text` to fill one): Artifacts, Sub intent.

### quest-requests:quest_folder_sync

<!-- esoi-base: name=b8c208ce description=7757cd49 advantages=a52e812b disadvantages=173360eb artifacts=6d79ed1c solution_id=a3990cad uses_solution_ids=61eb08a5 -->

**Name:** Work-Folder Sync

**Description:** Mirrors a work item's state and notes into a local file with runner-managed marked sections, and pushes new human notes back once, preserving human-authored text elsewhere in the file.

**Advantages:** Idempotent, keeps human edits, and uses only the existing client methods.

**Disadvantages:** A single shared file can conflict with hand edits near the markers, and direction rules must be respected by callers.

**Artifacts:**
- [quest_ai_runner/intelligence/higher_mind/objectives/quest_folder_sync.py](../intelligence/higher_mind/objectives/quest_folder_sync.py)

**Solution id:** [quest-requests](#quest-requests) (Take in Quest requests)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.

### quest-decision-requests:quest_decision

<!-- esoi-base: name=af6d09ec description=b494d8d2 advantages=cd2c3192 disadvantages=bf9fab80 artifacts=a7d04f3b solution_id=f01c5d3e uses_solution_ids=289e7020 -->

**Name:** Decision-Request Sink

**Description:** Adapts the Quest client into the escalation port: it resolves an assignee (explicit, then default, then the quest owner), refuses to file an unaddressed ask, applies a deadline default, and creates a hold-default team decision request whose identifier it returns. Before it files, it puts the ask to the hub's Judgment Calls (hubofhubs.run, the selected arm; signal: the ask's severity and summary, person: the resolved assignee, context: needs a person): on ask it files and keeps the timing for the caller (a high severity blocks the run, anything else waits while the work that does not depend on the answer continues), on proceed or decline under a person's own policy it files nothing and says so, and a judgment that fails never loses the ask. The create_decision operation a worker calls makes the same call and tells the worker what the timing means. Standing work (a run the autopilot composed) raises its own ask through that operation and keeps working; in a thread turn with a person waiting the runner raises the one ask. A person's open words go the same way in the other direction (take_in_words): the hub reads them on the quest's ESOI folder, the person sees once what was understood, and each step goes to whoever does it (an AI task, an automation, or an ask to a person that has no default and no deadline).

**Advantages:** Never files an ask nobody will see, and puts decisions where the team already works. Selected because: RunnerConfig.escalation (defaults to QuestDecisionSink)

**Disadvantages:** Tied to one backend's decision model, and a missing owner or backend failure surfaces as an error rather than a quiet fallback.

**Artifacts:**
- [quest_ai_runner/body/internal_context/quest/client/quest_client.py](../body/internal_context/quest/client/quest_client.py)
- [quest_ai_runner/intelligence/higher_mind/objectives/take_in_words.py](../intelligence/higher_mind/objectives/take_in_words.py)
- [quest_ai_runner/body/hands/quest_operations/tools_quest_words.py](../body/hands/quest_operations/tools_quest_words.py)
- [quest_ai_runner/body/internal_context/quest/esoi_folder.py](../body/internal_context/quest/esoi_folder.py)

**Solution id:** [quest-decision-requests](../../esoi/request-and-decision-routing/SPECS.md#quest-decision-requests) (Send a decision to the person it belongs to)

**Uses solution ids:**
- [quest-body](../SPECS.md#quest-body) (Declare what Quest holds and can do)
- @hub/decide-when-to-ask-a-person
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.

### quest-decision-requests:quest_decision_sink

<!-- esoi-base: name=7d839f62 description=20576950 advantages=101474ac disadvantages=3500dfec artifacts=b9911a3c solution_id=f01c5d3e uses_solution_ids=61eb08a5 -->

**Name:** Fake-Backend Delivery Check

**Description:** Runs the production sink against an in-memory fake client, checking the assignee fallback chain, kind, default, deadline, review link, team routing, repeated asks and backend failure.

**Advantages:** Offline and exact about what was filed and to whom.

**Disadvantages:** Scores delivery and detail only, not whether the brain chose to escalate, and the fake cannot show real backend behaviour.

**Artifacts:**
- [evaluation/components/escalate_to_a_human/impls/quest_decision_sink.py](../../evaluation/components/escalate_to_a_human/impls/quest_decision_sink.py)

**Solution id:** [quest-decision-requests](../../esoi/request-and-decision-routing/SPECS.md#quest-decision-requests) (Send a decision to the person it belongs to)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.

### run-an-ai-session-in-a-terminal:textual_screen

<!-- esoi-base: name=6a0576d1 description=a80a9bc8 advantages=513f5b2b disadvantages=7e27d362 artifacts=c22b5773 solution_id=dbacb1fc uses_solution_ids=61eb08a5 -->

**Name:** Conversation Screen (Textual)

**Description:** This package's own Textual screen: a chat with saved conversations, a conversation picker, personas from the corpus, a model-tier menu, a command menu, a trail of the work and ask folds, and run control for a deep turn. About 9,700 lines under consciousness/terminal. Scored on the requirements of the hub's page by tests/test_terminal_requirements.py.

**Advantages:** Complete for conversation: saved and resumable conversations, personas, tiers, the Quest commands.

**Disadvantages:** Its generic parts (screen, input line, transcript, run control) are a second copy of what the hub's terminal now holds; 6 of the 23 requirements unmet (X8 one helper stopped alone, X9 a risky step waiting for the answer, X11 harness switch, X13 plain output and replay, X22 a question answered while the run goes on, X23 no restated settings).

**Artifacts:**
- [quest_ai_runner/consciousness/terminal/textual_session.py](terminal/textual_session.py)

**Solution id:** [run-an-ai-session-in-a-terminal](#run-an-ai-session-in-a-terminal) (Run an AI session in a terminal)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.

### run-an-ai-session-in-a-terminal:opencode_terminal

<!-- esoi-base: name=fd47cb68 description=58959047 advantages=040ba8b0 disadvantages=0bf98e12 artifacts=4ea14c14 solution_id=dbacb1fc uses_solution_ids=61eb08a5 -->

**Name:** Conversation in the Hub's Selected Terminal (Opencode)

**Description:** This package's attended conversation drawn by the terminal the hub selected, the stock opencode client, through the hub's library entry point (`host_in_opencode`): each message is one run of the orchestrator's stream (grounded in the matched or selected quest, kept like the Textual screen's turn), the header says the quest, the persona, the model and the line of saved notes the turn looked at, the slash commands are the session's own handlers (`/quest` lists and selects, `/rep`, `/reps`, `/file`, `/model`, `/save`, `/load`, `/sessions`, `/status` and the rest of the supported set), and the client's model picker lists auto, the hub's tiers and the models it serves. A note typed while it works steers the live worker. The default of `chat` when the client is installed (`--screen auto`); `QAR_SCREEN=chat` or `--screen chat` keeps the Textual screen, which is also the fallback when the client is missing or of another major version.

**Advantages:** Gets the hub's selected terminal (tabs, its keys, its look) with this package's quests, personas and commands, and nothing generic is kept here.

**Disadvantages:** No numbered pickers, panels or keys of the Textual screen (/pause, /resume, /trace, /updates, /continue, the sources panel): those stay on the Textual screen. Needs the client installed (tested version named by the hub).

**Artifacts:**
- [quest_ai_runner/consciousness/terminal/opencode_terminal.py](terminal/opencode_terminal.py)

**Solution id:** [run-an-ai-session-in-a-terminal](#run-an-ai-session-in-a-terminal) (Run an AI session in a terminal)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.

### run-an-ai-session-in-a-terminal:hub_terminal

<!-- esoi-base: name=a9d577b3 description=286525db advantages=acff93f9 disadvantages=f290a015 artifacts=7be54d5a solution_id=dbacb1fc uses_solution_ids=61eb08a5 -->

**Name:** The Hub's Terminal with This Package's Binding

**Description:** The hub's Terminal Experience (its selected arm: a Textual screen, the standard-library one where Textual is missing) with this package's words, the person the AI acts for and the lane's ceilings supplied through the hub's binding points. Runs a goal on a real harness while the person watches, stops, resumes and steers it; a line after a run is a follow-up. Opt in with `quest-ai-runner chat --screen hub`.

**Advantages:** Meets the requirements the conversation screen misses and shares its screen, keys and controls with every other consumer of the hub; nothing generic is kept here.

**Disadvantages:** No counterpart yet for saved conversations, the picker, corpus personas or the model-tier menu, so it is not the default of `chat`.

**Artifacts:**
- [quest_ai_runner/consciousness/terminal/hub_terminal.py](terminal/hub_terminal.py)

**Solution id:** [run-an-ai-session-in-a-terminal](#run-an-ai-session-in-a-terminal) (Run an AI session in a terminal)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.

### quest-requests:quest_folder_bind

<!-- esoi-base: name=8e0f906f description=839a842f advantages=218d61f4 disadvantages=094bdca2 artifacts=a3561213 solution_id=a3990cad uses_solution_ids=61eb08a5 -->

**Name:** Folder Binding for a Quest with No Folder

**Description:** Gives an unmapped quest its own folder in one safe call: lists existing quest homes (read only), then merges one entry into the lane's folder map file under a lock, creates the folder inside the lane's own root, scaffolds the zones and syncs the quest into it. The autopilot brief opens with this as its first step and the poller re-reads the map file each scan.

**Advantages:** Never drops another entry, refuses a folder bound to another quest or outside the root, idempotent, and a new binding needs no restart.

**Disadvantages:** Which existing folder is the same quest is the run's own judgment, not computed; the map is only ever added to here, so moving a quest is a hand edit.

**Artifacts:**
- [quest_ai_runner/intelligence/higher_mind/objectives/quest_folder_bind.py](../intelligence/higher_mind/objectives/quest_folder_bind.py)

**Solution id:** [quest-requests](#quest-requests) (Take in Quest requests)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.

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

### Metric for Take part in a chat people share

<!-- esoi-base: name=406a03bc purpose=a338be8d limitations=cad181d1 cascading_conditionals=f6999611 formula=b3b14172 solution_ids=00e1bb00 command=bd7fed40 -->

**Metric id:** metric-take-part-in-a-shared-chat · **Measures:** [take-part-in-a-shared-chat](#take-part-in-a-shared-chat)

**Formula:** [(measurement-harness, 0.5), (judge-response-quality, 0.5)]

**Name:** Shared chat cases passed

**Purpose:** In every chat with more than one person or AI, the right AI answers or stays quiet, acts only for the person who asked, and tells nobody what is private to another. A written case counts once it has been answered correctly at least once; time is recorded apart.

**Limitations:** Sends messages through the backend, so what a person sees on screen is checked by hand in the browser.

**Cascading conditionals:**
- idea [kind=idea | scale=default | tier=1]
- quiet [sample=only:TC-001,TC-002,TC-003,TC-004 | gate=all-pass | tier=2]
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
- thirty [sample=sample:30 | real=yes | gate=all-pass | tier=4]
- every [sample=full | real=yes | gate=all-pass | tier=5]

**Solution ids:**
- [take-part-in-a-shared-chat](#take-part-in-a-shared-chat) (Take part in a chat people share)

**Command:** esoi run team_chat --impl dev_quest_chat

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Expiration:** text` to fill one): Expiration, Measuring solution ids, Parameters, Ideal ids, Parent metric ids.

### Metric for Keep overlapping chat requests in order

<!-- esoi-base: name=5750af69 purpose=60038ce3 limitations=f37f2d1c cascading_conditionals=b8fc1b31 formula=b3b14172 solution_ids=ee569d1f ideal_ids=ef99014a command=d731998b -->

**Metric id:** metric-overlapping-chat-requests · **Measures:** [keep-overlapping-chat-requests-in-order](#keep-overlapping-chat-requests-in-order)

**Formula:** [(measurement-harness, 0.5), (judge-response-quality, 0.5)]

**Name:** Overlapping chat cases passed

**Purpose:** Every request sent in a Quest chat while others run is handled once, as its sender meant, and every member can see what became of it.

**Limitations:** Reads what is stored and streamed, so how it looks on screen is checked by hand in the browser. Every case overlaps within one chat, so two chats changing the same quest at once are not measured.

**Cascading conditionals:**
- idea [kind=idea | scale=default | tier=1]
- basic [sample=only:OC-001,OC-002,OC-005,OC-006 | gate=all-pass | tier=2]
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
- thirty [sample=sample:30 | real=yes | gate=all-pass | tier=4]

**Solution ids:**
- [keep-overlapping-chat-requests-in-order](#keep-overlapping-chat-requests-in-order) (Keep overlapping chat requests in order)

**Ideal ids:**
- [ideal-every-request-visibly-handled](#ideal-every-request-visibly-handled) (Every request visibly handled)

**Command:** esoi run overlapping_chat --impl dev_quest_chat

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Expiration:** text` to fill one): Expiration, Measuring solution ids, Parameters, Parent metric ids.

### Metric for Carry out dependent Quest work in order

<!-- esoi-base: name=18b3acf1 purpose=a1261e25 limitations=797ec6ef cascading_conditionals=fdcf3313 formula=b3b14172 solution_ids=e4524ac1 ideal_ids=de71cd46 command=77d82a5e -->

**Metric id:** metric-dependent-quest-work · **Measures:** [carry-out-dependent-quest-work-in-order](#carry-out-dependent-quest-work-in-order)

**Formula:** [(measurement-harness, 0.5), (judge-response-quality, 0.5)]

**Name:** Dependent request cases passed

**Purpose:** One message asking Quest AI for work that builds on itself ends with each piece done after what it needs, or held with the reason shown.

**Limitations:** Reads what is stored, so how waiting tasks look on screen is checked by hand. Tasks are ended by the check, so the quality of a queued task's own work is not measured.

**Cascading conditionals:**
- idea [kind=idea | scale=default | tier=1]
- basic [sample=only:DW-001,DW-003,DW-004,DW-008 | gate=all-pass | tier=2]
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
- thirty [sample=sample:30 | real=yes | gate=all-pass | tier=4]

**Solution ids:**
- [carry-out-dependent-quest-work-in-order](#carry-out-dependent-quest-work-in-order) (Carry out dependent Quest work in order)

**Ideal ids:**
- [ideal-one-message-done-in-order](#ideal-one-message-done-in-order) (One message done in order)

**Command:** esoi run dependent_work --impl dev_quest_chat

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Expiration:** text` to fill one): Expiration, Measuring solution ids, Parameters, Parent metric ids.
