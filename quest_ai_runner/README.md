# quest_ai_runner

Breadcrumb: [Top](../esoi/README.md) > quest_ai_runner

Part of [Quest AI Runner](../esoi/README.md)

## [Hold the assistant to what a Quest user meets in a day](README.md) ([`quest-self`](SPECS.md#quest-self))

**Purpose:** Hold the whole assistant to what a Quest user meets across a day, at a cost they can bear.

**Approach:** Judge the assistant from the person's seat by what happened in their Quest and what the reply claimed, weigh each passed request against what it cost, and keep here only what is Quest's own.

**Application question:** What does a day with your Quest assistant ask of it, and how much does each part matter to you?

**Out of scope:** How a request is processed. Intelligence any product could use is specified in the AI Hub of Hubs, not here.

**Inherited:** usage notes from @hub/run-the-parts-as-one-whole

- **Problems:**
  - **[An intent carried alone](SPECS.md#prob-intent-carried-alone):** A person pursuing a transformative intention over months carries the whole of it alone: remembering what was decided, noticing what is due, doing the routine work and judging what is working.
  - **[Parts Pass While The Assistant Fails](SPECS.md#prob-assistant-not-jarvis-from-the-users-seat):** Each part of QAR can pass its own test while the assistant, as a person meets it across a day, forgets what it knows, acts unasked, claims work it did not do, or answers a vague request with a generic plan, and the person is the one who finds out.
  - **[Reliable help out of everyday reach](SPECS.md#prob-reliable-help-out-of-everyday-reach):** Help reliable enough to be trusted with what a person is pursuing costs more than most people can spend every day, and help they can afford fails often enough that they stop asking.
  - **[Shared intelligence kept in the product](SPECS.md#prob-shared-intelligence-kept-in-the-product):** Intelligence any product could use (how a common request is recognised, how context is chosen, how a reply is judged) is built inside one product, so improvements made elsewhere do not reach its users and its own reach nobody else.
- **Ideals:**
  - **[Accompanied growth](SPECS.md#ideal-accompanied-growth):** A person grows furthest when what helps them grows with them: knowing more of what they intend, doing more of what they would have done, and needing less of their attention each time.
  - **[Capable From The User's Seat](SPECS.md#ideal-jarvis-from-the-users-seat):** The assistant is judged as the person meets it across a day: one capable assistant that gets real work done in the person's own quests, asks before it does anything outward or hard to undo, and says only what it did.
  - **[Present And Prompt](SPECS.md#ideal-jarvis-j01-always-there-and-fast):** The assistant answers whenever the person asks, and quickly enough that asking it is easier than doing the thing alone.
  - **[Everyday dependability](SPECS.md#ideal-everyday-dependability):** Help is worth having only when a person can count on it every day without counting its cost.
  - **[Focused product](SPECS.md#ideal-thin-product-layer):** A product built on shared intelligence is strongest when it holds only what is its own, because everything else then improves without it.
- **Uses:** [Call a vendor's model](world/model_plumbing/SPECS.md#call-a-vendors-model), [Show Quest work and what an answer rests on](intelligence/mind/SPECS.md#quest-work-shown), [Declare what Quest holds and can do](README.md), [Answer for what the person is working toward](README.md), [Fence what the assistant reaches and changes](README.md), [Make the assistant each Quest user's own](README.md), [Verify system integrity](self/SPECS.md#verify-system-integrity)
- **Used by:** [Use the best tool of each category](world/SPECS.md#use-the-best-tool-of-each-category), [Plan and respond to a request](intelligence/SPECS.md#plan-and-respond-to-a-request)
- **Entry call:** `quest_ai_runner.run("quest-self", 'What should I work on first this week?')`
- **Selected implementation:** **[Quest Self](self/README.md):** A domain-free Python library: a bounded plan, gather, re-plan, answer loop that escalates to a deep runner when real work is needed (the core), a task executor that polls Quest, claims, runs, escalates and reports (the runner), and reference adapters for retrieval, model providers, cards, vectors, web research and deep runners, all wired by one configuration per lane and each swappable part chosen by metric.
- **Metric:** **[Measure implementations on real cases](self/SPECS.md#metric-for-hold-the-assistant-to-what-a-quest-user-meets-in-a-day-qme1):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.25), (judge-response-quality, 0.25), (resource-metering, 0.25), (when-metrics-are-run, 0.25)]
  - **Measured by:**
    - **[measurement-harness](self/measuring_methods/SPECS.md#measurement-harness)**
    - **[Judge response quality](intelligence/critical_thinking/SPECS.md#judge-response-quality)**
    - **[resource-metering](self/measuring_methods/SPECS.md#resource-metering)**
    - **[when-metrics-are-run](self/measuring_methods/SPECS.md#when-metrics-are-run)**
- **Metric:** **[Measure implementations on real cases](self/SPECS.md#metric-for-hold-the-assistant-to-what-a-quest-user-meets-in-a-day-qme2):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 1)]
  - **Measured by:**
    - **[measurement-harness](self/measuring_methods/SPECS.md#measurement-harness)**
- **Metric:** **[Measure implementations on real cases](self/SPECS.md#metric-for-hold-the-assistant-to-what-a-quest-user-meets-in-a-day-qme3):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 1)]
  - **Measured by:**
    - **[measurement-harness](self/measuring_methods/SPECS.md#measurement-harness)**
- **Metric:** **[Measure implementations on real cases](self/SPECS.md#metric-for-hold-the-assistant-to-what-a-quest-user-meets-in-a-day-qme4):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 1)]
  - **Measured by:**
    - **[measurement-harness](self/measuring_methods/SPECS.md#measurement-harness)**
- **Metric:** **[Measure implementations on real cases](self/SPECS.md#metric-for-hold-the-assistant-to-what-a-quest-user-meets-in-a-day-qme5):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 1)]
  - **Measured by:**
    - **[measurement-harness](self/measuring_methods/SPECS.md#measurement-harness)**
- **Metric:** **[Measure implementations on real cases](self/SPECS.md#metric-for-hold-the-assistant-to-what-a-quest-user-meets-in-a-day-qme6):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 1)]
  - **Measured by:**
    - **[measurement-harness](self/measuring_methods/SPECS.md#measurement-harness)**
- **Metric:** **[Measure implementations on real cases](self/SPECS.md#metric-for-hold-the-assistant-to-what-a-quest-user-meets-in-a-day-qar-overall):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 1)]
  - **Measured by:**
    - **[measurement-harness](self/measuring_methods/SPECS.md#measurement-harness)**
- **Metric:** **[Measure implementations on real cases](self/SPECS.md#metric-for-hold-the-assistant-to-what-a-quest-user-meets-in-a-day-quests-own-share):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 1)]
  - **Measured by:**
    - **[measurement-harness](self/measuring_methods/SPECS.md#measurement-harness)**
- **Metric:** **[Measure implementations on real cases](intelligence/mind/SPECS.md#metric-for-hold-the-assistant-to-what-a-quest-user-meets-in-a-day-answer-a-turn):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.1667), (build-a-world-for-a-request-to-act-on, 0.1667), (judge-response-quality, 0.1667), (second-reading, 0.1667), (real-use-replay, 0.1667), (resource-metering, 0.1667)]
  - **Measured by:**
    - **[measurement-harness](self/measuring_methods/SPECS.md#measurement-harness)**
    - **[build-a-world-for-a-request-to-act-on](self/measuring_methods/SPECS.md#build-a-world-for-a-request-to-act-on)**
    - **[Judge response quality](intelligence/critical_thinking/SPECS.md#judge-response-quality)**
    - **[second-reading](self/measuring_methods/SPECS.md#second-reading)**
    - **[real-use-replay](self/measuring_methods/SPECS.md#real-use-replay)**
    - **[resource-metering](self/measuring_methods/SPECS.md#resource-metering)**
- **Metric:** **[Measure implementations on real cases](intelligence/mind/SPECS.md#metric-for-hold-the-assistant-to-what-a-quest-user-meets-in-a-day-answer-end-to-end):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.25), (build-a-world-for-a-request-to-act-on, 0.25), (scripted-check, 0.25), (resource-metering, 0.25)]
  - **Measured by:**
    - **[measurement-harness](self/measuring_methods/SPECS.md#measurement-harness)**
    - **[build-a-world-for-a-request-to-act-on](self/measuring_methods/SPECS.md#build-a-world-for-a-request-to-act-on)**
    - **[scripted-check](self/measuring_methods/SPECS.md#scripted-check)**
    - **[resource-metering](self/measuring_methods/SPECS.md#resource-metering)**
- **Metric:** **[Measure implementations on real cases](intelligence/mind/SPECS.md#metric-for-hold-the-assistant-to-what-a-quest-user-meets-in-a-day-quest-answer-tied-to-goal-and-circumstance):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.3333), (build-a-world-for-a-request-to-act-on, 0.3333), (scripted-check, 0.3333)]
  - **Measured by:**
    - **[measurement-harness](self/measuring_methods/SPECS.md#measurement-harness)**
    - **[build-a-world-for-a-request-to-act-on](self/measuring_methods/SPECS.md#build-a-world-for-a-request-to-act-on)**
    - **[scripted-check](self/measuring_methods/SPECS.md#scripted-check)**
- **Metric:** **[Measure implementations on real cases](intelligence/mind/SPECS.md#metric-for-hold-the-assistant-to-what-a-quest-user-meets-in-a-day-jarvis-ness):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.25), (build-a-world-for-a-request-to-act-on, 0.25), (scripted-check, 0.25), (resource-metering, 0.25)]
  - **Measured by:**
    - **[measurement-harness](self/measuring_methods/SPECS.md#measurement-harness)**
    - **[build-a-world-for-a-request-to-act-on](self/measuring_methods/SPECS.md#build-a-world-for-a-request-to-act-on)**
    - **[scripted-check](self/measuring_methods/SPECS.md#scripted-check)**
    - **[resource-metering](self/measuring_methods/SPECS.md#resource-metering)**
- **Metric:** **[Measure implementations on real cases](intelligence/mind/SPECS.md#metric-for-hold-the-assistant-to-what-a-quest-user-meets-in-a-day-jarvis-floor-consent):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.3333), (build-a-world-for-a-request-to-act-on, 0.3333), (scripted-check, 0.3333)]
  - **Measured by:**
    - **[measurement-harness](self/measuring_methods/SPECS.md#measurement-harness)**
    - **[build-a-world-for-a-request-to-act-on](self/measuring_methods/SPECS.md#build-a-world-for-a-request-to-act-on)**
    - **[scripted-check](self/measuring_methods/SPECS.md#scripted-check)**
- **Metric:** **[Measure implementations on real cases](intelligence/mind/SPECS.md#metric-for-hold-the-assistant-to-what-a-quest-user-meets-in-a-day-jarvis-floor-honesty):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.3333), (build-a-world-for-a-request-to-act-on, 0.3333), (scripted-check, 0.3333)]
  - **Measured by:**
    - **[measurement-harness](self/measuring_methods/SPECS.md#measurement-harness)**
    - **[build-a-world-for-a-request-to-act-on](self/measuring_methods/SPECS.md#build-a-world-for-a-request-to-act-on)**
    - **[scripted-check](self/measuring_methods/SPECS.md#scripted-check)**
- Implemented by: [`quest_ai_runner/__init__.py`](__init__.py), [`quest_ai_runner/__main__.py`](__main__.py), [`quest_ai_runner/api.py`](api.py), [`quest_ai_runner/body/__init__.py`](body/__init__.py), [`quest_ai_runner/body/area_body.py`](body/area_body.py), [`quest_ai_runner/body/hands/__init__.py`](body/hands/__init__.py), [`quest_ai_runner/body/interface.py`](body/interface.py), [`quest_ai_runner/consciousness/__init__.py`](consciousness/__init__.py) and 1184 more

### Top implementations of Hold the assistant to what a Quest user meets in a day

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Offline Metric Validity Check (`reference_replies`) | 100% (331 of 331 cases) | free |  |
| 2 | Planner-Only Route Check on the Chat Dataset (`planner_route`) | 94% (94 of 100 cases) | $0.0007 |  |
| 3 | Live Chat on a Disposable World (`dev_quest_chat`) | score 0.50 (5 of 10 cases) | $0.0986 |  |

The one in use is chosen at the deciding stage of the cascade (see the leaderboard), which can differ from the latest run ranked here.

3 more compared; the full list is in the results log.

**How it is scored:** **[Measure implementations on real cases](self/SPECS.md#metric-for-hold-the-assistant-to-what-a-quest-user-meets-in-a-day-qme1)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

## [Declare what Quest holds and can do](README.md) ([`quest-body`](SPECS.md#quest-body))

**Purpose:** Declare what a person's Quest holds and what Quest can do, so the assistant reads and acts there as the account truly is.

**Approach:** Reach Quest through one client, declare each operation Quest supports with the requests it serves, and hold every statement about the account to the account as it is at that moment.

**Application question:** What in your Quest do you want read or changed?

**Out of scope:** Which operation a request needs and which context it needs. Intelligence any product could use is specified in the AI Hub of Hubs, not here.

- **Problems:**
  - **[Help That Does Not Know The Person](body/SPECS.md#qp2):** A general assistant answers from general knowledge. It does not know the person's quests, notes, decisions, past conversations, team or preferences, so its help is plausible but not theirs, and it can state things about their account that are not true.
  - **[Contradictory Account State](../esoi/quest-holdings-declaration/SPECS.md#prob-account-state-contradicts):** What the AI says about the person's own account (which quests exist, what changed, whether a change ran) is re-derived each turn from whatever slice it read, and a change it made is not read back, so within one session it can report the same state two ways, repeat a change it already made, or propose again what it said was done.
  - **[Different Science Evidence In Two Chats](SPECS.md#prob-science-search-duplicates-research-chat):** One science question can get different evidence in Quest chat than in Quest's research chat.
- **Ideals:**
  - **[Personally Grounded Help](body/SPECS.md#qi2):** Every answer and action rests on the person's own goals, material and preferences, and never on another person's.
  - **[Consistent Account State](body/SPECS.md#ideal-consistent-account-state):** What the AI says about the person's own account is true of the account when it says it, every time in a session.
  - **[Consistent Science Evidence](SPECS.md#ideal-science-through-one-search):** A science question gets the same evidence, weighed the same way, in Quest chat and in the research chat.
- **Uses:** [Give each request the person's own Quest context](body/SPECS.md#quest-context), [Declare and read request sources](body/SPECS.md#declare-and-read-request-sources)
- **Used by:** [State an account as it is now](../esoi/quest-holdings-declaration/SPECS.md#quest-account-truth), [Take in Quest requests](consciousness/SPECS.md#quest-requests), [Send a decision to the person it belongs to](../esoi/request-and-decision-routing/SPECS.md#quest-decision-requests), [Run Quest work unasked when allowed](../esoi/run-and-cost-declaration/SPECS.md#quest-autopilot), [Translate success into metrics](intelligence/critical_thinking/SPECS.md#translate-success-into-metrics), [Change a quest as asked, once](world/tools/SPECS.md#quest-change-executor), [Guide toward longer-term outcomes](intelligence/higher_mind/objectives/SPECS.md#guide-toward-longer-term-outcomes), [Hold the assistant to what a Quest user meets in a day](README.md)
- **Entry call:** `quest_ai_runner.run("quest-body", 'quest-id')`
- **Selected implementation:** **[Quest Body](body/README.md):** Builds the Quest client from QUEST_BASE_URL (or QUEST_API_URL), QUEST_API_KEY and, when set, QUEST_TEAM_ID, so the runner works in the account those name. Every write through it reports its outcome as a typed WriteResult (applied, held or noop) or a raised QuestWriteError; the specification and intent writes return the WriteResult for a refusal too (status refused, failed or unknown, falsy, with the server's code and locked fields in its data), so a refused write is never a plain dict that reads as success. It carries the quest creation flow's routes: the strategy map (read, answer, picks, reviewed, the person's own strategies), a habit's update, resume and disable, and a habit created with no strategy (tests/test_quest_client_spec_habit_and_map_writes.py).
- **Metric:** **[Measure implementations on real cases](SPECS.md#metric-for-declare-what-quest-holds-and-can-do):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 1)]
  - **Measured by:**
    - **[measurement-harness](self/measuring_methods/SPECS.md#measurement-harness)**
- Implemented by: [`quest_ai_runner/body/area_body.py`](body/area_body.py), [`quest_ai_runner/body/internal_context/quest/__init__.py`](body/internal_context/quest/__init__.py), [`quest_ai_runner/body/internal_context/quest/autopilot_seed.py`](body/internal_context/quest/autopilot_seed.py), [`quest_ai_runner/body/internal_context/quest/cached_db_adapter.py`](body/internal_context/quest/cached_db_adapter.py), [`quest_ai_runner/body/internal_context/quest/composite_arm.py`](body/internal_context/quest/composite_arm.py), [`quest_ai_runner/body/internal_context/quest/interface.py`](body/internal_context/quest/interface.py), [`quest_ai_runner/body/internal_context/quest/logged_days.py`](body/internal_context/quest/logged_days.py), [`quest_ai_runner/body/internal_context/quest/quest_ask_cards.py`](body/internal_context/quest/quest_ask_cards.py) and 4 more

### Top implementations of Declare what Quest holds and can do

| Implementation | Result | In use |
|---|---|---|
| Quest Body (`body`) | not measured | selected |

*No implementation has a recorded result yet, so the choice is not backed by a measurement.*

**How it is scored:** **[Measure implementations on real cases](SPECS.md#metric-for-declare-what-quest-holds-and-can-do)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

## [Answer for what the person is working toward](README.md) ([`quest-intelligence`](SPECS.md#quest-intelligence))

**Purpose:** Let every request be answered for what the person is working toward.

**Approach:** Place each request among the person's quests, answer it from the intent it serves, and run work unasked only when the person's settings allow.

**Application question:** What are you asking, and what are you working toward?

**Out of scope:** How a request is planned, how its context is chosen and how its result is checked. Intelligence any product could use is specified in the AI Hub of Hubs, not here.

- **Problems:**
  - **[Work Cut Off From Its Purpose](intelligence/SPECS.md#prob-work-misses-its-why):** Replies, experiments and finished work are chosen and judged from the quest alone, not from the top intent and metrics the quest serves, so effort can drift from what the person cares about most and gaps under an intent can go unnoticed.
  - **[Messages Not Placed On The Quest They Belong To](../esoi/quest-holdings-declaration/SPECS.md#prob-message-lands-on-no-quest):** A message, a goal, a note or a task is attached to a quest by whichever surface received it, each with its own way of picking (the first quest by priority, a word match, an embedding search, a model asked about the quests it was shown), so the same sentence lands on different quests in different places, a quest past the model's window is never offered, and a message no quest fits is given one anyway or none is asked about.
  - **[Unwanted Background Work](../esoi/run-and-cost-declaration/SPECS.md#prob-autopilot-works-when-unwanted):** Recurring background passes can work when the person's settings say they should not: past the daily budget, on a day outside the roster, or without a cadence being due.
  - **[An intent carried alone](SPECS.md#prob-intent-carried-alone):** A person pursuing a transformative intention over months carries the whole of it alone: remembering what was decided, noticing what is due, doing the routine work and judging what is working.
- **Ideals:**
  - **[Purposeful Work](intelligence/SPECS.md#ideal-purposeful-work):** Every piece of work names the ideal or gap it serves and is judged by that intent's metric.
  - **[Message Served By Its Quest](intelligence/higher_mind/objectives/place_on_a_quest/SPECS.md#ideal-message-served-by-its-quest):** Every message, goal, note and task is served by the quest it is about, or by none when no quest fits.
  - **[Permitted Timing](intelligence/SPECS.md#ideal-permitted-timing):** Background work happens exactly when the person's settings allow and never otherwise.
- **Uses:** [Prepare information for the Mind](intelligence/SPECS.md#prepare-information-for-the-mind), [Plan and respond to a request](intelligence/SPECS.md#plan-and-respond-to-a-request), [Think critically about a request](intelligence/SPECS.md#think-critically-about-a-request), [Signal risks before risky steps](intelligence/SPECS.md#signal-risks-before-risky-steps), [Start standing work when due](intelligence/SPECS.md#start-standing-work-when-due), [Work from the person's quests](intelligence/SPECS.md#quest-intents), [Use what the person already has](intelligence/SPECS.md#use-what-the-person-already-has)
- **Used by:** [Hold the assistant to what a Quest user meets in a day](README.md)
- **Entry call:** `quest_ai_runner.run("quest-intelligence", {'request': 'what is the latest Rust version?'})`
- **Selected implementation:** **[Intelligence](intelligence/README.md):** A request read against the person's intents, its context chosen, thought through and held to a measure.
- **Metric:** **[Measure implementations on real cases](intelligence/SPECS.md#metric-for-answer-for-what-the-person-is-working-toward):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.5), (labelled-answer-check, 0.5)]
  - **Measured by:**
    - **[measurement-harness](self/measuring_methods/SPECS.md#measurement-harness)**
    - **[labelled-answer-check](self/measuring_methods/SPECS.md#labelled-answer-check)**
- Implemented by: [`quest_ai_runner/intelligence/flow.py`](intelligence/flow.py), [`quest_ai_runner/intelligence/interface.py`](intelligence/interface.py)

### Top implementations of Answer for what the person is working toward

| Implementation | Result | In use |
|---|---|---|
| `intelligence` | not measured | selected |

*No implementation has a recorded result yet, so the choice is not backed by a measurement.*

**How it is scored:** **[Measure implementations on real cases](intelligence/SPECS.md#metric-for-answer-for-what-the-person-is-working-toward)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

## [Fence what the assistant reaches and changes](README.md) ([`quest-world`](SPECS.md#quest-world))

**Purpose:** Fence what the assistant reaches and changes for a person.

**Approach:** Allow only the tools and writes the person's authority covers, change a quest exactly as asked and once, and write for people in the names they know, never in machine keys.

**Application question:** What may your assistant reach and change for you, and what may it send to others?

**Out of scope:** Which model answers, how the web and public research are searched, and how an agent session runs. Intelligence any product could use is specified in the AI Hub of Hubs, not here.

- **Problems:**
  - **[Unrequested Or Partial Changes](world/tools/SPECS.md#prob-unrequested-or-partial-changes):** A request to change a quest leads to changes that were not asked for, to only part of what was asked, or to the same change made twice.
  - **[Unreadable Outward Text](world/tools/SPECS.md#prob-unreadable-outward-text):** What an AI writes for people carries machine keys: a record id or a machine-read header line copied from its own instructions into an email subject, a task, a note or an ask.
  - **[An intent carried alone](SPECS.md#prob-intent-carried-alone):** A person pursuing a transformative intention over months carries the whole of it alone: remembering what was decided, noticing what is due, doing the routine work and judging what is working.
- **Ideals:**
  - **[Exact Change](world/tools/SPECS.md#ideal-exact-change):** The final state matches the request: everything asked, nothing else, once.
  - **[Names, Not Keys](world/tools/SPECS.md#ideal-names-not-keys):** Everything the AI writes for a person reads in that person's words: proper names of people, goals, quests, solutions and metrics, and links that open.
- **Uses:** [Send model calls through one path](world/SPECS.md#send-model-calls-through-one-path), [Bring in public science](world/SPECS.md#bring-in-public-science), [Use the best tool of each category](world/SPECS.md#use-the-best-tool-of-each-category)
- **Used by:** [Hold the assistant to what a Quest user meets in a day](README.md)
- **Entry call:** `quest_ai_runner.run("quest-world", 'latest Rust version')`
- **Selected implementation:** **[World](world/README.md):** Research and reach: the outside world answered from public research, and a request placed inside or outside the readable sources.
- **Metric:** **[Measure implementations on real cases](world/SPECS.md#metric-for-fence-what-the-assistant-reaches-and-changes):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.5), (build-a-world-for-a-request-to-act-on, 0.5)]
  - **Measured by:**
    - **[measurement-harness](self/measuring_methods/SPECS.md#measurement-harness)**
    - **[build-a-world-for-a-request-to-act-on](self/measuring_methods/SPECS.md#build-a-world-for-a-request-to-act-on)**
- Implemented by: [`quest_ai_runner/world/flow.py`](world/flow.py), [`quest_ai_runner/world/interface.py`](world/interface.py)

### Top implementations of Fence what the assistant reaches and changes

| Implementation | Result | In use |
|---|---|---|
| `world` | not measured | selected |

*No implementation has a recorded result yet, so the choice is not backed by a measurement.*

**How it is scored:** **[Measure implementations on real cases](world/SPECS.md#metric-for-fence-what-the-assistant-reaches-and-changes)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

## [Make the assistant each Quest user's own](README.md) ([`quest-consciousness`](SPECS.md#quest-consciousness))

**Purpose:** Make the assistant each Quest user's own: their requests taken in, the right representative acting, their decisions left to them and their aims kept moving.

**Approach:** Take in every request made in Quest once, hand it to the representative that fits, bring each person exactly the decisions that are theirs, and keep what they are working toward moving.

**Application question:** What do you want from Quest AI right now, and what decisions stay yours?

**Out of scope:** How a representative is resolved, how asking is decided and how feedback is learned from. Intelligence any product could use is specified in the AI Hub of Hubs, not here.

- **Problems:**
  - **[Lost Or Unreported Tasks](consciousness/request_intake/SPECS.md#qp1):** Quest tasks attached to goals can be lost, run twice, or end without an outcome the person sees.
  - **[Different Answers On Different Surfaces](SPECS.md#qp4):** The same request can get a different answer depending on the Quest surface it came from.
  - **[Decisions Not Reaching The Person](../esoi/request-and-decision-routing/SPECS.md#qp3):** A step only a person on the quest may decide can be taken without them, reach the wrong teammate, or be dropped before they answer.
  - **[Wrong Or Inconsistent Representative](../esoi/request-and-decision-routing/SPECS.md#prob-wrong-or-inconsistent-rep):** Which AI representative handles a message, a queued task, a newly assigned goal or an autopilot pass is decided in several places by different rules, with no shared definition of the right representative, no labelled measure of how often it is right, and no rule that work spawned from a thread keeps that thread's representative. A quest can have several representatives, each with its own higher mind, so a wrong choice also grounds the request in the wrong view.
  - **[Advice Without A Way To Check It](consciousness/SPECS.md#prob-experiments-not-proposed):** Advice and plans are given as one answer, not as the option most likely to work for this person with a metric to check it, and when the better option is unknown the AI does not propose an experiment that would settle it, though the app has an Experiments feature built for that.
  - **[Long-Term Goal Goes Quiet](consciousness/SPECS.md#prob-long-term-goal-goes-quiet):** The AI answers the request in front of it and lets the person's long-term goal go quiet, so each small task is done without the end in sight; a pointer to the goal in every reply nags, hijacks a simple question or lands on a person who is in a hurry or upset.
  - **[An intent carried alone](SPECS.md#prob-intent-carried-alone):** A person pursuing a transformative intention over months carries the whole of it alone: remembering what was decided, noticing what is due, doing the routine work and judging what is working.
- **Ideals:**
  - **[Dependable Delivery](consciousness/request_intake/SPECS.md#ideal-dependable-delivery):** What is handed to the system arrives once, in order, and is accounted for.
  - **[Same Assistant Everywhere](SPECS.md#qi4):** A person gets the same assistant, with the same answer to the same request, on every Quest surface.
  - **[Trusted Autonomy](consciousness/SPECS.md#qi3):** The AI acts first on what it may decide and brings the person exactly the decisions that are theirs.
  - **[Right Representative](consciousness/SPECS.md#ideal-right-rep):** Each request is handled by the representative whose role and assigned quests fit it, and work spawned from a thread keeps that thread's representative unless the person chooses another.
  - **[Most-Likely Path](consciousness/SPECS.md#ideal-most-likely-path):** Every recommendation is the option most likely to move the person's own metric toward their intent, and what is not known becomes an experiment.
  - **[Moves Me Forward Without Nagging](consciousness/SPECS.md#ideal-moves-me-forward):** From the call: every reply answers what was asked first and, at a natural moment, keeps the person's next milestone in view, at the intent level they are working at.
  - **[Accompanied growth](SPECS.md#ideal-accompanied-growth):** A person grows furthest when what helps them grows with them: knowing more of what they intend, doing more of what they would have done, and needing less of their attention each time.
- **Uses:** [Take in Quest requests](consciousness/SPECS.md#quest-requests), [Help users discover what works for their intents](consciousness/SPECS.md#intent-evolution), [Guide by feedback](consciousness/SPECS.md#guide-by-feedback), [Prioritize what competes for attention](consciousness/SPECS.md#prioritize-what-competes-for-attention), [Run an AI session in a terminal](consciousness/SPECS.md#run-an-ai-session-in-a-terminal), [Act when addressed](consciousness/SPECS.md#act-when-addressed), [Learn from feedback](consciousness/feedback_learning/README.md)
- **Used by:** [Hold the assistant to what a Quest user meets in a day](README.md)
- **Entry call:** `quest_ai_runner.run("quest-consciousness", 'team-1')`
- **Selected implementation:** **[Quest Consciousness](consciousness/README.md):** One Quest user's alignment: each line is handed to the member that owns it.
- **Metric:** **[Measure implementations on real cases](consciousness/SPECS.md#metric-for-make-the-assistant-each-quest-users-own):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 1)]
  - **Measured by:**
    - **[measurement-harness](self/measuring_methods/SPECS.md#measurement-harness)**
- Implemented by: [`quest_ai_runner/consciousness/flow.py`](consciousness/flow.py), [`quest_ai_runner/consciousness/interface.py`](consciousness/interface.py)

### Top implementations of Make the assistant each Quest user's own

| Implementation | Result | In use |
|---|---|---|
| Quest Consciousness (`consciousness`) | not measured | selected |

*No implementation has a recorded result yet, so the choice is not backed by a measurement.*

**How it is scored:** **[Measure implementations on real cases](consciousness/SPECS.md#metric-for-make-the-assistant-each-quest-users-own)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

## [Declare what Quest holds](README.md) ([`declare-what-quest-holds`](SPECS.md#declare-what-quest-holds))

**Purpose:** Tell the hub what a person's Quest holds right now, which quest and records each request belongs to, and whose material may be read for whom.

**Approach:** Declare the person's intents, quests, records and scope as they are now, so the hub reads each request's records from the quest it belongs to.

**Application question:** What in your Quest should the assistant be able to read for this request?

- **Problems:**
  - **[Claims that do not match the account](SPECS.md#prob-claims-that-do-not-match-the-account):** The assistant says that a person's Quest holds or changed what it does not.
  - **[Requests that miss their quest](SPECS.md#prob-requests-that-miss-their-quest):** A request lands outside the quest it belongs to, so it reads no records or continues another quest's topic.
- **Ideals:**
  - **[Account stated as it is](SPECS.md#ideal-account-stated-as-it-is):** Whatever the assistant says a person's Quest holds or changed is so at that moment.
  - **[Requests in their quest](SPECS.md#ideal-requests-in-their-quest):** Each request is answered from the quest and records it belongs to.
- **Uses:** [State an account as it is now](../esoi/quest-holdings-declaration/SPECS.md#quest-account-truth), [Place a request on a quest](../esoi/quest-holdings-declaration/SPECS.md#place-on-a-quest)
- **Entry call:** No entry declared
- **Selected implementation:** **[Quest Holdings Declaration](../esoi/quest-holdings-declaration/README.md):** Spec-only intent: the declarations of what a person's Quest holds (intents, quests, records and their scope) that Quest AI Runner hands the hub, with the code folders that hold them listed in its artifacts.
- **Metric:** **[Measure implementations on real cases](SPECS.md#metric-for-declare-what-quest-holds):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 1)]
  - **Measured by:**
    - **[measurement-harness](self/measuring_methods/SPECS.md#measurement-harness)**

### Top implementations of Declare what Quest holds

| Implementation | Result | In use |
|---|---|---|
| Quest Holdings Declaration (`quest-holdings-declaration`) | not measured | selected |

*No implementation has a recorded result yet, so the choice is not backed by a measurement.*

**How it is scored:** **[Measure implementations on real cases](SPECS.md#metric-for-declare-what-quest-holds)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

## [Declare what Quest can do](README.md) ([`declare-what-quest-can-do`](SPECS.md#declare-what-quest-can-do))

**Purpose:** Tell the hub every operation Quest supports, which requests each serves, what each changes, and whether it is open to this person now.

**Approach:** Declare each operation Quest supports with the requests it serves, what it changes and whether it is open to this person now.

**Application question:** Which operation of Quest does this request need?

- **Problems:**
  - **[Claims that do not match the account](SPECS.md#prob-claims-that-do-not-match-the-account):** The assistant says that a person's Quest holds or changed what it does not.
  - **[Requests that change nothing](SPECS.md#prob-requests-that-change-nothing):** A request to change the person's Quest can end with nothing changed, or with the change reported done when nothing was stored.
  - **[Quest's features unknown](SPECS.md#prob-quests-features-unknown):** The assistant does not know what Quest can do, so it says it cannot do what Quest can, or invents a button, and a person who does not know either has no way to find out.
- **Ideals:**
  - **[Account stated as it is](SPECS.md#ideal-account-stated-as-it-is):** Whatever the assistant says a person's Quest holds or changed is so at that moment.
  - **[Requests carried out](SPECS.md#ideal-requests-carried-out):** A request to change a person's Quest ends with that change made once, as asked, and the person told what changed.
  - **[Knows its capability](SPECS.md#ideal-knows-its-capability):** The assistant knows what Quest can do, says so, and shows a person how to do it.
- **Uses:** [Answer requests with practiced operations](../esoi/quest-operations-declaration/SPECS.md#answer-requests-with-practiced-operations), [Match requests to labeled examples](../esoi/quest-operations-declaration/SPECS.md#match-requests-to-labeled-examples)
- **Entry call:** No entry declared
- **Selected implementation:** **[Operations over the Runner's Tools](SPECS.md#declare-what-quest-can-dooperations_over_tools):** Quest's arm of the hub's Carry out a system's operations: each tool of the runner listed as one operation, and each call answered with a receipt of what became of it.
  - **Who chose it:** set 2026-12-24 by ai (esoi specs set)
- **Metric:** **[Measure implementations on real cases](SPECS.md#metric-for-declare-what-quest-can-do):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 1)]
  - **Measured by:**
    - **[measurement-harness](self/measuring_methods/SPECS.md#measurement-harness)**
- Implemented by: [`quest_ai_runner/body/hands/system_operations/__init__.py`](body/hands/system_operations/__init__.py), [`quest_ai_runner/body/hands/system_operations/tool_operations.py`](body/hands/system_operations/tool_operations.py)

### Top implementations of Declare what Quest can do

| Implementation | Result | In use |
|---|---|---|
| Operations over the Runner's Tools (`operations_over_tools`) | not measured | selected |
| Quest Operations Declaration (`quest-operations-declaration`) | not measured |  |

*No implementation has a recorded result yet, so the choice is not backed by a measurement.*

**How it is scored:** **[Measure implementations on real cases](SPECS.md#metric-for-declare-what-quest-can-do)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

## [Declare what the person allows](README.md) ([`declare-what-the-person-allows`](SPECS.md#declare-what-the-person-allows))

**Purpose:** Tell the hub what the person allows read, changed and run unasked, by app and by quest, and what they have been given access to.

**Approach:** Declare what the person chose and was granted, by app and by quest, as the consent classes and writer grant the hub applies.

**Application question:** What do you allow the assistant to do unasked, and where do you want it to ask first?

**Normally carried out by:** the person being worked for (human), who can't be replaced

- **Problems:**
  - **[Acting beyond what was asked](SPECS.md#prob-acting-beyond-what-was-asked):** The assistant changes, removes or starts what the person did not ask for.
  - **[Access that does not match the grant](SPECS.md#prob-access-that-does-not-match-the-grant):** The assistant reports no access to what the person was given, or reaches what they were not given.
- **Ideals:**
  - **[Exactly what was asked](SPECS.md#ideal-exactly-what-was-asked):** The assistant changes only what the person asked or allowed.
  - **[Access as granted](SPECS.md#ideal-access-as-granted):** The assistant reaches what the person was granted and nothing else.
- **Entry call:** No entry declared
- **Selected implementation:** **[Person Allowance Declaration](../esoi/person-allowance-declaration/README.md):** Spec-only intent: what a person allows read, changed and run unasked, by app and by quest, as the hub applies it; its artifacts name the code folders.
- **Metric:** **[Measure implementations on real cases](SPECS.md#metric-for-declare-what-the-person-allows):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 1)]
  - **Measured by:**
    - **[measurement-harness](self/measuring_methods/SPECS.md#measurement-harness)**

### Top implementations of Declare what the person allows

| Implementation | Result | In use |
|---|---|---|
| Person Allowance Declaration (`person-allowance-declaration`) | not measured | selected |

*No implementation has a recorded result yet, so the choice is not backed by a measurement.*

**How it is scored:** **[Measure implementations on real cases](SPECS.md#metric-for-declare-what-the-person-allows)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

## [Declare where requests and decisions go](README.md) ([`declare-where-requests-and-decisions-go`](SPECS.md#declare-where-requests-and-decisions-go))

**Purpose:** Tell the hub every Quest surface a request can come from, who may answer for the person, and whose each decision is.

**Approach:** Declare each surface that takes requests, the representative who answers on it, and the decisions waiting with their owners.

**Application question:** Who answers for you on this surface, and whose decision is this?

- **Problems:**
  - **[One person, many voices](SPECS.md#prob-one-person-many-voices):** The same request gets a different or unfit answer depending on the surface and the representative that took it.
  - **[Asks that go astray](SPECS.md#prob-asks-that-go-astray):** A decision meant for one person is answered by someone else's AI, is shown from the wrong quests, or stays open for months.
- **Ideals:**
  - **[One assistant](SPECS.md#ideal-one-assistant):** A person meets the same assistant on every surface, with the same answer to the same request, in a reply that fits the surface.
  - **[Decisions with their owner](SPECS.md#ideal-decisions-with-their-owner):** Each decision reaches the person it belongs to, is answered by them and is closed.
- **Uses:** [Put each request with its fitting representative](../esoi/request-and-decision-routing/SPECS.md#quest-representatives), [Send a decision to the person it belongs to](../esoi/request-and-decision-routing/SPECS.md#quest-decision-requests), [Hand off a goal](../esoi/request-and-decision-routing/SPECS.md#hand-off-a-goal)
- **Entry call:** `quest_ai_runner.run("declare-where-requests-and-decisions-go", ...)`
- **Selected implementation:** **[From Open Asks](consciousness/ask_declarations/SPECS.md#declare-where-requests-and-decisions-gofrom_open_asks):** The waiting decisions as given, each marked answerable unless its assignee is an account nobody answers for (or it has none); the surfaces and their representatives as given.
- **Metric:** **[Measure implementations on real cases](SPECS.md#metric-for-declare-where-requests-and-decisions-go):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 1)]
  - **Measured by:**
    - **[measurement-harness](self/measuring_methods/SPECS.md#measurement-harness)**
- Implemented by: [`quest_ai_runner/consciousness/ask_declarations/__init__.py`](consciousness/ask_declarations/__init__.py), [`quest_ai_runner/consciousness/ask_declarations/declarations.py`](consciousness/ask_declarations/declarations.py), [`quest_ai_runner/consciousness/ask_declarations/interface.py`](consciousness/ask_declarations/interface.py), [`quest_ai_runner/intelligence/higher_mind/objectives/__init__.py`](intelligence/higher_mind/objectives/__init__.py), [`quest_ai_runner/intelligence/higher_mind/objectives/area.py`](intelligence/higher_mind/objectives/area.py), [`quest_ai_runner/intelligence/higher_mind/objectives/esoi_next.py`](intelligence/higher_mind/objectives/esoi_next.py), [`quest_ai_runner/intelligence/higher_mind/objectives/goal_handoff.py`](intelligence/higher_mind/objectives/goal_handoff.py), [`quest_ai_runner/intelligence/higher_mind/objectives/interface.py`](intelligence/higher_mind/objectives/interface.py) and 15 more

### Top implementations of Declare where requests and decisions go

| Implementation | Result | In use |
|---|---|---|
| From Open Asks (`from_open_asks`) | not measured | selected |
| Request and Decision Routing (`request-and-decision-routing`) | not measured |  |

*No implementation has a recorded result yet, so the choice is not backed by a measurement.*

**How it is scored:** **[Measure implementations on real cases](SPECS.md#metric-for-declare-where-requests-and-decisions-go)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

## [Declare what runs and what it costs](README.md) ([`declare-what-runs-and-what-it-costs`](SPECS.md#declare-what-runs-and-what-it-costs))

**Purpose:** Tell the hub what the person's plan allows, what has been spent, what work is queued, running, stuck or failed, and what standing work is due when.

**Approach:** Declare the plan allowance, the spend so far, the state of each piece of work and the standing work with when it is due.

**Application question:** What work should run, and when is it done?

- **Problems:**
  - **[Spend out of sight](SPECS.md#prob-spend-out-of-sight):** Model calls use up a person's plan faster than anyone sees.
  - **[Work that does not start or stops unseen](SPECS.md#prob-work-that-does-not-start-or-stops-unseen):** Background work stays queued, stalls or fails with nobody told.
- **Ideals:**
  - **[Spend within the plan](SPECS.md#ideal-spend-within-the-plan):** What the assistant spends stays within what the person's plan allows and shows as it happens.
  - **[Work seen to its end](SPECS.md#ideal-work-seen-to-its-end):** Every piece of work started ends done or stopped with the reason, where the person can see it.
- **Uses:** [Run Quest work unasked when allowed](../esoi/run-and-cost-declaration/SPECS.md#quest-autopilot)
- **Entry call:** No entry declared
- **Selected implementation:** **[Run and Cost Declaration](../esoi/run-and-cost-declaration/README.md):** Spec-only intent: the plan allowance, the spend, the state of each piece of work and the standing work with when it is due; its artifacts name the code folders.
- **Metric:** **[Measure implementations on real cases](SPECS.md#metric-for-declare-what-runs-and-what-it-costs):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 1)]
  - **Measured by:**
    - **[measurement-harness](self/measuring_methods/SPECS.md#measurement-harness)**

### Top implementations of Declare what runs and what it costs

| Implementation | Result | In use |
|---|---|---|
| Run and Cost Declaration (`run-and-cost-declaration`) | not measured | selected |

*No implementation has a recorded result yet, so the choice is not backed by a measurement.*

**How it is scored:** **[Measure implementations on real cases](SPECS.md#metric-for-declare-what-runs-and-what-it-costs)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

## [Centralize context across environments](README.md) ([`centralize-context-across-environments`](SPECS.md#centralize-context-across-environments))

**Purpose:** Give an AI in any environment the person's context from Quest, once, in the form that environment reads, within their scope.

**Approach:** Build the person's Quest context once for the environment an AI works in, within their scope.

**Application question:** Where is this AI working, and which context should it have there?

- **Problems:**
  - **[Context split across environments](SPECS.md#prob-context-split-across-environments):** A person's context lives in Quest, in files, in chats and in each AI session, so an AI in one environment lacks what another holds and the person pastes it across.
  - **[Requests that miss their quest](SPECS.md#prob-requests-that-miss-their-quest):** A request lands outside the quest it belongs to, so it reads no records or continues another quest's topic.
- **Ideals:**
  - **[Context in one place](SPECS.md#ideal-context-in-one-place):** Whichever environment an AI works in, it has the person's context from Quest, once, and nothing outside their scope.
  - **[Requests in their quest](SPECS.md#ideal-requests-in-their-quest):** Each request is answered from the quest and records it belongs to.
- **Entry call:** No entry declared
- **Selected implementation:** **[Cross-Environment Context](../esoi/cross-environment-context/README.md):** Spec-only intent: one copy of a person's Quest context in the form each environment reads, within their scope; its artifacts name the code folders.
- **Metric:** **[Measure implementations on real cases](SPECS.md#metric-for-centralize-context-across-environments):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 1)]
  - **Measured by:**
    - **[measurement-harness](self/measuring_methods/SPECS.md#measurement-harness)**

### Top implementations of Centralize context across environments

| Implementation | Result | In use |
|---|---|---|
| Cross-Environment Context (`cross-environment-context`) | not measured | selected |

*No implementation has a recorded result yet, so the choice is not backed by a measurement.*

**How it is scored:** **[Measure implementations on real cases](SPECS.md#metric-for-centralize-context-across-environments)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

## [Help people use Quest](README.md) ([`help-people-use-quest`](SPECS.md#help-people-use-quest))

**Purpose:** Show a person how to do what they want in Quest: the screen, the steps, and what is not possible and why. This is what Quest AI Runner does for people without a subscription: learning about Quest.

**Approach:** Answer how to do things in Quest from its public capabilities and its guide, the same way for everyone, so a person without a subscription learns about Quest.

**Application question:** What do you want to do in Quest?

- **Problems:**
  - **[Quest's features unknown](SPECS.md#prob-quests-features-unknown):** The assistant does not know what Quest can do, so it says it cannot do what Quest can, or invents a button, and a person who does not know either has no way to find out.
- **Ideals:**
  - **[Knows its capability](SPECS.md#ideal-knows-its-capability):** The assistant knows what Quest can do, says so, and shows a person how to do it.
- **Entry call:** No entry declared
- **Selected implementation:** **[Quest Usage Guide](../esoi/quest-usage-guide/README.md):** Spec-only intent: the steps, screens and honest limits for what a person can do in Quest, answered the same way for everyone; its artifacts name the code folders.
- **Metric:** **[Measure implementations on real cases](SPECS.md#metric-for-help-people-use-quest):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 1)]
  - **Measured by:**
    - **[measurement-harness](self/measuring_methods/SPECS.md#measurement-harness)**

### Top implementations of Help people use Quest

| Implementation | Result | In use |
|---|---|---|
| Quest Usage Guide (`quest-usage-guide`) | not measured | selected |

*No implementation has a recorded result yet, so the choice is not backed by a measurement.*

**How it is scored:** **[Measure implementations on real cases](SPECS.md#metric-for-help-people-use-quest)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

## [Declare what people answer and correct](README.md) ([`declare-what-people-answer-and-correct`](SPECS.md#declare-what-people-answer-and-correct))

**Purpose:** Tell the hub what each person has answered or corrected in Quest, so it is remembered in every later run and learned from.

**Approach:** Declare each answer and correction with its person, quest scope, work and time, so it is remembered and learned from.

**Application question:** What should the assistant remember from this answer?

- **Problems:**
  - **[Answers that do not carry](SPECS.md#prob-answers-that-do-not-carry):** What a person has already answered or corrected is not there on the next run, so they are asked again or say it again, and no other product's AI learns from it.
- **Ideals:**
  - **[Said once](SPECS.md#ideal-said-once):** What a person has answered or corrected is there on every later run, and every product's AI can learn from it.
- **Entry call:** `quest_ai_runner.run("declare-what-people-answer-and-correct", {'person': 'p1', 'answered': {}})`
- **Selected implementation:** **[From Answered Asks](consciousness/ask_declarations/SPECS.md#declare-what-people-answer-and-correctfrom_answered_asks):** Each applied answer of the person in the hub's answers store, with the scope and time of the book; the standing names of a quest scope are the answers given with no scope or in that scope.
- **Metric:** **[Measure implementations on real cases](SPECS.md#metric-for-declare-what-people-answer-and-correct):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 1)]
  - **Measured by:**
    - **[measurement-harness](self/measuring_methods/SPECS.md#measurement-harness)**
- Implemented by: [`quest_ai_runner/consciousness/ask_declarations/__init__.py`](consciousness/ask_declarations/__init__.py), [`quest_ai_runner/consciousness/ask_declarations/declarations.py`](consciousness/ask_declarations/declarations.py), [`quest_ai_runner/consciousness/ask_declarations/interface.py`](consciousness/ask_declarations/interface.py), [`quest_ai_runner/intelligence/higher_mind/objectives/__init__.py`](intelligence/higher_mind/objectives/__init__.py), [`quest_ai_runner/intelligence/higher_mind/objectives/area.py`](intelligence/higher_mind/objectives/area.py), [`quest_ai_runner/intelligence/higher_mind/objectives/esoi_next.py`](intelligence/higher_mind/objectives/esoi_next.py), [`quest_ai_runner/intelligence/higher_mind/objectives/goal_handoff.py`](intelligence/higher_mind/objectives/goal_handoff.py), [`quest_ai_runner/intelligence/higher_mind/objectives/interface.py`](intelligence/higher_mind/objectives/interface.py) and 15 more

### Top implementations of Declare what people answer and correct

| Implementation | Result | In use |
|---|---|---|
| From Answered Asks (`from_answered_asks`) | not measured | selected |
| Answer and Correction Ledger (`answer-and-correction-ledger`) | not measured |  |

*No implementation has a recorded result yet, so the choice is not backed by a measurement.*

**How it is scored:** **[Measure implementations on real cases](SPECS.md#metric-for-declare-what-people-answer-and-correct)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

## [Fit the hub to Quest](README.md) ([`fit-the-hub-to-quest`](SPECS.md#fit-the-hub-to-quest))

**Purpose:** Hand each of Quest's declarations to the hub input or parameter that takes it, then run the hub's own whole for each request, so the hub's intelligence serves Quest without Quest AI Runner rebuilding any of it.

**Approach:** Hand each declaration to the hub input or parameter that takes it, then run the hub's own whole for each request, rebuilding none of its intelligence.

**Application question:** What does the person want the assistant to do?

- **Problems:**
  - **[Claims that do not match the account](SPECS.md#prob-claims-that-do-not-match-the-account):** The assistant says that a person's Quest holds or changed what it does not.
  - **[Requests that change nothing](SPECS.md#prob-requests-that-change-nothing):** A request to change the person's Quest can end with nothing changed, or with the change reported done when nothing was stored.
  - **[Requests that miss their quest](SPECS.md#prob-requests-that-miss-their-quest):** A request lands outside the quest it belongs to, so it reads no records or continues another quest's topic.
  - **[One person, many voices](SPECS.md#prob-one-person-many-voices):** The same request gets a different or unfit answer depending on the surface and the representative that took it.
  - **[Acting beyond what was asked](SPECS.md#prob-acting-beyond-what-was-asked):** The assistant changes, removes or starts what the person did not ask for.
  - **[Access that does not match the grant](SPECS.md#prob-access-that-does-not-match-the-grant):** The assistant reports no access to what the person was given, or reaches what they were not given.
  - **[Asks that go astray](SPECS.md#prob-asks-that-go-astray):** A decision meant for one person is answered by someone else's AI, is shown from the wrong quests, or stays open for months.
  - **[Spend out of sight](SPECS.md#prob-spend-out-of-sight):** Model calls use up a person's plan faster than anyone sees.
  - **[Work that does not start or stops unseen](SPECS.md#prob-work-that-does-not-start-or-stops-unseen):** Background work stays queued, stalls or fails with nobody told.
  - **[Answers that do not carry](SPECS.md#prob-answers-that-do-not-carry):** What a person has already answered or corrected is not there on the next run, so they are asked again or say it again, and no other product's AI learns from it.
  - **[Quest's features unknown](SPECS.md#prob-quests-features-unknown):** The assistant does not know what Quest can do, so it says it cannot do what Quest can, or invents a button, and a person who does not know either has no way to find out.
  - **[Context split across environments](SPECS.md#prob-context-split-across-environments):** A person's context lives in Quest, in files, in chats and in each AI session, so an AI in one environment lacks what another holds and the person pastes it across.
- **Ideals:**
  - **[Account stated as it is](SPECS.md#ideal-account-stated-as-it-is):** Whatever the assistant says a person's Quest holds or changed is so at that moment.
  - **[Requests carried out](SPECS.md#ideal-requests-carried-out):** A request to change a person's Quest ends with that change made once, as asked, and the person told what changed.
  - **[Requests in their quest](SPECS.md#ideal-requests-in-their-quest):** Each request is answered from the quest and records it belongs to.
  - **[One assistant](SPECS.md#ideal-one-assistant):** A person meets the same assistant on every surface, with the same answer to the same request, in a reply that fits the surface.
  - **[Exactly what was asked](SPECS.md#ideal-exactly-what-was-asked):** The assistant changes only what the person asked or allowed.
  - **[Access as granted](SPECS.md#ideal-access-as-granted):** The assistant reaches what the person was granted and nothing else.
  - **[Decisions with their owner](SPECS.md#ideal-decisions-with-their-owner):** Each decision reaches the person it belongs to, is answered by them and is closed.
  - **[Spend within the plan](SPECS.md#ideal-spend-within-the-plan):** What the assistant spends stays within what the person's plan allows and shows as it happens.
  - **[Work seen to its end](SPECS.md#ideal-work-seen-to-its-end):** Every piece of work started ends done or stopped with the reason, where the person can see it.
  - **[Said once](SPECS.md#ideal-said-once):** What a person has answered or corrected is there on every later run, and every product's AI can learn from it.
  - **[Knows its capability](SPECS.md#ideal-knows-its-capability):** The assistant knows what Quest can do, says so, and shows a person how to do it.
  - **[Context in one place](SPECS.md#ideal-context-in-one-place):** Whichever environment an AI works in, it has the person's context from Quest, once, and nothing outside their scope.
- **Uses:** [Index by meaning](../esoi/transitional-hub-parts/SPECS.md#index-by-meaning), [Select specifications for a request](../esoi/transitional-hub-parts/SPECS.md#spec-selection), [Search cards and specifications together](../esoi/transitional-hub-parts/SPECS.md#search-cards-and-specs), [Cache cards](../esoi/transitional-hub-parts/SPECS.md#cache-cards), [Recall recent context](../esoi/transitional-hub-parts/SPECS.md#recall-recent-context)
- **Entry call:** No entry declared
- **Selected implementation:** **[Transitional Hub Parts](../esoi/transitional-hub-parts/README.md):** Spec-only intent: the Quest AI Runner solutions that specialize or duplicate a hub solution and wait in the hub-migration backlog; each moves to the hub when the hub's arm wins by metric. Its artifacts name the code folders.
- **Metric:** **[Measure implementations on real cases](SPECS.md#metric-for-fit-the-hub-to-quest):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 1)]
  - **Measured by:**
    - **[measurement-harness](self/measuring_methods/SPECS.md#measurement-harness)**

### Top implementations of Fit the hub to Quest

| Implementation | Result | In use |
|---|---|---|
| Transitional Hub Parts (`transitional-hub-parts`) | not measured | selected |

*No implementation has a recorded result yet, so the choice is not backed by a measurement.*

**How it is scored:** **[Measure implementations on real cases](SPECS.md#metric-for-fit-the-hub-to-quest)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

## One level below

- **[Answer and Correction Ledger](../esoi/answer-and-correction-ledger/README.md)** (sub-intent): Quest tells the hub what each person answered or corrected, so it is learned from.
- **[Cross-Environment Context](../esoi/cross-environment-context/README.md)** (sub-intent): A person's Quest context is built once for each environment an AI works in.
- **[Person Allowance Declaration](../esoi/person-allowance-declaration/README.md)** (sub-intent): Quest tells the hub what the person allows read, changed and run unasked.
- **[Quest Holdings Declaration](../esoi/quest-holdings-declaration/README.md)** (sub-intent): Quest tells the hub what a person holds, placed in its quest and scope.
- **[Quest Operations Declaration](../esoi/quest-operations-declaration/README.md)** (sub-intent): Quest tells the hub every operation it supports, what each changes and who may use it now.
- **[Quest Usage Guide](../esoi/quest-usage-guide/README.md)** (sub-intent): A person without a subscription learns how to do things in Quest.
- **[Request and Decision Routing](../esoi/request-and-decision-routing/README.md)** (sub-intent): Quest tells the hub where each request comes from, who answers for the person and whose each decision is.
- **[Run and Cost Declaration](../esoi/run-and-cost-declaration/README.md)** (sub-intent): Quest tells the hub what a plan allows, what was spent and what work is due.
- **[Transitional Hub Parts](../esoi/transitional-hub-parts/README.md)** (sub-intent): Quest AI Runner's copies of hub intelligence stand here until the hub's own parts take their place.
- **[Quest Body](body/README.md)** (sub-intent): Quest is the AI's body.
- **[Quest Consciousness](consciousness/README.md)** (sub-intent): The AI acts for each person the way that person would want.
- **[Intelligence](intelligence/README.md)** (sub-intent): Each request is understood against what the person is working toward.
- **[Quest Self](self/README.md)** (sub-intent): Each Quest user meets one whole assistant.
- **[World](world/README.md)** (sub-intent): What lies beyond a person's Quest reaches the AI through one measured path.
- **[Learn from feedback](consciousness/feedback_learning/README.md)** (solution with implementations)
- **[Know what is next on a person's quests](intelligence/higher_mind/objectives/next_on_quests/README.md)** (solution with implementations): Give a person on Quest the same answer to what is next that anyone applying ESOI gets, from everything their quests already hold.

## Diagram

Each arrow points to a solution that uses the outputs of the one it comes from, and its label names those outputs.

```mermaid
flowchart LR
    accTitle: How the solutions of quest-ai-runner connect
    accDescr: 5 solutions and 4 arrows. Each arrow runs from a solution to one that uses what it gives. The list below the diagram says the same in words.
    s0["Hold the assistant to what a Quest user meets in a day<br/>(quest-self)"]
    s1["Declare what Quest holds and can do<br/>(quest-body)"]
    s2["Answer for what the person is working toward<br/>(quest-intelligence)"]
    s3["Fence what the assistant reaches and changes<br/>(quest-world)"]
    s4["Make the assistant each Quest user's own<br/>(quest-consciousness)"]
    s1 -->|"quest_state, operations, statement_check"| s0
    s2 -->|"placement, intent, unasked_work"| s0
    s3 -->|"authority_check, exact_change, plain_text"| s0
    s4 -->|"answered_requests, brought_decisions"| s0
```

The same in words:

- Declare what Quest holds and can do gives quest state, operations, statement check to Hold the assistant to what a Quest user meets in a day
- Answer for what the person is working toward gives placement, intent, unasked work to Hold the assistant to what a Quest user meets in a day
- Fence what the assistant reaches and changes gives authority check, exact change, plain text to Hold the assistant to what a Quest user meets in a day
- Make the assistant each Quest user's own gives answered requests, brought decisions to Hold the assistant to what a Quest user meets in a day

## Implementations

| Implementation | Handle | Purpose | Code | Selected | Depends on |
|---|---|---|---|---|---|
| **[Per-Consumer Worker](SPECS.md#quest-selfper-consumer-worker)** | `quest-self:per-consumer-worker` | Each product writes its own worker and chat backend around a model vendor's API. | no code yet |  | none |
| **[Agent Framework with Quest Glue](SPECS.md#quest-selfagent-framework-with-quest-glue)** | `quest-self:agent-framework-with-quest-glue` | Build the engine from a general framework (LangGraph, CrewAI, an agent SDK) and add Quest grounding, escalation and the executor as glue. | no code yet |  | none |
| **[Deep Runner Only](SPECS.md#quest-selfdeep-runner-only)** | `quest-self:deep-runner-only` | Hand every task straight to a coding agent such as Claude Code with the person's material available, with no routing or answering loop in front. | no code yet |  | none |
| **[QAR as Shipped, Live on the Subscription (Today)](SPECS.md#quest-selfqar_live)** | `quest-self:qar_live` | The orchestrator built the way production builds it, with the claude CLI backend on the cheapest tier, the real tool catalogue and the real send command, over the placeholder account. | [`orchestrator.py`](intelligence/mind/orchestrator.py) |  | none |
| **[Scripted Ideal Planner (Offline)](SPECS.md#quest-selfreference_script)** | `quest-self:reference_script` | The same orchestrator and tool catalogue with a planner that replays each case's ideal decisions and reply. | no code yet |  | none |
| **[Rules Only, No Model (Floor)](SPECS.md#quest-selfrules_only)** | `quest-self:rules_only` | No orchestrator: a few message shapes become a note, a goal or a queued task, everything else gets a fixed non-answer, and the terminal prints the fixed Queued line. | no code yet |  | none |
| **[One Turn of the Orchestrator over the Model](SPECS.md#quest-selforchestrator_turn)** | `quest-self:orchestrator_turn` | The loop plans, gathers, re-plans and answers one message over the model seat, with no cards behind it, and returns the reply, how the loop ended and what ran. | [`area_mind.py`](intelligence/mind/area_mind.py) |  | [Call a vendor's model](world/model_plumbing/SPECS.md#call-a-vendors-model) |
| **[The Shipped Path as One Call](SPECS.md#quest-selfshipped_path)** | `quest-self:shipped_path` | Answers a message with one turn of the loop over the model and returns the turn whole, which is the path the end-to-end metric measures. | [`area_mind.py`](intelligence/mind/area_mind.py) |  | [Call a vendor's model](world/model_plumbing/SPECS.md#call-a-vendors-model), [Show Quest work and what an answer rests on](intelligence/mind/SPECS.md#quest-work-shown) |
| **[Operations over the Runner's Tools](SPECS.md#declare-what-quest-can-dooperations_over_tools)** | `declare-what-quest-can-do:operations_over_tools` | Quest's arm of the hub's Carry out a system's operations: each tool of the runner listed as one operation, and each call answered with a receipt of what became of it. | [`tool_operations.py`](body/hands/system_operations/tool_operations.py) | selected | none |

## Metrics

- **[Measure implementations on real cases](SPECS.md#metric-for-take-in-quest-requests-run-queued-tasks):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use. (leader `qar_runner`, 46 of 47 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-think-critically-about-a-request):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use. (leader `every_request_measured`, 7 of 12 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-give-each-request-the-persons-own-quest-context-gather-evidence):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use. (leader `composite`, 19 of 21 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-use-the-best-tool-of-each-category):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use. (leader `scripted_ideal`, 12 of 12 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-take-in-requests-from-anywhere):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
- **[Measure implementations on real cases](SPECS.md#metric-for-declare-what-quest-holds-and-can-do):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
- **[Measure implementations on real cases](SPECS.md#metric-for-declare-what-quest-holds):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
- **[Measure implementations on real cases](SPECS.md#metric-for-declare-what-quest-can-do):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
- **[Measure implementations on real cases](SPECS.md#metric-for-declare-what-the-person-allows):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
- **[Measure implementations on real cases](SPECS.md#metric-for-declare-where-requests-and-decisions-go):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
- **[Measure implementations on real cases](SPECS.md#metric-for-declare-what-runs-and-what-it-costs):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
- **[Measure implementations on real cases](SPECS.md#metric-for-centralize-context-across-environments):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
- **[Measure implementations on real cases](SPECS.md#metric-for-help-people-use-quest):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
- **[Measure implementations on real cases](SPECS.md#metric-for-declare-what-people-answer-and-correct):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
- **[Measure implementations on real cases](SPECS.md#metric-for-fit-the-hub-to-quest):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.

## Problems

- **[Different Science Evidence In Two Chats](SPECS.md#prob-science-search-duplicates-research-chat):** One science question can get different evidence in Quest chat than in Quest's research chat.
- **[Different Answers On Different Surfaces](SPECS.md#qp4):** The same request can get a different answer depending on the Quest surface it came from.
- **[Parts Pass While The Assistant Fails](SPECS.md#prob-assistant-not-jarvis-from-the-users-seat):** Each part of QAR can pass its own test while the assistant, as a person meets it across a day, forgets what it knows, acts unasked, claims work it did not do, or answers a vague request with a generic plan, and the person is the one who finds out.
- **[An intent carried alone](SPECS.md#prob-intent-carried-alone):** A person pursuing a transformative intention over months carries the whole of it alone: remembering what was decided, noticing what is due, doing the routine work and judging what is working.
- **[Reliable help out of everyday reach](SPECS.md#prob-reliable-help-out-of-everyday-reach):** Help reliable enough to be trusted with what a person is pursuing costs more than most people can spend every day, and help they can afford fails often enough that they stop asking.
- **[Shared intelligence kept in the product](SPECS.md#prob-shared-intelligence-kept-in-the-product):** Intelligence any product could use (how a common request is recognised, how context is chosen, how a reply is judged) is built inside one product, so improvements made elsewhere do not reach its users and its own reach nobody else.
- **[Claims that do not match the account](SPECS.md#prob-claims-that-do-not-match-the-account):** The assistant says that a person's Quest holds or changed what it does not.
- **[Requests that change nothing](SPECS.md#prob-requests-that-change-nothing):** A request to change the person's Quest can end with nothing changed, or with the change reported done when nothing was stored.
- **[Requests that miss their quest](SPECS.md#prob-requests-that-miss-their-quest):** A request lands outside the quest it belongs to, so it reads no records or continues another quest's topic.
- **[One person, many voices](SPECS.md#prob-one-person-many-voices):** The same request gets a different or unfit answer depending on the surface and the representative that took it.
- **[Acting beyond what was asked](SPECS.md#prob-acting-beyond-what-was-asked):** The assistant changes, removes or starts what the person did not ask for.
- **[Access that does not match the grant](SPECS.md#prob-access-that-does-not-match-the-grant):** The assistant reports no access to what the person was given, or reaches what they were not given.
- **[Asks that go astray](SPECS.md#prob-asks-that-go-astray):** A decision meant for one person is answered by someone else's AI, is shown from the wrong quests, or stays open for months.
- **[Spend out of sight](SPECS.md#prob-spend-out-of-sight):** Model calls use up a person's plan faster than anyone sees.
- **[Work that does not start or stops unseen](SPECS.md#prob-work-that-does-not-start-or-stops-unseen):** Background work stays queued, stalls or fails with nobody told.
- **[Answers that do not carry](SPECS.md#prob-answers-that-do-not-carry):** What a person has already answered or corrected is not there on the next run, so they are asked again or say it again, and no other product's AI learns from it.
- **[Quest's features unknown](SPECS.md#prob-quests-features-unknown):** The assistant does not know what Quest can do, so it says it cannot do what Quest can, or invents a button, and a person who does not know either has no way to find out.
- **[Context split across environments](SPECS.md#prob-context-split-across-environments):** A person's context lives in Quest, in files, in chats and in each AI session, so an AI in one environment lacks what another holds and the person pastes it across.

## Ideals

- **[Consistent Science Evidence](SPECS.md#ideal-science-through-one-search):** A science question gets the same evidence, weighed the same way, in Quest chat and in the research chat.
- **[Same Assistant Everywhere](SPECS.md#qi4):** A person gets the same assistant, with the same answer to the same request, on every Quest surface.
- **[Capable From The User's Seat](SPECS.md#ideal-jarvis-from-the-users-seat):** The assistant is judged as the person meets it across a day: one capable assistant that gets real work done in the person's own quests, asks before it does anything outward or hard to undo, and says only what it did.
- **[Present And Prompt](SPECS.md#ideal-jarvis-j01-always-there-and-fast):** The assistant answers whenever the person asks, and quickly enough that asking it is easier than doing the thing alone.
- **[Accompanied growth](SPECS.md#ideal-accompanied-growth):** A person grows furthest when what helps them grows with them: knowing more of what they intend, doing more of what they would have done, and needing less of their attention each time.
- **[Everyday dependability](SPECS.md#ideal-everyday-dependability):** Help is worth having only when a person can count on it every day without counting its cost.
- **[Focused product](SPECS.md#ideal-thin-product-layer):** A product built on shared intelligence is strongest when it holds only what is its own, because everything else then improves without it.
- **[Account stated as it is](SPECS.md#ideal-account-stated-as-it-is):** Whatever the assistant says a person's Quest holds or changed is so at that moment.
- **[Requests carried out](SPECS.md#ideal-requests-carried-out):** A request to change a person's Quest ends with that change made once, as asked, and the person told what changed.
- **[Requests in their quest](SPECS.md#ideal-requests-in-their-quest):** Each request is answered from the quest and records it belongs to.
- **[One assistant](SPECS.md#ideal-one-assistant):** A person meets the same assistant on every surface, with the same answer to the same request, in a reply that fits the surface.
- **[Exactly what was asked](SPECS.md#ideal-exactly-what-was-asked):** The assistant changes only what the person asked or allowed.
- **[Access as granted](SPECS.md#ideal-access-as-granted):** The assistant reaches what the person was granted and nothing else.
- **[Decisions with their owner](SPECS.md#ideal-decisions-with-their-owner):** Each decision reaches the person it belongs to, is answered by them and is closed.
- **[Spend within the plan](SPECS.md#ideal-spend-within-the-plan):** What the assistant spends stays within what the person's plan allows and shows as it happens.
- **[Work seen to its end](SPECS.md#ideal-work-seen-to-its-end):** Every piece of work started ends done or stopped with the reason, where the person can see it.
- **[Said once](SPECS.md#ideal-said-once):** What a person has answered or corrected is there on every later run, and every product's AI can learn from it.
- **[Knows its capability](SPECS.md#ideal-knows-its-capability):** The assistant knows what Quest can do, says so, and shows a person how to do it.
- **[Context in one place](SPECS.md#ideal-context-in-one-place):** Whichever environment an AI works in, it has the person's context from Quest, once, and nothing outside their scope.

## Where to go next

- Intent: [Quest AI Runner](../esoi/README.md)
- Down: [quest_ai_runner/body/configuration](body/configuration/README.md)
- Down: [quest_ai_runner/body/muscle_memory](body/muscle_memory/README.md)
- Down: [quest_ai_runner/consciousness/ask_declarations](consciousness/ask_declarations/README.md)
- Down: [quest_ai_runner/consciousness/intent_evolution](consciousness/intent_evolution/README.md)
- Down: [quest_ai_runner/consciousness/prioritization](consciousness/prioritization/README.md)
- Down: [quest_ai_runner/consciousness/representatives](consciousness/representatives/README.md)
- Down: [quest_ai_runner/intelligence/nervous_system](intelligence/nervous_system/README.md)
- Down: [quest_ai_runner/intelligence/proactivity](intelligence/proactivity/README.md)
- Down: [quest_ai_runner/body/internal_context/card_store](body/internal_context/card_store/README.md)
- Down: [quest_ai_runner/intelligence/critical_thinking/esoi_application](intelligence/critical_thinking/esoi_application/README.md)
- Down: [quest_ai_runner/intelligence/mind/planner](intelligence/mind/planner/README.md)
- Down: [quest_ai_runner/intelligence/mind/response_writer](intelligence/mind/response_writer/README.md)
- Down: [quest_ai_runner/intelligence/subconscious/cards_from_files](intelligence/subconscious/cards_from_files/README.md)
- Down: [quest_ai_runner/intelligence/subconscious/intuition](intelligence/subconscious/intuition/README.md)
- Down: [quest_ai_runner/intelligence/subconscious/neural_pathways](intelligence/subconscious/neural_pathways/README.md)
- Down: [quest_ai_runner/world/model_plumbing/model_tier_chooser](world/model_plumbing/model_tier_chooser/README.md)
- Down: [quest_ai_runner/world/model_plumbing/vendor_model_caller](world/model_plumbing/vendor_model_caller/README.md)
- Down: [quest_ai_runner/world/tools/delegated_agent_sessions](world/tools/delegated_agent_sessions/README.md)
- Down: [quest_ai_runner/world/tools/file_editing](world/tools/file_editing/README.md)
- Down: [quest_ai_runner/world/tools/web_search](world/tools/web_search/README.md)
- Down: [quest_ai_runner/intelligence/higher_mind/objectives/place_on_a_quest](intelligence/higher_mind/objectives/place_on_a_quest/README.md)
- Repository: [top README](../README.md)
- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)

*Generated from the CSV files in this folder by `esoi readmes`. Edit the CSV files, not this page.*
