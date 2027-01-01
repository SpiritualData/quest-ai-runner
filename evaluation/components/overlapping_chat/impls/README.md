# impls

Breadcrumb: [Top](../../../../esoi/README.md) > impls

Part of [Quest AI Runner](../../../../esoi/README.md)

## Definitions

- **Hub**: The AI Hub of Hubs, the shared library that does the thinking any product could use: choosing what to read, planning, calling AI models, checking the work and learning from corrections.
- **Quest**: The app where a person keeps what they are working toward, with its goals, habits, notes and tasks.
- **A quest**: One thing a person is working toward in Quest, with everything recorded about it.
- **Representative**: The AI character that answers for a person or a team in Quest.

### Top implementations of Keep overlapping chat requests in order

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Offline Metric Validity Check (`reference_replies`) | 100% (30 of 30 cases) | free |  |
| 2 | The app's own running replies (`dev_quest_chat`) | 100% (30 of 30 cases) | $0.85 |  |

How sure: `reference_replies` and `dev_quest_chat` are level.

**How it is scored:** **[Overlapping chat cases passed](../../../../quest_ai_runner/consciousness/SPECS.md#metric-for-keep-overlapping-chat-requests-in-order)**. Every request sent in a Quest chat while others run is handled once, as its sender meant, and every member can see what became of it.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

## Implementations

| Implementation | Handle | Purpose | Code | Selected | Depends on |
|---|---|---|---|---|---|
| **[The app's own running replies](SPECS.md#keep-overlapping-chat-requests-in-orderdev_quest_chat)** | `keep-overlapping-chat-requests-in-order:dev_quest_chat` | Every request is admitted to a list of the replies being written in its chat, each with its own id, asker, AI and question. Before it starts, the hub's relation compares it with the earlier ones, by rule where facts settle it and else by one fast judgement: a joining request is handed to the running reply, and answered on its own if that reply never took it up; a replacing one stops the earlier reply; a waiting one starts after it and reads its result; a repeated one starts nothing; an unrelated one runs alongside. A judgement that fails or is slow lets it run alongside. Only the asker may stop a reply. Stop, added words, live text and suggestion cards are kept under the reply's id. The database hands out a rising time per chat, so all members read one order, and each reply stores the id of its question. A repeated send with the same id is stored once. The list of running replies, with who asked, what each waits for and which later requests it also answers, is sent to every member's screen. A reply cut off by a restart is stored as interrupted and asks for the message again. Measured by sending each case's messages through this path while earlier replies are being written, on a disposable development account, checking what was stored and judging the replies. | [`dev_quest_chat.py`](dev_quest_chat.py) |  | `@hub/coordinate-requests-that-run-at-the-same-time` |
| **[Offline Metric Validity Check](SPECS.md#keep-overlapping-chat-requests-in-orderreference_replies)** | `keep-overlapping-chat-requests-in-order:reference_replies` | Without a model, checks that each case's checks accept what it describes and reject a chat that got it wrong. | [`reference_replies.py`](reference_replies.py) |  | none |

## Where to go next

- Intent: [Quest AI Runner](../../../../esoi/README.md)
- Repository: [top README](../../../../README.md)
- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)

*Generated from the CSV files in this folder by `esoi readmes`. Edit the CSV files, not this page.*
