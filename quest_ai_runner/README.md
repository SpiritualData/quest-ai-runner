# quest_ai_runner

Breadcrumb: [Top](../esoi/README.md) > quest_ai_runner

Part of [Quest AI Runner](../esoi/README.md)

## Quest Self (`quest-self`)

Hold the whole assistant to what a Quest user meets across a day, at a cost they can bear.

- Out of scope: How a request is processed. Intelligence any product could use is specified in the AI Hub of Hubs, not here.
- Delegates to: quest-intelligence, quest-world, quest-body, quest-consciousness
- Entry call: `quest_ai_runner.run("quest-self", 'What should I work on first this week?')`
- Selected implementation: Quest Self (`self`)
- Metric: none yet
- Implemented by: [`evaluation/components/act_as_the_body/__init__.py`](../evaluation/components/act_as_the_body/__init__.py), [`evaluation/components/act_as_the_body/broken/__init__.py`](../evaluation/components/act_as_the_body/broken/__init__.py), [`evaluation/components/act_as_the_body/broken/blind_replay.py`](../evaluation/components/act_as_the_body/broken/blind_replay.py), [`evaluation/components/act_as_the_body/cases.json`](../evaluation/components/act_as_the_body/cases.json), [`evaluation/components/act_as_the_body/impls/__init__.py`](../evaluation/components/act_as_the_body/impls/__init__.py), [`evaluation/components/act_as_the_body/impls/card_and_reads.py`](../evaluation/components/act_as_the_body/impls/card_and_reads.py), [`evaluation/components/act_as_the_body/interface.py`](../evaluation/components/act_as_the_body/interface.py), [`evaluation/components/act_as_the_body/score.py`](../evaluation/components/act_as_the_body/score.py) and 1181 more

### Top implementations of Quest Self

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Offline metric validity check (`reference_replies`) | 100% (331 of 331 cases) | free |  |
| 2 | Planner-only route check on the chat dataset (`planner_route`) | 94% (94 of 100 cases) | $0.0007 |  |
| 3 | Live chat on a disposable world (`dev_quest_chat`) | 80% (24 of 30 cases) | 1.2 calls |  |

The one in use is chosen at the deciding stage of the cascade (see the leaderboard), which can differ from the latest run ranked here.

3 more compared; the full list is in the results log.

**How it is scored:** Real measurement. Measure every implementation as it is truly used.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

## Quest Body (`quest-body`)

Declare what a person's Quest holds and what Quest can do, so the assistant reads and acts there as the account truly is.

- Out of scope: Which operation a request needs and which context it needs. Intelligence any product could use is specified in the AI Hub of Hubs, not here.
- Delegates to: quest-context, quest-change-executor, the-science
- Entry call: `quest_ai_runner.run("quest-body", 'quest-id')`
- Selected implementation: Quest Body (`body`)
- Metric: none yet
- Implemented by: [`quest_ai_runner/body/area_body.py`](body/area_body.py), [`quest_ai_runner/body/internal_context/quest/__init__.py`](body/internal_context/quest/__init__.py), [`quest_ai_runner/body/internal_context/quest/autopilot_seed.py`](body/internal_context/quest/autopilot_seed.py), [`quest_ai_runner/body/internal_context/quest/cached_db_adapter.py`](body/internal_context/quest/cached_db_adapter.py), [`quest_ai_runner/body/internal_context/quest/interface.py`](body/internal_context/quest/interface.py), [`quest_ai_runner/body/internal_context/quest/quest_ask_cards.py`](body/internal_context/quest/quest_ask_cards.py), [`quest_ai_runner/body/internal_context/quest/quest_retrieval_adapter.py`](body/internal_context/quest/quest_retrieval_adapter.py), [`quest_ai_runner/body/internal_context/quest/remote_copy_adapter.py`](body/internal_context/quest/remote_copy_adapter.py) and 2 more

### Top implementations of Quest Body

No implementation has a recorded result yet, so the choice is not backed by a measurement.

**How it is scored:** Real measurement. Measure every implementation as it is truly used.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

## Quest Intelligence (`quest-intelligence`)

Let every request be answered for what the person is working toward.

- Out of scope: How a request is planned, how its context is chosen and how its result is checked. Intelligence any product could use is specified in the AI Hub of Hubs, not here.
- Delegates to: quest-intents, the-subconscious, the-mind, nervous-system, critical-thinking, quest-autopilot, proactivity
- Entry call: `quest_ai_runner.run("quest-intelligence", {'request': 'what is the latest Rust version?'})`
- Selected implementation: `intelligence`
- Metric: none yet
- Implemented by: [`quest_ai_runner/intelligence/flow.py`](intelligence/flow.py), [`quest_ai_runner/intelligence/interface.py`](intelligence/interface.py)

### Top implementations of Quest Intelligence

No implementation has a recorded result yet, so the choice is not backed by a measurement.

