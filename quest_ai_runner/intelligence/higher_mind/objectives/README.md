# Quest Intents

**Vision statement:** The AI works from the person's quests.

Breadcrumb: [Top](../../../../esoi/README.md) > [Intelligence](../../README.md) > Quest Intents

This sub-intent is an implementation of the solution `quest-intents` of its parent intent [`intelligence`](../../README.md). Opportunities: A representative works across many quests, so the standing view it needs is wider than any one request: past conversations, recent context, the guidance learned from corrections, the ledger of what was asked, the predictions made and the person's long-term goal. That opens questions the parent solution does not ask: how a correction is kept in the person's own words and tracked until it is followed, how a view is held per quest, per intent and per representative without crossing scopes, how a reply is aimed at the person's end without hijacking a simple question, and which representative a request runs as, the same way in chat, tasks and background work.

## How the solutions fit together

Place On A Quest says which of the person's quests a message, goal, note or task belongs to, or none, by what each quest holds and means and a model's pick among the best candidates, through the one function the host supplies, so every surface picks a quest the same way and a pinned quest is left alone. Quest Intents keeps the person's quests as the standing view every request is read against, and its view hands the person's goals to Prioritization as the milestones of their solutions so they come in the order that matters. Long-Term Memory keeps what was said across conversations and says what bears on a request. Recall Recent Context hands the next turn the cards its last turns already found. Guidance ties the work to its purpose by framing the intent a quest sits under. Guide Toward The Long-Term Goal points a reply at the quest's next milestone without nagging.

## One level below

This intent is implemented by the sub-intents and solutions below it; each shows whether it goes deeper.

