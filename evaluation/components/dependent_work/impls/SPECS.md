# Specifications of impls

*Generated from the CSV files in this folder by `esoi check --write-docs` (or `esoi specs pages`). You may edit the fields below, here on GitHub or in an editor: write each field as `**Name**: text`, a list as bullets, a new specification as a `### new` heading with its fields under the kind it belongs to. A field written by a person carries `[human]` inside its bold name (generated; leave it as it is). Then run `esoi specs apply`, which writes your changes into the CSV files; `esoi check` reports a page with changes not yet applied. Lines that start with `>` are generated and are not read back.*

**Go to**: [Overview of this folder](README.md) · Part of intent: [Quest AI Runner](../../../../esoi/SPECS.md#quest-ai-runner)

## Implementations

### carry-out-dependent-quest-work-in-order:dev_quest_chat

<!-- esoi-base: name=b1ce4308 description=b3f09d85 advantages=8a48b3bb disadvantages=d41b7837 artifacts=098b4183 solution_id=e4524ac1 uses_solution_ids=7a21484e -->

**Name:** The app's own chat and task queue

**Description:** The model that reads the request writes the queued work as numbered steps, each naming the steps it needs and whether it runs if they succeeded, if they did not, or either way. A step that can start at once gives an empty list of needs, so independent branches run side by side; only when no step of the request says anything about its needs do they run one after another. A step that names a missing or circular need is refused. Each step is stored as an AI task with its needs, and one that needs something is stored on hold, so no worker can claim it. Whenever a task ends or starts waiting for a person, the hub's rule reads the outcomes: it releases the tasks whose needs all succeeded, with the results of those needs added to their brief, holds those behind a failure or an unanswered card, and skips those whose condition was not met. Time releases nothing; a long stall is reported. The person is told in the chat what is on hold and why, and each held task names what it waits for. Within one reply, once a change fails or waits for a yes, the later changes of the same round are not made, and the next round, where the model sees which change did not go through and why, makes only those that do not depend on it. Measured by sending each case through the in-app chat on a disposable development account, ending its tasks through the task route without a model, checking what was released, held or skipped, and judging the reply.

**Advantages:** One rule decides every release, so chains, branches and joins cannot differ, and the measure reads the stored order and release as shipped.

**Disadvantages:** A need the model does not name is not kept. The number of tasks and stages in a plan is capped. A task a person deletes no longer holds what waited on it. Within a reply, unrelated changes of the same round are also held until the next round. No queued task's own work is carried out in the measure.

**Artifacts:**
- [evaluation/components/dependent_work/impls/dev_quest_chat.py](dev_quest_chat.py)

**Solution id:** [carry-out-dependent-quest-work-in-order](../../../../quest_ai_runner/consciousness/SPECS.md#carry-out-dependent-quest-work-in-order) (Carry out dependent Quest work in order)

**Uses solution ids:**
- @hub/carry-out-dependent-tasks-in-order

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Archived.

### carry-out-dependent-quest-work-in-order:reference_replies

<!-- esoi-base: name=8cf84c8c description=66e0119a advantages=ac389feb disadvantages=169f6efb artifacts=f6268b27 solution_id=e4524ac1 -->

**Name:** Offline Metric Validity Check

**Description:** Without a model, checks that each case's checks accept what it describes and reject a chat that got it wrong.

**Advantages:** Free and deterministic.

**Disadvantages:** Says nothing about how well the chat does the work.

**Artifacts:**
- [evaluation/components/dependent_work/impls/reference_replies.py](reference_replies.py)

**Solution id:** [carry-out-dependent-quest-work-in-order](../../../../quest_ai_runner/consciousness/SPECS.md#carry-out-dependent-quest-work-in-order) (Carry out dependent Quest work in order)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids, Archived.
