# impls

Breadcrumb: [Top](../../../../esoi/README.md) > impls

Part of [Quest AI Runner](../../../../esoi/README.md)

## Definitions

- **Hub**: The AI Hub of Hubs, the shared library that does the thinking any product could use: choosing what to read, planning, calling AI models, checking the work and learning from corrections.
- **Quest**: The app where a person keeps what they are working toward, with its goals, habits, notes and tasks.
- **A quest**: One thing a person is working toward in Quest, with everything recorded about it.
- **Representative**: The AI character that answers for a person or a team in Quest.

### Top implementations of Carry out dependent Quest work in order

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Offline Metric Validity Check (`reference_replies`) | 100% (30 of 30 cases) | free |  |
| 2 | The app's own chat and task queue (`dev_quest_chat`) | 100% (1 of 1 cases) | $0.0644 |  |

How sure: `reference_replies` and `dev_quest_chat` are level.

**How it is scored:** **[Dependent request cases passed](../../../../quest_ai_runner/consciousness/SPECS.md#metric-for-carry-out-dependent-quest-work-in-order)**. One message asking Quest AI for work that builds on itself ends with each piece done after what it needs, or held with the reason shown.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

## Implementations

| Implementation | Handle | Purpose | Code | Selected | Depends on |
|---|---|---|---|---|---|
| **[The app's own chat and task queue](SPECS.md#carry-out-dependent-quest-work-in-orderdev_quest_chat)** | `carry-out-dependent-quest-work-in-order:dev_quest_chat` | The model that reads the request writes the queued work as numbered steps, each naming the steps it needs and whether it runs if they succeeded, if they did not, or either way. A step that can start at once gives an empty list of needs, so independent branches run side by side; only when no step of the request says anything about its needs do they run one after another. A step that names a missing or circular need is refused. Each step is stored as an AI task with its needs, and one that needs something is stored on hold, so no worker can claim it. Whenever a task ends or starts waiting for a person, the hub's rule reads the outcomes: it releases the tasks whose needs all succeeded, with the results of those needs added to their brief, holds those behind a failure or an unanswered card, and skips those whose condition was not met. Time releases nothing; a long stall is reported. The person is told in the chat what is on hold and why, and each held task names what it waits for. Within one reply, once a change fails or waits for a yes, the later changes of the same round are not made, and the next round, where the model sees which change did not go through and why, makes only those that do not depend on it. Measured by sending each case through the in-app chat on a disposable development account, ending its tasks through the task route without a model, checking what was released, held or skipped, and judging the reply. | [`dev_quest_chat.py`](dev_quest_chat.py) |  | `@hub/carry-out-dependent-tasks-in-order` |
| **[Offline Metric Validity Check](SPECS.md#carry-out-dependent-quest-work-in-orderreference_replies)** | `carry-out-dependent-quest-work-in-order:reference_replies` | Without a model, checks that each case's checks accept what it describes and reject a chat that got it wrong. | [`reference_replies.py`](reference_replies.py) |  | none |

## Where to go next

- Intent: [Quest AI Runner](../../../../esoi/README.md)
- Repository: [top README](../../../../README.md)
- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)

*Generated from the CSV files in this folder by `esoi readmes`. Edit the CSV files, not this page.*