**How it is scored:** Real measurement. Measure every implementation as it is truly used.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

## Quest World (`quest-world`)

Fence what the assistant reaches and changes for a person.

- Out of scope: Which model answers, how the web and public research are searched, and how an agent session runs. Intelligence any product could use is specified in the AI Hub of Hubs, not here.
- Delegates to: model-plumbing, the-science, the-tools
- Entry call: `quest_ai_runner.run("quest-world", 'latest Rust version')`
- Selected implementation: `world`
- Metric: none yet
- Implemented by: [`quest_ai_runner/world/flow.py`](world/flow.py), [`quest_ai_runner/world/interface.py`](world/interface.py)

### Top implementations of Quest World

No implementation has a recorded result yet, so the choice is not backed by a measurement.

**How it is scored:** Real measurement. Measure every implementation as it is truly used.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

## Quest Consciousness (`quest-consciousness`)

Make the assistant each Quest user's own: their requests taken in, the right representative acting, their decisions left to them and their aims kept moving.

- Out of scope: How a representative is resolved, how asking is decided and how feedback is learned from. Intelligence any product could use is specified in the AI Hub of Hubs, not here.
- Delegates to: quest-requests, quest-representatives, quest-decision-requests, intent-evolution, feedback-learning
- Entry call: `quest_ai_runner.run("quest-consciousness", 'team-1')`
- Selected implementation: Quest Consciousness (`consciousness`)
- Metric: none yet
- Implemented by: [`quest_ai_runner/consciousness/flow.py`](consciousness/flow.py), [`quest_ai_runner/consciousness/interface.py`](consciousness/interface.py)

### Top implementations of Quest Consciousness

No implementation has a recorded result yet, so the choice is not backed by a measurement.

**How it is scored:** Real measurement. Measure every implementation as it is truly used.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

## One level below

- [Quest Body](body/README.md) (sub-intent): Quest is the AI's body.
- [Quest Consciousness](consciousness/README.md) (sub-intent): The AI acts for each person the way that person would want.
- [Intelligence](intelligence/README.md) (sub-intent): Each request is understood against what the person is working toward.
- [Quest Self](self/README.md) (sub-intent): Each Quest user meets one whole assistant.
- [World](world/README.md) (sub-intent): What lies beyond a person's Quest reaches the AI through one measured path.
- [Feedback Learning](consciousness/feedback_learning/README.md) (solution with implementations)
- [Write Through MCP](world/tools/connected_system_operations/README.md) (solution with implementations): Carry out one named change on an external tool server, and only when an explicit allowlist permits that operation.
- [Place On A Quest](intelligence/higher_mind/objectives/place_on_a_quest/README.md) (solution with implementations): Say which of the person's quests a message, goal, note or task belongs to, or none, the same way on every surface that picks one.

## Diagram

An arrow runs from the solution that provides to the solution that builds on it; its label is what the provider outputs.

```mermaid
flowchart LR
    s0["Quest Self<br/><i>quest-self</i>"]
    s1["Quest Body<br/><i>quest-body</i>"]
    s2["Quest Intelligence<br/><i>quest-intelligence</i>"]
    s3["Quest World<br/><i>quest-world</i>"]
    s4["Quest Consciousness<br/><i>quest-consciousness</i>"]
    s1 -->|"The person's Quest as it is, each operation Quest supports with the requests it serves, and whether a statement about the account holds"| s0
    s2 -->|"The quest a request belongs to, the intent it serves, and whether work may run for it unasked"| s0
    s3 -->|"Whether the tool or write is within the person's authority, the change made exactly as asked, and text in the names the person knows"| s0
    s4 -->|"Each request taken in once and answered by the representative that fits it, and each decision that is a person's brought to that person"| s0
```

## Implementations

| Implementation | Handle | Purpose | Code | Selected |
|---|---|---|---|---|
| Per-consumer worker | `quest-self:per-consumer-worker` | Each product writes its own worker and chat backend around a model vendor's API. | no code yet |  |
| Agent framework with Quest glue | `quest-self:agent-framework-with-quest-glue` | Build the engine from a general framework (LangGraph, CrewAI, an agent SDK) and add Quest grounding, escalation and the executor as glue. | no code yet |  |
| Deep runner only | `quest-self:deep-runner-only` | Hand every task straight to a coding agent such as Claude Code with the person's material available, with no routing or answering loop in front. | no code yet |  |
| QAR as shipped, live on the subscription (today) | `quest-self:qar_live` | The orchestrator built the way production builds it, with the claude CLI backend on the cheapest tier, the real tool catalogue and the real send command, over the placeholder account. | [`orchestrator.py`](intelligence/mind/orchestrator.py) |  |
| Scripted ideal planner (offline) | `quest-self:reference_script` | The same orchestrator and tool catalogue with a planner that replays each case's ideal decisions and reply. | no code yet |  |
| Rules only, no model (floor) | `quest-self:rules_only` | No orchestrator: a few message shapes become a note, a goal or a queued task, everything else gets a fixed non-answer, and the terminal prints the fixed Queued line. | no code yet |  |
| One turn of the orchestrator over the model | `quest-self:orchestrator_turn` | The loop plans, gathers, re-plans and answers one message over the model seat, with no cards behind it, and returns the reply, how the loop ended and what ran. | [`area_mind.py`](intelligence/mind/area_mind.py) |  |
| The shipped path as one call | `quest-self:shipped_path` | Answers a message with one turn of the loop over the model and returns the turn whole, which is the path the end-to-end metric measures. | [`area_mind.py`](intelligence/mind/area_mind.py) |  |

