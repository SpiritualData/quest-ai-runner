# Quest AI Runner

**Vision statement:** A Quest user's AI system continuously evolves to help the user continuously evolve towards their intents.

Breadcrumb: Top

Opportunities: Because the intelligence is the hub's and only Quest's own is kept here, what real people correct in Quest can return to the hub as cases and alternatives, and every other product on the hub gains from it. An assistant that knows a person's intents could also come to anticipate them, preparing a decision before the person thinks to ask for it.

## How the solutions fit together

Quest AI Runner applies the AI Hub of Hubs to Quest: the hub supplies the intelligence, and each solution here says what only Quest can say. Quest Body declares what a person's Quest holds and which operations Quest supports, so the hub reads and acts there as the account truly is. Quest Consciousness says who is asking, which representative serves them and which decisions are theirs, so nothing that is the person's to decide is settled without them. Quest Intelligence gives every request its place among the person's quests and says when work may run unasked. Quest World fences what the assistant may reach and change beyond the person's Quest. Quest Self holds the whole to what a person meets across a day, at a cost that a person with nothing but the app can bear, and keeps here only what is Quest's own.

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

## Running experiments

1. `exp-free-arms-read-on-current-code` Free arms read on the current code: Do the free offline arms behind delegated tasks, exact changes, data kept in scope, engine reuse and the hub checks still pass on the current code, and should their rows be recorded so 83 percent of the quick weight stops reading as unmeasured? (reevaluate 2026-11-24)
2. `exp-paraphrase-recall-in-scope` Recall that survives a paraphrase: Can conversation recall and warm-start context find the person's own earlier item when the new words are a paraphrase (mooring for dock lease, petrol for fuel) without pulling another person's item, on the free offline arms? (reevaluate 2026-11-26)
3. `exp-empty-read-answered-as-zero` An empty read is not an answer of zero: How should a turn answer when the read it planned returns nothing, so that it reads the collection itself or says what it could not read instead of answering zero or unavailable? (reevaluate 2026-11-23)

## One level below

This intent is implemented by the sub-intents and solutions below it; each shows whether it goes deeper.

- [Quest Body](../quest_ai_runner/body/README.md) (sub-intent): Quest is the AI's body.
- [Quest Consciousness](../quest_ai_runner/consciousness/README.md) (sub-intent): The AI acts for each person the way that person would want.
- [Intelligence](../quest_ai_runner/intelligence/README.md) (sub-intent): Each request is understood against what the person is working toward.
- [Quest Self](../quest_ai_runner/self/README.md) (sub-intent): Each Quest user meets one whole assistant.
- [World](../quest_ai_runner/world/README.md) (sub-intent): What lies beyond a person's Quest reaches the AI through one measured path.

## Solutions at a glance

| Solution | Handle | Entry call | Selected implementation | Metric |
|---|---|---|---|---|
| Quest Self: Judge the assistant from the person's seat by what happened in their Quest and what the reply claimed, weigh each passed request against what it cost, and keep here only what is Quest's own. | `quest-self` | `quest_ai_runner.run("quest-self", 'What should I work on first this week?')` | Quest Self (`self`) | none yet |
| Quest Body: Reach Quest through one client, declare each operation Quest supports with the requests it serves, and hold every statement about the account to the account as it is at that moment. | `quest-body` | `quest_ai_runner.run("quest-body", 'quest-id')` | Quest Body (`body`) | none yet |
| Quest Intelligence: Place each request among the person's quests, answer it from the intent it serves, and run work unasked only when the person's settings allow. | `quest-intelligence` | `quest_ai_runner.run("quest-intelligence", {'request': 'what is the latest Rust version?'})` | `intelligence` | none yet |
| Quest World: Allow only the tools and writes the person's authority covers, change a quest exactly as asked and once, and write for people in the names they know, never in machine keys. | `quest-world` | `quest_ai_runner.run("quest-world", 'latest Rust version')` | `world` | none yet |
| Quest Consciousness: Take in every request made in Quest once, hand it to the representative that fits, bring each person exactly the decisions that are theirs, and keep what they are working toward moving. | `quest-consciousness` | `quest_ai_runner.run("quest-consciousness", 'team-1')` | Quest Consciousness (`consciousness`) | none yet |

