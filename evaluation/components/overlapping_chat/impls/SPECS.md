# Specifications of impls

*Generated from the CSV files in this folder by `esoi check --write-docs` (or `esoi specs pages`). You may edit the fields below, here on GitHub or in an editor: write each field as `**Name**: text`, a list as bullets, a new specification as a `### new` heading with its fields under the kind it belongs to. A field written by a person carries `[human]` inside its bold name (generated; leave it as it is). Then run `esoi specs apply`, which writes your changes into the CSV files; `esoi check` reports a page with changes not yet applied. Lines that start with `>` are generated and are not read back.*

**Go to**: [Overview of this folder](README.md) · Part of intent: [Quest AI Runner](../../../../esoi/SPECS.md#quest-ai-runner)

## Implementations

### keep-overlapping-chat-requests-in-order:dev_quest_chat

<!-- esoi-base: name=d036c8c7 description=755365e3 advantages=15a8ada3 disadvantages=7ce205bd artifacts=67363597 solution_id=ee569d1f uses_solution_ids=03d502b3 -->

**Name:** The app's own running replies

**Description:** Every request is admitted to a list of the replies being written in its chat, each with its own id, asker, AI and question. Before it starts, the hub's relation compares it with the earlier ones, by rule where facts settle it and else by one fast judgement: a joining request is handed to the running reply, and answered on its own if that reply never took it up; a replacing one stops the earlier reply; a waiting one starts after it and reads its result; a repeated one starts nothing; an unrelated one runs alongside. A judgement that fails or is slow lets it run alongside. Only the asker may stop a reply. Stop, added words, live text and suggestion cards are kept under the reply's id. The database hands out a rising time per chat, so all members read one order, and each reply stores the id of its question. A repeated send with the same id is stored once. The list of running replies, with who asked, what each waits for and which later requests it also answers, is sent to every member's screen. A reply cut off by a restart is stored as interrupted and asks for the message again. Measured by sending each case's messages through this path while earlier replies are being written, on a disposable development account, checking what was stored and judging the replies.

**Advantages:** Requests that have nothing to do with each other never wait, each outcome is visible to every member, and the measure runs the shipped path.

**Disadvantages:** Replies are compared only within one chat and one server process, so two chats, or a chat and a queued task, can still change the same quest at once. What a running reply will change is judged from its words. A waiting request starts after 15 minutes even if the earlier reply has not ended. In the measure, a reply that ends before the next message is sent fails its case as not overlapped.

**Artifacts:**
- [evaluation/components/overlapping_chat/impls/dev_quest_chat.py](dev_quest_chat.py)

**Solution id:** [keep-overlapping-chat-requests-in-order](../../../../quest_ai_runner/consciousness/SPECS.md#keep-overlapping-chat-requests-in-order) (Keep overlapping chat requests in order)

**Uses solution ids:**
- @hub/coordinate-requests-that-run-at-the-same-time

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Archived.

### keep-overlapping-chat-requests-in-order:reference_replies

<!-- esoi-base: name=8cf84c8c description=66e0119a advantages=ac389feb disadvantages=169f6efb artifacts=82f8fe90 solution_id=ee569d1f -->

**Name:** Offline Metric Validity Check

**Description:** Without a model, checks that each case's checks accept what it describes and reject a chat that got it wrong.

**Advantages:** Free and deterministic.

**Disadvantages:** Says nothing about how well the chat does the work.

**Artifacts:**
- [evaluation/components/overlapping_chat/impls/reference_replies.py](reference_replies.py)

**Solution id:** [keep-overlapping-chat-requests-in-order](../../../../quest_ai_runner/consciousness/SPECS.md#keep-overlapping-chat-requests-in-order) (Keep overlapping chat requests in order)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids, Archived.