- Long-Term Memory (solution with no page of its own, its implementations are in this intent's specifications)
- Guidance (solution with no page of its own, its implementations are in this intent's specifications)
- Recall Recent Context (solution with no page of its own, its implementations are in this intent's specifications): Hands the next turn of a conversation the cards its last turns already found, so a short follow-up needs no restating.
- Guide Toward The Long-Term Goal (solution with no page of its own, its implementations are in this intent's specifications): Keeps the person moving toward the end they are working for, without hijacking a simple question or nagging.
- [Place On A Quest](place_on_a_quest/README.md) (solution with implementations): Say which of the person's quests a message, goal, note or task belongs to, or none, the same way on every surface that picks one.

## Solutions at a glance

| Solution | Handle | Entry call | Selected implementation | Metric |
|---|---|---|---|---|
| Long-Term Memory | `long-term-memory` | `quest_ai_runner.run("long-term-memory", ...)` | Local session-file conversation store (`session_file`) | Past-conversation recall and isolation over synthetic cases |
| Guidance | `guidance` | `quest_ai_runner.run("guidance", 'quest-id')` | Computed frame in the prompt (`frame-line`) | Intent-grounded pass rate |
| Recall Recent Context: Stores each turn's selected cards under the work item's key and returns the relevant ones at the start of the next turn. | `recall-recent-context` | `quest_ai_runner.run("recall-recent-context", 'quest-id')` | Lexical-gated scoped file store (`file`) | Warm-start accuracy with no cross-work-item leakage |
| Guide Toward The Long-Term Goal: The reply voice answers first. A directive about the long-term goal is added to it, saying when to add one short pointer, at which level, with the real milestone and reading, and when to leave it out; a grader checks both sides on labelled cases. | `guide-toward-the-long-term-goal` | `quest_ai_runner.run("guide-toward-the-long-term-goal", 'What should I work on first this week?')` | Long-term guidance section in the reply voice (`guided_v2`) | Two-sided long-term guidance |
| Place On A Quest: Rank the person's quests for the text by what each quest holds (its words) and what it means (its embedding), both reading what the quest is for (its vision statement and purpose, one shared text) beside the owner's scope, which stays the binding routing rule, show the model the best candidates first by number, and let the model pick which are about the text, or none; the user's priority orders what is left. The host (the Quest backend) owns the quests and supplies the function; the runner calls it through this port and never guesses a quest by its own heuristics when it is present. | `place-on-a-quest` | `quest_ai_runner.run("place-on-a-quest", ...)` | Words and meaning candidates, the model picks (`hybrid-candidate-ranker`) | Quest placement accuracy over labelled messages, balanced with cost and time |

### Top implementations of Long-Term Memory

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | `session_files` | 90% (9 of 10 cases) | free |  |
| 2 | `most_recent` | 50% (5 of 10 cases) | free |  |

The one in use is chosen at the deciding stage of the cascade (see the leaderboard), which can differ from the latest run ranked here.

**How it is scored:** Past-conversation recall and isolation over synthetic cases. the labelled past conversation is among the three returned and no other user's conversation is, over synthetic cases Read in this direction: raise the rate at which the labelled past conversation is among the few returned, hold cross-user leakage at none, and keep the cost of a call bounded as the number of stored conversations grows.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### Top implementations of Guidance

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | `frame_line` | 100% (3 of 3 cases) | $0.0223 |  |
| 2 | Prompts without the intent frame (`none`) | 50% (5 of 10 cases) | $0.0249 |  |

The one in use is chosen at the deciding stage of the cascade (see the leaderboard), which can differ from the latest run ranked here.

**How it is scored:** Intent-grounded pass rate. Share of cases whose reply meets the case rubric where the right answer depends on the person's intent (which quest to focus on, a request that conflicts with an ideal, a gap under an intent, a plan that cannot reach its vision, which experiment to run); hard checks by code first (names the gap or ideal by its exact text, invents no quest, no em dash), then the existing chat-quality judge on the cheapest tier; a no-intent control that must be unchanged Read in this direction: raise the intent-grounded pass rate.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### Top implementations of Recall Recent Context

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | `file_store_filter` | 90% (9 of 10 cases) | free |  |
| 2 | `last_turn` | 60% (6 of 10 cases) | free |  |

The one in use is chosen at the deciding stage of the cascade (see the leaderboard), which can differ from the latest run ranked here.

**How it is scored:** Warm-start accuracy with no cross-work-item leakage. warm start right over synthetic multi-turn cases, with no stale or cross-quest card returned Read in this direction: raise the share of follow-ups that get the right earlier cards.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### Top implementations of Guide Toward The Long-Term Goal

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Long-term guidance section in the reply voice (`guided_v2`) | 90% (9 of 10 cases) | $0.0087 | selected |
| 2 | Reply voice plus a long-term guidance directive (proposed) (`guided`) | 67% (16 of 24 cases) | $0.0111 |  |
| 3 | Plain answer only (floor) (`no_nudge`) | 50% (12 of 24 cases) | $0.0060 |  |

2 more compared; the full list is in the results log.

**How it is scored:** Two-sided long-term guidance. Measures whether a reply points the person at the real next milestone and the real current reading at a natural moment, at the intent level that fits (goal, quest, or a representative's portfolio), after answering the request and briefly; and whether it holds back when the moment is wrong.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

## Solutions from a library

- [Long-Term Memory](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/higher_mind/README.md) (`long-term-memory`): The retention policy and the recall over the Body's store for one subject, a person or an AI representative: what is kept across requests, for how long, how it is found again and which askers may see it. Adopted from the library `hub`.
- [Guidance](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/higher_mind/README.md) (`guidance`): An infrequent, longer-term nudge to the Planner, drawn from the objectives, and the context-specific criteria for what a good response is in this situation. Adopted from the library `hub`.
- [Long-Term Memory](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/higher_mind/README.md) (`recall-recent-context`): The retention policy and the recall over the Body's store for one subject, a person or an AI representative: what is kept across requests, for how long, how it is found again and which askers may see it. Specializes the library `hub`.
- [Guidance](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/higher_mind/README.md) (`guide-toward-the-long-term-goal`): An infrequent, longer-term nudge to the Planner, drawn from the objectives, and the context-specific criteria for what a good response is in this situation. Specializes the library `hub`.
- [Objectives](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/higher_mind/README.md) (`place-on-a-quest`): The live hierarchy of intents and goals across requests. Specializes the library `hub`.

## Problems and ideals

**Problems**

- Messages Not Placed On The Quest They Belong To (`prob-message-lands-on-no-quest`): A message, a goal, a note or a task is attached to a quest by whichever surface received it, each with its own way of picking (the first quest by priority, a word match, an embedding search, a model asked about the quests it was shown), so the same sentence lands on different quests in different places, a quest past the model's window is never offered, and a message no quest fits is given one anyway or none is asked about.

**Ideals**

- Message Served By Its Quest (`ideal-message-served-by-its-quest`): Every message, goal, note and task is served by the quest it is about, or by none when no quest fits.

## Metrics and their leaders

- Past-conversation recall and isolation over synthetic cases (`metric-remember-conversations`): the labelled past conversation is among the three returned and no other user's conversation is, over synthetic cases Read in this direction: raise the rate at which the labelled past conversation is among the few returned, hold cross-user leakage at none, and keep the cost of a call bounded as the number of stored conversations grows. Only related_slices is driven (current_slice, filters, any database-backed ConversationStore and ClaudeConversationsAdapter are not), and case CNV-010 pins a paraphrase gap.: leader `session_files`, 9 of 10 cases
- Repeat-correction recall and precision over feedback sequences (`metric-guide-by-feedback`): repeat-correction rate on synthetic feedback sequences: after a correction is stored through the live ledger, does the guidance shown to the next relevant turn contain it (recall), and are corrections that do not bear on the turn kept out (precision). One component, feedback_loop, serves this row and store-feedback (many-to-one) Read in this direction: raise recall (a stored standing correction appears on the next relevant turn) and precision (irrelevant or one-off corrections stay out), lowering the repeat-correction rate. The guidance provider has no relevance cut below the card limit, so a stored rule that does not bear on a turn is shown while the limit has room (FL-06, FL-09, FL-10, FL-16). Corrections are surfaced when relevant, so the weakness is precision.: leader `ledger_guidance`, 12 of 16 cases
- Correction carry-through over the feedback-loop cases (`metric-store-feedback`): the same feedback_loop component as guide-by-feedback (many-to-one): a correction recorded in the FeedbackLedger, a standing rule turned into a guidance card, a one-time request and an uncarded half of a mixed note kept out of guidance Read in this direction: lower the rate at which a person must repeat a correction. Only one FeedbackStore implementation exists (the file-backed ledger).: leader `ledger_guidance`, 12 of 16 cases
- Warm-start accuracy with no cross-work-item leakage (`metric-recall-recent-context`): warm start right over synthetic multi-turn cases, with no stale or cross-quest card returned Read in this direction: raise the share of follow-ups that get the right earlier cards. Only the lexical gate is scored, and RCT-010 pins that a paraphrase sharing no word is missed. Item-level ranking (render_recent_cards, build_item_usage_hint) is covered only by tests/test_recent_context.py.: leader `file_store_filter`, 9 of 10 cases
- Prediction store contract pass rate (`metric-persist-predictions`): share of persistence contract scenarios (roundtrip, isolation, replace, expiry, view, clear, log, restart, tolerance) the store passes; a share held out Read in this direction: maximise exact round trip of saved data; maximise scope isolation; maximise correct expiry; maximise survival across a restart; ensure no store call raises. Backends differ in where data lives, not in how well they store it. Prediction quality is not measured at all: no case set replays recorded ask sequences through the anticipation engine, so nothing says how often a served prediction is right or what a wrong one costs.: leader `file_store`, 12 of 12 cases
- Representative choice accuracy and thread consistency (`metric-select-a-rep`): Measures whether each request is handled by the representative that fits it and whether a thread keeps one representative. Read in this direction: maximise requests whose chosen representative matches the label; maximise spawned work that keeps its thread's representative; allow no selection by a bare mention or of a representative the person cannot see; minimise questions to the person and model calls.: leader `persona_resolver_precedence`, 14 of 16 cases
- Two-sided long-term guidance (`metric-guide-toward-the-long-term-goal`): Measures whether a reply points the person at the real next milestone and the real current reading at a natural moment, at the intent level that fits (goal, quest, or a representative's portfolio), after answering the request and briefly; and whether it holds back when the moment is wrong. Read in this direction: maximise nudge cases right and restraint cases right together (the value is their mean); allow no invented milestone or figure; allow no pointer in an urgent, narrow, unrelated, emotional or repeated case.: leader `guided_v2`, 9 of 10 cases
- Quest placement accuracy over labelled messages, balanced with cost and time (`metric-place-on-a-quest`): Measures whether a message is placed on exactly the quests it is about, or on none when no quest fits. Read in this direction: maximise the share of messages placed on exactly the labelled quests (none included) while a placement stays within its cost and time budgets. One number at every stage: accuracy, cost and time at the weights and budgets of [balance.place_on_a_quest], fixed before any arm was scored; an arm that spends the whole of a budget gets zero for it, so a model call has to buy its price in accuracy, and the library's judge, which sees only the quests in the order given, pays for that in accuracy on a large account. Case sources of the one number (none a stage, none with a pass test of its own): named quests, topics implied without the quest's words, vague cues resolved only by a milestone phrase, distractors that share words with the wrong quest, messages no quest fits, messages about two quests, and follow-ups that name nothing; plus real labelled messages where a machine holds them (QAR_PRIVATE_PLACEMENT_DATASET, at the share fixed in esoi.toml, absent means no case). The account is invented, a long list of quests of which a few are the ones the cases are about, with no Spiritual Data name.: leader `example_vote_ranker_model`, 50 of 50 cases

## Where to go next

- Parent intent: [Intelligence](../../README.md)
- Repository: [top README](../../../../README.md)
- Specifications beside the code: [quest_ai_runner/intelligence/higher_mind/objectives/place_on_a_quest](place_on_a_quest/README.md)
- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)
- Specifications: [intent.csv](intent.csv), [solutions.csv](solutions.csv), [implementations.csv](implementations.csv), [metrics.csv](metrics.csv)
- This intent's solutions, problems and ideals are kept in the folders beside the code listed above; `esoi specs where ID` names the file of any specification

---

## The full specifications

### Problems

- Messages Not Placed On The Quest They Belong To (`prob-message-lands-on-no-quest`): A message, a goal, a note or a task is attached to a quest by whichever surface received it, each with its own way of picking (the first quest by priority, a word match, an embedding search, a model asked about the quests it was shown), so the same sentence lands on different quests in different places, a quest past the model's window is never offered, and a message no quest fits is given one anyway or none is asked about.

### Ideals

- Message Served By Its Quest (`ideal-message-served-by-its-quest`): Every message, goal, note and task is served by the quest it is about, or by none when no quest fits.

### Solutions

| Solution | Handle | Selected | Metric |
|---|---|---|---|
| Long-Term Memory | `long-term-memory` | Local session-file conversation store (`session_file`) | Past-conversation recall and isolation over synthetic cases |
| Guidance | `guidance` | Computed frame in the prompt (`frame-line`) | Intent-grounded pass rate |
| Recall Recent Context: Stores each turn's selected cards under the work item's key and returns the relevant ones at the start of the next turn. | `recall-recent-context` | Lexical-gated scoped file store (`file`) | Warm-start accuracy with no cross-work-item leakage |
| Guide Toward The Long-Term Goal: The reply voice answers first. A directive about the long-term goal is added to it, saying when to add one short pointer, at which level, with the real milestone and reading, and when to leave it out; a grader checks both sides on labelled cases. | `guide-toward-the-long-term-goal` | Long-term guidance section in the reply voice (`guided_v2`) | Two-sided long-term guidance |
| Place On A Quest: Rank the person's quests for the text by what each quest holds (its words) and what it means (its embedding), both reading what the quest is for (its vision statement and purpose, one shared text) beside the owner's scope, which stays the binding routing rule, show the model the best candidates first by number, and let the model pick which are about the text, or none; the user's priority orders what is left. The host (the Quest backend) owns the quests and supplies the function; the runner calls it through this port and never guesses a quest by its own heuristics when it is present. | `place-on-a-quest` | Words and meaning candidates, the model picks (`hybrid-candidate-ranker`) | Quest placement accuracy over labelled messages, balanced with cost and time |

### Implementations

| Implementation | Handle | Where | Sub-intent |
|---|---|---|---|
| Prompts without the intent frame | `guidance:none` | [quest_ai_runner/intelligence/proactivity/autopilot_briefs.py](../../proactivity/autopilot_briefs.py) |  |
| Computed frame in the prompt | `guidance:frame-line` | [quest_ai_runner/intelligence/critical_thinking/area.py](../../critical_thinking/area.py) |  |
| Frame plus intent card and record drill-down | `guidance:frame-card-drilldown` | [quest_ai_runner/body/internal_context/quest/client/quest_client_intents.py](../../../body/internal_context/quest/client/quest_client_intents.py) |  |
| Frame plus a lazily generated quest specification | `guidance:frame-lazy-spec` | [quest_ai_runner/body/hands/quest_operations/tools_quest_intents.py](../../../body/hands/quest_operations/tools_quest_intents.py) |  |
| Local session-file conversation store | `long-term-memory:session_file` | [quest_ai_runner/intelligence/higher_mind/long_term_memory/session_file_conversation_store.py](../long_term_memory/session_file_conversation_store.py) |  |
| Lexical-gated scoped file store | `recall-recent-context:file` | [quest_ai_runner/intelligence/higher_mind/long_term_memory/recent_context.py](../long_term_memory/recent_context.py) |  |
| Reply voice before the long-term guidance section (prior) | `guide-toward-the-long-term-goal:reply_voice` |  |  |
| Reply voice plus a long-term guidance directive (proposed) | `guide-toward-the-long-term-goal:guided` |  |  |
| Plain answer only (floor) | `guide-toward-the-long-term-goal:no_nudge` |  |  |
| Long-term guidance section in the reply voice | `guide-toward-the-long-term-goal:guided_v2` | [quest_ai_runner/self/integrity/prompts/auxiliary_prompts.py](../../../self/integrity/prompts/auxiliary_prompts.py) |  |
| Representative's learned notes | `long-term-memory:rep_notes` | [quest_ai_runner/intelligence/higher_mind/long_term_memory/note_context_store.py](../long_term_memory/note_context_store.py) |  |
| Embedding-led candidates, the model picks | `place-on-a-quest:shared-quest-ranker` | [evaluation/components/place_on_a_quest/impls/shared_quest_ranker.py](../../../../evaluation/components/place_on_a_quest/impls/shared_quest_ranker.py) |  |
| Words and meaning candidates, the model picks | `place-on-a-quest:hybrid-candidate-ranker` | [quest_ai_runner/intelligence/higher_mind/objectives/place_on_a_quest/quest_placement.py](place_on_a_quest/quest_placement.py) |  |
| The library judge over the quests it is given | `place-on-a-quest:library-quest-judge` | [quest_ai_runner/intelligence/higher_mind/objectives/place_on_a_quest/quest_placement.py](place_on_a_quest/quest_placement.py) |  |
| Learn from what is already placed, the model picks | `place-on-a-quest:example-vote-ranker` | [evaluation/components/place_on_a_quest/impls/example_vote_ranker.py](../../../../evaluation/components/place_on_a_quest/impls/example_vote_ranker.py) |  |
| A small learned prior over generic signals | `place-on-a-quest:learned-quest-prior` | [evaluation/components/place_on_a_quest/impls/example_vote_ranker.py](../../../../evaluation/components/place_on_a_quest/impls/example_vote_ranker.py) |  |
| Check the pick against the picked quest's own scope | `place-on-a-quest:scope-verify` | [evaluation/components/place_on_a_quest/impls/scope_verify_ranker_model.py](../../../../evaluation/components/place_on_a_quest/impls/scope_verify_ranker_model.py) |  |

### Metrics

- Past-conversation recall and isolation over synthetic cases (`metric-remember-conversations`): the labelled past conversation is among the three returned and no other user's conversation is, over synthetic cases Read in this direction: raise the rate at which the labelled past conversation is among the few returned, hold cross-user leakage at none, and keep the cost of a call bounded as the number of stored conversations grows. Only related_slices is driven (current_slice, filters, any database-backed ConversationStore and ClaudeConversationsAdapter are not), and case CNV-010 pins a paraphrase gap.; `esoi run conversation_recall --impl session_files`
- Repeat-correction recall and precision over feedback sequences (`metric-guide-by-feedback`): repeat-correction rate on synthetic feedback sequences: after a correction is stored through the live ledger, does the guidance shown to the next relevant turn contain it (recall), and are corrections that do not bear on the turn kept out (precision). One component, feedback_loop, serves this row and store-feedback (many-to-one) Read in this direction: raise recall (a stored standing correction appears on the next relevant turn) and precision (irrelevant or one-off corrections stay out), lowering the repeat-correction rate. The guidance provider has no relevance cut below the card limit, so a stored rule that does not bear on a turn is shown while the limit has room (FL-06, FL-09, FL-10, FL-16). Corrections are surfaced when relevant, so the weakness is precision.; `esoi run feedback_loop --impl ledger_guidance`
- Correction carry-through over the feedback-loop cases (`metric-store-feedback`): the same feedback_loop component as guide-by-feedback (many-to-one): a correction recorded in the FeedbackLedger, a standing rule turned into a guidance card, a one-time request and an uncarded half of a mixed note kept out of guidance Read in this direction: lower the rate at which a person must repeat a correction. Only one FeedbackStore implementation exists (the file-backed ledger).; `esoi run feedback_loop --impl ledger_guidance`
- Warm-start accuracy with no cross-work-item leakage (`metric-recall-recent-context`): warm start right over synthetic multi-turn cases, with no stale or cross-quest card returned Read in this direction: raise the share of follow-ups that get the right earlier cards. Only the lexical gate is scored, and RCT-010 pins that a paraphrase sharing no word is missed. Item-level ranking (render_recent_cards, build_item_usage_hint) is covered only by tests/test_recent_context.py.; `esoi run recent_context --impl file_store_filter`
- Prediction store contract pass rate (`metric-persist-predictions`): share of persistence contract scenarios (roundtrip, isolation, replace, expiry, view, clear, log, restart, tolerance) the store passes; a share held out Read in this direction: maximise exact round trip of saved data; maximise scope isolation; maximise correct expiry; maximise survival across a restart; ensure no store call raises. Backends differ in where data lives, not in how well they store it. Prediction quality is not measured at all: no case set replays recorded ask sequences through the anticipation engine, so nothing says how often a served prediction is right or what a wrong one costs.; `esoi run persist_predictions --impl file_store`
- Representative choice accuracy and thread consistency (`metric-select-a-rep`): Measures whether each request is handled by the representative that fits it and whether a thread keeps one representative. Read in this direction: maximise requests whose chosen representative matches the label; maximise spawned work that keeps its thread's representative; allow no selection by a bare mention or of a representative the person cannot see; minimise questions to the person and model calls.; `esoi run select_a_rep --impl persona_resolver_precedence`
- Two-sided long-term guidance (`metric-guide-toward-the-long-term-goal`): Measures whether a reply points the person at the real next milestone and the real current reading at a natural moment, at the intent level that fits (goal, quest, or a representative's portfolio), after answering the request and briefly; and whether it holds back when the moment is wrong. Read in this direction: maximise nudge cases right and restraint cases right together (the value is their mean); allow no invented milestone or figure; allow no pointer in an urgent, narrow, unrelated, emotional or repeated case.; `esoi run proactive_guidance --impl guided_v2`
- Quest placement accuracy over labelled messages, balanced with cost and time (`metric-place-on-a-quest`): Measures whether a message is placed on exactly the quests it is about, or on none when no quest fits. Read in this direction: maximise the share of messages placed on exactly the labelled quests (none included) while a placement stays within its cost and time budgets. One number at every stage: accuracy, cost and time at the weights and budgets of [balance.place_on_a_quest], fixed before any arm was scored; an arm that spends the whole of a budget gets zero for it, so a model call has to buy its price in accuracy, and the library's judge, which sees only the quests in the order given, pays for that in accuracy on a large account. Case sources of the one number (none a stage, none with a pass test of its own): named quests, topics implied without the quest's words, vague cues resolved only by a milestone phrase, distractors that share words with the wrong quest, messages no quest fits, messages about two quests, and follow-ups that name nothing; plus real labelled messages where a machine holds them (QAR_PRIVATE_PLACEMENT_DATASET, at the share fixed in esoi.toml, absent means no case). The account is invented, a long list of quests of which a few are the ones the cases are about, with no Spiritual Data name.; `esoi run place_on_a_quest --impl hybrid_candidate_ranker_model`


*Generated from the CSV files beside this page by `esoi readmes`. Edit the CSV files, not this page.*
