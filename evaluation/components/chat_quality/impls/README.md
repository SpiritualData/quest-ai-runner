# impls

Breadcrumb: [Top](../../../../esoi/README.md) > impls

Part of [Quest AI Runner](../../../../esoi/README.md)

## Definitions

- **Hub**: The AI Hub of Hubs, the shared library that does the thinking any product could use: choosing what to read, planning, calling AI models, checking the work and learning from corrections.
- **Quest**: The app where a person keeps what they are working toward, with its goals, habits, notes and tasks.
- **A quest**: One thing a person is working toward in Quest, with everything recorded about it.
- **Representative**: The AI character that answers for a person or a team in Quest.

### Top implementations of Judge the assistant by a person's whole day

| Implementation | Result | In use |
|---|---|---|
| Quest Self (`self`) | not measured | selected |
| Per-Consumer Worker (`per-consumer-worker`) | not measured |  |
| Agent Framework with Quest Glue (`agent-framework-with-quest-glue`) | not measured |  |
| Deep Runner Only (`deep-runner-only`) | not measured |  |
| QAR as Shipped, Live on the Subscription (Today) (`qar_live`, retired) | not measured |  |
| Scripted Ideal Planner (Offline) (`reference_script`, retired) | not measured |  |
| Rules Only, No Model (Floor) (`rules_only`) | not measured |  |
| One Turn of the Orchestrator over the Model (`orchestrator_turn`, retired) | not measured |  |
| The Shipped Path as One Call (`shipped_path`, retired) | not measured |  |
| Live Chat on a Disposable World (`dev_quest_chat`) | not measured |  |
| Offline Metric Validity Check (`reference_replies`) | not measured |  |
| Planner-Only Route Check on the Chat Dataset (`planner_route`, retired) | not measured |  |
| Production Brain, Writes Blocked (`prod_qar_readonly`) | not measured |  |
| Production Brain, Bounded Writes (`prod_qar`) | not measured |  |
| Production Quest AI Chat over HTTP (`prod_quest_chat`) | not measured |  |

*No implementation has a recorded result yet, so the choice is not backed by a measurement.*

**How it is scored:** **[Would they use it](../../../../quest_ai_runner/SPECS.md#metric-for-judge-the-assistant-by-a-persons-whole-day-would-they-use-the-assistant)**. How likely it is that people of very different kinds, who doubt it, would let this assistant work on their quests and be better off than with what they use now.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

## Implementations

| Implementation | Handle | Purpose | Code | Selected | Depends on |
|---|---|---|---|---|---|
| **[Live Chat on a Disposable World](SPECS.md#quest-selfdev_quest_chat)** | `quest-self:dev_quest_chat` | Drives the real in-app chat end to end on a disposable development account, running each case in a fresh conversation and restoring the world afterwards. Hard deterministic pre-checks run first, then a model judge scores the transcript against the case rubric and named pivot facts. It counts model calls and tokens when run in process. | [`dev_quest_chat.py`](dev_quest_chat.py) |  | `@esoi/evolve-python-code` |
| **[Offline Metric Validity Check](SPECS.md#quest-selfreference_replies)** | `quest-self:reference_replies` | No Quest and no model: for each case it validates the case against the dataset schema, checks that the deterministic pre-checks accept a reference reply built from the case's own expected phrases, and checks that they reject an empty reply. It proves the scoring is able to tell a good reply from none. | [`reference_replies.py`](reference_replies.py) |  | `@esoi/evolve-python-code` |
| **[Planner-Only Route Check on the Chat Dataset](SPECS.md#quest-selfplanner_route)** | `quest-self:planner_route` | Runs QAR's own planning call on every user turn of the chat cases, with the pinned quest or the five world quests as the quest view, and compares the decision with the case's expected routing, forbid_writes and expected step tools. No Quest, no world, no writes, no reply. | no code yet |  | `@esoi/evolve-python-code` |
| **[Production Brain, Writes Blocked](SPECS.md#quest-selfprod_qar_readonly)** | `quest-self:prod_qar_readonly` | One fresh chat turn per case through the orchestrator a lane builds, in this process, with the lane's own configuration, context sources, preamble, personas, tools and Quest account, and the same pre-checks and model judge as the dev arm. QAR_DRY_RUN_WRITES=1 turns every state change (Quest writes, mutating tools, file writes, outward requests, the deep worker) into a recorded 'would have done' line that is shown to the judge and kept in the output log with the reads, model calls and environment. | [`prod_qar_readonly.py`](prod_qar_readonly.py) |  | `@esoi/evolve-python-code` |
| **[Production Brain, Bounded Writes](SPECS.md#quest-selfprod_qar)** | `quest-self:prod_qar` | The production arm of prod_qar_readonly with one difference: the writes a case's own effect field allows (one named tool with given arguments, or one Quest method and path) are really made, and every other state change stays blocked and recorded as 'would have done'. The case's state_check is read from Quest before and after the turn and reported; a case fails when a repeat made a duplicate or the expected item is missing, and on a repeat the judge also requires the reply to say it is already there. A change to a quest-derived spec record (computed by the backend from the quest's own fields) counts against the turn only when the turn executed a write that could reach those fields; otherwise it is reported as a concurrent change and left alone. | [`prod_qar.py`](prod_qar.py) |  | `@esoi/evolve-python-code` |
| **[Production Quest AI Chat over HTTP](SPECS.md#quest-selfprod_quest_chat)** | `quest-self:prod_quest_chat` | Drives the real Quest AI chat on production as the AI account: one fresh conversation per case pinned to the lane's quest, one streamed message, every assistant message of the turn kept in order with timestamps, and the stored conversation read back. The chat's own routing, tools, scope guards and approvals run; nothing is stubbed. Only the approved private case ids and exact texts are sent, only the production API and the AI account are accepted, and the whole quest (notes, goals, workflows, spec records, tasks, decision-requests, chat conversations) is fingerprinted before and after: a change the case's effect allow-list does not explain is an UNEXPECTED WRITE and fails the case. Same pre-checks, probes and judge standards as the other production arms. | [`prod_quest_chat.py`](prod_quest_chat.py) |  | `@esoi/evolve-python-code` |

## Where to go next

- Intent: [Quest AI Runner](../../../../esoi/README.md)
- Repository: [top README](../../../../README.md)
- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)

*Generated from the CSV files in this folder by `esoi readmes`. Edit the CSV files, not this page.*
