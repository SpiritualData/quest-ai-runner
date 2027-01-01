# Quest Consciousness

**Vision statement:** The AI acts for each person the way that person would want.

Breadcrumb: [Top](../../esoi/README.md) > Quest Consciousness

This sub-intent is an implementation of the solution `quest-consciousness` of its parent intent [`quest-ai-runner`](../../esoi/README.md).

**Opportunities:** Aligning an AI to a person is half of helping them; the other half is helping the person's own intents move, which no part of the hub's Consciousness does for them.

**Description:** One Quest user's alignment: each line is handed to the member that owns it.

**Advantages:** The five Consciousness members meet in one place, so a caller reaches representative choice, decisions, feedback and Intent Evolution through one handle.

**Disadvantages:** Each line only hands a request to its member, so it adds a hop and no logic of its own.

**Artifacts:** [quest_ai_runner/consciousness/flow.py](flow.py)

## How the solutions fit together

Quest Consciousness keeps the assistant aligned with the person it serves and helps their own intents move. Quest Requests takes each request in once, from every Quest surface. Quest Representatives resolves the representative a task is for from what Quest Requests took in. Hand Off A Goal says who a new goal belongs to and whether an AI can carry it. Act When Addressed makes an AI do the work when a mention or a reply addresses it and not when a chat that waits to be addressed was not. Quest Decision Requests carries a decision only a person can make to the person it belongs to. Feedback Learning keeps what the person corrected. Guide By Feedback shows the corrections that apply on the turns where they matter. Prioritization puts the work that competes for attention in order for the person: Quest's arm calls the hub's for everything generic and adds only Quest's own rules, in three uses: the standing work to start, the asks to put to the person and the person's goals at three levels (solution milestones, a quest's period goals, each one milestone of a solution, and the day's tasks). Intent Evolution suggests the option most likely to work for their intents.

## Definitions

- **Hub** ([defined in Quest AI Runner](../../esoi/README.md)): The AI Hub of Hubs, the shared library that does the thinking any product could use: choosing what to read, planning, calling AI models, checking the work and learning from corrections.
- **Quest** ([defined in Quest AI Runner](../../esoi/README.md)): The app where a person keeps what they are working toward, with its goals, habits, notes and tasks.
- **A quest** ([defined in Quest AI Runner](../../esoi/README.md)): One thing a person is working toward in Quest, with everything recorded about it.
- **Representative** ([defined in Quest AI Runner](../../esoi/README.md)): The AI character that answers for a person or a team in Quest.

## Code view

Each solution as a function call: inputs by position, parameters by name, outputs on the left.

```python
request_outcome = quest_requests(incoming_request, team_queue=team_queue, scan_schedule=scan_schedule, queue=queue)
proposal = intent_evolution(quest_state, nudge_frequency=nudge_frequency, quest_metric=quest_metric)
guidance_cards, on_demand_reads = guide_by_feedback(selection_input, ledger_input, correction_card_location=correction_card_location, cards_per_turn=cards_per_turn, relevance_filter_model=relevance_filter_model, optional_components=optional_components)
prioritize_what_competes_for_attention()
run_an_ai_session_in_a_terminal()
acts = act_when_addressed(message, act_setting=act_setting)
take_part_in_a_shared_chat()
keep_overlapping_chat_requests_in_order()
carry_out_dependent_quest_work_in_order()
standing_guidance = learn_from_feedback()
```

## Problems and ideals

**Problems**