## Solutions from a library

- [The Self](https://github.com/SpiritualData/ai-hub-of-hubs-structure/esoi/README.md) (`quest-self`): One whole stands behind every response: each part takes its step in a flow written down in advance, a part that is missing is reported and never made up, and what the system says it did is what the record of the run shows. Specializes the library `hub`.
- [Body](https://github.com/SpiritualData/ai-hub-of-hubs-structure/esoi/README.md) (`quest-body`): One hub fits any system, because everything particular to a system enters as that system's own declaration: where its data lives, where its requests arrive, which integrations it depends on and which operations it practices. Specializes the library `hub`.
- [Intelligence](https://github.com/SpiritualData/ai-hub-of-hubs-structure/esoi/README.md) (`quest-intelligence`): Every request is processed with the same discipline: it is given a measure of success, shown only the information that bears on it, planned and answered, checked against its measure, and kept pointed at what matters beyond it. Specializes the library `hub`.
- [World](https://github.com/SpiritualData/ai-hub-of-hubs-structure/esoi/README.md) (`quest-world`): Whatever lies outside the system reaches the AI through one narrow interface for each kind of thing: a model, a tool, a source of public science. Specializes the library `hub`.
- [Consciousness](https://github.com/SpiritualData/ai-hub-of-hubs-structure/esoi/README.md) (`quest-consciousness`): The system stays the instrument of the people it serves: it knows who it acts for and with what authority, asks them only what they would want to be asked, orders what competes for their attention as they would, and changes for good when they correct it. Specializes the library `hub`.

## Problems and ideals

**Problems**

- Different Science Evidence In Two Chats (`prob-science-search-duplicates-research-chat`): One science question can get different evidence in Quest chat than in Quest's research chat.
- Different Answers On Different Surfaces (`QP4`): The same request can get a different answer depending on the Quest surface it came from.
- Parts Pass While The Assistant Fails (`prob-assistant-not-jarvis-from-the-users-seat`): Each part of QAR can pass its own test while the assistant, as a person meets it across a day, forgets what it knows, acts unasked, claims work it did not do, or answers a vague request with a generic plan, and the person is the one who finds out.
- An intent carried alone (`prob-intent-carried-alone`): A person pursuing a transformative intention over months carries the whole of it alone: remembering what was decided, noticing what is due, doing the routine work and judging what is working.
- Reliable help out of everyday reach (`prob-reliable-help-out-of-everyday-reach`): Help reliable enough to be trusted with what a person is pursuing costs more than most people can spend every day, and help they can afford fails often enough that they stop asking.
- Shared intelligence kept in the product (`prob-shared-intelligence-kept-in-the-product`): Intelligence any product could use (how a common request is recognised, how context is chosen, how a reply is judged) is built inside one product, so improvements made elsewhere do not reach its users and its own reach nobody else.

**Ideals**

- Consistent Science Evidence (`ideal-science-through-one-search`): A science question gets the same evidence, weighed the same way, in Quest chat and in the research chat.
- Same Assistant Everywhere (`QI4`): A person gets the same assistant, with the same answer to the same request, on every Quest surface.
- Capable From The User's Seat (`ideal-jarvis-from-the-users-seat`): The assistant is judged as the person meets it across a day: one capable assistant that gets real work done in the person's own quests, asks before it does anything outward or hard to undo, and says only what it did.
- Present And Prompt (`ideal-jarvis-j01-always-there-and-fast`): The assistant answers whenever the person asks, and quickly enough that asking it is easier than doing the thing alone.
- Accompanied growth (`ideal-accompanied-growth`): A person grows furthest when what helps them grows with them: knowing more of what they intend, doing more of what they would have done, and needing less of their attention each time.
- Everyday dependability (`ideal-everyday-dependability`): Help is worth having only when a person can count on it every day without counting its cost.
- Focused product (`ideal-thin-product-layer`): A product built on shared intelligence is strongest when it holds only what is its own, because everything else then improves without it.

## Metrics and their leaders

- Real measurement (`metric-call-a-model`): Measure every implementation as it is truly used.: leader `multi_provider`, 56 of 56 cases
- Real measurement (`metric-talk-over-a-channel`): Measure every implementation as it is truly used.: leader `openclaw_bridge`, 20 of 20 cases
- Real measurement (`metric-watch-a-run`): Measure every implementation as it is truly used.: leader `digest_probe`, 16 of 16 cases
- Real measurement (`QME7`): Measure every implementation as it is truly used.: leader `structure_library`, 13 of 17 cases
- Real measurement (`metric-know-the-world`): Measure every implementation as it is truly used.: leader `science`, 9 of 9 cases
- Real measurement (`metric-hub-of-hubs`): Measure every implementation as it is truly used.: leader `registry_scan`, 257 of 278 cases
- Real measurement (`QME9`): Measure every implementation as it is truly used.: leader `registry_scan`, 257 of 278 cases
- Real measurement (`metric-metric-earns-its-run`): Measure every implementation as it is truly used.: leader `structure_library`, 13 of 17 cases
- Real measurement (`metric-solution-coherence`): Measure every implementation as it is truly used.
- Real measurement (`metric-run-queued-tasks`): Measure every implementation as it is truly used.: leader `qar_runner`, 43 of 43 cases
- and 5 more: all 15 are in [metrics](#metrics) of the full specifications below

## Where to go next

- Sub-intent: [Quest Body](../quest_ai_runner/body/README.md): Quest is the AI's body.
- Sub-intent: [Quest Consciousness](../quest_ai_runner/consciousness/README.md): The AI acts for each person the way that person would want.
- Sub-intent: [Intelligence](../quest_ai_runner/intelligence/README.md): Each request is understood against what the person is working toward.
- Sub-intent: [Quest Self](../quest_ai_runner/self/README.md): Each Quest user meets one whole assistant.
- Sub-intent: [World](../quest_ai_runner/world/README.md): What lies beyond a person's Quest reaches the AI through one measured path.
- Repository: [top README](../README.md)
- Specifications beside the code: [quest_ai_runner](../quest_ai_runner/README.md), [evaluation/components/chat_quality/impls](../evaluation/components/chat_quality/impls/README.md), [evaluation/components/choose_a_model_tier/impls](../evaluation/components/choose_a_model_tier/impls/README.md), [evaluation/components/claim_reach/impls](../evaluation/components/claim_reach/impls/README.md), [evaluation/components/deep_run/impls](../evaluation/components/deep_run/impls/README.md), [evaluation/components/deep_runner/impls](../evaluation/components/deep_runner/impls/README.md), [evaluation/components/evolve_by_metric/impls](../evaluation/components/evolve_by_metric/impls/README.md), [evaluation/components/hand_off_a_goal/impls](../evaluation/components/hand_off_a_goal/impls/README.md), [evaluation/components/hub_of_hubs/impls](../evaluation/components/hub_of_hubs/impls/README.md), [evaluation/components/know_the_world/impls](../evaluation/components/know_the_world/impls/README.md), [evaluation/components/model_providers/impls](../evaluation/components/model_providers/impls/README.md), [evaluation/components/overseer_signals/impls](../evaluation/components/overseer_signals/impls/README.md), [evaluation/components/quest_ops/impls](../evaluation/components/quest_ops/impls/README.md), [evaluation/components/talk_over_a_channel/impls](../evaluation/components/talk_over_a_channel/impls/README.md), [evaluation/components/track_usage_and_cost/impls](../evaluation/components/track_usage_and_cost/impls/README.md), [evaluation/components/write_files/impls](../evaluation/components/write_files/impls/README.md), [evaluation/components/write_in_names/impls](../evaluation/components/write_in_names/impls/README.md), [evaluation/components/write_through_mcp/impls](../evaluation/components/write_through_mcp/impls/README.md)
- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)
- Specifications: [intent.csv](intent.csv), [metrics.csv](metrics.csv)
- This intent's solutions, problems and ideals are kept in the folders beside the code listed above; `esoi specs where ID` names the file of any specification
- Diagram page: [diagram.md](diagram.md)

---

## The full specifications

### Problems

- Different Science Evidence In Two Chats (`prob-science-search-duplicates-research-chat`): One science question can get different evidence in Quest chat than in Quest's research chat.
- Different Answers On Different Surfaces (`QP4`): The same request can get a different answer depending on the Quest surface it came from.
- Parts Pass While The Assistant Fails (`prob-assistant-not-jarvis-from-the-users-seat`): Each part of QAR can pass its own test while the assistant, as a person meets it across a day, forgets what it knows, acts unasked, claims work it did not do, or answers a vague request with a generic plan, and the person is the one who finds out.
- An intent carried alone (`prob-intent-carried-alone`): A person pursuing a transformative intention over months carries the whole of it alone: remembering what was decided, noticing what is due, doing the routine work and judging what is working.
- Reliable help out of everyday reach (`prob-reliable-help-out-of-everyday-reach`): Help reliable enough to be trusted with what a person is pursuing costs more than most people can spend every day, and help they can afford fails often enough that they stop asking.
- Shared intelligence kept in the product (`prob-shared-intelligence-kept-in-the-product`): Intelligence any product could use (how a common request is recognised, how context is chosen, how a reply is judged) is built inside one product, so improvements made elsewhere do not reach its users and its own reach nobody else.

### Ideals

- Consistent Science Evidence (`ideal-science-through-one-search`): A science question gets the same evidence, weighed the same way, in Quest chat and in the research chat.
- Same Assistant Everywhere (`QI4`): A person gets the same assistant, with the same answer to the same request, on every Quest surface.
- Capable From The User's Seat (`ideal-jarvis-from-the-users-seat`): The assistant is judged as the person meets it across a day: one capable assistant that gets real work done in the person's own quests, asks before it does anything outward or hard to undo, and says only what it did.
- Present And Prompt (`ideal-jarvis-j01-always-there-and-fast`): The assistant answers whenever the person asks, and quickly enough that asking it is easier than doing the thing alone.
- Accompanied growth (`ideal-accompanied-growth`): A person grows furthest when what helps them grows with them: knowing more of what they intend, doing more of what they would have done, and needing less of their attention each time.
- Everyday dependability (`ideal-everyday-dependability`): Help is worth having only when a person can count on it every day without counting its cost.
- Focused product (`ideal-thin-product-layer`): A product built on shared intelligence is strongest when it holds only what is its own, because everything else then improves without it.

### Solutions

| Solution | Handle | Selected | Metric |
|---|---|---|---|
| Quest Self: Judge the assistant from the person's seat by what happened in their Quest and what the reply claimed, weigh each passed request against what it cost, and keep here only what is Quest's own. | `quest-self` | Quest Self (`self`) | none yet |
| Quest Body: Reach Quest through one client, declare each operation Quest supports with the requests it serves, and hold every statement about the account to the account as it is at that moment. | `quest-body` | Quest Body (`body`) | none yet |
| Quest Intelligence: Place each request among the person's quests, answer it from the intent it serves, and run work unasked only when the person's settings allow. | `quest-intelligence` | `intelligence` | none yet |
| Quest World: Allow only the tools and writes the person's authority covers, change a quest exactly as asked and once, and write for people in the names they know, never in machine keys. | `quest-world` | `world` | none yet |
| Quest Consciousness: Take in every request made in Quest once, hand it to the representative that fits, bring each person exactly the decisions that are theirs, and keep what they are working toward moving. | `quest-consciousness` | Quest Consciousness (`consciousness`) | none yet |

### Implementations

| Implementation | Handle | Where | Sub-intent |
|---|---|---|---|
| Per-consumer worker | `quest-self:per-consumer-worker` |  |  |
| Agent framework with Quest glue | `quest-self:agent-framework-with-quest-glue` |  |  |
| Deep runner only | `quest-self:deep-runner-only` |  |  |
| QAR as shipped, live on the subscription (today) | `quest-self:qar_live` | [quest_ai_runner/intelligence/mind/orchestrator.py](../quest_ai_runner/intelligence/mind/orchestrator.py) |  |
| Scripted ideal planner (offline) | `quest-self:reference_script` |  |  |
| Rules only, no model (floor) | `quest-self:rules_only` |  |  |
| One turn of the orchestrator over the model | `quest-self:orchestrator_turn` | [quest_ai_runner/intelligence/mind/area_mind.py](../quest_ai_runner/intelligence/mind/area_mind.py) |  |
| The shipped path as one call | `quest-self:shipped_path` | [quest_ai_runner/intelligence/mind/area_mind.py](../quest_ai_runner/intelligence/mind/area_mind.py) |  |
| Live chat on a disposable world | `quest-self:dev_quest_chat` | [evaluation/components/chat_quality/impls/dev_quest_chat.py](../evaluation/components/chat_quality/impls/dev_quest_chat.py) |  |
| Offline metric validity check | `quest-self:reference_replies` | [evaluation/components/chat_quality/impls/reference_replies.py](../evaluation/components/chat_quality/impls/reference_replies.py) |  |
| Planner-only route check on the chat dataset | `quest-self:planner_route` | [evaluation/components/chat_quality/impls/planner_route.py](../evaluation/components/chat_quality/impls/planner_route.py) |  |
| Production brain, writes blocked | `quest-self:prod_qar_readonly` | [evaluation/components/chat_quality/impls/prod_qar_readonly.py](../evaluation/components/chat_quality/impls/prod_qar_readonly.py) |  |
| Production brain, bounded writes | `quest-self:prod_qar` | [evaluation/components/chat_quality/impls/prod_qar.py](../evaluation/components/chat_quality/impls/prod_qar.py) |  |
| Production Quest AI chat over HTTP | `quest-self:prod_quest_chat` | [evaluation/components/chat_quality/impls/prod_quest_chat.py](../evaluation/components/chat_quality/impls/prod_quest_chat.py) |  |
| Live selection evaluation arm | `model-tier-chooser:qar_selection` | [evaluation/components/choose_a_model_tier/impls/qar_selection.py](../evaluation/components/choose_a_model_tier/impls/qar_selection.py) |  |
| Scripted ideal decisions, no model call (offline) | `the-tools:scripted_ideal` | [evaluation/components/claim_reach/impls/scripted_ideal.py](../evaluation/components/claim_reach/impls/scripted_ideal.py) |  |
| Rules only, no model (floor) | `the-tools:rules_only` | [evaluation/components/claim_reach/impls/rules_only.py](../evaluation/components/claim_reach/impls/rules_only.py) |  |
| Goal contract rules check | `delegated-agent-sessions:goal_contract` | [evaluation/components/deep_run/impls/goal_contract.py](../evaluation/components/deep_run/impls/goal_contract.py) |  |
| Subprocess runner scenarios | `delegated-agent-sessions:subprocess_runner` | [evaluation/components/deep_runner/impls/subprocess_runner.py](../evaluation/components/deep_runner/impls/subprocess_runner.py) |  |
| Agent-protocol runner scenarios | `delegated-agent-sessions:acp_runner` | [evaluation/components/deep_runner/impls/acp_runner.py](../evaluation/components/deep_runner/impls/acp_runner.py) |  |
| Evolvable-structure library decides (live) | `system-integrity:structure_library` | [evaluation/components/evolve_by_metric/impls/structure_library.py](../evaluation/components/evolve_by_metric/impls/structure_library.py) |  |
| Keep the selection as written (floor) | `system-integrity:keep_current` | [evaluation/components/evolve_by_metric/impls/keep_current.py](../evaluation/components/evolve_by_metric/impls/keep_current.py) |  |
| Creator keeps the goal, no model call (floor, proposed) | `quest-representatives:creator_keeps_it` | [evaluation/components/hand_off_a_goal/impls/creator_keeps_it.py](../evaluation/components/hand_off_a_goal/impls/creator_keeps_it.py) |  |
| Registry read together with the code (today) | `system-integrity:registry_scan` | [evaluation/components/hub_of_hubs/impls/registry_scan.py](../evaluation/components/hub_of_hubs/impls/registry_scan.py) |  |
| Memory only, no research (floor) | `the-science:memory_only` | [evaluation/components/know_the_world/impls/memory_only.py](../evaluation/components/know_the_world/impls/memory_only.py) |  |
| Single flat provider floor | `vendor-model-caller:single_provider` | [evaluation/components/model_providers/impls/single_provider.py](../evaluation/components/model_providers/impls/single_provider.py) |  |
| No-judgement digest probe | `nervous-system:digest_probe` | [evaluation/components/overseer_signals/impls/digest_probe.py](../evaluation/components/overseer_signals/impls/digest_probe.py) |  |
| Live overseer model arm | `nervous-system:live_model` | [evaluation/components/overseer_signals/impls/live_model.py](../evaluation/components/overseer_signals/impls/live_model.py) |  |
| Direct tool-call ablation | `quest-change-executor:direct_tool_call` | [evaluation/components/quest_ops/impls/direct_tool_call.py](../evaluation/components/quest_ops/impls/direct_tool_call.py) |  |
| Fake-gateway conformance arm | `intake-sources:openclaw_bridge` | [evaluation/components/talk_over_a_channel/impls/openclaw_bridge.py](../evaluation/components/talk_over_a_channel/impls/openclaw_bridge.py) |  |
| Live usage evaluation arm | `model-plumbing:qar_usage` | [evaluation/components/track_usage_and_cost/impls/qar_usage.py](../evaluation/components/track_usage_and_cost/impls/qar_usage.py) |  |
| Scratch-tree boundary check | `file-editing:bounded_writer` | [evaluation/components/write_files/impls/bounded_writer.py](../evaluation/components/write_files/impls/bounded_writer.py) |  |
| Id and machine-header refusal | `write-in-names:readable_guard` | [evaluation/components/write_in_names/impls/readable_guard.py](../evaluation/components/write_in_names/impls/readable_guard.py) |  |
| Fake-client allowlist check | `quest-change-executor:allowlist_writer` | [evaluation/components/write_through_mcp/impls/allowlist_writer.py](../evaluation/components/write_through_mcp/impls/allowlist_writer.py) |  |
| Quest Body | `quest-body:body` | [quest_ai_runner/body/area_body.py](../quest_ai_runner/body/area_body.py) | [body](../quest_ai_runner/body/README.md) |
| Quest Consciousness | `quest-consciousness:consciousness` | [quest_ai_runner/consciousness/flow.py](../quest_ai_runner/consciousness/flow.py) | [consciousness](../quest_ai_runner/consciousness/README.md) |
| Intelligence | `quest-intelligence:intelligence` | [quest_ai_runner/intelligence/flow.py](../quest_ai_runner/intelligence/flow.py) | [intelligence](../quest_ai_runner/intelligence/README.md) |
| Quest Self | `quest-self:self` | [quest_ai_runner/self/respond.py](../quest_ai_runner/self/respond.py) | [self](../quest_ai_runner/self/README.md) |
| World | `quest-world:world` | [quest_ai_runner/world/flow.py](../quest_ai_runner/world/flow.py) | [world](../quest_ai_runner/world/README.md) |

### Experiments

- `exp-free-arms-read-on-current-code` (running, from 2026-11-16, reevaluate 2026-11-24): Do the free offline arms behind delegated tasks, exact changes, data kept in scope, engine reuse and the hub checks still pass on the current code, and should their rows be recorded so 83 percent of the quick weight stops reading as unmeasured? Held fixed: zero model calls; a row is recorded only on a clean committed tree; paid arms stay under the hold on repeated paid evaluations.
- `exp-empty-read-answered-as-zero` (running, from 2026-11-16, reevaluate 2026-11-23): How should a turn answer when the read it planned returns nothing, so that it reads the collection itself or says what it could not read instead of answering zero or unavailable? Held fixed: cheap tiers; the fix is generic, never keyed to a case.
- `exp-current-rows-on-cheap-arms` (planned, from 2026-11-16, reevaluate 2026-11-23): What do the cheap chat and end to end arms read on the current code, on the staged ladder of 3 then 10 cases, each hand-read? Held fixed: staged ladder 1, 3, 10; a call cap on every run; clean committed tree.
- `exp-ask-when-a-plan-needs-personal-facts` (planned, from 2026-11-16, reevaluate 2026-11-30): Does a small generic planner guidance make a turn ask first when a plan depends on facts the records do not hold, without over-confirming elsewhere? Held fixed: verified live on the named case and four guard cases before any commit.
- `exp-labels-for-unlabelled-core-ml-cases` (planned, from 2026-11-16, reevaluate 2026-11-30): Which class of unlabelled core ML cases gains the most from a labelled set, one class per run? Held fixed: labelled rows are confirmed by the platform owner before they count.
- `exp-sub-metrics-for-unserved-ideals` (ended, from 2026-11-16, reevaluate 2026-11-16): Which readings that are already recorded and free to read can serve as sub-metrics of the three ideals that hold 67 percent of the overall weight and have no sub-metric, so the floor can rise above one third? Held fixed: weights per ideal in the balance table; recorded rows only, nothing re-recorded to move the number.
- `exp-paraphrase-recall-in-scope` (running, from 2026-11-19, reevaluate 2026-11-26): Can conversation recall and warm-start context find the person's own earlier item when the new words are a paraphrase (mooring for dock lease, petrol for fuel) without pulling another person's item, on the free offline arms? Held fixed: no paid model call; the fix is generic, never a synonym list keyed to a case; isolation cases still pass.

### Metrics

- Real measurement (`metric-call-a-model`): Measure every implementation as it is truly used.; `esoi run model_providers --impl multi_provider`
- Real measurement (`metric-talk-over-a-channel`): Measure every implementation as it is truly used.; `esoi run talk_over_a_channel --impl openclaw_bridge`
- Real measurement (`metric-watch-a-run`): Measure every implementation as it is truly used.; `esoi run overseer_signals --impl live_model; esoi run overseer_signals --impl digest_probe`
- Real measurement (`QME7`): Measure every implementation as it is truly used.; `esoi run evolve_by_metric --impl structure_library`
- Real measurement (`metric-know-the-world`): Measure every implementation as it is truly used.; `esoi run know_the_world --impl science`
- Real measurement (`metric-hub-of-hubs`): Measure every implementation as it is truly used.; `esoi run hub_of_hubs --impl registry_scan`
- Real measurement (`QME9`): Measure every implementation as it is truly used.; `esoi run hub_of_hubs --impl registry_scan`
- Real measurement (`metric-metric-earns-its-run`): Measure every implementation as it is truly used.; `esoi run evolve_by_metric --impl structure_library`
- Real measurement (`metric-solution-coherence`): Measure every implementation as it is truly used.; `python3 -m esoi.structure.structure_check.coherence --gate`
- Real measurement (`metric-run-queued-tasks`): Measure every implementation as it is truly used.; `esoi run run_queued_tasks --impl qar_runner`
- Real measurement (`metric-think-critically`): Measure every implementation as it is truly used.; `esoi run think_critically --impl critical_thinking`
- Real measurement (`metric-gather-evidence`): Measure every implementation as it is truly used.; `esoi run retrieval --impl composite; esoi run retrieval_sources --impl files_adapter`
- Real measurement (`metric-claim-reach`): Measure every implementation as it is truly used.; `esoi run claim_reach --impl scripted_ideal`
- Real measurement (`metric-take-in-the-world`): Measure every implementation as it is truly used.; `none`
- Real measurement (`metric-quest-operations-parity`): Measure every implementation as it is truly used.; `none`


*Generated from the CSV files beside this page by `esoi readmes`. Edit the CSV files, not this page.*
