# Specifications of impls

*Generated from the CSV files in this folder by `esoi check --write-docs` (or `esoi specs pages`). You may edit the fields below, here on GitHub or in an editor: write each field as `**Name**: text`, a list as bullets, a new specification as a `### new` heading with its fields under the kind it belongs to. A field written by a person carries `[human]` inside its bold name (generated; leave it as it is). Then run `esoi specs apply`, which writes your changes into the CSV files; `esoi check` reports a page with changes not yet applied. Lines that start with `>` are generated and are not read back.*

**Go to**: [Overview of this folder](README.md) · Part of intent: [Quest AI Runner](../../../../esoi/SPECS.md#quest-ai-runner)

## Implementations

### quest-self:dev_quest_chat

<!-- esoi-base: name=ca944a82 description=b88fa28a advantages=1ef97abb disadvantages=d5315cfb artifacts=a1bfd2fa solution_id=bb6b8d80 uses_solution_ids=61eb08a5 -->

**Name:** Live Chat on a Disposable World

**Description:** Drives the real in-app chat end to end on a disposable development account, running each case in a fresh conversation and restoring the world afterwards. Hard deterministic pre-checks run first, then a model judge scores the transcript against the case rubric and named pivot facts. It counts model calls and tokens when run in process.

**Advantages:** Measures the true behaviour of the shipped brain on realistic data, including routing and side effects, and records the judge's reasons per case so failures can be read. Selected because: the Quest AI chat in the app, which runs this checkout's brain (core/orchestrator.py); the dev arm drives it end to end

**Disadvantages:** Expensive, since a case is many model calls, and slow. It needs a development backend and a built world, the judge is not calibrated against human verdicts, and a small sample is noisy enough that one case can pass and then fail.

**Artifacts:**
- [evaluation/components/chat_quality/impls/dev_quest_chat.py](dev_quest_chat.py)

**Solution id:** [quest-self](../../../../quest_ai_runner/SPECS.md#quest-self) (Hold the assistant to what a Quest user meets in a day)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Archived.

### quest-self:reference_replies

<!-- esoi-base: name=8cf84c8c description=3e46f238 advantages=5f7271f6 disadvantages=3c9ffe31 artifacts=58281e5d solution_id=bb6b8d80 uses_solution_ids=61eb08a5 -->

**Name:** Offline Metric Validity Check

**Description:** No Quest and no model: for each case it validates the case against the dataset schema, checks that the deterministic pre-checks accept a reference reply built from the case's own expected phrases, and checks that they reject an empty reply. It proves the scoring is able to tell a good reply from none.

**Advantages:** Free and deterministic, catches broken or vacuous cases before any spend, and keeps the offline suite green when no development account exists.

**Disadvantages:** It says nothing about how well the chat actually answers. Its reference reply is derived from the case itself, so it cannot reveal a rubric that is wrong or too easy.

**Artifacts:**
- [evaluation/components/chat_quality/impls/reference_replies.py](reference_replies.py)

**Solution id:** [quest-self](../../../../quest_ai_runner/SPECS.md#quest-self) (Hold the assistant to what a Quest user meets in a day)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Archived.

### quest-self:planner_route

<!-- esoi-base: name=28e3b224 description=a78a8253 advantages=db29263a disadvantages=aa081df7 solution_id=bb6b8d80 uses_solution_ids=61eb08a5 archived=52c5216b -->

**Name:** Planner-Only Route Check on the Chat Dataset

**Description:** Runs QAR's own planning call on every user turn of the chat cases, with the pinned quest or the five world quests as the quest view, and compares the decision with the case's expected routing, forbid_writes and expected step tools. No Quest, no world, no writes, no reply.

**Advantages:** Cheap (one planning call per turn, subscription), safe (nothing is written anywhere), and covers the whole dataset's routing and write-safety labels, so it can be staged to the full set.

**Disadvantages:** It sees no context cards, pivot facts, tool results or reply, so grounding, pivots, expected_writes and the rubric are not measured; the planner view of a quest is only its outcome.

**Solution id:** [quest-self](../../../../quest_ai_runner/SPECS.md#quest-self) (Hold the assistant to what a Quest user meets in a day)

**Uses solution ids:**
- @esoi/evolve-python-code

**Archived:** 2026-12-25: retired; The old request loop is removed and the hub's request flow answers every turn and task. Last commit holding this code: fadee15a21e828bd4f9692a5184be5aca2207b3a

> Not filled in (add a line such as `**Artifacts:** text` to fill one): Artifacts, Sub intent.

### quest-self:prod_qar_readonly

<!-- esoi-base: name=766d8788 description=53efcf13 advantages=b80a0a77 disadvantages=4019b8bd artifacts=1d494553 solution_id=bb6b8d80 uses_solution_ids=61eb08a5 -->

**Name:** Production Brain, Writes Blocked

**Description:** One fresh chat turn per case through the orchestrator a lane builds, in this process, with the lane's own configuration, context sources, preamble, personas, tools and Quest account, and the same pre-checks and model judge as the dev arm. QAR_DRY_RUN_WRITES=1 turns every state change (Quest writes, mutating tools, file writes, outward requests, the deep worker) into a recorded 'would have done' line that is shown to the judge and kept in the output log with the reads, model calls and environment.

**Advantages:** Measures what the shipped brain answers on real data with the real context, with no side effect, so the same dataset can be run on production as often as wanted; the cases that need an action are judged as the right route when the blocked write was the right one.

**Disadvantages:** Needs a lane's environment file and configuration on the machine, reads real data (the log stays private), and a blocked write returns a stand-in success, so a turn that depends on the written result is judged only as far as the stand-in goes. Subscription model calls, no API dollars.

**Artifacts:**
- [evaluation/components/chat_quality/impls/prod_qar_readonly.py](prod_qar_readonly.py)

**Solution id:** [quest-self](../../../../quest_ai_runner/SPECS.md#quest-self) (Hold the assistant to what a Quest user meets in a day)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Archived.

### quest-self:prod_qar

<!-- esoi-base: name=6fc1820e description=017728c1 advantages=146295bb disadvantages=b97fd8d2 artifacts=3f819aca solution_id=bb6b8d80 uses_solution_ids=61eb08a5 -->

**Name:** Production Brain, Bounded Writes

**Description:** The production arm of prod_qar_readonly with one difference: the writes a case's own effect field allows (one named tool with given arguments, or one Quest method and path) are really made, and every other state change stays blocked and recorded as 'would have done'. The case's state_check is read from Quest before and after the turn and reported; a case fails when a repeat made a duplicate or the expected item is missing, and on a repeat the judge also requires the reply to say it is already there. A change to a quest-derived spec record (computed by the backend from the quest's own fields) counts against the turn only when the turn executed a write that could reach those fields; otherwise it is reported as a concurrent change and left alone.

**Advantages:** Runs a request that needs an action on real data, safely repeatable: the allowed write is bounded by the case, not by the model's words, and idempotency is checked on the real state, not only on the reply.

**Disadvantages:** Really changes production state through the allowed write, so a case must be idempotent and carry its own effect and state_check; the deep worker stays stubbed, so an action reachable only through a deep run cannot be made. Needs a lane's environment file and configuration. Subscription model calls, no API dollars.

**Artifacts:**
- [evaluation/components/chat_quality/impls/prod_qar.py](prod_qar.py)

**Solution id:** [quest-self](../../../../quest_ai_runner/SPECS.md#quest-self) (Hold the assistant to what a Quest user meets in a day)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Archived.

### quest-self:prod_quest_chat

<!-- esoi-base: name=a29772dc description=9695fcd2 advantages=7f61ce34 disadvantages=489461f6 artifacts=4cf3bc92 solution_id=bb6b8d80 uses_solution_ids=61eb08a5 -->

**Name:** Production Quest AI Chat over HTTP

**Description:** Drives the real Quest AI chat on production as the AI account: one fresh conversation per case pinned to the lane's quest, one streamed message, every assistant message of the turn kept in order with timestamps, and the stored conversation read back. The chat's own routing, tools, scope guards and approvals run; nothing is stubbed. Only the approved private case ids and exact texts are sent, only the production API and the AI account are accepted, and the whole quest (notes, goals, workflows, spec records, tasks, decision-requests, chat conversations) is fingerprinted before and after: a change the case's effect allow-list does not explain is an UNEXPECTED WRITE and fails the case. Same pre-checks, probes and judge standards as the other production arms.

**Advantages:** Measures what team members actually get from the chat, including its routing and approvals parking, instead of the lane path with stubbed deep runs; no tool has to be added to a lane registry for a case to be answerable.

**Disadvantages:** No client-side write guard is possible over HTTP, so safety rests on the case allow-list, the fingerprint check after the fact and running information cases first; a concurrent autopilot write to the quest is reported as unexpected. Model calls are counted from the stream's token frames, and the judge's reads come from the stream's read and tool frames. Subscription judge calls plus production model use.

**Artifacts:**
- [evaluation/components/chat_quality/impls/prod_quest_chat.py](prod_quest_chat.py)

**Solution id:** [quest-self](../../../../quest_ai_runner/SPECS.md#quest-self) (Hold the assistant to what a Quest user meets in a day)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Archived.
