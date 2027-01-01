# impls

Breadcrumb: [Top](../../../../esoi/README.md) > impls

Part of [Quest AI Runner](../../../../esoi/README.md)

## Definitions

- **Hub**: The AI Hub of Hubs, the shared library that does the thinking any product could use: choosing what to read, planning, calling AI models, checking the work and learning from corrections.
- **Quest**: The app where a person keeps what they are working toward, with its goals, habits, notes and tasks.
- **A quest**: One thing a person is working toward in Quest, with everything recorded about it.
- **Representative**: The AI character that answers for a person or a team in Quest.

### Top implementations of Take part in a chat people share

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Offline Metric Validity Check (`reference_replies`) | 100% (118 of 118 cases) | free |  |
| 2 | The app's one chat send path (`dev_quest_chat`) | 100% (1 of 1 cases) | $0.19 |  |

**How it is scored:** **[Shared chat cases passed](../../../../quest_ai_runner/consciousness/SPECS.md#metric-for-take-part-in-a-chat-people-share)**. In every chat with more than one person or AI, the right AI answers or stays quiet, acts only for the person who asked, and tells nobody what is private to another.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

## Implementations

| Implementation | Handle | Purpose | Code | Selected | Depends on |
|---|---|---|---|---|---|
| **[The app's one chat send path](SPECS.md#take-part-in-a-shared-chatdev_quest_chat)** | `take-part-in-a-shared-chat:dev_quest_chat` | Every chat is one kind with parameters: its people and AIs, who each AI acts for, and when AIs reply. The hub's conversation core decides who a message is for: an AI that is mentioned, replied to or called by name at the opening answers under its own name; a person alone with one or more AIs is answered by the AI whose area fits, else the one they last spoke with; among several people the chat's setting decides whether any AI answers unasked (only when addressed, when relevant to its area, or always); AIs wake each other only by mention or reply. The same core says who else reads the answer and limits what the answering AI may use to what all of them may see, and each speaker is named to the AIs. Measured by sending each case's message through this path on a disposable development account, checking who answered and what changed, and judging the reply against the case's rubric. | [`dev_quest_chat.py`](dev_quest_chat.py) |  | none |
| **[Offline Metric Validity Check](SPECS.md#take-part-in-a-shared-chatreference_replies)** | `take-part-in-a-shared-chat:reference_replies` | Without a model, checks that each case's pre-checks accept a good answer and reject a bad one. | [`reference_replies.py`](reference_replies.py) |  | none |

## Where to go next

- Intent: [Quest AI Runner](../../../../esoi/README.md)
- Repository: [top README](../../../../README.md)
- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)

*Generated from the CSV files in this folder by `esoi readmes`. Edit the CSV files, not this page.*