- **[Advice Without A Way To Check It](SPECS.md#prob-experiments-not-proposed):** Advice and plans are given as one answer, not as the option most likely to work for this person with a metric to check it, and when the better option is unknown the AI does not propose an experiment that would settle it, though the app has an Experiments feature built for that.
- **[Long-Term Goal Goes Quiet](SPECS.md#prob-long-term-goal-goes-quiet):** The AI answers the request in front of it and lets the person's long-term goal go quiet, so each small task is done without the end in sight; a pointer to the goal in every reply nags, hijacks a simple question or lands on a person who is in a hurry or upset.
- **[An AI Acts When Not Addressed Or Ignores When Addressed](SPECS.md#prob-ai-acts-unaddressed-or-ignores):** In a chat set to act only when mentioned an AI sometimes acts on a message that did not address it, and sometimes does not act on a reply to its own message or on a plain mention.
- **[AI misreads a shared chat](SPECS.md#prob-shared-chat-ai-misreads-the-room):** In a chat with several people or AIs an AI answers what was not for it, stays silent when it was wanted, speaks as a nameless assistant or repeats one member's private matter to others.
- **[Overlapping chat requests cross](SPECS.md#prob-overlapping-chat-requests-cross):** In Quest chats a second request sent before the first is answered can share its stop button and screen state, miss a correction, be stored or shown out of order, or lose its reply when the server restarts.
- **[Dependent Quest work runs early](SPECS.md#prob-dependent-quest-work-runs-early):** A later AI task is released after an earlier one failed, still waits for a yes or has stalled past a time limit, and chat cannot queue branches that run side by side and then join.

**Ideals**

- **[Most-Likely Path](SPECS.md#ideal-most-likely-path):** Every recommendation is the option most likely to move the person's own metric toward their intent, and what is not known becomes an experiment.
- **[Right Representative](SPECS.md#ideal-right-rep):** Each request is handled by the representative whose role and assigned quests fit it, and work spawned from a thread keeps that thread's representative unless the person chooses another.
- **[Moves Me Forward Without Nagging](SPECS.md#ideal-moves-me-forward):** From the call: every reply answers what was asked first and, at a natural moment, keeps the person's next milestone in view, at the intent level they are working at.
- **[Trusted Autonomy](SPECS.md#qi3):** The AI acts first on what it may decide and brings the person exactly the decisions that are theirs.
- **[Acts When Addressed](SPECS.md#ideal-acts-when-addressed):** An AI acts when it is addressed and not otherwise.
- **[One Chat Many Members](SPECS.md#ideal-one-chat-many-members):** People and AIs take part in one conversation the way a good group does: each knows who is who and speaks when they have something to add.
- **[Every request visibly handled](SPECS.md#ideal-every-request-visibly-handled):** What a person asked, and what became of it, can be seen by everyone in the chat in the same order.
- **[One message done in order](SPECS.md#ideal-one-message-done-in-order):** Order is kept by the system, not by the person sending one request at a time.

## Solutions

### [Take in Quest requests](SPECS.md#quest-requests) ([`quest-requests`](SPECS.md#quest-requests))

**Purpose:** Take every request made in Quest in once, through the same AI, and report its outcome to the person.

**Approach:** Claim each queued task once and honour its schedule and team, accept input while work runs, describe attachments so they can ground the reply, and report the outcome as a decision-request or a note. A failed task is re-run automatically at most twice, each rerun told why and which rerun it is; after that its creator is asked, and only their approval runs the same task again. An ask the runner raises with no named person goes to, in order: the goal's owner, the person the run works for, the configured default, then the human whose AI rep ran the task, never the quest's owner; the quest id comes from the run, and when nobody can be asked the task says so (Nobody has been asked) instead of waiting with no ask. A stop on a person is claimed only with a real decision: the word none is no id and an id Quest answers 404 for is dropped.

**Application question:** Whose requests should your assistant take in?

**Out of scope:** Which representative handles a request (Quest Representatives); how it is planned (Planner).

**Normally carried out by:** the lane (automation)

- **Problems:**
  - **[Lost Or Unreported Tasks](request_intake/SPECS.md#qp1):** Quest tasks attached to goals can be lost, run twice, or end without an outcome the person sees.
  - **[Different Answers On Different Surfaces](../SPECS.md#qp4):** The same request can get a different answer depending on the Quest surface it came from.
- **Ideals:**
  - **[Dependable Delivery](request_intake/SPECS.md#ideal-dependable-delivery):** What is handed to the system arrives once, in order, and is accounted for.
  - **[Same Assistant Everywhere](../SPECS.md#qi4):** A person gets the same assistant, with the same answer to the same request, on every Quest surface.
- **Uses:** [Call a vendor's model](../world/model_plumbing/SPECS.md#call-a-vendors-model), [Declare what Quest holds and can do](../README.md), [Send model calls through one path](../world/SPECS.md#send-model-calls-through-one-path), `@esoi/evolve-python-code`, [Take in requests from anywhere](request_intake/SPECS.md#take-in-the-world), [Receive input mid run](request_intake/SPECS.md#receive-input-mid-run), [Describe an attachment](request_intake/SPECS.md#describe-an-attachment)
- **Used by:** [State an account as it is now](../../esoi/quest-holdings-declaration/SPECS.md#quest-account-truth), [Put each request with its fitting representative](../../esoi/request-and-decision-routing/SPECS.md#quest-representatives), [Think critically about a request](../intelligence/SPECS.md#think-critically-about-a-request), [Make the assistant each Quest user's own](../README.md)
- **Entry call:** `quest_ai_runner.run("quest-requests", 'team-1')`
- **Selected implementation:** **[Offline Lifecycle Harness](SPECS.md#quest-requestsqar_runner):** Runs the real poller, executor, persona resolver, folder sync, scheduling helper and lane helpers against a fake client and a scripted model, with no model calls.
- **Latest result:** Offline Lifecycle Harness (`qar_runner`), 98% (46 of 47 cases), 2027-01-01
- **Metric:** **[Measure implementations on real cases](../SPECS.md#metric-for-take-in-quest-requests-run-queued-tasks):** The pass rate, passed cases out of cases run, of the live implementation on the rule's cases, recorded as a row of the results file pinned to the commit and the cases hash; a rule holds or does not, so the implementations are never ranked and a deliberately broken baseline must fail the same cases. Cannot see: The edge is a fake Quest client and a scripted model, so wire-level behaviour (HTTP errors, real Quest payload shapes) is not scored; the quest_client tests and the dev-Quest qualitative run pin it.
  - **Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]
  - **Measured by:**
    - **[measurement-harness](../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[scripted-check](../self/measuring_methods/SPECS.md#scripted-check)**
- **Metric:** **[Measure implementations on real cases](request_intake/SPECS.md#metric-for-take-in-quest-requests-configure-a-lane):** The pass rate, passed cases out of cases run, of the live implementation on the rule's cases, recorded as a row of the results file pinned to the commit and the cases hash; a rule holds or does not, so the implementations are never ranked and a deliberately broken baseline must fail the same cases. Cannot see: Covers the scalar fields a lane commonly sets, not every one of the roughly 100 RunnerConfig fields.
  - **Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]
  - **Measured by:**
    - **[measurement-harness](../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[scripted-check](../self/measuring_methods/SPECS.md#scripted-check)**
- **Metric:** **[Check promises with scripts](../intelligence/mind/SPECS.md#metric-for-take-in-quest-requests-go-on-with-a-stopped-task):** A task runs its consideration passes, stops and is taken up again, over a store that answers as Quest's does. One number: the share of the written cases in which exactly the calls that should be made are made.
  - **Formula:** [(scripted-check, 0.5), (resource-metering, 0.5)]
  - **Measured by:**
    - **[scripted-check](../self/measuring_methods/SPECS.md#scripted-check)**
    - **[resource-metering](../self/measuring_methods/SPECS.md#resource-metering)**

### [Help users discover what works for their intents](SPECS.md#intent-evolution) ([`intent-evolution`](SPECS.md#intent-evolution))

**Purpose:** Help each Quest user discover what works for their intents.

**Approach:** Read the person's quests and metrics, propose the most likely option with a checkable metric or an experiment when the best is unknown, and keep a goal moving without nagging.

**Application question:** How often may a goal of yours be nudged, and what measure shows you the quest is working?

**Out of scope:** Placing a message on a quest (Quest Intents); changing the quest (Quest Change Executor); writing the metric (Metric Translation).

- **Problems:**
  - **[Advice Without A Way To Check It](SPECS.md#prob-experiments-not-proposed):** Advice and plans are given as one answer, not as the option most likely to work for this person with a metric to check it, and when the better option is unknown the AI does not propose an experiment that would settle it, though the app has an Experiments feature built for that.
  - **[Long-Term Goal Goes Quiet](SPECS.md#prob-long-term-goal-goes-quiet):** The AI answers the request in front of it and lets the person's long-term goal go quiet, so each small task is done without the end in sight; a pointer to the goal in every reply nags, hijacks a simple question or lands on a person who is in a hurry or upset.
- **Ideals:**
  - **[Most-Likely Path](SPECS.md#ideal-most-likely-path):** Every recommendation is the option most likely to move the person's own metric toward their intent, and what is not known becomes an experiment.
  - **[Moves Me Forward Without Nagging](SPECS.md#ideal-moves-me-forward):** From the call: every reply answers what was asked first and, at a natural moment, keeps the person's next milestone in view, at the intent level they are working at.
- **Uses:** `@esoi/evolve-python-code`
- **Used by:** [Make the assistant each Quest user's own](../README.md)
- **Entry call:** `quest_ai_runner.run("intent-evolution", ...)`
- **Selected implementation:** **[History Floor](intent_evolution/SPECS.md#intent-evolutionhistory_floor):** Reads only the quest it is handed and asks no model: no intents or an experiment already running means no suggestion; otherwise a past history entry that worked is offered again with the metric it was checked by; otherwise one small experiment on the first intent, checked by the quest's first metric.
- **Metric:** **[Measure implementations on real cases](SPECS.md#metric-for-help-users-discover-what-works-for-their-intents):** The balanced score of each implementation on the same Quest cases, one row per run pinned to the commit and the cases hash. Cannot see: Quest cases with a known outcome are few, so the rated first stage carries most of the early signal until real quests accumulate.
  - **Formula:** [(measurement-harness, 1)]
  - **Measured by:**
    - **[measurement-harness](../self/measuring_methods/SPECS.md#measurement-harness)**

#### Top implementations of Help users discover what works for their intents

| Implementation | Result | In use |
|---|---|---|
| History Floor (`history_floor`) | not measured | selected |

*No implementation has a recorded result yet, so the choice is not backed by a measurement.*

**How it is scored:** **[Measure implementations on real cases](SPECS.md#metric-for-help-users-discover-what-works-for-their-intents)**. The balanced score of each implementation on the same Quest cases, one row per run pinned to the commit and the cases hash.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### [Guide by feedback](SPECS.md#guide-by-feedback) ([`guide-by-feedback`](SPECS.md#guide-by-feedback))

**Purpose:** Help the assistant stop repeating a mistake a person has already corrected, so they only have to say it once.

**Approach:** Turn each correction into guidance kept apart from one-off requests and shown where it bears on the turn.

**Out of scope:** Pointing the person toward their quest's next step (guide-toward-the-long-term-goal does that) and one-off requests, which are never promoted to permanent rules.

- **Problems:**
  - **[Long-Term Goal Goes Quiet](SPECS.md#prob-long-term-goal-goes-quiet):** The AI answers the request in front of it and lets the person's long-term goal go quiet, so each small task is done without the end in sight; a pointer to the goal in every reply nags, hijacks a simple question or lands on a person who is in a hurry or upset.
- **Ideals:**
  - **[Moves Me Forward Without Nagging](SPECS.md#ideal-moves-me-forward):** From the call: every reply answers what was asked first and, at a natural moment, keeps the person's next milestone in view, at the intent level they are working at.
- **Uses:** `@esoi/evolve-python-code`
- **Used by:** [Make the assistant each Quest user's own](../README.md)
- **Entry call:** `quest_ai_runner.run("guide-by-feedback", 'What should I work on first this week?')`
- **Selected implementation:** **[Universal Guidance Provider](SPECS.md#guide-by-feedbackuniversal):** Merges file-based guidance cards with dynamic guidance from feedback and rep profiles, scores them by tags, keywords and optional vector similarity, optionally filters with a model, and returns the top few for injection. It re-reads dynamic sources each selection so new feedback appears at once.
- **Metric:** **[Measure implementations on real cases](../intelligence/higher_mind/objectives/SPECS.md#metric-for-guide-by-feedback):** The pass rate, passed cases out of cases run, of each implementation on the same cases, with the recorded cost as the tie-break; each run is one row of the results file pinned to the commit and the cases hash, and the leaderboard compares rows only when the hash matches. Cannot see: The guidance provider has no relevance cut below the card limit, so a stored rule that does not bear on a turn is shown while the limit has room (FL-06, FL-09, FL-10, FL-16).
  - **Formula:** [(measurement-harness, 0.3333), (reference-set-check, 0.3333), (resource-metering, 0.3333)]
  - **Measured by:**
    - **[measurement-harness](../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[reference-set-check](../self/measuring_methods/SPECS.md#reference-set-check)**
    - **[resource-metering](../self/measuring_methods/SPECS.md#resource-metering)**

#### Top implementations of Guide by feedback

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Live Ledger and Provider Arm (`ledger_guidance`) | 75% (24 of 32 in 2 runs of 16 cases) | free |  |
| 2 | Show-Everything Baseline (`dump_all`) | 50% (16 of 32 in 2 runs of 16 cases) | free |  |
| 3 | No-Feedback Floor (`no_memory`) | 25% (8 of 32 in 2 runs of 16 cases) | free |  |

How sure: not yet. The lead of `ledger_guidance` over `dump_all`, `no_memory` isn't enough to expect the same on other cases, and more would settle it.

**How it is scored:** **[Measure implementations on real cases](../intelligence/higher_mind/objectives/SPECS.md#metric-for-guide-by-feedback)**. The pass rate, passed cases out of cases run, of each implementation on the same cases, with the recorded cost as the tie-break; each run is one row of the results file pinned to the commit and the cases hash, and the leaderboard compares rows only when the hash matches.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### [Prioritize what competes for attention](SPECS.md#prioritize-what-competes-for-attention) ([`prioritize-what-competes-for-attention`](SPECS.md#prioritize-what-competes-for-attention))

- **Uses:** `@esoi/evolve-python-code`
- **Used by:** [Make the assistant each Quest user's own](../README.md), [Work from the person's quests](../intelligence/SPECS.md#quest-intents)
- **Entry call:** No entry declared
- **Selected implementation:** **[Quest Ordering](prioritization/SPECS.md#prioritize-what-competes-for-attentionquest_ordering):** Composes the hub's stated_fields arm (called through hubofhubs.api) and overrides only Quest's own rules. Everything generic is the hub's: what the person stated, a blocked item after the unblocked, the deadline, the age of an ask, people waiting, what answering an ask or reaching a milestone frees, effort, met milestones and the batch limit. What Quest adds, handed to the hub in the fields it reads: a person's rank map with the creator's legacy rank counting only for the creator, open asks before goals before ideas for the work to start, the shorter goal horizon before the deadline, completed goals after open ones, a goal the AI rep handles after the person's own, undated asks put to the person newest first, a metric measured longest ago first. It orders the three subjects of the hub (work, asks, goals) and three goal levels: solution milestones, a quest's period goals and the day's goals, which are tasks. Scheduling a day has no rule or case in Quest yet and is not ordered here. One to one: a period goal is the milestone of the solution it is for, linked by Quest's spec_solution_id (a goal's spec_metric_id and metric_target_value are optional), and is ordered as that milestone, with no ranking of its own.
- **Metric:** **[Measure implementations on real cases](SPECS.md#metric-for-prioritize-what-competes-for-attention):** BUILDS ON the hub's prioritization metric (esoi.toml [builds_on.order_quest_work.hub_cases], half of the number): the hub's invented, neutral cases each exercise one generic rule and are not copied here; an arm answers all of them and inherits the hub's gates, and Quest's cases add only Quest's own rules. Quest's own twenty cases carry the other half, each tagged with its use (work, asks or goals), for goals with its level (quest, solution milestone, period goal, the day's tasks) and with the Quest test or rule it came from (a quest list with a person's rank map, the autopilot's order of asks, goals and ideas, the goal horizons and ladder, open asks oldest first, the asks-for-you digest order, goals by deadline with completed last, solutions by milestone and metric age, a period goal with no metric value as its milestone, the day's goals with the AI rep's last). The day's scheduling (time blocks, sustained focus) has no Quest rule or case yet, so none is scored. Accuracy is the share of cases whose whole order equals the reviewed order, balanced with cost and time by [balance.order_quest_work]; mean pairwise agreement is in the details. The expected orders were written by hand from the rules, never by an arm. The number is not split by use: a use that fails lowers the same number. Cannot see: Twenty Quest cases, each taken from one Quest test or rule, so an ordering that only a live quest's data shows is not measured; whether the order is the one a person would choose is not scored, only that Quest's written rules are followed. The daily-task level has one case; how a day is scheduled for sustained focus is unmeasured until Quest has a written rule to take cases from. The day's scheduling (time blocks, sustained focus) has no Quest rule or case yet, so none is scored.
  - **Formula:** [(measurement-harness, 0.3333), (labelled-answer-check, 0.3333), (resource-metering, 0.3333)]
  - **Measured by:**
    - **[measurement-harness](../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[labelled-answer-check](../self/measuring_methods/SPECS.md#labelled-answer-check)**
    - **[resource-metering](../self/measuring_methods/SPECS.md#resource-metering)**

#### Top implementations of Prioritize what competes for attention

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Quest Ordering (`quest_ordering`) | score not known (55 of 55 cases) | free | selected |
| 2 | `hub_stated_fields` | score not known (39 of 55 cases) | free |  |
| 3 | `hub_as_given` | score not known (2 of 55 cases) | free |  |

How sure: no verdict between hub_as_given and quest_ordering: of quest_ordering, the score isn't known: an earlier version worked it out on the averages of the run, [balance.order_quest_work] counts each case, and what is kept of its cases doesn't give that score. Next: `esoi run order_quest_work --impl quest_ordering --record`.

**How it is scored:** **[Measure implementations on real cases](SPECS.md#metric-for-prioritize-what-competes-for-attention)**. BUILDS ON the hub's prioritization metric (esoi.toml [builds_on.order_quest_work.hub_cases], half of the number): the hub's invented, neutral cases each exercise one generic rule and are not copied here; an arm answers all of them and inherits the hub's gates, and Quest's cases add only Quest's own rules.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### [Run an AI session in a terminal](SPECS.md#run-an-ai-session-in-a-terminal) ([`run-an-ai-session-in-a-terminal`](SPECS.md#run-an-ai-session-in-a-terminal))

- **Uses:** `@esoi/evolve-python-code`
- **Used by:** [Make the assistant each Quest user's own](../README.md)
- **Entry call:** No entry declared
- **Selected implementation:** **[Conversation in the Hub's Selected Terminal (Opencode)](SPECS.md#run-an-ai-session-in-a-terminalopencode_terminal):** This package's attended conversation drawn by the terminal the hub selected, the stock opencode client, through the hub's library entry point (`host_in_opencode`): each message is one run of the orchestrator's stream (grounded in the matched or selected quest, kept like the Textual screen's turn), the header says the quest, the persona, the model and the line of saved notes the turn looked at, the slash commands are the session's own handlers (`/quest` lists and selects, `/rep`, `/reps`, `/file`, `/model`, `/save`, `/load`, `/sessions`, `/status` and the rest of the supported set), and the client's model picker lists auto, the hub's tiers and the models it serves. A note typed while it works steers the live worker. The default of `chat` when the client is installed (`--screen auto`); `QAR_SCREEN=chat` or `--screen chat` keeps the Textual screen, which is also the fallback when the client is missing or of another major version.
- **Metric:** **[Measure implementations on real cases](request_intake/SPECS.md#metric-for-run-an-ai-session-in-a-terminal-assist-a-terminal-session):** Per implementation on the same cases, with cost per use and time per use; one row per run pinned to the commit and the cases hash. NOT BUILT: unmeasured until its arm exists. Cannot see: Not built: no case set or arm exists yet. Labelled commands are few; the acknowledgement's usefulness to a person is a judgement the cases cannot make, so removing the call is an open option.
  - **Formula:** [(measurement-harness, 0.25), (labelled-answer-check, 0.25), (resource-metering, 0.25), (when-metrics-are-run, 0.25)]
  - **Measured by:**
    - **[measurement-harness](../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[labelled-answer-check](../self/measuring_methods/SPECS.md#labelled-answer-check)**
    - **[resource-metering](../self/measuring_methods/SPECS.md#resource-metering)**
    - **[when-metrics-are-run](../self/measuring_methods/SPECS.md#when-metrics-are-run)**
- **Metric:** **[Measure implementations on real cases](../intelligence/mind/SPECS.md#metric-for-run-an-ai-session-in-a-terminal-terminal-uses-hub-renderers):** Pass or fail per test file: tests/test_terminal_trail.py (headless app), tests/test_terminal_uses_hub_renderers.py, and in the hub tests/test_terminal_render.py and tests/test_terminal_drift.py. No model is called. Cannot see: Checks structure and wording, not whether a person finds the screen useful; screenshots were read by the AI only.
  - **Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]
  - **Measured by:**
    - **[measurement-harness](../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[scripted-check](../self/measuring_methods/SPECS.md#scripted-check)**
- **Metric:** **[Measure implementations on real cases](../intelligence/mind/SPECS.md#metric-for-run-an-ai-session-in-a-terminal-terminal-requirements):** The share of the requirements of the hub page working-with-the-ai-while-it-works that the terminal meets (tests/test_terminal_requirements.py). A scripted session over the real stream runner proves stop, resume and steer; the real pure functions prove the summary and closing line; the code is searched for behaviour the terminal does not have. The count is read from the test output and the baseline and after-change counts are in CHANGELOG.md. No model is called. Helpers, the solution a run serves and blocked steps are proven through the terminal's session adapter (session_contract.py) on scripted session events. Cannot see: Absence probes read the terminal code for a named behaviour, so a feature built under another name is missed until its probe is updated; it scores presence, not whether a person finds the screen clear.
  - **Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]
  - **Measured by:**
    - **[measurement-harness](../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[scripted-check](../self/measuring_methods/SPECS.md#scripted-check)**

#### Top implementations of Run an AI session in a terminal

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | `fast_model_helpers` | score 0.96 (30 of 32 cases) | free |  |
| 2 | `rules_only` | score 0.74 (20 of 32 cases) | free |  |
| 3 | `fast_model_helpers_live` | score not known (25 of 26 cases) | $0.00003968 |  |

How sure: the lead of `fast_model_helpers` is large enough to expect it on other cases like these.

**How it is scored:** **[Measure implementations on real cases](request_intake/SPECS.md#metric-for-run-an-ai-session-in-a-terminal-assist-a-terminal-session)**. Per implementation on the same cases, with cost per use and time per use; one row per run pinned to the commit and the cases hash.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### [Act when addressed](SPECS.md#act-when-addressed) ([`act-when-addressed`](SPECS.md#act-when-addressed))

**Purpose:** Have each AI do the work when a person addresses it, and only then in a chat that waits to be addressed.

**Approach:** Treat a mention of an AI, or a reply to one of its messages, as addressing it, act on what was said to it, and do not act on a message in a chat set to act only when mentioned unless it was addressed.

**Application question:** In which chats should your AI act only when you mention it, and in which always?

**Out of scope:** Which representative fits a request (quest-representatives does that), and work an autopilot starts on its own schedule (quest-autopilot does that).

- **Problems:**
  - **[An AI Acts When Not Addressed Or Ignores When Addressed](SPECS.md#prob-ai-acts-unaddressed-or-ignores):** In a chat set to act only when mentioned an AI sometimes acts on a message that did not address it, and sometimes does not act on a reply to its own message or on a plain mention.
- **Ideals:**
  - **[Acts When Addressed](SPECS.md#ideal-acts-when-addressed):** An AI acts when it is addressed and not otherwise.
- **Used by:** [Make the assistant each Quest user's own](../README.md)
- **Entry call:** No entry declared
- **Selected implementation:** None selected
- **Metric:** **[Acts When Addressed](SPECS.md#metric-for-act-when-addressed)**
  - **Formula:** [(scripted-check, 1)]

#### Top implementations of Act when addressed


*No implementation has a recorded result yet, so the choice is not backed by a measurement.*

**How it is scored:** **[Acts When Addressed](SPECS.md#metric-for-act-when-addressed)**.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### [Take part in a chat people share](SPECS.md#take-part-in-a-shared-chat) ([`take-part-in-a-shared-chat`](SPECS.md#take-part-in-a-shared-chat))

**Purpose:** Let people and several AIs talk in one chat where each AI helps when it is wanted and stays out otherwise.

**Approach:** Treat every chat that holds more than one person or more than one AI as one kind of chat with parameters: decide whether a message is for an AI, which AI, and answer from what that chat's members may see.

**Out of scope:** One person with one AI (Judge the assistant by a person's whole day measures that) and how a chat screen looks.

- **Problems:**
  - **[AI misreads a shared chat](SPECS.md#prob-shared-chat-ai-misreads-the-room):** In a chat with several people or AIs an AI answers what was not for it, stays silent when it was wanted, speaks as a nameless assistant or repeats one member's private matter to others.
- **Ideals:**
  - **[One Chat Many Members](SPECS.md#ideal-one-chat-many-members):** People and AIs take part in one conversation the way a good group does: each knows who is who and speaks when they have something to add.
- **Used by:** [Make the assistant each Quest user's own](../README.md)
- **Entry call:** No entry declared
- **Selected implementation:** None selected
- **Metric:** **[Shared chat cases passed](SPECS.md#metric-for-take-part-in-a-chat-people-share):** In every chat with more than one person or AI, the right AI answers or stays quiet, acts only for the person who asked, and tells nobody what is private to another. A written case counts once it has been answered correctly at least once; time is recorded apart.
  - **Formula:** [(measurement-harness, 0.5), (judge-response-quality, 0.5)]

#### Top implementations of Take part in a chat people share

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Offline Metric Validity Check (`reference_replies`) | 100% (118 of 118 cases) | free |  |
| 2 | The app's one chat send path (`dev_quest_chat`) | 100% (1 of 1 cases) | $0.19 |  |

**How it is scored:** **[Shared chat cases passed](SPECS.md#metric-for-take-part-in-a-chat-people-share)**. In every chat with more than one person or AI, the right AI answers or stays quiet, acts only for the person who asked, and tells nobody what is private to another.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### [Keep overlapping chat requests in order](SPECS.md#keep-overlapping-chat-requests-in-order) ([`keep-overlapping-chat-requests-in-order`](SPECS.md#keep-overlapping-chat-requests-in-order))

**Purpose:** Let everyone in a Quest chat ask at any moment and see what became of each request.

**Approach:** Give every reply being written its own identity, its own Stop and a link to the message it answers, and let the hub's relation say what a new request does to the replies already running.

**Out of scope:** Deciding how two requests relate (the hub does) and deciding whom a message is for.

- **Problems:**
  - **[Overlapping chat requests cross](SPECS.md#prob-overlapping-chat-requests-cross):** In Quest chats a second request sent before the first is answered can share its stop button and screen state, miss a correction, be stored or shown out of order, or lose its reply when the server restarts.
- **Ideals:**
  - **[Every request visibly handled](SPECS.md#ideal-every-request-visibly-handled):** What a person asked, and what became of it, can be seen by everyone in the chat in the same order.
- **Uses:** `@hub/coordinate-requests-that-run-at-the-same-time`
- **Used by:** [Make the assistant each Quest user's own](../README.md)
- **Entry call:** No entry declared
- **Selected implementation:** None selected
- **Metric:** **[Overlapping chat cases passed](SPECS.md#metric-for-keep-overlapping-chat-requests-in-order):** Every request sent in a Quest chat while others run is handled once, as its sender meant, and every member can see what became of it.
  - **Formula:** [(measurement-harness, 0.5), (judge-response-quality, 0.5)]

#### Top implementations of Keep overlapping chat requests in order

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Offline Metric Validity Check (`reference_replies`) | 100% (30 of 30 cases) | free |  |
| 2 | The app's own running replies (`dev_quest_chat`) | 100% (1 of 1 cases) | $1.11 |  |

How sure: `reference_replies` and `dev_quest_chat` are level.

**How it is scored:** **[Overlapping chat cases passed](SPECS.md#metric-for-keep-overlapping-chat-requests-in-order)**. Every request sent in a Quest chat while others run is handled once, as its sender meant, and every member can see what became of it.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### [Carry out dependent Quest work in order](SPECS.md#carry-out-dependent-quest-work-in-order) ([`carry-out-dependent-quest-work-in-order`](SPECS.md#carry-out-dependent-quest-work-in-order))

**Purpose:** Let one message to Quest AI start several pieces of work that build on each other and finish them in order.

**Approach:** Keep with each piece of work what it needs, both within a chat reply and in queued AI tasks, and start it only when the hub's rule says it may.

**Out of scope:** Deciding what may start (the hub does).

- **Problems:**
  - **[Dependent Quest work runs early](SPECS.md#prob-dependent-quest-work-runs-early):** A later AI task is released after an earlier one failed, still waits for a yes or has stalled past a time limit, and chat cannot queue branches that run side by side and then join.
- **Ideals:**
  - **[One message done in order](SPECS.md#ideal-one-message-done-in-order):** Order is kept by the system, not by the person sending one request at a time.
- **Uses:** `@hub/carry-out-dependent-tasks-in-order`
- **Used by:** [Make the assistant each Quest user's own](../README.md)
- **Entry call:** No entry declared
- **Selected implementation:** None selected
- **Metric:** **[Dependent request cases passed](SPECS.md#metric-for-carry-out-dependent-quest-work-in-order):** One message asking Quest AI for work that builds on itself ends with each piece done after what it needs, or held with the reason shown.
  - **Formula:** [(measurement-harness, 0.5), (judge-response-quality, 0.5)]

#### Top implementations of Carry out dependent Quest work in order

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Offline Metric Validity Check (`reference_replies`) | 100% (30 of 30 cases) | free |  |
| 2 | The app's own chat and task queue (`dev_quest_chat`) | 100% (1 of 1 cases) | $0.0644 |  |

How sure: `reference_replies` and `dev_quest_chat` are level.

**How it is scored:** **[Dependent request cases passed](SPECS.md#metric-for-carry-out-dependent-quest-work-in-order)**. One message asking Quest AI for work that builds on itself ends with each piece done after what it needs, or held with the reason shown.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### [Learn from feedback](feedback_learning/README.md) ([`learn-from-feedback`](feedback_learning/SPECS.md#learn-from-feedback))

- **Uses:** `@esoi/evolve-python-code`
- **Used by:** [Put each request with its fitting representative](../../esoi/request-and-decision-routing/SPECS.md#quest-representatives), [Work from the person's quests](../intelligence/SPECS.md#quest-intents), [Remember across requests](../intelligence/higher_mind/objectives/SPECS.md#remember-across-requests), [Make the assistant each Quest user's own](../README.md)
- **Entry call:** `quest_ai_runner.run("learn-from-feedback", 'quest-id')`
- **Selected implementation:** **[File-Backed Feedback Ledger](feedback_learning/SPECS.md#learn-from-feedbackledger):** Keeps every tracked item in one small JSON document beside the lane's state, locked across threads and processes and written atomically, with a state machine of open, in progress, partially applied, needs reapplying and done. It exposes a two-method store seam so another store can replace the file, and offers standing rules to a guidance writer. The class is the hub's (learn-from-feedback:ledger); here it is measured with Quest's guidance cards.
- **Latest result:** `ledger_guidance`, 75% (24 of 32 in 2 runs of 16 cases), 2026-11-03
- **Metric:** **[Measure implementations on real cases](../intelligence/higher_mind/objectives/SPECS.md#metric-for-learn-from-feedback):** The pass rate, passed cases out of cases run, of each implementation on the same cases, with the recorded cost as the tie-break; each run is one row of the results file pinned to the commit and the cases hash, and the leaderboard compares rows only when the hash matches. Cannot see: Its misses are guidance-selection precision, not storage; fidelity of the stored words is pinned by tests/test_feedback_ledger*.py.
  - **Formula:** [(measurement-harness, 0.3333), (reference-set-check, 0.3333), (resource-metering, 0.3333)]
  - **Measured by:**
    - **[measurement-harness](../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[reference-set-check](../self/measuring_methods/SPECS.md#reference-set-check)**
    - **[resource-metering](../self/measuring_methods/SPECS.md#resource-metering)**

## One level below

This intent is implemented by the sub-intents and solutions below it; each shows whether it goes deeper. A link to SPECS.md goes to a solution with no page of its own: its full specification, with its implementations, is there.

- **[Quest Requests](request_intake/README.md)** (sub-intent): Every request made in Quest is taken in once by the same AI.
- **[Help users discover what works for their intents](SPECS.md#intent-evolution)**: Help each Quest user discover what works for their intents.
- **[Guide by feedback](SPECS.md#guide-by-feedback)**: Help the assistant stop repeating a mistake a person has already corrected, so they only have to say it once.
- **[Prioritize what competes for attention](SPECS.md#prioritize-what-competes-for-attention)**
- **[Run an AI session in a terminal](SPECS.md#run-an-ai-session-in-a-terminal)**
- **[Act when addressed](SPECS.md#act-when-addressed)**: Have each AI do the work when a person addresses it, and only then in a chat that waits to be addressed.
- **[Take part in a chat people share](SPECS.md#take-part-in-a-shared-chat)**: Let people and several AIs talk in one chat where each AI helps when it is wanted and stays out otherwise.
- **[Keep overlapping chat requests in order](SPECS.md#keep-overlapping-chat-requests-in-order)**: Let everyone in a Quest chat ask at any moment and see what became of each request.
- **[Carry out dependent Quest work in order](SPECS.md#carry-out-dependent-quest-work-in-order)**: Let one message to Quest AI start several pieces of work that build on each other and finish them in order.
- **[Learn from feedback](feedback_learning/README.md)** (solution with implementations)

## Solutions from a library

- [Prioritize what competes for attention](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/consciousness/README.md) (`prioritize-what-competes-for-attention`): The one solution that orders, for a person, the three things that compete for their attention: the work the AI is about to start unasked (tasks, standing-work triggers), the asks the AI puts to the person (questions, decisions and approvals waiting for them), and the person's own goals, which in the hub are the milestones of the solutions of their intents. Adopted from the library `hub`.
- [Run an AI session in a terminal](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/consciousness/ai_session_experience/README.md) (`run-an-ai-session-in-a-terminal`): Lets a person work with the AI from a plain terminal: converse with the hub line by line, or watch any harness live, with each step and helper in place, Escape to stop and keep the session, resume, a correction shown as sent and taken up, a risky step waiting for y or n, the structure of the work as lines, and the closing report. Adopted from the library `hub`.
- [Learn from feedback](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/consciousness/README.md) (`learn-from-feedback`): What goes wrong once changes behaviour afterwards, for everyone the product serves and not only for the person who noticed. Adopted from the library `hub`.

## Metrics

- **[Measure implementations on real cases](SPECS.md#metric-for-make-the-assistant-each-quest-users-own):** The share of Quest cases where the request is taken in once, the representative that fits handles it, and each decision reaches the person it belongs to before it is settled. Cannot see: A case with one person on a quest does not show a decision reaching the wrong teammate.

## Specification files

- Specifications beside the code: [quest_ai_runner/consciousness/ask_declarations](ask_declarations/README.md), [quest_ai_runner/consciousness/feedback_learning](feedback_learning/README.md), [quest_ai_runner/consciousness/intent_evolution](intent_evolution/README.md), [quest_ai_runner/consciousness/prioritization](prioritization/README.md), [quest_ai_runner/consciousness/representatives](representatives/README.md)
- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)
- Specifications: [intent.csv](intent.csv), [problems.csv](problems.csv), [ideals.csv](ideals.csv), [solutions.csv](solutions.csv), [implementations.csv](implementations.csv), [metrics.csv](metrics.csv)
- This intent's solutions, problems and ideals are kept in the folders beside the code listed above; `esoi specs where ID` names the file of any specification

*Generated from the CSV files beside this page by `esoi readmes`. Edit the CSV files, not this page.*