## Metrics

- Real measurement (`metric-run-queued-tasks`): Measure every implementation as it is truly used. (leader `qar_runner`, 43 of 43 cases)
- Real measurement (`metric-think-critically`): Measure every implementation as it is truly used. (leader `every_request_measured`, 7 of 12 cases)
- Real measurement (`metric-gather-evidence`): Measure every implementation as it is truly used. (leader `composite`, 19 of 21 cases)
- Real measurement (`metric-claim-reach`): Measure every implementation as it is truly used. (leader `scripted_ideal`, 12 of 12 cases)
- Real measurement (`metric-take-in-the-world`): Measure every implementation as it is truly used.
- Real measurement (`metric-quest-operations-parity`): Measure every implementation as it is truly used.

## Problems

- Different Science Evidence In Two Chats (`prob-science-search-duplicates-research-chat`): One science question can get different evidence in Quest chat than in Quest's research chat.
- Different Answers On Different Surfaces (`QP4`): The same request can get a different answer depending on the Quest surface it came from.
- Parts Pass While The Assistant Fails (`prob-assistant-not-jarvis-from-the-users-seat`): Each part of QAR can pass its own test while the assistant, as a person meets it across a day, forgets what it knows, acts unasked, claims work it did not do, or answers a vague request with a generic plan, and the person is the one who finds out.
- An intent carried alone (`prob-intent-carried-alone`): A person pursuing a transformative intention over months carries the whole of it alone: remembering what was decided, noticing what is due, doing the routine work and judging what is working.
- Reliable help out of everyday reach (`prob-reliable-help-out-of-everyday-reach`): Help reliable enough to be trusted with what a person is pursuing costs more than most people can spend every day, and help they can afford fails often enough that they stop asking.
- Shared intelligence kept in the product (`prob-shared-intelligence-kept-in-the-product`): Intelligence any product could use (how a common request is recognised, how context is chosen, how a reply is judged) is built inside one product, so improvements made elsewhere do not reach its users and its own reach nobody else.

## Ideals

- Consistent Science Evidence (`ideal-science-through-one-search`): A science question gets the same evidence, weighed the same way, in Quest chat and in the research chat.
- Same Assistant Everywhere (`QI4`): A person gets the same assistant, with the same answer to the same request, on every Quest surface.
- Capable From The User's Seat (`ideal-jarvis-from-the-users-seat`): The assistant is judged as the person meets it across a day: one capable assistant that gets real work done in the person's own quests, asks before it does anything outward or hard to undo, and says only what it did.
- Present And Prompt (`ideal-jarvis-j01-always-there-and-fast`): The assistant answers whenever the person asks, and quickly enough that asking it is easier than doing the thing alone.
- Accompanied growth (`ideal-accompanied-growth`): A person grows furthest when what helps them grows with them: knowing more of what they intend, doing more of what they would have done, and needing less of their attention each time.
- Everyday dependability (`ideal-everyday-dependability`): Help is worth having only when a person can count on it every day without counting its cost.
- Focused product (`ideal-thin-product-layer`): A product built on shared intelligence is strongest when it holds only what is its own, because everything else then improves without it.

## Where to go next

- Intent: [Quest AI Runner](../esoi/README.md)
- Down: [quest_ai_runner/body/configuration](body/configuration/README.md)
- Down: [quest_ai_runner/body/muscle_memory](body/muscle_memory/README.md)
- Down: [quest_ai_runner/consciousness/feedback_learning](consciousness/feedback_learning/README.md)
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
- Down: [quest_ai_runner/world/tools/connected_system_operations](world/tools/connected_system_operations/README.md)
- Down: [quest_ai_runner/world/tools/delegated_agent_sessions](world/tools/delegated_agent_sessions/README.md)
- Down: [quest_ai_runner/world/tools/file_editing](world/tools/file_editing/README.md)
- Down: [quest_ai_runner/world/tools/web_search](world/tools/web_search/README.md)
- Down: [quest_ai_runner/intelligence/higher_mind/objectives/place_on_a_quest](intelligence/higher_mind/objectives/place_on_a_quest/README.md)
- Repository: [top README](../README.md)
- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)

*Generated from the CSV files in this folder by `esoi readmes`. Edit the CSV files, not this page.*
