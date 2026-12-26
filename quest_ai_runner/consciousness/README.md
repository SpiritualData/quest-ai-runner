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
standing_guidance = learn_from_feedback()
```

## Problems and ideals

**Problems**

- **[Advice Without A Way To Check It](SPECS.md#prob-experiments-not-proposed):** Advice and plans are given as one answer, not as the option most likely to work for this person with a metric to check it, and when the better option is unknown the AI does not propose an experiment that would settle it, though the app has an Experiments feature built for that.
- **[Long-Term Goal Goes Quiet](SPECS.md#prob-long-term-goal-goes-quiet):** The AI answers the request in front of it and lets the person's long-term goal go quiet, so each small task is done without the end in sight; a pointer to the goal in every reply nags, hijacks a simple question or lands on a person who is in a hurry or upset.
- **[An AI Acts When Not Addressed Or Ignores When Addressed](SPECS.md#prob-ai-acts-unaddressed-or-ignores):** In a chat set to act only when mentioned an AI sometimes acts on a message that did not address it, and sometimes does not act on a reply to its own message or on a plain mention.

**Ideals**

- **[Most-Likely Path](SPECS.md#ideal-most-likely-path):** Every recommendation is the option most likely to move the person's own metric toward their intent, and what is not known becomes an experiment.
- **[Right Representative](SPECS.md#ideal-right-rep):** Each request is handled by the representative whose role and assigned quests fit it, and work spawned from a thread keeps that thread's representative unless the person chooses another.
- **[Moves Me Forward Without Nagging](SPECS.md#ideal-moves-me-forward):** From the call: every reply answers what was asked first and, at a natural moment, keeps the person's next milestone in view, at the intent level they are working at.
- **[Trusted Autonomy](SPECS.md#qi3):** The AI acts first on what it may decide and brings the person exactly the decisions that are theirs.
- **[Acts When Addressed](SPECS.md#ideal-acts-when-addressed):** An AI acts when it is addressed and not otherwise.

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
- **Latest result:** Offline Lifecycle Harness (`qar_runner`), 98% (46 of 47 cases), 2026-12-21
- **Metric:** **[Measure implementations on real cases](../SPECS.md#metric-for-take-in-quest-requests-run-queued-tasks):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]
  - **Measured by:**
    - **[measurement-harness](../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[scripted-check](../self/measuring_methods/SPECS.md#scripted-check)**
- **Metric:** **[Measure implementations on real cases](request_intake/SPECS.md#metric-for-take-in-quest-requests-configure-a-lane):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]
  - **Measured by:**
    - **[measurement-harness](../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[scripted-check](../self/measuring_methods/SPECS.md#scripted-check)**
- **Metric:** **[Check promises with scripts](../intelligence/mind/SPECS.md#metric-for-take-in-quest-requests-go-on-with-a-stopped-task):** Give builders and reviewers trustworthy evidence on whether each written promise (a contract, or the proof a task requires) holds in the situations where people rely on it.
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
- **Metric:** **[Measure implementations on real cases](SPECS.md#metric-for-help-users-discover-what-works-for-their-intents):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 1)]
  - **Measured by:**
    - **[measurement-harness](../self/measuring_methods/SPECS.md#measurement-harness)**

#### Top implementations of Help users discover what works for their intents

| Implementation | Result | In use |
|---|---|---|
| History Floor (`history_floor`) | not measured | selected |

*No implementation has a recorded result yet, so the choice is not backed by a measurement.*

**How it is scored:** **[Measure implementations on real cases](SPECS.md#metric-for-help-users-discover-what-works-for-their-intents)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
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
- **Metric:** **[Measure implementations on real cases](../intelligence/higher_mind/objectives/SPECS.md#metric-for-guide-by-feedback):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.3333), (reference-set-check, 0.3333), (resource-metering, 0.3333)]
  - **Measured by:**
    - **[measurement-harness](../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[reference-set-check](../self/measuring_methods/SPECS.md#reference-set-check)**
    - **[resource-metering](../self/measuring_methods/SPECS.md#resource-metering)**

#### Top implementations of Guide by feedback

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Live Ledger and Provider Arm (`ledger_guidance`) | 75% (12 of 16 cases) | free |  |
| 2 | Show-Everything Baseline (`dump_all`) | 50% (8 of 16 cases) | free |  |
| 3 | No-Feedback Floor (`no_memory`) | 25% (4 of 16 cases) | free |  |

How sure: not yet. The lead of `ledger_guidance` over `dump_all`, `no_memory` could be chance, and more cases would settle it.

The one in use is chosen at the deciding stage of the cascade (see the leaderboard), which can differ from the latest run ranked here.

**How it is scored:** **[Measure implementations on real cases](../intelligence/higher_mind/objectives/SPECS.md#metric-for-guide-by-feedback)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### [Prioritize what competes for attention](SPECS.md#prioritize-what-competes-for-attention) ([`prioritize-what-competes-for-attention`](SPECS.md#prioritize-what-competes-for-attention))

- **Uses:** `@esoi/evolve-python-code`
- **Used by:** [Make the assistant each Quest user's own](../README.md), [Work from the person's quests](../intelligence/SPECS.md#quest-intents)
- **Entry call:** No entry declared
- **Selected implementation:** **[Quest Ordering](prioritization/SPECS.md#prioritize-what-competes-for-attentionquest_ordering):** Composes the hub's stated_fields arm (called through hubofhubs.api) and overrides only Quest's own rules. Everything generic is the hub's: what the person stated, a blocked item after the unblocked, the deadline, the age of an ask, people waiting, what answering an ask or reaching a milestone frees, effort, met milestones and the batch limit. What Quest adds, handed to the hub in the fields it reads: a person's rank map with the creator's legacy rank counting only for the creator, open asks before goals before ideas for the work to start, the shorter goal horizon before the deadline, completed goals after open ones, a goal the AI rep handles after the person's own, undated asks put to the person newest first, a metric measured longest ago first. It orders the three subjects of the hub (work, asks, goals) and three goal levels: solution milestones, a quest's period goals and the day's goals, which are tasks. Scheduling a day has no rule or case in Quest yet and is not ordered here. One to one: a period goal is the milestone of the solution it is for, linked by Quest's spec_solution_id (a goal's spec_metric_id and metric_target_value are optional), and is ordered as that milestone, with no ranking of its own.
- **Metric:** **[Measure implementations on real cases](SPECS.md#metric-for-prioritize-what-competes-for-attention):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.3333), (labelled-answer-check, 0.3333), (resource-metering, 0.3333)]
  - **Measured by:**
    - **[measurement-harness](../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[labelled-answer-check](../self/measuring_methods/SPECS.md#labelled-answer-check)**
    - **[resource-metering](../self/measuring_methods/SPECS.md#resource-metering)**

#### Top implementations of Prioritize what competes for attention

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Quest Ordering (`quest_ordering`) | score 1.00 (55 of 55 cases) | free | selected |
| 2 | `hub_stated_fields` | score 0.80 (39 of 55 cases) | free |  |
| 3 | `hub_as_given` | score 0.33 (2 of 55 cases) | free |  |

How sure: not yet. The lead of `quest_ordering` over `hub_as_given`, `hub_stated_fields` could be chance, and more cases would settle it.

**How it is scored:** **[Measure implementations on real cases](SPECS.md#metric-for-prioritize-what-competes-for-attention)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### [Run an AI session in a terminal](SPECS.md#run-an-ai-session-in-a-terminal) ([`run-an-ai-session-in-a-terminal`](SPECS.md#run-an-ai-session-in-a-terminal))

- **Uses:** `@esoi/evolve-python-code`
- **Used by:** [Make the assistant each Quest user's own](../README.md)
- **Entry call:** No entry declared
- **Selected implementation:** **[Conversation in the Hub's Selected Terminal (Opencode)](SPECS.md#run-an-ai-session-in-a-terminalopencode_terminal):** This package's attended conversation drawn by the terminal the hub selected, the stock opencode client, through the hub's library entry point (`host_in_opencode`): each message is one run of the orchestrator's stream (grounded in the matched or selected quest, kept like the Textual screen's turn), the header says the quest, the persona, the model and the line of saved notes the turn looked at, the slash commands are the session's own handlers (`/quest` lists and selects, `/rep`, `/reps`, `/file`, `/model`, `/save`, `/load`, `/sessions`, `/status` and the rest of the supported set), and the client's model picker lists auto, the hub's tiers and the models it serves. A note typed while it works steers the live worker. The default of `chat` when the client is installed (`--screen auto`); `QAR_SCREEN=chat` or `--screen chat` keeps the Textual screen, which is also the fallback when the client is missing or of another major version.
- **Metric:** **[Measure implementations on real cases](request_intake/SPECS.md#metric-for-run-an-ai-session-in-a-terminal-assist-a-terminal-session):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.25), (labelled-answer-check, 0.25), (resource-metering, 0.25), (when-metrics-are-run, 0.25)]
  - **Measured by:**
    - **[measurement-harness](../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[labelled-answer-check](../self/measuring_methods/SPECS.md#labelled-answer-check)**
    - **[resource-metering](../self/measuring_methods/SPECS.md#resource-metering)**
    - **[when-metrics-are-run](../self/measuring_methods/SPECS.md#when-metrics-are-run)**
- **Metric:** **[Measure implementations on real cases](../intelligence/mind/SPECS.md#metric-for-run-an-ai-session-in-a-terminal-terminal-uses-hub-renderers):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]
  - **Measured by:**
    - **[measurement-harness](../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[scripted-check](../self/measuring_methods/SPECS.md#scripted-check)**
- **Metric:** **[Measure implementations on real cases](../intelligence/mind/SPECS.md#metric-for-run-an-ai-session-in-a-terminal-terminal-requirements):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]
  - **Measured by:**
    - **[measurement-harness](../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[scripted-check](../self/measuring_methods/SPECS.md#scripted-check)**

#### Top implementations of Run an AI session in a terminal

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | `fast_model_helpers` | score 0.96 (30 of 32 cases) | free |  |
| 2 | `fast_model_helpers_live` | score 0.91 (25 of 26 cases) | $0.0000 |  |
| 3 | `rules_only` | score 0.74 (20 of 32 cases) | free |  |

How sure: chance alone would rarely give `fast_model_helpers` a lead this large.

The one in use is chosen at the deciding stage of the cascade (see the leaderboard), which can differ from the latest run ranked here.

**How it is scored:** **[Measure implementations on real cases](request_intake/SPECS.md#metric-for-run-an-ai-session-in-a-terminal-assist-a-terminal-session)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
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

### [Learn from feedback](feedback_learning/README.md) ([`learn-from-feedback`](feedback_learning/SPECS.md#learn-from-feedback))

- **Uses:** `@esoi/evolve-python-code`
- **Used by:** [Put each request with its fitting representative](../../esoi/request-and-decision-routing/SPECS.md#quest-representatives), [Work from the person's quests](../intelligence/SPECS.md#quest-intents), [Remember across requests](../intelligence/higher_mind/objectives/SPECS.md#remember-across-requests), [Make the assistant each Quest user's own](../README.md)
- **Entry call:** `quest_ai_runner.run("learn-from-feedback", 'quest-id')`
- **Selected implementation:** **[File-Backed Feedback Ledger](feedback_learning/SPECS.md#learn-from-feedbackledger):** Keeps every tracked item in one small JSON document beside the lane's state, locked across threads and processes and written atomically, with a state machine of open, in progress, partially applied, needs reapplying and done. It exposes a two-method store seam so another store can replace the file, and offers standing rules to a guidance writer. The class is the hub's (learn-from-feedback:ledger); here it is measured with Quest's guidance cards.
- **Latest result:** `ledger_guidance`, 75% (12 of 16 cases), 2026-11-03
- **Metric:** **[Measure implementations on real cases](../intelligence/higher_mind/objectives/SPECS.md#metric-for-learn-from-feedback):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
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
- **[Learn from feedback](feedback_learning/README.md)** (solution with implementations)

## Solutions from a library

- [Prioritize what competes for attention](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/consciousness/README.md) (`prioritize-what-competes-for-attention`): The one solution that orders, for a person, the three things that compete for their attention: the work the AI is about to start unasked (tasks, standing-work triggers), the asks the AI puts to the person (questions, decisions and approvals waiting for them), and the person's own goals, which in the hub are the milestones of the solutions of their intents. Adopted from the library `hub`.
- [Run an AI session in a terminal](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/consciousness/ai_session_experience/README.md) (`run-an-ai-session-in-a-terminal`): Lets a person work with the AI from a plain terminal: converse with the hub line by line, or watch any harness live, with each step and helper in place, Escape to stop and keep the session, resume, a correction shown as sent and taken up, a risky step waiting for y or n, the structure of the work as lines, and the closing report. Adopted from the library `hub`.
- [Learn from feedback](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/consciousness/README.md) (`learn-from-feedback`): What goes wrong once changes behaviour afterwards, for everyone the product serves and not only for the person who noticed. Adopted from the library `hub`.

## Metrics

- **[Measure implementations on real cases](SPECS.md#metric-for-make-the-assistant-each-quest-users-own):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.

## Specification files

- Specifications beside the code: [quest_ai_runner/consciousness/ask_declarations](ask_declarations/README.md), [quest_ai_runner/consciousness/feedback_learning](feedback_learning/README.md), [quest_ai_runner/consciousness/intent_evolution](intent_evolution/README.md), [quest_ai_runner/consciousness/prioritization](prioritization/README.md), [quest_ai_runner/consciousness/representatives](representatives/README.md)
- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)
- Specifications: [intent.csv](intent.csv), [problems.csv](problems.csv), [ideals.csv](ideals.csv), [solutions.csv](solutions.csv), [implementations.csv](implementations.csv), [metrics.csv](metrics.csv)
- This intent's solutions, problems and ideals are kept in the folders beside the code listed above; `esoi specs where ID` names the file of any specification

*Generated from the CSV files beside this page by `esoi readmes`. Edit the CSV files, not this page.*
