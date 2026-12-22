# impls

Breadcrumb: [Top](../../../../esoi/README.md) > impls

Part of [Quest AI Runner](../../../../esoi/README.md)

### Top implementations of Hold the assistant to what a Quest user meets in a day

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Offline Metric Validity Check (`reference_replies`) | 100% (331 of 331 cases) | free |  |
| 2 | Planner-Only Route Check on the Chat Dataset (`planner_route`) | 94% (94 of 100 cases) | $0.0007 |  |
| 3 | Live Chat on a Disposable World (`dev_quest_chat`) | score 0.50 (5 of 10 cases) | $0.0986 |  |

The one in use is chosen at the deciding stage of the cascade (see the leaderboard), which can differ from the latest run ranked here.

3 more compared; the full list is in the results log.

**How it is scored:** **[Measure implementations on real cases](../../../../quest_ai_runner/self/SPECS.md#metric-for-hold-the-assistant-to-what-a-quest-user-meets-in-a-day-qme1)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

## Implementations

| Implementation | Handle | Purpose | Code | Selected | Depends on |
|---|---|---|---|---|---|
| **[Live Chat on a Disposable World](SPECS.md#quest-selfdev_quest_chat)** | `quest-self:dev_quest_chat` | Drives the real in-app chat end to end on a disposable development account, running each case in a fresh conversation and restoring the world afterwards. Hard deterministic pre-checks run first, then a model judge scores the transcript against the case rubric and named pivot facts. It counts model calls and tokens when run in process. | [`dev_quest_chat.py`](dev_quest_chat.py) |  | none |
| **[Offline Metric Validity Check](SPECS.md#quest-selfreference_replies)** | `quest-self:reference_replies` | No Quest and no model: for each case it validates the case against the dataset schema, checks that the deterministic pre-checks accept a reference reply built from the case's own expected phrases, and checks that they reject an empty reply. It proves the scoring is able to tell a good reply from none. | [`reference_replies.py`](reference_replies.py) |  | none |
| **[Planner-Only Route Check on the Chat Dataset](SPECS.md#quest-selfplanner_route)** | `quest-self:planner_route` | Runs QAR's own planning call on every user turn of the chat cases, with the pinned quest or the five world quests as the quest view, and compares the decision with the case's expected routing, forbid_writes and expected step tools. No Quest, no world, no writes, no reply. | [`planner_route.py`](planner_route.py) |  | none |
| **[Production Brain, Writes Blocked](SPECS.md#quest-selfprod_qar_readonly)** | `quest-self:prod_qar_readonly` | One fresh chat turn per case through the orchestrator a lane builds, in this process, with the lane's own configuration, context sources, preamble, personas, tools and Quest account, and the same pre-checks and model judge as the dev arm. QAR_DRY_RUN_WRITES=1 turns every state change (Quest writes, mutating tools, file writes, outward requests, the deep worker) into a recorded 'would have done' line that is shown to the judge and kept in the output log with the reads, model calls and environment. | [`prod_qar_readonly.py`](prod_qar_readonly.py) |  | none |
| **[Production Brain, Bounded Writes](SPECS.md#quest-selfprod_qar)** | `quest-self:prod_qar` | The production arm of prod_qar_readonly with one difference: the writes a case's own effect field allows (one named tool with given arguments, or one Quest method and path) are really made, and every other state change stays blocked and recorded as 'would have done'. The case's state_check is read from Quest before and after the turn and reported; a case fails when a repeat made a duplicate or the expected item is missing, and on a repeat the judge also requires the reply to say it is already there. A change to a quest-derived spec record (computed by the backend from the quest's own fields) counts against the turn only when the turn executed a write that could reach those fields; otherwise it is reported as a concurrent change and left alone. | [`prod_qar.py`](prod_qar.py) |  | none |
| **[Production Quest AI Chat over HTTP](SPECS.md#quest-selfprod_quest_chat)** | `quest-self:prod_quest_chat` | Drives the real Quest AI chat on production as the AI account: one fresh conversation per case pinned to the lane's quest, one streamed message, every assistant message of the turn kept in order with timestamps, and the stored conversation read back. The chat's own routing, tools, scope guards and approvals run; nothing is stubbed. Only the approved private case ids and exact texts are sent, only the production API and the AI account are accepted, and the whole quest (notes, goals, workflows, spec records, tasks, decision-requests, chat conversations) is fingerprinted before and after: a change the case's effect allow-list does not explain is an UNEXPECTED WRITE and fails the case. Same pre-checks, probes and judge standards as the other production arms. | [`prod_quest_chat.py`](prod_quest_chat.py) |  | none |

## Where to go next

- Intent: [Quest AI Runner](../../../../esoi/README.md)
- Repository: [top README](../../../../README.md)
- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)

*Generated from the CSV files in this folder by `esoi readmes`. Edit the CSV files, not this page.*
