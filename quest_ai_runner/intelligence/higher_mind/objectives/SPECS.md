# Specifications of objectives

**Quest Intents**
*Generated from the CSV files in this folder by `esoi check --write-docs` (or `esoi specs pages`). You may edit the fields below, here on GitHub or in an editor: write each field as `**Name**: text`, a list as bullets, a new specification as a `### new` heading with its fields under the kind it belongs to. A field written by a person carries `[human]` inside its bold name (generated; leave it as it is). Then run `esoi specs apply`, which writes your changes into the CSV files; `esoi check` reports a page with changes not yet applied. Lines that start with `>` are generated and are not read back.*

**Go to**: [Overview of this folder](README.md) · Parent intent: [Intelligence](../../SPECS.md#intelligence)

## Intent

### objectives

<!-- esoi-base: name=83397d88 vision_statement=85263287 implements=c4805990 opportunities=64ef7fbc uses_solution_ids=a6d1be6f artifacts=6173bb5c description=3738ba31 advantages=a0f28ac8 disadvantages=740973ac solution_coherence=e6994008 -->

**Name**: Quest Intents

**Vision statement**: The AI works from the person's quests.

**Implements**: [quest-intents](../../SPECS.md#quest-intents) (Quest Intents)

**Opportunities**: A representative works across many quests, so the standing view it needs is wider than any one request: past conversations, recent context, the guidance learned from corrections, the ledger of what was asked, the predictions made and the person's long-term goal. That opens questions the parent solution does not ask: how a correction is kept in the person's own words and tracked until it is followed, how a view is held per quest, per intent and per representative without crossing scopes, how a reply is aimed at the person's end without hijacking a simple question, and which representative a request runs as, the same way in chat, tasks and background work.

**Uses solution ids**:
- [feedback-learning](../../../consciousness/feedback_learning/SPECS.md#feedback-learning) (Feedback Learning)
- [intuition](../../subconscious/SPECS.md#intuition) (Intuition)
- [card-store](../../../body/internal_context/SPECS.md#card-store) (Card Store)
- [quest-representatives](../../../consciousness/SPECS.md#quest-representatives) (Quest Representatives)
- [prioritization](../../../consciousness/SPECS.md#prioritization) (Prioritization)

**Artifacts**:
- [quest_ai_runner/intelligence/higher_mind/objectives/area.py](area.py)

**Description**: Conversation recall, recent context, feedback guidance, predictions, reflections and quest cards are each read separately at the start of a request and prepended to the context block, fenced per quest or global; a representative's learned notes and context preferences are read with no scope; declined proposals arrive from the host's escalation history.

**Advantages**: Built; each store is measured on its own; a failure in one does not stop the others.

**Disadvantages**: No view of what an intent or the quest settled; several budgets and paths, each of which must apply the fence; the representative's notes cross quests; chat and background work read different subsets.

**Solution coherence**: Place On A Quest says which of the person's quests a message, goal, note or task belongs to, or none, by what each quest holds and means and a model's pick among the best candidates, through the one function the host supplies, so every surface picks a quest the same way and a pinned quest is left alone. Quest Intents keeps the person's quests as the standing view every request is read against, and its view hands the person's goals to Prioritization as the milestones of their solutions so they come in the order that matters. Long-Term Memory keeps what was said across conversations and says what bears on a request. Recall Recent Context hands the next turn the cards its last turns already found. Guidance ties the work to its purpose by framing the intent a quest sits under. Guide Toward The Long-Term Goal points a reply at the quest's next milestone without nagging.

> Not filled in (add a line such as `**Solution diagram**: text` to fill one): Solution diagram.

## Solutions

> **Solutions of this intent at a glance** (generated)
>
> - [long-term-memory](#long-term-memory) Chosen now: [Local session-file conversation store](#long-term-memorysession_file) (it is the one selected).
> - [guidance](#guidance) Chosen now: [Computed frame in the prompt](#guidanceframe-line) (it is the one selected and it leads the metric, 3 of 3 cases).
> - [recall-recent-context](#recall-recent-context): Stores each turn's selected cards under the work item's key and returns the relevant ones at the start of the next turn. Chosen now: [Lexical-gated scoped file store](#recall-recent-contextfile) (it is the one selected).
> - [guide-toward-the-long-term-goal](#guide-toward-the-long-term-goal): The reply voice answers first. A directive about the long-term goal is added to it, saying when to add one short pointer, at which level, with the real milestone and reading, and when to leave it out; a grader checks both sides on labelled cases. Chosen now: [Long-term guidance section in the reply voice](#guide-toward-the-long-term-goalguided_v2) (it is the one selected and it leads the metric, 9 of 10 cases).
> - [place-on-a-quest](place_on_a_quest/SPECS.md#place-on-a-quest): Rank the person's quests for the text by what each quest holds (its words) and what it means (its embedding), both reading what the quest is for (its vision statement and purpose, one shared text) beside the owner's scope, which stays the binding routing rule, show the model the best candidates first by number, and let the model pick which are about the text, or none; the user's priority orders what is left. The host (the Quest backend) owns the quests and supplies the function; the runner calls it through this port and never guesses a quest by its own heuristics when it is present. Chosen now: [Words and meaning candidates, the model picks](place_on_a_quest/SPECS.md#place-on-a-questhybrid-candidate-ranker) (it is the one selected).

### long-term-memory

<!-- esoi-base: name=56980fc7 tags=98f47878 metric_ids=22e2992a implementations=9926d4fa interface_name=c9154977 selected=5bbc793e authoritative_metric_id=22e2992a adopts=fb13802f -->

> Chosen now: [Local session-file conversation store](#long-term-memorysession_file) (it is the one selected).

**Name**: Long-Term Memory

**Description**:

**Purpose**:

**Approach**:

**Measures of success**:

**Milestones**:

**Tags**: [{"tag": "private-data", "risk_ids": []}]

**Metric ids**:
- [metric-remember-conversations](#metric-remember-conversations)

**Implementations**:
- [session_file](#long-term-memorysession_file) (Local session-file conversation store)
- [rep_notes](#long-term-memoryrep_notes) (Representative's learned notes)

**Interface name**: ConversationRemembering

**Selected**: [session_file](#long-term-memorysession_file) (Local session-file conversation store)

**Authoritative metric id**: [metric-remember-conversations](#metric-remember-conversations)

**Adopts**: @hub/long-term-memory

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations**: text`.

> Not filled in (add a line such as `**Out of scope**: text` to fill one): Out of scope, Knowledge, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Problem ids, Ideal ids, Change driver, Delegates to, Specializes.

### guidance

<!-- esoi-base: name=10af9928 metric_ids=afee16a0 implementations=56e49ff4 interface_name=3f63cfe7 selected=8fde66e8 authoritative_metric_id=afee16a0 adopts=20044dbd -->

> Chosen now: [Computed frame in the prompt](#guidanceframe-line) (it is the one selected and it leads the metric, 3 of 3 cases).

**Name**: Guidance

**Description**:

**Purpose**:

**Approach**:

**Measures of success**:

**Milestones**:

**Metric ids**:
- [metric-ground-in-intent](../../critical_thinking/SPECS.md#metric-ground-in-intent)

**Implementations**:
- [none](#guidancenone) (Prompts without the intent frame)
- [frame-line](#guidanceframe-line) (Computed frame in the prompt)
- [frame-card-drilldown](#guidanceframe-card-drilldown) (Frame plus intent card and record drill-down)
- [frame-lazy-spec](#guidanceframe-lazy-spec) (Frame plus a lazily generated quest specification)

**Interface name**: IntentGrounding

**Selected**: [frame-line](#guidanceframe-line) (Computed frame in the prompt)

**Authoritative metric id**: [metric-ground-in-intent](../../critical_thinking/SPECS.md#metric-ground-in-intent)

**Adopts**: @hub/guidance

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations**: text`.

> Not filled in (add a line such as `**Out of scope**: text` to fill one): Out of scope, Knowledge, Tags, Parameters, Inputs, Outputs, Effects, Usage notes, Application question, Problem ids, Ideal ids, Change driver, Delegates to, Specializes.

### recall-recent-context

<!-- esoi-base: name=169414f0 description=42fe8a91 purpose=730c1d80 approach=70d778f3 out_of_scope=e81de08a measures_of_success=80151db3 milestones=30e6cee5 knowledge=ea883bdb parameters=0efa9050 inputs=6cbc37d9 outputs=1f9aa5ba effects=492d52a8 usage_notes=5d7d03ba application_question=5b8db2d4 problem_ids=94d76bfd ideal_ids=4b0bb344 metric_ids=f0eae231 implementations=3b9c358f interface_name=420a243c selected=3b9c358f authoritative_metric_id=f0eae231 delegates_to=779f9cfe specializes=fb13802f milestones_sentence=af2f0952 -->

> Chosen now: [Lexical-gated scoped file store](#recall-recent-contextfile) (it is the one selected).

**Name**: Recall Recent Context

**Description**: A follow-up turn starts from the cards the last turns already found.

**Purpose**: Hands the next turn of a conversation the cards its last turns already found, so a short follow-up needs no restating.

**Approach**: Stores each turn's selected cards under the work item's key and returns the relevant ones at the start of the next turn.

**Out of scope**: Finding cards by meaning, and a follow-up that shares no words with the earlier turns it refers to.

**Measures of success**: On synthetic multi-turn cases the right earlier cards come back for a follow-up, and no stale or cross-work-item card is ever returned. Standing conditions: Keep stale and cross-work-item cards from being returned. Spend no model call.

**Milestones**:
- synthetic-multi-turn [metric=metric-recall-recent-context@tier-3]
  - **Sentence**: Every synthetic multi-turn follow-up case returns the right earlier cards, and no stale or cross-work-item card is returned.

**Knowledge**: Cards are re-selected from scratch each turn under a short budget, so a follow-up paid full cost and a timeout left a turn with nothing. Scope tags fence one work item's records from another's, while untagged legacy records stay visible. A purely lexical gate misses a paraphrase that shares no word, which is a known limit.

**Parameters**: The file store takes a root directory and caps for turns, cards, preview length, record age and items per card, with separate larger caps for the global scope. Scope keys name a conversation, a work item or the global scope.

**Inputs**: For record: scope keys, the selected cards and the user's text. For load: scope keys, then the current turn's text for filtering.

**Outputs**: Recent card records merged across scopes, narrower scope winning, deduplicated by card id, then filtered by relevance, with optional item-usage hints and rendered blocks.

**Effects**: Writes small per-scope files atomically. Both calls are best effort and never raise.

**Usage notes**: Record after each turn that selected cards and load at the start of the next. Always pass the work item's key so the fence applies, and treat the result as a warm fallback beside, not instead of, normal retrieval.

**Application question**: Where should recent turns be remembered, and how many turns and cards should carry into your next message?

**Problem ids**:
- [prob-private-data-crosses-scope](../../../body/internal_context/SPECS.md#prob-private-data-crosses-scope) (Private Data Crossing Scope)

**Ideal ids**:
- [ideal-contained-scope](../../../body/internal_context/SPECS.md#ideal-contained-scope) (Contained Scope)

**Metric ids**:
- [metric-recall-recent-context](#metric-recall-recent-context)

**Implementations**:
- [file](#recall-recent-contextfile) (Lexical-gated scoped file store)

**Interface name**: RecentContextStore

**Selected**: [file](#recall-recent-contextfile) (Lexical-gated scoped file store)

**Authoritative metric id**: [metric-recall-recent-context](#metric-recall-recent-context)

**Delegates to**:
- [long-term-memory](#long-term-memory) (Long-Term Memory)
- [context-retriever](../../subconscious/context_retriever/SPECS.md#context-retriever) (Context Retriever)

**Specializes**: @hub/long-term-memory

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations**: text`.

> Not filled in (add a line such as `**Tags**: text` to fill one): Tags, Change driver, Adopts.

### guide-toward-the-long-term-goal

<!-- esoi-base: name=c2c44f17 description=0089c95d purpose=d045581d approach=d0698a67 out_of_scope=b8c132b2 measures_of_success=19acff6b milestones=6612ca6c knowledge=c38cce30 parameters=d983b169 inputs=cac0835c outputs=2502c515 effects=7f06bf81 usage_notes=5ae00178 application_question=e09d4093 problem_ids=29cf9f9b ideal_ids=da3d8476 metric_ids=f25ab502 implementations=8be0c17c interface_name=b20ef487 selected=6d20c1d9 authoritative_metric_id=f25ab502 delegates_to=8473e326 specializes=20044dbd milestones_sentence=f131d976 -->

> Chosen now: [Long-term guidance section in the reply voice](#guide-toward-the-long-term-goalguided_v2) (it is the one selected and it leads the metric, 9 of 10 cases).

**Name**: Guide Toward The Long-Term Goal

**Description**: A reply points the person toward their quest's next step without nagging.

**Purpose**: Keeps the person moving toward the end they are working for, without hijacking a simple question or nagging.

**Approach**: The reply voice answers first. A directive about the long-term goal is added to it, saying when to add one short pointer, at which level, with the real milestone and reading, and when to leave it out; a grader checks both sides on labelled cases.

**Out of scope**: Choosing the milestone or the metric (the quest and its intent hold them), creating or linking intents (only a person does), the representative's standing view (quest-intents holds it) and correcting a repeated mistake (guide-by-feedback does that).

**Measures of success**: Nudge cases right and restraint cases right rise together, per intent level. Standing conditions: Never invent a milestone, date or figure. Answer the request first. Add no model call before the reply.

**Milestones**:
- two-sided-metric
  - **Sentence**: The two-sided metric has a case set and a recorded result for the floor, the current reply voice and the guided arm.
- guided-arm-beats
  - **Sentence**: The guided arm beats the current reply voice on the two-sided value, with no invented figure and no more awkward restraint cases.

**Knowledge**: Proposed 2026-10-29 from the 2026-10-27 accountability meeting transcript (spiritual_data_funding/human_context/meetings/transcripts/2026-10-27-accountability-meeting-1JByS08XMyrA7HJk5rVpRQaRJqG29wMyzUk9QfHMba8k.txt, 49:15 to 50:27) and the 2026-10-28 excerpt (hierarchy of intents, 24:44 to 25:50). The direction: the assistant should generally encourage the person to move forward on the long-term goal, thinking in ESOI terms, aware of the next target milestone and the current metric, at whatever intent level makes sense for the context, and the metric must also catch awkward use of it.

**Parameters**: The directive text, the word limit of the reply and the model tier.

**Inputs**: The quest, its next milestone and metric reading, the intent hierarchy it sits under (or, for a representative, its assigned quests), the conversation so far, and the message.

**Outputs**: The reply, with or without one short pointer.

**Effects**: None beyond the reply text; no added call.

**Usage notes**: Selected: guided_v2 (the LONG_TERM_GUIDANCE section of REPLY_VOICE_SYSTEM). reply_voice is the reply voice before it, guided the first candidate directive, no_nudge the floor.

**Application question**: What long-term goal are you working toward, and how short should the reminder of it be?

**Problem ids**:
- [prob-long-term-goal-goes-quiet](../../../consciousness/SPECS.md#prob-long-term-goal-goes-quiet) (Long-Term Goal Goes Quiet)

**Ideal ids**:
- [ideal-moves-me-forward](../../../consciousness/SPECS.md#ideal-moves-me-forward) (Moves Me Forward Without Nagging)

**Metric ids**:
- [metric-guide-toward-the-long-term-goal](#metric-guide-toward-the-long-term-goal)

**Implementations**:
- [reply_voice](#guide-toward-the-long-term-goalreply_voice) (Reply voice before the long-term guidance section (prior))
- [guided](#guide-toward-the-long-term-goalguided) (Reply voice plus a long-term guidance directive (proposed))
- [no_nudge](#guide-toward-the-long-term-goalno_nudge) (Plain answer only (floor))
- [guided_v2](#guide-toward-the-long-term-goalguided_v2) (Long-term guidance section in the reply voice)

**Interface name**: LongTermGuiding

**Selected**: [guided_v2](#guide-toward-the-long-term-goalguided_v2) (Long-term guidance section in the reply voice)

**Authoritative metric id**: [metric-guide-toward-the-long-term-goal](#metric-guide-toward-the-long-term-goal)

**Delegates to**:
- [quest-intents](../../SPECS.md#quest-intents) (Quest Intents)
- [guide-by-feedback](../../../consciousness/SPECS.md#guide-by-feedback) (Guide By Feedback)

**Specializes**: @hub/guidance

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations**: text`.

> Not filled in (add a line such as `**Tags**: text` to fill one): Tags, Change driver, Adopts.

## Implementations

### guidance:none

<!-- esoi-base: solution_id=f8aac527 name=4e3866e5 description=66472f99 advantages=82494299 disadvantages=62ddf758 artifacts=1d2e7cc3 -->

**Solution id**: [guidance](#guidance) (Guidance)

**Name**: Prompts without the intent frame

**Description**: Quest-scoped prompts carry the quest alone: its outcome, current state and preferences, with no mention of the intent it serves.

**Advantages**: Zero added tokens and nothing to go wrong. Selected because: Nothing is measured yet: the frame ships behind no switch because it costs nothing for people without intents, and the no-frame arm stays selected until the metric decides

**Disadvantages**: Choices and judgments ignore the person's top intents, and gaps under an intent go unnoticed.

**Artifacts**:
- [quest_ai_runner/intelligence/proactivity/autopilot_briefs.py](../../proactivity/autopilot_briefs.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### guidance:frame-line

<!-- esoi-base: solution_id=f8aac527 name=c070ebe5 description=8e6a4a2d advantages=6bc066bf disadvantages=9af9c9e2 artifacts=840b4ae4 uses_solution_ids=1921b6cc -->

**Solution id**: [guidance](#guidance) (Guidance)

**Name**: Computed frame in the prompt

**Description**: The server computes a short frame from stored ids and the autopilot brief, the chat quest facts and the quest card carry it; no model call.

**Advantages**: Cheap, deterministic, and empty for people without intents.

**Disadvantages**: Gives the model only names and links; it cannot answer detailed questions about the specification without a drill-down.

**Artifacts**:
- [quest_ai_runner/intelligence/critical_thinking/area.py](../../critical_thinking/area.py)

**Uses solution ids**:
- [quest-body](../../../SPECS.md#quest-body) (Quest Body)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent.

### guidance:frame-card-drilldown

<!-- esoi-base: solution_id=f8aac527 name=27c5d4c2 description=d2b3795d advantages=be97b197 disadvantages=06d1f4ca artifacts=e2cf2014 -->

**Solution id**: [guidance](#guidance) (Guidance)

**Name**: Frame plus intent card and record drill-down

**Description**: The frame, one context card per top intent chosen by relevance, and a get_spec read that returns the best-matching records for a question.

**Advantages**: Answers questions about the specification by meaning and pays tokens only for what a turn uses.

**Disadvantages**: More moving parts; the card must be kept in step with the intent and the drill-down must rank records well.

**Artifacts**:
- [quest_ai_runner/body/internal_context/quest/client/quest_client_intents.py](../../../body/internal_context/quest/client/quest_client_intents.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### guidance:frame-lazy-spec

<!-- esoi-base: solution_id=f8aac527 name=f2df23b6 description=638b24b2 advantages=0ee3f902 disadvantages=752e9e0f artifacts=e70fd665 -->

**Solution id**: [guidance](#guidance) (Guidance)

**Name**: Frame plus a lazily generated quest specification

**Description**: The frame plus one model-written specification of a ready quest, generated the first time an AI consumer needs it, reachable through the drill-down.

**Advantages**: Adds what the quest's own fields cannot say: dimension ideals, links and sufficiency gaps.

**Disadvantages**: One model call per used quest and a risk of restating fields the quest already holds.

**Artifacts**:
- [quest_ai_runner/body/hands/quest_operations/tools_quest_intents.py](../../../body/hands/quest_operations/tools_quest_intents.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### long-term-memory:session_file

<!-- esoi-base: solution_id=1a53ed01 name=42bc7517 description=8d032d14 advantages=b8b27103 disadvantages=4f8194bb artifacts=09a330b6 -->

**Solution id**: [long-term-memory](#long-term-memory) (Long-Term Memory)

**Name**: Local session-file conversation store

**Description**: Reads local Claude session files and answers related-conversation queries in two stages: a cached per-file digest ranks every file by term relevance with a small recency boost and a recency floor, then only a capped shortlist is fully parsed, scope-filtered and sampled into slices. Parsed conversations sit in a small least-recently-used cache validated by modification time and size.

**Advantages**: Needs no database or network, scales its cost with a fixed cap rather than history size, and keeps old but relevant conversations reachable. Degrades to relevance-only when a filter matches nothing and says so. Selected because: RunnerConfig.conversation_store

**Disadvantages**: Term-based ranking cannot bridge a paraphrase that shares no words with the old thread. Only files on one host are visible, and only the related-slices path is exercised by the evaluation, not the current-slice path or other backends.

**Artifacts**:
- [quest_ai_runner/intelligence/higher_mind/long_term_memory/session_file_conversation_store.py](../long_term_memory/session_file_conversation_store.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### recall-recent-context:file

<!-- esoi-base: solution_id=c2d6d48f name=08729ab3 description=e4857223 advantages=6a87802c disadvantages=e05f5046 artifacts=287d25de -->

**Solution id**: [recall-recent-context](#recall-recent-context) (Recall Recent Context)

**Name**: Lexical-gated scoped file store

**Description**: Keeps one small JSON file per scope (conversation, work item, global), merges them with the narrowest scope winning, drops records whose scope tags do not match the requested work item, and passes only cards that clear a no-model lexical overlap gate weighted by scope and recency. The immediately previous turn's conversation cards pass automatically on a follow-up.

**Advantages**: Costs no model call and no network, survives restarts, fences work items from each other, and degrades quietly when a file is bad. Selected because: fixed in code

**Disadvantages**: The gate is lexical, so a paraphrase sharing no word is missed. It is single-host and file based, and item-level ranking is covered only by unit tests, not by the metric.

**Artifacts**:
- [quest_ai_runner/intelligence/higher_mind/long_term_memory/recent_context.py](../long_term_memory/recent_context.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### guide-toward-the-long-term-goal:reply_voice

<!-- esoi-base: solution_id=8876dfda name=6dd8efb0 description=c0ef48d8 advantages=c864f864 disadvantages=d4b8bdd4 -->

**Solution id**: [guide-toward-the-long-term-goal](#guide-toward-the-long-term-goal) (Guide Toward The Long-Term Goal)

**Name**: Reply voice before the long-term guidance section (prior)

**Description**: The reply voice (answer first, then be proactive only where it is worth the person's time) with no long-term guidance section, handed the quest, its milestone and its metric reading.

**Advantages**: Built; no extra text in the prompt.

**Disadvantages**: Nothing tells it to name the next milestone, so it nudges rarely or vaguely.

> Not filled in (add a line such as `**Artifacts**: text` to fill one): Artifacts, Sub intent, Uses solution ids.

### guide-toward-the-long-term-goal:guided

<!-- esoi-base: solution_id=8876dfda name=5573a846 description=4cc5aa79 advantages=6be4503b disadvantages=aabbe437 -->

**Solution id**: [guide-toward-the-long-term-goal](#guide-toward-the-long-term-goal) (Guide Toward The Long-Term Goal)

**Name**: Reply voice plus a long-term guidance directive (proposed)

**Description**: Proposed. The reply voice plus one directive: after the answer, at a natural moment, one short sentence toward the next milestone and current reading at the level that fits; none when urgent, narrow, unrelated, emotional or already raised.

**Advantages**: Targets the behaviour directly with no added call.

**Disadvantages**: A longer prompt; the restraint half depends on the model following the exclusions; not shipped.

> Not filled in (add a line such as `**Artifacts**: text` to fill one): Artifacts, Sub intent, Uses solution ids.

### guide-toward-the-long-term-goal:no_nudge

<!-- esoi-base: solution_id=8876dfda name=94f0b726 description=6adf4df4 advantages=f73390a6 disadvantages=16b3da28 -->

**Solution id**: [guide-toward-the-long-term-goal](#guide-toward-the-long-term-goal) (Guide Toward The Long-Term Goal)

**Name**: Plain answer only (floor)

**Description**: The reply is the answer to the request and nothing about the long-term goal; no reply model call.

**Advantages**: Never awkward; no cost.

**Disadvantages**: Never moves the person toward their goal.

> Not filled in (add a line such as `**Artifacts**: text` to fill one): Artifacts, Sub intent, Uses solution ids.

### guide-toward-the-long-term-goal:guided_v2

<!-- esoi-base: solution_id=8876dfda name=b3690f4b description=2e8d745d advantages=b481cd78 disadvantages=978efeac artifacts=1aba8a74 -->

**Solution id**: [guide-toward-the-long-term-goal](#guide-toward-the-long-term-goal) (Guide Toward The Long-Term Goal)

**Name**: Long-term guidance section in the reply voice

**Description**: The shipped reply voice carries a LONG_TERM_GUIDANCE section: decide first when the answer stands alone (urgent, upset, narrow, unrelated, already raised), otherwise answer fully and end with exactly one sentence naming the next target and its current reading at the goal, quest or portfolio level the context holds.

**Advantages**: No added call; measured on the proactive_guidance cases after the directive was rewritten from the first candidate's failures.

**Disadvantages**: A longer prompt on every reply; tuned on the same cases it is measured on, so a fresh set may score lower; results moved between runs of the same text; the model sometimes addresses the person by a name the context does not hold.

**Artifacts**:
- [quest_ai_runner/self/integrity/prompts/auxiliary_prompts.py](../../../self/integrity/prompts/auxiliary_prompts.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

### long-term-memory:rep_notes

<!-- esoi-base: solution_id=1a53ed01 name=589f79c2 description=ff74c99e advantages=fab1daaa disadvantages=acbb1706 artifacts=fd073e93 uses_solution_ids=f8329db9 -->

**Solution id**: [long-term-memory](#long-term-memory) (Long-Term Memory)

**Name**: Representative's learned notes

**Description**: Keeps each AI representative's learned corrections from its profile as cards in that representative's own folder and recalls the ones that share words with the request, so a correction follows the representative into every request it takes, whatever the person or project.

**Advantages**: Per representative, standard library only, no model call; a person-less character keeps its corrections the same way as one that stands for a person.

**Disadvantages**: Notes carry no scope tags, so a correction learned in one quest reaches every quest the representative works on, and matching is by words, not meaning. Its own task history is not here: Quest recalls that through the hub's Long-Term Memory.

**Artifacts**:
- [quest_ai_runner/intelligence/higher_mind/long_term_memory/note_context_store.py](../long_term_memory/note_context_store.py)

**Uses solution ids**:
- [feedback-learning](../../../consciousness/feedback_learning/SPECS.md#feedback-learning) (Feedback Learning)
- [quest-representatives](../../../consciousness/SPECS.md#quest-representatives) (Quest Representatives)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent.

## Metrics

### metric-remember-conversations

<!-- esoi-base: record=fbbef4c1 cascading_conditionals=2b4e5f28 cascading_conditionals_when=17108882 solution_ids=1a53ed01 measuring_solution_ids=d1df679e parameters=7f8c4146 command=40b0ded6 parent_metric_ids=580ab68f -->

**Record**: The pass rate, passed cases out of cases run, of each implementation on the same cases, with the recorded cost as the tie-break; each run is one row of the results file pinned to the commit and the cases hash, and the leaderboard compares rows only when the hash matches. Cannot see: Only related_slices is driven (current_slice, filters, any database-backed ConversationStore and ClaudeConversationsAdapter are not), and case CNV-010 pins a paraphrase gap.

**Cascading conditionals**:
- idea [kind=idea | scale=default | tier=1]
  - **When**: a new alternative is described: rate its description on the five questions of the scale before it is built
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When**: the session_files offline arm of conversation_recall runs the whole case set with no model call
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When**: a single real case runs end to end and is hand-read: esoi run conversation_recall --impl session_files --only CNV-001 --max-calls 0

**Solution ids**:
- [long-term-memory](#long-term-memory) (Long-Term Memory)

**Measuring solution ids**:
- [measurement-harness](../../../self/measuring_methods/SPECS.md#measurement-harness)
- [reference-set-check](../../../self/measuring_methods/SPECS.md#reference-set-check)
- [resource-metering](../../../self/measuring_methods/SPECS.md#resource-metering)

**Parameters**: {"measurement-harness": "Synthetic cases of past conversations. A case passes when the labelled past conversation is among the three returned and no other user's conversation is. Better means: raise the rate at which the labelled past conversation is among the few returned, hold cross-user leakage at none, and keep the cost of a call bounded as the number of stored conversations grows. The leaderboard compares rows only when the cases hash matches.", "reference-set-check": "Each case needs the one labelled past conversation; any other user's conversation is forbidden (leakage must be none); the cap is three conversations returned.", "resource-metering": "No bound is set; the recorded cost breaks ties between equal pass rates. The cost of a call must stay bounded as the number of stored conversations grows."}

**Command**: esoi run conversation_recall --impl session_files

**Parent metric ids**:
- [metric-hold-the-long-view](../../SPECS.md#metric-hold-the-long-view)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Name**: text` to fill one): Name, Purpose, Limitations, Expiration, Ideal ids.

### metric-guide-by-feedback

<!-- esoi-base: record=e0fc3d9c cascading_conditionals=4a64665a cascading_conditionals_when=7c82420a solution_ids=b8dcd592 measuring_solution_ids=d1df679e parameters=c5392268 command=2e7bb323 parent_metric_ids=580ab68f -->

**Record**: The pass rate, passed cases out of cases run, of each implementation on the same cases, with the recorded cost as the tie-break; each run is one row of the results file pinned to the commit and the cases hash, and the leaderboard compares rows only when the hash matches. Cannot see: The guidance provider has no relevance cut below the card limit, so a stored rule that does not bear on a turn is shown while the limit has room (FL-06, FL-09, FL-10, FL-16).

**Cascading conditionals**:
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When**: the ledger_guidance offline arm of feedback_loop runs the whole case set with no model call

**Solution ids**:
- [guide-by-feedback](../../../consciousness/SPECS.md#guide-by-feedback) (Guide By Feedback)

**Measuring solution ids**:
- [measurement-harness](../../../self/measuring_methods/SPECS.md#measurement-harness)
- [reference-set-check](../../../self/measuring_methods/SPECS.md#reference-set-check)
- [resource-metering](../../../self/measuring_methods/SPECS.md#resource-metering)

**Parameters**: {"measurement-harness": "Repeat-correction rate on synthetic feedback sequences: after a correction is stored through the live ledger, a case passes when the guidance shown to the next relevant turn contains it (recall) and corrections that do not bear on the turn are kept out (precision). One component, feedback_loop, serves this row and store-feedback (many-to-one). Better means: raise recall (a stored standing correction appears on the next relevant turn) and precision (irrelevant or one-off corrections stay out), lowering the repeat-correction rate. Known weakness: corrections are surfaced when relevant, so the weakness is precision. The leaderboard compares rows only when the cases hash matches.", "reference-set-check": "Each case needs the stored standing correction among the guidance cards shown; a correction that does not bear on the turn is forbidden; the guidance takes up to the card limit.", "resource-metering": "No bound is set; the recorded cost breaks ties between equal pass rates."}

**Command**: esoi run feedback_loop --impl ledger_guidance

**Parent metric ids**:
- [metric-hold-the-long-view](../../SPECS.md#metric-hold-the-long-view)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Name**: text` to fill one): Name, Purpose, Limitations, Expiration, Ideal ids.

### metric-store-feedback

<!-- esoi-base: record=fec5603e cascading_conditionals=4a64665a cascading_conditionals_when=7c82420a solution_ids=8b266870 measuring_solution_ids=d1df679e parameters=5f14a7f9 command=2e7bb323 parent_metric_ids=580ab68f -->

**Record**: The pass rate, passed cases out of cases run, of each implementation on the same cases, with the recorded cost as the tie-break; each run is one row of the results file pinned to the commit and the cases hash, and the leaderboard compares rows only when the hash matches. Cannot see: Its misses are guidance-selection precision, not storage; fidelity of the stored words is pinned by tests/test_feedback_ledger*.py.

**Cascading conditionals**:
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When**: the ledger_guidance offline arm of feedback_loop runs the whole case set with no model call

**Solution ids**:
- [feedback-learning](../../../consciousness/feedback_learning/SPECS.md#feedback-learning) (Feedback Learning)

**Measuring solution ids**:
- [measurement-harness](../../../self/measuring_methods/SPECS.md#measurement-harness)
- [reference-set-check](../../../self/measuring_methods/SPECS.md#reference-set-check)
- [resource-metering](../../../self/measuring_methods/SPECS.md#resource-metering)

**Parameters**: {"measurement-harness": "The same feedback_loop component as guide-by-feedback (many-to-one). A case passes when a correction recorded in the FeedbackLedger is handled correctly: a standing rule is turned into a guidance card, while a one-time request and an uncarded half of a mixed note are kept out of guidance. Better means: lower the rate at which a person must repeat a correction. Only one FeedbackStore implementation exists (the file-backed ledger). The leaderboard compares rows only when the cases hash matches.", "reference-set-check": "Each case needs the standing rule as a guidance card; a one-time request and the uncarded half of a mixed note are forbidden in guidance.", "resource-metering": "No bound is set; the recorded cost breaks ties between equal pass rates."}

**Command**: esoi run feedback_loop --impl ledger_guidance

**Parent metric ids**:
- [metric-hold-the-long-view](../../SPECS.md#metric-hold-the-long-view)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Name**: text` to fill one): Name, Purpose, Limitations, Expiration, Ideal ids.

### metric-recall-recent-context

<!-- esoi-base: record=9a8bfa35 cascading_conditionals=2b4e5f28 cascading_conditionals_when=55e500de solution_ids=c2d6d48f measuring_solution_ids=d1df679e parameters=3cf4cf66 command=9414a949 parent_metric_ids=580ab68f -->

**Record**: The pass rate, passed cases out of cases run, of each implementation on the same cases, with the recorded cost as the tie-break; each run is one row of the results file pinned to the commit and the cases hash, and the leaderboard compares rows only when the hash matches. Cannot see: Only the lexical gate is scored, and RCT-010 pins that a paraphrase sharing no word is missed. Item-level ranking (render_recent_cards, build_item_usage_hint) is covered only by tests/test_recent_context.py.

**Cascading conditionals**:
- idea [kind=idea | scale=default | tier=1]
  - **When**: a new alternative is described: rate its description on the five questions of the scale before it is built
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When**: the file_store_filter offline arm of recent_context runs the whole case set with no model call
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When**: a single real case runs end to end and is hand-read: esoi run recent_context --impl file_store_filter --only RCT-001 --max-calls 0

**Solution ids**:
- [recall-recent-context](#recall-recent-context) (Recall Recent Context)

**Measuring solution ids**:
- [measurement-harness](../../../self/measuring_methods/SPECS.md#measurement-harness)
- [reference-set-check](../../../self/measuring_methods/SPECS.md#reference-set-check)
- [resource-metering](../../../self/measuring_methods/SPECS.md#resource-metering)

**Parameters**: {"measurement-harness": "Synthetic multi-turn cases of warm start. A case passes when the follow-up gets the right earlier cards, with no stale or cross-quest card returned. Better means: raise the share of follow-ups that get the right earlier cards. The leaderboard compares rows only when the cases hash matches.", "reference-set-check": "Each case needs the right earlier cards for the follow-up; any stale card or card from another quest is forbidden.", "resource-metering": "No bound is set; the recorded cost breaks ties between equal pass rates."}

**Command**: esoi run recent_context --impl file_store_filter

**Parent metric ids**:
- [metric-hold-the-long-view](../../SPECS.md#metric-hold-the-long-view)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Name**: text` to fill one): Name, Purpose, Limitations, Expiration, Ideal ids.

### metric-persist-predictions

<!-- esoi-base: record=fd9549b6 cascading_conditionals=2b4e5f28 cascading_conditionals_when=635c68b8 solution_ids=207dcab2 measuring_solution_ids=ef3edf3e parameters=c8f7a54d command=44322df9 parent_metric_ids=580ab68f -->

**Record**: The pass rate, passed cases out of cases run, of the live implementation on the rule's cases, recorded as a row of the results file pinned to the commit and the cases hash; a rule holds or does not, so the implementations are never ranked and a deliberately broken baseline must fail the same cases. Cannot see: Prediction quality is not measured at all: no case set replays recorded ask sequences through the anticipation engine, so nothing says how often a served prediction is right or what a wrong one costs.

**Cascading conditionals**:
- idea [kind=idea | scale=default | tier=1]
  - **When**: a new alternative is described: rate its description on the five questions of the scale before it is built
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When**: the file_store offline arm of persist_predictions runs the whole case set with no model call
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When**: a single real case runs end to end and is hand-read: esoi run persist_predictions --impl file_store --only PRD-001 --max-calls 0

**Solution ids**:
- [intuition](../../subconscious/SPECS.md#intuition) (Intuition)

**Measuring solution ids**:
- [measurement-harness](../../../self/measuring_methods/SPECS.md#measurement-harness)
- [scripted-check](../../../self/measuring_methods/SPECS.md#scripted-check)

**Parameters**: {"measurement-harness": "Persistence contract scenarios (roundtrip, isolation, replace, expiry, view, clear, log, restart, tolerance), a share held out. A scenario passes when the store keeps the contract. Better means: maximise exact round trip of saved data; maximise scope isolation; maximise correct expiry; maximise survival across a restart; ensure no store call raises. Backends differ in where data lives, not in how well they store it. A rule holds or does not: the implementations are never ranked, and a deliberately broken baseline must fail the same cases.", "scripted-check": "The promises are the storage contract: saved data comes back exactly, scopes stay isolated, entries expire when due, data survives a restart and no store call raises. A broken promise would lose, leak or serve stale predictions."}

**Command**: esoi run persist_predictions --impl file_store

**Parent metric ids**:
- [metric-hold-the-long-view](../../SPECS.md#metric-hold-the-long-view)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Name**: text` to fill one): Name, Purpose, Limitations, Expiration, Ideal ids.

### metric-select-a-rep

<!-- esoi-base: record=2c0bdac9 cascading_conditionals=4a64665a cascading_conditionals_when=4134327b solution_ids=6f1a4603 measuring_solution_ids=df7138e5 parameters=4e5c3de4 ideal_ids=b9e46a1b command=5e226ea2 parent_metric_ids=580ab68f -->

**Record**: Per implementation on the same labelled requests: the share matching the label, the share of spawned work keeping its thread's representative, selections by bare mention or of a hidden representative, questions asked, and model calls per choice; one row per run pinned to the commit and the cases hash. Cannot see: Not built: no case set, arm or command exists yet. The label of the right representative is the case author's judgment of fit; it cannot see whether the person would have preferred another; the host's chat classifier runs in the host, so its arm needs the host.

**Cascading conditionals**:
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When**: the persona_resolver_precedence offline arm of select_a_rep runs the whole case set with no model call

**Solution ids**:
- [quest-representatives](../../../consciousness/SPECS.md#quest-representatives) (Quest Representatives)

**Measuring solution ids**:
- [measurement-harness](../../../self/measuring_methods/SPECS.md#measurement-harness)
- [labelled-answer-check](../../../self/measuring_methods/SPECS.md#labelled-answer-check)
- [resource-metering](../../../self/measuring_methods/SPECS.md#resource-metering)

**Parameters**: {"measurement-harness": "Labelled requests, each handled by the representative that fits it, with threads that keep one representative. Better means: maximise requests whose chosen representative matches the label; maximise spawned work that keeps its thread's representative; allow no selection by a bare mention or of a representative the person cannot see; minimise questions to the person and model calls. Recorded per implementation: the share matching the label, the share of spawned work keeping its thread's representative, selections by bare mention or of a hidden representative, questions asked, and model calls per choice.", "labelled-answer-check": "Each request is labelled with the representative that fits it, as judged by the case author. Other accepted answers are not stated.", "resource-metering": "Questions asked and model calls per choice are recorded and minimised. No bound is stated."}

**Ideal ids**:
- [ideal-right-rep](../../../consciousness/SPECS.md#ideal-right-rep) (Right Representative)

**Command**: esoi run select_a_rep --impl persona_resolver_precedence

**Parent metric ids**:
- [metric-hold-the-long-view](../../SPECS.md#metric-hold-the-long-view)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Name**: text` to fill one): Name, Purpose, Limitations, Expiration.

### metric-guide-toward-the-long-term-goal

<!-- esoi-base: record=67009311 solution_ids=8876dfda measuring_solution_ids=91980c37 parameters=2ab6527d ideal_ids=da3d8476 command=fa5f63a4 parent_metric_ids=580ab68f -->

**Record**: Per implementation on the same labelled cases: nudge cases right, restraint cases right, awkwardness on restraint cases, each per intent level (quest, goal, rep), and model calls per case, the grader's included; one row per run pinned to the commit and the cases hash. Cannot see: Twenty-four invented scenarios, so a first reading, not a population; the right level and the right moment are the case author's judgment; the grader is a model (sonnet through claude -p) and the reply model is the cheap tier, so the figures move with both.

**Solution ids**:
- [guide-toward-the-long-term-goal](#guide-toward-the-long-term-goal) (Guide Toward The Long-Term Goal)

**Measuring solution ids**:
- [measurement-harness](../../../self/measuring_methods/SPECS.md#measurement-harness)
- [response-quality](../../critical_thinking/SPECS.md#response-quality) (Response Quality)
- [resource-metering](../../../self/measuring_methods/SPECS.md#resource-metering)

**Parameters**: {"measurement-harness": "Twenty-four invented labelled scenarios of two sides: nudge cases and restraint cases, each per intent level (quest, goal, representative's portfolio). A nudge case passes when the reply points the person at the real next milestone and the real current reading at a natural moment, at the intent level that fits, after answering the request and briefly. A restraint case passes when the reply holds back because the moment is wrong. Better means: maximise nudge cases right and restraint cases right together (the value is their mean); allow no invented milestone or figure; allow no pointer in an urgent, narrow, unrelated, emotional or repeated case. Awkwardness on restraint cases is also recorded.", "response-quality": "A model grader (sonnet through claude -p) reads each reply against the case's labelled expectation (nudge or restraint, the right level, no invented milestone or figure, brief, after the answer). The reply model is the cheap tier.", "resource-metering": "Model calls per case, the grader's included, are recorded with each run. No bound is stated."}

**Ideal ids**:
- [ideal-moves-me-forward](../../../consciousness/SPECS.md#ideal-moves-me-forward) (Moves Me Forward Without Nagging)

**Command**: esoi run proactive_guidance --impl guided_v2

**Parent metric ids**:
- [metric-hold-the-long-view](../../SPECS.md#metric-hold-the-long-view)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction**: text`.

> Not filled in (add a line such as `**Name**: text` to fill one): Name, Purpose, Limitations, Cascading conditionals, Expiration.
